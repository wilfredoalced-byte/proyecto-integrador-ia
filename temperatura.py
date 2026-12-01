"""Actividad 5: Entrenar red neuronal binaria y convertirla a TensorFlow Lite."""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import tensorflow as tf

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
PRUEBAS = [15, 20, 24.9, 25, 25.1, 30, 40]


def predecir_tflite(ruta, temperaturas):
    interprete = tf.lite.Interpreter(model_path=ruta)
    interprete.allocate_tensors()
    ent = interprete.get_input_details()[0]
    sal = interprete.get_output_details()[0]
    probs = []
    for t in temperaturas:
        interprete.set_tensor(ent["index"], np.array([[t]], dtype=np.float32))
        interprete.invoke()
        probs.append(float(interprete.get_tensor(sal["index"])[0][0]))
    return probs


def main():
    # 1) Datos sinteticos
    rng = np.random.default_rng(42)
    x = rng.uniform(10, 40, 1000).astype("float32").reshape(-1, 1)
    y = (x > 25).astype("float32")          # 0 = normal, 1 = alerta
    x_train, y_train = x[:800], y[:800]
    x_test, y_test = x[800:], y[800:]
    print(f"Entrenamiento: {len(x_train)} | Evaluacion: {len(x_test)}")


    # 2) Modelo: la capa Normalization centra la entrada (media 25, desv. 15)
    tf.random.set_seed(42)
    modelo = tf.keras.Sequential([
        tf.keras.Input(shape=(1,)),
        tf.keras.layers.Normalization(mean=25.0, variance=225.0),
        tf.keras.layers.Dense(16, activation="relu"),
        tf.keras.layers.Dense(8, activation="relu"),
        tf.keras.layers.Dense(1, activation="sigmoid"),
    ])
    modelo.compile(optimizer=tf.keras.optimizers.Adam(0.01),
                   loss="binary_crossentropy", metrics=["accuracy"])

    EPOCAS = 100
    hist = modelo.fit(x_train, y_train, epochs=EPOCAS, batch_size=32,
                      validation_split=0.1, verbose=0)
    print(f"Epocas: {EPOCAS} | exactitud final entrenamiento: {hist.history['accuracy'][-1]:.4f}")

    perdida, exactitud = modelo.evaluate(x_test, y_test, verbose=0)
    print(f"Exactitud en 200 datos de evaluacion: {exactitud:.4f} (perdida {perdida:.4f})")

    # 3) Guardar y convertir
    modelo.save("modelo.keras")
    conv = tf.lite.TFLiteConverter.from_keras_model(modelo)
    Path("modelo.tflite").write_bytes(conv.convert())
    kb = Path("modelo.tflite").stat().st_size / 1024
    print(f"modelo.keras y modelo.tflite guardados | tamano TFLite: {kb:.2f} KB")

    # 4) Pruebas con el modelo TFLite real
    probs = predecir_tflite("modelo.tflite", PRUEBAS)
    filas = []
    for t, p in zip(PRUEBAS, probs):

        esperada = int(t > 25)
        pred = int(p >= 0.5)
        filas.append([t, esperada, round(p, 4), pred, "OK" if esperada == pred else "ERROR"])
    tabla = pd.DataFrame(filas, columns=["temp_C", "esperada", "probabilidad", "prediccion", "resultado"])
    print("\n", tabla.to_string(index=False))
    aciertos = (tabla["resultado"] == "OK").sum()
    print(f"\nAciertos: {aciertos}/{len(tabla)}")
    tabla.to_csv("evidencias/predicciones_tflite.csv", index=False)
    print("Nota: cerca de 25 C la probabilidad ronda 0.5; la red aproxima el limite y puede fallar ahi.")


if __name__ == "__main__":
    main()