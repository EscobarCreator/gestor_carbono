"""Estrategias y asesor para recomendar cómo reducir emisiones (patrón Strategy).

Responsable: Ian
Sprint: 3
"""

import math
from abc import ABC, abstractmethod
from servicios.calculadora_huella import CalculadoraHuella


class EstrategiaReduccion(ABC):
    """Forma de recomendar cómo bajar emisiones"""

    @abstractmethod
    def recomendar(self):
        """Regresa una lista de consejos para reducir emisiones."""
        pass


class EstrategiaEnergia(EstrategiaReduccion):
    """Consejos para bajar el consumo eléctrico."""

    def recomendar(self):
        """Regresa consejos para reducir el consumo de energía eléctrica."""
        return [
            "Cambiar a focos LED",
            "Apagar equipos al salir",
            "Aprovechar la luz natural",
        ]


class EstrategiaTransporte(EstrategiaReduccion):
    """Consejos para bajar emisiones de transporte."""

    def recomendar(self):
        """Regresa consejos para reducir las emisiones de transporte."""
        return [
            "Planear rutas más cortas",
            "Revisar presión de llantas y afinación",
            "Compartir viajes",
        ]


class EstrategiaResiduos(EstrategiaReduccion):
    """Consejos para manejar mejor los residuos."""

    def recomendar(self):
        """Regresa consejos para reducir y gestionar mejor los residuos."""
        return [
            "Separar basura",
            "Mandar cartón y papel a reciclaje",
            "Comprar con menos empaque",
        ]


class AsesorReduccion:
    """Elige qué estrategia aplicar según el tipo con más emisiones."""

    def __init__(self, empresa):
        """Inicializa el asesor con la empresa, su calculadora y las tres estrategias."""
        self.empresa = empresa
        self.calculadora = CalculadoraHuella(empresa)
        self.estrategias = {
            "ConsumoEnergetico": EstrategiaEnergia(),
            "Transporte": EstrategiaTransporte(),
            "Residuo": EstrategiaResiduos(),
        }

    def tipo_mayor(self):
        """Regresa el nombre del tipo de actividad con más emisiones.

        Si no hay emisiones regresa None. Si dos tipos empatan, se queda el
        primero en el orden de por_tipo(): ConsumoEnergetico, Transporte, Residuo.
        """
        por_tipo = self.calculadora.por_tipo()
        if len(por_tipo) == 0:
            return None

        mayor_tipo = None
        mayor_valor = 0

        for tipo, emisiones in por_tipo.items():
            # Solo cambia si es mayor de verdad; diferencias de redondeo
            # (como 119.88 contra 119.88000000000001) cuentan como empate
            if emisiones > mayor_valor and not math.isclose(emisiones, mayor_valor, abs_tol=1e-9):
                mayor_valor = emisiones
                mayor_tipo = tipo

        return mayor_tipo

    def recomendaciones(self):
        """Regresa las recomendaciones del tipo que más emite."""
        if self.calculadora.total() == 0:
            return ["Todavía no hay datos para recomendar"]

        tipo_top = self.tipo_mayor()
        if tipo_top is None or tipo_top not in self.estrategias:
            return ["Todavía no hay datos para recomendar"]

        estrategia = self.estrategias[tipo_top]
        return estrategia.recomendar()
