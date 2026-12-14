# Zero – Asistente de voz privado

Asistente de voz propio para PC y móvil. Funciona **sin Internet**: tu voz no sale de tu equipo.

## Estado
- [x] Prueba 1: voz a texto
- [ ] Prueba 2: «oye cero» + órdenes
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
## Uso de IA
Código generado con ayuda de Claude. La idea, el diseño, las pruebas y las conclusiones son mías.

## Privacidad
Sin conexión a Internet. Ni el audio ni las transcripciones se guardan.