# tools/

*(Español: [README.es.md](README.es.md))*

Run them in this order, as [`../docs/INSTALL.md`](../docs/INSTALL.md) says:

| | |
|---|---|
| `preparar.ps1` | Downloads the game's project and what it is built with, and applies the patch |
| `compilar.ps1` | Builds the game. It always builds everything, in a minute or so |
| `empaquetar.ps1 -Version 1.0.0.0` | Packages it and signs it with your certificate |
| `disco.ps1 -Disco <your disc>` | Checks your disc and leaves it ready to be uploaded. Once is enough |

These are the ones they use, and they are not run on their own:

| | |
|---|---|
| `comun.ps1` | What the other four share |
| `construir_uwp.py` | Builds the game for the console, reading from the project itself how it is built |
| `mosaicos.py` | Draws the images that are missing from the package |
| `disco.py` | Takes the padding out of the disc |

There is no path to edit: everything goes in the folder that contains this repository. Each step leaves everything it says in
`registros\`, next to it.

`-Version` has to go up with every package. The console will not replace an installed package with another one carrying the same
version, and the failure looks like the new build is broken.
