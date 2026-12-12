import { execFileSync } from "node:child_process";
import { appendFileSync, mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { setTimeout as esperar } from "node:timers/promises";
import { tokenLocal } from "../../docs/api/postman/token-local.mjs";

const [proyecto, baseUrl, archivoEnv, salida] = process.argv.slice(2);
if (!proyecto?.startsWith("mpz-b2-") || !baseUrl || !archivoEnv || !salida) {
    throw new Error("Uso: node experimentos/B2/medir-servicio.mjs mpz-b2-PROYECTO URL_LOCAL ARCHIVO_ENV DIRECTORIO_NUEVO");
}
const url = new URL(baseUrl);
if (url.protocol !== "http:" || !["localhost", "127.0.0.1"].includes(url.hostname)) {
    throw new Error("B2 debe ejecutarse mediante el gateway HTTP local");
}

const ejecutar = (programa, args, timeout = 10_000) => execFileSync(programa, args, {
    encoding: "utf8", timeout,
}).trim();
const docker = (...args) => ejecutar("docker", args);
const compose = (...args) => docker("compose", "-p", proyecto, "--env-file", archivoEnv, ...args);
function idUnico(servicio) {
    const id = compose("ps", "-q", servicio);
    if (!/^[a-f0-9]{64}$/.test(id)) throw new Error("Se requiere un contenedor activo de " + servicio);
    return id;
}
const idServicio = idUnico("resource-service");
const idBase = idUnico("bd-solicitudes");
const idGateway = idUnico("gateway");
if (!compose("port", "gateway", "8080").endsWith(":" + (url.port || "80"))) {
    throw new Error("La URL debe usar el puerto publicado por el proyecto de prueba");
}

const estados = (...ids) => JSON.parse(docker("inspect", ...ids));
const estadoServicio = () => estados(idServicio)[0];
const [servicioInicial] = estados(idServicio);
if (servicioInicial.HostConfig.RestartPolicy.Name !== "unless-stopped") {
    throw new Error("Se requiere la política de reinicio unless-stopped");
}
const cabeceras = { Authorization: "Bearer " + tokenLocal("estudiante-b2-servicio", archivoEnv) };
const ruta = "/api/solicitudes";
const alta = await fetch(new URL(ruta, url), {
    method: "POST",
    headers: { ...cabeceras, "Content-Type": "application/json" },
    body: JSON.stringify({ titulo: "Prueba B2", descripcion: "Solicitud sintética para medir la caída de Solicitudes" }),
    signal: AbortSignal.timeout(8000),
});
if (alta.status !== 201) throw new Error("Alta de la solicitud sintética: HTTP " + alta.status);
const { id } = await alta.json();

mkdirSync(salida, { recursive: false });
const csv = join(salida, "resultados.csv");
const sondeos = join(salida, "sondeos.csv");
writeFileSync(csv, "repeticion,orden_sigterm_utc,confirmacion_sigterm_ms,primer_http_caida,latencia_caida_ms,primer_http_200_ms,healthy_ms,reinicios_servicio,reinicios_bd\n");
writeFileSync(sondeos, "repeticion,fase,fecha_utc,desde_orden_ms,http,latencia_ms,estado_servicio,salud_servicio,reinicios_servicio\n");
writeFileSync(join(salida, "entorno.json"), JSON.stringify({
    commit: ejecutar("git", ["rev-parse", "HEAD"]),
    motor: docker("version", "--format", "{{.Server.Version}}"),
    compose: docker("compose", "version", "--short"),
    node: process.version,
    cpu_logicas_docker: Number(docker("info", "--format", "{{.NCPU}}")),
    ram_docker_bytes: Number(docker("info", "--format", "{{.MemTotal}}")),
    replicas: 1,
    imagenes: Object.fromEntries(estados(idServicio, idBase, idGateway).map(
        ({ Config, Image }) => [Config.Labels["com.docker.compose.service"], Image])),
    senal: "SIGTERM",
    espera_entre_sondeos_ms: 250,
}, null, 2) + "\n");

async function sondear(numero, fase, orden) {
    const inicio = performance.now();
    let http = 0;
    try {
        const respuesta = await fetch(new URL(ruta + "/" + id, url), {
            headers: cabeceras, signal: AbortSignal.timeout(8000),
        });
        http = respuesta.status;
        await respuesta.arrayBuffer();
    } catch (error) {
        if (!["TimeoutError", "TypeError"].includes(error.name)) throw error;
    }
    const fin = performance.now();
    const utc = new Date().toISOString();
    const estado = estadoServicio();
    const observado = performance.now();
    const latencia = Math.round(fin - inicio);
    appendFileSync(sondeos, [numero, fase, utc, orden === undefined ? "" : Math.round(fin - orden),
        http, latencia, estado.State.Status, estado.State.Health?.Status ?? "", estado.RestartCount].join(",") + "\n");
    return { http, latencia, fin, estado, observado };
}

async function repetir(numero) {
    const [servicio, bd] = estados(idServicio, idBase);
    // Docker activa la política de reinicio tras un arranque estable.
    await esperar(Math.max(0, 12_000 - (Date.now() - Date.parse(servicio.State.StartedAt))));
    const antes = await sondear(numero, "antes");
    if (antes.http !== 200 || antes.estado.State.Health?.Status !== "healthy" ||
        bd.State.Health?.Status !== "healthy") {
        throw new Error("La línea base debe tener HTTP 200, servicio y base saludables");
    }
    const ordenUtc = new Date().toISOString();
    const orden = performance.now();
    docker("exec", idServicio, "kill", "-TERM", "1");
    const confirmado = Math.round(performance.now() - orden);
    let primerFallo;
    let primerExito;
    let muestra;
    do {
        muestra = await sondear(numero, "despues", orden);
        if (muestra.http !== 200) primerFallo ??= muestra;
        if (muestra.http === 200 && primerFallo) primerExito ??= muestra;
        if (primerExito && muestra.estado.State.Health?.Status === "healthy") break;
        if (performance.now() - orden > 95_000) throw new Error("Venció el plazo para observar caída y recuperación");
        await esperar(250);
    } while (true);

    const [final, bdFinal] = estados(idServicio, idBase);
    const reinicios = final.RestartCount - antes.estado.RestartCount;
    const reiniciosBd = bdFinal.RestartCount - bd.RestartCount;
    if (reinicios !== 1 || reiniciosBd !== 0 || bdFinal.State.StartedAt !== bd.State.StartedAt ||
        bdFinal.State.Health?.Status !== "healthy") {
        throw new Error("Se esperaba un reinicio automático del servicio y la base sin cambios");
    }
    const recuperacion = Math.round(primerExito.fin - orden);
    appendFileSync(csv, [numero, ordenUtc, confirmado, primerFallo.http, primerFallo.latencia, recuperacion,
        Math.round(muestra.observado - orden), reinicios, reiniciosBd].join(",") + "\n");
    console.log("B2, repetición " + numero + ": HTTP " + primerFallo.http + ", HTTP 200 tras " + recuperacion + " ms");
}

const inicio = new Date().toISOString();
try {
    for (let numero = 1; numero <= 5; numero++) await repetir(numero);
} finally {
    const eventos = docker("events", "--since", inicio, "--until", new Date().toISOString(),
        "--filter", "type=container", "--filter", "container=" + idServicio, "--format", "{{json .}}");
    const evidencia = eventos.split(/\r?\n/).filter(Boolean).map((linea) => {
        const { Action, Actor, timeNano } = JSON.parse(linea);
        const { signal, exitCode, execID } = Actor.Attributes;
        return JSON.stringify({ accion: Action, instante_unix_ms: Math.trunc(timeNano / 1e6), signal, exitCode, execID });
    });
    writeFileSync(join(salida, "eventos.ndjson"), evidencia.join("\n") + "\n");
    writeFileSync(join(salida, "docker.log"), compose("logs", "--no-color", "--timestamps", "--since",
        inicio, "gateway", "resource-service").replace(/[ \t]+(?=\r?$)/gm, "") + "\n");
}
