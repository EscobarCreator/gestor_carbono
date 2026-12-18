"""Fuente editable del diagrama UML de clases del Sprint 3.

Responsable: Miguel
Sprint: 3

Genera docs/uml_sprint3.png con Matplotlib, así el diagrama se puede volver a
dibujar después de cambiar el código sin depender de otra herramienta.

Uso (desde la carpeta del proyecto):
    python docs/uml_sprint3.py

Para editarlo: cambia CLASES (posición, atributos y métodos) o RELACIONES.
Notación: - privado (guion bajo en Python), # protegido (lo usan las hijas),
+ público. Las clases abstractas van en cursiva con «abstract».
"""

import os

import matplotlib

matplotlib.use("Agg")  # no abre ventana, solo guarda la imagen
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle

ANCHO_FIG, ALTO_FIG = 100, 74   # unidades del dibujo
TAM_LETRA = 8
ALTO_RENGLON = 1.15
LINEA = "#333333"

AZUL = "#DCEBF7"       # modelos/
AMARILLO = "#FFF4D6"   # servicios/ y reportes/
VERDE = "#E2F2E4"      # datos/
GRIS = "#EFEFEF"       # módulo de funciones

# nombre: (x, y_arriba, ancho, color, estereotipo, atributos, métodos)
CLASES = {
    # Columna A
    "GestorDB": (1, 70, 22, VERDE, None,
                 ["- _conexion: sqlite3.Connection"],
                 ["+ guardar_empresa(empresa)", "+ cargar_empresa(nombre): Empresa",
                  "+ cerrar()"]),
    "reportes.graficas": (1, 56, 22, GRIS, "módulo", [],
                          ["+ grafica_departamentos(empresa, mostrar=True): Figure",
                           "+ grafica_tipos(empresa, mostrar=True): Figure"]),
    # Columna B (modelo)
    "Empresa": (26, 70, 22, AZUL, None,
                ["- _nombre: str", "- _rfc: str | None",
                 "- _departamentos: list[Departamento]"],
                ["+ nombre / rfc / departamentos «property»",
                 "+ agregar_departamento(departamento)",
                 "+ buscar_departamento(nombre): Departamento | None",
                 "+ calcular_emisiones_total(): float"]),
    "Departamento": (26, 54.5, 22, AZUL, None,
                     ["- _nombre: str", "- _actividades: list[Actividad]"],
                     ["+ nombre / actividades «property»",
                      "+ agregar_actividad(actividad)",
                      "+ calcular_emisiones(): float"]),
    "Actividad": (26, 41, 22, AZUL, "abstract",
                  ["# _descripcion: str", "# _cantidad: float"],
                  ["+ descripcion / cantidad «property»",
                   "+ calcular_emisiones(): float {abstract}",
                   "+ __str__(): str"]),
    "ConsumoEnergetico": (1, 26, 22, AZUL, None,
                          ["+ FACTOR_KG_POR_KWH = 0.444"],
                          ["+ calcular_emisiones(): float"]),
    "Transporte": (26, 26, 22, AZUL, None,
                   ["+ FACTORES: gasolina 2.32, diesel 2.70", "- _tipo: str"],
                   ["+ tipo «property»", "+ calcular_emisiones(): float"]),
    "Residuo": (52, 26, 22, AZUL, None,
                ["+ FACTORES: relleno 0.64, reciclaje 0.10", "- _tipo: str"],
                ["+ tipo «property»", "+ calcular_emisiones(): float"]),
    # Columna C (servicios y reporte)
    "CalculadoraHuella": (52, 70, 22, AMARILLO, None,
                          ["- _empresa: Empresa"],
                          ["+ total(): float", "+ por_departamento(): dict",
                           "+ por_tipo(): dict",
                           "+ departamento_mayor(): Departamento | None"]),
    "GeneradorReportes": (52, 56.5, 22, AMARILLO, None,
                          ["+ NOMBRES_TIPO: dict", "- _empresa: Empresa",
                           "- _calculadora: CalculadoraHuella",
                           "- _asesor: AsesorReduccion", "- _fecha: date | None"],
                          ["+ generar_texto(): str", "+ guardar_txt(ruta): str"]),
    "AsesorReduccion": (52, 41, 22, AMARILLO, None,
                        ["+ empresa: Empresa", "+ calculadora: CalculadoraHuella",
                         "+ estrategias: dict[str, EstrategiaReduccion]"],
                        ["+ tipo_mayor(): str | None", "+ recomendaciones(): list[str]"]),
    # Columna D (Strategy)
    "EstrategiaReduccion": (79, 40, 20.5, AMARILLO, "abstract", [],
                            ["+ recomendar(): list[str] {abstract}"]),
    "EstrategiaEnergia": (79, 31, 20.5, AMARILLO, None, [], ["+ recomendar(): list[str]"]),
    "EstrategiaTransporte": (79, 25.5, 20.5, AMARILLO, None, [], ["+ recomendar(): list[str]"]),
    "EstrategiaResiduos": (79, 20, 20.5, AMARILLO, None, [], ["+ recomendar(): list[str]"]),
}

