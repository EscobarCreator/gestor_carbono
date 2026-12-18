"""Clase Departamento: contiene actividades y suma sus emisiones.

Responsable: Miguel
Sprint: 2
"""

from modelos.actividad import Actividad


class Departamento:
    """Agrupa las actividades emisoras de un área de la empresa."""

    def __init__(self, nombre):
        """Inicializa un departamento con su nombre y lista de actividades vacía.

        Parámetros:
            nombre: Texto no vacío con el nombre del departamento.
        Lanza:
            ValueError: Si el nombre no es texto o está vacío.
        """
        # El nombre tiene que ser texto y no puede estar vacío
        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError("El departamento necesita un nombre")

        self._nombre = nombre.strip()
        self._actividades = []

    @property
    def nombre(self):
        """Nombre del departamento."""
        return self._nombre

    @property
    def actividades(self):
        """Copia de la lista de actividades del departamento."""
        # Regresa una copia para que la lista no se cambie desde afuera
        return list(self._actividades)

    def agregar_actividad(self, actividad):
        """Agrega una actividad al departamento.

        Parámetros:
            actividad: Instancia de Actividad (o de una de sus clases hijas).
        Lanza:
            TypeError: Si el objeto no es una instancia de Actividad.
        """
        if not isinstance(actividad, Actividad):
            raise TypeError("La actividad debe ser una instancia de Actividad")

        self._actividades.append(actividad)

    def calcular_emisiones(self):
        """Suma y regresa las emisiones totales de las actividades en kg de CO2e."""
        total = 0

        for actividad in self._actividades:
            total += actividad.calcular_emisiones()

        return total

