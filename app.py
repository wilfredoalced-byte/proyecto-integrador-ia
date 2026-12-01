"""Actividad 1: Procesamiento digital de imagenes."""
import os
import cv2

ARCHIVO = "foto.jpg"


def main():
    if not os.path.exists(ARCHIVO):
        print(f"[ERROR] No se encontro {ARCHIVO}. Copia una foto a la carpeta del proyecto.")
        return

    img = cv2.imread(ARCHIVO)           # se carga en formato BGR
    if img is None:
        print("[ERROR] El archivo existe pero no es una imagen valida.")
        return

    alto, ancho, canales = img.shape
    print(f"Dimensiones originales: {ancho} x {alto} px, {canales} canales (B, G, R)")

    # Escala de grises: 1 canal en lugar de 3 -> menos datos que procesar
    gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Redimensionar a 480 px de ancho manteniendo la proporcion
    nuevo_ancho = 480
    nuevo_alto = int(alto * nuevo_ancho / ancho)
    reducida = cv2.resize(gris, (nuevo_ancho, nuevo_alto))
    print(f"Nueva dimension: {nuevo_ancho} x {nuevo_alto} px")

    cv2.imwrite("foto_gris.jpg", reducida)
    cv2.imwrite("evidencias/act1_foto_gris.jpg", reducida)
    print("Guardado: foto_gris.jpg")


    cv2.imshow("Original", img)
    cv2.imshow("Gris 480 px", reducida)
    print("Presiona cualquier tecla sobre la ventana para cerrar...")
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()