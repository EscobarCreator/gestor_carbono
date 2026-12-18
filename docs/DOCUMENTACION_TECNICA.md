# Documentación técnica — Gestor de Carbono Corporativo

> La redactó Google Gemini (bitácora IA-16 e IA-16b) a partir del código de esta rama. Cada afirmación se comprobó contra el código antes de integrarla; las dos limitaciones nuevas (L-10 y L-11) se reprodujeron primero.

**Rama:** `integracion-fase3` (incluye los cambios D-10 a D-18 y la cobertura de docstrings al 100 % en el código fuente).

---

## 1. Propósito y alcance

El **Gestor de Carbono Corporativo** es una aplicación de escritorio desarrollada en Python con Programación Orientada a Objetos (POO). Permite registrar departamentos y actividades emisoras de una empresa (electricidad, transporte por combustible y residuos), calcular su huella de carbono en kg de CO2e, obtener recomendaciones de reducción mediante el patrón Strategy, generar reportes en texto plano (`.txt`), visualizar gráficas con Matplotlib y guardar/cargar los datos en SQLite.

El proyecto cuenta con dos interfaces que reutilizan la misma lógica de dominio, servicios, persistencia y reportes:

- Una interfaz de línea de comandos (`main.py`).
- Una interfaz gráfica en Tkinter (`interfaz/app.py`).

Es un ejercicio académico: no constituye un inventario oficial de gases de efecto invernadero (ver sección 14, L-01).

---

## 2. Requisitos e instalación

- **Python:** 3.10 o más reciente (probado con 3.12.7 en Windows 10).
- **Bibliotecas estándar incluidas con Python:** `sqlite3`, `tkinter`, `math`, `datetime`, `os`, `abc`. En Linux, Tkinter puede requerir el paquete `python3-tk`.
- **Dependencias externas (`requirements.txt`):**
  - `matplotlib>=3.8`
  - `pytest>=8.0`

Instalación desde la carpeta raíz del proyecto:

    python -m venv .venv
    pip install -r requirements.txt

*(La activación del entorno virtual depende del sistema operativo: en Windows con PowerShell `.venv\Scripts\Activate.ps1`, en CMD `.venv\Scripts\activate`; en Linux/macOS `source .venv/bin/activate`).*

---

## 3. Cómo ejecutar

Desde la carpeta raíz del proyecto:

- **Menú de consola:**

    python main.py

- **Ventana gráfica (Tkinter):**

    python -m interfaz.app

- **Suite de pruebas automatizadas:**

    python -m pytest -q

- **Regenerar el diagrama UML (PNG):**

    python docs/uml_sprint3.py

La base de datos `carbono.db` se crea en la carpeta desde donde se ejecute el programa (L-07).

---

## 4. Estructura de carpetas y módulos

| Módulo | Responsabilidad | Responsable (según encabezado) |
| :--- | :--- | :--- |
| `modelos/actividad.py` | Clase abstracta `Actividad` y sus subclases `ConsumoEnergetico`, `Transporte` y `Residuo`, con validaciones y cálculo de emisiones por actividad. | Ian |
| `modelos/departamento.py` | Clase `Departamento`: agrupa actividades y suma sus emisiones. | Miguel |
| `modelos/empresa.py` | Clase `Empresa`: agrupa departamentos, permite buscarlos y suma las emisiones totales. | Miguel |
| `servicios/calculadora_huella.py` | Clase `CalculadoraHuella`: calcula total, desglose por departamento, desglose por tipo y departamento mayor. | Miguel |
| `servicios/estrategias_reduccion.py` | Patrón Strategy: clase abstracta `EstrategiaReduccion`, tres estrategias concretas y `AsesorReduccion`. | Ian |
| `datos/gestor_db.py` | Clase `GestorDB`: guarda y carga empresas, departamentos (incluidos vacíos) y actividades en SQLite. | Juan Carlos |
| `reportes/generador_reportes.py` | Clase `GeneradorReportes`: arma el reporte en texto plano y lo guarda en UTF-8. | Miguel |
| `reportes/graficas.py` | Funciones `grafica_departamentos` y `grafica_tipos` con Matplotlib. | Angel |
| `main.py` | Punto de entrada y menú interactivo de consola (opciones 0 a 9). | Emmanuel (Scrum Master) |
| `interfaz/app.py` | Interfaz gráfica en Tkinter con 5 pantallas (Menú, Empresa, Registrar actividad, Resultados y Recomendaciones). | Angel |
| `docs/uml_sprint3.py` | Fuente editable en Python/Matplotlib que genera `docs/uml_sprint3.png`. | Miguel |

