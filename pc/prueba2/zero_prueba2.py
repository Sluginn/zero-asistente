"""
Zero - Prueba 2: "oye cero" + órdenes, sin conexión.

Formas de usarlo:
    "oye cero, abre spotify"         -> todo seguido
    "oye cero" ... (Zero: "¿Sí?") ... "sube el volumen"   -> en dos pasos

Solo entiende las frases de la tabla ORDENES. Todo lo demás (ruido, perro,
conversaciones) se descarta y no se ejecuta nada.
No guarda audio ni texto.

Uso:
    python zero_prueba2.py
    python zero_prueba2.py --lista-micros
    python zero_prueba2.py --micro 3
    python zero_prueba2.py --sin-voz        (no habla, solo escribe)
Para salir: Ctrl + C
"""

import argparse
import ctypes
import json
import os
import queue
import sys
import time
from pathlib import Path

import sounddevice as sd
from vosk import KaldiRecognizer, Model, SetLogLevel

# ----------------------------------------------------------------------------
# CONFIGURACIÓN: lo que puedes tocar sin miedo
# ----------------------------------------------------------------------------

PALABRA_ACTIVACION = "oye cero"   # Vosk escribe "cero", no "zero"
SEGUNDOS_ESCUCHA = 6               # tras "oye cero" solo, cuánto espera la orden
CONFIANZA_MINIMA = 0.70            # 0 a 1. Súbelo si se dispara con ruido; bájalo si no te hace caso
PASOS_VOLUMEN = 5                  # cada paso son 2 % en Windows -> 5 pasos = 10 %

# Tabla de órdenes: frase -> (tipo de acción, dato)
#   "abrir"   -> abre un programa, archivo o enlace (spotify:, steam://...)
#   "volumen" -> "subir", "bajar" o "silencio"
# Puedes poner varias frases para la misma acción.
# Solo valen palabras que el modelo conozca: al arrancar te avisa si alguna no está.
ORDENES = {
    "abre spotify":      ("abrir", "spotify:"),
    "abre música":       ("abrir", "spotify:"),
    "pon música":        ("abrir", "spotify:"),
    "sube el volumen":   ("volumen", "subir"),
    "baja el volumen":   ("volumen", "bajar"),
    "silencio":          ("volumen", "silencio"),
    # Cambia 730 por el ID de tu juego (sale en la URL de su página de Steam)
    "abre el juego":     ("abrir", "steam://rungameid/730"),
}

# ----------------------------------------------------------------------------

CARPETA = Path(__file__).resolve().parent
CARPETAS_MODELO = [CARPETA / "modelo", CARPETA.parent / "prueba1" / "modelo"]

cola_audio = queue.Queue()
NO_ENTENDIDO = "?"


def al_recibir_audio(datos, frames, tiempo, estado):
    cola_audio.put(bytes(datos))


# --- Voz de respuesta (opcional, sin conexión: usa las voces de Windows) -----
usar_voz = True


def decir(texto):
    print(f"Zero: {texto}")
    if not usar_voz:
        return
    try:
        import pyttsx3
        motor = pyttsx3.init()  # se crea cada vez para evitar bloqueos conocidos de pyttsx3
        motor.say(texto)
        motor.runAndWait()
        motor.stop()
    except Exception:
        pass  # si pyttsx3 no está instalado o falla, solo escribe


# --- Acciones -----------------------------------------------------------------
def pulsar_tecla(codigo, veces):
    # Simula las teclas multimedia de volumen del teclado (no necesita librerías extra).
    for _ in range(veces):
        ctypes.windll.user32.keybd_event(codigo, 0, 0, 0)       # pulsar
        ctypes.windll.user32.keybd_event(codigo, 0, 2, 0)       # soltar


def ejecutar(frase):
    tipo, dato = ORDENES[frase]
    if tipo == "abrir":
        try:
            os.startfile(dato)
            decir("Hecho")
        except OSError:
            decir("No he podido abrirlo")
    elif tipo == "volumen":
        teclas = {"subir": (0xAF, PASOS_VOLUMEN), "bajar": (0xAE, PASOS_VOLUMEN), "silencio": (0xAD, 1)}
        pulsar_tecla(*teclas[dato])
        # Sin respuesta hablada aquí, para no hablar justo al cambiar el volumen.
        print(f"Zero: volumen -> {dato}")


# --- Reconocimiento -----------------------------------------------------------
def cargar_modelo():
    for carpeta in CARPETAS_MODELO:
        if (carpeta / "conf").exists():
            return Model(str(carpeta))
    print("No encuentro el modelo. Busco en:")
    for carpeta in CARPETAS_MODELO:
        print(f"  {carpeta}")
    sys.exit(1)


