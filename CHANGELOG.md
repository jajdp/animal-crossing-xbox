# Changelog

All notable changes to this repository. Dates are `YYYY-MM-DD`.

The versions here are **the repository's**, not the package's. The package's is whatever you pass to
`tools\empaquetar.ps1 -Version`, and it has to go up with every package you install.

## [1.1.0] — 2026-12-27

### Fixed

- **The instructions could not be followed, and now they can.** They left out how to get the compilers and the libraries, called
  the build script with an option it did not have, and that script did not even start.
  [docs/INSTALL.md](docs/INSTALL.md) is new: from an empty folder to the game on the console. Everything that happens on the PC —
  downloading, building, packaging, signing and preparing the disc — was done that way, with the commands on that page, before
  publishing it. The package that came out has not been installed on a console: the one that was played there was built in
  September, from the same commit.
- **The change that makes the game start was missing.** The documentation said that the patches skipped the first frames, and none of
  them did. Whoever followed the recipe got a game that dies on a black screen around frame 200.
- **The antialiasing starts turned off**, which is how it was played on the console. The recipe left it on without saying so.
- **The packager took by default the version of Mesa that makes the game crash**, 24.3.0-rc2, although the documentation warned
  against it. Now there is only 25.2.6, the one it was played with, and `preparar.ps1` downloads it.
- It told you to upload the disc in pieces and join them on the console, which nobody can do.
- The credits named Dawn, SDL3, nod and `dxcompiler`, which this port does not use.

### Added

- `tools/preparar.ps1`, `tools/compilar.ps1` and `tools/empaquetar.ps1`. No path to edit: everything goes in the folder that contains
  the repository. They say which part of Visual Studio is missing, leave a log of each step, and go on from where they were if
  they are cut.
- `tools/disco.ps1`: checks that your disc is the one the game needs, and leaves it without its padding. It goes from 1.36 GB
  to 30 MB, and the console's portal takes it without trouble. It has been checked on the PC, with the project's own code.
- Everything that is downloaded is fixed: the three repositories by their commit, the two compilers by their SHA-256. And MSYS2 is no
  longer needed.
- `tools/mosaicos.py` draws plain images for the package. Before, it could not be made without supplying your own.
- In the credits: fixNES, bc7decomp, glad and zlib, which do go in the package, and who built Mesa and SDL2 for the console.

### Changed

- The changes in the game's project are now one patch, `patches/01-xbox.patch`, with its comments in English.
- `tools/construir_uwp.py` gets its paths from `compilar.ps1`. Before, several of them only existed on the PC where it was written.
- `libuwp` no longer goes in the package: this game does not use it.

### Removed

- `tools/acgc_parches.py`, `tools/acgc_mosaicos.py`, `tools/empaquetar_uwp.ps1` and `package/Assets/`, replaced by the above.

## [1.0.3] — 2026-11-03

### Changed

- **One reference the 1.0.2 sweep missed.** `tools/acgc_parches.py` still explained the alignment
  patch by comparing it with another port's. It now says what the fault *is* — an alignment bug,
  and those do not show the symptom where the cause is — and points at the other one in this same
  file, the ARAM's, which is the part worth knowing.

The sweep missed it for a reason worth writing down: it filtered its own output **by file name**
to drop false positives, and since the file is called `acgc_parches.py`, that dropped every line
of it along with them. Filter the matched text, never the path.

## [1.0.2] — 2026-11-03

### Changed

- **This repository no longer explains itself by pointing at other ports.** A dozen passages
  introduced the method, a trap or a decision as "the same as in such-and-such other port" — in
  the README, in `HOW-IT-WORKS.md`, in `src/uwp/main.cpp`, in both build tools and in the
  manifest's comments. Anyone who came here for *Animal Crossing* had no reason to know those
  ports, and the comparison was never the point: each one carried a fact that reads better stated
  outright. So the method is now described on its own terms; the `<intrin.h>` attempt that made
  things worse is reported as the measurement it is; and the note about activating the
  `CoreWindow` says **what happens when it is missing** — the app is taken for hung and closed
  within seconds, with no dump — instead of where that was learned.
- `tools/empaquetar_uwp.ps1`: the `-Mesa mesa-banjo` option **keeps its name**. It is a parameter
  value and a folder on disk, so renaming it would break the tool for anyone who already has that
  folder; what changed is that its comments now say what the set contains — Mesa 25.1.1 with the
  SDL2 and `libuwp` that shipped with it, which is why it is the only option that replaces those
  two — rather than where it came from.
- **The VCLibs note no longer assumes the framework is already on the console.** It says the
  console has to have it, and that if yours does not, the Device Portal takes dependency packages
  alongside the main one. The old wording was true of the console this was tested on and of
  nobody else's.

Nothing in the recipe or the tools changed behaviour, and that was checked: the three Python tools
and the manifest still parse, and `empaquetar_uwp.ps1` still parses under Windows PowerShell 5.1
with its BOM and its CRLF intact.

## [1.0.1] — 2026-10-20

### Changed

- **The README now says which console this was tested on, and which one it was not.** Everything here
  was built and measured on an **Xbox Series X** in Developer Mode; a **Series S has never been tried**,
  so nothing here says anything about one. The wording used to say "Xbox Series", which reads as if it
  covered both, and it does not.

## [1.0.0] — 2026-10-13

First publication. The recipe for the UWP port, as it was applied to the build that runs — and is
played with a controller — on a real Xbox Series X.

### Added

- **`tools/acgc_parches.py`** — thirteen idempotent patches, including the one that mattered most:
  the game's alignment macro was being silently discarded, because clang targeting the MSVC ABI does
  not define `__GNUC__` and `__declspec(align())` is ignored where that macro sits.
- **`tools/construir_uwp.py`** — the translator: it reads the desktop build's own `ninja` commands
  and re-runs them in the console's dialect, so the recipe does not need a second CMake project and
  survives the upstream adding files.
- **`tools/empaquetar_uwp.ps1`** — layout, `makeappx` and `signtool`.
- **`src/uwp/main.cpp`** and **`src/compat/`** — the WinRT entry point and three headers MSVC does
  not ship.
- **Documentation in both languages**, with the eighteen stumbles and how each was measured rather
  than guessed — including the `GL_OUT_OF_MEMORY` that was not about memory at all.

### Fixed, relative to the tooling this came from

- **The packager's version regex no longer rewrites the manifest's `MinVersion`s.** The old pattern
  matched `Version="…"` anywhere, so it also replaced `TargetDeviceFamily`'s and the VCLibs
  dependency's minimum versions with the package version. It never blocked an install — the console
  has higher versions of both — but the installed manifest stopped requiring what the template
  intends.

### Not included, on purpose

- The disc, the game data, the executable, the `.msix`, the saves and the package tiles.
- The UWP libraries (Mesa, SDL2, `libuwp`): other people's binaries. The guide says where to get
  them, and **which Mesa**, which is not a detail here.