*(Los módulos de pruebas bajo `tests/` se listan en la sección 12).*

---

## 5. Modelo de clases

La arquitectura del Sprint 3 está documentada en el diagrama editable `docs/uml_sprint3.py`, que genera `docs/uml_sprint3.png`.

### Herencia

- **`Actividad(ABC)`** es la clase base abstracta con el método abstracto `calcular_emisiones()`. De ella heredan:
  - `ConsumoEnergetico`
  - `Transporte`
  - `Residuo`
- **`EstrategiaReduccion(ABC)`** es la clase base abstracta con el método abstracto `recomendar()`. De ella heredan:
  - `EstrategiaEnergia`
  - `EstrategiaTransporte`
  - `EstrategiaResiduos`

### Composición, asociaciones y dependencias

- **Composición (rombo en el todo):**
  - `Empresa` (1) contiene `Departamento` (0..*).
  - `Departamento` (1) contiene `Actividad` (0..*).
  - `AsesorReduccion` (1) contiene `EstrategiaReduccion` (3).
- **Asociación (referencia en atributo):**
  - `CalculadoraHuella` → `Empresa` (1).
  - `GeneradorReportes` → `Empresa`, `CalculadoraHuella` y `AsesorReduccion`.
  - `AsesorReduccion` → `Empresa` y `CalculadoraHuella`.
- **Dependencia (uso sin guardar referencia):**
  - `GestorDB` → `Empresa` (`«guarda / crea»`).
  - `reportes.graficas` → `CalculadoraHuella` (`«usa»`).

### Encapsulación

- Los atributos internos del modelo y servicios usan prefijo `_` (privado) o `#` en el UML para atributos protegidos usados por subclases (`_descripcion` y `_cantidad` en `Actividad`).
- Las propiedades de solo lectura (`@property`) protegen el acceso a `descripcion`, `cantidad`, `tipo`, `nombre`, `rfc`, `actividades` y `departamentos`.
- Las propiedades `Departamento.actividades` y `Empresa.departamentos` regresan una copia (`list(...)`) para impedir que código externo modifique las listas internas directamente.

---

## 6. Referencia de la API por módulo

### `modelos/actividad.py`

- `Actividad(descripcion, cantidad)` *(abstracta)*
  - Valida que `descripcion` no esté vacía y que `cantidad` sea `int` o `float` (no `bool`), mayor o igual a `0` y finita (`math.isfinite`). Lanza `ValueError` si no se cumple.
  - Propiedades: `descripcion -> str`, `cantidad -> int | float`.
  - `calcular_emisiones()` *(abstracto)*: regresa emisiones en kg de CO2e.
  - `__str__() -> str`: formato `<Clase>: <descripcion> (<emisiones:.1f> kg CO2e)`.
- `ConsumoEnergetico(descripcion, kwh)`
  - Constante de clase: `FACTOR_KG_POR_KWH = 0.444`.
  - `calcular_emisiones() -> float`: `self._cantidad * self.FACTOR_KG_POR_KWH`.
- `Transporte(descripcion, litros, tipo)`
  - Diccionario de clase: `FACTORES = {"gasolina": 2.32, "diesel": 2.70}`.
  - Normaliza `tipo` con `.strip().lower()`; lanza `ValueError` si no está en `FACTORES`.
  - Propiedad: `tipo -> str`.
  - `calcular_emisiones() -> float`: `self._cantidad * self.FACTORES[self._tipo]`.
