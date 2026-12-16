"""
Zero - Prueba 3: voz de calidad (Piper) + arranque automático sin ventana.

Igual que la prueba 2 («oye cero» + lista cerrada de órdenes), pero:
- Habla con Piper, una voz neuronal que funciona sin conexión.
  Si Piper falla, usa la voz Helena de Windows (pyttsx3).
- Puede arrancar oculto con pythonw.exe al iniciar Windows.
- Se apaga diciendo «oye cero, apágate».
- Órdenes del sistema: bloquear, apagar/reiniciar el PC (con confirmación y
  30 s para cancelar), mostrar el escritorio y abrir programas de Windows.
No guarda audio ni texto.

Uso:
    python zero_prueba3.py                 (con ventana, para probar)
    pythonw zero_prueba3.py                (oculto, sin ventana)
    python zero_prueba3.py --lista-micros
    python zero_prueba3.py --prueba-voz    (solo dice una frase y sale)
"""

import os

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
MOSTRAR_DESCARTES = False            # True = enseña en pantalla todo lo que oye y descarta
MICRO = 2                         # None = micrófono por defecto. Pon un número para fijar uno
PASOS_VOLUMEN = 5                    # cada paso son 2 % -> 5 pasos = 10 %

# --- Órdenes del sistema ---
CONFIANZA_PELIGROSAS = 0.85          # apagar/reiniciar piden más seguridad al oírlas
SEGUNDOS_CONFIRMAR = 8               # tiempo para decir «sí» o «no»
RETRASO_APAGADO = 30                 # segundos antes de apagar: da tiempo a «cancela el apagado»

# --- Playlists de Spotify ---
# "nombre que dices" -> código de la playlist.
# El código está en el enlace de compartir, entre "playlist/" y "?":
#   https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M?si=...  ->  37i9dQZF1DXcBWIGoYBM5M
# Se dice: «oye cero, pon <nombre>». Nombres cortos y en español: Vosk no conoce
# casi ninguna palabra en inglés (si no la conoce, avisa al arrancar y la ignora).
PLAYLISTS = {
    "top":       "https://open.spotify.com/playlist/2yogNzUuxz3ufy3GyqxtaJ?si=b5fcc9f7cb6c4129",
    "piano":      "https://open.spotify.com/playlist/4dxOK5gkxSxhWIenOPxh7N?si=c5c1e27fdd014575",
    "dj":   "https://open.spotify.com/playlist/6Y5RJ6TFpx0J0UMZoYMKSe?si=987c2d5cd7e04b17",
}
PLAYLIST_MUSICA = "top"             # la que suena con «pon música»
MODELO_GRANDE_BUSQUEDA = True        # usa el modelo grande de Vosk solo para buscar canciones
SEGUNDOS_BUSQUEDA = 8                # tiempo para decir la canción tras «busca canción»
SEGUNDOS_DICTADO = 12                # tiempo para EMPEZAR a dictar tras «escribe»
SILENCIO_FIN_DICTADO = 2.5           # segundos callado para dar el dictado por terminado
MAX_DICTADO = 90                     # segundos máximos de un dictado
PULSAR_ENTER_DICTADO = False         # True = pulsa Intro después de pegar (p. ej. en chats)
ESPERA_SPOTIFY = 4                   # segundos hasta que Spotify carga la playlist

