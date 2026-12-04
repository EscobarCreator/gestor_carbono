"""Interfaz grafica con Tkinter.

Responsable: Angel
Sprint: 2-3
"""

import tkinter as tk
from tkinter import ttk, messagebox

from modelos.empresa import Empresa, Departamento
from modelos.actividad import ConsumoEnergetico, Transporte, Residuo
from servicios.calculadora_huella import CalculadoraHuella
from datos.gestor_db import GestorDB
from reportes.graficas import grafica_departamentos, grafica_tipos

# Ventana principal
ventana = tk.Tk()
ventana.title("Sistema de emisiones CO2")
ventana.geometry("850x700")
ventana.configure(bg="white")

azul = "#087F91"
oscuro = "#164C56"

# Estado real del sistema
empresa_actual = Empresa("EcoMex S.A.")
db = GestorDB()


def limpiar():
    for elemento in ventana.winfo_children():
        elemento.destroy()


def titulo(texto):
    tk.Label(
        ventana, text=texto,
        font=("Arial", 20, "bold"),
        fg=azul, bg="white"
    ).pack(pady=20)


def boton_menu():
    tk.Button(
        ventana, text="Menú",
        width=15, command=menu
    ).pack(pady=15)


def obtener_nombres_departamentos():
    return [d.nombre for d in empresa_actual.departamentos]


# PANTALLA 1: MENÚ
def menu():
    limpiar()
    titulo("MENÚ")

    tk.Label(
        ventana,
        text=f"Empresa activa: {empresa_actual.nombre}",
        font=("Arial", 13, "bold"),
        fg=oscuro, bg="white"
    ).pack(pady=5)

    tk.Label(
        ventana, text="Selecciona una opción:",
        font=("Arial", 12),
        fg=oscuro, bg="white"
    ).pack(pady=10)

    opciones = [
        ("1. Inicio / Empresa", empresa),
        ("2. Registrar actividad", actividad),
        ("3. Resultados y gráficas", resultados),
        ("4. Recomendaciones", recomendaciones),
    ]

    for texto, funcion in opciones:
        tk.Button(
            ventana, text=texto,
            width=30, height=2,
            command=funcion
        ).pack(pady=8)

    # Botones de persistencia en SQLite
    frame_db = tk.Frame(ventana, bg="white")
    frame_db.pack(pady=15)

    def guardar_bd():
        try:
            db.guardar_empresa(empresa_actual)
            messagebox.showinfo(
                "Guardado",
                f"Datos de '{empresa_actual.nombre}' guardados en carbono.db."
            )
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def cargar_bd():
        global empresa_actual
        try:
            cargada = db.cargar_empresa(empresa_actual.nombre)
            if cargada is None:
                raise ValueError(
                    f"No se encontró la empresa '{empresa_actual.nombre}' en carbono.db."
                )
            empresa_actual = cargada
            messagebox.showinfo(
                "Cargado",
                f"Se cargó '{empresa_actual.nombre}' con {len(empresa_actual.departamentos)} departamento(s)."
            )
            menu()
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    tk.Button(
        frame_db, text="Guardar en BD",
        width=16, command=guardar_bd
    ).grid(row=0, column=0, padx=8)

    tk.Button(
        frame_db, text="Cargar de BD",
        width=16, command=cargar_bd
    ).grid(row=0, column=1, padx=8)


# PANTALLA 2: EMPRESA
def empresa():
    limpiar()
    titulo("INICIO / EMPRESA")

    tk.Label(
        ventana, text="Nombre de la empresa:",
        bg="white"
    ).pack()

    entrada_nombre = tk.Entry(ventana, width=40)
    entrada_nombre.insert(0, empresa_actual.nombre)
    entrada_nombre.pack(pady=8)

    def actualizar_nombre():
        global empresa_actual
        try:
            nuevo_nombre = entrada_nombre.get().strip()
            if not nuevo_nombre:
                raise ValueError("El nombre de la empresa no puede estar vacío.")
            if nuevo_nombre != empresa_actual.nombre:
                nueva_empresa = Empresa(nuevo_nombre)
                for dep in empresa_actual.departamentos:
                    nueva_empresa.agregar_departamento(dep)
                empresa_actual = nueva_empresa
            messagebox.showinfo(
                "Empresa",
                f"Empresa activa: {empresa_actual.nombre}"
            )
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    tk.Button(
        ventana, text="Guardar nombre de empresa",
        command=actualizar_nombre
    ).pack(pady=5)

    tk.Label(
        ventana, text="Lista de departamentos:",
        bg="white"
    ).pack(pady=10)

    lista = tk.Listbox(ventana, width=45, height=6)
    lista.pack()

    for dep in empresa_actual.departamentos:
        lista.insert(tk.END, dep.nombre)

    entrada_departamento = tk.Entry(ventana, width=40)
    entrada_departamento.pack(pady=8)

    def agregar():
        try:
            nuevo = entrada_departamento.get().strip()
            if not nuevo:
                raise ValueError("Escribe el nombre del departamento.")
            if empresa_actual.buscar_departamento(nuevo) is not None:
                raise ValueError(f"El departamento '{nuevo}' ya existe.")

            dep = Departamento(nuevo)
            empresa_actual.agregar_departamento(dep)
            lista.insert(tk.END, dep.nombre)
            entrada_departamento.delete(0, tk.END)
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    tk.Button(
        ventana, text="Agregar departamento",
        command=agregar
    ).pack(pady=8)

    boton_menu()


