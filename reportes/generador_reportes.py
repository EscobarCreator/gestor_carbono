"""GeneradorReportes: arma y guarda el reporte de huella de carbono en .txt (US-10).

Responsable: Miguel
Sprint: 3

Reutiliza CalculadoraHuella (total, desglose y departamento mayor) y
AsesorReduccion (recomendaciones con Strategy); no repite ningún cálculo.
"""

import datetime

from servicios.calculadora_huella import CalculadoraHuella
from servicios.estrategias_reduccion import AsesorReduccion


class GeneradorReportes:
    """Genera el reporte de huella de carbono de una empresa."""

    # Nombres entendibles para las claves que regresa CalculadoraHuella.por_tipo()
    NOMBRES_TIPO = {
        "ConsumoEnergetico": "Luz",
        "Transporte": "Transporte",
        "Residuo": "Residuos",
    }

    def __init__(self, empresa, fecha=None):
        """Inicializa el generador de reportes para la empresa indicada.

        Parámetros:
            empresa: Instancia de Empresa cuyos datos se incluirán en el reporte.
            fecha: Fecha opcional (datetime.date) para el encabezado; si es None usa la de hoy.
        """
        # fecha es opcional: sirve para que las pruebas usen una fecha fija
        self._empresa = empresa
        self._calculadora = CalculadoraHuella(empresa)
        self._asesor = AsesorReduccion(empresa)
        self._fecha = fecha

    def generar_texto(self):
        """Regresa el reporte como texto (no lo imprime)."""
        fecha = self._fecha or datetime.date.today()
        total = self._calculadora.total()
        lineas = []

        lineas.append("=" * 50)
        lineas.append("REPORTE DE HUELLA DE CARBONO")
        lineas.append("=" * 50)
        lineas.append(f"Empresa: {self._empresa.nombre}")
        lineas.append(f"Fecha: {fecha.strftime('%d/%m/%Y')}")
        lineas.append("")
        lineas.append(f"Total: {total:.1f} kg CO2e")
        lineas.append("")

        lineas.append("Emisiones por departamento:")
        por_departamento = self._calculadora.por_departamento()
        if len(por_departamento) == 0:
            lineas.append("   (no hay departamentos registrados)")
        for nombre in por_departamento:
            lineas.append(f"   - {nombre}: {por_departamento[nombre]:.1f} kg CO2e")
        lineas.append("")

        lineas.append("Emisiones por tipo:")
        por_tipo = self._calculadora.por_tipo()
        for clave in por_tipo:
            nombre = self.NOMBRES_TIPO.get(clave, clave)
            lineas.append(f"   - {nombre}: {por_tipo[clave]:.1f} kg CO2e")
        lineas.append("")

        # departamento_mayor() regresa un objeto Departamento o None.
        # Si nada emite todavía, no tiene caso nombrar un "mayor".
        mayor = self._calculadora.departamento_mayor()
        if mayor is None or total == 0:
            texto_mayor = "Sin datos"
        else:
            texto_mayor = f"{mayor.nombre} ({mayor.calcular_emisiones():.1f} kg CO2e)"
        lineas.append(f"Departamento que más emite: {texto_mayor}")
        lineas.append("")

        lineas.append("Recomendaciones:")
        for recomendacion in self._asesor.recomendaciones():
            lineas.append(f"   - {recomendacion}")
        lineas.append("")
        lineas.append("Nota: valores estimados con los factores de docs/factores_emision.md.")

        return "\n".join(lineas) + "\n"

    def guardar_txt(self, ruta="reporte_carbono.txt"):
        """Guarda el reporte en un archivo .txt con UTF-8 y regresa la ruta usada."""
        if ruta is None or isinstance(ruta, bool):
            raise ValueError(f"No se pudo guardar el reporte en: {ruta}")
        texto = self.generar_texto()
        try:
            with open(ruta, "w", encoding="utf-8") as archivo:
                archivo.write(texto)
        except (OSError, TypeError) as error:
            # El menú y la ventana atrapan ValueError y muestran el mensaje
            raise ValueError(f"No se pudo guardar el reporte en: {ruta}") from error
        return ruta