# --- Órdenes: frase -> (acción, dato) ---
#   "abrir"    -> programa, archivo o enlace (spotify:, steam://rungameid/ID, ruta .exe)
#   "volumen"  -> "subir", "bajar" o "silencio"
#   "playlist" -> nombre de PLAYLISTS (las órdenes «pon <nombre>» se crean solas)
#   "musica"   -> "pausa", "sigue", "siguiente" o "anterior"
#   "buscar"   -> pregunta «¿Qué canción?» y la busca en Spotify (texto libre)
#   "dictar"   -> pregunta «¿Qué escribo?» y pega lo que digas donde esté el cursor
#   "sistema"  -> "bloquear", "apagar", "reiniciar", "cancelar_apagado" o "escritorio"
#   "respuesta"-> True (sí) o False (no): solo sirve cuando Zero pide confirmación
#   "modo"     -> nombre de MODOS (más abajo): abre varias cosas a la vez
#   "salir"    -> apaga Zero
# Si Vosk no conoce alguna palabra de una frase, avisa al arrancar y la ignora.
ORDENES = {
    "abre spotify":      ("abrir", "spotify:"),
    "abre música":       ("abrir", "spotify:"),
    "pon música":        ("playlist", PLAYLIST_MUSICA),
    "busca canción":     ("buscar", None),
    "pon canción":       ("buscar", None),
    "escribe":           ("dictar", None),
    "dicta":             ("dictar", None),
    "toma nota":         ("dictar", None),
    "pausa":             ("musica", "pausa"),
    "para la música":    ("musica", "pausa"),
    "sigue":             ("musica", "sigue"),
    "siguiente canción": ("musica", "siguiente"),
    "canción anterior":  ("musica", "anterior"),
    "sube el volumen":   ("volumen", "subir"),
    "baja el volumen":   ("volumen", "bajar"),
    "silencio":          ("volumen", "silencio"),
    "abre el juego":     ("abrir", "steam://rungameid/730"),   # cambia 730 por tu juego
    "apágate":           ("salir", None),
    "para de":           ("salir", None),   # así suele oír Vosk «apágate»
    "para de escuchar":  ("salir", None),
    "adiós":             ("salir", None),

    # --- Sistema ---
    # Apagar/reiniciar DESACTIVADO por decisión de Javier (17/12). Para volver a
    # activarlo, quita el «# » de esas líneas y de las respuestas «sí/no» de abajo.
    "bloquea el ordenador":      ("sistema", "bloquear"),
    "bloquea el portátil":       ("sistema", "bloquear"),
    # "apaga el ordenador":        ("sistema", "apagar"),
    # "apaga el portátil":         ("sistema", "apagar"),
    # "reinicia el ordenador":     ("sistema", "reiniciar"),
    # "reinicia el portátil":      ("sistema", "reiniciar"),
    # "cancela el apagado":        ("sistema", "cancelar_apagado"),
    # "no apagues":                ("sistema", "cancelar_apagado"),
    "muestra el escritorio":     ("sistema", "escritorio"),
    "minimiza todo":             ("sistema", "escritorio"),
    "sube mucho el volumen":     ("volumen", "subir_mucho"),
    "baja mucho el volumen":     ("volumen", "bajar_mucho"),
    "quita el silencio":         ("volumen", "silencio"),   # la tecla silencio alterna

    # --- Programas de Windows ---
    "abre el navegador":         ("abrir", "msedge"),        # cambia por "chrome" o "firefox"
    "abre la calculadora":       ("abrir", "calc"),
    "abre el bloc de notas":     ("abrir", "notepad"),
    "abre el explorador":        ("abrir", "explorer"),
    "abre mis documentos":       ("abrir", os.path.expanduser("~/Documents")),
    "abre las descargas":        ("abrir", os.path.expanduser("~/Downloads")),
    "abre la configuración":     ("abrir", "ms-settings:"),
    "abre el administrador de tareas": ("abrir", "taskmgr"),
    "abre steam":                ("abrir", "steam:"),

    # --- Respuestas a «¿Seguro?» ---
    # "sí":                ("respuesta", True),
    # "vale":              ("respuesta", True),
    # "no":                ("respuesta", False),
    # "cancela":           ("respuesta", False),
}
ORDENES_PELIGROSAS = {"apagar", "reiniciar"}
for _nombre in PLAYLISTS:
    ORDENES[f"pon {_nombre}"] = ("playlist", _nombre)
    ORDENES[f"pon playlist {_nombre}"] = ("playlist", _nombre)
    ORDENES[f"pon la playlist {_nombre}"] = ("playlist", _nombre)