def frases_validas(modelo):
    """Quita las frases con palabras que el modelo no conoce y avisa."""
    validas = []
    for frase in ORDENES:
        desconocidas = [p for p in frase.split() if modelo.vosk_model_find_word(p) == -1]
        if desconocidas:
            print(f"[aviso] '{frase}' no se usará: el modelo no conoce {desconocidas}")
        else:
            validas.append(frase)
    for p in PALABRA_ACTIVACION.split():
        if modelo.vosk_model_find_word(p) == -1:
            print(f"[error] el modelo no conoce la palabra de activación '{p}'")
            sys.exit(1)
    return validas


def crear_gramatica(validas):
    # Lista cerrada: activación sola, activación + orden, y orden sola (solo cuenta si Zero está escuchando).
    # "[unk]" recoge todo lo que no encaja, para poder descartarlo.
    gramatica = [PALABRA_ACTIVACION]
    gramatica += [f"{PALABRA_ACTIVACION} {f}" for f in validas]
    gramatica += validas
    gramatica.append("[unk]")
    return json.dumps(gramatica, ensure_ascii=False)


def leer_resultado(reconocedor):
    """Devuelve el texto reconocido, NO_ENTENDIDO, o None si es ruido / poco seguro."""
    datos = json.loads(reconocedor.Result())
    texto = datos.get("text", "").strip()
    palabras = datos.get("result", [])
    if "[unk]" in texto:
        # "oye cero" + algo que no está en la tabla -> avisamos. El resto es ruido.
        return NO_ENTENDIDO if texto.startswith(PALABRA_ACTIVACION) else None
    if not texto or not palabras:
        return None
    confianza = min(p.get("conf", 0) for p in palabras)
    if confianza < CONFIANZA_MINIMA:
        print(f"(descartado por baja confianza {confianza:.2f}: {texto})")
        return None
    return texto


def vaciar_cola():
    # Borra el audio acumulado mientras Zero hablaba, para que no se escuche a sí mismo.
    while not cola_audio.empty():
        cola_audio.get_nowait()


def main():
    global usar_voz
    parser = argparse.ArgumentParser(description="Zero - prueba 2")
    parser.add_argument("--lista-micros", action="store_true")
    parser.add_argument("--micro", type=int, default=None)
    parser.add_argument("--sin-voz", action="store_true")
    args = parser.parse_args()
    usar_voz = not args.sin_voz

    if args.lista_micros:
        print(sd.query_devices())
        return

    SetLogLevel(-1)
    print("Cargando modelo...")
    modelo = cargar_modelo()
    validas = frases_validas(modelo)

    info_micro = sd.query_devices(args.micro, "input")
    frecuencia = int(info_micro["default_samplerate"])
    reconocedor = KaldiRecognizer(modelo, frecuencia, crear_gramatica(validas))
    reconocedor.SetWords(True)  # necesario para tener la confianza de cada palabra

    print(f"Micrófono: {info_micro['name']} ({frecuencia} Hz)")
    print(f"Di '{PALABRA_ACTIVACION}' y una orden. Órdenes: {', '.join(validas)}")
    print("Ctrl + C para salir.\n")

    escuchando_hasta = 0  # momento hasta el que acepta una orden sin "oye cero"

    try:
        with sd.RawInputStream(samplerate=frecuencia, blocksize=8000, device=args.micro,
                               dtype="int16", channels=1, callback=al_recibir_audio):
            while True:
                datos = cola_audio.get()
                if not reconocedor.AcceptWaveform(datos):
                    continue
                texto = leer_resultado(reconocedor)
                if texto is None:
                    continue

                if texto == NO_ENTENDIDO:
                    decir("No te he entendido")
                    vaciar_cola()
                    reconocedor.Reset()
                    continue

                print(f"> {texto}")
                activa = texto.startswith(PALABRA_ACTIVACION)
                orden = texto[len(PALABRA_ACTIVACION):].strip() if activa else texto

                if activa and not orden:
                    decir("¿Sí?")
                    escuchando_hasta = time.time() + SEGUNDOS_ESCUCHA
                elif orden in ORDENES and (activa or time.time() < escuchando_hasta):
                    escuchando_hasta = 0
                    ejecutar(orden)
                elif time.time() < escuchando_hasta:
                    decir("No te he entendido")
                    escuchando_hasta = 0
                # Una orden suelta sin "oye cero" se ignora en silencio.

                vaciar_cola()
                reconocedor.Reset()
    except KeyboardInterrupt:
        print("\nAdiós. No se ha guardado nada.")


if __name__ == "__main__":
    main()
