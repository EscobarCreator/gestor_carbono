"""Clase GestorDB: guarda y carga las actividades de una empresa en SQLite.

Responsable: Juan Carlos
Sprint: 2 y 3
"""

import sqlite3

from modelos.empresa import Empresa
from modelos.departamento import Departamento
from modelos.actividad import ConsumoEnergetico, Transporte, Residuo


class GestorDB:
    """Guarda y carga las actividades de una empresa en una base SQLite."""

    def __init__(self, ruta="carbono.db"):
        """Abre la conexión SQLite y crea las tablas si no existen.

        Parámetros:
            ruta: Ruta del archivo de base de datos SQLite.
        """
        # Abre la base de datos (si el archivo no existe, SQLite lo crea)
        self._conexion = sqlite3.connect(ruta)

        # Crea la tabla solo si todavía no existe
        self._conexion.execute(
            "CREATE TABLE IF NOT EXISTS actividades ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "empresa TEXT, "
            "departamento TEXT, "
            "clase TEXT, "
            "descripcion TEXT, "
            "cantidad REAL, "
            "tipo TEXT)"
        )

        # Tabla aparte para los departamentos, así se guardan
        # aunque todavía no tengan actividades
        self._conexion.execute(
            "CREATE TABLE IF NOT EXISTS departamentos ("
            "empresa TEXT, "
            "nombre TEXT)"
        )
        self._conexion.commit()

    def guardar_empresa(self, empresa):
        """Reemplaza en una sola transacción los departamentos y actividades de la empresa."""
        # Todo el guardado va en una sola transacción: "with self._conexion"
        # confirma (commit) si todo sale bien y deshace (rollback) si algo
        # falla a la mitad, así nunca queda guardada solo una parte.
        with self._conexion:
            # Primero borra lo que ya había guardado de esa empresa,
            # para no repetir actividades si se guarda dos veces
            self._conexion.execute(
                "DELETE FROM actividades WHERE empresa = ?",
                (empresa.nombre,)
            )
            self._conexion.execute(
                "DELETE FROM departamentos WHERE empresa = ?",
                (empresa.nombre,)
            )

            # Guarda cada departamento por separado, aunque esté vacío
            for departamento in empresa.departamentos:
                self._conexion.execute(
                    "INSERT INTO departamentos (empresa, nombre) VALUES (?, ?)",
                    (empresa.nombre, departamento.nombre)
                )

            # Recorre cada departamento y cada actividad, y guarda una fila por actividad
            for departamento in empresa.departamentos:
                for actividad in departamento.actividades:
                    # Solo Transporte y Residuo tienen tipo; el consumo de luz no
                    tipo = ""
                    if isinstance(actividad, Transporte) or isinstance(actividad, Residuo):
                        tipo = actividad.tipo

                    self._conexion.execute(
                        "INSERT INTO actividades "
                        "(empresa, departamento, clase, descripcion, cantidad, tipo) "
                        "VALUES (?, ?, ?, ?, ?, ?)",
                        (empresa.nombre, departamento.nombre, type(actividad).__name__,
                         actividad.descripcion, actividad.cantidad, tipo)
                    )

    def cargar_empresa(self, nombre):
        """Reconstruye y regresa una Empresa con sus departamentos y actividades guardados.

        Lanza:
            ValueError: Si algún registro contiene un tipo de actividad no válido.
        """
        # Crea una empresa nueva y la va llenando con lo que hay en la tabla
        empresa = Empresa(nombre)

        # Primero crea todos los departamentos guardados, incluso los vacíos
        departamentos = self._conexion.execute(
            "SELECT nombre FROM departamentos WHERE empresa = ? ORDER BY rowid",
            (nombre,)
        ).fetchall()
        for fila in departamentos:
            empresa.agregar_departamento(Departamento(fila[0]))

        filas = self._conexion.execute(
            "SELECT departamento, clase, descripcion, cantidad, tipo "
            "FROM actividades WHERE empresa = ? ORDER BY id",
            (nombre,)
        ).fetchall()

        for fila in filas:
            nombre_departamento = fila[0]
            clase = fila[1]
            descripcion = fila[2]
            cantidad = fila[3]
            tipo = fila[4]

            # Si el departamento todavía no existe en la empresa, lo crea
            departamento = empresa.buscar_departamento(nombre_departamento)
            if departamento is None:
                departamento = Departamento(nombre_departamento)
                empresa.agregar_departamento(departamento)

            # Según la clase guardada, crea el objeto correcto
            if clase == "ConsumoEnergetico":
                actividad = ConsumoEnergetico(descripcion, cantidad)
            elif clase == "Transporte":
                actividad = Transporte(descripcion, cantidad, tipo)
            elif clase == "Residuo":
                actividad = Residuo(descripcion, cantidad, tipo)
            else:
                raise ValueError(f"Tipo de actividad no válido en la base de datos: {clase}")

            departamento.agregar_actividad(actividad)

        return empresa

    def cerrar(self):
        """Cierra la conexión con la base de datos SQLite."""
        # Cierra la conexión con la base de datos
        self._conexion.close()