- `Residuo(descripcion, kg, tipo)`
  - Diccionario de clase: `FACTORES = {"relleno": 0.64, "reciclaje": 0.10}`.
  - Normaliza `tipo` con `.strip().lower()`; lanza `ValueError` si no está en `FACTORES`.
  - Propiedad: `tipo -> str`.
  - `calcular_emisiones() -> float`: `self._cantidad * self.FACTORES[self._tipo]`.

### `modelos/departamento.py`

- `Departamento(nombre)`
  - Exige `isinstance(nombre, str)` y no vacío tras `.strip()`; de lo contrario lanza `ValueError`.
  - Propiedades: `nombre -> str`, `actividades -> list[Actividad]` (copia).
  - `agregar_actividad(actividad)`: valida `isinstance(actividad, Actividad)` o lanza `TypeError`.
  - `calcular_emisiones() -> float`: suma `actividad.calcular_emisiones()` de sus actividades.

### `modelos/empresa.py`

- `Empresa(nombre, rfc=None)`
  - Exige `nombre` texto no vacío (`ValueError`). Si `rfc` no es `None`, lo limpia en mayúsculas y exige longitud 12 o 13 (`ValueError`).
  - Propiedades: `nombre -> str`, `rfc -> str | None`, `departamentos -> list[Departamento]` (copia).
  - `agregar_departamento(departamento)`: valida `isinstance(..., Departamento)` (`TypeError`) y unicidad de nombre (`ValueError`).
  - `buscar_departamento(nombre) -> Departamento | None`: regresa `None` si `nombre` no es `str`; limpia espacios y compara sin distinguir mayúsculas/minúsculas (D-14).
  - `calcular_emisiones_total() -> float`: suma `departamento.calcular_emisiones()`.

### `servicios/calculadora_huella.py`

- `CalculadoraHuella(empresa)`
  - `total() -> float`: delega en `empresa.calcular_emisiones_total()`.
  - `por_departamento() -> dict[str, float]`: mapa `{nombre_depto: emisiones}`.
  - `por_tipo() -> dict[str, float]`: mapa con claves `"ConsumoEnergetico"`, `"Transporte"`, `"Residuo"` iniciadas en `0`.
  - `departamento_mayor() -> Departamento | None`: devuelve el `Departamento` con mayores emisiones estrictamente superiores a `0` usando `math.isclose(..., abs_tol=1e-9)` con el `rel_tol` por defecto (las diferencias de redondeo cuentan como empate), o `None` si no hay emisiones (D-10).

### `servicios/estrategias_reduccion.py`

- `EstrategiaReduccion` *(abstracta)*: `recomendar() -> list[str]`.
- `EstrategiaEnergia`, `EstrategiaTransporte`, `EstrategiaResiduos`: implementan `recomendar()` regresando una lista de 3 consejos cada una.
- `AsesorReduccion(empresa)`
  - Atributos públicos: `empresa`, `calculadora`, `estrategias`.
  - `tipo_mayor() -> str | None`: determina la clave de `por_tipo()` con más emisiones usando `math.isclose(..., abs_tol=1e-9)` con el `rel_tol` por defecto (las diferencias de redondeo cuentan como empate); ante empate conserva el orden `ConsumoEnergetico`, `Transporte`, `Residuo`. Regresa `None` si nada supera `0`.
  - `recomendaciones() -> list[str]`: regresa `["Todavía no hay datos para recomendar"]` si el total es `0` o `tipo_mayor()` no existe en `estrategias`; en otro caso delega en `estrategia.recomendar()`.

### `datos/gestor_db.py`

