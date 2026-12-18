"""Clase abstracta Actividad y sus hijas: ConsumoEnergetico, Transporte y Residuo.

Responsable: Ian
Sprint: 2
"""
import math
from abc import ABC, abstractmethod


class Actividad(ABC):
    """Actividad corporativa que genera emisiones de CO2e (clase abstracta)."""

    def __init__(self, descripcion, cantidad):
        """Inicializa la descripción y la cantidad de la actividad.

        Parámetros:
            descripcion: Texto que describe la actividad; no puede estar vacío.
            cantidad: Número finito no negativo (int o float, no bool).
        Lanza:
            ValueError: Si la descripción está vacía o la cantidad no es válida.
        """
        if not descripcion or not str(descripcion).strip():
            raise ValueError("La actividad necesita una descripción")
        # True y False no cuentan como cantidad (en Python True vale 1)
        if isinstance(cantidad, bool) or not isinstance(cantidad, (int, float)) or cantidad < 0:
            raise ValueError("La cantidad debe ser un número positivo")
        # float("nan") y float("inf") son números para Python, pero no son cantidades reales
        if not math.isfinite(cantidad):
            raise ValueError("La cantidad debe ser un número finito")
        self._descripcion = str(descripcion).strip()
        self._cantidad = cantidad

    @property
    def descripcion(self):
        """Descripción de la actividad."""
        return self._descripcion

    @property
    def cantidad(self):
        """Cantidad registrada de la actividad."""
        return self._cantidad

    @abstractmethod
    def calcular_emisiones(self):
        """Regresa las emisiones en kg de CO2e. Cada hija lo implementa."""

    def __str__(self):
        """Regresa una representación legible con el tipo, descripción y emisiones."""
        return f"{type(self).__name__}: {self._descripcion} ({self.calcular_emisiones():.1f} kg CO2e)"


class ConsumoEnergetico(Actividad):
    """Consumo de electricidad medido en kWh."""

    FACTOR_KG_POR_KWH = 0.444  # SEMARNAT, factor del SEN 2024

    def __init__(self, descripcion, kwh):
        """Inicializa un consumo de energía eléctrica.

        Parámetros:
            descripcion: Texto que describe el consumo.
            kwh: Kilowatts-hora consumidos.
        """
        super().__init__(descripcion, kwh)

    def calcular_emisiones(self):
        """Regresa las emisiones en kg de CO2e multiplicando los kWh por el factor."""
        return self._cantidad * self.FACTOR_KG_POR_KWH


class Transporte(Actividad):
    """Combustible consumido por vehículos, medido en litros."""

    FACTORES = {"gasolina": 2.32, "diesel": 2.70}  # kg CO2 por litro (solo CO2), EPA 2025, Tabla 2

    def __init__(self, descripcion, litros, tipo):
        """Inicializa un registro de transporte por combustible.

        Parámetros:
            descripcion: Texto que describe el uso del vehículo.
            litros: Litros de combustible consumidos.
            tipo: Tipo de combustible ("gasolina" o "diesel").
        Lanza:
            ValueError: Si el tipo de combustible no es válido.
        """
        super().__init__(descripcion, litros)
        # Se limpia el tipo: " Gasolina " queda como "gasolina"
        tipo = str(tipo).strip().lower()
        if tipo not in self.FACTORES:
            raise ValueError(f"Tipo de combustible no válido: {tipo}")
        self._tipo = tipo

    @property
    def tipo(self):
        """Tipo de combustible normalizado en minúsculas."""
        return self._tipo

    def calcular_emisiones(self):
        """Regresa las emisiones en kg de CO2 multiplicando los litros por el factor."""
        return self._cantidad * self.FACTORES[self._tipo]


class Residuo(Actividad):
    """Residuos generados, medidos en kg."""

    FACTORES = {"relleno": 0.64, "reciclaje": 0.10}  # kg CO2e por kg, EPA 2025, Tabla 9

    def __init__(self, descripcion, kg, tipo):
        """Inicializa un registro de residuos generados.

        Parámetros:
            descripcion: Texto que describe el residuo.
            kg: Kilogramos de residuo generados.
            tipo: Tipo de disposición ("relleno" o "reciclaje").
        Lanza:
            ValueError: Si el tipo de residuo no es válido.
        """
        super().__init__(descripcion, kg)
        # Se limpia el tipo: " Relleno " queda como "relleno"
        tipo = str(tipo).strip().lower()
        if tipo not in self.FACTORES:
            raise ValueError(f"Tipo de residuo no válido: {tipo}")
        self._tipo = tipo

    @property
    def tipo(self):
        """Tipo de disposición del residuo normalizado en minúsculas."""
        return self._tipo

    def calcular_emisiones(self):
        """Regresa las emisiones en kg de CO2e multiplicando los kg por el factor."""
        return self._cantidad * self.FACTORES[self._tipo]
