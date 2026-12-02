
# Monitor de Disponibilidad de Red

## Descripción

Este proyecto consiste en una herramienta desarrollada en Python para monitorear la disponibilidad de equipos de una red informática desde una terminal Linux.

Permite supervisar dispositivos, detectar caídas y recuperaciones, medir latencias y mostrar información en un tablero interactivo utilizando la biblioteca curses.

## Objetivos

- Monitorear la disponibilidad de equipos de red.
- Detectar cuándo un equipo deja de responder.
- Medir el tiempo de respuesta (latencia).
- Registrar eventos de caída y recuperación.
- Calcular el porcentaje de disponibilidad.
- Administrar los equipos monitoreados.

## Características principales

- Tablero interactivo con curses.
- Fecha y hora actual.
- Visualización de equipos activos y caídos.
- Medición de latencia mediante ping.
- Indicadores de estado mediante colores.
- Tiempo transcurrido desde el último cambio de estado.
- Registro de eventos en un archivo de texto.
- Cálculo de disponibilidad.
- Menú para agregar, editar y eliminar equipos.
- Pruebas automatizadas con pytest.

## Tecnologías utilizadas

- Python 3
- Ubuntu Server
- curses
- JSON
- Git
- pytest
- Ruff

## Estructura del proyecto

```text
monitor_red/
│
├── .venv/
├── tests/
│   └── test_monitor.py
│
├── equipos.json
├── eventos.log
├── interfaz.py
├── main.py
├── main_respaldo.py
├── monitor.py
├── requirements.txt
└── README.md
```

## Instalación

Clonar el repositorio:

```bash
git clone URL_DEL_REPOSITORIO
```

Entrar en la carpeta:

```bash
cd monitor_red
```

Crear el entorno virtual:

```bash
python3 -m venv .venv
```

Activar el entorno virtual:

```bash
source .venv/bin/activate
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

## Configuración

Los equipos que se desean monitorear se almacenan en el archivo `equipos.json`.

Cada equipo contiene:

- nombre
- ip
- tipo

Ejemplo:

```json
[
    {
        "nombre": "Servidor Local",
        "ip": "127.0.0.1",
        "tipo": "servidor"
    }
]
```

## Ejecución

Iniciar el monitor:

```bash
python main.py
```

El sistema actualizará periódicamente el estado de los equipos monitoreados.

## Registro de eventos

Los eventos de caída y recuperación se almacenan en `eventos.log` con su respectiva fecha y hora.

## Pruebas automatizadas

Ejecutar las pruebas:

```bash
pytest -v
```

## Análisis de código

Comprobar la calidad del código con Ruff:

```bash
ruff check .
```

## Autora

Darlin Rodriguez

Proyecto académico: Monitor de Disponibilidad de Red.
