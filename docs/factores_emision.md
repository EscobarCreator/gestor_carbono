# Factores de emisión

| Actividad | Factor | Unidad | Fuente |
|---|---|---|---|
| Consumo de luz | 0.444 | kg CO2e por kWh | SEMARNAT, aviso FESEN 2024 |
| Gasolina | 2.32 | kg CO2 por litro | EPA, GHG Emission Factors Hub 2025, Tabla 2 |
| Diésel | 2.70 | kg CO2 por litro | EPA, GHG Emission Factors Hub 2025, Tabla 2 |
| Residuo a relleno sanitario | 0.64 | kg CO2e por kg | EPA, GHG Emission Factors Hub 2025, Tabla 9 |
| Reciclaje | 0.10 | kg CO2e por kg | EPA, GHG Emission Factors Hub 2025, Tabla 9 |

## Cómo obtuve los valores

El factor de la luz es el oficial de México. La SEMARNAT publicó que el factor del Sistema Eléctrico Nacional 2024 es de 0.444 toneladas de CO2e por MWh, y en mayo de 2026 avisó que se sigue usando mientras sale el de 2025. Como 1 tonelada son 1000 kg y 1 MWh son 1000 kWh, el valor queda igual en kg por kWh.

Para gasolina y diésel usé la Tabla 2 de la EPA, que da 8.78 kg de CO2 por galón de gasolina y 10.21 por galón de diésel. Dividí entre 3.785, que son los litros que tiene un galón, porque en el programa las cantidades se capturan en litros.

Los residuos salen de la Tabla 9 de la EPA, renglón Mixed MSW, columna Landfilled (0.58), y renglón Mixed Recyclables, columna Recycled (0.09). Esos valores vienen en toneladas métricas de CO2e por tonelada corta, así que multipliqué por 1000 y dividí entre 907.18, que son los kg de una tonelada corta.

Comparado con la guía, la luz, la gasolina y el diésel casi no cambian. Los que sí cambian son relleno (de 0.5 a 0.64) y reciclaje (de 0.05 a 0.10), así que hay que actualizarlos en modelos/actividad.py.

## Auditoría de fuentes (Fase 3, 12 de diciembre de 2026)

Se revisaron otra vez las fuentes primarias contra el código (`modelos/actividad.py`). Los valores del programa **no se cambiaron**; esta sección solo documenta qué dicen las fuentes y qué tan lejos queda el redondeo.

| Factor en el código | Fuente primaria verificada | Valor original | Conversión | Valor exacto | Diferencia |
|---|---|---|---|---|---|
| Luz 0.444 kg CO2e/kWh | Aviso del Factor de Emisión del SEN 2024 (CRE a SEMARNAT, 28 feb 2025), para el RENE | 0.444 t CO2e/MWh | t/MWh = kg/kWh | 0.444 | 0 |
| Gasolina 2.32 kg/L | EPA, *GHG Emission Factors Hub* 2025 (modificado 15 ene 2025), Tabla 2 *Mobile Combustion CO2* | 8.78 kg CO2/galón | ÷ 3.785411784 L/gal | 2.3194 | +0.03 % |
| Diésel 2.70 kg/L | EPA Hub 2025, Tabla 2 | 10.21 kg CO2/galón | ÷ 3.785411784 L/gal | 2.6972 | +0.10 % |
| Relleno 0.64 kg CO2e/kg | EPA Hub 2025, Tabla 9, *Mixed MSW*, columna *Landfilled* | 0.58 t CO2e/tonelada corta | × 1000 ÷ 907.18474 kg | 0.6393 | +0.11 % |
| Reciclaje 0.10 kg CO2e/kg | EPA Hub 2025, Tabla 9, *Mixed Recyclables*, columna *Recycled* | 0.09 t CO2e/tonelada corta | × 1000 ÷ 907.18474 kg | 0.0992 | +0.8 % |

**Efecto en la demo EcoMex.** Con los factores redondeados del programa el total es 1438.8 kg CO2e (532.8 + 810.0 + 96.0). Con los valores exactos de la tabla sería 1437.9 kg CO2e (532.8 + 809.2 + 95.9), una diferencia de 0.9 kg (0.07 %). Se conservan los valores redondeados para que el escenario histórico de las Fases 2 y 3 siga siendo reproducible.

**Limitaciones que hay que decir en la exposición:**

1. Los factores de gasolina y diésel de la Tabla 2 son **solo CO2** de la combustión (del tanque a la rueda). La EPA da el CH4 y el N2O de vehículos aparte, en gramos por milla recorrida, y el programa no pide distancias; por eso el transporte no incluye esos gases y el valor es un poco menor que un CO2e completo. Tampoco incluye emisiones de la extracción y refinación del combustible.
2. Los factores de residuos de la Tabla 9 vienen del modelo WARM de la EPA (diciembre de 2023), están pensados para Estados Unidos, usan potenciales de calentamiento del AR4, incluyen el transporte al sitio de disposición y no restan emisiones evitadas. Para México sirven como referencia didáctica, no como factor oficial nacional.
3. El factor eléctrico es el oficial de México para emisiones indirectas por electricidad (alcance 2, basado en ubicación). Un aviso posterior de la SEMARNAT indica seguir usando 0.444 en el periodo de reporte 2026 mientras se publica el factor 2025.
4. Por lo anterior, el programa da una **estimación educativa**. No sustituye un inventario formal de gases de efecto invernadero (que pediría, por ejemplo, alcances definidos, factores de CH4/N2O, datos de actividad verificados y revisión de un tercero).

Fuentes consultadas: [Aviso FESEN 2024](https://www.gob.mx/cms/uploads/attachment/file/981194/aviso_fesen_2024.pdf) · [Aviso factor eléctrico COA 2026](https://www.gob.mx/cms/uploads/attachment/file/1081506/aviso_factor_de_emision_electrico_coa_2026.pdf) · [EPA GHG Emission Factors Hub 2025 (PDF)](https://www.epa.gov/system/files/documents/2025-01/ghg-emission-factors-hub-2025.pdf)
