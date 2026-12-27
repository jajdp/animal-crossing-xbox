# Animal Crossing on Xbox — the UWP port

How to take the PC port of *Animal Crossing* (GameCube, 2002), in its 64-bit version,
[birabittoh/ACGC-PC-Port](https://github.com/birabittoh/ACGC-PC-Port), and run it **on an Xbox Series X in Developer Mode**, from
your own disc.

*(Español: [README.es.md](README.es.md))*

It is not a theory: it was played on 2026-09-17, with a controller. It reaches its title screen at 1920×1080, and from there to the
town.

**To build it and install it: [docs/INSTALL.md](docs/INSTALL.md)**, from an empty folder to the game on the console.

## Which console this was tested on

**An Xbox Series X**, in Developer Mode. That is the only hardware anything claimed here covers.

**A Series S has never been tried — not once.** It is a different machine: less memory available to a game and a weaker GPU. This
may work on one, it may run slower, or it may not start at all; nothing here has been measured on it. If you run it on a Series S,
what you get is not what this README reports, and none of the numbers here are a promise about that console.

## What is here

| | |
|---|---|
| `tools/` | Three scripts that go from an empty folder to a signed package, with everything in the exact version this was tested with, and a fourth that gets your disc ready. And the ones they lean on: the one that translates the project's build to the console's, the one that draws the plain images and the one that takes the padding out of the disc |
| `patches/` | What changes in the game's project, in a single patch |
| `src/` | The way in for the console, and three small headers that Visual C++ does not have |
| `package/` | The manifest. There is nothing to edit in it |
| `docs/` | [The step-by-step](docs/INSTALL.md), [how it works](docs/HOW-IT-WORKS.md), [the exact versions](docs/DEPENDENCIES.md) and [the package's images](docs/ASSETS.md), in English and Spanish |

## What is **not** here

No disc, no built program, no package, no artwork, no signing certificate, and none of the libraries that go in the package: the
scripts bring them from where their authors publish them. See [`NOTICE.md`](NOTICE.md).

## What you need first

| | |
|---|---|
| A PC | With Windows 10 or 11, Git, Python 3 and Visual Studio 2022. [INSTALL.md](docs/INSTALL.md) says which parts of it |
| Your own disc | *Animal Crossing* for GameCube, the American version |
| An Xbox | In Developer Mode |

## What it had to solve

These are the things that cost time. The scripts already deal with all of them:

| | Symptom | Fix |
|---|---|---|
| 1 | It dies on a black screen around frame 200, with `GL_OUT_OF_MEMORY`, and there are almost 5 GB free | Showing the first frames leaves OpenGL unable to create anything more. The first 32 are not shown |
| 2 | An access violation inside Mesa, at about the same point | Mesa's version. 24.3.0-rc2 does it; 25.2.6 does not |
| 3 | `address not 32Byte aligned`, over and over | The macro the game asks for alignment with was empty for clang, without a warning. Now clang takes GCC's |
| 4 | It installs, and does not open: `0x8027025B` | The C++ libraries go as a dependency, and not inside the package |
| 5 | It does not install: `0x80070057` | The manifest needs a real language: `x-generate` is only for Visual Studio's own projects |
| 6 | The console's portal sometimes rejects the disc, 1.36 GB, with an error 500 | Almost all of a disc is padding. Without it, it takes 30 MB |

[HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md) has the detail, and [how it was checked](docs/HOW-IT-WORKS.md#how-this-was-verified).

## Credits and license

**Almost none of what makes this work is ours.** This repository is a recipe that glues together other people's work; without any
one of these pieces there would be no port at all.

| What it does | Who made it | License |
|---|---|---|
| **[ac-decomp](https://github.com/ACreTeam/ac-decomp)** — the decompilation of *Animal Crossing* | **ACreTeam** | CC0 |
| **[Nookery](https://github.com/flyngmt/Nookery)**, which used to be called ACGC-PC-Port — the PC port of that decompilation | **FlyingMeta** | MIT |
| **[ACGC-PC-Port](https://github.com/birabittoh/ACGC-PC-Port)** — its 64-bit version, the one used here | **birabittoh** | MIT |
| **[fixNES](https://github.com/FIX94/fixNES)** — inside it, the emulator for the NES games you find in the town | **FIX94** | MIT |
| **[bc7decomp](https://github.com/richgel999/bc7enc_rdo)** and **[glad](https://github.com/Dav1dde/glad)** — inside it, what reads the HD textures and what loads OpenGL | **Richard Geldreich, Jr.**; **David Herberger** | MIT or public domain; WTFPL or CC0, and Apache 2.0 |
| **[Mesa](https://mesa3d.org)** — the OpenGL of the console. It carries **[zlib](https://zlib.net)**, and Microsoft's `dxil.dll` | the **Mesa** contributors; for UWP, **[aerisarn](https://github.com/aerisarn/mesa-uwp)**; this build, **SternXD**, in [uwp-dep](https://github.com/XboxEmulationHub/uwp-dep). zlib, **Jean-loup Gailly** and **Mark Adler** | MIT; zlib; and Microsoft's own terms |
| **[SDL](https://github.com/libsdl-org/SDL)** — window, controller and sound on the console | **Sam Lantinga** and the SDL contributors; built for the console by **Daniel Worley**, in [uwp-dep](https://github.com/worleydl/uwp-dep) | zlib |
| **[llvm-mingw](https://github.com/mstorsjo/llvm-mingw)** and **[WinLibs](https://winlibs.com)** — the compilers. They are not in the package | **Martin Storsjö** and **Brecht Sanders** | each piece, its own |

**The entry for the console, the scripts and this documentation** are by **Recompilaciones**, under the [MIT License](LICENSE).

*Animal Crossing* is © Nintendo. This project is not affiliated with Nintendo, with Microsoft or with the authors of the projects
above, and it distributes nothing that belongs to them — see [`NOTICE.md`](NOTICE.md). Rights holders can write to
**jajdpmail@gmail.com**.
