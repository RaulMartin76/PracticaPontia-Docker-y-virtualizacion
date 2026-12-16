# API CRUD de Libros de Ciencia Ficción (FastAPI + Docker)

Práctica de **Virtualización y Docker** con una API REST CRUD construida en **FastAPI**, conectada a **PostgreSQL** mediante **Docker Compose**, con persistencia en volumen nombrado, red personalizada, validación estricta y logging.

## Arquitectura

- **`api` (`scifi_api`)**: aplicación FastAPI construida desde `Dockerfile` (`python:3.12-slim`), expuesta en el puerto `8080`.
- **`db` (`db`)**: base de datos `postgres:16-alpine` con volumen persistente `scifi_pgdata` montado en `/var/lib/postgresql/data`.
- **Red personalizada**: `scifi_network` (`bridge`), donde ambos contenedores se comunican usando el nombre de servicio `db` como hostname.

## Estructura del proyecto

```text
.
├── app/
│   ├── database.py   # Conexión SQLAlchemy a PostgreSQL
│   ├── main.py       # Endpoints REST, logging y manejo de errores
│   ├── models.py     # Modelo ORM de la tabla libros
│   └── schemas.py    # Validación estricta con Pydantic (422)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .dockerignore
├── .gitignore
└── README.md
```

## Puesta en marcha

```bash
docker compose up -d --build
```

Una vez levantado:
- API disponible en: `http://localhost:8080`
- Documentación interactiva (Swagger): `http://localhost:8080/docs`

## Endpoints disponibles

| Método | Ruta | Descripción | Códigos HTTP |
| --- | --- | --- | --- |
| `GET` | `/libros` | Lista todos los libros | `200` |
| `GET` | `/libros/{id}` | Obtiene un libro por su ID | `200`, `404` |
| `POST` | `/libros` | Crea un nuevo libro | `201`, `422`, `409` |
| `DELETE` | `/libros/{id}` | Elimina un libro por su ID | `200`, `404` |

### Ejemplo de creación (`POST /libros`)

```bash
curl -X POST http://localhost:8080/libros \
  -H "Content-Type: application/json" \
  -d '{
    "titulo": "Dune",
    "autor": "Frank Herbert",
    "subgenero": "Space Opera",
    "anio": 1965,
    "isbn": "978-0441172719",
    "disponible": true
  }'
```

## Verificación de logs y persistencia

```bash
# Ver logs en tiempo real
docker compose logs -f api

# Probar persistencia reiniciando contenedores (conserva el volumen scifi_pgdata)
docker compose down
docker compose up -d
```
