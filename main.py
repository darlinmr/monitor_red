
import curses
import json
import os
import time
from datetime import datetime

from interfaz import (
    dibujar_menu,
    dibujar_tablero,
    iniciar_colores,
    leer_texto,
)
from monitor import verificar_equipo

INTERVALO = 5


def cargar_equipos():
    try:
        with open("equipos.json", "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def guardar_equipos(equipos):
    temporal = "equipos.json.tmp"

    with open(temporal, "w", encoding="utf-8") as archivo:
        json.dump(equipos, archivo, indent=4, ensure_ascii=False)

    os.replace(temporal, "equipos.json")


def registrar_evento(mensaje):
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open("eventos.log", "a", encoding="utf-8") as archivo:
        archivo.write(f"[{fecha}] {mensaje}\n")


def inicializar_equipo(
    equipo,
    estados,
    latencias,
    disponibilidad,
    ultimo_cambio,
    inicio_caidas,
    ultimo_chequeo,
):
    nombre = equipo["nombre"]
    ip = equipo["ip"]

    estados[ip] = "Desconocido"
    latencias[ip] = "N/A"
    ultimo_cambio[ip] = time.time()
    inicio_caidas[ip] = None
    ultimo_chequeo[ip] = time.time()

    disponibilidad[nombre] = {
        "disponible": 0.0,
        "total": 0.0,
    }


def escribir_mensaje(pantalla, mensaje):
    pantalla.erase()
    alto, ancho = pantalla.getmaxyx()

    if alto > 2:
        pantalla.addnstr(2, 2, mensaje, max(1, ancho - 4))

    pantalla.refresh()


def administrar_equipos(pantalla, equipos):
    while True:
        dibujar_menu(pantalla)
        tecla = pantalla.getch()

        if tecla in (ord("0"), ord("q"), ord("Q")):
            return equipos

        elif tecla == ord("1"):
            pantalla.erase()

            nombre = leer_texto(pantalla, "Nombre del equipo:")
            ip = leer_texto(pantalla, "IP o dominio:")
            tipo = leer_texto(pantalla, "Tipo de equipo:")

            if not nombre or not ip or not tipo:
                mensaje = "Todos los campos son obligatorios."
            elif any(e["ip"] == ip for e in equipos):
                mensaje = "Esa IP o dominio ya existe."
            else:
                equipos.append({
                    "nombre": nombre,
                    "ip": ip,
                    "tipo": tipo,
                })
                guardar_equipos(equipos)
                mensaje = "Equipo agregado correctamente."

            pantalla.nodelay(False)
            escribir_mensaje(pantalla, mensaje)
            pantalla.getch()
            pantalla.nodelay(True)

        elif tecla == ord("2"):
            pantalla.erase()

            if not equipos:
                mensaje = "No hay equipos para editar."
                pantalla.nodelay(False)
                escribir_mensaje(pantalla, mensaje)
                pantalla.getch()
                pantalla.nodelay(True)
                continue

            for i, equipo in enumerate(equipos):
                pantalla.addstr(
                    i + 2,
                    2,
                    f"{i + 1}. {equipo['nombre']} - {equipo['ip']}",
                )

            numero = leer_texto(
                pantalla,
                "Numero del equipo que deseas editar:",
            )

            if not numero.isdigit() or not 1 <= int(numero) <= len(equipos):
                mensaje = "Numero no valido."
            else:
                equipo = equipos[int(numero) - 1]

                nombre = leer_texto(
                    pantalla,
                    f"Nuevo nombre (actual: {equipo['nombre']}):",
                )
                ip = leer_texto(
                    pantalla,
                    f"Nueva IP (actual: {equipo['ip']}):",
                )
                tipo = leer_texto(
                    pantalla,
                    f"Nuevo tipo (actual: {equipo['tipo']}):",
                )

                nueva_ip = ip if ip else equipo["ip"]
                existe = any(
                    otro is not equipo and otro["ip"] == nueva_ip
                    for otro in equipos
                )

                if existe:
                    mensaje = "Esa IP o dominio ya existe."
                else:
                    if nombre:
                        equipo["nombre"] = nombre
                    if ip:
                        equipo["ip"] = ip
                    if tipo:
                        equipo["tipo"] = tipo

                    guardar_equipos(equipos)
                    mensaje = "Equipo actualizado correctamente."

            pantalla.nodelay(False)
            escribir_mensaje(pantalla, mensaje)
            pantalla.getch()
            pantalla.nodelay(True)

        elif tecla == ord("3"):
            pantalla.erase()

            if not equipos:
                mensaje = "No hay equipos para eliminar."
                pantalla.nodelay(False)
                escribir_mensaje(pantalla, mensaje)
                pantalla.getch()
                pantalla.nodelay(True)
                continue

            for i, equipo in enumerate(equipos):
                pantalla.addstr(
                    i + 2,
                    2,
                    f"{i + 1}. {equipo['nombre']} - {equipo['ip']}",
                )

            numero = leer_texto(
                pantalla,
                "Numero del equipo que deseas eliminar:",
            )

            if not numero.isdigit() or not 1 <= int(numero) <= len(equipos):
                mensaje = "Numero no valido."
            else:
                eliminado = equipos.pop(int(numero) - 1)
                guardar_equipos(equipos)
                mensaje = f"Equipo {eliminado['nombre']} eliminado."

            pantalla.nodelay(False)
            escribir_mensaje(pantalla, mensaje)
            pantalla.getch()
            pantalla.nodelay(True)


def main(pantalla):
    curses.curs_set(0)
    pantalla.nodelay(True)

    iniciar_colores()

    equipos = cargar_equipos()

    estados = {}
    latencias = {}
    disponibilidad = {}
    ultimo_cambio = {}
    inicio_caidas = {}
    cambios = []
    ultimo_chequeo = {}

    for equipo in equipos:
        inicializar_equipo(
            equipo,
            estados,
            latencias,
            disponibilidad,
            ultimo_cambio,
            inicio_caidas,
            ultimo_chequeo,
        )

    while True:
        inicio_ciclo = time.time()

        for equipo in equipos:
            nombre = equipo["nombre"]
            ip = equipo["ip"]

            if nombre not in disponibilidad or ip not in ultimo_chequeo:
                inicializar_equipo(
                    equipo,
                    estados,
                    latencias,
                    disponibilidad,
                    ultimo_cambio,
                    inicio_caidas,
                    ultimo_chequeo,
                )

            estado_anterior = estados.get(ip, "Desconocido")

            latencia = verificar_equipo(ip)

            ahora_chequeo = time.time()
            chequeo_anterior = ultimo_chequeo.get(ip, ahora_chequeo)
            tiempo_medicion = max(0.0, ahora_chequeo - chequeo_anterior)
            ultimo_chequeo[ip] = ahora_chequeo

            nuevo_estado = (
                "DISPONIBLE" if latencia is not None else "CAIDO"
            )

            # El intervalo transcurrido se atribuye al estado observado
            # en la comprobacion anterior.
            if estado_anterior in ("DISPONIBLE", "CAIDO"):
                disponibilidad[nombre]["total"] += tiempo_medicion

                if estado_anterior == "DISPONIBLE":
                    disponibilidad[nombre]["disponible"] += tiempo_medicion

            if nuevo_estado != estado_anterior:
                ahora = datetime.now()

                if nuevo_estado == "CAIDO":
                    inicio_caidas[ip] = ahora
                    registrar_evento(f"CAIDA: {nombre} ({ip})")

                elif inicio_caidas.get(ip) is not None:
                    duracion = ahora - inicio_caidas[ip]
                    registrar_evento(
                        f"RECUPERACION: {nombre} ({ip}) - "
                        f"Duracion de caida: {duracion}"
                    )
                    inicio_caidas[ip] = None

                if estado_anterior != "Desconocido":
                    cambios.append(
                        f"{ahora:%H:%M:%S} - {nombre}: "
                        f"{estado_anterior} -> {nuevo_estado}"
                    )
                    cambios = cambios[-10:]

                estados[ip] = nuevo_estado
                ultimo_cambio[ip] = time.time()

            latencias[ip] = (
                round(latencia, 2)
                if latencia is not None else "N/A"
            )

        dibujar_tablero(
            pantalla,
            equipos,
            estados,
            latencias,
            disponibilidad,
            cambios,
        )

        fila = 6 + len(equipos) + 1

        for equipo in equipos:
            nombre = equipo["nombre"]
            ip = equipo["ip"]

            tiempo_estado = int(
                time.time() - ultimo_cambio.get(ip, time.time())
            )

            minutos, segundos = divmod(tiempo_estado, 60)
            horas, minutos = divmod(minutos, 60)
            duracion = f"{horas:02}:{minutos:02}:{segundos:02}"

            alto, ancho = pantalla.getmaxyx()

            if fila < alto - 4:
                texto = (
                    f"{nombre}: {estados.get(ip, 'Desconocido')} "
                    f"desde hace {duracion}"
                )

                try:
                    pantalla.addnstr(fila, 2, texto, max(1, ancho - 4))
                except curses.error:
                    pass

                fila += 1

        pantalla.refresh()

        tecla = pantalla.getch()

        if tecla in (ord("q"), ord("Q")):
            break

        elif tecla in (ord("m"), ord("M")):
            equipos = administrar_equipos(pantalla, equipos)

            # Reiniciar los datos para los equipos registrados.
            estados.clear()
            latencias.clear()
            disponibilidad.clear()
            ultimo_cambio.clear()
            inicio_caidas.clear()
            ultimo_chequeo.clear()

            for equipo in equipos:
                inicializar_equipo(
                    equipo,
                    estados,
                    latencias,
                    disponibilidad,
                    ultimo_cambio,
                    inicio_caidas,
                    ultimo_chequeo,
                )

        tiempo_transcurrido = time.time() - inicio_ciclo
        espera = max(0, INTERVALO - tiempo_transcurrido)
        time.sleep(espera)


if __name__ == "__main__":
    try:
        curses.wrapper(main)

    except KeyboardInterrupt:
        print("\nMonitor detenido.")

    except Exception as error:  # noqa: BLE001
        print(f"\nError en el monitor: {error}")
