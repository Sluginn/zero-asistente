"""
Zero - Prueba 3: voz de calidad (Piper) + arranque automático sin ventana.

Igual que la prueba 2 («oye cero» + lista cerrada de órdenes), pero:
- Habla con Piper, una voz neuronal que funciona sin conexión.
  Si Piper falla, usa la voz Helena de Windows (pyttsx3).
- Puede arrancar oculto con pythonw.exe al iniciar Windows.
- Se apaga diciendo «oye cero, apágate».
No guarda audio ni texto.

Uso:
    python zero_prueba3.py                 (con ventana, para probar)
    pythonw zero_prueba3.py                (oculto, sin ventana)
    python zero_prueba3.py --lista-micros
    python zero_prueba3.py --prueba-voz    (solo dice una frase y sale)
"""

# ============================================================================
# CONFIGURACIÓN: lo que puedes tocar sin miedo
# ============================================================================

# --- Voz ---
VOZ_PIPER = "es_ES-sharvard-medium"
HABLANTE = 0    # o 1, el que sonaba masculino                      # solo para voces con varios hablantes (sharvard: 0 o 1)
VELOCIDAD = 1.0                      # 1.0 normal, 1.2 más rápido, 0.8 más lento
VOLUMEN_VOZ = 1.0                    # 1.0 normal
SILENCIO_INICIO_MS = 300             # silencio antes de hablar: da tiempo a que despierten los cascos
SILENCIO_FINAL_MS = 300              # silencio al final: evita que se corte la última sílaba
PAUSA_FRASES = 0.2                   # segundos de pausa entre frases
VOZ_RESPALDO = "Helena"              # voz de Windows si Piper falla
VELOCIDAD_RESPALDO = 170             # palabras por minuto de la voz de respaldo

# --- Escucha ---
PALABRA_ACTIVACION = "oye cero"      # Vosk escribe "cero", no "zero"
SEGUNDOS_ESCUCHA = 6
CONFIANZA_MINIMA = 0.70
MICRO = None                         # None = micrófono por defecto. Pon un número para fijar uno
PASOS_VOLUMEN = 5                    # cada paso son 2 % -> 5 pasos = 10 %

# --- Órdenes: frase -> (acción, dato) ---
#   "abrir"   -> programa, archivo o enlace (spotify:, steam://rungameid/ID, ruta .exe)
#   "volumen" -> "subir", "bajar" o "silencio"
#   "salir"   -> apaga Zero
ORDENES = {
    "abre spotify":      ("abrir", "spotify:"),
    "abre música":       ("abrir", "spotify:"),
    "pon música":        ("abrir", "spotify:"),
    "sube el volumen":   ("volumen", "subir"),
    "baja el volumen":   ("volumen", "bajar"),
    "silencio":          ("volumen", "silencio"),
    "abre el juego":     ("abrir", "steam://rungameid/730"),   # cambia 730 por tu juego
    "apágate":           ("salir", None),
    "para de escuchar":  ("salir", None),
}

# ============================================================================

import argparse
import ctypes
import json
import os
import queue
import sys
import time
from pathlib import Path

import numpy as np
import sounddevice as sd
from vosk import KaldiRecognizer, Model, SetLogLevel

CARPETA = Path(__file__).resolve().parent
CARPETA_VOZ = CARPETA / "voz"
CARPETAS_MODELO = [CARPETA / "modelo", CARPETA.parent / "prueba1" / "modelo"]
OCULTO = sys.stdout is None          # con pythonw no hay consola
NO_ENTENDIDO = "?"

cola_audio = queue.Queue()


def aviso_ventana(texto):
    """Con pythonw no hay consola: los errores graves se muestran en una ventanita."""
    print(texto)
    if OCULTO:
        ctypes.windll.user32.MessageBoxW(0, texto, "Zero", 0x10)


def una_sola_instancia():
    # Un "mutex" con nombre: si ya existe, es que Zero ya está en marcha.
    ctypes.windll.kernel32.CreateMutexW(None, False, "Zero_asistente_voz")
    if ctypes.windll.kernel32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
        aviso_ventana("Zero ya está en marcha.")
        sys.exit(0)


