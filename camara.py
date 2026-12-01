"""Actividad 2b: Captura de video. Q = salir, G = guardar evidencia."""
from datetime import datetime
import cv2


def main():
    cam = cv2.VideoCapture(0)          # 0 = webcam principal (o "video.mp4")
    if not cam.isOpened():
        print("[ERROR] No se pudo abrir la camara.")
        return
    print("Q = salir | G = guardar evidencia")
    try:
        while True:
            ok, frame = cam.read()
            if not ok:
                break
            cv2.imshow("Camara", frame)
            tecla = cv2.waitKey(1) & 0xFF
            if tecla == ord("q"):
                break
            if tecla == ord("g"):
                nombre = f"evidencias/camara_{datetime.now():%Y%m%d_%H%M%S}.jpg"
                cv2.imwrite(nombre, frame)
                print("Guardado:", nombre)
    finally:
        cam.release()                  # libera la camara siempre
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()