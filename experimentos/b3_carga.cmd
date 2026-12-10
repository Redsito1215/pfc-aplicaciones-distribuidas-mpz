@echo off
rem B3: prueba de carga con hey contra el gateway
rem Uso: experimentos\b3_carga.cmd REPLICAS REPETICION
rem Ejemplo: experimentos\b3_carga.cmd 3 2
rem Antes: set TOKEN=el_token_jwt_de_login

set REPLICAS=%1
set REP=%2

docker compose up -d --scale resource-service=%REPLICAS%
echo Esperando 60 s a que las replicas queden healthy...
timeout /t 60 /nobreak

docker run --rm --network mpz-ga-sum-03_publica williamyeh/hey@sha256:6e63ae9c5801204cf7abe22c9ddf82d1bcbc7140ffd206a9bd83a8a643dcd6f2 -n 500 -c 20 -H "Authorization: Bearer %TOKEN%" -o csv http://gateway:8080/api/solicitudes > data\b3_replicas%REPLICAS%_rep%REP%.csv

echo Listo: data\b3_replicas%REPLICAS%_rep%REP%.csv