- `GestorDB(ruta="carbono.db")`
  - Abre la conexión SQLite y crea las tablas `actividades` y `departamentos` si no existen.
  - `guardar_empresa(empresa)`: reemplaza departamentos y actividades de la empresa dentro de una sola transacción (`with self._conexion:`).
  - `cargar_empresa(nombre) -> Empresa`: reconstruye la empresa con sus departamentos (incluidos vacíos) y actividades. Lanza `ValueError` si algún registro tiene un valor de `clase` desconocido (D-12).
  - `cerrar()`: cierra la conexión SQLite.

### `reportes/generador_reportes.py`

- `GeneradorReportes(empresa, fecha=None)`
  - Atributo de clase `NOMBRES_TIPO`: `{"ConsumoEnergetico": "Luz", "Transporte": "Transporte", "Residuo": "Residuos"}`.
  - `generar_texto() -> str`: arma el reporte completo (empresa, fecha `dd/mm/YYYY`, total con 1 decimal, desgloses, departamento mayor o `"Sin datos"`, recomendaciones y nota de factores). No imprime.
  - `guardar_txt(ruta="reporte_carbono.txt") -> str`: valida que `ruta` no sea `None` ni `bool`, escribe el reporte en UTF-8 y regresa `ruta`. Ante `OSError`, `TypeError`, `None` o `bool`, lanza `ValueError` en español (D-11).

### `reportes/graficas.py`

- Constantes: `ETIQUETAS_TIPO`, `COLORES_TIPO`.
- `grafica_departamentos(empresa, mostrar=True) -> Figure`: gráfica de barras con emisiones por departamento. Lanza `ValueError("No hay datos para graficar")` si el total es `0`.
- `grafica_tipos(empresa, mostrar=True) -> Figure`: gráfica de pastel omitiendo categorías en `0`. Lanza `ValueError("No hay datos para graficar")` si el total es `0`.
- Con `mostrar=True` usa `matplotlib.pyplot` y llama a `plt.show()`. Con `mostrar=False` usa `matplotlib.figure.Figure` sin abrir ventana.

### `main.py`

- Funciones de consola: `mostrar_menu()`, `pedir_numero(mensaje)`, `agregar_departamento(empresa)`, `registrar_actividad(empresa)`, `ver_huella(empresa)`, `ver_total(empresa)`, `guardar(empresa)`, `cargar(empresa)`, `ver_recomendaciones(empresa)`, `generar_reporte(empresa, ruta="reporte_carbono.txt")`, `ver_graficas(empresa)` y `main()`.

### `interfaz/app.py`

- Estado creado al importar el módulo: `ventana = tk.Tk()`, `empresa_actual = Empresa("EcoMex S.A.")` y `db = GestorDB()`. `NOMBRES_TIPO` reutiliza `GeneradorReportes.NOMBRES_TIPO`.
- Funciones de pantalla y apoyo: `limpiar()`, `titulo(texto)`, `boton_menu()`, `obtener_nombres_departamentos()`, `mostrar_figura(figura, titulo_ventana)`, `menu()`, `empresa()`, `actividad()`, `resultados()`, `recomendaciones()` y `cerrar_ventana()`.
- Funciones internas de cada pantalla:
  - `menu()`: `guardar_bd()` y `cargar_bd()`.
  - `empresa()`: `actualizar_nombre()` y `agregar()`.
  - `actividad()`: `campo(texto, fila)`, `cambiar_tipos(event=None)` y `guardar()`.
  - `resultados()`: `abrir_grafica_departamentos()`, `abrir_grafica_tipos()` y `guardar_reporte()`.

---

## 7. Flujos principales

### Registrar una actividad

