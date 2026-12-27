# Animal Crossing en Xbox — el port UWP

Cómo coger el port de PC de *Animal Crossing* (GameCube, 2002), en su versión de 64 bits,
[birabittoh/ACGC-PC-Port](https://github.com/birabittoh/ACGC-PC-Port), y hacerlo correr **en una Xbox Series X en modo
desarrollador**, con tu propio disco.

*(English: [README.md](README.md))*

No es una teoría: se jugó el 2026-09-17, con mando. Llega a su pantalla de título a 1920×1080, y de ahí al pueblo.

**Para compilarlo e instalarlo: [docs/INSTALL.es.md](docs/INSTALL.es.md)**, de una carpeta vacía al juego en la consola.

## En qué consola se ha probado

**Una Xbox Series X**, en modo desarrollador. Es el único equipo del que habla lo que se afirma aquí.

**En una Series S no se ha probado nunca, ni una vez.** Es otra máquina: menos memoria para un juego y una GPU más floja. Puede que
funcione, que vaya más lento o que no arranque; aquí no se ha medido nada en ella. Si lo ejecutas en una Series S, lo que veas no es
lo que cuenta este README, y ninguna de sus cifras promete nada sobre esa consola.

## Lo que hay aquí

| | |
|---|---|
| `tools/` | Tres guiones que van de una carpeta vacía a un paquete firmado, con cada cosa en la versión exacta con la que se probó, y un cuarto que prepara tu disco. Y los que usan por dentro: el que traduce la compilación del proyecto a la de la consola, el que dibuja las imágenes sencillas y el que le quita el relleno al disco |
| `patches/` | Lo que cambia en el proyecto del juego, en un solo parche |
| `src/` | La entrada para la consola, y tres cabeceras pequeñas que Visual C++ no tiene |
| `package/` | El manifiesto. No hay nada que editar en él |
| `docs/` | [El paso a paso](docs/INSTALL.es.md), [cómo funciona](docs/HOW-IT-WORKS.es.md), [las versiones exactas](docs/DEPENDENCIES.es.md) y [las imágenes del paquete](docs/ASSETS.es.md), en inglés y en español |

## Lo que **no** hay aquí

Ni disco, ni programa compilado, ni paquete, ni imágenes, ni certificado de firma, ni ninguna de las bibliotecas que van en el
paquete: los guiones las traen de donde las publican sus autores. Mira [`NOTICE.es.md`](NOTICE.es.md).

## Lo que necesitas antes

| | |
|---|---|
| Un PC | Con Windows 10 u 11, Git, Python 3 y Visual Studio 2022. [INSTALL.es.md](docs/INSTALL.es.md) dice qué partes |
| Tu propio disco | *Animal Crossing* de GameCube, la versión americana |
| Una Xbox | En modo desarrollador |

## Lo que hubo que resolver

Es lo que costó tiempo. Los guiones ya se ocupan de todo:

| | Síntoma | Arreglo |
|---|---|---|
| 1 | Muere en una pantalla negra hacia el fotograma 200, con `GL_OUT_OF_MEMORY`, y hay casi 5 GB libres | Enseñar los primeros fotogramas deja a OpenGL incapaz de crear nada más. Los 32 primeros no se enseñan |
| 2 | Una violación de acceso dentro de Mesa, más o menos en el mismo punto | La versión de Mesa. Con la 24.3.0-rc2 pasa; con la 25.2.6, no |
| 3 | `address not 32Byte aligned`, una y otra vez | La macro con la que el juego pide la alineación se quedaba vacía con clang, sin un aviso. Ahora clang toma la de GCC |
| 4 | Se instala, y no se abre: `0x8027025B` | Las bibliotecas de C++ van como dependencia, y no dentro del paquete |
| 5 | No se instala: `0x80070057` | El manifiesto necesita un idioma de verdad: `x-generate` solo vale en los proyectos de Visual Studio |
| 6 | El portal de la consola rechaza a veces el disco, de 1,36 GB, con un error 500 | Casi todo el disco es relleno. Sin él, ocupa 30 MB |

El detalle está en [HOW-IT-WORKS.es.md](docs/HOW-IT-WORKS.es.md), y [cómo se
comprobó](docs/HOW-IT-WORKS.es.md#cómo-se-ha-comprobado).

## Créditos y licencia

**Casi nada de lo que hace que esto funcione es nuestro.** Este repositorio es una receta que junta el trabajo de otros; sin
cualquiera de estas piezas no habría port.

| Qué hace | Quién lo hizo | Licencia |
|---|---|---|
| **[ac-decomp](https://github.com/ACreTeam/ac-decomp)** — la decompilación de *Animal Crossing* | **ACreTeam** | CC0 |
| **[Nookery](https://github.com/flyngmt/Nookery)**, que antes se llamaba ACGC-PC-Port — el port de PC de esa decompilación | **FlyingMeta** | MIT |
| **[ACGC-PC-Port](https://github.com/birabittoh/ACGC-PC-Port)** — su versión de 64 bits, la que se usa aquí | **birabittoh** | MIT |
| **[fixNES](https://github.com/FIX94/fixNES)** — dentro de él, el emulador de los juegos de NES que aparecen en el pueblo | **FIX94** | MIT |
| **[bc7decomp](https://github.com/richgel999/bc7enc_rdo)** y **[glad](https://github.com/Dav1dde/glad)** — dentro de él, lo que lee las texturas HD y lo que carga OpenGL | **Richard Geldreich, Jr.**; **David Herberger** | MIT o dominio público; WTFPL o CC0, y Apache 2.0 |
| **[Mesa](https://mesa3d.org)** — el OpenGL de la consola. Lleva **[zlib](https://zlib.net)**, y `dxil.dll`, de Microsoft | los colaboradores de **Mesa**; para UWP, **[aerisarn](https://github.com/aerisarn/mesa-uwp)**; esta compilación, **SternXD**, en [uwp-dep](https://github.com/XboxEmulationHub/uwp-dep). zlib, **Jean-loup Gailly** y **Mark Adler** | MIT; zlib; y las condiciones de Microsoft |
| **[SDL](https://github.com/libsdl-org/SDL)** — ventana, mando y sonido en la consola | **Sam Lantinga** y los colaboradores de SDL; compilada para la consola por **Daniel Worley**, en [uwp-dep](https://github.com/worleydl/uwp-dep) | zlib |
| **[llvm-mingw](https://github.com/mstorsjo/llvm-mingw)** y **[WinLibs](https://winlibs.com)** — los compiladores. No van en el paquete | **Martin Storsjö** y **Brecht Sanders** | cada pieza, la suya |

**La entrada para la consola, los guiones y esta documentación** son de **Recompilaciones**, con [licencia MIT](LICENSE).

*Animal Crossing* es © Nintendo. Este proyecto no tiene relación con Nintendo, con Microsoft ni con los autores de los proyectos de
arriba, y no distribuye nada que les pertenezca: mira [`NOTICE.es.md`](NOTICE.es.md). Los titulares de derechos pueden escribir a
**jajdpmail@gmail.com**.
