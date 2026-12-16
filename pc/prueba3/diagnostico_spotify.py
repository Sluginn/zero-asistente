"""Diagnóstico: lista lo que Windows «ve» dentro de la ventana de Spotify.
No cambia nada ni se conecta a nada. Uso (con Spotify abierto en una playlist):
    python diagnostico_spotify.py
"""
import time
from collections import Counter

from pywinauto import Desktop
from zero_prueba3 import ventana_spotify

hwnd, titulo = ventana_spotify()
print(f"Ventana: {hwnd}  título: {titulo!r}")
if hwnd is None:
    raise SystemExit("Spotify no está abierto")

ventana = Desktop(backend="uia").window(handle=hwnd)
for intento in (1, 2, 3):
    elementos = ventana.descendants()
    print(f"\nIntento {intento}: {len(elementos)} elementos")
    if len(elementos) > 50:
        break
    time.sleep(2)   # Chromium a veces tarda en activar la accesibilidad

print("Tipos:", Counter(e.element_info.control_type for e in elementos).most_common(8))
print("\nBotones (ancho x alto, nombre):")
for b in ventana.descendants(control_type="Button"):
    r = b.rectangle()
    nombre = b.window_text().strip()
    if nombre:
        print(f"  {r.width():4} x {r.height():<4} {nombre[:70]}")
