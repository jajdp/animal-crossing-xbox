# -*- coding: utf-8 -*-
"""Compila Animal Crossing para la consola: con clang y el ABI de Visual C++, y enlazado con ld.lld.

Lo lanza compilar.ps1, que antes configura la versión de PC del proyecto, le pregunta a ninja qué órdenes daría y carga el entorno
«store» de Visual Studio. Sin él, INCLUDE y LIB apuntarían a las bibliotecas de escritorio y el programa no valdría para la consola.

El método: no se toca el sistema de compilación del proyecto ni se mantiene otro. Cada orden de GCC se traduce a clang, con las mismas
opciones y las mismas cabeceras: solo cambian el compilador, la biblioteca de C y el enlazador. Un archivo que el proyecto añada aparece
solo. Es clang porque el código usa extensiones de GCC que Visual C++ no tiene, y la consola exige el ABI de Visual C++.
"""
import argparse
import os
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

_op = argparse.ArgumentParser(description="Compila el juego para la consola. Lo lanza compilar.ps1.")
_op.add_argument("--arbol", type=Path, required=True, help="el proyecto del juego, con el parche puesto")
_op.add_argument("--llvm", type=Path, required=True, help="llvm-mingw, con clang 22")
_op.add_argument("--dep", type=Path, required=True, help="uwp-dep, con SDL2 compilada para la consola")
_op.add_argument("--ordenes", type=Path, required=True, help="lo que contestó «ninja -t commands»")
OPCIONES = _op.parse_args()

ARBOL = OPCIONES.arbol.resolve()
FUENTES = Path(__file__).resolve().parent.parent / "src"
SALIDA = ARBOL / "build-uwp"
CLANG = OPCIONES.llvm / "bin" / "clang.exe"
CLANGXX = OPCIONES.llvm / "bin" / "clang++.exe"
LLD = OPCIONES.llvm / "bin" / "ld.lld.exe"
SDL2 = OPCIONES.dep / "x64"
TARGET = "--target=x86_64-pc-windows-msvc"

# Avisos que clang trata como errores y que este código dispara a montones. GCC los deja pasar con -fpermissive.
SUAVES = ["-Wno-implicit-int", "-Wno-implicit-function-declaration", "-Wno-incompatible-pointer-types", "-Wno-int-conversion",
          "-Wno-incompatible-function-pointer-types", "-fno-builtin"]
SUAVES_CXX = ["-Wno-register", "-Wno-c++11-narrowing", "-Wno-writable-strings"]

DEFINES = [
    "-DACGC_UWP",                          # lo que en el código solo vale para la consola
    "-D_MT", "-D_DLL",                     # el CRT de Visual C++ en una DLL, que es el único que la consola admite
    "-Dstrdup=_strdup",                    # el CRT «store» solo lo tiene con el guion bajo
    # SDL_endian.h define _m_prefetch a mano, por un problema de Clang 11; en clang 22 viene con el compilador y chocan. SDL solo lo
    # hace si no está la guarda de la cabecera de clang: basta con declararla.
    "-D__PRFCHWINTRIN_H",
    "-DPC_GL_DEBUG",                       # del propio proyecto: que cuente cada error de OpenGL, con su archivo y su línea
]

BIBLIOTECAS = ["SDL2.lib", "WindowsApp.lib", "OneCore.lib", "ntdll.lib", "ws2_32.lib",
               "msvcrt.lib", "msvcprt.lib", "vcruntime.lib", "ucrt.lib"]       # las cuatro últimas, el CRT «store»


def separa(orden):
    """Los trozos de una orden de Windows. shlex no vale: aquí hay comillas a mitad de palabra y barras invertidas."""
    trozos, actual, dentro, vivo = [], [], False, False
    for letra in orden:
        if letra == '"':
            dentro, vivo = not dentro, True
        elif letra.isspace() and not dentro:
            if vivo:
                trozos.append("".join(actual))
            actual, vivo = [], False
        else:
            actual.append(letra)
            vivo = True
    if vivo:
        trozos.append("".join(actual))
    return trozos


