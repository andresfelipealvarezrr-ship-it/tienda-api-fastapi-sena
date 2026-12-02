import sqlite3
from contextlib import closing
from pathlib import Path

import bcrypt

DB_PATH = Path(__file__).resolve().parent / "tienda.db"


def obtener_conexion():
    conexion = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=10)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def inicializar():
    with closing(obtener_conexion()) as conexion:
        with conexion:
            conexion.executescript("""
                CREATE TABLE IF NOT EXISTS categorias (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    descripcion TEXT NOT NULL DEFAULT ''
                );
                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    precio REAL NOT NULL,
                    categoria_id INTEGER NOT NULL,
                    FOREIGN KEY (categoria_id) REFERENCES categorias(id) ON DELETE RESTRICT
                );
                CREATE TABLE IF NOT EXISTS usuarios (
                    username TEXT PRIMARY KEY,
                    nombre TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    rol TEXT NOT NULL CHECK (rol IN ('admin', 'cliente'))
                );
                CREATE TABLE IF NOT EXISTS marcas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS proveedores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS configuracion (
                    clave TEXT PRIMARY KEY
                );
            """)
            if not conexion.execute("SELECT 1 FROM configuracion WHERE clave = ?", ("datos_iniciales",)).fetchone():
                conexion.executemany(
                    "INSERT INTO categorias (nombre, descripcion) VALUES (?, ?)",
                    [("Perifericos", ""), ("Pantallas", ""), ("Audio", "")],
                )
                conexion.executemany(
                    "INSERT INTO productos (nombre, precio, categoria_id) VALUES (?, ?, ?)",
                    [("Teclado mecanico", 120000, 1), ("Mouse gamer", 85000, 1),
                     ("Monitor 24", 650000, 2)],
                )
                usuarios = [
                    ("admin", "Administrador", "admin123", "admin"),
                    ("ana", "Ana Cliente", "ana123", "cliente"),
                    ("admin@tienda.com", "Administrador", "admin123", "admin"),
                ]
                conexion.executemany(
                    "INSERT INTO usuarios (username, nombre, password_hash, rol) VALUES (?, ?, ?, ?)",
                    [(u, n, bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode(), r)
                     for u, n, p, r in usuarios],
                )
                conexion.executemany("INSERT INTO marcas (nombre) VALUES (?)",
                                     [("Logitech",), ("Samsung",), ("HyperX",)])
                conexion.executemany("INSERT INTO proveedores (nombre) VALUES (?)",
                                     [("Distribuciones Andinas",), ("Tecno Mayorista",),
                                      ("Suministros Digitales",)])
                conexion.execute("INSERT INTO configuracion (clave) VALUES (?)", ("datos_iniciales",))
