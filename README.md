# Gestor de Carbono Corporativo

Proyecto integrador de Programación Orientada a Objetos (UVM Campus San Rafael) · Equipo 4 · ODS 13 — Acción por el clima.

Aplicación de escritorio en Python para pymes: registra las actividades de cada departamento (consumo de luz, combustible y residuos), estima su huella de carbono en kg CO2e, recomienda acciones de reducción, muestra gráficas, genera un reporte en `.txt` y guarda la información en SQLite. Se usa desde un menú de consola o desde una ventana con Tkinter; las dos usan las mismas clases y los mismos factores.

## Equipo

| Integrante | Rol |
| --- | --- |
| Prof. César Antonio Ríos Olivares | Product Owner |
| Emmanuel Escobar Ríos | Scrum Master |
| Miguel Antonio Ramírez Gonzales | Developer Backend/POO |
| Ian Alejandro Chávez Cruz | Developer Backend/POO |
| Juan Carlos Moya Valenzuela | Developer Datos/Testing |
| Ángel Rojas Flores | Developer UI/Reportes |

## Requisitos

- Python 3.10 o más reciente (probado con Python 3.12.7 en Windows 10).
- Tkinter (viene con el instalador oficial de Python en Windows y macOS; en Linux puede ser el paquete `python3-tk`).
- Las bibliotecas de `requirements.txt`: Matplotlib (gráficas) y Pytest (pruebas). `sqlite3` ya viene con Python.

## Preparar el entorno

Desde la carpeta del proyecto:

```bash
python -m venv .venv
# Windows (PowerShell):   .venv\Scripts\Activate.ps1
# macOS / Linux:          source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo ejecutarlo

**Menú de consola**

```bash
python main.py
```

Al iniciar pide el nombre de la empresa (Enter = `EcoMex S.A.`). Opciones:

| Opción | Qué hace | Historia |
| --- | --- | --- |
| 1 | Agregar departamento (no deja repetir nombres) | US-02 |
| 2 | Registrar actividad: luz (kWh), transporte (litros y gasolina/diesel) o residuo (kg y relleno/reciclaje) | US-03, 04, 05, 11 |
| 3 | Ver huella por departamento y por tipo | US-06 |
| 4 | Ver total y departamento con más emisiones | US-07 |
| 5 / 6 | Guardar / cargar en `carbono.db` (también departamentos vacíos) | US-13 |
| 7 | Ver recomendaciones (patrón Strategy) | US-08 |
| 8 | Generar `reporte_carbono.txt` en la carpeta actual | US-10 |
| 9 | Ver gráficas: 1) barras por departamento, 2) pastel por tipo | US-09 |
| 0 | Salir | |

**Ventana (Tkinter)**

```bash
python -m interfaz.app
```

Pantallas: Empresa (nombre y departamentos), Registrar actividad, Resultados (total, desgloses, botones de gráficas y de reporte `.txt`), Recomendaciones, y botones Guardar en BD / Cargar de BD en el menú. Los datos inválidos muestran un mensaje y la ventana sigue abierta.

**Demo EcoMex S.A.** (datos ficticios): en Ventas 1200 kWh de luz; en Almacén 300 L de diésel y 150 kg de residuos a relleno. Resultado esperado: Ventas 532.8, Almacén 906.0, total **1438.8 kg CO2e**; transporte 810.0 es el tipo que más emite, así que se recomiendan las acciones de transporte.

## Cómo correr las pruebas

```bash
python -m pytest -v
```

Las pruebas usan carpetas temporales y el backend `Agg` de Matplotlib, así que no crean `carbono.db` en el proyecto ni abren ventanas. La ventana de Tkinter se valida con la prueba funcional descrita en la matriz de pruebas del documento final.

## Estructura

```
gestor_carbono/
├── main.py                       menú de consola (opciones 1 a 9)
├── modelos/                      Empresa, Departamento, Actividad y sus hijas
├── servicios/
│   ├── calculadora_huella.py     total, por departamento, por tipo, mayor
│   └── estrategias_reduccion.py  EstrategiaReduccion (+3 hijas) y AsesorReduccion
├── datos/gestor_db.py            GestorDB con SQLite (tablas actividades y departamentos)
├── reportes/
│   ├── generador_reportes.py     GeneradorReportes: texto y archivo .txt
│   └── graficas.py               barras por departamento y pastel por tipo
├── interfaz/app.py               ventana con Tkinter
├── tests/                        pruebas con Pytest
└── docs/                         documentación técnica, UML (uml_sprint3.png y su fuente uml_sprint3.py), factores y bocetos
```

Para volver a dibujar el UML después de cambiar clases: `python docs/uml_sprint3.py`.

Para mantener o extender el código, consulta [`docs/DOCUMENTACION_TECNICA.md`](docs/DOCUMENTACION_TECNICA.md): módulos, flujos, persistencia, manejo de errores, pruebas y cómo agregar un tipo de actividad o una estrategia. Todos los módulos, clases y funciones tienen docstring.

## Configuración

No hay archivos de configuración ni claves. La base `carbono.db` y el reporte `reporte_carbono.txt` se crean en la carpeta desde donde se ejecuta el programa y están en `.gitignore`. Los factores de emisión y sus fuentes están en [`docs/factores_emision.md`](docs/factores_emision.md).

## API

El proyecto no expone una API web. La referencia de las clases y funciones internas está en la sección 6 de [`docs/DOCUMENTACION_TECNICA.md`](docs/DOCUMENTACION_TECNICA.md) y en los docstrings del código.

## Limitaciones conocidas

- Es una **estimación educativa**: los factores de gasolina y diésel son solo CO2 (sin CH4 ni N2O) y los de residuos son de la EPA de Estados Unidos. Ver la auditoría en `docs/factores_emision.md`.
- Solo hay tres tipos de actividad (luz, transporte con gasolina o diésel, residuos a relleno o reciclaje).
- Las actividades no tienen fecha, así que no se comparan periodos.
- El RFC de la empresa no se guarda en la base de datos; al cargar se busca la empresa por su nombre exacto.
- No se pueden editar ni borrar actividades o departamentos ya registrados (hay que volver a capturar y guardar).
- Las recomendaciones son consejos fijos según el tipo que más emite; no calculan cuánto se reduciría.
- La lista completa de limitaciones (L-01 a L-11), con lo que ve el usuario en cada caso de error, está en `docs/DOCUMENTACION_TECNICA.md`.
- En consola, si la clase de actividad no es válida, el programa pide la descripción antes de mostrar el error.

## Cómo trabajamos en GitHub

1. Cada quien trabaja en su propia rama, nunca directo en `main`.
2. Para unir cambios se abre un Pull Request y el Scrum Master lo revisa.
3. Nunca se sube a `main` código que no corre.

```bash
git pull
git checkout -b tu-nombre-tarea
git add .
git commit -m "Describe lo que hiciste"
git push -u origin tu-nombre-tarea
```

## Sprints

| Sprint | Fechas | Meta |
| --- | --- | --- |
| 1 | 1–14 oct 2026 | Repositorio, UML y clases base |
| 2 | 15–28 oct 2026 | Registro de actividades, cálculo, validaciones y base de datos |
| 3 | 2–6 dic 2026 (integración final después de esa fecha) | Recomendaciones, gráficas, reporte, ventana conectada y entrega final |
