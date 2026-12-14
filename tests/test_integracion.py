# Pruebas de integración de la Fase 3: persistencia y menú de consola
# Usan carpetas temporales (tmp_path) para no tocar carbono.db del proyecto.

import sqlite3

import pytest
import main
from modelos.empresa import Empresa
from modelos.departamento import Departamento
from modelos.actividad import ConsumoEnergetico, Transporte, Residuo
from datos.gestor_db import GestorDB


def crear_ecomex(nombre="EcoMex S.A."):
    empresa = Empresa(nombre)
    ventas = Departamento("Ventas")
    ventas.agregar_actividad(ConsumoEnergetico("Luz oficinas", 1200))
    almacen = Departamento("Almacén")
    almacen.agregar_actividad(Transporte("Reparto", 300, "diesel"))
    almacen.agregar_actividad(Residuo("Basura general", 150, "relleno"))
    empresa.agregar_departamento(ventas)
    empresa.agregar_departamento(almacen)
    return empresa


# ---------- SQLite ----------

# Guardar, cerrar y cargar EcoMex conserva total, orden y departamento vacío
def test_ecomex_guardar_reiniciar_cargar(tmp_path):
    ruta = tmp_path / "carbono.db"
    empresa = crear_ecomex()
    empresa.agregar_departamento(Departamento("Compras"))
    db = GestorDB(ruta)
    db.guardar_empresa(empresa)
    db.cerrar()

    db = GestorDB(ruta)  # como si se reiniciara el programa
    cargada = db.cargar_empresa("EcoMex S.A.")
    db.cerrar()

    assert [d.nombre for d in cargada.departamentos] == ["Ventas", "Almacén", "Compras"]
    assert cargada.calcular_emisiones_total() == pytest.approx(1438.8)
    assert len(cargada.buscar_departamento("Compras").actividades) == 0


# Dos empresas en la misma base no se mezclan
def test_aislamiento_por_empresa(tmp_path):
    db = GestorDB(tmp_path / "carbono.db")
    db.guardar_empresa(crear_ecomex("EcoMex S.A."))
    otra = Empresa("Otra")
    otra.agregar_departamento(Departamento("Ventas"))
    db.guardar_empresa(otra)

    ecomex = db.cargar_empresa("EcoMex S.A.")
    cargada_otra = db.cargar_empresa("Otra")
    db.cerrar()

    assert ecomex.calcular_emisiones_total() == pytest.approx(1438.8)
    assert len(cargada_otra.departamentos) == 1
    assert cargada_otra.calcular_emisiones_total() == 0


# Si el guardado falla a la mitad, se queda lo que estaba guardado antes
def test_guardado_que_falla_no_deja_datos_a_medias(tmp_path):
    ruta = tmp_path / "carbono.db"
    db = GestorDB(ruta)
    db.guardar_empresa(crear_ecomex())

    class ActividadRota(ConsumoEnergetico):
        @property
        def descripcion(self):
            raise RuntimeError("falla simulada al guardar")

    empresa = crear_ecomex()
    rota = Departamento("Rota")
    rota.agregar_actividad(ActividadRota("x", 5))
    empresa.agregar_departamento(rota)

    with pytest.raises(RuntimeError):
        db.guardar_empresa(empresa)
    db.cerrar()

    db = GestorDB(ruta)
    cargada = db.cargar_empresa("EcoMex S.A.")
    db.cerrar()
    assert [d.nombre for d in cargada.departamentos] == ["Ventas", "Almacén"]
    assert cargada.calcular_emisiones_total() == pytest.approx(1438.8)


# Una base del Sprint 2 (solo tabla actividades) se sigue pudiendo cargar
def test_base_del_sprint2_es_compatible(tmp_path):
    ruta = tmp_path / "vieja.db"
    conexion = sqlite3.connect(ruta)
    conexion.execute(
        "CREATE TABLE actividades (id INTEGER PRIMARY KEY AUTOINCREMENT, empresa TEXT, "
        "departamento TEXT, clase TEXT, descripcion TEXT, cantidad REAL, tipo TEXT)")
    conexion.execute(
        "INSERT INTO actividades (empresa, departamento, clase, descripcion, cantidad, tipo) "
        "VALUES ('EcoMex S.A.', 'Ventas', 'ConsumoEnergetico', 'Luz', 1200, '')")
    conexion.commit()
    conexion.close()

    db = GestorDB(ruta)
    cargada = db.cargar_empresa("EcoMex S.A.")
    db.guardar_empresa(cargada)  # al volver a guardar ya usa la tabla nueva
    db.cerrar()
    assert cargada.calcular_emisiones_total() == pytest.approx(532.8)