# PANTALLA 3: REGISTRAR ACTIVIDAD
def actividad():
    limpiar()
    titulo("REGISTRAR ACTIVIDAD")

    calc = CalculadoraHuella(empresa_actual)

    formulario = tk.Frame(ventana, bg="white")
    formulario.pack(pady=5)

    def campo(texto, fila):
        tk.Label(
            formulario, text=texto,
            bg="white", fg=oscuro
        ).grid(row=fila, column=0, padx=10, pady=10)

    campo("Departamento:", 0)
    combo_departamento = ttk.Combobox(
        formulario, values=obtener_nombres_departamentos(),
        width=35, state="readonly"
    )
    combo_departamento.grid(row=0, column=1)

    campo("Clase:", 1)
    combo_clase = ttk.Combobox(
        formulario,
        values=["Luz", "Transporte", "Residuo"],
        width=35, state="readonly"
    )
    combo_clase.grid(row=1, column=1)

    campo("Tipo:", 2)
    combo_tipo = ttk.Combobox(
        formulario, width=35, state="readonly"
    )
    combo_tipo.grid(row=2, column=1)

    def cambiar_tipos(event=None):
        opciones = {
            "Luz": ["electricidad"],
            "Transporte": ["gasolina", "diesel"],
            "Residuo": ["relleno", "reciclaje"],
        }
        valores = opciones.get(combo_clase.get(), [])
        combo_tipo["values"] = valores
        combo_tipo.set(valores[0] if len(valores) == 1 else "")

    combo_clase.bind("<<ComboboxSelected>>", cambiar_tipos)

    campo("Descripción:", 3)
    entrada_descripcion = tk.Entry(formulario, width=38)
    entrada_descripcion.grid(row=3, column=1)

    campo("Cantidad (kWh / L / kg):", 4)
    entrada_cantidad = tk.Entry(formulario, width=38)
    entrada_cantidad.grid(row=4, column=1)

    etiqueta_total = tk.Label(
        ventana,
        text=f"Total de CO2: {calc.total():.2f} kg CO2e",
        font=("Arial", 13, "bold"),
        fg=azul, bg="white"
    )
    etiqueta_total.pack(pady=15)

    def guardar():
        nombre_dep = combo_departamento.get()
        clase = combo_clase.get()
        tipo = combo_tipo.get()
        descripcion = entrada_descripcion.get().strip()

        try:
            if not nombre_dep or not clase or not tipo:
                raise ValueError("Completa departamento, clase y tipo.")

            dep = empresa_actual.buscar_departamento(nombre_dep)
            if dep is None:
                raise ValueError("Departamento no encontrado.")

            cantidad = float(entrada_cantidad.get())
            if cantidad <= 0:
                raise ValueError("La cantidad debe ser mayor a cero.")

            if not descripcion:
                descripcion = f"{clase} ({tipo})"

            if clase == "Luz":
                nueva_actividad = ConsumoEnergetico(descripcion, cantidad)
            elif clase == "Transporte":
                nueva_actividad = Transporte(descripcion, cantidad, tipo)
            elif clase == "Residuo":
                nueva_actividad = Residuo(descripcion, cantidad, tipo)
            else:
                raise ValueError("Clase de actividad no válida.")

            dep.agregar_actividad(nueva_actividad)

            nuevo_total = CalculadoraHuella(empresa_actual).total()
            etiqueta_total.config(
                text=f"Total de CO2: {nuevo_total:.2f} kg CO2e"
            )

            entrada_descripcion.delete(0, tk.END)
            entrada_cantidad.delete(0, tk.END)

            messagebox.showinfo(
                "Guardado",
                f"Actividad registrada: {nueva_actividad.calcular_emisiones():.2f} kg CO2e."
            )

        except ValueError as e:
            messagebox.showerror("Error", str(e))

    tk.Button(
        ventana, text="Guardar",
        width=18, command=guardar
    ).pack(pady=10)

    boton_menu()