1. Asegurarse de que exista al menos un departamento en `empresa`.
2. Seleccionar o teclear el nombre del departamento; el sistema lo busca con `empresa.buscar_departamento()` (ignorando espacios alrededor y mayúsculas/minúsculas).
3. Elegir la clase (`Luz`, `Transporte` o `Residuo`), descripción, cantidad y, si aplica, tipo (`gasolina`/`diesel` o `relleno`/`reciclaje`).
4. En consola se limpia la clase con `.strip()` (D-16). En la ventana se elige en `Combobox` de solo lectura: si departamento, clase o tipo están vacíos se muestra `"Completa departamento, clase y tipo."`; para `Luz` el selector de tipo solo ofrece `"electricidad"` y se elige automáticamente; si la descripción queda vacía, la ventana usa `f"{clase} ({tipo})"` (por ejemplo, `"Luz (electricidad)"`).
5. Se convierte la cantidad con `float()` (lanzando `ValueError` en español si no es número).
6. Se instancia `ConsumoEnergetico`, `Transporte` o `Residuo`, que valida descripción, cantidad (finita, no negativa, no `bool`) y tipo.
7. Se llama a `departamento.agregar_actividad(actividad)` y se muestra la emisión calculada.

### Calcular la huella

1. Se crea `CalculadoraHuella(empresa)`.
2. `total()` suma las emisiones de todos los departamentos.
3. `por_departamento()` y `por_tipo()` arman los diccionarios de desglose.
4. `departamento_mayor()` identifica el departamento con mayor emisión estrictamente positiva (o `None`).
5. La consola y el reporte muestran `1` decimal (`:.1f`); la ventana muestra `2` decimales (`:.2f`) (L-09).

### Guardar y cargar en SQLite

1. **Gestión de conexión:** La consola abre un `GestorDB` nuevo en cada `guardar()` o `cargar()` y lo cierra en el bloque `finally` (D-15). La ventana usa una sola conexión global `db`, que se abre al importar el módulo y se cierra en `cerrar_ventana()`, conectada a `WM_DELETE_WINDOW`.
2. **Guardar:** Se llama a `db.guardar_empresa(empresa)`, que abre una transacción, borra los registros previos de esa empresa e inserta primero todos los departamentos (incluidos vacíos) y luego todas las actividades. En consola (`guardar`) y ventana (`guardar_bd`), los errores `sqlite3.Error` al guardar o cargar se traducen a un mensaje en español (D-17, D-18).
3. **Cargar:** Se llama a `db.cargar_empresa(empresa.nombre)`. Si el resultado no tiene departamentos, consola y ventana conservan los datos actuales y avisan al usuario. En la ventana, si ya hay datos en pantalla y sí existen datos guardados, se pide confirmación antes de reemplazarlos.

### Generar reporte TXT

1. Se instancia `GeneradorReportes(empresa)`.
2. En consola (`generar_reporte`) se usa por defecto `reporte_carbono.txt`; en la ventana (`guardar_reporte`) se solicita la ruta mediante `filedialog.asksaveasfilename`.
3. `guardar_txt(ruta)` llama internamente a `generar_texto()` y escribe el archivo en UTF-8.

### Generar gráficas

1. Se elige gráfica por departamento (barras) o por tipo (pastel).
2. `grafica_departamentos` o `grafica_tipos` valida que `calc.total() > 0` (si es `0`, lanza `ValueError`).
3. En consola se llama con `mostrar=True` para abrir la ventana de Matplotlib.
4. En la ventana Tkinter se llama con `mostrar=False` y se incrusta la `Figure` en un `tk.Toplevel` mediante `FigureCanvasTkAgg` y `NavigationToolbar2Tk`.

### Obtener recomendaciones

1. Se crea `AsesorReduccion(empresa)`.
2. `tipo_mayor()` obtiene la categoría con más emisiones (o `None` si el total es `0`).
3. `recomendaciones()` ejecuta la estrategia correspondiente o regresa el mensaje neutro cuando no hay datos.

---

## 8. Persistencia en SQLite

`GestorDB` crea dos tablas si no existen:

- **`actividades`**
  - `id`: `INTEGER PRIMARY KEY AUTOINCREMENT`
  - `empresa`: `TEXT`
  - `departamento`: `TEXT`
  - `clase`: `TEXT` (`"ConsumoEnergetico"`, `"Transporte"` o `"Residuo"`)
  - `descripcion`: `TEXT`
  - `cantidad`: `REAL`
  - `tipo`: `TEXT` (`""` para electricidad; `"gasolina"`, `"diesel"`, `"relleno"` o `"reciclaje"` para las demás)
