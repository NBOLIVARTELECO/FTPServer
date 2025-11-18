import os
from ftplib import FTP

FTP_HOST = "localhost"
FTP_PORT = 21
FTP_USER = "images"
FTP_PASS = "1234"

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp")


def conectar_ftp() -> FTP:
    ftp = FTP()
    ftp.connect(FTP_HOST, FTP_PORT, timeout=10)
    ftp.login(FTP_USER, FTP_PASS)
    return ftp


def listar_imagenes(ftp: FTP):
    archivos = []
    ftp.retrlines("NLST", archivos.append)
    imagenes = [f for f in archivos if f.lower().endswith(IMAGE_EXTENSIONS)]

    if not imagenes:
        print("No hay imágenes en el servidor.")
        return

    print("Imágenes en el servidor:")
    for i, nombre in enumerate(imagenes, start=1):
        print(f"{i}. {nombre}")


def subir_imagen(ftp: FTP, ruta_local: str):
    if not os.path.isfile(ruta_local):
        print("El archivo local no existe.")
        return

    nombre_archivo = os.path.basename(ruta_local)

    if not nombre_archivo.lower().endswith(IMAGE_EXTENSIONS):
        print("El archivo no parece ser una imagen soportada.")
        return

    with open(ruta_local, "rb") as f:
        ftp.storbinary(f"STOR {nombre_archivo}", f)

    print(f"Imagen '{nombre_archivo}' subida correctamente.")


def descargar_imagen(ftp: FTP, nombre_remoto: str, carpeta_destino: str):
    os.makedirs(carpeta_destino, exist_ok=True)
    ruta_destino = os.path.join(carpeta_destino, nombre_remoto)

    with open(ruta_destino, "wb") as f:
        ftp.retrbinary(f"RETR {nombre_remoto}", f.write)

    print(f"Imagen '{nombre_remoto}' descargada en '{ruta_destino}'.")


def borrar_imagen(ftp: FTP, nombre_remoto: str):
    try:
        ftp.delete(nombre_remoto)
        print(f"Imagen '{nombre_remoto}' borrada correctamente.")
    except Exception as e:
        print(f"No se pudo borrar la imagen: {e}")


def menu():
    while True:
        print("\n=== GESTOR FTP DE IMÁGENES ===")
        print("1. Listar imágenes en el servidor")
        print("2. Subir imagen al servidor")
        print("3. Descargar imagen del servidor")
        print("4. Borrar imagen en el servidor")
        print("5. Salir")

        opcion = input("Elige una opción: ").strip()

        if opcion == "5":
            print("Saliendo...")
            break

        try:
            ftp = conectar_ftp()
        except Exception as e:
            print(f"Error al conectar al servidor FTP: {e}")
            continue

        try:
            # Si D:/images es la carpeta raíz configurada como Home en FileZilla,
            # normalmente no hace falta hacer cwd. Si la configuraste como subcarpeta,
            # aquí podrías hacer ftp.cwd("/images") por ejemplo.

            if opcion == "1":
                listar_imagenes(ftp)

            elif opcion == "2":
                ruta_local = input("Ruta local de la imagen a subir: ").strip().strip('"')
                subir_imagen(ftp, ruta_local)

            elif opcion == "3":
                nombre = input("Nombre de la imagen en el servidor: ").strip()
                carpeta_destino = input("Carpeta local destino (por defecto ./descargas): ").strip()
                if not carpeta_destino:
                    carpeta_destino = "descargas"
                descargar_imagen(ftp, nombre, carpeta_destino)

            elif opcion == "4":
                nombre = input("Nombre de la imagen a borrar en el servidor: ").strip()
                borrar_imagen(ftp, nombre)

            else:
                print("Opción no válida.")

        finally:
            try:
                ftp.quit()
            except Exception:
                pass


if __name__ == "__main__":
    menu()
