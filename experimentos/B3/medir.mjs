import { execFileSync } from "node:child_process";
import { randomUUID } from "node:crypto";
import { mkdtempSync, mkdirSync, readFileSync, rmdirSync, unlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { setTimeout as esperar } from "node:timers/promises";
import { parseEnv } from "node:util";
import { tokenLocal } from "../../docs/api/postman/token-local.mjs";

const [destino, proyecto = "mpz-b3-" + randomUUID().slice(0, 8)] = process.argv.slice(2);
if (!destino || !/^mpz-b3-[a-z0-9-]+$/.test(proyecto)) {
    throw new Error("Uso: node experimentos/B3/medir.mjs DIRECTORIO_NUEVO [mpz-b3-NOMBRE]");
}

const hey = "williamyeh/hey@sha256:6e63ae9c5801204cf7abe22c9ddf82d1bcbc7140ffd206a9bd83a8a643dcd6f2";
const salida = resolve(destino);
const port = parseEnv(readFileSync(".env", "utf8")).GATEWAY_PORT ?? "8080";
const contexto = mkdtempSync(join(tmpdir(), "mpz-b3-"));
const override = join(contexto, "compose.json");
const configuracion = join(contexto, "nginx.conf");
const nginx = readFileSync("gateway/nginx.conf", "utf8");
const formato = "log_format b3 'mpz_b3 $http_x_b3_prueba $status $upstream_addr';";
writeFileSync(configuracion, nginx.replace("http {", "http {\n    " + formato + "\n    access_log /dev/stdout b3;"));
writeFileSync(override, JSON.stringify({ services: { gateway: { volumes: [
    { type: "bind", source: configuracion, target: "/etc/nginx/nginx.conf", read_only: true },
] } } }));
const argumentos = ["compose", "-p", proyecto, "-f", "docker-compose.yml", "-f", override];
const docker = (...args) => execFileSync("docker", args, { timeout: 180_000, maxBuffer: 8 * 1024 * 1024 });
const compose = (...args) => docker(...argumentos, ...args);
const servicios = ["gateway", "bd-solicitudes", "resource-service"];
const arrancar = (replicas) => compose("up", "--wait", "--wait-timeout", "120",
    "--scale", "resource-service=" + replicas, ...servicios);
const sujeto = "estudiante-b3";
const ruta = "/api/solicitudes";
const concurrencia = 20;
const solicitudes = 500;
const calentamiento = 100;
const fases = [[1, 1], [3, 1], [3, 2], [1, 2], [1, 3], [3, 3]];

function inspeccionarServicio(servicio) {
    const ids = compose("ps", "-q", servicio).toString().trim().split(/\s+/).filter(Boolean);
    if (!ids.length) throw new Error("No hay contenedores de " + servicio);
    return JSON.parse(docker("inspect", ...ids).toString());
}

function comprobarReplicas(cantidad) {
    const replicas = inspeccionarServicio("resource-service");
    if (replicas.length !== cantidad || replicas.some(r => r.State.Health.Status !== "healthy")) {
        throw new Error("Se esperaban " + cantidad + " réplicas saludables");
    }
    return new Map(replicas.map(r => [
        r.NetworkSettings.Networks[proyecto + "_interna"].IPAddress + ":8002", r.Name.split("-").at(-1),
    ]));
}

function aplicarCarga(cantidad, etiqueta, ubicacion) {
    const token = tokenLocal(sujeto);
    try {
        return docker("run", "--rm", "--pull", "never", "--network", proyecto + "_publica", hey,
            "-n", String(cantidad), "-c", String(concurrencia), "-t", "10",
            "-H", "Authorization: Bearer " + token,
            "-H", "X-B3-Prueba: " + etiqueta, "-o", "csv", "http://gateway:8080" + ubicacion);
    } catch (error) {
        throw new Error("Falló hey para " + etiqueta + " (" + (error.status ?? error.code) + ")");
    }
}

function comprobarReparto(etiqueta, ips, esperadas) {
    const lineas = compose("logs", "--no-color", "--no-log-prefix", "gateway")
        .toString().split(/\r?\n/).filter(linea => linea.startsWith("mpz_b3 " + etiqueta + " "));
    const recuento = new Map();
    for (const linea of lineas) {
        const [, , estado, upstream] = linea.trim().split(/\s+/);
        if (estado !== "200" || !ips.has(upstream)) {
            throw new Error("Respuesta o destino inesperado en " + etiqueta + ": " + linea);
        }
        recuento.set(upstream, (recuento.get(upstream) ?? 0) + 1);
    }
    if (lineas.length !== esperadas || recuento.size !== ips.size) {
        throw new Error(etiqueta + ": " + lineas.length + " solicitudes y " + recuento.size + " destinos observados");
    }
    return [...recuento].map(([ip, total]) => [ips.get(ip), total]);
}

mkdirSync(salida);
const metadata = { inicio_utc: new Date().toISOString(), solicitudes, concurrencia, calentamiento, hey, fases };
metadata.commit_servicio = execFileSync("git", ["rev-parse", "HEAD"], { encoding: "utf8" }).trim();
const distribucion = ["replicas,repeticion,instancia,http_200"];
try {
    docker("pull", hey);
    arrancar(1);
    metadata.imagenes = Object.fromEntries(servicios.map(servicio => {
        const [contenedor] = inspeccionarServicio(servicio);
        return [servicio, contenedor.Image];
    }));
    metadata.entorno = docker("info", "--format",
        "Docker {{.ServerVersion}}, {{.OSType}}/{{.Architecture}}, CPU lógicas: {{.NCPU}}, RAM (bytes): {{.MemTotal}}").toString().trim();
    metadata.compose = docker("compose", "version", "--short").toString().trim();
    const respuesta = await fetch("http://127.0.0.1:" + port + ruta, {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + tokenLocal(sujeto) },
        body: JSON.stringify({ titulo: "B3", descripcion: "Solicitud sintética para el experimento de carga" }),
        signal: AbortSignal.timeout(8000),
    });
    const ubicacion = respuesta.headers.get("Location");
    if (respuesta.status !== 201 || !ubicacion?.startsWith(ruta + "/")) {
        throw new Error("No se pudo preparar la solicitud de B3, HTTP " + respuesta.status);
    }
    await respuesta.arrayBuffer();

    for (const [replicas, repeticion] of fases) {
        arrancar(replicas);
        const ips = comprobarReplicas(replicas);
        // El resolutor de Nginx conserva las IP anteriores durante cinco segundos.
        await esperar(6000);
        const nombre = "b3_replicas" + replicas + "_rep" + repeticion;
        aplicarCarga(calentamiento, nombre + "_warm", ubicacion);
        comprobarReparto(nombre + "_warm", ips, calentamiento);
        const raw = aplicarCarga(solicitudes, nombre, ubicacion);
        writeFileSync(join(salida, nombre + ".csv"), raw);
        for (const [instancia, total] of comprobarReparto(nombre, ips, solicitudes)) {
            distribucion.push([replicas, repeticion, instancia, total].join(","));
        }
        console.log(replicas + " réplica(s), repetición " + repeticion + ": 500 HTTP 200");
    }
    metadata.fin_utc = new Date().toISOString();
    writeFileSync(join(salida, "entorno.json"), JSON.stringify(metadata, null, 2) + "\n");
    writeFileSync(join(salida, "reparto.csv"), distribucion.join("\n") + "\n");
} finally {
    try {
        compose("down");
    } finally {
        unlinkSync(override);
        unlinkSync(configuracion);
        rmdirSync(contexto);
    }
}