# --- Voz ----------------------------------------------------------------------
class Voz:
    def __init__(self, activa=True):
        self.activa = activa
        self.piper = None
        self.config = None
        if not activa:
            return
        try:
            from piper_tts import PiperVoice, SynthesisConfig
            modelo = CARPETA_VOZ / f"{VOZ_PIPER}.onnx"
            self.piper = PiperVoice.load(modelo)
            self.config = SynthesisConfig(
                speaker_id=HABLANTE,
                length_scale=1.0 / VELOCIDAD,   # Piper usa "duración": menos = más rápido
                volume=VOLUMEN_VOZ,
                sentence_silence=PAUSA_FRASES,
            )
            print(f"Voz: Piper ({VOZ_PIPER})")
        except Exception as error:
            print(f"Voz: Piper no disponible ({error}). Uso {VOZ_RESPALDO}.")

    def decir(self, texto):
        print(f"Zero: {texto}")
        if not self.activa:
            return
        if self.piper is not None:
            try:
                # 1) Genera todas las frases y las une en un solo audio.
                trozos = list(self.piper.synthesize(texto, syn_config=self.config))
                frecuencia = trozos[0].sample_rate
                pausa = np.zeros(int(frecuencia * PAUSA_FRASES), dtype=np.int16)
                partes = []
                for trozo in trozos:
                    partes += [trozo.audio_int16_array, pausa]
                # 2) Añade silencio al principio y al final.
                inicio = np.zeros(int(frecuencia * SILENCIO_INICIO_MS / 1000), dtype=np.int16)
                final = np.zeros(int(frecuencia * SILENCIO_FINAL_MS / 1000), dtype=np.int16)
                audio = np.concatenate([inicio, *partes, final])
                # 3) Lo reproduce de una vez y espera a que suene entero.
                sd.play(audio, frecuencia, latency="high")
                sd.wait()
                return
            except Exception as error:
                print(f"(Piper ha fallado: {error})")
        self._decir_respaldo(texto)

    def _decir_respaldo(self, texto):
        try:
            import pyttsx3
            motor = pyttsx3.init()
            for v in motor.getProperty("voices"):
                if VOZ_RESPALDO.lower() in v.name.lower():
                    motor.setProperty("voice", v.id)
                    break
            motor.setProperty("rate", VELOCIDAD_RESPALDO)
            motor.say(texto)
            motor.runAndWait()
            motor.stop()
        except Exception:
            pass


# --- Acciones -----------------------------------------------------------------
def pulsar_tecla(codigo, veces):
    for _ in range(veces):
        ctypes.windll.user32.keybd_event(codigo, 0, 0, 0)
        ctypes.windll.user32.keybd_event(codigo, 0, 2, 0)


def ejecutar(frase, voz):
    """Ejecuta la orden. Devuelve False si hay que apagar Zero."""
    tipo, dato = ORDENES[frase]
    if tipo == "abrir":
        try:
            os.startfile(dato)
            voz.decir("Hecho")
        except OSError:
            voz.decir("No he podido abrirlo")
    elif tipo == "volumen":
        teclas = {"subir": (0xAF, PASOS_VOLUMEN), "bajar": (0xAE, PASOS_VOLUMEN), "silencio": (0xAD, 1)}
        pulsar_tecla(*teclas[dato])
        print(f"Zero: volumen -> {dato}")
    elif tipo == "salir":
        voz.decir("Hasta luego")
        return False
    return True


# --- Reconocimiento -----------------------------------------------------------
def cargar_modelo():
    for carpeta in CARPETAS_MODELO:
        if (carpeta / "conf").exists():
            return Model(str(carpeta))
    aviso_ventana("No encuentro el modelo de Vosk en:\n" + "\n".join(str(c) for c in CARPETAS_MODELO))
    sys.exit(1)


def frases_validas(modelo):
    validas = []
    for frase in ORDENES:
        desconocidas = [p for p in frase.split() if modelo.vosk_model_find_word(p) == -1]
        if desconocidas:
            print(f"[aviso] '{frase}' no se usará: el modelo no conoce {desconocidas}")
        else:
            validas.append(frase)
    for p in PALABRA_ACTIVACION.split():
        if modelo.vosk_model_find_word(p) == -1:
            aviso_ventana(f"El modelo no conoce la palabra de activación '{p}'")
            sys.exit(1)
    return validas


