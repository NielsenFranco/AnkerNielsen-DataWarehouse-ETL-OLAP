import pandas as pd
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import ttk, messagebox

# ========================
# Funcion principal OLAP
# ========================
def run_olap(progress, status_text, text_box):
    # Intentar cargar los datos del archivo generado en la Actividad 3
    try:
        status_text.set("Cargando datos...")
        root.update()
        hechos_ventas = pd.read_excel('hechos_ventas.xlsx', parse_dates=['fecha'])
    except FileNotFoundError:
        # Mostrar mensaje de error si no existe el archivo
        messagebox.showerror("Error", "Archivo 'hechos_ventas.xlsx' no encontrado.\nEjecuta primero Actividad 3.")
        return

    # Avanzar barra de progreso
    progress['value'] = 10
    status_text.set("Preparando datos...")
    root.update()

    # ========================
    # Preparar columnas auxiliares para analisis OLAP
    # ========================
    hechos_ventas['mes'] = hechos_ventas['fecha'].dt.month
    hechos_ventas['semana'] = hechos_ventas['fecha'].dt.isocalendar().week
    progress['value'] = 30
    root.update()

    # ========================
    # Drill-down: Agrupar por mes y semana
    # ========================
    status_text.set("Calculando Drill-down...")
    drill_down = hechos_ventas.groupby(['mes','semana']).agg({'total':'sum','cantidad':'sum'}).round(2)
    progress['value'] = 50
    root.update()

    # ========================
    # Slice: Agrupar por region
    # ========================
    status_text.set("Calculando Slice por region...")
    slice_region = hechos_ventas.groupby('nombre_region').agg({'total':'sum','cantidad':'sum'}).round(2)
    progress['value'] = 65
    root.update()

    # ========================
    # Slice: Agrupar por categoria
    # ========================
    status_text.set("Calculando Slice por categoria...")
    slice_categoria = hechos_ventas.groupby('categoria').agg({'total':'sum','cantidad':'sum'}).round(2)
    progress['value'] = 75
    root.update()

    # ========================
    # Tabla dinamica OLAP
    # ========================
    status_text.set("Generando tabla dinamica OLAP...")
    tabla_dinamica = hechos_ventas.pivot_table(
        values='total',
        index=['nombre_region','categoria'],
        columns='mes',
        aggfunc='sum',
        fill_value=0
    ).round(2)
    tabla_dinamica.to_csv('tabla_dinamica_olap.csv')
    progress['value'] = 85
    root.update()

    # ========================
    # Preguntas automaticas
    # ========================
    status_text.set("Calculando preguntas y respuestas...")
    producto_top = hechos_ventas.groupby('nombre_producto')['total'].sum().idxmax()
    monto_producto = hechos_ventas.groupby('nombre_producto')['total'].sum().max()
    region_top = hechos_ventas.groupby('nombre_region')['total'].sum().idxmax()
    monto_region = hechos_ventas.groupby('nombre_region')['total'].sum().max()
    total_ventas = hechos_ventas['total'].sum()
    transacciones = len(hechos_ventas)
    ticket_promedio = total_ventas / transacciones

    # Mostrar resultados en el text_box de la interfaz
    text_box.delete("1.0", tk.END)
    text_box.insert(tk.END, "Preguntas y respuestas automaticas:\n\n")
    text_box.insert(tk.END, f"1- Producto con mayor facturacion ---> {producto_top} : ${monto_producto:,.2f}\n")
    text_box.insert(tk.END, f"2- Region con mayor ingresos ---> {region_top} : ${monto_region:,.2f}\n")
    text_box.insert(tk.END, f"3- Total de ventas ---> ${total_ventas:,.2f}\n")
    text_box.insert(tk.END, f"4- Ticket promedio por venta ---> ${ticket_promedio:,.2f}\n")

    # ========================
    # Guardar respuestas en un archivo TXT
    # ========================
    with open("respuestas_olap.txt", "w") as f:
        f.write("Preguntas y respuestas automaticas:\n\n")
        f.write(f"1- Producto con mayor facturacion ---> {producto_top} : ${monto_producto:,.2f}\n")
        f.write(f"2- Region con mayor ingresos ---> {region_top} : ${monto_region:,.2f}\n")
        f.write(f"3- Total de ventas ---> ${total_ventas:,.2f}\n")
        f.write(f"4- Ticket promedio por venta ---> ${ticket_promedio:,.2f}\n")
        f.write("\nConclusiones del analista:\n")
        f.write(f"- El producto mas rentable es {producto_top}, generando mayor facturacion.\n")
        f.write(f"- La region mas rentable es {region_top}.\n")
        f.write(f"- El ticket promedio indica cuanto gasta en promedio cada transaccion.\n")

    progress['value'] = 95
    status_text.set("Generando grafico resumen...")
    root.update()

    # ========================
    # Grafico resumen
    # ========================
    plt.figure(figsize=(8,6))
    categorias = ['Producto mas facturado','Region mas rentable','Total ventas','Ticket promedio']
    valores = [monto_producto, monto_region, total_ventas, ticket_promedio]
    colores = ['#4A90E2','#F5A623','#7ED321','#9013FE']

    plt.barh(categorias, valores, color=colores)
    plt.title(f"Resumen OLAP\nProducto: {producto_top} | Region: {region_top}", fontsize=13)
    plt.xlabel("Monto ($)")
    plt.grid(axis='x', linestyle='--', alpha=0.6)
    for i, v in enumerate(valores):
        plt.text(v + (v*0.01), i, f"${v:,.2f}", va='center', fontsize=10)
    plt.tight_layout()
    plt.savefig("grafico_olap.png")  # Guardar grafico en archivo
    plt.show()

    progress['value'] = 100
    status_text.set("Analisis OLAP completado!")

# ========================
# Interfaz grafica con Tkinter
# ========================
root = tk.Tk()
root.title("Actividad 4 - OLAP TechRetail")
root.geometry("600x500")

status_text = tk.StringVar()
status_text.set("Presiona 'Iniciar OLAP' para comenzar")

# Etiqueta para mostrar el estado
label_status = tk.Label(root, textvariable=status_text, font=("Arial",12))
label_status.pack(pady=10)

# Barra de progreso
progress = ttk.Progressbar(root, orient="horizontal", length=500, mode="determinate")
progress.pack(pady=10)

# Caja de texto para mostrar preguntas y respuestas
text_box = tk.Text(root, height=10, width=70)
text_box.pack(pady=10)

# Boton para iniciar el analisis
start_btn = tk.Button(root, text="Iniciar OLAP", command=lambda: run_olap(progress, status_text, text_box))
start_btn.pack(pady=10)

root.mainloop()
