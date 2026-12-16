# Zero: órdenes del sistema

El archivo sustituye a `pc/prueba3/zero_prueba3.py`. La versión anterior está guardada en esta carpeta como `zero_prueba3_antes_sistema.py` (y en git, commit b01c02b).

## Cómo probarlo

1. Si Zero está en marcha (oculto), páralo con `parar_zero.bat` o diciendo «oye cero, adiós».
2. En VS Code, en la terminal:
   ```
   cd C:\projects\zero-asistente\pc\prueba3
   ..\prueba1\.venv\Scripts\activate
   python zero_prueba3.py
   ```
3. Fíjate en los `[aviso]` del principio: son frases con palabras que Vosk no conoce y que se ignoran. Dime cuáles salen.

## Órdenes nuevas (todas empiezan por «oye cero»)

| Dices | Hace |
|---|---|
| bloquea el ordenador / portátil | Bloquea Windows (como Windows + L) |
| muestra el escritorio / minimiza todo | Windows + D |
| sube / baja mucho el volumen | 30 % de golpe |
| quita el silencio | Vuelve a activar el sonido |
| abre el navegador / la calculadora / el bloc de notas / el explorador | Abre ese programa |
| abre mis documentos / las descargas / la configuración / el administrador de tareas / steam | Abre esa carpeta o programa |
| apaga el ordenador / reinicia el ordenador | Pregunta «¿Seguro?». Di «sí» o «vale» en 8 segundos |
| cancela el apagado / no apagues | Cancela el apagado pendiente |

## Seguridad del apagado

- Solo se acepta si Vosk lo oye con una confianza de 0,85 o más (las demás órdenes, 0,70).
- Siempre pregunta «¿Seguro?». Si no oye «sí» en 8 segundos, no hace nada.
- Aun diciendo «sí», espera 30 segundos. En ese tiempo puedes decir «oye cero, cancela el apagado» o escribir `shutdown /a` en una terminal.
- **Primera prueba recomendada:** di «apaga el ordenador», luego «sí», y luego «cancela el apagado». Guarda tu trabajo antes, por si acaso.

## Ajustes (arriba del archivo)

- `CONFIANZA_PELIGROSAS`, `SEGUNDOS_CONFIRMAR`, `RETRASO_APAGADO`.
- El navegador: cambia `"msedge"` por `"chrome"` o `"firefox"` si usas otro.