# --- Páginas web: "frase que dices" -> dirección ---
# Se abren en tu navegador predeterminado. Vosk no conoce muchas palabras en
# inglés ("github", "youtube"...): si no la conoce, avisa al arrancar y la ignora.
# En ese caso usa un nombre en español, como "abre los vídeos".
WEBS = {
    "abre youtube":           "https://www.youtube.com",
    "abre los vídeos":        "https://www.youtube.com",
    "abre el correo":         "https://mail.google.com",
    "abre github":            "https://github.com/Sluginn",
    "abre el repositorio":    "https://github.com/Sluginn/zero-asistente",
    "abre el traductor":      "https://www.deepl.com/translator",
    "abre el diccionario":    "https://dle.rae.es",
    "abre el aula virtual":   "https://aula.iesjulioverne.es/my/",   # la web de tu instituto
}
for _frase, _web in WEBS.items():
    if "PEGA_AQUI" not in _web:
        ORDENES[_frase] = ("abrir", _web)

# --- Modos: «oye cero, modo <nombre>» abre varias cosas a la vez ---
#   "abrir"    -> lista de webs, programas o carpetas
#   "playlist" -> nombre de PLAYLISTS que se pone después, o None para ninguna
#   "decir"    -> lo que contesta Zero
MODOS = {
    "estudio": {
        "abrir": [
            "https://developer.mozilla.org/es/",       # MDN: HTML, CSS y JavaScript
            "https://www.w3schools.com/",
            "https://github.com/Sluginn",
            "https://aula.iesjulioverne.es/my/",
            "https://drive.google.com/drive/u/1/my-drive",
            # "code",                                   # Visual Studio Code
        ],
        "playlist": "piano",          # p. ej. "piano" para estudiar con música
        "decir": "Modo estudio. A por ello",
    },
     "descanso": {
         "abrir": [
            "https://www.youtube.com",
            "https://twitch.com"
         ],
         "playlist": "top",
         "decir": "Modo descanso",
     },
}
for _nombre in MODOS:
    ORDENES[f"pon modo {_nombre}"] = ("modo", _nombre)
    ORDENES[f"modo {_nombre}"] = ("modo", _nombre)
    ORDENES[f"activa el modo {_nombre}"] = ("modo", _nombre)

# ============================================================================

import argparse
import ctypes
import json
import os
import queue
import sys
import time
from pathlib import Path
from urllib.parse import quote

import numpy as np
import sounddevice as sd
from vosk import KaldiRecognizer, Model, SetLogLevel

CARPETA = Path(__file__).resolve().parent
CARPETA_VOZ = CARPETA / "voz"
CARPETAS_MODELO = [CARPETA / "modelo", CARPETA.parent / "prueba1" / "modelo"]
CARPETA_MODELO_GRANDE = CARPETA.parent / "prueba1" / "modelo_grande"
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


# Teclas multimedia de Windows: las entiende Spotify aunque esté minimizado.
TECLA_PLAY_PAUSA = 0xB3
TECLA_SIGUIENTE = 0xB0
TECLA_ANTERIOR = 0xB1


def ventana_spotify():
    """(identificador, título) de la ventana de Spotify, o (None, None) si no está abierto.
    Si suena algo, el título es «Artista - Canción»; si está parado, empieza por «Spotify».
    Solo lee el título en este PC: no se conecta a nada."""
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    encontrados = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def revisar(hwnd, _):
        largo = user32.GetWindowTextLengthW(hwnd)
        if largo == 0:
            return True
        clase = ctypes.create_unicode_buffer(256)
        user32.GetClassNameW(hwnd, clase, 256)
        if not clase.value.startswith("Chrome_WidgetWin"):
            return True
        pid = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        proceso = kernel32.OpenProcess(0x1000, False, pid.value)  # solo consultar nombre
        if not proceso:
            return True
        ruta = ctypes.create_unicode_buffer(512)
        tam = ctypes.c_ulong(512)
        kernel32.QueryFullProcessImageNameW(proceso, 0, ruta, ctypes.byref(tam))
        kernel32.CloseHandle(proceso)
        if ruta.value.lower().endswith("spotify.exe"):
            titulo = ctypes.create_unicode_buffer(largo + 1)
            user32.GetWindowTextW(hwnd, titulo, largo + 1)
            encontrados.append((hwnd, titulo.value))
        return True

    user32.EnumWindows(revisar, 0)
    return encontrados[0] if encontrados else (None, None)


