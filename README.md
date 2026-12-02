# API de la tienda con SQLite

Proyecto de las guías anteriores actualizado para las actividades 3.3 y 3.4 de GA5. La API conserva los CRUD, el inicio de sesión JWT y los permisos, y guarda productos, categorías, usuarios, marcas y proveedores en SQLite.

## Iniciar en Windows

Desde PowerShell, en la carpeta del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Abra http://127.0.0.1:8000/docs. Al iniciar se crea automáticamente `tienda.db` junto a `database.py`. La base se inicializa una sola vez y las modificaciones sobreviven al reinicio. SQLite viene con Python.

| Usuario | Contraseña | Rol |
| --- | --- | --- |
| admin | admin123 | admin |
| admin@tienda.com | admin123 | admin |
| ana | ana123 | cliente |

## Pruebas

1. En Swagger, pruebe GET /productos y GET /categorias sin autenticarse.
2. Pruebe POST /categorias sin token y observe el 401.
3. Pulse Authorize, entre como ana y cree una categoría con `{"nombre":"Cámaras","descripcion":"Accesorios de video"}`.
4. Cree un producto con `{"nombre":"Cámara HD","precio":150000,"categoria_id":4}`. Reemplace 4 por el ID devuelto al crear la categoría. También se acepta el campo anterior `categoria` con el nombre de una categoría existente.
5. Consulte GET /categorias/{id}/productos. Intente borrar la categoría como Ana y compruebe el 403.
6. Cierre la sesión y entre como admin. Borrar una categoría con productos devuelve 400. Borre el producto y después la categoría.
7. Cree un producto, detenga el servidor con Ctrl+C, vuelva a ejecutarlo y confirme que aparece con GET /productos.

Use PUT para actualizar. Una categoría duplicada devuelve 400 y una categoría inexistente devuelve 404. Los GET son públicos, POST y PUT requieren autenticación y DELETE exige rol admin. Los usuarios registrados también se guardan, con su contraseña en forma de hash bcrypt.

## Estructura

- `database.py` crea las tablas y abre conexiones con claves foráneas activadas.
- `seguridad.py` verifica contraseñas y tokens JWT.
- `routers/auth.py` ofrece login y registro.
- `routers/productos.py` y `routers/categorias.py` implementan el CRUD con consultas SQL parametrizadas. Categorías incluye un JOIN para consultar sus productos.
- `routers/marcas.py` y `routers/proveedores.py` conservan los recursos adicionales de la guía anterior, ahora con persistencia.

Para ejecutar las pruebas, instale `requirements-dev.txt` en el entorno virtual y ejecute `python -m unittest discover -s tests -v`. Las pruebas usan una base temporal independiente.

La base se genera localmente y está excluida de Git. En esta adaptación se mantienen los nombres de usuario anteriores y se añade `admin@tienda.com` como cuenta de demostración solicitada por la guía.
