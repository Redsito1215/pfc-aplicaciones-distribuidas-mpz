package ec.edu.uteq.mpz.solicitudes;

import java.util.Optional;
import java.util.UUID;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

@Repository
class SolicitudRepositorio {
    private final JdbcClient jdbc;

    SolicitudRepositorio(JdbcClient jdbc) {
        this.jdbc = jdbc;
    }

    Solicitud crear(String propietario, Solicitud.Datos datos) {
        UUID id = UUID.randomUUID();
        jdbc.sql("INSERT INTO solicitud (id, propietario, titulo, descripcion) VALUES (?, ?, ?, ?)")
                .params(id, propietario, datos.titulo(), datos.descripcion())
                .update();
        return new Solicitud(id, datos.titulo(), datos.descripcion());
    }

    Optional<Solicitud> consultar(UUID id, String propietario) {
        return jdbc.sql("SELECT id, titulo, descripcion FROM solicitud WHERE id = ? AND propietario = ?")
                .params(id, propietario)
                .query(Solicitud.class)
                .optional();
    }

    Optional<Solicitud> modificar(UUID id, String propietario, Solicitud.Datos datos) {
        return jdbc.sql("""
                UPDATE solicitud SET titulo = ?, descripcion = ?
                WHERE id = ? AND propietario = ?
                RETURNING id, titulo, descripcion
                """)
                .params(datos.titulo(), datos.descripcion(), id, propietario)
                .query(Solicitud.class)
                .optional();
    }
}
