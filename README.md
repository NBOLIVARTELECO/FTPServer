# Gestor FTP de Imágenes

Este proyecto es un pequeño cliente de consola para gestionar imágenes en un servidor FTP.
Permite **listar**, **subir**, **descargar** y **borrar** imágenes mediante un menú interactivo.

## Requisitos previos

- Python 3 instalado.
- Un servidor FTP en marcha (por ejemplo, FileZilla Server) configurado con:
  - Host: `localhost`
  - Puerto: `21`
  - Usuario: `images`
  - Contraseña: `1234`
- Una carpeta en el servidor FTP donde se almacenarán las imágenes (por ejemplo, `D:/images`).

> Nota: Los datos de conexión se configuran en el archivo `ftp_imagenes.py` en las constantes `FTP_HOST`, `FTP_PORT`, `FTP_USER` y `FTP_PASS`.

## Cómo ejecutar el programa

1. Abre una terminal en la carpeta del proyecto `FTPServer`.
2. Asegúrate de que el servidor FTP está **encendido** y aceptando conexiones en `localhost:21`.
3. Ejecuta:

   ```bash
   python ftp_imagenes.py
   ```

4. Verás el menú principal:

   ```
   === GESTOR FTP DE IMÁGENES ===
   1. Listar imágenes en el servidor
   2. Subir imagen al servidor
   3. Descargar imagen del servidor
   4. Borrar imagen en el servidor
   5. Salir
   ```

5. Escribe el número de la opción deseada y sigue las instrucciones.

## Cómo conectarse al servidor FTP (ejemplo con FileZilla)

Aunque este script se conecta de forma automática, también puedes usar un cliente gráfico como **FileZilla**.

1. Abre FileZilla.
2. En la parte superior, introduce:
   - **Servidor**: `localhost`
   - **Nombre de usuario**: `images`
   - **Contraseña**: `1234`
   - **Puerto**: `21`
3. Pulsa en **Conexión rápida**.
4. En el panel derecho deberías ver la carpeta raíz asociada al usuario (por ejemplo, `D:/images`).

Esto es útil para comprobar que los archivos que subes/bajas con el script se ven correctamente en el servidor.

## Explicación de las funciones principales

El archivo `ftp_imagenes.py` contiene toda la lógica del cliente.

### 1. `conectar_ftp()`

```python
def conectar_ftp() -> FTP:
    ftp = FTP()
    ftp.connect(FTP_HOST, FTP_PORT, timeout=10)
    ftp.login(FTP_USER, FTP_PASS)
    return ftp
```

- Crea un objeto `FTP` de la librería estándar `ftplib`.
- Se conecta al host y puerto definidos en las constantes.
- Hace `login` con el usuario y contraseña configurados.
- Devuelve una conexión `ftp` ya autenticada.

### 2. `listar_imagenes(ftp)`

```python
def listar_imagenes(ftp: FTP):
    archivos = []
    ftp.retrlines("NLST", archivos.append)
    imagenes = [f for f in archivos if f.lower().endswith(IMAGE_EXTENSIONS)]
    ...
```

- Obtiene la lista de archivos en el directorio actual del servidor con `NLST`.
- Filtra solo aquellos cuyo nombre termina en una de las extensiones de imagen permitidas (`.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.webp`).
- Muestra un listado numerado de las imágenes.
- Si no hay imágenes, lo indica por consola.

### 3. `subir_imagen(ftp, ruta_local)`

```python
def subir_imagen(ftp: FTP, ruta_local: str):
    if not os.path.isfile(ruta_local):
        print("El archivo local no existe.")
        return
    ...
    with open(ruta_local, "rb") as f:
        ftp.storbinary(f"STOR {nombre_archivo}", f)
```

- Comprueba que el archivo local existe.
- Verifica que la extensión del archivo es una imagen soportada.
- Abre el archivo en modo binario (`rb`).
- Usa `ftp.storbinary` para subir la imagen al servidor con el mismo nombre de archivo.
- Muestra un mensaje de confirmación.

### 4. `descargar_imagen(ftp, nombre_remoto, carpeta_destino)`

```python
def descargar_imagen(ftp: FTP, nombre_remoto: str, carpeta_destino: str):
    os.makedirs(carpeta_destino, exist_ok=True)
    ruta_destino = os.path.join(carpeta_destino, nombre_remoto)
    with open(ruta_destino, "wb") as f:
        ftp.retrbinary(f"RETR {nombre_remoto}", f.write)
```

- Crea la carpeta de destino si no existe (por defecto se usa `descargas`).
- Construye la ruta local final donde se guardará la imagen.
- Abre un archivo en modo binario de escritura (`wb`).
- Usa `ftp.retrbinary` para descargar el archivo desde el servidor.
- Muestra un mensaje indicando la ruta donde se ha guardado.

### 5. `borrar_imagen(ftp, nombre_remoto)`

```python
def borrar_imagen(ftp: FTP, nombre_remoto: str):
    try:
        ftp.delete(nombre_remoto)
        print(f"Imagen '{nombre_remoto}' borrada correctamente.")
    except Exception as e:
        print(f"No se pudo borrar la imagen: {e}")
```

- Intenta borrar el archivo remoto usando `ftp.delete`.
- Si todo va bien, muestra un mensaje de éxito.
- Si ocurre un error (por ejemplo, archivo inexistente), se captura la excepción y se muestra el motivo.

### 6. `menu()`

```python
def menu():
    while True:
        print("\n=== GESTOR FTP DE IMÁGENES ===")
        ...
        opcion = input("Elige una opción: ").strip()
        ...
        try:
            ftp = conectar_ftp()
        except Exception as e:
            print(f"Error al conectar al servidor FTP: {e}")
            continue
        ...
```

- Muestra el menú principal en un bucle infinito hasta que eliges la opción `5` (Salir).
- Pide al usuario que introduzca una opción.
- Para cada iteración:
  - Intenta crear una nueva conexión FTP con `conectar_ftp()`.
  - Si hay error al conectar, lo indica y vuelve a mostrar el menú.
  - Si la conexión es correcta:
    - Opción `1`: llama a `listar_imagenes(ftp)`.
    - Opción `2`: pide la ruta local y llama a `subir_imagen(ftp, ruta_local)`.
    - Opción `3`: pide el nombre remoto y la carpeta local, y llama a `descargar_imagen(ftp, nombre, carpeta_destino)`.
    - Opción `4`: pide el nombre remoto y llama a `borrar_imagen(ftp, nombre)`.
    - Cualquier otra opción muestra "Opción no válida".
  - Siempre intenta cerrar la conexión FTP con `ftp.quit()` en el bloque `finally`.

## Flujo general de uso

1. El usuario ejecuta `ftp_imagenes.py` y se muestra el menú.
2. Cada vez que el usuario elige una opción (1–4):
   - Se abre una nueva conexión FTP.
   - Se ejecuta la operación seleccionada (listar, subir, descargar o borrar).
   - Se cierra la conexión.
3. El programa solo termina cuando el usuario elige la opción `5` (Salir).

Con este README cualquier persona puede entender cómo conectarse al servidor y qué hace cada parte del código sin tener que leerlo en detalle.
