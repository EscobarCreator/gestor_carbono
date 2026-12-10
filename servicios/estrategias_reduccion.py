"""Estrategias de reduccion (patron Strategy).

Responsable: Ian
Sprint: 3
"""
"""Estrategias y asesor para recomendar cómo reducir emisiones."""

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
        return [
            "Cambiar a focos LED",
            "Apagar equipos al salir",
            "Aprovechar la luz natural",
        ]


class EstrategiaTransporte(EstrategiaReduccion):
    """Consejos para bajar emisiones de transporte."""

    def recomendar(self):
        return [
            "Planear rutas más cortas",
            "Revisar presión de llantas y afinación",
            "Compartir viajes",
        ]


class EstrategiaResiduos(EstrategiaReduccion):
    """Consejos para manejar mejor los residuos."""

    def recomendar(self):
        return [
            "Separar basura",
            "Mandar cartón y papel a reciclaje",
            "Comprar con menos empaque",
        ]


class AsesorReduccion:
    """Elige qué estrategia aplicar según el tipo con más emisiones."""

    def __init__(self, empresa):
        self.empresa = empresa
        self.calculadora = CalculadoraHuella(empresa)
        self.estrategias = {
            "ConsumoEnergetico": EstrategiaEnergia(),
            "Transporte": EstrategiaTransporte(),
            "Residuo": EstrategiaResiduos(),
        }

    def tipo_mayor(self):
        """Regresa el nombre del tipo de actividad con más emisiones."""
        por_tipo = self.calculadora.por_tipo()
        if len(por_tipo) == 0:
            return None

        mayor_tipo = None
        mayor_valor = -1

        for tipo, emisiones in por_tipo.items():
            if emisiones > mayor_valor:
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
