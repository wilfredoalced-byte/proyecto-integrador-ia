"""Actividad 2a: Deteccion de rostros en fotografia (Haar Cascade)."""
import os
import cv2

ARCHIVO = "foto.jpg"


def main():
    if not os.path.exists(ARCHIVO):
        print(f"[ERROR] No se encontro {ARCHIVO}.")
        return

    img = cv2.imread(ARCHIVO)
    gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    # scaleFactor=1.1 (reduce la imagen 10% por paso), minNeighbors=5 (filtra falsos positivos)
    rostros = detector.detectMultiScale(gris, 1.1, 5)

    for x, y, w, h in rostros:
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 3)

    texto = f"Rostros: {len(rostros)}"
    cv2.putText(img, texto, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
    print(texto)

    cv2.imwrite("rostros_detectados.jpg", img)
    cv2.imwrite("evidencias/act2_rostros_detectados.jpg", img)
    print("Guardado: rostros_detectados.jpg")

    cv2.imshow("Rostros detectados", img)

    print("Presiona cualquier tecla para cerrar...")
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()