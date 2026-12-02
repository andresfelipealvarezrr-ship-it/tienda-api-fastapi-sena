import sqlite3
from contextlib import closing

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, model_validator

from database import obtener_conexion
import seguridad

router = APIRouter(prefix="/productos", tags=["Productos"])


class ProductoEntrada(BaseModel):
    nombre: str
    precio: float
    categoria_id: int | None = None
    categoria: str | None = None

    @model_validator(mode="after")
    def validar_categoria(self):
        if self.categoria_id is None and not self.categoria:
            raise ValueError("Indique categoria_id o categoria")
        return self


def categoria_elegida(conexion, datos):
    if datos.categoria_id is not None:
        fila = conexion.execute(
            "SELECT id, nombre FROM categorias WHERE id = ?", (datos.categoria_id,)
        ).fetchone()
        if fila and datos.categoria and fila["nombre"].casefold() != datos.categoria.casefold():
            raise HTTPException(status_code=400, detail="La categoría y su id no coinciden")
    else:
        fila = conexion.execute(
            "SELECT id, nombre FROM categorias WHERE nombre = ? COLLATE NOCASE", (datos.categoria,)
        ).fetchone()
    if not fila:
        raise HTTPException(status_code=400, detail="La categoría no existe")
    return fila


def consultar_producto(conexion, producto_id):
    return conexion.execute(
        """SELECT p.id, p.nombre, p.precio, p.categoria_id, c.nombre AS categoria
           FROM productos p JOIN categorias c ON c.id = p.categoria_id WHERE p.id = ?""",
        (producto_id,),
    ).fetchone()


@router.get("")
def listar_productos():
    with closing(obtener_conexion()) as conexion:
        filas = conexion.execute(
            """SELECT p.id, p.nombre, p.precio, p.categoria_id, c.nombre AS categoria
               FROM productos p JOIN categorias c ON c.id = p.categoria_id ORDER BY p.id"""
        ).fetchall()
        return [dict(fila) for fila in filas]


@router.get("/{producto_id}")
def obtener_producto(producto_id: int):
    with closing(obtener_conexion()) as conexion:
        fila = consultar_producto(conexion, producto_id)
        if not fila:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
        return dict(fila)


@router.post("", status_code=status.HTTP_201_CREATED)
def crear_producto(producto: ProductoEntrada, usuario: seguridad.UsuarioActual):
    with closing(obtener_conexion()) as conexion:
        with conexion:
            categoria = categoria_elegida(conexion, producto)
            cursor = conexion.execute(
                "INSERT INTO productos (nombre, precio, categoria_id) VALUES (?, ?, ?)",
                (producto.nombre, producto.precio, categoria["id"]),
            )
            resultado = dict(consultar_producto(conexion, cursor.lastrowid))
        return {**resultado, "creado_por": usuario["username"]}


@router.put("/{producto_id}", dependencies=[Depends(seguridad.obtener_usuario_actual)])
def actualizar_producto(producto_id: int, producto: ProductoEntrada):
    with closing(obtener_conexion()) as conexion:
        with conexion:
            if not consultar_producto(conexion, producto_id):
                raise HTTPException(status_code=404, detail="Producto no encontrado")
            categoria = categoria_elegida(conexion, producto)
            conexion.execute(
                "UPDATE productos SET nombre = ?, precio = ?, categoria_id = ? WHERE id = ?",
                (producto.nombre, producto.precio, categoria["id"], producto_id),
            )
            return dict(consultar_producto(conexion, producto_id))


@router.delete("/{producto_id}", dependencies=[Depends(seguridad.requerir_admin)])
def eliminar_producto(producto_id: int):
    with closing(obtener_conexion()) as conexion:
        with conexion:
            fila = consultar_producto(conexion, producto_id)
            if not fila:
                raise HTTPException(status_code=404, detail="Producto no encontrado")
            conexion.execute("DELETE FROM productos WHERE id = ?", (producto_id,))
            return dict(fila)
