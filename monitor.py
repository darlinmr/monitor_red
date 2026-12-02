
import re
import subprocess


def verificar_equipo(ip):
    try:
        resultado = subprocess.run(
            ["ping", "-c", "1", "-W", "2", ip],
            capture_output=True,
            text=True,
            timeout=4,
            check=False
        )

        if resultado.returncode == 0:
            coincidencia = re.search(
                r"time[=<]([\d.]+)\s*ms",
                resultado.stdout
            )

            if coincidencia:
                return float(coincidencia.group(1))

            return 0.0

        return None

    except (subprocess.TimeoutExpired, OSError):
        return None