# PANTALLA 4: RESULTADOS Y GRÁFICAS
def resultados():
    limpiar()
    titulo("RESULTADOS")

    calc = CalculadoraHuella(empresa_actual)
    total_emisiones = calc.total()

    tk.Label(
        ventana,
        text=f"Total de {empresa_actual.nombre}: {total_emisiones:.2f} kg CO2e",
        font=("Arial", 16, "bold"),
        fg=azul, bg="white"
    ).pack(pady=10)

    mayor = calc.departamento_mayor()
    if mayor is not None:
        nombre_mayor = mayor.nombre if hasattr(mayor, "nombre") else str(mayor)
        emisiones_mayor = (
            mayor.calcular_emisiones()
            if hasattr(mayor, "calcular_emisiones")
            else calc.por_departamento().get(nombre_mayor, 0.0)
        )
        texto_mayor = f"Departamento con más emisiones: {nombre_mayor} ({emisiones_mayor:.2f} kg CO2e)"
    else:
        texto_mayor = "Departamento con más emisiones: Sin datos"

    tk.Label(
        ventana,
        text=texto_mayor,
        font=("Arial", 12, "bold"),
        fg=oscuro, bg="white"
    ).pack(pady=5)

    tk.Label(
        ventana, text="Desglose por departamento:",
        font=("Arial", 13),
        fg=oscuro, bg="white"
    ).pack(pady=10)

    totales_dep = calc.por_departamento()
    if totales_dep:
        for dep, total_dep in totales_dep.items():
            tk.Label(
                ventana,
                text=f"{dep}: {total_dep:.2f} kg CO2e",
                bg="white", font=("Arial", 11)
            ).pack(pady=3)
    else:
        tk.Label(
            ventana,
            text="Aún no hay departamentos o actividades registradas.",
            bg="white", fg="gray"
        ).pack(pady=5)

    # Botones para abrir gráficas de Matplotlib
    frame_graficas = tk.Frame(ventana, bg="white")
    frame_graficas.pack(pady=20)

    def abrir_grafica_departamentos():
        try:
            grafica_departamentos(empresa_actual)
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def abrir_grafica_tipos():
        try:
            grafica_tipos(empresa_actual)
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    tk.Button(
        frame_graficas,
        text="Gráfica por departamento",
        width=24,
        command=abrir_grafica_departamentos
    ).grid(row=0, column=0, padx=10)

    tk.Button(
        frame_graficas,
        text="Gráfica por tipo",
        width=24,
        command=abrir_grafica_tipos
    ).grid(row=0, column=1, padx=10)

    boton_menu()


# PANTALLA 5: RECOMENDACIONES
def recomendaciones():
    limpiar()
    titulo("RECOMENDACIONES")

    calc = CalculadoraHuella(empresa_actual)
    total_emisiones = calc.total()

    tk.Label(
        ventana,
        text=f"Análisis de reducción para {empresa_actual.nombre}:",
        font=("Arial", 14, "bold"),
        fg=oscuro, bg="white"
    ).pack(pady=15)

    if total_emisiones == 0:
        mensajes = [
            "No hay emisiones registradas todavía. Registra actividades o carga una empresa desde la base de datos para generar recomendaciones."
        ]
    else:
        por_tipo = calc.por_tipo()
        tipo_mayor = max(por_tipo, key=por_tipo.get)
        sugerencias_tipo = {
            "ConsumoEnergetico": "Tu mayor fuente de emisiones es el consumo eléctrico. Prioriza iluminación LED, apagado automático de equipos y revisión de horarios pico.",
            "Transporte": "Tu mayor fuente de emisiones es el transporte. Optimiza rutas de reparto, mantén la presión de neumáticos y evalúa vehículos híbridos o eléctricos.",
            "Residuo": "Tu mayor fuente de emisiones son los residuos. Incrementa la separación en origen y redirige desechos de relleno sanitario hacia reciclaje.",
        }
        mensajes = [
            f"Huella total actual: {total_emisiones:.2f} kg CO2e.",
            sugerencias_tipo.get(tipo_mayor, ""),
            "Establece metas trimestrales por departamento y monitorea los avances en las gráficas.",
        ]

    for msg in mensajes:
        if msg:
            tk.Label(
                ventana, text=msg,
                font=("Arial", 12),
                bg="white", fg=oscuro,
                wraplength=650
            ).pack(pady=12)

    boton_menu()


if __name__ == "__main__":
    menu()
    ventana.mainloop()