- **`departamentos`**
  - `empresa`: `TEXT`
  - `nombre`: `TEXT`

**Cómo se guarda:** `guardar_empresa(empresa)` utiliza `with self._conexion:` como transacción atómica (confirma al terminar o hace `ROLLBACK` si algo falla). Primero elimina filas anteriores de `empresa.nombre` en ambas tablas para evitar duplicados, luego inserta cada departamento (aunque no tenga actividades) y finalmente inserta cada actividad.

**Cómo se carga:** `cargar_empresa(nombre)` crea un objeto `Empresa(nombre)` sin RFC (L-02), recrea primero los departamentos de la tabla `departamentos` ordenados por `rowid`, y después lee `actividades` ordenadas por `id`. Si una actividad pertenece a un departamento que no estaba en `departamentos` (compatibilidad con bases de datos anteriores: la tabla `departamentos` se agregó después de la primera versión del proyecto, cuando solo existía `actividades`), lo crea sobre la marcha. Si `clase` no coincide con ninguna de las tres clases válidas, lanza `ValueError` (D-12).

---

## 9. Patrón Strategy

El cálculo de recomendaciones usa el patrón **Strategy** en `servicios/estrategias_reduccion.py`:

- **Interfaz / Estrategia abstracta:** `EstrategiaReduccion(ABC)` con el método abstracto `recomendar() -> list[str]`.
- **Estrategias concretas:**
  - `EstrategiaEnergia`
  - `EstrategiaTransporte`
  - `EstrategiaResiduos`
- **Contexto:** `AsesorReduccion`, que mantiene el diccionario `self.estrategias` mapeando cada nombre de clase de actividad a su estrategia concreta. Decide qué estrategia usar según `self.tipo_mayor()`.

Esto permite cambiar o ampliar los consejos sin modificar `GeneradorReportes`, `main.py` ni `interfaz/app.py`.

---

## 10. Manejo de errores

| Excepción | Dónde se lanza | Dónde se atrapa | Qué ve el usuario (consola / ventana) |
| :--- | :--- | :--- | :--- |
| `ValueError` | `Actividad` (descripción vacía, cantidad negativa/no finita/`bool`, tipo inválido), `Departamento`/`Empresa` (nombre vacío o duplicado, RFC longitud inválida), `pedir_numero`, `registrar_actividad`, `ver_graficas`, `GeneradorReportes.guardar_txt`, `GestorDB.cargar_empresa` (valor de `clase` desconocido), `grafica_departamentos`/`grafica_tipos` (total 0). | `main.py` (ciclo principal de `main()`) e `interfaz/app.py` (callbacks de botones). | Consola: `Error: <mensaje>`. Ventana: `messagebox.showerror("Error", <mensaje>)`. |
| `TypeError` | `Departamento.agregar_actividad` (no es `Actividad`), `Empresa.agregar_departamento` (no es `Departamento`). `open()` en `guardar_txt` si la ruta es inválida. | En `guardar_txt` se convierte a `ValueError` (D-11). Los de dominio no se esperan desde UI/CLI porque ellas construyen las instancias válidas. | `guardar_txt`: `"No se pudo guardar el reporte en: <ruta>"`. |
| `OSError` | `open()` en `GeneradorReportes.guardar_txt`. | `GeneradorReportes.guardar_txt`, que la relanza como `ValueError`. | `"No se pudo guardar el reporte en: <ruta>"`. |
| `sqlite3.Error` | `GestorDB` al abrir, guardar o cargar `carbono.db`. | `main.py` (`guardar`, `cargar` → relanza como `ValueError`, D-17). En `interfaz/app.py`, `guardar_bd()` y `cargar_bd()` solo atrapan los errores al guardar o cargar (D-18); además, `guardar_bd()` atrapa `Exception` y muestra `str(e)`. El error al abrir la conexión en `db = GestorDB()` al importar no se atrapa (L-11). | Consola y callbacks de ventana: `"No se pudieron guardar los datos en la base de datos"` o `"No se pudieron cargar los datos de la base de datos"`. Al importar la ventana si `carbono.db` no se puede abrir: `sqlite3.OperationalError: unable to open database file` y la ventana no arranca. |
| `EOFError` | `input()` en `main.py` si termina la entrada estándar. | Solo se atrapa en el ciclo del menú en `main.py` (`main()`). No se atrapa en el `input` inicial del nombre de la empresa (L-10). | En el menú: imprime `"Hasta luego."` y termina (o `"\nSe terminó la entrada. Hasta luego."`). Si termina en la primera pregunta: `EOFError: EOF when reading a line`. |

