"""CalculadoraHuella: emisiones por departamento, por tipo y total.

Responsable: Miguel
Sprint: 2
"""


import math


class CalculadoraHuella:
    """Calcula la huella de una empresa por departamento, por tipo y total."""

    def __init__(self, empresa):
        self._empresa = empresa

    def total(self):
        return self._empresa.calcular_emisiones_total()

    def por_departamento(self):
        resultado = {}
        for depto in self._empresa.departamentos:
            resultado[depto.nombre] = depto.calcular_emisiones()
        return resultado

    def por_tipo(self):
        resultado = {"ConsumoEnergetico": 0, "Transporte": 0, "Residuo": 0}
        for depto in self._empresa.departamentos:
            for actividad in depto.actividades:
                resultado[type(actividad).__name__] += actividad.calcular_emisiones()
        return resultado

    def departamento_mayor(self):
        mayor = None
        mayor_emisiones = 0.0
        for depto in self._empresa.departamentos:
            emisiones = depto.calcular_emisiones()
            if emisiones > mayor_emisiones and not math.isclose(emisiones, mayor_emisiones, abs_tol=1e-9):
                mayor_emisiones = emisiones
                mayor = depto
        return mayor