def esta_sonando():
    _, titulo = ventana_spotify()
    print(f"(título de Spotify: {titulo!r})")
    return titulo is not None and not titulo.startswith("Spotify")


def poner_playlist(nombre, voz):
    codigo = PLAYLISTS.get(nombre, "")
    if "playlist/" in codigo:            # vale pegar el enlace entero
        codigo = codigo.split("playlist/")[1].split("?")[0]
    if not codigo or "PEGA_AQUI" in codigo:
        uri = "spotify:"                 # sin código: solo abre Spotify
        print(f"(la playlist '{nombre}' no tiene código todavía)")
    else:
        uri = f"spotify:playlist:{codigo}"
    if esta_sonando():
        pulsar_tecla(TECLA_PLAY_PAUSA, 1)   # para lo que suena antes de cambiar
    try:
        os.startfile(uri)
    except OSError:
        voz.decir("No he podido abrir Spotify")
        return
    voz.decir(f"Poniendo {nombre}")
    time.sleep(ESPERA_SPOTIFY)
    if esta_sonando():
        return
    # La tecla Play seguiría con lo que sonaba antes. Por eso se pulsa el botón
    # verde grande de la playlist, como harías tú con el ratón.
    if not pulsar_boton_play():
        print("(no encuentro el botón de la playlist: uso la tecla Play)")
        pulsar_tecla(TECLA_PLAY_PAUSA, 1)


def boton_playlist(nombre, ancho):
    # El verde de la playlist mide ~71 px; el de la barra de abajo ~40.
    return nombre.startswith(("reproducir", "play")) and ancho >= 50


def boton_mejor_resultado(nombre, ancho):
    # En la búsqueda, el botón verde del «Mejor resultado» se llama solo «Reproducir».
    return nombre in ("reproducir", "play") and ancho >= 50


def boton_cancion(nombre, ancho):
    # Cada canción tiene un botón «Reproducir <título> de <artista>».
    return nombre.startswith(("reproducir ", "play ")) and " de " in nombre


def pulsar_boton_play(es_valido=boton_playlist, el_primero=False, el_de_arriba=False):
    """Busca en la ventana de Spotify los botones «Reproducir»/«Play» que cumplan
    es_valido y pulsa el más grande (o el primero de la página si el_primero).
    Usa la accesibilidad de Windows (la de los lectores de pantalla): todo en local."""
    try:
        from pywinauto import Desktop
    except ImportError:
        print("(falta pywinauto: pip install pywinauto)")
        return False
    hwnd, _ = ventana_spotify()
    if hwnd is None:
        return False
    try:
        ventana = Desktop(backend="uia").window(handle=hwnd)
        # La primera vez Spotify tarda en enseñar sus botones a Windows: reintenta.
        for intento in range(4):
            candidatos = []
            for boton in ventana.descendants(control_type="Button"):
                nombre = boton.window_text().strip().lower()
                r = boton.rectangle()
                if es_valido(nombre, r.width()):
                    candidatos.append((r.width() * r.height(), nombre, boton, r.top))
            if candidatos:
                break
            time.sleep(1.5)
        if not candidatos:
            return False
        if el_primero:
            area, nombre, boton, _ = candidatos[0]
        elif el_de_arriba:
            area, nombre, boton, _ = min(candidatos, key=lambda c: c[3])
        else:
            area, nombre, boton, _ = max(candidatos, key=lambda c: c[0])
        print(f"(pulso el botón '{nombre}')")
        try:
            boton.invoke()
        except Exception:
            boton.click_input()
        return True
    except Exception as error:
        print(f"(error buscando el botón: {error})")
        return False


# --- Dictado -------------------------------------------------------------------
# Palabras que dices y el signo que se escribe (las largas primero).
SIGNOS_DICTADO = [
    (" punto y aparte", ".\n"),
    (" punto y coma", ";"),
    (" dos puntos", ":"),
    (" coma", ","),
    (" punto", "."),
    (" abre interrogación", " ¿"),
    (" cierra interrogación", "?"),
    (" interrogación", "?"),
    (" exclamación", "!"),
    (" nueva línea", "\n"),
]


