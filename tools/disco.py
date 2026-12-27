# Deja tu disco en un .ciso, que es el mismo disco sin el relleno: de 1,36 GB baja a unos 30 MB, y el juego lo lee igual.
#   disco.py <disco .iso o .gcm> <salida .ciso>
# Lo lanza disco.ps1. Hace falta porque el portal de la consola rechaza a veces los archivos grandes.
import os
import struct
import sys

BLOQUE = 0x200000                          # 2 MB: el tamaño con el que se hacen siempre
CABECERA = 0x8000                          # "CISO", el tamaño del bloque y un byte por bloque: 1 si está, 0 si es relleno


def tramos(f):
    """Los trozos del disco que tienen algo: (dónde empieza, cuánto ocupa)."""
    def lee(donde, cuanto):
        f.seek(donde)
        return f.read(cuanto)

    dol, fst, tam_fst = struct.unpack(">3I", lee(0x420, 12))
    yield 0, 0x2440                                                        # las cabeceras
    yield 0x2440, 0x20 + sum(struct.unpack(">2I", lee(0x2454, 8)))         # el cargador
    cab = struct.unpack(">54I", lee(dol, 0xD8))
    yield dol, max(cab[i] + cab[36 + i] for i in range(18))                # el programa: 18 trozos, con su sitio y su tamaño
    yield fst, tam_fst                                                     # la lista de archivos
    lista = lee(fst, tam_fst)
    for i in range(1, struct.unpack_from(">I", lista, 8)[0]):
        tipo, donde, cuanto = struct.unpack_from(">3I", lista, 12 * i)
        if tipo >> 24 == 0 and cuanto:                                     # los demás son carpetas
            yield donde, cuanto


def main():
    entrada, salida = sys.argv[1:3]
    with open(entrada, "rb") as f:
        cab = f.read(0x20)
        if cab[:4] in (b"RVZ\x01", b"WIA\x01") or cab[:3] == b"WBF" or cab[:4] == b"\x01\xc0\x0b\xb1":
            sys.exit("error: ese disco está comprimido. Conviértelo antes a .iso con Dolphin: la guía dice cómo.")
        if cab[:4] == b"CISO":
            sys.exit("error: ese disco ya es un .ciso. No hay nada que hacer: súbelo tal como está.")
        if cab[0x1C:0x20] != b"\xc2\x33\x9f\x3d":
            sys.exit("error: ese archivo no es la imagen de un disco de GameCube.")
        if cab[:6] != b"GAFE01" or cab[7] != 0:
            sys.exit("error: ese disco es %s, revisión %d. Hace falta la versión americana, GAFE01, revisión 0."
                     % (cab[:6].decode("latin-1"), cab[7]))
        usados = sorted({b for donde, cuanto in tramos(f) for b in range(donde // BLOQUE, (donde + cuanto - 1) // BLOQUE + 1)})
        mapa = bytearray(CABECERA - 8)
        with open(salida + ".parte", "wb") as g:
            g.seek(CABECERA)
            for b in usados:
                f.seek(b * BLOQUE)
                g.write(f.read(BLOQUE).ljust(BLOQUE, b"\0"))
                mapa[b] = 1
            g.seek(0)
            g.write(b"CISO" + struct.pack("<I", BLOQUE) + mapa)
    os.replace(salida + ".parte", salida)


if __name__ == "__main__":
    main()
