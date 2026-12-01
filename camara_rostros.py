"""Actividad 2c: Deteccion de rostros en vivo con contador. Q = salir, G = guardar."""
from datetime import datetime
import cv2


def main():
    detector = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        print("[ERROR] No se pudo abrir la camara.")
        return
    print("Q = salir | G = guardar evidencia")
    try:
        while True:
            ok, frame = cam.read()
            if not ok:
                break
            gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            rostros = detector.detectMultiScale(gris, 1.1, 5)
            for x, y, w, h in rostros:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 3)
            cv2.putText(frame, f"Rostros: {len(rostros)}", (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
            cv2.imshow("Rostros en vivo", frame)

            tecla = cv2.waitKey(1) & 0xFF
            if tecla == ord("q"):
                break
            if tecla == ord("g"):
                nombre = f"evidencias/rostros_vivo_{datetime.now():%Y%m%d_%H%M%S}.jpg"
                cv2.imwrite(nombre, frame)

                print("Guardado:", nombre)
    finally:
        cam.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()