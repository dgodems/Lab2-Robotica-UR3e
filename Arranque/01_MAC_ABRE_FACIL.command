#!/bin/bash

echo "======================================"
echo " LAB 2 - UR3e - Puente de comunicacion"
echo "======================================"

python3 -u - <<'PY'
import socket
import threading

HOST = "10.211.55.2"
DESTINO = "127.0.0.11"
PUERTOS = [29999, 30001, 30002, 30004]

def transferir(origen, destino):
    try:
        while True:
            datos = origen.recv(65536)
            if not datos:
                break
            destino.sendall(datos)
    except OSError:
        pass
    finally:
        try:
            destino.shutdown(socket.SHUT_WR)
        except OSError:
            pass

def conectar(cliente, puerto):
    try:
        remoto = socket.create_connection((DESTINO, puerto))
        hilo = threading.Thread(
            target=transferir,
            args=(cliente, remoto),
            daemon=True
        )
        hilo.start()
        transferir(remoto, cliente)
        hilo.join()
        remoto.close()
    except OSError as e:
        print(f"Error puerto {puerto}: {e}")
    finally:
        cliente.close()

def servidor(puerto):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, puerto))
    s.listen(10)
    print(f"Activo: {HOST}:{puerto} -> {DESTINO}:{puerto}")

    while True:
        cliente, _ = s.accept()
        threading.Thread(
            target=conectar,
            args=(cliente, puerto),
            daemon=True
        ).start()

for puerto in PUERTOS:
    threading.Thread(
        target=servidor,
        args=(puerto,),
        daemon=True
    ).start()

threading.Event().wait()
PY
