 @echo off
  powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe'\" | Where-Object { $_.CommandLine -like '*zero_prueba3*' } | ForEach-Object { Stop-Process -Id $_.ProcessId }"
  echo Zero detenido.
  timeout /t 2 >nul