import logging
import sys
import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import Base, engine, get_db

# Configuración de logging hacia stdout para que `docker compose logs` lo capture
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger("scifi-libros-api")


def init_db_con_reintentos(max_intentos: int = 10, espera_segundos: int = 2) -> None:
    """Crea las tablas en PostgreSQL esperando si la BD aún está arrancando."""
    for intento in range(1, max_intentos + 1):
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("Conexión con PostgreSQL establecida y tablas verificadas.")
            return
        except OperationalError as exc:
            logger.warning(
                "Intento %s/%s: base de datos no disponible aún (%s). Reintentando en %ss...",
                intento,
                max_intentos,
                exc,
                espera_segundos,
            )
            time.sleep(espera_segundos)
    logger.error("No se pudo conectar con PostgreSQL tras %s intentos.", max_intentos)
    raise RuntimeError("Fallo al inicializar la base de datos")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Iniciando API CRUD de libros de ciencia ficción...")
    init_db_con_reintentos()
    yield
    logger.info("Cerrando aplicación FastAPI...")


app = FastAPI(
    title="API CRUD de Libros de Ciencia Ficción",
    description="Práctica de Virtualización y Docker: FastAPI + PostgreSQL",
    version="1.0.0",
    lifespan=lifespan,
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Registra errores 422 en los logs antes de devolver la respuesta estándar."""
    logger.warning(
        "Error de validación (422) en %s %s: %s",
        request.method,
        request.url.path,
        exc.errors(),
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors()},
    )


@app.get("/", tags=["Salud"])
def root():
    return {"mensaje": "API CRUD de Libros de Ciencia Ficción operativa", "docs": "/docs"}


@app.get("/libros", response_model=list[schemas.LibroResponse], tags=["Libros"])
def listar_libros(db: Session = Depends(get_db)):
    libros = db.query(models.Libro).order_by(models.Libro.id).all()
    logger.info("GET /libros -> %d libro(s) recuperado(s)", len(libros))
    return libros


@app.get("/libros/{libro_id}", response_model=schemas.LibroResponse, tags=["Libros"])
def obtener_libro(libro_id: int, db: Session = Depends(get_db)):
    libro = db.query(models.Libro).filter(models.Libro.id == libro_id).first()
    if not libro:
        logger.warning("GET /libros/%s -> 404 Not Found (no existe)", libro_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Libro con id={libro_id} no encontrado",
        )
    logger.info("GET /libros/%s -> encontrado ('%s')", libro_id, libro.titulo)
    return libro


@app.post(
    "/libros",
    response_model=schemas.LibroResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Libros"],
)
def crear_libro(payload: schemas.LibroCreate, db: Session = Depends(get_db)):
    nuevo = models.Libro(
        titulo=payload.titulo,
        autor=payload.autor,
        subgenero=payload.subgenero,
        anio=payload.anio,
        isbn=payload.isbn,
        disponible=payload.disponible,
    )
    db.add(nuevo)
    try:
        db.commit()
        db.refresh(nuevo)
    except IntegrityError:
        db.rollback()
        logger.warning("POST /libros -> conflicto, ISBN duplicado: %s", payload.isbn)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un libro registrado con el ISBN '{payload.isbn}'",
        )
    logger.info("POST /libros -> creado id=%s ('%s' de %s)", nuevo.id, nuevo.titulo, nuevo.autor)
    return nuevo


@app.delete("/libros/{libro_id}", tags=["Libros"])
def eliminar_libro(libro_id: int, db: Session = Depends(get_db)):
    libro = db.query(models.Libro).filter(models.Libro.id == libro_id).first()
    if not libro:
        logger.warning("DELETE /libros/%s -> 404 Not Found (no existe)", libro_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Libro con id={libro_id} no encontrado",
        )
    titulo = libro.titulo
    db.delete(libro)
    db.commit()
    logger.info("DELETE /libros/%s -> eliminado ('%s')", libro_id, titulo)
    return {"mensaje": f"Libro con id={libro_id} ('{titulo}') eliminado correctamente"}