def preparar_dictado(texto):
    texto = " " + texto.strip()
    for palabra, signo in SIGNOS_DICTADO:
        texto = texto.replace(palabra, signo)
    texto = texto.replace("¿ ", "¿").replace("\n ", "\n").strip()
    # Mayúscula al principio y después de . ? ! ¿ o salto de línea.
    resultado, mayuscula = [], True
    for letra in texto:
        if mayuscula and letra.isalpha():
            letra, mayuscula = letra.upper(), False
        elif letra in ".?!¿\n":
            mayuscula = True
        resultado.append(letra)
    return "".join(resultado)


def copiar_al_portapapeles(texto):
    """Pone el texto en el portapapeles de Windows y lo marca para que NO se guarde
    en el historial (Windows + V) ni se sincronice con la nube."""
    from ctypes import wintypes
    user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
    kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalLock.restype = wintypes.LPVOID
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    user32.SetClipboardData.restype = wintypes.HANDLE
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user32.RegisterClipboardFormatW.restype = wintypes.UINT
    user32.RegisterClipboardFormatW.argtypes = [wintypes.LPCWSTR]

    def poner(formato, datos_bytes):
        memoria = kernel32.GlobalAlloc(0x0002, len(datos_bytes))   # GMEM_MOVEABLE
        puntero = kernel32.GlobalLock(memoria)
        ctypes.memmove(puntero, datos_bytes, len(datos_bytes))
        kernel32.GlobalUnlock(memoria)
        user32.SetClipboardData(formato, memoria)

    for _ in range(10):                  # otro programa puede tenerlo ocupado un instante
        if user32.OpenClipboard(None):
            break
        time.sleep(0.05)
    else:
        return False
    try:
        user32.EmptyClipboard()
        poner(13, (texto + "\0").encode("utf-16-le"))             # CF_UNICODETEXT
        # Marcas de privacidad que respeta Windows 10/11.
        poner(user32.RegisterClipboardFormatW("ExcludeClipboardContentFromMonitorProcessing"), b"\0")
        cero = (0).to_bytes(4, "little")
        poner(user32.RegisterClipboardFormatW("CanIncludeInClipboardHistory"), cero)
        poner(user32.RegisterClipboardFormatW("CanUploadToCloudClipboard"), cero)
        return True
    finally:
        user32.CloseClipboard()


def dictar(texto, voz):
    texto = preparar_dictado(texto)
    if not copiar_al_portapapeles(texto):
        voz.decir("No he podido usar el portapapeles")
        return
    # Ctrl + V: pega donde tengas el cursor.
    user32 = ctypes.windll.user32
    user32.keybd_event(0x11, 0, 0, 0)
    user32.keybd_event(0x56, 0, 0, 0)
    user32.keybd_event(0x56, 0, 2, 0)
    user32.keybd_event(0x11, 0, 2, 0)
    if PULSAR_ENTER_DICTADO:
        time.sleep(0.1)
        pulsar_tecla(0x0D, 1)
    print(f"Zero: escrito -> {texto!r}")


def buscar_cancion(texto, voz):
    """Abre la búsqueda de Spotify y pone la primera canción que salga.
    Solo se envía a Spotify lo que has dicho, igual que si lo escribieras en su buscador."""
    voz.decir(f"Buscando {texto}")
    try:
        os.startfile("spotify:search:" + quote(texto))
    except OSError:
        voz.decir("No he podido abrir Spotify")
        return
    time.sleep(ESPERA_SPOTIFY)
    # El «Mejor resultado» tiene el botón verde grande (~60 px), pero el botón que
    # aparece sobre la carátula de cada fila mide casi lo mismo. Por eso se elige
    # el botón grande que está más arriba en la pantalla: el del mejor resultado.
    # Primero busca el botón «Reproducir» a secas; si no aparece, el grande más arriba.
    if not (pulsar_boton_play(boton_mejor_resultado, el_de_arriba=True)
            or pulsar_boton_play(boton_playlist, el_de_arriba=True)):
        voz.decir("No he encontrado esa canción")


