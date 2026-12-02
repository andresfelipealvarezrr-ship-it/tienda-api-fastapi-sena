from contextlib import closing

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from database import obtener_conexion
import seguridad

router = APIRouter(prefix="/marcas", tags=["Marcas"])


class MarcaEntrada(BaseModel):
    nombre: str


@router.get("")
def listar_marcas():
    with closing(obtener_conexion()) as conexion:
        return [dict(fila) for fila in conexion.execute("SELECT id, nombre FROM marcas ORDER BY id")]


@router.get("/{marca_id}")
def obtener_marca(marca_id: int):
    with closing(obtener_conexion()) as conexion:
        fila = conexion.execute("SELECT id, nombre FROM marcas WHERE id = ?", (marca_id,)).fetchone()
        if fila is None:
            raise HTTPException(status_code=404, detail="Marca no encontrado")
        return dict(fila)


@router.post("", status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(seguridad.obtener_usuario_actual)])
def crear_marca(marca: MarcaEntrada):
    with closing(obtener_conexion()) as conexion:
        with conexion:
            cursor = conexion.execute("INSERT INTO marcas (nombre) VALUES (?)", (marca.nombre,))
            return {"id": cursor.lastrowid, "nombre": marca.nombre}


@router.put("/{marca_id}", dependencies=[Depends(seguridad.obtener_usuario_actual)])
def actualizar_marca(marca_id: int, marca: MarcaEntrada):
    with closing(obtener_conexion()) as conexion:
        with conexion:
            cursor = conexion.execute(
                "UPDATE marcas SET nombre = ? WHERE id = ?", (marca.nombre, marca_id)
            )
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Marca no encontrado")
            return {"id": marca_id, "nombre": marca.nombre}


@router.delete("/{marca_id}", dependencies=[Depends(seguridad.requerir_admin)])
def eliminar_marca(marca_id: int):
    with closing(obtener_conexion()) as conexion:
        with conexion:
            fila = conexion.execute("SELECT id, nombre FROM marcas WHERE id = ?", (marca_id,)).fetchone()
            if fila is None:
                raise HTTPException(status_code=404, detail="Marca no encontrado")
            conexion.execute("DELETE FROM marcas WHERE id = ?", (marca_id,))
            return dict(fila)
