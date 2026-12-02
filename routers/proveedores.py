from contextlib import closing

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from database import obtener_conexion
import seguridad

router = APIRouter(prefix="/proveedores", tags=["Proveedores"])


class ProveedorEntrada(BaseModel):
    nombre: str


@router.get("")
def listar_proveedores():
    with closing(obtener_conexion()) as conexion:
        return [dict(fila) for fila in conexion.execute("SELECT id, nombre FROM proveedores ORDER BY id")]


@router.get("/{proveedor_id}")
def obtener_proveedor(proveedor_id: int):
    with closing(obtener_conexion()) as conexion:
        fila = conexion.execute("SELECT id, nombre FROM proveedores WHERE id = ?", (proveedor_id,)).fetchone()
        if fila is None:
            raise HTTPException(status_code=404, detail="Proveedor no encontrado")
        return dict(fila)


@router.post("", status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(seguridad.obtener_usuario_actual)])
def crear_proveedor(proveedor: ProveedorEntrada):
    with closing(obtener_conexion()) as conexion:
        with conexion:
            cursor = conexion.execute("INSERT INTO proveedores (nombre) VALUES (?)", (proveedor.nombre,))
            return {"id": cursor.lastrowid, "nombre": proveedor.nombre}


@router.put("/{proveedor_id}", dependencies=[Depends(seguridad.obtener_usuario_actual)])
def actualizar_proveedor(proveedor_id: int, proveedor: ProveedorEntrada):
    with closing(obtener_conexion()) as conexion:
        with conexion:
            cursor = conexion.execute(
                "UPDATE proveedores SET nombre = ? WHERE id = ?", (proveedor.nombre, proveedor_id)
            )
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Proveedor no encontrado")
            return {"id": proveedor_id, "nombre": proveedor.nombre}


@router.delete("/{proveedor_id}", dependencies=[Depends(seguridad.requerir_admin)])
def eliminar_proveedor(proveedor_id: int):
    with closing(obtener_conexion()) as conexion:
        with conexion:
            fila = conexion.execute("SELECT id, nombre FROM proveedores WHERE id = ?", (proveedor_id,)).fetchone()
            if fila is None:
                raise HTTPException(status_code=404, detail="Proveedor no encontrado")
            conexion.execute("DELETE FROM proveedores WHERE id = ?", (proveedor_id,))
            return dict(fila)
