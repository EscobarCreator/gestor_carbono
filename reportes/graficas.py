"""
Módulo para generar gráficas de emisiones de carbono con Matplotlib.
Responsable: Angel
Sprint: 3
"""

import matplotlib.pyplot as plt
from servicios.calculadora_huella import CalculadoraHuella


def grafica_departamentos(empresa):
    """Dibuja una gráfica de barras con las emisiones por departamento."""
    calc = CalculadoraHuella(empresa)
    if calc.total() == 0:
        raise ValueError("No hay datos para graficar")

    datos = calc.por_departamento()
    departamentos = list(datos.keys())
    emisiones = list(datos.values())

    plt.figure(figsize=(8, 5))
    plt.bar(departamentos, emisiones)
    plt.title("Emisiones por departamento")
    plt.ylabel("kg CO2e")
    plt.tight_layout()
    plt.show()


def grafica_tipos(empresa):
    """Dibuja una gráfica de pastel con las emisiones por tipo."""
    calc = CalculadoraHuella(empresa)
    if calc.total() == 0:
        raise ValueError("No hay datos para graficar")

    datos = calc.por_tipo()
    etiquetas = ["Luz", "Transporte", "Residuos"]
    valores = [
        datos.get("ConsumoEnergetico", 0.0),
        datos.get("Transporte", 0.0),
        datos.get("Residuo", 0.0),
    ]

    plt.figure(figsize=(6, 6))
    plt.pie(valores, labels=etiquetas, autopct="%1.1f%%", startangle=90)
    plt.title("Emisiones por tipo")
    plt.tight_layout()
    plt.show()
