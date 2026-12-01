"""Actividad 3: Deteccion de movimiento por diferencia con un fondo fijo.
Q = salir | G = guardar evidencia | R = recapturar fondo
"""
from datetime import datetime
import cv2

AREA_MINIMA = 1500    # descarta contornos pequenos (ruido)


def preparar(frame):
    """Gris + desenfoque gaussiano para reducir ruido."""
    gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return cv2.GaussianBlur(gris, (21, 21), 0)


def detectar(fondo, suave):
    """Devuelve la mascara binaria y la lista de recuadros con cambio."""
    delta = cv2.absdiff(fondo, suave)
    _, mascara = cv2.threshold(delta, 30, 255, cv2.THRESH_BINARY)
    mascara = cv2.dilate(mascara, None, iterations=2)
    contornos, _ = cv2.findContours(mascara, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cajas = [cv2.boundingRect(c) for c in contornos if cv2.contourArea(c) >= AREA_MINIMA]
    return mascara, cajas


def main():
    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        print("[ERROR] No se pudo abrir la camara.")
        return
    for _ in range(30):          # deja que la camara ajuste exposicion
        cam.read()

    print("No te muevas: capturando fondo... Q = salir | G = guardar | R = nuevo fondo")
    fondo = None
    try:
        while True:
            ok, frame = cam.read()
            if not ok:
                break
            suave = preparar(frame)
            if fondo is None:
                fondo = suave.copy()

            mascara, cajas = detectar(fondo, suave)
            for x, y, w, h in cajas:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
            estado = "CAMBIO DETECTADO" if cajas else "Sin cambios"
            color = (0, 0, 255) if cajas else (0, 200, 0)
            cv2.putText(frame, estado, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

            cv2.imshow("Movimiento", frame)
            cv2.imshow("Mascara", mascara)

            tecla = cv2.waitKey(1) & 0xFF
            if tecla == ord("q"):
                break
            if tecla == ord("r"):
                fondo = None
                print("Fondo reiniciado.")
            if tecla == ord("g"):
                t = f"{datetime.now():%Y%m%d_%H%M%S}"
                cv2.imwrite(f"evidencias/mov_frame_{t}.jpg", frame)
                cv2.imwrite(f"evidencias/mov_mascara_{t}.jpg", mascara)
                print("Evidencias guardadas.")

    finally:
        cam.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()