def control_musica(accion):
    sonando = esta_sonando()
    if accion == "pausa" and sonando:
        pulsar_tecla(TECLA_PLAY_PAUSA, 1)
    elif accion == "sigue" and not sonando:
        pulsar_tecla(TECLA_PLAY_PAUSA, 1)
    elif accion == "siguiente":
        pulsar_tecla(TECLA_SIGUIENTE, 1)
    elif accion == "anterior":
        pulsar_tecla(TECLA_ANTERIOR, 1)
    print(f"Zero: música -> {accion}")


def accion_sistema(accion, voz):
    """Órdenes de Windows. Todo local: usa funciones del propio sistema."""
    if accion == "bloquear":
        voz.decir("Bloqueando")
        ctypes.windll.user32.LockWorkStation()
    elif accion in ("apagar", "reiniciar"):
        opcion = "/s" if accion == "apagar" else "/r"
        # shutdown con retraso: se puede cancelar con «cancela el apagado» o «shutdown /a».
        codigo = os.system(f"shutdown {opcion} /t {RETRASO_APAGADO}")
        if codigo == 0:
            verbo = "Apago" if accion == "apagar" else "Reinicio"
            voz.decir(f"{verbo} en {RETRASO_APAGADO} segundos. Di cancela el apagado para pararlo")
        else:
            voz.decir("No he podido hacerlo")
    elif accion == "cancelar_apagado":
        codigo = os.system("shutdown /a")
        voz.decir("Apagado cancelado" if codigo == 0 else "No había ningún apagado pendiente")
    elif accion == "escritorio":
        # Windows + D
        user32 = ctypes.windll.user32
        user32.keybd_event(0x5B, 0, 0, 0)
        user32.keybd_event(0x44, 0, 0, 0)
        user32.keybd_event(0x44, 0, 2, 0)
        user32.keybd_event(0x5B, 0, 2, 0)
    print(f"Zero: sistema -> {accion}")


def activar_modo(nombre, voz):
    modo = MODOS[nombre]
    voz.decir(modo.get("decir") or f"Modo {nombre}")
    fallos = 0
    for cosa in modo.get("abrir", []):
        if "PEGA_AQUI" in cosa:
            continue
        try:
            os.startfile(cosa)
        except OSError:
            print(f"(no he podido abrir {cosa})")
            fallos += 1
        time.sleep(0.7)                   # que el navegador no se atasque con todas a la vez
    if modo.get("playlist"):
        time.sleep(1)
        poner_playlist(modo["playlist"], voz)
    if fallos:
        voz.decir(f"No he podido abrir {fallos} cosas")


def ejecutar(frase, voz):
    """Ejecuta la orden. Devuelve False si hay que apagar Zero."""
    tipo, dato = ORDENES[frase]
    if tipo == "abrir":
        try:
            os.startfile(dato)
            voz.decir("Hecho")
        except OSError:
            voz.decir("No he podido abrirlo")
    elif tipo == "modo":
        activar_modo(dato, voz)
    elif tipo == "playlist":
        poner_playlist(dato, voz)
    elif tipo == "musica":
        control_musica(dato)
    elif tipo == "volumen":
        teclas = {"subir": (0xAF, PASOS_VOLUMEN), "bajar": (0xAE, PASOS_VOLUMEN),
                  "subir_mucho": (0xAF, PASOS_VOLUMEN * 3), "bajar_mucho": (0xAE, PASOS_VOLUMEN * 3),
                  "silencio": (0xAD, 1)}
        pulsar_tecla(*teclas[dato])
        print(f"Zero: volumen -> {dato}")
    elif tipo == "sistema":
        accion_sistema(dato, voz)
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


def crear_gramatica(validas, con_activacion=True):
    """Dos listas: una para el modo normal (todo empieza por «oye cero») y otra
    corta para cuando Zero ya te está escuchando (tras «¿Sí?» o «¿Seguro?»)."""
    if con_activacion:
        gramatica = [PALABRA_ACTIVACION] + [f"{PALABRA_ACTIVACION} {f}" for f in validas]
    else:
        gramatica = list(validas)
    gramatica.append("[unk]")
    return json.dumps(gramatica, ensure_ascii=False)


