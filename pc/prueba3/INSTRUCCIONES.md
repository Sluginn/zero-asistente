# Zero · Prueba 3: voz de calidad + arranque automático oculto

## 1. Copiar el script
Crea `pc\prueba3\` y copia ahí `zero_prueba3.py`. Sigue usando el venv y el modelo de prueba1.

Añade esta línea al `.gitignore` para que la voz (unos 60 MB) no se suba a GitHub:
```
pc/prueba3/voz/
```

## 2. Instalar Piper y descargar la voz (solo una vez, con Internet)
```powershell
cd C:\projects\zero-asistente
.\pc\prueba1\.venv\Scripts\Activate.ps1
pip install piper-tts
cd pc\prueba3
python -m piper_tts.download_voices es_ES-davefx-medium --data-dir voz
```
Se crean `voz\es_ES-davefx-medium.onnx` y `.onnx.json`. A partir de ahí **no necesita Internet nunca más**.

Prueba la voz:
```powershell
python zero_prueba3.py --prueba-voz
```

**Otras voces en español de España** (se descargan igual, cambiando el nombre):
| Voz | Notas |
|---|---|
| `es_ES-davefx-medium` | masculina, la de por defecto |
| `es_ES-sharvard-medium` | 2 hablantes: `HABLANTE = 0` (hombre) o `1` (mujer) |
| `es_ES-carlfm-x_low` | masculina, más ligera y de menos calidad |
| `es_ES-mls_10246-low` / `es_ES-mls_9972-low` | calidad baja |

Para cambiar de voz o de velocidad, edita las primeras líneas de `zero_prueba3.py` (`VOZ_PIPER`, `HABLANTE`, `VELOCIDAD`). Puedes escuchar ejemplos en la carpeta `samples` de cada voz: https://huggingface.co/rhasspy/piper-voices/tree/main/es/es_ES

Si Piper falla (por ejemplo, porque falta la carpeta `voz`), Zero usa automáticamente **Helena** de Windows.

## 3. Probar con ventana
```powershell
python zero_prueba3.py
```
Nuevo: «oye cero, apágate» o «oye cero, para de escuchar» cierra Zero.

## 4. Arranque automático sin ventana
No hace falta ningún .bat ni .vbs: basta con un acceso directo a `pythonw.exe`, que es Python sin consola.

1. Pulsa `Win + R`, escribe `shell:startup` y pulsa Enter.
2. Clic derecho → Nuevo → Acceso directo. En «ubicación» pega (en una línea):
   ```
   C:\projects\zero-asistente\pc\prueba1\.venv\Scripts\pythonw.exe C:\projects\zero-asistente\pc\prueba3\zero_prueba3.py
   ```
3. Nombre: `Zero`. Finalizar.
4. Clic derecho en el acceso directo → Propiedades → **Iniciar en**: `C:\projects\zero-asistente\pc\prueba3`

Pruébalo con doble clic. No sale ninguna ventana, pero oirás «Zero preparado». Si hay un error grave (no encuentra el micro o el modelo), sale una ventanita de aviso.
Si lo abres dos veces, el segundo avisa de que «Zero ya está en marcha» y se cierra.

**Desinstalar:** borra el acceso directo `Zero` de `shell:startup`.

## 5. Cómo pararlo
- **Con la voz:** «oye cero, apágate».
- **Con un archivo:** crea en `pc\prueba3\` un archivo de texto, pega esto y guárdalo como `parar_zero.bat`:
  ```bat
  @echo off
  powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\" | Where-Object { $_.CommandLine -like '*zero_prueba3*' } | ForEach-Object { Stop-Process -Id $_.ProcessId }"
  echo Zero detenido.
  timeout /t 2 >nul
  ```
  Solo cierra Zero, no otros programas de Python.
- **A mano:** Administrador de tareas → Detalles → `pythonw.exe` → Finalizar tarea.

## Riesgos y límites
- Piper y la voz se descargan **una vez** desde PyPI y Hugging Face (repositorio oficial `rhasspy/piper-voices`). Luego todo es local.
- Licencia: piper-tts es GPL-3.0. Para uso personal no hay problema. Si algún día vendes Zero, hay que revisarlo.
- Con el arranque automático, **el micrófono queda abierto desde que inicias sesión**. Lo cierras con «apágate» o con `parar_zero.bat`.
- Si los cascos tardan en conectarse, Zero espera hasta 1 minuto. Si no aparecen, avisa y se cierra.
- Al estar oculto, los mensajes `print` no se ven. Para depurar, ejecútalo con `python` en la terminal.

---

## Fragmento para el README

```markdown
## Prueba 3: voz de calidad y arranque automático

### Lo que yo creo que hace


### Lo que hace realmente
- Responde con una voz neuronal (Piper, `es_ES-davefx-medium`) que funciona sin Internet. Si falla, usa la voz Helena de Windows.
- La voz, el hablante y la velocidad se configuran en las primeras líneas del script.
- Arranca solo al iniciar sesión en Windows, sin ventana (acceso directo a `pythonw.exe` en `shell:startup`).
- Se apaga con «oye cero, apágate» o con `parar_zero.bat`.
- Solo puede haber un Zero en marcha a la vez.
- Sigue sin guardar audio ni texto.

### Resultados
Pendiente.

### Lo que he aprendido


### Limitaciones
- La voz se descarga una vez (unos 60 MB) y no se sube a GitHub.
- El micrófono está abierto desde que inicio sesión hasta que apago Zero.
- Sigue sin reconocer mi voz: cualquiera puede darle órdenes.
- Al no tener ventana, los errores leves no se ven.
```
