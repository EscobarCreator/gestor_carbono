# Pruebas de las gráficas (US-09, Sprint 3)
# El código que se prueba es reportes/graficas.py
# Con mostrar=False las funciones solo arman la figura, sin abrir ventanas.

import pytest
from modelos.empresa import Empresa
from modelos.departamento import Departamento
from modelos.actividad import ConsumoEnergetico, Transporte, Residuo
from servicios.calculadora_huella import CalculadoraHuella
from reportes.graficas import grafica_departamentos, grafica_tipos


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


# Las barras usan los totales reales de la calculadora, con título y unidades
def test_barras_por_departamento():
    empresa = crear_ecomex()
    figura = grafica_departamentos(empresa, mostrar=False)
    ejes = figura.axes[0]
    alturas = [barra.get_height() for barra in ejes.patches]
    esperado = list(CalculadoraHuella(empresa).por_departamento().values())

    assert alturas == pytest.approx(esperado)
    assert "Emisiones por departamento" in ejes.get_title()
    assert ejes.get_ylabel() == "kg CO2e"


# El pastel trae un pedazo por tipo con su porcentaje
def test_pastel_por_tipo():
    figura = grafica_tipos(crear_ecomex(), mostrar=False)
    ejes = figura.axes[0]
    textos = [texto.get_text() for texto in ejes.texts]

    assert len(ejes.patches) == 3
    assert "56.3%" in textos   # transporte: 810 / 1438.8
    assert "Emisiones por tipo" in ejes.get_title()


# Un tipo en cero no se dibuja en el pastel
def test_pastel_sin_tipos_en_cero():
    empresa = Empresa("Solo luz")
    oficina = Departamento("Oficina")
    oficina.agregar_actividad(ConsumoEnergetico("Luz", 100))
    empresa.agregar_departamento(oficina)

    figura = grafica_tipos(empresa, mostrar=False)
    assert len(figura.axes[0].patches) == 1


# Sin datos no se grafica: avisa con ValueError
def test_graficas_sin_datos():
    empresa = Empresa("Vacia")
    empresa.agregar_departamento(Departamento("Compras"))
    with pytest.raises(ValueError):
        grafica_departamentos(empresa, mostrar=False)
    with pytest.raises(ValueError):
        grafica_tipos(empresa, mostrar=False)
