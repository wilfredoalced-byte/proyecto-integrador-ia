"""Actividad 6: Panel inteligente con sensor virtual + modelo TFLite.
W = subir | S = bajar | A = modo auto/manual | G = guardar evidencia | Q = salir
"""
import os
import random
import time
from datetime import datetime
import cv2
import numpy as np
import tensorflow as tf

MODELO = "modelo.tflite"


class Clasificador:
    """Carga el modelo UNA vez (no se reentrena) y predice la probabilidad de alerta."""

    def __init__(self, ruta):
        self.interp = tf.lite.Interpreter(model_path=ruta)
        self.interp.allocate_tensors()
        self.ent = self.interp.get_input_details()[0]["index"]
        self.sal = self.interp.get_output_details()[0]["index"]

    def probabilidad(self, temp):
        self.interp.set_tensor(self.ent, np.array([[temp]], dtype=np.float32))
        self.interp.invoke()
        return float(self.interp.get_tensor(self.sal)[0][0])


def dibujar(temp, hum, prob, auto):
    alerta = prob >= 0.5
    fondo = (48, 35, 165) if alerta else (66, 125, 32)        # BGR: rojo / verde

    panel = np.full((420, 640, 3), fondo, dtype=np.uint8)
    blanco = (255, 255, 255)
    f = cv2.FONT_HERSHEY_SIMPLEX

    cv2.putText(panel, "SENATI | SENSOR VIRTUAL", (20, 40), f, 0.8, blanco, 2)
    cv2.putText(panel, f"{temp:.1f} C", (20, 130), f, 2.5, blanco, 5)
    cv2.putText(panel, f"Humedad: {hum:.0f} %", (20, 180), f, 0.8, blanco, 2)
    estado = "ALERTA DE TEMPERATURA" if alerta else "TEMPERATURA NORMAL"
    cv2.putText(panel, estado, (20, 230), f, 0.9, blanco, 2)

    # Barra de probabilidad
    cv2.putText(panel, f"Probabilidad de alerta: {prob * 100:.1f} %", (20, 280), f, 0.7, blanco, 2)
    cv2.rectangle(panel, (20, 295), (620, 320), blanco, 2)
    cv2.rectangle(panel, (20, 295), (20 + int(600 * prob), 320), blanco, -1)

    # LED virtual
    color_led = (0, 0, 255) if alerta else (40, 40, 40)
    cv2.circle(panel, (560, 110), 40, color_led, -1)
    cv2.circle(panel, (560, 110), 40, blanco, 3)
    cv2.putText(panel, "LED ON" if alerta else "LED OFF", (515, 180), f, 0.7, blanco, 2)

    modo = "AUTOMATICO" if auto else "MANUAL"
    cv2.putText(panel, f"Modo: {modo}", (20, 360), f, 0.7, blanco, 2)
    cv2.putText(panel, "W/S temp  A modo  G guardar  Q salir", (20, 400), f, 0.6, blanco, 1)
    return panel


def main():
    if not os.path.exists(MODELO):
        print("[ERROR] No existe modelo.tflite. Ejecuta primero la opcion 7 (entrenar).")
        return
    clasif = Clasificador(MODELO)

    temp, hum, auto = 23.0, 50.0, True
    ultimo = time.time()
    print("W subir | S bajar | A modo | G guardar | Q salir")

    while True:
        if auto and time.time() - ultimo > 0.5:          # simula lectura cada 0.5 s
            temp = float(np.clip(temp + random.uniform(-0.6, 0.6), 10, 40))
            hum = float(np.clip(hum + random.uniform(-1, 1), 20, 90))
            ultimo = time.time()

        prob = clasif.probabilidad(temp)                 # prediccion REAL del modelo TFLite
        panel = dibujar(temp, hum, prob, auto)
        cv2.imshow("Monitor inteligente virtual", panel)

        tecla = cv2.waitKey(50) & 0xFF
        if tecla == ord("q"):
            break
        elif tecla == ord("a"):
            auto = not auto
        elif tecla == ord("w"):
            auto, temp = False, min(40.0, temp + 0.5)
        elif tecla == ord("s"):
            auto, temp = False, max(10.0, temp - 0.5)
        elif tecla == ord("g"):
            nombre = f"evidencias/monitor_{'alerta' if prob >= 0.5 else 'normal'}_{datetime.now():%H%M%S}.png"
            cv2.imwrite(nombre, panel)
            print("Guardado:", nombre)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()