"""Interfaz grafica con Tkinter.

Responsable: Angel
Sprint: 2-3
Se ejecuta con: python -m interfaz.app
Usa las mismas clases y factores que el menú de consola (main.py).
"""

import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

from modelos.empresa import Empresa
from modelos.departamento import Departamento
from modelos.actividad import ConsumoEnergetico, Transporte, Residuo
from servicios.calculadora_huella import CalculadoraHuella
from servicios.estrategias_reduccion import AsesorReduccion
from datos.gestor_db import GestorDB
from reportes.graficas import grafica_departamentos, grafica_tipos
from reportes.generador_reportes import GeneradorReportes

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
    """Elimina todos los widgets actuales de la ventana principal."""
    for elemento in ventana.winfo_children():
        elemento.destroy()


def titulo(texto):
    """Dibuja el encabezado principal de la pantalla actual."""
    tk.Label(
        ventana, text=texto,
        font=("Arial", 20, "bold"),
        fg=azul, bg="white"
    ).pack(pady=20)


def boton_menu():
    """Agrega un botón para regresar a la pantalla del menú principal."""
    tk.Button(
        ventana, text="Menú",
        width=15, command=menu
    ).pack(pady=15)


NOMBRES_TIPO = GeneradorReportes.NOMBRES_TIPO  # "ConsumoEnergetico" -> "Luz", etc.


def obtener_nombres_departamentos():
    """Regresa una lista con los nombres de los departamentos de la empresa activa."""
    return [d.nombre for d in empresa_actual.departamentos]


def mostrar_figura(figura, titulo_ventana):
    """Muestra una figura de Matplotlib en una ventana hija de Tkinter."""
    hija = tk.Toplevel(ventana)
    hija.title(titulo_ventana)
    lienzo = FigureCanvasTkAgg(figura, master=hija)
    lienzo.draw()
    NavigationToolbar2Tk(lienzo, hija)  # barra para guardar o hacer zoom
    lienzo.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    return hija


