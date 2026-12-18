"""
Módulo para generar gráficas de emisiones de carbono con Matplotlib.
Responsable: Angel
Sprint: 3

Las dos funciones regresan la figura (matplotlib.figure.Figure):
- mostrar=True (consola): abre la ventana de Matplotlib con plt.show().
- mostrar=False (ventana de Tkinter y pruebas): solo arma la figura para
  incrustarla o guardarla con figura.savefig(ruta).
"""

from matplotlib.figure import Figure

from servicios.calculadora_huella import CalculadoraHuella

ETIQUETAS_TIPO = {
    "ConsumoEnergetico": "Luz",
    "Transporte": "Transporte",
    "Residuo": "Residuos",
}
COLORES_TIPO = {
    "ConsumoEnergetico": "#F2B134",
    "Transporte": "#087F91",
    "Residuo": "#7A9E3B",
}


def _nueva_figura(tamano, mostrar):
    """Crea una figura de Matplotlib con pyplot si se va a mostrar o aislada si no.

    Parámetros:
        tamano: Tupla (ancho, alto) en pulgadas.
        mostrar: Si es True usa plt.figure() para abrir ventana; si es False usa Figure().
    Regresa:
        Instancia de matplotlib.figure.Figure.
    """
    if mostrar:
        import matplotlib.pyplot as plt  # solo la consola necesita pyplot
        return plt.figure(figsize=tamano)
    return Figure(figsize=tamano)


def _terminar(figura, mostrar):
    """Ajusta los márgenes de la figura y opcionalmente la muestra en pantalla.

    Parámetros:
        figura: Figura ya dibujada.
        mostrar: Si es True llama a plt.show().
    Regresa:
        La misma figura lista para guardarse o incrustarse.
    """
    figura.tight_layout()
    if mostrar:
        import matplotlib.pyplot as plt
        plt.show()
    return figura


def grafica_departamentos(empresa, mostrar=True):
    """Dibuja una gráfica de barras con las emisiones por departamento (kg CO2e)."""
    calc = CalculadoraHuella(empresa)
    if calc.total() == 0:
        raise ValueError("No hay datos para graficar")

    datos = calc.por_departamento()
    departamentos = list(datos.keys())
    emisiones = list(datos.values())

    figura = _nueva_figura((8, 5), mostrar)
    ejes = figura.add_subplot(111)
    barras = ejes.bar(departamentos, emisiones, color="#087F91")
    ejes.bar_label(barras, labels=[f"{valor:,.1f}" for valor in emisiones], padding=3)
    ejes.set_title(f"Emisiones por departamento · {empresa.nombre}")
    ejes.set_xlabel("Departamento")
    ejes.set_ylabel("kg CO2e")
    ejes.set_ylim(0, max(emisiones) * 1.15)
    ejes.grid(axis="y", alpha=0.3)
    ejes.set_axisbelow(True)
    return _terminar(figura, mostrar)


def grafica_tipos(empresa, mostrar=True):
    """Dibuja una gráfica de pastel con el porcentaje de emisiones por tipo."""
    calc = CalculadoraHuella(empresa)
    if calc.total() == 0:
        raise ValueError("No hay datos para graficar")

    datos = calc.por_tipo()
    # Los tipos en cero no se dibujan, así no se encimen etiquetas de 0 %
    claves = [clave for clave in ETIQUETAS_TIPO if datos.get(clave, 0) > 0]
    valores = [datos[clave] for clave in claves]
    etiquetas = [f"{ETIQUETAS_TIPO[clave]}\n{datos[clave]:,.1f} kg CO2e" for clave in claves]

    figura = _nueva_figura((7, 6), mostrar)
    ejes = figura.add_subplot(111)
    # startangle=0 deja los pedazos chicos a la derecha, lejos del título
    ejes.pie(valores, labels=etiquetas, autopct="%1.1f%%", startangle=0,
             colors=[COLORES_TIPO[clave] for clave in claves],
             wedgeprops={"edgecolor": "white"})
    ejes.set_title(f"Emisiones por tipo · {empresa.nombre}\n"
                   f"Total: {calc.total():,.1f} kg CO2e", pad=18)
    ejes.axis("equal")
    return _terminar(figura, mostrar)
