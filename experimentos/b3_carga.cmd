@echo off
rem B3: prueba de carga con hey contra el gateway
rem Uso: experimentos\b3_carga.cmd REPLICAS REPETICION
rem Ejemplo: experimentos\b3_carga.cmd 3 2
rem Configurar TOKEN con el JWT local y SOLICITUD_ID con el UUID de una solicitud propia.
rem Para ejecutar y verificar el experimento completo usar experimentos\B3\medir.mjs.

setlocal
set "REPLICAS=%~1"
set "REP=%~2"
set "PROYECTO=%COMPOSE_PROJECT_NAME%"
if not defined PROYECTO set "PROYECTO=mpz-ga-sum-03"
if not defined REPLICAS exit /b 2
if not defined REP exit /b 2
if not defined TOKEN exit /b 2
if not defined SOLICITUD_ID exit /b 2
if not exist data mkdir data

docker compose -p "%PROYECTO%" up --build --wait --wait-timeout 120 --scale resource-service=%REPLICAS% gateway bd-solicitudes resource-service
if errorlevel 1 exit /b 1
powershell.exe -NoProfile -Command "Start-Sleep -Seconds 6"

docker run --rm --network "%PROYECTO%_publica" williamyeh/hey@sha256:6e63ae9c5801204cf7abe22c9ddf82d1bcbc7140ffd206a9bd83a8a643dcd6f2 -n 500 -c 20 -H "Authorization: Bearer %TOKEN%" -o csv "http://gateway:8080/api/solicitudes/%SOLICITUD_ID%" > data\b3_replicas%REPLICAS%_rep%REP%.csv
if errorlevel 1 exit /b 1

echo Listo: data\b3_replicas%REPLICAS%_rep%REP%.csv
