package ec.edu.uteq.mpz.solicitudes;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.util.UUID;

record Solicitud(UUID id, String titulo, String descripcion) {
    record Datos(
            @NotBlank @Size(max = 200) String titulo,
            @NotBlank @Size(max = 2000) String descripcion) {}
}
