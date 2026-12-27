# Dependencies

*(Español: [DEPENDENCIES.es.md](DEPENDENCIES.es.md))*

## What the scripts bring, and in which version

`preparar.ps1` fetches each repository at that exact commit, and checks the two compilers by their SHA-256.

| | Version |
|---|---|
| [birabittoh/ACGC-PC-Port](https://github.com/birabittoh/ACGC-PC-Port), the game's project | commit `915fb86`, of 2026-06-01. The PC part, MIT; the decompilation, CC0 |
| SDL2, already built for the console | From [worleydl/uwp-dep](https://github.com/worleydl/uwp-dep), commit `0ec87d2`. zlib |
| Mesa 25.2.6, already built for the console | From [XboxEmulationHub/uwp-dep](https://github.com/XboxEmulationHub/uwp-dep), commit `b794346`. MIT; it comes with zlib, and with Microsoft's `dxil.dll`, under Microsoft's terms |
| [WinLibs](https://winlibs.com) | GCC 16.2.0, with CMake and ninja. It is only used to ask the project how it is built: nothing is compiled with it |
| [llvm-mingw](https://github.com/mstorsjo/llvm-mingw) | 20260616, with clang 22.1.8. Only the compiler and the linker are used |

## What you put

| | |
|---|---|
| Visual Studio 2022 | With **Desktop development with C++** and **Universal Windows Platform tools**. From it come the console's libraries and headers, and `makeappx` and `signtool` |
| Git | Any recent version |
| Python | 3.8 or newer. Nothing is installed in it |
| PowerShell | The **5.1** that Windows ships. The commands carry `-ExecutionPolicy Bypass` because a Windows as it comes does not run scripts |
| Your own disc | *Animal Crossing* for GameCube, American, `GAFE01`, revision 0. The whole `.iso` it was tested with takes 1,459,978,240 bytes and has this SHA-1: `2d2b1fa3883f49af779ce9ca133db3be17be8f32` |
| An Xbox | In **Developer Mode**, with a user signed in |
