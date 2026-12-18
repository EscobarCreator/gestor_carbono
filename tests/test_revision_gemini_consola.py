# Pruebas del menú de consola con errores de SQLite y clase con espacios (D-15 a D-17, Fase 3)
# Las escribió Google Gemini (bitácora IA-13b) y se verificaron con pytest antes de integrarlas.
# El código que se prueba es main.py (guardar, cargar, registrar_actividad y el menú)

import sqlite3
import pytest

import main as main_mod
from datos.gestor_db import GestorDB
from modelos.departamento import Departamento
from modelos.empresa import Empresa


def test_cargar_cierra_conexion_si_falla(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    # Creamos una base carbono.db temporal con una clase de actividad inválida
    db_setup = GestorDB()
    db_setup.cerrar()

    con = sqlite3.connect(tmp_path / "carbono.db")
    con.execute(
        "INSERT INTO actividades (empresa, departamento, clase, descripcion, cantidad, tipo) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        ("EcoMex S.A.", "Ventas", "Otra", "Registro inválido", 10.0, ""),
    )
    con.commit()
    con.close()

    # Espiamos el cierre real de la conexión para confirmar que se llamó aunque falle cargar()
    cerradas = []
    cerrar_original = GestorDB.cerrar

    def _cerrar_espia(self):
        cerradas.append(True)
        return cerrar_original(self)

    monkeypatch.setattr(GestorDB, "cerrar", _cerrar_espia)

    with pytest.raises(ValueError, match="Tipo de actividad no válido en la base de datos: Otra"):
        main_mod.cargar(Empresa("EcoMex S.A."))

    assert len(cerradas) == 1


def test_registrar_actividad_acepta_clase_con_espacios(monkeypatch):
    empresa = Empresa("EcoMex S.A.")
    ventas = Departamento("Ventas")
    empresa.agregar_departamento(ventas)

    entradas = iter(["Ventas", " 1 ", "Electricidad oficina", "100"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(entradas))

    main_mod.registrar_actividad(empresa)

    assert len(ventas.actividades) == 1
    assert ventas.actividades[0].descripcion == "Electricidad oficina"
    assert ventas.actividades[0].cantidad == 100


def test_main_continua_tras_error_de_sqlite(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    # Creamos una carpeta llamada carbono.db para provocar sqlite3.OperationalError
    (tmp_path / "carbono.db").mkdir()

    # Flujo: Enter (EcoMex S.A.), opción 5 (guardar -> falla SQLite), opción 0 (salir)
    entradas = iter(["", "5", "0"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(entradas))

    main_mod.main()

    salida = capsys.readouterr().out
    assert "Error: No se pudieron guardar los datos en la base de datos" in salida
    assert "Hasta luego." in salida
