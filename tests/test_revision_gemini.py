# Pruebas de revisión del cálculo y de casos límite (Fase 3)
# Las escribió Google Gemini (bitácora IA-07) y se verificaron con pytest antes de integrarlas.
# El código que se prueba es servicios/calculadora_huella.py, servicios/estrategias_reduccion.py y main.py

import math
import pytest

from modelos.actividad import ConsumoEnergetico, Transporte, Residuo
from modelos.departamento import Departamento
from modelos.empresa import Empresa
from servicios.calculadora_huella import CalculadoraHuella
from servicios.estrategias_reduccion import AsesorReduccion


def _crear_empresa_ecomex() -> Empresa:
    empresa = Empresa("EcoMex S.A.")

    ventas = Departamento("Ventas")
    ventas.agregar_actividad(ConsumoEnergetico("Electricidad oficinas", 1200))

    almacen = Departamento("Almacén")
    almacen.agregar_actividad(Transporte("Flotilla reparto", 300, "diesel"))
    almacen.agregar_actividad(Residuo("Residuos sólidos urbanos", 150, "relleno"))

    empresa.agregar_departamento(ventas)
    empresa.agregar_departamento(almacen)
    return empresa


# ---------------------------------------------------------------------------
# Escenario 1: Escenario base EcoMex S.A. (operaciones, departamentos, tipos)
# ---------------------------------------------------------------------------
def test_escenario_ecomex_calculos_y_rankings():
    empresa = _crear_empresa_ecomex()
    calc = CalculadoraHuella(empresa)
    asesor = AsesorReduccion(empresa)

    ventas = empresa.buscar_departamento("Ventas")
    almacen = empresa.buscar_departamento("Almacén")

    assert ventas is not None
    assert almacen is not None
    assert math.isclose(ventas.calcular_emisiones(), 532.8, rel_tol=1e-9)
    assert math.isclose(almacen.calcular_emisiones(), 906.0, rel_tol=1e-9)
    assert math.isclose(empresa.calcular_emisiones_total(), 1438.8, rel_tol=1e-9)
    assert math.isclose(calc.total(), 1438.8, rel_tol=1e-9)

    por_depto = calc.por_departamento()
    assert math.isclose(por_depto["Ventas"], 532.8, rel_tol=1e-9)
    assert math.isclose(por_depto["Almacén"], 906.0, rel_tol=1e-9)

    por_tipo = calc.por_tipo()
    assert math.isclose(por_tipo["ConsumoEnergetico"], 532.8, rel_tol=1e-9)
    assert math.isclose(por_tipo["Transporte"], 810.0, rel_tol=1e-9)
    assert math.isclose(por_tipo["Residuo"], 96.0, rel_tol=1e-9)

    mayor_depto = calc.departamento_mayor()
    assert mayor_depto is not None
    assert mayor_depto.nombre == "Almacén"
    assert asesor.tipo_mayor() == "Transporte"


# ---------------------------------------------------------------------------
# Escenario 2: Unidades y factores documentados vs. implementados
# ---------------------------------------------------------------------------
def test_factores_unitarios_y_tipos_actividad():
    assert math.isclose(ConsumoEnergetico("Luz", 1).calcular_emisiones(), 0.444, rel_tol=1e-9)
    assert math.isclose(Transporte("Gasolina", 1, "gasolina").calcular_emisiones(), 2.32, rel_tol=1e-9)
    assert math.isclose(Transporte("Diésel", 1, "diesel").calcular_emisiones(), 2.70, rel_tol=1e-9)
    assert math.isclose(Residuo("Relleno", 1, "relleno").calcular_emisiones(), 0.64, rel_tol=1e-9)
    assert math.isclose(Residuo("Reciclaje", 1, "reciclaje").calcular_emisiones(), 0.10, rel_tol=1e-9)


# SE ESPERA QUE FALLE (o evidencie deuda de diseño):
# En docs/factores_emision.md, gasolina (2.32) y diésel (2.70) están documentados
# como kg CO2/L (solo CO2, EPA Tabla 2), mientras que electricidad (0.444) y residuos
# (0.64, 0.10) están en kg CO2e. Si el modelo expone una propiedad/atributo de unidad
# homogéneo o etiqueta Transporte como "kg CO2e", mezcla magnitudes incompatibles.
@pytest.mark.xfail(
    reason="Deuda metodológica documentada en docs/factores_emision.md: Transporte suma kg CO2 puro (EPA Tabla 2) junto con kg CO2e de electricidad y residuos.",
    strict=False,
)
def test_homogeneidad_unidades_co2e_en_actividades():
    # Si en una versión futura Actividad expone metadatos de gas/unidad,
    # Transporte deberá distinguir "kg CO2" de "kg CO2e" o incorporar CH4 y N2O.
    diesel = Transporte("Diésel", 10, "diesel")
    assert hasattr(diesel, "unidad") and diesel.unidad == "kg CO2"


