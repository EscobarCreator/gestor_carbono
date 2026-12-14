# Pruebas de revisión de reportes, base de datos y encabezados (Fase 3)
# Las escribió Google Gemini (bitácora IA-08) y se verificaron con pytest antes de integrarlas.
# El código que se prueba es reportes/generador_reportes.py, datos/gestor_db.py y servicios/estrategias_reduccion.py

import ast
import inspect
import sqlite3
import pytest

from datos.gestor_db import GestorDB
from modelos.empresa import Empresa
from reportes.generador_reportes import GeneradorReportes
import servicios.estrategias_reduccion as estrategias_mod


@pytest.mark.parametrize("ruta_invalida", [None, True, False, object()])
def test_guardar_txt_rechaza_tipos_invalidos_con_value_error(ruta_invalida):
    reporte = GeneradorReportes(Empresa("EcoMex S.A."))
    with pytest.raises(ValueError, match="No se pudo guardar el reporte en:"):
        reporte.guardar_txt(ruta_invalida)


def test_cargar_empresa_rechaza_clase_desconocida_con_mensaje_claro(tmp_path):
    ruta_db = tmp_path / "corrupta.db"
    db = GestorDB(str(ruta_db))
    db.cerrar()

    con = sqlite3.connect(str(ruta_db))
    con.execute(
        "INSERT INTO actividades (empresa, departamento, clase, descripcion, cantidad, tipo) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        ("EcoMex S.A.", "Ventas", "ClaseInventada", "Registro corrupto", 10.0, ""),
    )
    con.commit()
    con.close()

    db = GestorDB(str(ruta_db))
    try:
        with pytest.raises(ValueError, match="Tipo de actividad no válido en la base de datos: ClaseInventada"):
            db.cargar_empresa("EcoMex S.A.")
    finally:
        db.cerrar()


def test_estrategias_reduccion_tiene_un_solo_docstring_de_modulo():
    fuente = inspect.getsource(estrategias_mod)
    arbol = ast.parse(fuente)

    # El primer nodo debe ser el docstring del módulo y el segundo ya debe ser Import
    assert isinstance(arbol.body[0], ast.Expr)
    assert isinstance(arbol.body[1], ast.Import), (
        "El módulo tiene una segunda cadena suelta después del docstring inicial."
    )
    assert "patrón Strategy" in (estrategias_mod.__doc__ or "")
