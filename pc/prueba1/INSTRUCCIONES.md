# Zero · Prueba 1: voz a texto en Windows 11

Objetivo: hablar al micrófono del portátil y ver el texto en pantalla, **sin Internet** y **sin guardar nada**.

## 1. Instalar Python
1. Descarga **Python 3.12 (64 bits)** desde https://www.python.org/downloads/windows/
2. En el instalador marca **"Add python.exe to PATH"** y pulsa *Install Now*.
3. Abre **PowerShell** y comprueba: `py --version` (debe salir 3.12.x).

> Vosk 0.3.45 funciona con cualquier Python 3 de 64 bits; elijo 3.12 por ser estable y muy probado.

## 2. Crear la carpeta del proyecto
```powershell
mkdir C:\Zero\prueba1
cd C:\Zero\prueba1
```
Copia ahí `zero_prueba1.py`.

## 3. Crear el entorno virtual (venv) e instalar librerías
El venv aísla las librerías de Zero del resto del sistema.
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install vosk sounddevice
```
Si PowerShell dice que *la ejecución de scripts está deshabilitada*, ejecuta una vez:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y vuelve a activar.

## 4. Descargar el modelo en español
1. Descarga **vosk-model-small-es-0.42** (39 MB, licencia Apache 2.0):
   https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip
2. Descomprímelo dentro de `C:\Zero\prueba1`.
3. Renombra la carpeta `vosk-model-small-es-0.42` a **`modelo`**.

Debe quedar así:
```
C:\Zero\prueba1\
├── zero_prueba1.py
├── .venv\
└── modelo\   (dentro: am, conf, graph, ivector...)
```

## 5. Ejecutar
Con el venv activado:
```powershell
python zero_prueba1.py
```
Habla y verás `... texto provisional` mientras hablas y `> frase final` al terminar. Sal con **Ctrl + C**.

¿No te oye? Mira tus micrófonos y elige uno:
```powershell
python zero_prueba1.py --lista-micros
python zero_prueba1.py --micro 3
```
Revisa también *Configuración > Privacidad > Micrófono* y permite el acceso a apps de escritorio.

## Cómo funciona el código (resumen)
1. **Carga el modelo** de la carpeta `modelo` (es el "diccionario" de voz, local).
2. **Abre el micrófono** con `sounddevice`. Cada trozo de audio se mete en una **cola**.
3. El **bucle principal** saca trozos de la cola y se los da a Vosk (`KaldiRecognizer`).
4. Vosk devuelve un **parcial** (mientras hablas) o un **resultado** (al acabar la frase). Ambos vienen en JSON y solo se imprimen.
5. Nada se escribe en disco: al cerrar, el audio y el texto desaparecen.

## Riesgos y límites
- **Privacidad:** el script no usa Internet ni guarda nada. Las únicas conexiones son la descarga de Python, las librerías (pip) y el modelo, una sola vez.
- **Precisión:** el modelo *small* es ligero y rápido pero falla con ruido, música o palabras raras (nombres de juegos). Si se queda corto, existe `vosk-model-es-0.42` (1,4 GB, más preciso y más lento). Tienes RAM de sobra para probarlo.
- **Micrófono siempre abierto mientras corre:** ciérralo con Ctrl + C cuando no lo uses.
- **Descargas:** baja Python y el modelo solo de las webs oficiales indicadas.
- **Esta prueba solo transcribe.** Aún no detecta "oye cero" ni abre programas: eso es la prueba 2.
