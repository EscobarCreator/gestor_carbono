# Configuración común de las pruebas.
# Matplotlib usa el backend "Agg" (sin ventanas) para que las pruebas de
# gráficas y del menú corran en cualquier computadora sin abrir ventanas.

import matplotlib

matplotlib.use("Agg")