# Anclas: (clase, lado, valor). En "arriba"/"abajo" el valor es la x absoluta;
# en "izquierda"/"derecha" es la y absoluta.
# (tipo, origen, destino, puntos intermedios, etiquetas [(texto, (x, y))])
# composicion: rombo en el origen (el todo). herencia: triángulo en el destino (padre).
# asociacion: flecha abierta en el destino. dependencia: línea punteada.
RELACIONES = [
    ("composicion", ("Empresa", "abajo", 37), ("Departamento", "arriba", 37), [],
     [("1", (37.6, 57.5)), ("0..*", (37.6, 55.4))]),
    ("composicion", ("Departamento", "abajo", 37), ("Actividad", "arriba", 37), [],
     [("1", (37.6, 44.0)), ("0..*", (37.6, 41.9))]),
    ("herencia", ("ConsumoEnergetico", "arriba", 12), ("Actividad", "abajo", 37),
     [(12, 28.6), (37, 28.6)], []),
    ("herencia", ("Transporte", "arriba", 37), ("Actividad", "abajo", 37), [], []),
    ("herencia", ("Residuo", "arriba", 63), ("Actividad", "abajo", 37),
     [(63, 28.6), (37, 28.6)], []),
    ("asociacion", ("CalculadoraHuella", "izquierda", 66), ("Empresa", "derecha", 66), [],
     [("1", (48.6, 66.8))]),
    ("asociacion", ("GeneradorReportes", "izquierda", 51), ("Empresa", "derecha", 62.5),
     [(50.6, 51), (50.6, 62.5)], []),
    ("asociacion", ("AsesorReduccion", "izquierda", 36.5), ("Empresa", "derecha", 60.2),
     [(49.6, 36.5), (49.6, 60.2)], []),
    ("asociacion", ("GeneradorReportes", "arriba", 63), ("CalculadoraHuella", "abajo", 63), [], []),
    ("asociacion", ("GeneradorReportes", "abajo", 63), ("AsesorReduccion", "arriba", 63), [], []),
    ("asociacion", ("AsesorReduccion", "derecha", 39), ("CalculadoraHuella", "derecha", 64),
     [(76.2, 39), (76.2, 64)], []),
    ("composicion", ("AsesorReduccion", "derecha", 37), ("EstrategiaReduccion", "izquierda", 37),
     [], [("1", (74.3, 38.4)), ("3", (77.9, 37.8))]),
    ("herencia", ("EstrategiaEnergia", "izquierda", 29.2), ("EstrategiaReduccion", "abajo", 82),
     [(77.4, 29.2), (77.4, 33.3), (82, 33.3)], []),
    ("herencia", ("EstrategiaTransporte", "izquierda", 23.7), ("EstrategiaReduccion", "abajo", 82),
     [(77.4, 23.7), (77.4, 33.3), (82, 33.3)], []),
    ("herencia", ("EstrategiaResiduos", "izquierda", 18.2), ("EstrategiaReduccion", "abajo", 82),
     [(77.4, 18.2), (77.4, 33.3), (82, 33.3)], []),
    ("dependencia", ("GestorDB", "abajo", 12), ("Empresa", "izquierda", 60.4),
     [(12, 60.4)], [("«guarda / crea»", (13.0, 61.3))]),
    ("dependencia", ("reportes.graficas", "izquierda", 52), ("CalculadoraHuella", "arriba", 66),
     [(0.4, 52), (0.4, 72.2), (66, 72.2)], [("«usa»", (14, 72.8))]),
]

