"""CalculadoraHuella: emisiones por departamento, por tipo y total.

Responsable: Miguel
Sprint: 2
"""


import math


class CalculadoraHuella:
    """Calcula la huella de una empresa por departamento, por tipo y total."""

    def __init__(self, empresa):
        """Inicializa la calculadora con la empresa a analizar."""
        self._empresa = empresa

    def total(self):
        """Regresa el total de emisiones de la empresa en kg de CO2e."""
        return self._empresa.calcular_emisiones_total()

    def por_departamento(self):
        """Regresa un diccionario con las emisiones totales por nombre de departamento."""
        resultado = {}
        for depto in self._empresa.departamentos:
            resultado[depto.nombre] = depto.calcular_emisiones()
        return resultado

    def por_tipo(self):
        """Regresa un diccionario con las emisiones agrupadas por clase de actividad."""
        resultado = {"ConsumoEnergetico": 0, "Transporte": 0, "Residuo": 0}
        for depto in self._empresa.departamentos:
            for actividad in depto.actividades:
                resultado[type(actividad).__name__] += actividad.calcular_emisiones()
        return resultado

    def departamento_mayor(self):
        """Regresa el departamento con más emisiones mayores a cero, o None si no hay."""
        mayor = None
        mayor_emisiones = 0.0
        for depto in self._empresa.departamentos:
            emisiones = depto.calcular_emisiones()
            if emisiones > mayor_emisiones and not math.isclose(emisiones, mayor_emisiones, abs_tol=1e-9):
                mayor_emisiones = emisiones
                mayor = depto
        return mayor

