
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import monitor


def crear_resultado(returncode=0, stdout=""):
    return subprocess.CompletedProcess(
        args=["ping"],
        returncode=returncode,
        stdout=stdout,
        stderr=""
    )


def test_ping_exitoso(monkeypatch):
    monkeypatch.setattr(
        monitor.subprocess,
        "run",
        lambda *a, **k: crear_resultado(
            stdout="64 bytes time=25.4 ms"
        )
    )

    assert monitor.verificar_equipo("8.8.8.8") == 25.4


def test_ping_con_latencia_decimal(monkeypatch):
    monkeypatch.setattr(
        monitor.subprocess,
        "run",
        lambda *a, **k: crear_resultado(
            stdout="time=12.75 ms"
        )
    )

    assert monitor.verificar_equipo("8.8.8.8") == 12.75


def test_ping_con_latencia_menor_a_un_milisegundo(monkeypatch):
    monkeypatch.setattr(
        monitor.subprocess,
        "run",
        lambda *a, **k: crear_resultado(
            stdout="time<1 ms"
        )
    )

    assert monitor.verificar_equipo("127.0.0.1") == 1.0


def test_ping_exitoso_sin_latencia(monkeypatch):
    monkeypatch.setattr(
        monitor.subprocess,
        "run",
        lambda *a, **k: crear_resultado(
            stdout="64 bytes from servidor"
        )
    )

    assert monitor.verificar_equipo("google.com") == 0.0


def test_ping_fallido(monkeypatch):
    monkeypatch.setattr(
        monitor.subprocess,
        "run",
        lambda *a, **k: crear_resultado(returncode=1)
    )

    assert monitor.verificar_equipo("192.0.2.1") is None


def test_ping_con_tiempo_agotado(monkeypatch):
    def simular(*args, **kwargs):
        raise subprocess.TimeoutExpired("ping", 4)

    monkeypatch.setattr(monitor.subprocess, "run", simular)

    assert monitor.verificar_equipo("192.0.2.1") is None


def test_ping_con_error_del_sistema(monkeypatch):
    def simular(*args, **kwargs):
        raise OSError("Error del sistema")

    monkeypatch.setattr(monitor.subprocess, "run", simular)

    assert monitor.verificar_equipo("192.0.2.1") is None


def test_ping_usa_la_ip_correcta(monkeypatch):
    def simular(comando, **kwargs):
        assert comando == [
            "ping", "-c", "1", "-W", "2", "8.8.8.8"
        ]
        return crear_resultado(stdout="time=20 ms")

    monkeypatch.setattr(monitor.subprocess, "run", simular)

    assert monitor.verificar_equipo("8.8.8.8") == 20.0


def test_ping_usa_captura_y_tiempo_limite(monkeypatch):
    def simular(comando, **kwargs):
        assert kwargs["capture_output"] is True
        assert kwargs["text"] is True
        assert kwargs["timeout"] == 4
        return crear_resultado(stdout="time=30 ms")

    monkeypatch.setattr(monitor.subprocess, "run", simular)

    assert monitor.verificar_equipo("1.1.1.1") == 30.0


def test_ping_retorna_latencia_como_float(monkeypatch):
    monkeypatch.setattr(
        monitor.subprocess,
        "run",
        lambda *a, **k: crear_resultado(
            stdout="time=45 ms"
        )
    )

    resultado = monitor.verificar_equipo("127.0.0.1")

    assert resultado == 45.0
    assert isinstance(resultado, float)

