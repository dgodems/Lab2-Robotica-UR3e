#!/usr/bin/env python3
"""Envia uno de los 3 programas URScript al URSim usando ROS 2 Jazzy.

USO SOLO EN SIMULADOR URSim: python3 ejecutar_rutina.py 1 --simulacion
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

RUTINAS = {
    "1": "01_lab2_movej.script",
    "2": "02_cuadrado_movel.script",
    "3": "03_lab2_pick_place.script",
}


def main():
    parser = argparse.ArgumentParser(description="Ejecuta una rutina del Lab 2 en URSim")
    parser.add_argument("rutina", choices=RUTINAS.keys(), help="1: MOVEJ, 2: MOVEL, 3: mixta")
    parser.add_argument("--simulacion", action="store_true", help="Confirma que se trata de URSim")
    parser.add_argument("--velocidad", choices=["normal", "lenta"], default="normal")
    args = parser.parse_args()

    if not args.simulacion:
        parser.error("Por seguridad, confirma URSim agregando --simulacion")

    ruta = Path(__file__).resolve().parent / RUTINAS[args.rutina]
    codigo = ruta.read_text(encoding="utf-8")
    if args.velocidad == "lenta":
        # Duplicar t reduce velocidad, sin modificar los puntos de destino.
        codigo = re.sub(r"\bt=(\d+(?:\.\d+)?)", lambda m: f"t={2 * float(m.group(1)):.1f}", codigo)

    objetivo = {
        "program": codigo,
        "script_name": ruta.stem,
        "start_timeout": {"sec": 5, "nanosec": 0},
        "fail_on_warnings": True,
    }
    comando = [
        "ros2", "action", "send_goal",
        "/urscript_interface/execute_script", "ur_msgs/action/SendScript",
        json.dumps(objetivo),
    ]
    print(f"Enviando {ruta.name} a URSim. Velocidad: {args.velocidad}.", flush=True)
    subprocess.run(comando, check=True)
    print("Revisa el resultado de la accion ROS2 (SUCCEEDED / success: true).")


if __name__ == "__main__":
    main()
