# Pruebas de las recomendaciones (patrón Strategy, Sprint 3)
# Responsable: Juan Carlos
# El código que se prueba es de Ian: servicios/estrategias_reduccion.py

import pytest
from modelos.empresa import Empresa
from modelos.departamento import Departamento
from modelos.actividad import ConsumoEnergetico, Transporte
from servicios.estrategias_reduccion import (
    EstrategiaReduccion, EstrategiaEnergia, EstrategiaTransporte,
    EstrategiaResiduos, AsesorReduccion
)


# Empresa donde el transporte es lo que más contamina
def crear_empresa_transporte():
    empresa = Empresa("EcoMex")
    reparto = Departamento("Reparto")
    reparto.agregar_actividad(Transporte("Camionetas", 500, "diesel"))
    reparto.agregar_actividad(ConsumoEnergetico("Luz bodega", 10))
    empresa.agregar_departamento(reparto)
    return empresa


# Empresa donde la luz es lo que más contamina
def crear_empresa_energia():
    empresa = Empresa("EcoMex")
    oficina = Departamento("Oficina")
    oficina.agregar_actividad(ConsumoEnergetico("Servidores", 5000))
    oficina.agregar_actividad(Transporte("Mensajeria", 5, "gasolina"))
    empresa.agregar_departamento(oficina)
    return empresa


# La clase base es abstracta, no se puede crear un objeto de ella
def test_estrategia_base_no_se_puede_crear():
    with pytest.raises(TypeError):
        EstrategiaReduccion()


# Cada estrategia regresa una lista de consejos que no está vacía
def test_cada_estrategia_da_consejos():
    estrategias = [EstrategiaEnergia(), EstrategiaTransporte(), EstrategiaResiduos()]
    for estrategia in estrategias:
        consejos = estrategia.recomendar()
        assert len(consejos) > 0


# Si el transporte es lo que más emite, el asesor elige la estrategia de transporte
def test_asesor_elige_transporte():
    asesor = AsesorReduccion(crear_empresa_transporte())
    assert asesor.tipo_mayor() == "Transporte"
    assert asesor.recomendaciones() == EstrategiaTransporte().recomendar()


# Si la luz es lo que más emite, el asesor elige la estrategia de energía
def test_asesor_elige_energia():
    asesor = AsesorReduccion(crear_empresa_energia())
    assert asesor.tipo_mayor() == "ConsumoEnergetico"
    assert "Cambiar a focos LED" in asesor.recomendaciones()


# Una empresa sin actividades no tiene nada que recomendar
def test_asesor_sin_datos():
    empresa = Empresa("Vacia")
    empresa.agregar_departamento(Departamento("Ventas"))
    asesor = AsesorReduccion(empresa)
    assert asesor.recomendaciones() == ["Todavía no hay datos para recomendar"]
