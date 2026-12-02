
import curses
import json
import time
from datetime import datetime

from interfaz import dibujar_tablero, iniciar_colores
from monitor import verificar_equipo

INTERVALO = 5
UMBRAL_LATENCIA = 100


def cargar_equipos():
    with open("equipos.json", "r", encoding="utf-8") as archivo:
        return json.load(archivo)


def registrar_evento(mensaje):
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open("eventos.log", "a", encoding="utf-8") as archivo:
        archivo.write(f"[{fecha}] {mensaje}\n")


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

    # Inicializar información de los equipos
    for equipo in equipos:

        nombre = equipo["nombre"]
        ip = equipo["ip"]

        estados[ip] = "Desconocido"
        latencias[ip] = None
        ultimo_cambio[ip] = time.time()
        inicio_caidas[ip] = None

        disponibilidad[nombre] = {
            "disponible": 0.0,
            "total": 0.0
        }

    while True:

        inicio_ciclo = time.time()

        for equipo in equipos:

            nombre = equipo["nombre"]
            ip = equipo["ip"]

            inicio_medicion = time.time()

            latencia = verificar_equipo(ip)

            fin_medicion = time.time()

            tiempo_medicion = fin_medicion - inicio_medicion

            if latencia is not None:
                nuevo_estado = "DISPONIBLE"
            else:
                nuevo_estado = "CAIDO"

            estado_anterior = estados[ip]

            # Actualizar disponibilidad
            disponibilidad[nombre]["total"] += tiempo_medicion

            if nuevo_estado == "DISPONIBLE":
                disponibilidad[nombre]["disponible"] += tiempo_medicion

            # Detectar cambios de estado
            if nuevo_estado != estado_anterior:

                ahora = datetime.now()

                if nuevo_estado == "CAIDO":

                    inicio_caidas[ip] = ahora

                    mensaje = (
                        f"CAIDA: {nombre} ({ip})"
                    )

                    registrar_evento(mensaje)

                elif nuevo_estado == "DISPONIBLE" and inicio_caidas[ip] is not None:

                    duracion = ahora - inicio_caidas[ip]

                    mensaje = (
                        f"RECUPERACION: {nombre} ({ip}) - "
                        f"Duracion de caida: {duracion}"
                    )

                    registrar_evento(mensaje)

                    inicio_caidas[ip] = None

                if estado_anterior != "Desconocido":

                    cambios.append(
                        f"{ahora:%H:%M:%S} - "
                        f"{nombre}: {estado_anterior} -> {nuevo_estado}"
                    )

                    cambios = cambios[-10:]

                estados[ip] = nuevo_estado
                ultimo_cambio[ip] = time.time()

            latencias[ip] = (
                round(latencia, 2)
                if latencia is not None
                else "N/A"
            )

        # Dibujar interfaz
        dibujar_tablero(
            pantalla,
            equipos,
            estados,
            latencias,
            disponibilidad,
            cambios
        )

        # Mostrar tiempo en estado actual
        fila = 6 + len(equipos) + 1

        for equipo in equipos:

            nombre = equipo["nombre"]
            ip = equipo["ip"]

            tiempo_estado = int(
                time.time() - ultimo_cambio[ip]
            )

            minutos, segundos = divmod(tiempo_estado, 60)
            horas, minutos = divmod(minutos, 60)

            duracion = f"{horas:02}:{minutos:02}:{segundos:02}"

            alto, ancho = pantalla.getmaxyx()

            if fila < alto - 4:

                texto = (
                    f"{nombre}: {estados[ip]} "
                    f"desde hace {duracion}"
                )

                pantalla.addstr(
                    fila,
                    2,
                    texto[:max(0, ancho - 3)]
                )

                fila += 1

        pantalla.refresh()

        # Salir al presionar Q
        tecla = pantalla.getch()

        if tecla in (ord("q"), ord("Q")):
            break

        # Esperar siguiente ciclo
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
