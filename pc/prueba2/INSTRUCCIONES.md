# Zero · Prueba 2: «oye cero» + órdenes

Ahora Zero **solo entiende una lista cerrada de frases**. El ruido, el perro o una conversación no encajan y se descartan, así que no ejecuta nada por error.

## 1. Colocar los archivos
En tu repo, crea `pc\prueba2\` y copia ahí `zero_prueba2.py` y `arrancar_zero.bat`.
Reutiliza el **venv y el modelo de prueba1**: no hace falta descargar nada nuevo.

```
zero-asistente\pc\
├── prueba1\  (.venv, modelo, zero_prueba1.py)
└── prueba2\  (zero_prueba2.py, arrancar_zero.bat)
```

## 2. Instalar la voz (opcional)
Para que Zero te conteste hablando, con las voces de Windows y sin conexión:
```powershell
cd pc\prueba1
.\.venv\Scripts\Activate.ps1
pip install pyttsx3
```
Si no lo instalas, Zero funciona igual y solo escribe las respuestas.

## 3. Probar
```powershell
cd ..\prueba2
python zero_prueba2.py
```
- «oye cero, pon música» → abre Spotify
- «oye cero» → Zero: «¿Sí?» → «sube el volumen» (tienes 6 segundos)
- «oye cero» + algo que no está en la lista → «No te he entendido»
- «sube el volumen» sin «oye cero» → se ignora

Al arrancar te avisa si alguna frase usa una palabra que el modelo no conoce. Lo más probable es que **«spotify»** no esté, y por eso salía «abre el bote». Para eso están las frases «pon música» y «abre música».

## 4. Añadir o cambiar órdenes
Abre `zero_prueba2.py` y edita la tabla `ORDENES`:
```python
"pon música":    ("abrir", "spotify:"),
"abre el juego": ("abrir", "steam://rungameid/730"),
```
- **Juego de Steam:** cambia `730` por el ID del tuyo. Lo ves en la URL de su página de la tienda (`store.steampowered.com/app/ID/...`).
- **Cualquier programa:** pon la ruta del .exe, por ejemplo `("abrir", r"C:\Program Files\Programa\programa.exe")`.
- Usa **palabras normales en español**. Los nombres en inglés o las marcas suelen no estar en el modelo.

## 5. Que arranque solo al encender el portátil
1. Pulsa `Win + R`, escribe `shell:startup` y pulsa Enter.
2. En esa carpeta: clic derecho → Nuevo → Acceso directo → elige `pc\prueba2\arrancar_zero.bat`.
3. Propiedades del acceso directo → Ejecutar: **Minimizada**.

Desde ese momento, al iniciar sesión Zero se queda escuchando en una ventana minimizada, sin abrir VS Code ni escribir nada.

## Ajustes si algo falla
- **Se dispara solo:** sube `CONFIANZA_MINIMA` (por ejemplo, a 0.85).
- **No te hace caso:** bájalo a 0.5 y habla cerca del micro.
- **Cascos G435 apagados al arrancar:** Windows usará otro micrófono. Enciéndelos antes o fija uno con `--micro N` dentro del .bat.

## Riesgos y límites
- Sigue **sin Internet y sin guardar nada**. pyttsx3 usa las voces que ya trae Windows.
- **Micrófono siempre abierto** mientras corre. Ciérralo con Ctrl + C o cerrando la ventana.
- Si cualquiera de casa dice «oye cero» + una orden, Zero la ejecuta. Todavía no distingue tu voz.
- El volumen se cambia simulando las teclas multimedia (un 10 % cada vez). Eso no tiene riesgo.
- Abrir rutas o enlaces con `os.startfile` ejecuta lo que pongas en la tabla, así que pon solo programas tuyos y de confianza.