---

## 11. Factores de emisión

Según los comentarios en `modelos/actividad.py`:

| Clase | Tipo | Factor | Unidad | Fuente indicada en el código |
| :--- | :--- | :---: | :--- | :--- |
| `ConsumoEnergetico` | Electricidad | `0.444` | kg CO2e / kWh | SEMARNAT, factor del SEN 2024 |
| `Transporte` | `gasolina` | `2.32` | kg CO2 / litro (solo CO2) | EPA 2025, Tabla 2 |
| `Transporte` | `diesel` | `2.70` | kg CO2 / litro (solo CO2) | EPA 2025, Tabla 2 |
| `Residuo` | `relleno` | `0.64` | kg CO2e / kg | EPA 2025, Tabla 9 |
| `Residuo` | `reciclaje` | `0.10` | kg CO2e / kg | EPA 2025, Tabla 9 |

El reporte generado por `GeneradorReportes.generar_texto()` termina con la línea: «Nota: valores estimados con los factores de docs/factores_emision.md.». Ese archivo existe en `docs/`.

---

## 12. Pruebas

La suite automatizada en `pytest` tiene **108 pruebas en total**: **107 pasan** y **1 es `xfail` intencional** (`test_homogeneidad_unidades_co2e_en_actividades`, que documenta L-01).

Distribución por archivo:

- `test_calculadora`: 5
- `test_casos_limite`: 13
- `test_estrategias`: 5
- `test_gestor_db`: 6
- `test_graficas`: 4
- `test_integracion`: 8
- `test_modelos`: 10
- `test_reportes`: 9
- `test_validaciones`: 9
- `test_revision_gemini`: 25
- `test_revision_gemini_c`: 6
- `test_revision_gemini_modelos`: 5
- `test_revision_gemini_consola`: 3

La ventana Tkinter no cuenta con pruebas automáticas (L-06) y se valida manualmente con los casos `G-01` a `G-12` (con `G-12` pendiente según L-08).

### Defectos corregidos durante la revisión con Gemini (D-10 a D-18)

- **D-10:** `departamento_mayor()` regresaba un departamento aunque sus emisiones fueran `0`.
- **D-11:** `guardar_txt()` fallaba con `TypeError` o escribía en stdout ante `None` o `bool`.
- **D-12:** `cargar_empresa()` asumía `Residuo` para cualquier clase desconocida en SQLite.
- **D-13:** Docstring duplicado en `servicios/estrategias_reduccion.py`.
- **D-14:** `Empresa.buscar_departamento()` no limpiaba espacios ni manejaba valores no texto.
- **D-15:** `guardar()` y `cargar()` en `main.py` dejaban la conexión abierta tras un error.
- **D-16:** `registrar_actividad()` en `main.py` no aplicaba `.strip()` a la opción `clase`.
- **D-17:** Un `sqlite3.Error` cerraba todo el programa de consola.
- **D-18:** La ventana Tkinter mostraba el mensaje técnico en inglés ante un `sqlite3.Error`.

---

## 13. Cómo extender el proyecto

