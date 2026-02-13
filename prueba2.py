from enum import Enum
from typing import Optional, List
from fastapi import FastAPI, Path, Query, Body, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Control de gastos")

# 1.Categorías fijas 
class Categoria(str, Enum):
    comida = "comida"
    gasolina = "gasolina"
    ocio = "ocio"
    facturas = "facturas"

# 2.El molde de un gasto
class Gasto(BaseModel):
    # El nombre debe tener contenido y no ser eterno
    concepto: str = Field(..., min_length=3, max_length=50, example="Cena Sushi")
    # El precio DEBE ser mayor a cero (gt=0)
    cantidad: float = Field(..., gt=0, description="El valor del gasto en euros")
    # Categoría validada por el Enum
    categoria: Categoria
    # Nota opcional con límite de caracteres
    nota: Optional[str] = Field(None, max_length=200, example="Celebración de cumple")

# Lista de diccionarios
db_gastos = [
    {"id": 1, "concepto": "Bus", "cantidad": 1.50, "categoria": "transporte"},
    {"id": 2, "concepto": "Pizza", "cantidad": 12.00, "categoria": "comida"}
]


# Obtener gastos filtrados 
@app.get("/gastos/")
async def listar_gastos(
    categoria: Optional[Categoria] = None,
    min_precio: float = Query(0, ge=0),
    tags: List[str] = Query([], description="Etiquetas de búsqueda extra")
):
    """Obtiene la lista de gastos permitiendo filtrar por categoría y precio mínimo."""
    resultados = db_gastos
    if categoria:
        resultados = [g for g in resultados if g["categoria"] == categoria]
    resultados = [g for g in resultados if g["cantidad"] >= min_precio]
    return {"filtros": {"categoria": categoria, "min": min_precio, "tags": tags}, "data": resultados}

# Crear un gasto
@app.post("/gastos/", status_code=201)
async def crear_gasto(nuevo_gasto: Gasto = Body(..., embed=True)):
    """Añade un nuevo gasto al sistema enviando un JSON."""
    gasto_dict = nuevo_gasto.model_dump()
    gasto_dict["id"] = len(db_gastos) + 1
    db_gastos.append(gasto_dict)
    return {"mensaje": "Gasto registrado con éxito", "gasto": gasto_dict}

# Obtener un gasto 
@app.get("/gastos/{gasto_id}")
async def detalle_gasto(
    gasto_id: int = Path(..., title="ID del Gasto", ge=1, description="El ID debe ser mayor o igual a 1")
):
    """Busca un gasto por su ID único."""
    for g in db_gastos:
        if g["id"] == gasto_id:
            return g
    raise HTTPException(status_code=404, detail="Gasto no encontrado")