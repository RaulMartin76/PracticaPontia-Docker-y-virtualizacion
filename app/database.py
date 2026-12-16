import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Lee la URL de conexión desde variable de entorno.
# En Docker Compose, el host será el nombre del servicio de la base de datos ("db").
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@db:5432/scifi_db",
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependencia de FastAPI que abre y cierra una sesión de BD por petición."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
