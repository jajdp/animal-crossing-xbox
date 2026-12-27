# Dibuja una imagen provisional por cada una que falte: un fondo liso con una A. Solo hace falta Python.
#   mosaicos.py <carpeta Assets>
# No pisa ninguna que ya esté, ni dibuja las variantes de una que ya está. Las medidas: docs/ASSETS.es.md.
import os
import struct
import sys
import zlib

MEDIDAS = {
    "Square44x44Logo.png": (44, 44),
    "Square44x44Logo.scale-200.png": (88, 88),
    "Square44x44Logo.targetsize-24_altform-unplated.png": (24, 24),
    "Square150x150Logo.png": (150, 150),
    "Square150x150Logo.scale-200.png": (300, 300),
    "SplashScreen.png": (620, 300),
    "SplashScreen.scale-200.png": (1240, 600),
    "StoreLogo.png": (50, 50),
    "StoreLogo.scale-200.png": (100, 100),
}
FONDO, TRAZO = (24, 26, 34, 255), (236, 238, 245, 255)
# La letra, en una cuadrícula de 5 por 7.
LETRA = (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#")


def dibujar(ancho, alto):
    lado = max(1, min(ancho, alto) * 5 // 8 // 7)
    x0, y0 = (ancho - 5 * lado) // 2, (alto - 7 * lado) // 2
    filas = []
    for y in range(alto):
        fila = bytearray(b"\0")
        j = (y - y0) // lado
        for x in range(ancho):
            i = (x - x0) // lado
            fila += bytes(TRAZO if 0 <= j < 7 and 0 <= i < 5 and LETRA[j][i] == "#" else FONDO)
        filas.append(bytes(fila))
    return b"".join(filas)


def trozo(tipo, datos):
    return struct.pack(">I", len(datos)) + tipo + datos + struct.pack(">I", zlib.crc32(tipo + datos))


def main():
    carpeta = sys.argv[1]
    puestas = set(os.listdir(carpeta))
    for nombre, (ancho, alto) in MEDIDAS.items():
        if nombre in puestas or nombre.split(".")[0] + ".png" in puestas:
            print("ya estaba", nombre)
            continue
        with open(os.path.join(carpeta, nombre), "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", struct.pack(">IIBBBBB", ancho, alto, 8, 6, 0, 0, 0))
                    + trozo(b"IDAT", zlib.compress(dibujar(ancho, alto), 9)) + trozo(b"IEND", b""))
        print("dibujada", nombre, f"{ancho}x{alto}")


main()
