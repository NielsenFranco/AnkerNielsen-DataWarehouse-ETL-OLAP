import pandas as pd  # Librería para manejo de datos
import time  # Para simular tiempos de espera
import tkinter as tk  # Librería para interfaz gráfica
from tkinter import ttk, messagebox  # Componentes de Tkinter: Progressbar y ventanas de mensaje

# ========================
# Función principal ETL
# ========================
def run_etl(progress, status_text):
    # Lista de pasos para mostrar en la barra de estado
    steps = [
        "Extrayendo datos...",
        "Transformando nombres de productos...",
        "Uniendo tablas...",
        "Calculando total...",
        "Asignando regiones...",
        "Guardando archivos..."
    ]
    
    # ========================
    # ETAPA 1: EXTRACT (Extracción)
    # ========================
    status_text.set(steps[0])  # Actualiza texto de estado
    root.update()  # Refresca la interfaz
    time.sleep(0.5)  # Simula tiempo de carga
    productos = pd.read_excel('productos.xlsx')  # Carga datos de productos
    ventas = pd.read_excel('ventas.xlsx', parse_dates=['fecha'])  # Carga datos de ventas y convierte columna fecha a datetime
    regiones = pd.read_excel('regiones.xlsx')  # Carga datos de regiones
    
    progress['value'] += 16.6  # Actualiza progreso
    root.update()
    
    # ========================
    # ETAPA 2: TRANSFORM (Transformación)
    # ========================
    status_text.set(steps[1])  # Mensaje de transformación de nombres
    root.update()
    time.sleep(0.5)
    productos['nombre_producto'] = productos['nombre_producto'].str.strip().str.title()  
    # Elimina espacios al inicio/final y capitaliza la primera letra de cada palabra
    
    progress['value'] += 16.6
    root.update()
    
    status_text.set(steps[2])  # Mensaje de unión de tablas
    root.update()
    time.sleep(0.5)
    ventas = ventas.merge(productos, on='id_producto', how='left')  
    # Combina ventas con información de productos mediante join (left join)
    
    progress['value'] += 16.6
    root.update()
    
    status_text.set(steps[3])  # Mensaje de cálculo total
    root.update()
    time.sleep(0.5)
    ventas['total'] = ventas['cantidad'] * ventas['precio']  
    # Calcula la columna "total" multiplicando cantidad por precio unitario
    
    progress['value'] += 16.6
    root.update()
    
    status_text.set(steps[4])  # Mensaje de asignación de regiones
    root.update()
    time.sleep(0.5)
    ventas = ventas.merge(regiones, on='cod_region', how='left')  
    # Asigna nombre de región a cada venta mediante join con tabla de regiones
    
    progress['value'] += 16.6
    root.update()
    
    # ========================
    # ETAPA 3: LOAD (Carga)
    # ========================
    status_text.set(steps[5])  # Mensaje de carga final
    root.update()
    time.sleep(0.5)
    hechos_ventas = ventas[['id_venta', 'fecha', 'id_producto', 'nombre_producto',
                            'categoria', 'cantidad', 'precio', 'total',
                            'cod_region', 'nombre_region']]  
    # Selecciona solo las columnas finales necesarias para el Data Warehouse
    hechos_ventas.to_csv('hechos_ventas.csv', index=False)  # Guarda CSV
    hechos_ventas.to_excel('hechos_ventas.xlsx', index=False)  # Guarda Excel
    
    progress['value'] = 100  # Barra de progreso completa
    root.update()
    status_text.set("¡Proceso ETL completado!")  # Mensaje final
    messagebox.showinfo("ETL", "Archivos generados: hechos_ventas.csv y hechos_ventas.xlsx")  
    # Muestra ventana informativa al usuario

# ========================
# Interfaz gráfica con Tkinter
# ========================
root = tk.Tk()  # Crear ventana principal
root.title("Actividad 3 - ETL TechRetail")  # Título de la ventana
root.geometry("500x200")  # Tamaño de la ventana

status_text = tk.StringVar()  # Variable para mostrar mensajes de estado
status_text.set("Presiona 'Iniciar ETL' para comenzar")  # Mensaje inicial

label_status = tk.Label(root, textvariable=status_text, font=("Arial", 12))  
# Label que muestra el estado actual
label_status.pack(pady=20)

progress = ttk.Progressbar(root, orient="horizontal", length=400, mode="determinate")  
# Barra de progreso
progress.pack(pady=10)

start_btn = tk.Button(root, text="Iniciar ETL", command=lambda: run_etl(progress, status_text))  
# Botón para iniciar el ETL
start_btn.pack(pady=20)

root.mainloop()  # Ejecuta el bucle principal de la ventana
