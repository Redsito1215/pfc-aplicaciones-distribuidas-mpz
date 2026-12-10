import { createHmac } from "node:crypto";
import { parseEnv } from "node:util";
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

export function tokenLocal(sujeto, archivo = ".env") {
    const { JWT_SECRET: secreto } = parseEnv(readFileSync(archivo, "utf8"));
    if (!secreto || Buffer.byteLength(secreto) < 32) {
        throw new Error("Se requiere un JWT_SECRET local de al menos 32 bytes");
    }
    const ahora = Math.floor(Date.now() / 1000);
    const base64 = (objeto) => Buffer.from(JSON.stringify(objeto)).toString("base64url");
    const cabecera = base64({ alg: "HS256", typ: "JWT" });
    const cuerpo = base64({ iss: "mpz", aud: "solicitudes", sub: sujeto, iat: ahora, exp: ahora + 900 });
    const datos = cabecera + "." + cuerpo;
    return datos + "." + createHmac("sha256", secreto).update(datos).digest("base64url");
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
    console.log(tokenLocal(process.argv[2] || "estudiante-prueba"));
}
