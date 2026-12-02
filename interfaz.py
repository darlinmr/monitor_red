
import curses
from datetime import datetime


def iniciar_colores():
    curses.start_color()
    curses.use_default_colors()

    curses.init_pair(1, curses.COLOR_GREEN, -1)
    curses.init_pair(2, curses.COLOR_YELLOW, -1)
    curses.init_pair(3, curses.COLOR_RED, -1)
    curses.init_pair(4, curses.COLOR_CYAN, -1)
    curses.init_pair(5, curses.COLOR_WHITE, -1)


def escribir(pantalla, fila, columna, mensaje, color=5):
    alto, ancho = pantalla.getmaxyx()

    if fila < 0 or fila >= alto or columna < 0 or columna >= ancho:
        return

    texto = str(mensaje)[:max(0, ancho - columna - 1)]

    try:
        pantalla.addstr(
            fila,
            columna,
            texto,
            curses.color_pair(color)
        )
    except curses.error:
        pass


def dibujar_tablero(
    pantalla,
    equipos,
    estados,
    latencias,
    disponibilidad,
    cambios
):
    pantalla.erase()

    alto, ancho = pantalla.getmaxyx()

    escribir(
        pantalla, 0, 2,
        "========== MONITOR DE DISPONIBILIDAD DE RED ==========",
        4
    )

    escribir(
        pantalla, 2, 2,
        f"Fecha: {datetime.now():%Y-%m-%d %H:%M:%S}"
    )

    activos = sum(
        1 for estado in estados.values()
        if estado == "DISPONIBLE"
    )

    caidos = sum(
        1 for estado in estados.values()
        if estado == "CAIDO"
    )

    total = len(equipos)

    # Calcular disponibilidad historica general
    tiempo_total_general = sum(
        datos.get("total", 0)
        for datos in disponibilidad.values()
    )

    tiempo_disponible_general = sum(
        datos.get("disponible", 0)
        for datos in disponibilidad.values()
    )

    porcentaje_general = (
        tiempo_disponible_general / tiempo_total_general * 100
        if tiempo_total_general > 0 else 100.0
    )

    escribir(
        pantalla, 3, 2,
        f"TOTAL: {total} | ACTIVOS: {activos} | "
        f"CAIDOS: {caidos} | DISPONIBILIDAD: "
        f"{porcentaje_general:.2f}%",
        4
    )

    escribir(pantalla, 5, 2, "EQUIPO", 4)
    escribir(pantalla, 5, 25, "IP", 4)
    escribir(pantalla, 5, 47, "ESTADO", 4)
    escribir(pantalla, 5, 65, "LATENCIA", 4)

    if ancho >= 100:
        escribir(pantalla, 5, 82, "DISPONIBILIDAD", 4)

    for i, equipo in enumerate(equipos):
        fila = 6 + i

        if fila >= alto - 4:
            break

        nombre = equipo.get("nombre", "Desconocido")
        ip = equipo.get("ip", "N/A")

        estado = estados.get(ip, "Desconocido")
        latencia = latencias.get(ip, "N/A")

        datos = disponibilidad.get(nombre, {})
        tiempo_total = datos.get("total", 0)
        tiempo_disponible = datos.get("disponible", 0)

        porcentaje = (
            tiempo_disponible / tiempo_total * 100
            if tiempo_total > 0 else 100.0
        )

        if estado == "CAIDO":
            color = 3
        elif isinstance(latencia, (int, float)) and latencia > 100:
            color = 2
        elif estado == "DISPONIBLE":
            color = 1
        else:
            color = 2

        escribir(pantalla, fila, 2, nombre[:20])
        escribir(pantalla, fila, 25, ip[:20])
        escribir(pantalla, fila, 47, estado, color)
        escribir(pantalla, fila, 65, f"{latencia} ms")

        if ancho >= 100:
            escribir(pantalla, fila, 82, f"{porcentaje:.2f}%")

    escribir(
        pantalla, alto - 4, 2,
        "ULTIMOS CAMBIOS DE ESTADO:",
        4
    )

    if cambios:
        for i, cambio in enumerate(cambios[-2:]):
            escribir(pantalla, alto - 3 + i, 2, cambio, 2)
    else:
        escribir(pantalla, alto - 3, 2, "Sin cambios recientes.")

    escribir(
        pantalla, alto - 1, 2,
        "M: Menu de equipos | Q: Salir",
        4
    )

    pantalla.refresh()


def dibujar_menu(pantalla):
    pantalla.erase()

    escribir(
        pantalla, 1, 2,
        "========== ADMINISTRACION DE EQUIPOS ==========",
        4
    )

    escribir(pantalla, 4, 4, "1. Agregar equipo", 1)
    escribir(pantalla, 5, 4, "2. Editar equipo", 2)
    escribir(pantalla, 6, 4, "3. Eliminar equipo", 3)
    escribir(pantalla, 8, 4, "0. Volver al monitor", 4)

    escribir(
        pantalla, 11, 4,
        "Selecciona una opcion:"
    )

    pantalla.refresh()


def leer_texto(pantalla, mensaje):
    alto, ancho = pantalla.getmaxyx()

    fila = min(14, alto - 2)

    pantalla.nodelay(False)
    curses.echo()
    curses.curs_set(1)

    escribir(pantalla, fila, 2, mensaje)

    try:
        pantalla.move(fila + 1, 2)
        entrada = pantalla.getstr(
            fila + 1, 2, max(1, ancho - 5)
        )
        resultado = entrada.decode("utf-8").strip()
    except curses.error:
        resultado = ""
    finally:
        curses.noecho()
        curses.curs_set(0)

    return resultado