# ---------- Menú de consola (main.py) ----------

def correr_menu(monkeypatch, tmp_path, respuestas):
    """Corre main.main() con las respuestas dadas, en una carpeta temporal."""
    monkeypatch.chdir(tmp_path)
    entradas = iter(respuestas)
    monkeypatch.setattr("builtins.input", lambda mensaje="": next(entradas))
    main.main()


ECOMEX = ["", "1", "Ventas", "1", "Almacén",
          "2", "Ventas", "1", "Luz oficinas", "1200",
          "2", "Almacén", "2", "Reparto", "300", "diesel",
          "2", "Almacén", "3", "Basura general", "150", "relleno"]


# Flujo completo de EcoMex con las opciones 1 a 9
# (con el backend Agg, plt.show() solo avisa que no hay ventana)
@pytest.mark.filterwarnings("ignore:FigureCanvasAgg is non-interactive")
def test_menu_ecomex_completo(monkeypatch, tmp_path, capsys):
    correr_menu(monkeypatch, tmp_path,
                ECOMEX + ["3", "4", "5", "7", "8", "9", "1", "9", "2", "0"])
    salida = capsys.readouterr().out

    assert "Ventas: 532.8 kg CO2e" in salida
    assert "Almacén: 906.0 kg CO2e" in salida
    assert "Total de EcoMex S.A.: 1438.8 kg CO2e" in salida
    assert "Departamento con más emisiones: Almacén" in salida
    assert "Planear rutas más cortas" in salida
    assert "Reporte guardado en:" in salida
    reporte = (tmp_path / "reporte_carbono.txt").read_text(encoding="utf-8")
    assert "Total: 1438.8 kg CO2e" in reporte
    assert (tmp_path / "carbono.db").exists()


# Guardar, salir, volver a abrir y cargar (opción 6)
def test_menu_guardar_reiniciar_cargar(monkeypatch, tmp_path, capsys):
    correr_menu(monkeypatch, tmp_path, ECOMEX + ["5", "0"])
    correr_menu(monkeypatch, tmp_path, ["", "6", "4", "0"])
    salida = capsys.readouterr().out
    assert "Se cargaron 2 departamento(s)." in salida
    assert salida.count("Total de EcoMex S.A.: 1438.8 kg CO2e") == 1


# Datos malos muestran un error y el menú sigue funcionando
def test_menu_errores_no_cierran(monkeypatch, tmp_path, capsys):
    correr_menu(monkeypatch, tmp_path, [
        "", "2",                       # registrar sin departamentos
        "1", "Ventas", "1", "ventas",  # departamento repetido
        "1", "",                       # nombre vacío
        "2", "Ventas", "1", "Luz", "abc",  # texto como cantidad
        "2", "Ventas", "1", "Luz", "-5",   # cantidad negativa
        "2", "Ventas", "4", "Algo",    # clase inválida (pide descripción antes de revisar)
        "2", "Ventas", "2", "Auto", "10", "turbosina",  # combustible inválido
        "9", "1",                      # gráfica sin datos
        "7", "8",                      # recomendaciones y reporte sin datos
        "x", "0"])
    salida = capsys.readouterr().out
    assert "Primero agrega un departamento" in salida
    assert "Error: Ya existe un departamento con ese nombre" in salida
    assert "Error: El departamento necesita un nombre" in salida
    assert "Error: La cantidad debe ser un número" in salida
    assert "Error: La cantidad debe ser un número positivo" in salida
    assert "Error: Clase no válida" in salida
    assert "Error: Tipo de combustible no válido" in salida
    assert "Error: No hay datos para graficar" in salida
    assert "Todavía no hay datos para recomendar" in salida
    assert "Opción no válida." in salida
    assert "Hasta luego." in salida


# Si el reporte no se puede guardar, se avisa sin cerrar el programa
def test_menu_reporte_ruta_invalida(tmp_path, capsys):
    with pytest.raises(ValueError):
        main.generar_reporte(crear_ecomex(), str(tmp_path / "no_existe" / "r.txt"))