_cajas = {}


def alto_de(estereotipo, atributos, metodos):
    """Calcula la altura de la caja de una clase según sus renglones.

    Parámetros:
        estereotipo: Texto como "abstract" o "módulo", o None si no lleva.
        atributos: Lista de líneas de atributos.
        metodos: Lista de líneas de métodos.
    Regresa:
        Altura en unidades del dibujo.
    """
    renglones = (1 if estereotipo else 0) + 1 + len(atributos) + len(metodos)
    extra = 0.9 if atributos else 0.4
    return renglones * ALTO_RENGLON + extra + 0.8


def dibujar_clase(ax, nombre):
    """Dibuja la caja UML de una clase y guarda su posición en _cajas.

    Parámetros:
        ax: Ejes de Matplotlib donde se dibuja.
        nombre: Clave de la clase en CLASES.
    """
    x, y_arriba, ancho, color, estereotipo, atributos, metodos = CLASES[nombre]
    alto = alto_de(estereotipo, atributos, metodos)
    _cajas[nombre] = (x, y_arriba - alto, ancho, alto)

    ax.add_patch(Rectangle((x, y_arriba - alto), ancho, alto, facecolor=color,
                           edgecolor=LINEA, linewidth=0.9, zorder=2,
                           linestyle="--" if estereotipo == "módulo" else "-"))
    y = y_arriba - 0.85
    if estereotipo:
        ax.text(x + ancho / 2, y, f"«{estereotipo}»", ha="center", va="center",
                fontsize=TAM_LETRA - 0.8, zorder=3)
        y -= ALTO_RENGLON
    ax.text(x + ancho / 2, y, nombre, ha="center", va="center", fontsize=TAM_LETRA + 1,
            fontweight="bold", style="italic" if estereotipo == "abstract" else "normal",
            zorder=3)
    y -= ALTO_RENGLON * 0.7
    ax.plot([x, x + ancho], [y, y], color=LINEA, linewidth=0.7, zorder=3)
    y -= ALTO_RENGLON * 0.65
    for texto in atributos:
        ax.text(x + 0.5, y, texto, ha="left", va="center", fontsize=TAM_LETRA, zorder=3)
        y -= ALTO_RENGLON
    if atributos:
        y += ALTO_RENGLON * 0.35
        ax.plot([x, x + ancho], [y, y], color=LINEA, linewidth=0.7, zorder=3)
        y -= ALTO_RENGLON * 0.65
    for texto in metodos:
        ax.text(x + 0.5, y, texto, ha="left", va="center", fontsize=TAM_LETRA, zorder=3,
                style="italic" if "{abstract}" in texto else "normal")
        y -= ALTO_RENGLON


def punto(ancla):
    """Convierte un ancla (clase, lado, valor) en coordenadas (x, y).

    Regresa:
        Tupla (x, y) sobre el borde de la caja.
    """
    nombre, lado, valor = ancla
    x, y, ancho, alto = _cajas[nombre]
    if lado == "arriba":
        return (valor, y + alto)
    if lado == "abajo":
        return (valor, y)
    if lado == "izquierda":
        return (x, valor)
    return (x + ancho, valor)


