package ec.edu.uteq.mpz.solicitudes;

import jakarta.validation.Valid;
import java.net.URI;
import java.util.UUID;
import org.springframework.dao.DataAccessResourceFailureException;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/solicitudes")
class SolicitudController {
    private final SolicitudRepositorio repositorio;

    SolicitudController(SolicitudRepositorio repositorio) {
        this.repositorio = repositorio;
    }

    @PostMapping
    ResponseEntity<Solicitud> crear(@AuthenticationPrincipal Jwt identidad,
                                   @Valid @RequestBody Solicitud.Datos datos) {
        Solicitud creada = repositorio.crear(identidad.getSubject(), datos);
        return ResponseEntity.created(URI.create("/api/solicitudes/" + creada.id())).body(creada);
    }

    @GetMapping("/{id}")
    ResponseEntity<Solicitud> consultar(@AuthenticationPrincipal Jwt identidad, @PathVariable UUID id) {
        return ResponseEntity.of(repositorio.consultar(id, identidad.getSubject()));
    }

    @PutMapping("/{id}")
    ResponseEntity<Solicitud> modificar(@AuthenticationPrincipal Jwt identidad, @PathVariable UUID id,
                                       @Valid @RequestBody Solicitud.Datos datos) {
        return ResponseEntity.of(repositorio.modificar(id, identidad.getSubject(), datos));
    }

    @ExceptionHandler(DataAccessResourceFailureException.class)
    ProblemDetail baseNoDisponible() {
        return ProblemDetail.forStatusAndDetail(HttpStatus.SERVICE_UNAVAILABLE,
                "No se pudo conectar con la base de datos de solicitudes.");
    }
}
