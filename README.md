# Zero – Asistente de voz privado

Asistente de voz propio para PC y móvil. Funciona **sin Internet**: tu voz no sale de tu equipo.

## Estado
- [x] Prueba 1: voz a texto
- [x] Prueba 2: «oye cero» + órdenes
- [ ] Prueba 3: arranque automático con Windows
- [ ] App Android

## Prueba 1: voz a texto

### Lo que yo creo que hace
-Detecta el microfono default del dispositivo y lo ejecuta como principal.
-Empieza a escuchar lo que tu dices a traves que tu microfono y este lo transcribe a texto simultaneamente.
-Realiza un estudio entre lo que ha interpretado y busca darle una correlacion para que tenga sentido.
### Lo que hace realmente
- Abre el micrófono con `sounddevice` y envía el audio por trozos a Vosk.
- Vosk lo convierte en texto en local usando un modelo descargado.
- Muestra el texto en pantalla y no guarda ni audio ni texto.

### Resultados
- Con el modelo pequeño acierta poco en frases libres.
- Con silencio o ruido (mi perro ladrando) se inventa frases.
- Reconoce bien «oye cero».

### Lo que he aprendido
-Lo que mas me ha sorprendido es que a tarves de sonidos (como un perro ladrando) sea capaz de sacar algo, aunque este mal, y luego a la par, le cueste interpretar palabras dichas por ti mismo cuando vas un poco rapido o te alejas lo minimo.

## Prueba 2: «oye cero» + órdenes

### Lo que yo creo que hace
-El modelo empieza a procesar al escuchar "oye cero", al igual que los asistentes de google o iphone al escuchar "ok google" o "oye siri".
-Hemos vuelto a poner el modelo 'pequeño', por lo que se supone que debe procesar peor las frases, pero como hemos empleado listas cerradas, mantendra un ratio de acierto superior.
### Lo que hace realmente
- Vosk solo puede elegir entre una **lista cerrada de frases**. Todo lo demás lo marca como `[unk]` y lo descarta.
- Solo ejecuta una orden si la confianza es de 0.70 o más.
- Las órdenes están en la tabla `ORDENES` (frase → acción): abrir Spotify, controlar el volumen y abrir un juego de Steam con `steam://rungameid/ID`.
- `arrancar_zero.bat` lo lanza con doble clic, sin abrir VS Code.

### Resultados
- Con el modelo pequeño reconoce todas las órdenes, aunque hable flojo.
- El modelo grande (1,4 GB) **ignora la lista cerrada** y se inventa frases.
- El ruido ya no dispara órdenes.

### Lo que he aprendido
-La primera vez que se ha ejecutado el comando "oye cero abre spotify", me ha sorpendido, pensaba que iba a tardar más en funcionar.
-Al funcionar por listas cerradas, no es capaz de interpretar frases o palabras no denominadas previamente, sin embargo, para uso personal, mas que suficiente, asi se evitan malentendidos también.
### Limitaciones
- Cualquiera que diga «oye cero» puede darle órdenes, porque aún no reconoce mi voz.
- El micrófono queda abierto mientras Zero está en marcha.

## Prueba 3: voz de calidad y arranque automático

### Lo que yo creo que hace
-Implementamos un modelo de voz a nuestro gusto para asi sentirnos mas comodos con nuestro asistente.

### Lo que hace realmente
- Responde con una voz neuronal (Piper, `es_ES-sharvard-medium`, hablante masculino) que funciona sin Internet. Si falla, usa la voz Helena de Windows.

### Resultados
- Tras reiniciar el portátil, Zero arranca solo, dice «Zero preparado» y abre Spotify con «oye zero, abre Spotify».
- Voces probadas en mis cascos inalámbricos G435:
  - `davefx-medium`: robótica y se traba («esta re mi voz»). Descartada.
  - `carlfm-x_low`: suena a Rajoy. Guardada por si algún día le doy un tono humorístico.
  - `es_MX-claude-high` y `mls`: no me convencen. Descartadas.
  - `sharvard-medium`: pronuncia bien en las dos versiones, la masculina y la femenina. **Elegida: masculina.**
- Al principio se cortaban el inicio y el final de las frases: los cascos tardan en "despertar". Se solucionó añadiendo 300 ms de silencio y reproduciendo cada frase en un solo bloque.
- «Zero» se pronunciaba «cer»; escribiéndolo como «Cero» lo dice bien.
- Error típico: cambiar el `.py` con Zero en marcha no sirve, hay que pararlo y volver a abrirlo.

### Lo que he aprendido
-Añadir librerias de voces de piper, incluso mas adelante de kokoro o xtts.
-Programar una tarea para el inicio del sistema.

### Limitaciones
- La voz se descarga una vez (unos 60 MB) y no se sube a GitHub.
- El micrófono está abierto desde que inicio sesión hasta que apago Zero.
- Sigue sin reconocer mi voz: cualquiera puede darle órdenes.
- Al no tener ventana, los errores leves no se ven.

## Uso de IA
Código generado con ayuda de Claude. La idea, el diseño, las pruebas y las conclusiones son mías.

## Privacidad
Sin conexión a Internet. Ni el audio ni las transcripciones se guardan.