# ---------------------------------------------------------------------------
# Escenario 3: Precisión de punto flotante y tolerancia de math.isclose
# ---------------------------------------------------------------------------
def test_precision_flotante_sin_redondeo_prematuro():
    empresa = Empresa("Precision S.A.")
    depto = Departamento("Operaciones")
    # 3 actividades de 0.1 kWh * 0.444 = 0.0444 cada una -> suma exacta 0.1332
    for i in range(3):
        depto.agregar_actividad(ConsumoEnergetico(f"Medidor {i}", 0.1))
    empresa.agregar_departamento(depto)

    calc = CalculadoraHuella(empresa)
    assert math.isclose(calc.total(), 0.1332, rel_tol=1e-12)


# SE ESPERA QUE FALLE si AsesorReduccion.tipo_mayor() usa math.isclose(a, b)
# con abs_tol=0.0 (valor por defecto en Python) al comparar residuos cercanos a 0.
def test_tolerancia_isclose_en_emisiones_cercanas_a_cero():
    # Caso 1: Emisión dentro del ruido numérico (< abs_tol=1e-9) -> se trata como sin emisiones
    emp_ruido = Empresa("Ruido S.A.")
    depto_ruido = Departamento("Laboratorio")
    depto_ruido.agregar_actividad(ConsumoEnergetico("Sensor standby", 1e-15))
    emp_ruido.agregar_departamento(depto_ruido)
    assert AsesorReduccion(emp_ruido).tipo_mayor() is None

    # Caso 2: Emisión pequeña pero real (> abs_tol=1e-9) -> sí identifica la categoría
    emp_real = Empresa("MicroEmision S.A.")
    depto_real = Departamento("Laboratorio")
    depto_real.agregar_actividad(ConsumoEnergetico("Sensor activo", 1e-6))  # 4.44e-7 kg
    emp_real.agregar_departamento(depto_real)
    assert AsesorReduccion(emp_real).tipo_mayor() == "ConsumoEnergetico"


# ---------------------------------------------------------------------------
# Escenario 4: Cero datos (empresa sin departamentos, sin actividades y cantidad 0)
# ---------------------------------------------------------------------------
def test_cero_datos_empresa_vacia_y_actividades_en_cero():
    # Caso A: Empresa sin departamentos
    emp_vacia = Empresa("Vacía S.A.")
    calc_vacia = CalculadoraHuella(emp_vacia)
    asesor_vacio = AsesorReduccion(emp_vacia)

    assert calc_vacia.total() == 0.0
    assert calc_vacia.por_departamento() == {}
    assert calc_vacia.por_tipo() == {
        "ConsumoEnergetico": 0.0,
        "Transporte": 0.0,
        "Residuo": 0.0,
    }
    assert calc_vacia.departamento_mayor() is None
    assert asesor_vacio.tipo_mayor() is None
    assert isinstance(asesor_vacio.recomendaciones(), list)

    # Caso B: Departamento con actividades en cantidad 0
    emp_cero = Empresa("Cero S.A.")
    depto = Departamento("Soporte")
    depto.agregar_actividad(ConsumoEnergetico("Luz apagada", 0))
    depto.agregar_actividad(Transporte("Auto detenido", 0, "gasolina"))
    depto.agregar_actividad(Residuo("Sin desechos", 0, "reciclaje"))
    emp_cero.agregar_departamento(depto)

    calc_cero = CalculadoraHuella(emp_cero)
    asesor_cero = AsesorReduccion(emp_cero)

    assert calc_cero.total() == 0.0
    assert calc_cero.por_departamento() == {"Soporte": 0.0}
    assert asesor_cero.tipo_mayor() is None


# SE ESPERA QUE FALLE si departamento_mayor() solo verifica `if not departamentos:`
# en lugar de verificar si todas las emisiones son 0.0 (análogo a tipo_mayor()).
def test_departamento_mayor_cuando_todos_tienen_emision_cero():
    emp_cero = Empresa("Cero Deptos S.A.")
    depto_a = Departamento("Admin")
    depto_a.agregar_actividad(ConsumoEnergetico("Luz", 0))
    emp_cero.agregar_departamento(depto_a)

    calc = CalculadoraHuella(emp_cero)
    assert calc.departamento_mayor() is None, (
        "Si un departamento tiene 0.0 kg de emisiones, no debería reportarse como departamento_mayor()."
    )


# ---------------------------------------------------------------------------
# Escenario 5: Empates entre categorías y entre departamentos
# ---------------------------------------------------------------------------
def test_empate_entre_categorias_respeta_orden_prioridad():
    # Orden esperado: ConsumoEnergetico > Transporte > Residuo
    empresa = Empresa("Empate Cat S.A.")
    depto = Departamento("Planta")
    # 1000 kWh * 0.444 = 444.0 kg
    depto.agregar_actividad(ConsumoEnergetico("Luz planta", 1000))
    # 164.44444444444446 L * 2.70 = 444.0 kg
    depto.agregar_actividad(Transporte("Camión", 444.0 / 2.70, "diesel"))
    # 693.75 kg * 0.64 = 444.0 kg
    depto.agregar_actividad(Residuo("Desecho industrial", 444.0 / 0.64, "relleno"))
    empresa.agregar_departamento(depto)

    asesor = AsesorReduccion(empresa)
    assert asesor.tipo_mayor() == "ConsumoEnergetico"


