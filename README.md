# Laboratorio 2 - Robótica UR3e

Universidad de Talca - Ingeniería Civil Mecatrónica

Autor: Diego Meneses Sierra

## Descripción
Simulación y control del UR3e mediante URSim, ROS 2 Jazzy y RViz.

## Ejercicios
- Ejercicio 1: MOVEJ, cuadrado de 80 x 80 mm.
- Ejercicio 2: MOVEL, cuadrado de 80 x 80 mm.
- Ejercicio 3: MOVEJ y MOVEL, traslado de 400 mm y elevación de 100 mm.

## Carpetas
- Arranque: comunicación y lanzadores.
- Rutinas: programas URScript y ejecutor Python.
- ROS2: control y visualización de trayectorias.
- RViz: configuraciones de visualización.

## Comunicación
- Mac: 10.211.55.2
- Ubuntu WSL: 10.211.55.9
- ROS_DOMAIN_ID: 77

Las IP deben adaptarse según el equipo utilizado.

## Ejecución
1. Abrir URSim en Mac y activar Remote.
2. Ejecutar Arranque/01_MAC_ABRE_FACIL.command.
3. En Ubuntu ejecutar:

    bash Arranque/03_UBUNTU_ABRE_FACIL.sh

4. En otra terminal Ubuntu:

    source /opt/ros/jazzy/setup.bash
    unset CYCLONEDDS_URI RMW_IMPLEMENTATION
    export ROS_DOMAIN_ID=77

5. Desde la carpeta principal del repositorio:

    python3 Rutinas/ejecutar_rutina.py 1 --simulacion

Cambiar 1 por 2 o 3 para las siguientes rutinas.
Esperar a que termine cada movimiento.

## Seguridad
Uso exclusivo en simulación URSim.
No ejecutar sobre un robot físico.