def traduce(orden):
    """Una orden de GCC, dicha para clang. Devuelve la orden, el archivo y el objeto."""
    trozos = separa(orden)
    cxx = Path(trozos[0]).stem.lower() in ("g++", "c++")
    # compat trae tres cabeceras que Visual C++ no tiene, y va delante.
    nueva = ([str(CLANGXX if cxx else CLANG), TARGET] + SUAVES + (SUAVES_CXX if cxx else []) + DEFINES
             + ["-I", str(FUENTES / "compat"), "-isystem", str(SDL2 / "include")])
    fuente, i = None, 1
    while i < len(trozos):
        t = trozos[i]
        if t in ("-MT", "-MF", "-o"):
            i += 2
        elif t == "-c":
            fuente = trozos[i + 1]
            i += 2
        elif t in ("-MD", "-fpermissive"):
            i += 1
        else:
            nueva.append(t)
            i += 1
    relativa = os.path.relpath(fuente, ARBOL)
    # El main() del juego cambia de nombre: en la consola, el de verdad lo pone src/uwp/main.cpp.
    if relativa.replace("\\", "/") == "pc/src/pc_main.c":
        nueva.append("-Dmain=acgc_game_main")
    objeto = SALIDA / "obj" / (relativa + ".obj")
    return nueva + ["-c", fuente, "-o", str(objeto)], relativa, objeto


def entrada():
    """src/uwp/main.cpp, con dos opciones que solo lleva él.

    WINAPI_FAMILY_APP: sin ella SDL no declara SDL_WinRTRunApp. Al juego no se le pone, porque le cambiaría las cabeceras de Windows.
    C++20: C++/WinRT pide <coroutine>; con uno anterior va a buscar <experimental/coroutine>, que con clang es un error.
    """
    objeto = SALIDA / "obj" / "uwp_main.obj"
    return ([str(CLANGXX), TARGET, "-std=c++20", "-DWINAPI_FAMILY=WINAPI_FAMILY_APP", "-fno-strict-aliasing", "-w"] + DEFINES
            + ["-isystem", str(SDL2 / "include"), "-isystem", str(SDL2 / "include" / "SDL2"),
               "-c", str(FUENTES / "uwp" / "main.cpp"), "-o", str(objeto)], "src/uwp/main.cpp", objeto)


def compila(trabajo):
    orden, nombre, objeto = trabajo
    objeto.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(orden, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return nombre, r.returncode, r.stderr


def enlaza(objetos):
    exe = SALIDA / "AnimalCrossing.exe"
    opciones = ["/nologo", "/machine:x64", "/appcontainer",
                # Con la versión: ld.lld pone la 6.0, y a una app con menos de la 6.2 la consola no la abre (0x8027025B).
                "/subsystem:windows,10.0",
                "/dynamicbase", "/nxcompat", "/largeaddressaware", "/opt:ref", "/opt:icf",
                "/nodefaultlib:libcmt", "/nodefaultlib:libcpmt", "/nodefaultlib:libvcruntime", "/nodefaultlib:libucrt",
                f"/libpath:{SDL2 / 'lib'}", f"/out:{exe}"] + [str(o) for o in objetos] + BIBLIOTECAS
    # En un archivo: son casi cuatro mil objetos, y no caben en una línea de órdenes de Windows.
    respuesta = SALIDA / "enlace.rsp"
    respuesta.write_text("\n".join(f'"{o}"' for o in opciones), encoding="utf-8")
    r = subprocess.run([str(LLD), "-flavor", "link", f"@{respuesta}"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(r.stdout + r.stderr)
    if r.returncode != 0:
        raise SystemExit("error: no enlaza")
    print(f"{exe}: {exe.stat().st_size:,} bytes")


def main():
    if os.environ.get("VSCMD_ARG_app_plat") != "UWP":
        raise SystemExit("error: falta el entorno «store» de Visual Studio: esto lo lanza compilar.ps1")
    ordenes = [o for o in OPCIONES.ordenes.read_text(encoding="utf-8", errors="replace").splitlines() if ".obj" in o and " -c " in o]
    if not ordenes:
        raise SystemExit(f"error: en {OPCIONES.ordenes} no hay ninguna orden de compilar")
    trabajos = [traduce(o) for o in ordenes] + [entrada()]
    print(f"a compilar: {len(trabajos)}", flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as hilos:
        hechos = list(hilos.map(compila, trabajos))
    mal = [h for h in hechos if h[1] != 0]
    print(f"compilados {len(hechos) - len(mal)} de {len(hechos)} en {time.time() - t0:.0f} s", flush=True)
    if mal:
        for nombre, _, dice in mal[:20]:
            print(f"\n--- {nombre}\n{dice}")
        raise SystemExit(f"error: {len(mal)} archivos no compilan")
    enlaza([t[2] for t in trabajos])


if __name__ == "__main__":
    main()
