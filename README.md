# Reto integrador: visión artificial y monitoreo inteligente

Proyecto del curso **Taller de Desarrollo de Aplicaciones con Machine Learning** - SENATI.
Prototipo que observa el entorno con una cámara, registra cambios en la escena y emite alertas de temperatura con un modelo **TensorFlow Lite**.

- **Autor:** Wilfredo Alcedo Santiago
- **Instructor:** Ing. Darwin Uzuriaga Claudio

## Tecnologías
Python 3.10 · OpenCV · Haar Cascade · pandas · Bokeh · TensorFlow Lite · CustomTkinter

## Módulos
| # | Módulo | Archivo |
|---|--------|---------|
| 01 | Procesar imagen (gris y 480 px) | `app.py` |
| 02 | Rostros en foto (Haar Cascade) | `rostros.py` |
| 03 | Capturar video | `camara.py` |
| 04 | Rostros en vivo con contador | `camara_rostros.py` |
| 05 | Detectar movimiento | `movimiento.py` |
| 06 | Registro CSV y reporte Bokeh | `registro_movimiento.py` |
| 07 | Entrenar modelo y convertir a TFLite | `temperatura.py` |
| 08 | Monitor virtual con alerta | `monitor_virtual.py` |
| - | Panel de control (interfaz gráfica) | `menu.py` |

## Instalación
```
git clone https://github.com/wilfredoalced-byte/proyecto-integrador-ia.git
cd proyecto-integrador-ia
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```


## Uso
```
python menu.py
```
Teclas en las ventanas OpenCV: **Q** salir · **G** guardar evidencia · **R** nuevo fondo · **W/S** subir/bajar temperatura · **A** modo auto/manual.

## Resultados del modelo
- 1000 temperaturas sintéticas (10 a 40 °C), 800 entrenamiento / 200 evaluación, 100 épocas.
- Tamaño de `modelo.tflite`: 2.88 KB. Aciertos en las pruebas: 7/7.
- Cerca de 25 °C la probabilidad se acerca a 0.5: la red aprende una curva suave, no un corte exacto.

## Limitaciones
- Haar Cascade detecta rostros, no identifica personas.
- La detección de movimiento compara con un fondo fijo; las personas y los cambios de luz generan falsos positivos.
- La temperatura y la humedad son simuladas (no se usa Arduino ni DHT11).