# Ejecutar con PowerShell 7 desde cualquier carpeta.
param(
    [ValidateRange(3, 100)]
    [int]$Repeticiones = 3
)

$ErrorActionPreference = 'Stop'
$raiz = Split-Path $PSScriptRoot -Parent
$servicio = Join-Path $raiz 'src/resource-service'
$envLocal = Join-Path $raiz '.env'
$fuentes = Join-Path $servicio 'src'
if (!(Test-Path (Join-Path $servicio 'pom.xml')) -or !(Test-Path $fuentes)) {
    throw 'Integra primero el pom.xml y src del servicio propio de MPZ.'
}
if (!(Test-Path $envLocal)) {
    throw 'Prepara .env a partir de .env.example antes de ejecutar B1.'
}
$archivoJava = Get-ChildItem (Join-Path $fuentes 'main/java') -Recurse -File -Filter '*.java' |
    Sort-Object FullName | Select-Object -First 1
if (!$archivoJava) { throw 'El servicio debe incluir al menos un archivo Java en src/main/java.' }

function Invoke-Docker {
    docker @args
    if ($LASTEXITCODE -ne 0) { throw "Docker falló al ejecutar $($args[0])." }
}

Invoke-Docker info --format '{{.ServerVersion}}'
$id = [guid]::NewGuid().ToString('N').Substring(0, 12)
$proyecto = "mpz-b1-$id"
$temporal = Join-Path ([IO.Path]::GetTempPath()) $proyecto
$datos = Join-Path $raiz 'data'
$csv = Join-Path $datos "b1-$id.csv"
$override = Join-Path $temporal 'b1.compose.json'
$contexto = Join-Path $temporal 'contexto'
$argumentosCompose = @(
    'compose', '--project-name', $proyecto, '--env-file', $envLocal,
    '-f', (Join-Path $raiz 'docker-compose.yml'), '-f', $override
)
New-Item -ItemType Directory -Path $temporal, $contexto, $datos -Force | Out-Null
Copy-Item (Join-Path $servicio 'pom.xml'), (Join-Path $servicio '.dockerignore'), $fuentes -Destination $contexto -Recurse
$javaTemporal = Join-Path $contexto ([IO.Path]::GetRelativePath($servicio, $archivoJava.FullName))
$fuenteOriginal = [IO.File]::ReadAllText($javaTemporal)
$variantes = [ordered]@{
    'una-etapa' = Join-Path $PSScriptRoot 'Dockerfile.b1-una-etapa'
    'multietapa' = Join-Path $servicio 'Dockerfile'
}

try {
    foreach ($repeticion in 1..$Repeticiones) {
        $orden = @($variantes.Keys)
        if ($repeticion % 2 -eq 0) { [array]::Reverse($orden) }
        foreach ($variante in $orden) {
            $imagen = "${proyecto}-${variante}:r$repeticion"
            @{ services = @{ 'resource-service' = @{ image = $imagen } } } |
                ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $override -Encoding utf8
            [IO.File]::WriteAllText($javaTemporal, $fuenteOriginal)
            $build = @('build', '-f', $variantes[$variante], '-t', $imagen)

            $reloj = [Diagnostics.Stopwatch]::StartNew()
            Invoke-Docker @build --no-cache $contexto | Out-Host
            $sinCache = $reloj.ElapsedMilliseconds

            [IO.File]::AppendAllText($javaTemporal, "`n// B1: cambio controlado $id, repetición $repeticion.`n")
            $reloj.Restart()
            Invoke-Docker @build $contexto | Out-Host
            $conCache = $reloj.ElapsedMilliseconds
            $bytes = [long](Invoke-Docker image inspect --format '{{.Size}}' $imagen)

            Invoke-Docker @argumentosCompose up --wait --wait-timeout 120 bd-solicitudes | Out-Host
            Invoke-Docker @argumentosCompose up --no-start --no-build --no-deps --force-recreate resource-service | Out-Host
            $contenedor = Invoke-Docker @argumentosCompose ps --all --quiet resource-service
            $reloj.Restart()
            Invoke-Docker start $contenedor | Out-Host
            do {
                $salud = Invoke-Docker inspect --format '{{.State.Status}} {{.State.Health.Status}}' $contenedor
                if ($salud -eq 'running healthy') { break }
                if ($salud -match 'unhealthy|exited|dead' -or $reloj.Elapsed.TotalSeconds -ge 150) {
                    throw "El servicio no quedó healthy para $imagen. Estado: $salud."
                }
                Start-Sleep -Milliseconds 250
            } while ($true)
            $arranque = $reloj.ElapsedMilliseconds

            [pscustomobject]@{
                fecha = (Get-Date -Format o)
                variante = $variante
                repeticion = $repeticion
                imagen = $imagen
                tamano_bytes = $bytes
                construccion_sin_cache_ms = $sinCache
                construccion_con_cache_ms = $conCache
                arranque_healthy_ms = $arranque
            } | Export-Csv -LiteralPath $csv -NoTypeInformation -Append -Encoding utf8
            Invoke-Docker @argumentosCompose rm --stop --force resource-service | Out-Host
        }
    }
    Write-Host "CSV: $csv"
    Invoke-Docker image ls --filter "reference=$proyecto-*"
} finally {
    if (Test-Path $override) {
        docker @argumentosCompose down --volumes
    }
    # La carpeta temporal está aislada y se conserva para revisar el contexto de prueba.
}
