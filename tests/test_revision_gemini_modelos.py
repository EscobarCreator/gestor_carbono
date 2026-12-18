# Pruebas de búsqueda de departamentos con espacios o sin texto (D-14, Fase 3)
# Las escribió Google Gemini (bitácora IA-11b) y se verificaron con pytest antes de integrarlas.
# El código que se prueba es modelos/empresa.py (buscar_departamento) y main.py (registrar_actividad)

import pytest

from main import registrar_actividad
from modelos.departamento import Departamento
from modelos.empresa import Empresa


def test_buscar_departamento_ignora_espacios_alrededor():
    empresa = Empresa("EcoMex S.A.")
    ventas = Departamento("Ventas")
    empresa.agregar_departamento(ventas)

    assert empresa.buscar_departamento(" Ventas ") is ventas
    assert empresa.buscar_departamento("  ventas\t\n") is ventas


@pytest.mark.parametrize("nombre_invalido", [None, 123, ["Ventas"]])
def test_buscar_departamento_regresa_none_si_no_es_texto(nombre_invalido):
    empresa = Empresa("EcoMex S.A.")
    empresa.agregar_departamento(Departamento("Ventas"))

    assert empresa.buscar_departamento(nombre_invalido) is None


def test_registrar_actividad_consola_acepta_departamento_con_espacios(monkeypatch):
    empresa = Empresa("EcoMex S.A.")
    ventas = Departamento("Ventas")
    empresa.agregar_departamento(ventas)

    # Flujo estándar de registrar_actividad en consola:
    # departamento, tipo (1 = luz), descripción, cantidad
    entradas = iter([" Ventas", "1", "Electricidad oficina", "100"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(entradas))

    registrar_actividad(empresa)

    assert len(ventas.actividades) == 1
    assert ventas.actividades[0].descripcion == "Electricidad oficina"
    assert ventas.actividades[0].cantidad == 100
