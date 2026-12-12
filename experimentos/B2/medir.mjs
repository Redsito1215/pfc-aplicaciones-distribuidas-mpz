import { execFileSync } from "node:child_process";
import { appendFileSync, mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { setTimeout as esperar } from "node:timers/promises";
import { tokenLocal } from "../../docs/api/postman/token-local.mjs";

const [proyecto, baseUrl, salida] = process.argv.slice(2);
if (!proyecto || !baseUrl || !salida) {
    throw new Error("Uso: node experimentos/B2/medir.mjs PROYECTO URL_LOCAL DIRECTORIO_NUEVO");
}
const url = new URL(baseUrl);
if (url.protocol !== "http:" || !["localhost", "127.0.0.1"].includes(url.hostname)) {
    throw new Error("B2 debe ejecutarse mediante el gateway HTTP local");
}

const compose = (...args) => execFileSync("docker", ["compose", "-p", proyecto, ...args],
    { encoding: "utf8", timeout: 45_000 }).trim();
const idServicio = compose("ps", "-q", "resource-service");
if (!idServicio || idServicio.includes("\n")) {
    throw new Error("La prueba requiere exactamente una réplica de resource-service");
}
const estado = () => JSON.parse(execFileSync("docker", ["inspect", idServicio], {
    encoding: "utf8", timeout: 10_000,
}))[0];
const token = tokenLocal("estudiante-b2");
const cabeceras = { Authorization: "Bearer " + token };
const ruta = "/api/solicitudes";
const prueba = await fetch(new URL(ruta, url), {
    method: "POST",
    headers: { ...cabeceras, "Content-Type": "application/json" },
    body: JSON.stringify({ titulo: "Prueba B2", descripcion: "Solicitud sintética para medir PostgreSQL" }),
    signal: AbortSignal.timeout(8000),
});
if (prueba.status !== 201) {
    throw new Error("No se pudo sembrar la solicitud de B2: HTTP " + prueba.status);
}
const { id } = await prueba.json();

mkdirSync(salida);
const csv = join(salida, "resultados.csv");
const sondeos = join(salida, "sondeos.csv");
writeFileSync(csv, "repeticion,inicio_utc,caida_confirmada_utc,http_caida,latencia_caida_ms,unhealthy_ms,orden_reinicio_utc,primer_http_200_ms,healthy_ms,reinicios\n");
writeFileSync(sondeos, "repeticion,fase,fecha_utc,http,latencia_ms,salud_servicio\n");

async function sondear(numero, fase) {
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
    const latencia = Math.round(fin - inicio);
    const salud = estado().State.Health.Status;
    appendFileSync(sondeos, [numero, fase, new Date().toISOString(), http, latencia, salud].join(",") + "\n");
    return { http, salud, latencia, fin, observacion: performance.now() };
}

async function repetir(numero) {
    const anterior = estado();
    if ((await sondear(numero, "antes")).http !== 200 || anterior.State.Health.Status !== "healthy") {
        throw new Error("La línea base debe responder HTTP 200 y estar healthy");
    }
    const inicioUtc = new Date().toISOString();
    let primerFallo;
    let caidaConfirmadaUtc;
    let caidaConfirmada;
    let noSaludable;
    let ordenReinicioUtc;
    let ordenReinicio;
    try {
        compose("stop", "bd-solicitudes");
        caidaConfirmadaUtc = new Date().toISOString();
        caidaConfirmada = performance.now();
        do {
            noSaludable = await sondear(numero, "caida");
            if (noSaludable.http !== 200) primerFallo ??= noSaludable;
            if (performance.now() - caidaConfirmada > 95_000) {
                throw new Error("El contenedor no marcó unhealthy dentro del plazo");
            }
            if (noSaludable.salud !== "unhealthy") await esperar(1000);
        } while (noSaludable.salud !== "unhealthy");
    } finally {
        ordenReinicioUtc = new Date().toISOString();
        ordenReinicio = performance.now();
        compose("start", "bd-solicitudes");
    }
    if (!primerFallo) throw new Error("La caída de PostgreSQL no produjo un fallo HTTP observable");

    let primerExito;
    let recuperado;
    do {
        recuperado = await sondear(numero, "recuperacion");
        if (recuperado.http === 200) primerExito ??= recuperado.fin;
        if (performance.now() - ordenReinicio > 95_000) {
            throw new Error("El servicio no recuperó HTTP 200 y estado healthy en el plazo");
        }
        if (!(primerExito && recuperado.salud === "healthy")) await esperar(1000);
    } while (!(primerExito && recuperado.salud === "healthy"));

    const reinicios = estado().RestartCount - anterior.RestartCount;
    const recuperacionMs = Math.round(primerExito - ordenReinicio);
    appendFileSync(csv, [
        numero, inicioUtc, caidaConfirmadaUtc, primerFallo.http, primerFallo.latencia,
        Math.round(noSaludable.observacion - caidaConfirmada), ordenReinicioUtc, recuperacionMs,
        Math.round(recuperado.observacion - ordenReinicio), reinicios,
    ].join(",") + "\n");
    console.log("B2, repetición " + numero + ": " + recuperacionMs + " ms hasta HTTP 200");
}

const inicio = new Date().toISOString();
try {
    for (let numero = 1; numero <= 5; numero++) await repetir(numero);
} finally {
    writeFileSync(join(salida, "docker.log"),
        compose("logs", "--no-color", "--timestamps", "--since", inicio, "gateway", "bd-solicitudes", "resource-service") + "\n");
}
