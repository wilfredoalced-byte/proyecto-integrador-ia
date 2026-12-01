"""Actividad 4: Registro de intervalos de movimiento -> CSV + grafico Bokeh.
Q o Ctrl+C = salir ordenadamente.
"""
from datetime import datetime
import cv2
import pandas as pd
from bokeh.plotting import figure, output_file, show
from bokeh.models import ColumnDataSource, HoverTool

from movimiento import preparar, detectar

SEGUNDOS_SIN_CAMBIO = 1.0   # tiempo sin cambio para dar por cerrado un evento


def generar_reporte(eventos):
    tabla = pd.DataFrame(eventos, columns=["inicio", "fin", "segundos"])
    tabla.to_csv("movimiento.csv", index=False)
    print(f"\nmovimiento.csv guardado con {len(tabla)} eventos")
    print(tabla.to_string(index=False))
    if tabla.empty:
        print("No hubo eventos: no se genera grafico.")
        return

    fuente = ColumnDataSource(dict(
        inicio=tabla["inicio"], fin=tabla["fin"], segundos=tabla["segundos"].round(2),
        ini_txt=tabla["inicio"].dt.strftime("%H:%M:%S"),
        fin_txt=tabla["fin"].dt.strftime("%H:%M:%S")))

    output_file("reporte_movimiento.html", mode="inline", title="Reporte de movimiento")
    graf = figure(x_axis_type="datetime", height=300, width=900,
                  title="Intervalos de movimiento detectados", y_range=(0, 1.2))
    graf.quad(left="inicio", right="fin", bottom=0, top=1, source=fuente,
              color="#d92d39", alpha=0.8)
    graf.yaxis.visible = False
    graf.xaxis.axis_label = "Hora"
    graf.add_tools(HoverTool(tooltips=[("Inicio", "@ini_txt"), ("Fin", "@fin_txt"),
                                       ("Duracion (s)", "@segundos")]))
    show(graf)
    print("reporte_movimiento.html generado")


def main():
    cam = cv2.VideoCapture(0)
    if not cam.isOpened():
        print("[ERROR] No se pudo abrir la camara.")
        return
    for _ in range(30):
        cam.read()

    eventos = []          # lista de [inicio, fin, segundos]
    inicio = None         # inicio del evento en curso
    ultimo_cambio = None
    fondo = None
    print("Registrando... Haz al menos 3 cambios y vuelve al fondo. Q = salir")
    try:
        while True:
            ok, frame = cam.read()
            if not ok:
                break
            suave = preparar(frame)
            if fondo is None:
                fondo = suave.copy()
            mascara, cajas = detectar(fondo, suave)
            ahora = datetime.now()

            if cajas:
                ultimo_cambio = ahora
                if inicio is None:
                    inicio = ahora
                    print("Evento iniciado:", inicio.strftime("%H:%M:%S"))
            elif inicio is not None and (ahora - ultimo_cambio).total_seconds() > SEGUNDOS_SIN_CAMBIO:
                eventos.append([inicio, ultimo_cambio, (ultimo_cambio - inicio).total_seconds()])
                print(f"Evento cerrado: {eventos[-1][2]:.2f} s")
                inicio = None

            for x, y, w, h in cajas:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
            cv2.putText(frame, f"Eventos: {len(eventos)}  {'GRABANDO' if inicio else ''}",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            cv2.imshow("Registro de movimiento", frame)
            cv2.imshow("Mascara", mascara)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    except KeyboardInterrupt:
        print("\nInterrumpido con Ctrl+C")
    finally:
        # Si se sale en medio de un evento, se cierra antes de exportar
        if inicio is not None:
            fin = datetime.now()
            eventos.append([inicio, fin, (fin - inicio).total_seconds()])
            print("Evento abierto cerrado al salir.")
        cam.release()
        cv2.destroyAllWindows()
        generar_reporte(eventos)


if __name__ == "__main__":
    main()