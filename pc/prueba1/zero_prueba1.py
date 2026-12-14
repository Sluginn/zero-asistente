"""
Zero - Prueba 1: voz a texto, sin conexión.

Escucha el micrófono y muestra en pantalla lo que dices.
- Funciona sin Internet (usa el modelo Vosk guardado en tu PC).
- No guarda audio ni texto: todo se procesa en memoria y se descarta.

Uso:
    python zero_prueba1.py                 -> escucha con el micrófono por defecto
    python zero_prueba1.py --lista-micros  -> muestra los micrófonos disponibles
    python zero_prueba1.py --micro 3       -> usa el micrófono número 3
Para salir: Ctrl + C
"""

import argparse
import json
import queue
import sys
from pathlib import Path

import sounddevice as sd
from vosk import KaldiRecognizer, Model, SetLogLevel

# Carpeta del modelo: "modelo" junto a este archivo.
CARPETA_MODELO = Path(__file__).resolve().parent / "modelo"

# Cola donde el micrófono deja los trozos de audio para que el bucle principal los lea.
cola_audio = queue.Queue()


def al_recibir_audio(datos, frames, tiempo, estado):
    """Se llama sola cada vez que el micrófono tiene un trozo de audio nuevo."""
    if estado:
        print(f"[aviso micrófono] {estado}", file=sys.stderr)
    cola_audio.put(bytes(datos))


def main():
    parser = argparse.ArgumentParser(description="Zero - prueba 1: voz a texto")
    parser.add_argument("--lista-micros", action="store_true", help="muestra los micrófonos y sale")
    parser.add_argument("--micro", type=int, default=None, help="número del micrófono a usar")
    args = parser.parse_args()

    if args.lista_micros:
        print(sd.query_devices())
        return

    if not (CARPETA_MODELO / "am").exists() and not (CARPETA_MODELO / "conf").exists():
        print(f"No encuentro el modelo en: {CARPETA_MODELO}")
        print("Descomprime vosk-model-small-es-0.42 y renombra la carpeta a 'modelo'.")
        sys.exit(1)

    SetLogLevel(-1)  # oculta los mensajes técnicos de Vosk
    print("Cargando modelo...")
    modelo = Model(str(CARPETA_MODELO))

    # Usamos la frecuencia de muestreo que el micrófono soporta por defecto.
    info_micro = sd.query_devices(args.micro, "input")
    frecuencia = int(info_micro["default_samplerate"])
    reconocedor = KaldiRecognizer(modelo, frecuencia)

    print(f"Micrófono: {info_micro['name']} ({frecuencia} Hz)")
    print("Habla. Pulsa Ctrl + C para salir.\n")

    try:
        with sd.RawInputStream(
            samplerate=frecuencia,
            blocksize=8000,
            device=args.micro,
            dtype="int16",
            channels=1,
            callback=al_recibir_audio,
        ):
            while True:
                datos = cola_audio.get()
                if reconocedor.AcceptWaveform(datos):
                    # Frase terminada: Vosk devuelve el texto definitivo.
                    texto = json.loads(reconocedor.Result()).get("text", "")
                    if texto:
                        print(f"\r{' ' * 80}\r> {texto}")
                else:
                    # Frase a medias: texto provisional que se va corrigiendo.
                    parcial = json.loads(reconocedor.PartialResult()).get("partial", "")
                    if parcial:
                        print(f"\r... {parcial[:76]}", end="", flush=True)
    except KeyboardInterrupt:
        print("\nAdiós. No se ha guardado nada.")


if __name__ == "__main__":
    main()