def leer_resultado(reconocedor):
    """Devuelve (texto, confianza), o (None, 0) si no hay nada útil."""
    datos = json.loads(reconocedor.Result())
    texto = datos.get("text", "").strip()
    palabras = datos.get("result", [])
    if "[unk]" in texto:
        return (NO_ENTENDIDO, 0) if texto.startswith(PALABRA_ACTIVACION) else (None, 0)
    if not texto or not palabras:
        return None, 0
    confianza = min(p.get("conf", 0) for p in palabras)
    if confianza < CONFIANZA_MINIMA:
        if MOSTRAR_DESCARTES:
            print(f"(descartado por baja confianza {confianza:.2f}: {texto})")
        return None, 0
    return texto, confianza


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
    # Modo normal: solo frases que empiezan por «oye cero».
    rec_normal = KaldiRecognizer(modelo, frecuencia, crear_gramatica(validas))
    rec_normal.SetWords(True)
    # Modo escucha (tras «¿Sí?» o «¿Seguro?»): órdenes sueltas, unos segundos.
    rec_corto = KaldiRecognizer(modelo, frecuencia, crear_gramatica(validas, False))
    rec_corto.SetWords(True)
    # Para buscar canciones (texto libre) el modelo grande entiende mucho mejor.
    # Con la lista cerrada de órdenes se sigue usando el pequeño, que es el que la respeta.
    modelo_libre = modelo
    if MODELO_GRANDE_BUSQUEDA and (CARPETA_MODELO_GRANDE / "conf").exists():
        print("Cargando modelo grande para las búsquedas (tarda un poco)...")
        modelo_libre = Model(str(CARPETA_MODELO_GRANDE))
    libre = KaldiRecognizer(modelo_libre, frecuencia)

    print(f"Micrófono: {info_micro['name']} ({frecuencia} Hz)")
    print(f"Di '{PALABRA_ACTIVACION}' y una orden. Órdenes: {', '.join(validas)}\n")
    voz.decir("Cero preparado")

    escuchando_hasta = 0
    buscando_hasta = 0
    modo_libre = "buscar"     # "buscar" (canción) o "dictar"
    dictado_partes, ultima_voz, ultimo_parcial, dictado_inicio = [], 0, "", 0
    pendiente = None          # orden peligrosa esperando «sí» o «no»
    pendiente_hasta = 0
    with sd.RawInputStream(samplerate=frecuencia, blocksize=8000, device=micro,
                           dtype="int16", channels=1, callback=al_recibir_audio):
        while True:
            datos = cola_audio.get()

            # Dictado: junta frases hasta que te callas SILENCIO_FIN_DICTADO segundos.
            if buscando_hasta and modo_libre == "dictar":
                ahora = time.time()
                if libre.AcceptWaveform(datos):
                    trozo = json.loads(libre.Result()).get("text", "").strip()
                    if trozo:
                        dictado_partes.append(trozo)
                        print(f"> (dictar) {trozo}")
                        ultima_voz = ahora
                else:
                    parcial = json.loads(libre.PartialResult()).get("partial", "")
                    if parcial and parcial != ultimo_parcial:
                        ultima_voz = ahora          # sigues hablando
                    ultimo_parcial = parcial
                terminado = (ultima_voz and ahora - ultima_voz > SILENCIO_FIN_DICTADO) \
                    or ahora - dictado_inicio > MAX_DICTADO
                if terminado:
                    final = json.loads(libre.FinalResult()).get("text", "").strip()
                    if final:
                        dictado_partes.append(final)
                    buscando_hasta = 0
                    if dictado_partes:
                        dictar(" ".join(dictado_partes), voz)
                    else:
                        voz.decir("No he oído nada")
                elif not ultima_voz and ahora > buscando_hasta:
                    buscando_hasta = 0
                    voz.decir("No he oído nada")
                if not buscando_hasta:
                    vaciar_cola()
                    rec_normal.Reset(); rec_corto.Reset()
                continue

            # Búsqueda de canción: texto libre unos segundos tras «busca canción».
            if buscando_hasta:
                if time.time() > buscando_hasta:
                    buscando_hasta = 0
                    voz.decir("No he oído la canción" if modo_libre == "buscar" else "No he oído nada")
                elif libre.AcceptWaveform(datos):
                    texto = json.loads(libre.Result()).get("text", "").strip()
                    if texto:
                        print(f"> ({modo_libre}) {texto}")
                        buscando_hasta = 0
                        if modo_libre == "buscar":
                            buscar_cancion(texto, voz)
                        else:
                            dictar(texto, voz)
                if not buscando_hasta:
                    vaciar_cola()
                    rec_normal.Reset(); rec_corto.Reset()
                continue

            if pendiente and time.time() > pendiente_hasta:
                pendiente = None
                voz.decir("No he oído respuesta. No hago nada")
                vaciar_cola()
                rec_normal.Reset(); rec_corto.Reset()
                continue

            en_escucha = pendiente or time.time() < escuchando_hasta
            reconocedor = rec_corto if en_escucha else rec_normal
            if not reconocedor.AcceptWaveform(datos):
                continue
            texto, confianza = leer_resultado(reconocedor)
            if texto is None:
                continue
            if not en_escucha and texto != NO_ENTENDIDO and not texto.startswith(PALABRA_ACTIVACION):
                if MOSTRAR_DESCARTES:
                    print(f"(sin «{PALABRA_ACTIVACION}»: {texto})")
                continue

            seguir = True
            if texto == NO_ENTENDIDO:
                voz.decir("No te he entendido")
            else:
                print(f"> {texto}")
                activa = texto.startswith(PALABRA_ACTIVACION)
                orden = texto[len(PALABRA_ACTIVACION):].strip() if activa else texto
                tipo = ORDENES[orden][0] if orden in ORDENES else None
                if tipo == "respuesta":
                    # «sí»/«no» solo cuentan si Zero acaba de preguntar «¿Seguro?».
                    if pendiente:
                        accion, pendiente = pendiente, None
                        if ORDENES[orden][1]:
                            accion_sistema(accion, voz)
                        else:
                            voz.decir("Vale, no hago nada")
                elif activa and not orden:
                    voz.decir("¿Sí?")
                    escuchando_hasta = time.time() + SEGUNDOS_ESCUCHA
                elif orden in ORDENES and (activa or time.time() < escuchando_hasta):
                    escuchando_hasta = 0
                    if tipo == "sistema" and ORDENES[orden][1] in ORDENES_PELIGROSAS:
                        if confianza < CONFIANZA_PELIGROSAS:
                            print(f"(orden peligrosa con poca confianza {confianza:.2f}: ignorada)")
                        else:
                            pendiente = ORDENES[orden][1]
                            pendiente_hasta = time.time() + SEGUNDOS_CONFIRMAR
                            verbo = "apagar" if pendiente == "apagar" else "reiniciar"
                            voz.decir(f"¿Seguro que quieres {verbo} el ordenador? Di sí o no")
                        vaciar_cola()
                        rec_normal.Reset(); rec_corto.Reset()
                        continue
                    if tipo in ("buscar", "dictar"):
                        modo_libre = tipo
                        voz.decir("¿Qué canción?" if tipo == "buscar" else "¿Qué escribo?")
                        vaciar_cola()
                        libre.Reset()
                        espera = SEGUNDOS_BUSQUEDA if tipo == "buscar" else SEGUNDOS_DICTADO
                        buscando_hasta = time.time() + espera
                        dictado_partes, ultima_voz, ultimo_parcial = [], 0, ""
                        dictado_inicio = time.time()
                        continue
                    seguir = ejecutar(orden, voz)
                elif time.time() < escuchando_hasta:
                    voz.decir("No te he entendido")
                    escuchando_hasta = 0

            if not seguir:
                return
            vaciar_cola()          # que no se escuche a sí mismo
            rec_normal.Reset(); rec_corto.Reset()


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