# PANTALLA 1: MENÚ
def menu():
    """Muestra la pantalla del menú principal con navegación y botones de base de datos."""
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
        """Guarda los datos de la empresa activa en carbono.db."""
        try:
            db.guardar_empresa(empresa_actual)
            messagebox.showinfo(
                "Guardado",
                f"Datos de '{empresa_actual.nombre}' guardados en carbono.db."
            )
        except sqlite3.Error:
            messagebox.showerror("Error", "No se pudieron guardar los datos en la base de datos")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def cargar_bd():
        """Carga desde carbono.db los datos de la empresa activa previa confirmación."""
        global empresa_actual
        try:
            cargada = db.cargar_empresa(empresa_actual.nombre)
            # cargar_empresa() regresa una empresa vacía si no hay nada guardado;
            # en ese caso se conservan los datos que ya están en pantalla
            if len(cargada.departamentos) == 0:
                raise ValueError(
                    f"No hay datos guardados de '{empresa_actual.nombre}' en carbono.db."
                )
            if len(empresa_actual.departamentos) > 0 and not messagebox.askyesno(
                "Cargar",
                "Los datos que están en pantalla se reemplazarán por los guardados. ¿Continuar?"
            ):
                return
            empresa_actual = cargada
            messagebox.showinfo(
                "Cargado",
                f"Se cargó '{empresa_actual.nombre}' con {len(empresa_actual.departamentos)} departamento(s)."
            )
            menu()
        except sqlite3.Error:
            messagebox.showerror("Error", "No se pudieron cargar los datos de la base de datos")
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
    """Muestra la pantalla para editar el nombre de la empresa y agregar departamentos."""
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
        """Actualiza el nombre de la empresa activa conservando sus departamentos."""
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
        """Valida y agrega un nuevo departamento a la empresa y a la lista visual."""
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
    """Muestra el formulario para registrar una actividad emisora en un departamento."""
    limpiar()
    titulo("REGISTRAR ACTIVIDAD")

    calc = CalculadoraHuella(empresa_actual)

    formulario = tk.Frame(ventana, bg="white")
    formulario.pack(pady=5)

    def campo(texto, fila):
        """Coloca la etiqueta de un campo en la fila indicada del formulario."""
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
        """Actualiza las opciones del selector de tipo según la clase elegida."""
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
        """Valida el formulario, registra la actividad y actualiza el total mostrado."""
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

            try:
                cantidad = float(entrada_cantidad.get())
            except ValueError:
                # float() da un error en inglés; lo cambiamos por uno en español
                raise ValueError("La cantidad debe ser un número (por ejemplo 1200).")
            # Las demás reglas (negativos, infinito) las revisa la clase Actividad,
            # igual que en el menú de consola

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
    """Muestra los totales, desgloses, botones de gráficas y exportación a TXT."""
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
    if mayor is not None and total_emisiones > 0:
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

    totales_dep = calc.por_departamento()
    tk.Label(
        ventana, text="Desglose por departamento:",
        font=("Arial", 13),
        fg=oscuro, bg="white"
    ).pack(pady=(10, 2))
    if totales_dep:
        for dep, total_dep in totales_dep.items():
            tk.Label(
                ventana,
                text=f"{dep}: {total_dep:.2f} kg CO2e",
                bg="white", font=("Arial", 11)
            ).pack(pady=1)
    else:
        tk.Label(
            ventana,
            text="Aún no hay departamentos o actividades registradas.",
            bg="white", fg="gray"
        ).pack(pady=5)

    tk.Label(
        ventana, text="Desglose por tipo:",
        font=("Arial", 13),
        fg=oscuro, bg="white"
    ).pack(pady=(10, 2))
    for clave, total_tipo in calc.por_tipo().items():
        tk.Label(
            ventana,
            text=f"{NOMBRES_TIPO.get(clave, clave)}: {total_tipo:.2f} kg CO2e",
            bg="white", font=("Arial", 11)
        ).pack(pady=1)

    # Botones para abrir gráficas de Matplotlib y generar el reporte
    frame_graficas = tk.Frame(ventana, bg="white")
    frame_graficas.pack(pady=15)

    def abrir_grafica_departamentos():
        """Genera y muestra la gráfica de barras por departamento en una ventana hija."""
        try:
            figura = grafica_departamentos(empresa_actual, mostrar=False)
            mostrar_figura(figura, "Gráfica por departamento")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def abrir_grafica_tipos():
        """Genera y muestra la gráfica de pastel por tipo en una ventana hija."""
        try:
            figura = grafica_tipos(empresa_actual, mostrar=False)
            mostrar_figura(figura, "Gráfica por tipo")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def guardar_reporte():
        """Pide una ruta y guarda el reporte de la empresa en formato TXT."""
        ruta = filedialog.asksaveasfilename(
            title="Guardar reporte",
            defaultextension=".txt",
            initialfile="reporte_carbono.txt",
            filetypes=[("Archivo de texto", "*.txt")]
        )
        if not ruta:
            return  # el usuario canceló
        try:
            GeneradorReportes(empresa_actual).guardar_txt(ruta)
            messagebox.showinfo("Reporte", f"Reporte guardado en:\n{ruta}")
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

    tk.Button(
        frame_graficas,
        text="Generar reporte .txt",
        width=24,
        command=guardar_reporte
    ).grid(row=0, column=2, padx=10)

    boton_menu()


# PANTALLA 5: RECOMENDACIONES
def recomendaciones():
    """Muestra las recomendaciones de reducción calculadas por AsesorReduccion."""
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

    # Las recomendaciones salen de AsesorReduccion (patrón Strategy), igual que en la consola
    asesor = AsesorReduccion(empresa_actual)
    tipo = asesor.tipo_mayor()
    if total_emisiones == 0 or tipo is None:
        mensajes = [
            "No hay emisiones registradas todavía. Registra actividades o carga una empresa desde la base de datos para generar recomendaciones."
        ]
    else:
        mensajes = [
            f"Huella total actual: {total_emisiones:.2f} kg CO2e.",
            f"Tu mayor fuente de emisiones es: {NOMBRES_TIPO.get(tipo, tipo)} "
            f"({calc.por_tipo()[tipo]:.2f} kg CO2e). Consejos:",
        ]
        mensajes += [f"• {consejo}" for consejo in asesor.recomendaciones()]

    for msg in mensajes:
        if msg:
            tk.Label(
                ventana, text=msg,
                font=("Arial", 12),
                bg="white", fg=oscuro,
                wraplength=650
            ).pack(pady=12)

    boton_menu()


def cerrar_ventana():
    """Cierra la conexión con la base de datos y destruye la ventana principal."""
    db.cerrar()
    ventana.destroy()


ventana.protocol("WM_DELETE_WINDOW", cerrar_ventana)


if __name__ == "__main__":
    menu()
    ventana.mainloop()
