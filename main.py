from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import inicializar

from routers import auth, categorias, marcas, productos, proveedores


@asynccontextmanager
async def lifespan(app: FastAPI):
    inicializar()
    yield


app = FastAPI(title="API de la Tienda", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(productos.router)
app.include_router(categorias.router)
app.include_router(marcas.router)
app.include_router(proveedores.router)


@app.get("/")
def inicio():
    return {"mensaje": "La API de la Tienda funciona correctamente"}
