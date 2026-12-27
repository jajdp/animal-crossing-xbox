# Dependencias

*(English: [DEPENDENCIES.md](DEPENDENCIES.md))*

## Lo que traen los guiones, y en qué versión

`preparar.ps1` baja cada repositorio en ese commit exacto, y comprueba los dos compiladores por su SHA-256.

| | Versión |
|---|---|
| [birabittoh/ACGC-PC-Port](https://github.com/birabittoh/ACGC-PC-Port), el proyecto del juego | commit `915fb86`, del 2026-06-01. La parte de PC, MIT; la decompilación, CC0 |
| SDL2, ya compilada para la consola | De [worleydl/uwp-dep](https://github.com/worleydl/uwp-dep), commit `0ec87d2`. zlib |
| Mesa 25.2.6, ya compilada para la consola | De [XboxEmulationHub/uwp-dep](https://github.com/XboxEmulationHub/uwp-dep), commit `b794346`. MIT; viene con zlib, y con `dxil.dll`, de Microsoft, con las condiciones de Microsoft |
| [WinLibs](https://winlibs.com) | GCC 16.2.0, con CMake y ninja. Solo se usa para preguntarle al proyecto cómo se compila: con él no se compila nada |
| [llvm-mingw](https://github.com/mstorsjo/llvm-mingw) | 20260616, con clang 22.1.8. Solo se usan el compilador y el enlazador |

## Lo que pones tú

| | |
|---|---|
| Visual Studio 2022 | Con **Desktop development with C++** y **Universal Windows Platform tools**. De ahí salen las bibliotecas y las cabeceras de la consola, y `makeappx` y `signtool` |
| Git | Cualquier versión reciente |
| Python | 3.8 o más nuevo. No se instala nada en él |
| PowerShell | La **5.1** que trae Windows. Las órdenes llevan `-ExecutionPolicy Bypass` porque un Windows recién puesto no ejecuta guiones |
| Tu propio disco | *Animal Crossing* de GameCube, el americano, `GAFE01`, revisión 0. El `.iso` entero con el que se probó mide 1.459.978.240 bytes y tiene este SHA-1: `2d2b1fa3883f49af779ce9ca133db3be17be8f32` |
| Una Xbox | En **modo desarrollador**, con un perfil iniciado |
