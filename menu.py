"""Panel de control del Proyecto Integrador (interfaz grafica moderna).
Requiere: python -m pip install customtkinter
Cada modulo se ejecuta en un proceso aparte: al cerrarlo, la camara queda libre.
"""
import glob
import os
import queue
import subprocess
import sys
import threading
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image

CARPETA = os.path.dirname(os.path.abspath(__file__))
os.chdir(CARPETA)                        # trabajar siempre en la carpeta del proyecto
os.makedirs("evidencias", exist_ok=True)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# (numero, titulo, descripcion, archivo, color de acento, grupo)
MODULOS = [
    ("01", "Procesar imagen", "Gris y redimension a 480 px", "app.py", "#3b82f6", "Vision"),
    ("02", "Rostros en foto", "Haar Cascade sobre foto.jpg", "rostros.py", "#3b82f6", "Vision"),
    ("03", "Capturar video", "Webcam en tiempo real", "camara.py", "#3b82f6", "Vision"),
    ("04", "Rostros en vivo", "Deteccion con contador", "camara_rostros.py", "#3b82f6", "Vision"),
    ("05", "Detectar movimiento", "Fondo, mascara y recuadros", "movimiento.py", "#f59e0b", "Monitoreo"),
    ("06", "Registro y reporte", "CSV + grafico Bokeh", "registro_movimiento.py", "#f59e0b", "Monitoreo"),
    ("07", "Entrenar modelo", "Red neuronal -> TFLite", "temperatura.py", "#10b981", "Machine Learning"),
    ("08", "Monitor virtual", "Sensor simulado + alerta", "monitor_virtual.py", "#10b981", "Machine Learning"),

]

ARCHIVOS_CLAVE = [("foto.jpg", "Foto"), ("modelo.tflite", "Modelo TFLite"),
                  ("movimiento.csv", "CSV eventos"), ("reporte_movimiento.html", "Reporte Bokeh")]

VERDE, GRIS, ROJO = "#10b981", "#6b7280", "#ef4444"


