"""Clase Empresa: contiene departamentos y suma sus emisiones.

Responsable: Miguel
Sprint: 2
"""

from modelos.departamento import Departamento


class Empresa:
    """Representa una empresa con sus departamentos y emisiones totales."""

    def __init__(self, nombre, rfc=None):
        """Inicializa una empresa con nombre, RFC opcional y lista de departamentos vacía.

        Parámetros:
            nombre: Texto no vacío con la razón social o nombre de la empresa.
            rfc: RFC opcional de 12 o 13 caracteres.
        Lanza:
            ValueError: Si el nombre no es texto, está vacío o el RFC no mide 12 o 13 caracteres.
        """
        # El nombre tiene que ser texto y no puede estar vacío
        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError("La empresa necesita un nombre")

        # El RFC es opcional, pero si se da debe tener 12 o 13 caracteres
        if rfc is not None:
            rfc = str(rfc).strip().upper()
            if len(rfc) != 12 and len(rfc) != 13:
                raise ValueError("El RFC debe tener 12 o 13 caracteres")

        self._nombre = nombre.strip()
        self._rfc = rfc
        self._departamentos = []

    @property
    def nombre(self):
        """Nombre de la empresa."""
        return self._nombre

    @property
    def rfc(self):
        """RFC de la empresa en mayúsculas, o None si no se proporcionó."""
        return self._rfc

    @property
    def departamentos(self):
        """Copia de la lista de departamentos de la empresa."""
        # Regresa una copia para que la lista no se cambie desde afuera
        return list(self._departamentos)

    def agregar_departamento(self, departamento):
        """Agrega un departamento verificando que no esté repetido.

        Parámetros:
            departamento: Instancia de Departamento.
        Lanza:
            TypeError: Si el objeto no es una instancia de Departamento.
            ValueError: Si ya existe un departamento con el mismo nombre.
        """
        if not isinstance(departamento, Departamento):
            raise TypeError("Debe ser una instancia de Departamento")

        if self.buscar_departamento(departamento.nombre) is not None:
            raise ValueError("Ya existe un departamento con ese nombre")

        self._departamentos.append(departamento)

    def buscar_departamento(self, nombre):
        """Busca un departamento por nombre sin distinguir mayúsculas o minúsculas.

        Regresa:
            El Departamento encontrado, o None si no existe.
        """
        if not isinstance(nombre, str):
            return None

        nombre_limpio = nombre.strip().lower()
        for departamento in self._departamentos:
            if departamento.nombre.lower() == nombre_limpio:
                return departamento

        return None

    def calcular_emisiones_total(self):
        """Suma y regresa las emisiones de todos los departamentos en kg de CO2e."""
        total = 0

        for departamento in self._departamentos:
            total += departamento.calcular_emisiones()

        return total

