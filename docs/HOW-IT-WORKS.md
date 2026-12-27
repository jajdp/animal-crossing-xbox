# How it works

*(Español: [HOW-IT-WORKS.es.md](HOW-IT-WORKS.es.md))*

## The path, script by script

| Script | What it does |
|---|---|
| `preparar.ps1` | Fetches the game's project at one commit and applies `patches/01-xbox.patch` to it. Then the libraries for the console, SDL2 and Mesa, already built; and the compilers: GCC with CMake and ninja, and clang |
| `compilar.ps1` | Gets the project's PC version ready, without building it, and asks it how it would be built. `construir_uwp.py` translates each of those orders to clang and links the program |
| `empaquetar.ps1` | Puts your certificate's name and the version in the manifest, draws the images that are missing (`mosaicos.py`), and packs and signs |
| `disco.ps1` | Checks that your disc is the one the game needs and leaves it without its padding (`disco.py`) |

What they share is in `comun.ps1`: where each thing goes, how Visual Studio is found, and how each step leaves its log.

## The method: ask the project how it is built

The project has its own CMake build, and it changes. Keeping a second one for the console would mean chasing it forever, so there is
none: `compilar.ps1` configures the PC version, with GCC, and asks ninja which orders it would give. That version never gets
compiled. They are 3,997 files, and each order is run with clang instead, with the same options and the same headers: a file that
the project adds shows up on its own.

The console wants Visual C++'s conventions, its “store” C library and a program marked as `/appcontainer`. The project's code wants
GCC's extensions, which Visual C++ does not have. clang gives both things at once, and `ld.lld` links it.

The game's code is built with no optimization at all, on purpose: the project says that any level brings out mistakes in the
original code, and the game crashes. Only the NES emulator it carries is optimized. Here it is the same.

## What changes in the game's project

One patch, over 13 files. What only makes sense on the console is behind `ACGC_UWP`, so the project still builds for the PC.

### The first frames are not shown

This is the one that decided whether there was a port or not. The game started, and around frame 200 it died on a black screen with
`GL_OUT_OF_MEMORY`. It was not memory: 4,982 MB of 5,120 were free, the GPU had not been reset, and even a texture of 128 bytes was
refused.

The place was found by trying to create a small texture at each point of the start-up. The cut was between two lines in a row, and
the one in the middle was the one that shows the frame, `SDL_GL_SwapWindow`. **Showing the first frames leaves OpenGL unable to
create anything more**, always from the ninth on. Vertical sync, the size of the window, full screen or waiting up to 50 ms between
frames change nothing. What does is how many are skipped at the start: with 4 it still breaks, and with 16 it does not. The patch
skips 32, half a second in which the game is still reading the disc and has not drawn anything.

*Why* it happens, inside Mesa, is not known.

### The alignment that was being thrown away

The game asks for certain buffers to start at a multiple of 32, with a macro that is written differently for each compiler:

```c
#if defined(__MWERKS__) || defined(__GNUC__)
#define ATTRIBUTE_ALIGN(num) __attribute__((aligned(num)))
#elif defined(_MSC_VER)
#define ATTRIBUTE_ALIGN(num)
```

With Visual C++'s conventions, clang defines `_MSC_VER` and not `__GNUC__`, so it took the second branch: **every alignment the game
asks for was lost, without a warning**, and the log filled up with `address not 32Byte aligned`. The macro is in two headers, and in
the other one that branch uses `__declspec(align())`, which has to go before the declaration: written after it, as here, it does
nothing. The patch has clang take GCC's branch in both, because clang understands it.

Next to it, one more of the same family: the memory that stands for the GameCube's auxiliary RAM came from a plain `malloc`, which
promises a multiple of 16, and the game checks for 32. Now it asks for 32.

### The rest

- **The window** is 1920×1080, which is what an app gets on the console. And the antialiasing starts turned off, because that is how
  it was played; `settings.ini` turns it on.
- **Eight files that clang refuses** and GCC lets through with `-fpermissive`: numbers used as enumerations, an `operator new` that
  takes a 32-bit size, two missing headers. And a variable shared between C and C++, `arena_memory`: with Visual C++'s conventions,
  its name is one in C and another in C++.

## What this repository adds

- **`src/uwp/main.cpp`**, the way in. On the console a program does not start at `main()`: the system creates a window and hands it
  over. SDL does that dance if it is asked to, and this asks it to. Before that, it moves the game to the app's own folder: the game
  opens everything with relative paths —the disc, the save, the settings—, and the folder it is installed in is read-only. It also
  copies the two shaders there. It asks the game for its full log, which otherwise it throws away, and leaves three files: what the
  game says, its errors, and how it started.
- **`src/compat/`**, three small headers that Visual C++ does not have: `dirent.h`, `strings.h` and `unistd.h`, with only what the
  project uses.
- **`tools/`** and **`package/`**: the scripts and the manifest.

## Two things in the package that matter

**Mesa's version, 25.2.6.** The console has no OpenGL: Mesa gives it, on top of Direct3D 12. With 24.3.0-rc2, the game dies with an
access violation inside Mesa, also around frame 200; with 25.2.6, the one it was played with, it does not. That one is already built
for the console in a commit that no longer hangs from any branch. `preparar.ps1` asks for it by its number, and GitHub serves it as
long as it keeps it. If one day it does not, the script says so, and the package takes the 25.1.1 that comes with SDL2.

**Microsoft's C++ libraries, outside.** They go as a dependency, `Microsoft.VCLibs.x64.14.00.appx`. With their DLLs inside, the
package installs and then does not open: `0x8027025B`.

## The disc without its padding

A GameCube disc always takes 1.36 GB, and this game uses 27 MB of it. A `.ciso` is the same disc with only the blocks that have
something —15 of 2 MB each, here— and a list at the start saying which ones they are. The project already reads it. `disco.py` finds
the used blocks by reading the disc's own list of files, not by looking for zeros, because a real disc is padded with random
numbers.

## What it does not do

- **It does not survive going out to Home.** In Developer Mode the console closes the app, and coming back starts it over.
- **How fast it runs has hardly been measured.** In the run that first reached the title screen, only two frames took more than 20
  ms, both while starting. From there on, what has been checked is that it is played: a game and the town, with the controller.

## How this was verified

On 2026-12-27, steps 2, 3, 5 and 6 of [INSTALL.md](INSTALL.md) were followed from an empty folder, with the commands on that page
and in a window that only knew Windows, Git, Python and Visual Studio:

- **Downloading, building, packaging and signing, and preparing the disc.** It took a little under 3 minutes, on a 24-thread PC.
  Running `preparar.ps1` again changes nothing.
- **The program**, compared file by file with the one that was played on the console. Of its 3,998 files, 3,925 come out identical,
  and in 70 the only thing that changes is the folder they were built in. The other three are the way in, because Microsoft's
  C++/WinRT headers were an older version; `pc_settings.c`, because back then the antialiasing was turned off by hand, in
  `settings.ini`; and `pc_main.c`, which could read a few settings from a file to try things out, and here has them fixed at the
  values it was played with.
- **SDL2 and the four Mesa libraries** are, byte for byte, the ones in that package.
- **The disc without its padding.** With the project's own code, the 10 files, the program and the module that the game takes from
  the `.ciso` are identical to the ones it takes from the whole disc.

**The package made that day has not been installed on a console.** The one that was played there, on 2026-09-17, was built from the
same commit, and read the whole disc, an `.iso`, from a folder named `rom`.
