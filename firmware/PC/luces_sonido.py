"""
PALPER - Luces con el sonido del juego (programa para el PC con Windows)
-------------------------------------------------------------------------
Escucha lo que suena en los parlantes o audifonos del PC (el audio del juego)
y, cuando hay un sonido fuerte, le manda un aviso al mando por el cable USB.
El mando (firmware PALPER_mando v2) lanza un destello de color en la pantalla.

Instalacion (una sola vez, en la terminal de Windows):
    pip install pyaudiowpatch pyserial numpy

Uso:
    python luces_sonido.py            -> busca el mando solo y escucha el audio
    python luces_sonido.py --demo     -> manda destellos de prueba (sin audio)
    python luces_sonido.py --port COM7          -> si no encuentra el mando solo
    python luces_sonido.py --sensibilidad 4     -> mas destellos (por defecto 6)
    python luces_sonido.py --umbral -30         -> tambien sonidos mas bajos (por defecto -25)

Para salir: Ctrl + C
"""

import argparse
import random
import sys
import time

import numpy as np
import serial
import serial.tools.list_ports

ESPRESSIF_VID = 0x303A   # el USB nativo del ESP32-S3 se presenta con este fabricante
BLOQUE = 1024            # muestras por lectura (unos 20 ms)


# ----------------------------------------------------------------- mando
def buscar_puerto():
    puertos = list(serial.tools.list_ports.comports())
    for p in puertos:
        if p.vid == ESPRESSIF_VID:
            return p.device
    print("No encontre el mando PALPER. Puertos disponibles:")
    for p in puertos:
        print(f"   {p.device}: {p.description}")
    print("Conecta el mando por el USB que dice 'USB' (no el de 'COM')")
    print("o indica el puerto a mano, por ejemplo: python luces_sonido.py --port COM7")
    sys.exit(1)


def abrir_mando(puerto):
    mando = serial.Serial(puerto, 115200, timeout=0)
    print(f"Mando conectado en {puerto}")
    return mando


def destello(mando, nivel):
    nivel = int(max(0, min(255, nivel)))
    mando.write(f"L{nivel}\n".encode())


# ----------------------------------------------------------------- audio
def abrir_audio_del_pc():
    """Abre el 'loopback' de WASAPI: lo mismo que suena por los parlantes."""
    import pyaudiowpatch as pyaudio

    p = pyaudio.PyAudio()
    wasapi = p.get_host_api_info_by_type(pyaudio.paWASAPI)
    salida = p.get_device_info_by_index(wasapi["defaultOutputDevice"])
    if not salida.get("isLoopbackDevice", False):
        for lb in p.get_loopback_device_info_generator():
            if salida["name"] in lb["name"]:
                salida = lb
                break
        else:
            print("No encontre la grabacion del audio del PC (loopback).")
            print("Revisa que haya un parlante o audifono activo en Windows.")
            sys.exit(1)

    canales = int(salida["maxInputChannels"])
    tasa = int(salida["defaultSampleRate"])
    flujo = p.open(format=pyaudio.paInt16, channels=canales, rate=tasa,
                   input=True, input_device_index=salida["index"],
                   frames_per_buffer=BLOQUE)
    print(f"Escuchando: {salida['name']} ({tasa} Hz, {canales} canales)")
    return p, flujo, canales


def volumen_db(datos, canales):
    """Volumen del bloque en dB (0 dB = maximo; silencio cerca de -90)."""
    muestras = np.frombuffer(datos, dtype=np.int16).astype(np.float32) / 32768.0
    if canales > 1:
        muestras = muestras.reshape(-1, canales).mean(axis=1)
    rms = float(np.sqrt(np.mean(muestras ** 2))) if muestras.size else 0.0
    return 20.0 * np.log10(rms + 1e-9)


class Detector:
    """Avisa cuando el volumen sube de golpe sobre el promedio reciente."""

    def __init__(self, umbral_db=-25.0, sensibilidad_db=6.0, espera_s=0.15):
        self.umbral = umbral_db          # volumen minimo para contar como 'fuerte'
        self.sensibilidad = sensibilidad_db  # cuanto sobre el promedio debe subir
        self.espera = espera_s           # tiempo minimo entre destellos
        self.promedio = -60.0
        self.ultimo = 0.0

    def revisar(self, db, ahora):
        fuerte = db > self.umbral and db > self.promedio + self.sensibilidad
        # promedio lento (unos 2 segundos)
        self.promedio = 0.98 * self.promedio + 0.02 * db
        if fuerte and ahora - self.ultimo >= self.espera:
            self.ultimo = ahora
            # nivel 0-255 segun que tan fuerte fue (de -40 dB a 0 dB)
            return int((min(max(db, -40.0), 0.0) + 40.0) / 40.0 * 255)
        return None


def barra(db):
    largo = int((min(max(db, -60.0), 0.0) + 60.0) / 60.0 * 30)
    return "#" * largo + "." * (30 - largo)


# ----------------------------------------------------------------- programa
def modo_demo(mando):
    print("Modo demo: 15 destellos de prueba. Mira la pantalla del mando.")
    for i in range(15):
        nivel = random.choice([120, 180, 230, 255])
        destello(mando, nivel)
        print(f"  destello {i + 1:2d}  nivel {nivel}")
        time.sleep(0.6)
    print("Listo.")


def modo_audio(mando, args):
    p, flujo, canales = abrir_audio_del_pc()
    detector = Detector(args.umbral, args.sensibilidad)
    print("Pon el juego. Cada '*' es un destello enviado. Ctrl + C para salir.\n")
    try:
        while True:
            datos = flujo.read(BLOQUE, exception_on_overflow=False)
            db = volumen_db(datos, canales)
            nivel = detector.revisar(db, time.monotonic())
            marca = ""
            if nivel is not None:
                destello(mando, nivel)
                marca = f"  * destello nivel {nivel}"
            print(f"\r{db:6.1f} dB |{barra(db)}|{marca:<24}", end="", flush=True)
    except KeyboardInterrupt:
        print("\nSaliendo.")
    finally:
        flujo.stop_stream()
        flujo.close()
        p.terminate()


def main():
    ap = argparse.ArgumentParser(description="Luces del mando PALPER con el sonido del juego")
    ap.add_argument("--port", help="puerto del mando, por ejemplo COM7 (si no lo encuentra solo)")
    ap.add_argument("--demo", action="store_true", help="manda destellos de prueba, sin audio")
    ap.add_argument("--umbral", type=float, default=-25.0, help="volumen minimo en dB (por defecto -25)")
    ap.add_argument("--sensibilidad", type=float, default=6.0,
                    help="cuantos dB sobre el promedio para destellar (por defecto 6; menor = mas destellos)")
    args = ap.parse_args()

    mando = abrir_mando(args.port or buscar_puerto())
    try:
        if args.demo:
            modo_demo(mando)
        else:
            modo_audio(mando, args)
    finally:
        mando.close()


if __name__ == "__main__":
    main()
