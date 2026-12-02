import sqlite3
from contextlib import closing

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from database import obtener_conexion
import seguridad

router = APIRouter(prefix="/categorias", tags=["Categorias"])


class CategoriaEntrada(BaseModel):
    nombre: str
    descripcion: str = ""


@router.get("")
def listar_categorias():
    with closing(obtener_conexion()) as conexion:
        return [dict(fila) for fila in conexion.execute(
            "SELECT id, nombre, descripcion FROM categorias ORDER BY id"
        ).fetchall()]


@router.get("/{categoria_id}")
def obtener_categoria(categoria_id: int):
    with closing(obtener_conexion()) as conexion:
        fila = conexion.execute(
            "SELECT id, nombre, descripcion FROM categorias WHERE id = ?", (categoria_id,)
        ).fetchone()
        if fila is None:
            raise HTTPException(status_code=404, detail="Categoria no encontrada")
        return dict(fila)


@router.get("/{categoria_id}/productos")
def productos_de_categoria(categoria_id: int):
    with closing(obtener_conexion()) as conexion:
        categoria = conexion.execute(
            "SELECT id, nombre, descripcion FROM categorias WHERE id = ?", (categoria_id,)
        ).fetchone()
        if categoria is None:
            raise HTTPException(status_code=404, detail="Categoria no encontrada")
        productos = conexion.execute(
            """SELECT p.id, p.nombre, p.precio, p.categoria_id, c.nombre AS categoria
               FROM productos p JOIN categorias c ON c.id = p.categoria_id
               WHERE c.id = ? ORDER BY p.id""", (categoria_id,)
        ).fetchall()
        return {**dict(categoria), "productos": [dict(fila) for fila in productos]}


@router.post("", status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(seguridad.obtener_usuario_actual)])
def crear_categoria(categoria: CategoriaEntrada):
    try:
        with closing(obtener_conexion()) as conexion:
            with conexion:
                cursor = conexion.execute(
                    "INSERT INTO categorias (nombre, descripcion) VALUES (?, ?)",
                    (categoria.nombre, categoria.descripcion),
                )
                return {"id": cursor.lastrowid, **categoria.model_dump()}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="La categoria ya existe") from None


@router.put("/{categoria_id}", dependencies=[Depends(seguridad.obtener_usuario_actual)])
def actualizar_categoria(categoria_id: int, categoria: CategoriaEntrada):
    try:
        with closing(obtener_conexion()) as conexion:
            with conexion:
                cursor = conexion.execute(
                    "UPDATE categorias SET nombre = ?, descripcion = ? WHERE id = ?",
                    (categoria.nombre, categoria.descripcion, categoria_id),
                )
                if cursor.rowcount == 0:
                    raise HTTPException(status_code=404, detail="Categoria no encontrada")
                return {"id": categoria_id, **categoria.model_dump()}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="La categoria ya existe") from None


@router.delete("/{categoria_id}", dependencies=[Depends(seguridad.requerir_admin)])
def eliminar_categoria(categoria_id: int):
    try:
        with closing(obtener_conexion()) as conexion:
            with conexion:
                categoria = conexion.execute(
                    "SELECT id, nombre, descripcion FROM categorias WHERE id = ?", (categoria_id,)
                ).fetchone()
                if categoria is None:
                    raise HTTPException(status_code=404, detail="Categoria no encontrada")
                conexion.execute("DELETE FROM categorias WHERE id = ?", (categoria_id,))
                return dict(categoria)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="No se puede eliminar: tiene productos asociados") from None