def test_empate_transporte_y_residuo_gana_transporte():
    empresa = Empresa("Empate TR S.A.")
    depto = Departamento("Logística")
    depto.agregar_actividad(Transporte("Flete", 100, "diesel"))  # 270.0 kg
    depto.agregar_actividad(Residuo("Merma", 270.0 / 0.64, "relleno"))  # 270.0 kg
    empresa.agregar_departamento(depto)

    asesor = AsesorReduccion(empresa)
    assert asesor.tipo_mayor() == "Transporte"


def test_empate_entre_departamentos_es_determinista():
    empresa = Empresa("Empate Deptos S.A.")
    d1 = Departamento("Norte")
    d1.agregar_actividad(ConsumoEnergetico("Luz Norte", 100))  # 44.4 kg

    d2 = Departamento("Sur")
    d2.agregar_actividad(ConsumoEnergetico("Luz Sur", 100))  # 44.4 kg

    empresa.agregar_departamento(d1)
    empresa.agregar_departamento(d2)

    calc = CalculadoraHuella(empresa)
    mayor = calc.departamento_mayor()
    assert mayor is not None
    assert mayor.nombre == "Norte"


# ---------------------------------------------------------------------------
# Escenario 6: Entradas inválidas (cantidades, descripciones, tipos y nombres)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("cantidad_invalida", [True, False, "100", None, -1, -0.01, float("nan"), float("inf"), float("-inf")])
def test_actividad_rechaza_cantidades_invalidas(cantidad_invalida):
    with pytest.raises(ValueError):
        ConsumoEnergetico("Consumo inválido", cantidad_invalida)


@pytest.mark.parametrize("descripcion_invalida", ["", "   ", "\t\n"])
def test_actividad_rechaza_descripcion_vacia(descripcion_invalida):
    with pytest.raises(ValueError):
        ConsumoEnergetico(descripcion_invalida, 10)


def test_actividad_rechaza_subtipos_invalidos():
    with pytest.raises(ValueError):
        Transporte("Vehículo", 10, "turbosina")
    with pytest.raises(ValueError):
        Residuo("Basura", 10, "incineracion")


# SE ESPERA QUE FALLE si Departamento, Empresa o sus métodos de búsqueda/agregación
# no validan nombres vacíos o duplicados (el extracto 2 solo documenta validación
# de cantidad y descripción en modelos/actividad.py).
def test_entidades_rechazan_nombres_vacios_y_tipos_incorrectos():
    with pytest.raises(ValueError):
        Departamento("")
    with pytest.raises(ValueError):
        Departamento("   ")
    with pytest.raises(ValueError):
        Empresa("")

    depto = Departamento("TI")
    with pytest.raises((TypeError, ValueError)):
        depto.agregar_actividad("no_es_una_actividad")  # type: ignore[arg-type]


from main import ver_total


def test_ver_total_consola_distingue_sin_departamentos_y_sin_emisiones(capsys):
    # Caso 1: Empresa sin departamentos
    emp_vacia = Empresa("Vacia S.A.")
    ver_total(emp_vacia)
    salida_vacia = capsys.readouterr().out
    assert "Total de Vacia S.A.: 0.0 kg CO2e" in salida_vacia
    assert "Todavía no hay departamentos." in salida_vacia

    # Caso 2: Empresa con departamento vacío (sin actividades) -> coincide con Tkinter/TXT
    emp_sin_act = Empresa("Nueva S.A.")
    emp_sin_act.agregar_departamento(Departamento("Compras"))
    ver_total(emp_sin_act)
    salida_sin_act = capsys.readouterr().out
    assert "Total de Nueva S.A.: 0.0 kg CO2e" in salida_sin_act
    assert "Departamento con más emisiones: Sin datos" in salida_sin_act
    assert "Todavía no hay departamentos." not in salida_sin_act

    # Caso 3: Empresa con departamento y actividad en 0.0 kg -> coincide con Tkinter/TXT
    emp_cero = Empresa("Cero Deptos S.A.")
    depto = Departamento("Admin")
    depto.agregar_actividad(ConsumoEnergetico("Luz", 0))
    emp_cero.agregar_departamento(depto)
    ver_total(emp_cero)
    salida_cero = capsys.readouterr().out
    assert "Total de Cero Deptos S.A.: 0.0 kg CO2e" in salida_cero
    assert "Departamento con más emisiones: Sin datos" in salida_cero

    # Caso 4: Empresa con emisiones > 0
    emp_activa = _crear_empresa_ecomex()
    ver_total(emp_activa)
    salida_activa = capsys.readouterr().out
    assert "Total de EcoMex S.A.: 1438.8 kg CO2e" in salida_activa
    assert "Departamento con más emisiones: Almacén (906.0 kg CO2e)" in salida_activa