def marcador(ax, punta, desde, forma):
    """Dibuja rombo, triángulo o flecha en 'punta' y regresa dónde sigue la línea."""
    (px, py), (qx, qy) = punta, desde
    dx, dy = px - qx, py - qy
    largo = (dx ** 2 + dy ** 2) ** 0.5 or 1
    ux, uy = dx / largo, dy / largo
    # la figura es más ancha que alta, se corrige la perpendicular para que se vea igual
    nx, ny = -uy * 0.75, ux * 1.0
    if forma == "rombo":
        L, A = 2.0, 0.7
        pts = [(px, py), (px - ux * L / 2 + nx * A, py - uy * L / 2 + ny * A),
               (px - ux * L, py - uy * L), (px - ux * L / 2 - nx * A, py - uy * L / 2 - ny * A)]
        ax.add_patch(Polygon(pts, closed=True, facecolor=LINEA, edgecolor=LINEA,
                             linewidth=0.9, zorder=5))
        return (px - ux * L, py - uy * L)
    if forma == "triangulo":
        L, A = 1.4, 0.8
        pts = [(px, py), (px - ux * L + nx * A, py - uy * L + ny * A),
               (px - ux * L - nx * A, py - uy * L - ny * A)]
        ax.add_patch(Polygon(pts, closed=True, facecolor="white", edgecolor=LINEA,
                             linewidth=0.9, zorder=5))
        return (px - ux * L, py - uy * L)
    L, A = 1.1, 0.55  # flecha abierta
    ax.plot([px - ux * L + nx * A, px, px - ux * L - nx * A],
            [py - uy * L + ny * A, py, py - uy * L - ny * A], color=LINEA,
            linewidth=0.9, zorder=5)
    return (px, py)


def dibujar_relacion(ax, relacion):
    """Dibuja una línea de relación UML con su marcador y sus etiquetas.

    Parámetros:
        ax: Ejes de Matplotlib donde se dibuja.
        relacion: Tupla (tipo, origen, destino, intermedios, etiquetas).
    """
    tipo, origen, destino, intermedios, etiquetas = relacion
    p_origen, p_destino = punto(origen), punto(destino)
    ruta = [p_origen] + list(intermedios) + [p_destino]

    if tipo == "composicion":
        ruta[0] = marcador(ax, p_origen, ruta[1], "rombo")
    elif tipo == "herencia":
        ruta[-1] = marcador(ax, p_destino, ruta[-2], "triangulo")
    else:
        marcador(ax, p_destino, ruta[-2], "flecha")

    ax.plot([p[0] for p in ruta], [p[1] for p in ruta], color=LINEA, linewidth=0.9,
            linestyle="--" if tipo == "dependencia" else "-", zorder=1)
    for texto, (tx, ty) in etiquetas:
        ax.text(tx, ty, texto, fontsize=TAM_LETRA - 0.5, ha="left", va="center",
                style="italic", zorder=4)


def generar(ruta_salida):
    """Dibuja el diagrama completo y lo guarda como imagen PNG.

    Regresa:
        La misma ruta de salida donde se guardó el archivo.
    """
    fig = plt.figure(figsize=(17, 12.6), dpi=150)
    ax = fig.add_axes([0.0, 0.0, 1.0, 0.955])
    ax.set_xlim(0, ANCHO_FIG)
    ax.set_ylim(0, ALTO_FIG)
    ax.axis("off")
    fig.suptitle("Gestor de Carbono Corporativo · Diagrama de clases UML (Sprint 3)",
                 fontsize=14, fontweight="bold", y=0.985)

    for nombre in CLASES:
        dibujar_clase(ax, nombre)
    for relacion in RELACIONES:
        dibujar_relacion(ax, relacion)

    leyenda = [
        "Relaciones:   ◆── composición (el todo crea y contiene a sus partes; multiplicidad junto a cada extremo)"
        "     ──▷ herencia",
        "                     ──> asociación (guarda una referencia en un atributo)"
        "     - - -> dependencia (la recibe o la usa sin guardarla)",
        "Colores:   azul = modelos/     amarillo = servicios/ y reportes/     verde = datos/"
        "     gris punteado = módulo con funciones (no es clase)",
        "Visibilidad:   - privado (guion bajo)     # protegido (lo usan las hijas)     + público"
        "     Las clases en cursiva son abstractas (ABC + @abstractmethod).",
    ]
    for i, texto in enumerate(leyenda):
        ax.text(1, 9.5 - i * 1.7, texto, fontsize=TAM_LETRA + 0.5, ha="left", va="center")

    fig.savefig(ruta_salida, dpi=150, facecolor="white")
    plt.close(fig)
    return ruta_salida


if __name__ == "__main__":
    carpeta = os.path.dirname(os.path.abspath(__file__))
    print(generar(os.path.join(carpeta, "uml_sprint3.png")))