class Panel(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SENATI | Vision artificial y monitoreo inteligente")
        self.geometry("1200x760")
        self.minsize(1100, 700)
        self.proceso = None              # solo un modulo a la vez (la camara es unica)
        self.cola = queue.Queue()
        self.botones = []

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.crear_barra_lateral()
        self.crear_area_principal()

        self.log("Sistema listo. En las ventanas OpenCV: Q = salir, G = guardar evidencia.\n")
        self.actualizar_estado()
        self.revisar_cola()

    # ================= BARRA LATERAL =================
    def crear_barra_lateral(self):
        lat = ctk.CTkFrame(self, width=270, corner_radius=0, fg_color=("#e2e8f0", "#0b1220"))
        lat.grid(row=0, column=0, sticky="nsew")
        lat.grid_propagate(False)


        ctk.CTkLabel(lat, text="SENATI", font=ctk.CTkFont(size=28, weight="bold"),
                     text_color="#3b82f6").pack(anchor="w", padx=24, pady=(28, 0))
        ctk.CTkLabel(lat, text="Inteligencia Artificial · Laboratorio",
                     font=ctk.CTkFont(size=12), text_color=GRIS).pack(anchor="w", padx=24)

        # Estado de archivos generados
        ctk.CTkLabel(lat, text="ESTADO DEL PROYECTO", font=ctk.CTkFont(size=11, weight="bold"),
                     text_color=GRIS).pack(anchor="w", padx=24, pady=(30, 8))
        self.indicadores = {}
        for archivo, nombre in ARCHIVOS_CLAVE:
            fila = ctk.CTkFrame(lat, fg_color="transparent")
            fila.pack(fill="x", padx=24, pady=3)
            punto = ctk.CTkLabel(fila, text="●", font=ctk.CTkFont(size=16), text_color=GRIS, width=20)
            punto.pack(side="left")
            ctk.CTkLabel(fila, text=nombre, font=ctk.CTkFont(size=13)).pack(side="left", padx=6)
            self.indicadores[archivo] = punto
        self.lbl_evid = ctk.CTkLabel(lat, text="Evidencias: 0", font=ctk.CTkFont(size=13))
        self.lbl_evid.pack(anchor="w", padx=50, pady=3)

        # Vista previa de la ultima evidencia
        ctk.CTkLabel(lat, text="ULTIMA EVIDENCIA", font=ctk.CTkFont(size=11, weight="bold"),
                     text_color=GRIS).pack(anchor="w", padx=24, pady=(24, 8))
        self.preview = ctk.CTkLabel(lat, text="Sin imagenes aun", width=222, height=140,
                                    fg_color=("#cbd5e1", "#1e293b"), corner_radius=10)
        self.preview.pack(padx=24)

        # Acciones
        acciones = [("Seleccionar foto", self.elegir_foto),
                    ("Abrir evidencias", lambda: self.abrir("evidencias")),
                    ("Abrir reporte Bokeh", lambda: self.abrir("reporte_movimiento.html"))]
        cont = ctk.CTkFrame(lat, fg_color="transparent")

        cont.pack(fill="x", padx=24, pady=(24, 0))
        for texto, cmd in acciones:
            ctk.CTkButton(cont, text=texto, height=34, corner_radius=8, fg_color="transparent",
                          border_width=1, border_color=("#94a3b8", "#334155"),
                          text_color=("#0f172a", "#e2e8f0"), hover_color=("#cbd5e1", "#1e293b"),
                          command=cmd).pack(fill="x", pady=4)

        self.switch = ctk.CTkSwitch(lat, text="Modo oscuro", command=self.cambiar_tema)
        self.switch.select()
        self.switch.pack(side="bottom", anchor="w", padx=24, pady=20)

    # ================= AREA PRINCIPAL =================
    def crear_area_principal(self):
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=0, column=1, sticky="nsew", padx=24, pady=20)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(2, weight=1)

        # Encabezado
        cab = ctk.CTkFrame(main, fg_color="transparent")
        cab.grid(row=0, column=0, sticky="ew")
        ctk.CTkLabel(cab, text="Panel de control", font=ctk.CTkFont(size=26, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(cab, text="Python · OpenCV · Haar Cascade · Bokeh · TensorFlow Lite",
                     text_color=GRIS, font=ctk.CTkFont(size=13)).pack(anchor="w")

        # Tarjetas de modulos (4 columnas x 2 filas)
        grid = ctk.CTkFrame(main, fg_color="transparent")
        grid.grid(row=1, column=0, sticky="ew", pady=(18, 14))
        for c in range(4):
            grid.grid_columnconfigure(c, weight=1, uniform="col")
        for i, (num, titulo, desc, archivo, color, grupo) in enumerate(MODULOS):
            self.crear_tarjeta(grid, i // 4, i % 4, num, titulo, desc, archivo, color, grupo)


        # Consola
        cons = ctk.CTkFrame(main, corner_radius=14, fg_color=("#f1f5f9", "#111827"))
        cons.grid(row=2, column=0, sticky="nsew")
        cons.grid_columnconfigure(0, weight=1)
        cons.grid_rowconfigure(1, weight=1)
        barra = ctk.CTkFrame(cons, fg_color="transparent")
        barra.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 6))
        ctk.CTkLabel(barra, text="Consola", font=ctk.CTkFont(size=15, weight="bold")).pack(side="left")
        self.lbl_estado = ctk.CTkLabel(barra, text="  ● Inactivo", text_color=GRIS)
        self.lbl_estado.pack(side="left", padx=10)
        ctk.CTkButton(barra, text="Limpiar", width=80, height=28, fg_color="transparent",
                      border_width=1, border_color=("#94a3b8", "#334155"),
                      text_color=("#0f172a", "#e2e8f0"),
                      command=lambda: self.consola.delete("1.0", "end")).pack(side="right", padx=4)
        ctk.CTkButton(barra, text="Detener", width=80, height=28, fg_color=ROJO,
                      hover_color="#b91c1c", command=self.detener).pack(side="right", padx=4)
        self.progreso = ctk.CTkProgressBar(cons, mode="indeterminate", height=4)
        self.consola = ctk.CTkTextbox(cons, font=ctk.CTkFont(family="Consolas", size=13),
                                      fg_color=("#ffffff", "#0b1220"), corner_radius=10)
        self.consola.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))

    def crear_tarjeta(self, padre, fila, col, num, titulo, desc, archivo, color, grupo):
        t = ctk.CTkFrame(padre, corner_radius=14, fg_color=("#ffffff", "#1e293b"),
                         border_width=1, border_color=("#e2e8f0", "#273449"))
        t.grid(row=fila, column=col, sticky="nsew", padx=6, pady=6)
        sup = ctk.CTkFrame(t, fg_color="transparent")
        sup.pack(fill="x", padx=14, pady=(14, 4))
        ctk.CTkLabel(sup, text=num, width=38, height=38, corner_radius=10, fg_color=color,
                     text_color="white", font=ctk.CTkFont(size=15, weight="bold")).pack(side="left")
        ctk.CTkLabel(sup, text=grupo.upper(), text_color=color,
                     font=ctk.CTkFont(size=10, weight="bold")).pack(side="right")

        ctk.CTkLabel(t, text=titulo, font=ctk.CTkFont(size=15, weight="bold"),
                     anchor="w").pack(fill="x", padx=14, pady=(6, 0))
        ctk.CTkLabel(t, text=desc, text_color=GRIS, font=ctk.CTkFont(size=12),
                     anchor="w").pack(fill="x", padx=14)
        b = ctk.CTkButton(t, text="Ejecutar  ▶", height=32, corner_radius=8, fg_color=color,
                          hover_color=color, font=ctk.CTkFont(size=13, weight="bold"),
                          command=lambda: self.ejecutar(archivo, f"{num} · {titulo}"))
        b.pack(fill="x", padx=14, pady=(10, 14))
        self.botones.append(b)

    # ================= LOGICA =================
    def log(self, texto):
        self.consola.insert("end", texto)
        self.consola.see("end")

    def ejecutar(self, archivo, titulo):
        if self.proceso is not None:
            messagebox.showwarning("En uso", "Ya hay un modulo abierto. Cierralo con Q primero.")
            return
        if archivo in ("app.py", "rostros.py") and not os.path.exists("foto.jpg"):
            messagebox.showerror("Falta foto", "No existe foto.jpg. Usa 'Seleccionar foto'.")
            return
        if archivo == "monitor_virtual.py" and not os.path.exists("modelo.tflite"):
            messagebox.showerror("Falta modelo", "Primero ejecuta 07 · Entrenar modelo.")
            return

        self.consola.delete("1.0", "end")
        self.log(f">>> {titulo}\n\n")
        self.lbl_estado.configure(text=f"  ● Ejecutando {titulo}", text_color="#f59e0b")
        self.progreso.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 10))
        self.progreso.start()
        for b in self.botones:

            b.configure(state="disabled")

        entorno = dict(os.environ, PYTHONIOENCODING="utf-8", TF_CPP_MIN_LOG_LEVEL="2")
        self.proceso = subprocess.Popen(          # -u = salida en tiempo real
            [sys.executable, "-u", archivo], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace", env=entorno)
        threading.Thread(target=self.leer_salida, args=(self.proceso,), daemon=True).start()

    def leer_salida(self, proceso):
        for linea in proceso.stdout:
            self.cola.put(linea)
        proceso.wait()
        self.cola.put(None)

    def revisar_cola(self):
        try:
            while True:
                linea = self.cola.get_nowait()
                if linea is None:
                    self.terminar()
                else:
                    self.log(linea)
        except queue.Empty:
            pass
        self.after(100, self.revisar_cola)

    def terminar(self):
        self.log("\n[Modulo finalizado]\n")
        self.proceso = None
        self.progreso.stop()
        self.progreso.grid_forget()
        self.lbl_estado.configure(text="  ● Inactivo", text_color=GRIS)

        for b in self.botones:
            b.configure(state="normal")
        self.actualizar_estado()

    def detener(self):
        if self.proceso is not None:
            self.proceso.terminate()
            self.log("\n[Detenido por el usuario]\n")

    def actualizar_estado(self):
        for archivo, punto in self.indicadores.items():
            punto.configure(text_color=VERDE if os.path.exists(archivo) else GRIS)
        imagenes = glob.glob("evidencias/*.jpg") + glob.glob("evidencias/*.png")
        self.lbl_evid.configure(text=f"Evidencias: {len(imagenes)}")
        if imagenes:
            ultima = max(imagenes, key=os.path.getmtime)
            img = Image.open(ultima)
            img.thumbnail((222, 140))
            self.foto_prev = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            self.preview.configure(image=self.foto_prev, text="")

    def elegir_foto(self):
        ruta = filedialog.askopenfilename(title="Elige una foto",
                                          filetypes=[("Imagenes", "*.jpg *.jpeg *.png")])
        if ruta:
            Image.open(ruta).convert("RGB").save("foto.jpg", quality=95)
            self.log(f"Foto copiada como foto.jpg desde:\n{ruta}\n")
            self.actualizar_estado()

    def abrir(self, ruta):
        if not os.path.exists(ruta):
            messagebox.showinfo("No existe", f"Aun no existe {ruta}. Ejecuta el modulo correspondiente.")

            return
        os.startfile(os.path.abspath(ruta))   # abre con el programa predeterminado de Windows

    def cambiar_tema(self):
        ctk.set_appearance_mode("dark" if self.switch.get() else "light")

    def destroy(self):
        if self.proceso is not None:
            self.proceso.terminate()
        super().destroy()


if __name__ == "__main__":
    Panel().mainloop()