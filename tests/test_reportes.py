# Pruebas del generador de reportes (US-10, Sprint 3)
# El código que se prueba es reportes/generador_reportes.py
# Los números esperados se sacan de los mismos modelos, como en test_calculadora.py

import datetime

import pytest
from modelos.empresa import Empresa
from modelos.departamento import Departamento
from modelos.actividad import ConsumoEnergetico, Transporte, Residuo
from servicios.estrategias_reduccion import EstrategiaTransporte
from reportes.generador_reportes import GeneradorReportes


# Empresa de la demo: Ventas 1200 kWh; Almacén 300 L diésel y 150 kg a relleno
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


def total_esperado():
    return (ConsumoEnergetico("x", 1200).calcular_emisiones()
            + Transporte("x", 300, "diesel").calcular_emisiones()
            + Residuo("x", 150, "relleno").calcular_emisiones())


# El texto trae el nombre de la empresa y el total con 1 decimal (1438.8 con EcoMex)
def test_reporte_trae_empresa_y_total():
    texto = GeneradorReportes(crear_ecomex()).generar_texto()
    assert "EcoMex S.A." in texto
    assert f"Total: {total_esperado():.1f} kg CO2e" in texto
    assert "1438.8" in texto


# El texto dice que Almacén es el que más emite
def test_reporte_departamento_mayor():
    texto = GeneradorReportes(crear_ecomex()).generar_texto()
    assert "Departamento que más emite: Almacén" in texto


# Trae el desglose por departamento y por tipo con nombres entendibles
def test_reporte_trae_desgloses():
    texto = GeneradorReportes(crear_ecomex()).generar_texto()
    assert "Ventas: 532.8 kg CO2e" in texto
    assert "Almacén: 906.0 kg CO2e" in texto
    assert "Luz: 532.8 kg CO2e" in texto
    assert "Transporte: 810.0 kg CO2e" in texto
    assert "Residuos: 96.0 kg CO2e" in texto


# Las recomendaciones son las del asesor (transporte es lo que más emite)
def test_reporte_trae_recomendaciones_del_asesor():
    texto = GeneradorReportes(crear_ecomex()).generar_texto()
    for consejo in EstrategiaTransporte().recomendar():
        assert f"- {consejo}" in texto


# La fecha sale en el reporte
def test_reporte_trae_fecha():
    fecha = datetime.date(2026, 12, 12)
    texto = GeneradorReportes(crear_ecomex(), fecha=fecha).generar_texto()
    assert "Fecha: 12/12/2026" in texto


# generar_texto() regresa el texto, no lo imprime
def test_generar_texto_no_imprime(capsys):
    texto = GeneradorReportes(crear_ecomex()).generar_texto()
    assert isinstance(texto, str)
    assert capsys.readouterr().out == ""


# Una empresa sin datos genera un reporte sin errores
def test_reporte_empresa_sin_datos():
    empresa = Empresa("Vacia")
    empresa.agregar_departamento(Departamento("Compras"))
    texto = GeneradorReportes(empresa).generar_texto()
    assert "Total: 0.0 kg CO2e" in texto
    assert "Departamento que más emite: Sin datos" in texto
    assert "Todavía no hay datos para recomendar" in texto


# guardar_txt() crea el archivo y se puede leer en UTF-8 con los acentos bien
def test_guardar_txt_crea_archivo_utf8(tmp_path):
    ruta = tmp_path / "reporte_carbono.txt"
    generador = GeneradorReportes(crear_ecomex())
    generador.guardar_txt(ruta)

    assert ruta.exists()
    contenido = ruta.read_text(encoding="utf-8")
    assert contenido == generador.generar_texto()
    assert "Almacén" in contenido


# Una ruta que no existe lanza ValueError y no cierra el programa
def test_guardar_txt_ruta_invalida(tmp_path):
    ruta = tmp_path / "carpeta_que_no_existe" / "reporte.txt"
    with pytest.raises(ValueError):
        GeneradorReportes(crear_ecomex()).guardar_txt(ruta)
