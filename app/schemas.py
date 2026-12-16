from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, StrictStr, field_validator


class LibroCreate(BaseModel):
    titulo: StrictStr = Field(..., min_length=1, max_length=150, examples=["Dune"])
    autor: StrictStr = Field(..., min_length=2, max_length=120, examples=["Frank Herbert"])
    subgenero: StrictStr = Field(..., min_length=2, max_length=80, examples=["Space Opera"])
    anio: StrictInt = Field(..., ge=1800, le=2100, examples=[1965])
    isbn: StrictStr = Field(..., min_length=5, max_length=30, examples=["978-0441172719"])
    disponible: StrictBool = Field(default=True, examples=[True])

    @field_validator("titulo", "autor", "subgenero", "isbn")
    @classmethod
    def no_vacio(cls, v: str) -> str:
        limpio = v.strip()
        if not limpio:
            raise ValueError("El campo no puede estar vacío ni contener solo espacios")
        return limpio


class LibroResponse(BaseModel):
    id: int
    titulo: str
    autor: str
    subgenero: str
    anio: int
    isbn: str
    disponible: bool

    model_config = ConfigDict(from_attributes=True)