def crear_gramatica(validas):
    gramatica = [PALABRA_ACTIVACION]
    gramatica += [f"{PALABRA_ACTIVACION} {f}" for f in validas]
    gramatica += validas
    gramatica.append("[unk]")
    return json.dumps(gramatica, ensure_ascii=False)


def leer_resultado(reconocedor):
    datos = json.loads(reconocedor.Result())
    texto = datos.get("text", "").strip()
    palabras = datos.get("result", [])
    if "[unk]" in texto:
        return NO_ENTENDIDO if texto.startswith(PALABRA_ACTIVACION) else None
    if not texto or not palabras:
        return None
    confianza = min(p.get("conf", 0) for p in palabras)
    if confianza < CONFIANZA_MINIMA:
        print(f"(descartado por baja confianza {confianza:.2f}: {texto})")
        return None
    return texto


def vaciar_cola():
    while not cola_audio.empty():
        cola_audio.get_nowait()


def al_recibir_audio(datos, frames, tiempo, estado):
    cola_audio.put(bytes(datos))


def buscar_micro(micro):
    # Al encender el PC los cascos pueden tardar en conectarse: reintenta 1 minuto.
    for _ in range(12):
        try:
            return sd.query_devices(micro, "input")
        except Exception:
            time.sleep(5)
            sd._terminate(); sd._initialize()   # vuelve a leer la lista de dispositivos
    aviso_ventana("No encuentro ningún micrófono.")
    sys.exit(1)


def escuchar(voz, micro):
    SetLogLevel(-1)
    print("Cargando modelo...")
    modelo = cargar_modelo()
    validas = frases_validas(modelo)

    info_micro = buscar_micro(micro)
    frecuencia = int(info_micro["default_samplerate"])
    reconocedor = KaldiRecognizer(modelo, frecuencia, crear_gramatica(validas))
    reconocedor.SetWords(True)

    print(f"Micrófono: {info_micro['name']} ({frecuencia} Hz)")
    print(f"Di '{PALABRA_ACTIVACION}' y una orden. Órdenes: {', '.join(validas)}\n")
    voz.decir("Cero preparado")

    escuchando_hasta = 0
    with sd.RawInputStream(samplerate=frecuencia, blocksize=8000, device=micro,
                           dtype="int16", channels=1, callback=al_recibir_audio):
        while True:
            datos = cola_audio.get()
            if not reconocedor.AcceptWaveform(datos):
                continue
            texto = leer_resultado(reconocedor)
            if texto is None:
                continue

            seguir = True
            if texto == NO_ENTENDIDO:
                voz.decir("No te he entendido")
            else:
                print(f"> {texto}")
                activa = texto.startswith(PALABRA_ACTIVACION)
                orden = texto[len(PALABRA_ACTIVACION):].strip() if activa else texto
                if activa and not orden:
                    voz.decir("¿Sí?")
                    escuchando_hasta = time.time() + SEGUNDOS_ESCUCHA
                elif orden in ORDENES and (activa or time.time() < escuchando_hasta):
                    escuchando_hasta = 0
                    seguir = ejecutar(orden, voz)
                elif time.time() < escuchando_hasta:
                    voz.decir("No te he entendido")
                    escuchando_hasta = 0

            if not seguir:
                return
            vaciar_cola()          # que no se escuche a sí mismo
            reconocedor.Reset()


def main():
    parser = argparse.ArgumentParser(description="Zero - prueba 3")
    parser.add_argument("--lista-micros", action="store_true")
    parser.add_argument("--micro", type=int, default=MICRO)
    parser.add_argument("--sin-voz", action="store_true")
    parser.add_argument("--prueba-voz", action="store_true")
    args = parser.parse_args()

    if args.lista_micros:
        print(sd.query_devices())
        return

    voz = Voz(activa=not args.sin_voz)
    if args.prueba_voz:
        voz.decir("Hola Javier, soy Cero. Esta es mi voz.")
        return

    una_sola_instancia()
    try:
        escuchar(voz, args.micro)
    except KeyboardInterrupt:
        pass
    except Exception as error:
        aviso_ventana(f"Zero se ha detenido por un error:\n{error}")
    print("\nAdiós. No se ha guardado nada.")


if __name__ == "__main__":
    main()
