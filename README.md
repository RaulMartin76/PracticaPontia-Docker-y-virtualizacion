# API CRUD de Libros de Ciencia Ficción (FastAPI + Docker)

![CI](https://github.com/RaulMartin76/PracticaPontia-Docker-y-virtualizacion/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-green)

Práctica de **Virtualización y Docker** con una API REST CRUD construida en **FastAPI**, conectada a **PostgreSQL** mediante **Docker Compose**, con persistencia en volumen nombrado, red personalizada, validación estricta y logging.

## Arquitectura

- **`api` (`scifi_api`)**: aplicación FastAPI construida desde `Dockerfile` (`python:3.12-slim`), expuesta en el puerto `8080`.
- **`db` (`db`)**: base de datos `postgres:16-alpine` con volumen persistente `scifi_pgdata` montado en `/var/lib/postgresql/data`.
- **Red personalizada**: `scifi_network` (`bridge`), donde ambos contenedores se comunican usando el nombre de servicio `db` como hostname.

## Estructura del proyecto

```text
.
├── .github/workflows/ci.yml  # CI: build de la imagen en cada push/PR
├── app/
│   ├── database.py   # Conexión SQLAlchemy a PostgreSQL
│   ├── main.py       # Endpoints REST, logging y manejo de errores
│   ├── models.py     # Modelo ORM de la tabla libros
│   └── schemas.py    # Validación estricta con Pydantic (422)
├── Dockerfile
├── docker-compose.yml
├── LICENSE
├── requirements.txt
├── .dockerignore
├── .gitignore
└── README.md
```

## Integración continua

Cada `push` a `main` y cada pull request construyen la imagen Docker en GitHub Actions (`.github/workflows/ci.yml`). El estado aparece en la insignia superior.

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


## Reconstruir tras cambiar el código

```bash
# Recoger cambios de app/ o del Dockerfile y relanzar
docker compose up -d --build

# Reconstrucción limpia, sin caché
docker compose build --no-cache api
```
## Verificación de logs y persistencia

```bash
# Ver logs en tiempo real
docker compose logs -f api

# Probar persistencia reiniciando contenedores (conserva el volumen scifi_pgdata)
docker compose down
docker compose up -d
```

## Licencia

MIT. Véase `LICENSE`.
