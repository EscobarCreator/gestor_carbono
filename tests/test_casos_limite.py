# Casos límite encontrados en la integración del Sprint 3
# Cada prueba documenta un caso de la matriz de pruebas de la Fase 3.

import pytest
from modelos.empresa import Empresa
from modelos.departamento import Departamento
from modelos.actividad import ConsumoEnergetico, Transporte, Residuo
from servicios.calculadora_huella import CalculadoraHuella
from servicios.estrategias_reduccion import AsesorReduccion, EstrategiaTransporte


def crear_ecomex():
    empresa = Empresa("EcoMex S.A.")
    ventas = Departamento("Ventas")
    ventas.agregar_actividad(ConsumoEnergetico("Luz oficinas", 1200))
    almacen = Departamento("Almacén")
    almacen.agregar_actividad(Transporte("Reparto", 300, "diesel"))
    almacen.agregar_actividad(Residuo("Basura general", 150, "relleno"))
    empresa.agregar_departamento(ventas)
    empresa.agregar_departamento(almacen)
    return empresa


# EcoMex completo, calculado a mano: 1200*0.444 + 300*2.70 + 150*0.64
def test_ecomex_resultados_de_referencia():
    calc = CalculadoraHuella(crear_ecomex())
    assert calc.total() == pytest.approx(1438.8)
    assert calc.por_departamento() == pytest.approx({"Ventas": 532.8, "Almacén": 906.0})
    assert calc.por_tipo() == pytest.approx(
        {"ConsumoEnergetico": 532.8, "Transporte": 810.0, "Residuo": 96.0})
    assert calc.departamento_mayor().nombre == "Almacén"


# Con EcoMex el asesor elige transporte (810 kg es lo mayor)
def test_ecomex_recomienda_transporte():
    asesor = AsesorReduccion(crear_ecomex())
    assert asesor.tipo_mayor() == "Transporte"
    assert asesor.recomendaciones() == EstrategiaTransporte().recomendar()


# Sin emisiones, tipo_mayor() no inventa un tipo
def test_tipo_mayor_sin_datos_es_none():
    empresa = Empresa("Vacia")
    empresa.agregar_departamento(Departamento("Ventas"))
    assert AsesorReduccion(empresa).tipo_mayor() is None


# Empate (270 kWh * 0.444 = 44.4 L * 2.70 = 119.88): gana el primero del orden
# ConsumoEnergetico, Transporte, Residuo, aunque el redondeo dé ...0000001
def test_empate_es_reproducible():
    empresa = Empresa("Empate")
    area = Departamento("Area")
    area.agregar_actividad(ConsumoEnergetico("Luz", 270))
    area.agregar_actividad(Transporte("Auto", 44.4, "diesel"))
    empresa.agregar_departamento(area)
    assert AsesorReduccion(empresa).tipo_mayor() == "ConsumoEnergetico"


# Una cantidad que no es número finito se rechaza
@pytest.mark.parametrize("cantidad", [float("nan"), float("inf"), "100", None])
def test_cantidad_no_valida_falla(cantidad):
    with pytest.raises(ValueError):
        ConsumoEnergetico("Luz", cantidad)


# La cantidad cero se acepta y da cero emisiones (igual en consola y ventana)
def test_cantidad_cero_da_cero():
    assert ConsumoEnergetico("Luz apagada", 0).calcular_emisiones() == 0


# Descripción vacía y tipos inválidos se rechazan
def test_descripcion_vacia_falla():
    with pytest.raises(ValueError):
        Transporte("   ", 10, "diesel")


def test_tipo_combustible_invalido_falla():
    with pytest.raises(ValueError):
        Transporte("Reparto", 10, "turbosina")


def test_tipo_residuo_invalido_falla():
    with pytest.raises(ValueError):
        Residuo("Basura", 10, "incineracion")


# Un departamento repetido se detecta sin importar mayúsculas
def test_departamento_repetido_mayusculas():
    empresa = Empresa("EcoMex")
    empresa.agregar_departamento(Departamento("Ventas"))
    with pytest.raises(ValueError):
        empresa.agregar_departamento(Departamento("VENTAS"))