### Agregar un nuevo tipo de actividad

1. **`modelos/actividad.py`:** Crear la nueva subclase heredando de `Actividad`, definir su factor y sobrescribir `calcular_emisiones()`.
2. **`servicios/calculadora_huella.py`:** Agregar la nueva clave inicializada en `0` en `por_tipo()`. Sin la clave nueva, `por_tipo()` lanza `KeyError`, porque hace `resultado[type(actividad).__name__] +=`.
3. **`servicios/estrategias_reduccion.py`:** Crear o asignar una estrategia en `AsesorReduccion.estrategias`.
4. **`reportes/generador_reportes.py`:** Agregar la etiqueta legible en `NOMBRES_TIPO`.
5. **`reportes/graficas.py`:** Agregar la etiqueta en `ETIQUETAS_TIPO` y el color en `COLORES_TIPO`. `grafica_tipos()` recorre `ETIQUETAS_TIPO`, así que un tipo que no esté ahí no sale en el pastel.
6. **`datos/gestor_db.py`:** En `guardar_empresa()`, la condición `isinstance(actividad, Transporte) or isinstance(actividad, Residuo)` debe incluir la clase nueva si tiene atributo `tipo`. En `cargar_empresa()`, agregar el nuevo `elif clase == ...`.
7. **`main.py` e `interfaz/app.py`:** En `main.py`, agregar la opción en el menú y cadena de `if` de `registrar_actividad()`. En `interfaz/app.py`, actualizar los `values` de `combo_clase`, el diccionario `opciones` de `cambiar_tipos()` y la cadena de `if` de `guardar()`.
8. **`docs/uml_sprint3.py` y `tests/`:** Actualizar el diagrama UML y añadir pruebas unitarias e integración.

### Agregar una nueva estrategia de reducción

1. **`servicios/estrategias_reduccion.py`:** Crear una nueva clase heredando de `EstrategiaReduccion` e implementar `recomendar() -> list[str]`.
2. **`servicios/estrategias_reduccion.py`:** Registrarla en `AsesorReduccion.estrategias`. Este diccionario tiene una sola estrategia por clave: registrar otra con una clave existente reemplaza a la anterior. Una estrategia para un tipo nuevo requiere también los pasos de «Agregar un nuevo tipo de actividad».
3. **`tests/`:** Añadir pruebas en `test_estrategias` (y actualizar `docs/uml_sprint3.py` si se desea reflejarla en el diagrama).

---

## 14. Limitaciones conocidas

- **L-01:** Transporte contabiliza solo CO2 (sin CH4 ni N2O) y residuos provienen del modelo WARM de EE. UU.; es un ejercicio académico, no un inventario formal.
- **L-02:** El RFC se valida en `Empresa`, pero no se guarda ni se carga en SQLite.
- **L-03:** La consola pide la descripción antes de validar la opción de clase en `registrar_actividad()`.
- **L-04:** La consola muestra la clave interna del tipo (`ConsumoEnergetico`) y la ventana muestra `"Luz"`.
- **L-05:** No se pueden editar ni borrar actividades ya registradas.
- **L-06:** No hay pruebas automáticas de la ventana, porque `interfaz/app.py` crea `Tk()` y abre `carbono.db` al importarse.
- **L-07:** `carbono.db` se crea en la carpeta desde donde se ejecuta el programa.
- **L-08:** El diálogo «Guardar como» de la ventana no se ha probado a mano (`G-12`).
- **L-09:** La ventana muestra 2 decimales (`:.2f`); la consola, el reporte TXT y las gráficas muestran 1 decimal (`:.1f`).
- **L-10:** Si la entrada estándar se termina en la primera pregunta (nombre de la empresa), la consola termina con `EOFError`; en el menú sí se atrapa.
- **L-11:** Si `carbono.db` no se puede abrir en la carpeta actual, la ventana no arranca (`sqlite3.OperationalError` al importar `interfaz/app.py`).
