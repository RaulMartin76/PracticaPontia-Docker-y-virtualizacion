from sqlalchemy import Boolean, Column, Integer, String
from app.database import Base


class Libro(Base):
    __tablename__ = "libros"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(150), nullable=False)
    autor = Column(String(120), nullable=False)
    subgenero = Column(String(80), nullable=False)
    anio = Column(Integer, nullable=False)
    isbn = Column(String(30), unique=True, nullable=False, index=True)
    disponible = Column(Boolean, default=True, nullable=False)
