# Cómo funciona

*(English: [HOW-IT-WORKS.md](HOW-IT-WORKS.md))*

## El camino, guion por guion

| Guion | Qué hace |
|---|---|
| `preparar.ps1` | Trae el proyecto del juego en un commit concreto y le aplica `patches/01-xbox.patch`. Después, las bibliotecas de la consola, SDL2 y Mesa, ya compiladas; y los compiladores: GCC con CMake y ninja, y clang |
| `compilar.ps1` | Prepara la versión de PC del proyecto, sin compilarla, y le pregunta cómo se compilaría. `construir_uwp.py` traduce cada una de esas órdenes a clang y enlaza el programa |
| `empaquetar.ps1` | Pone en el manifiesto el nombre de tu certificado y la versión, dibuja las imágenes que falten (`mosaicos.py`), empaqueta y firma |
| `disco.ps1` | Comprueba que tu disco es el que necesita el juego y lo deja sin el relleno (`disco.py`) |

Lo que comparten está en `comun.ps1`: dónde va cada cosa, cómo se encuentra Visual Studio y cómo deja cada paso su registro.

## El método: preguntarle al proyecto cómo se compila

El proyecto tiene su propia compilación con CMake, y cambia. Mantener otra para la consola sería perseguirla siempre, así que no la
hay: `compilar.ps1` configura la versión de PC, con GCC, y le pregunta a ninja qué órdenes daría. Esa versión no llega a compilarse.
Son 3.997 archivos, y cada orden se ejecuta con clang en su lugar, con las mismas opciones y las mismas cabeceras: un archivo que el
proyecto añada aparece solo.

La consola quiere las convenciones de Visual C++, su biblioteca de C «store» y un programa marcado como `/appcontainer`. El código
del proyecto quiere las extensiones de GCC, que Visual C++ no tiene. clang da las dos cosas a la vez, y lo enlaza `ld.lld`.

El código del juego se compila sin ninguna optimización, a propósito: el proyecto dice que cualquier nivel saca a la luz errores del
código original, y el juego se cae. Solo va optimizado el emulador de NES que lleva dentro. Aquí es igual.

## Lo que cambia en el proyecto del juego

Un parche, sobre 13 archivos. Lo que solo tiene sentido en la consola va detrás de `ACGC_UWP`, así que el proyecto se sigue
compilando para el PC.

### Los primeros fotogramas no se enseñan

Es lo que decidía si había port o no. El juego arrancaba, y hacia el fotograma 200 moría en una pantalla negra con
`GL_OUT_OF_MEMORY`. No era memoria: había 4.982 MB libres de 5.120, la GPU no se había reiniciado y hasta una textura de 128 bytes
se rechazaba.

El sitio apareció intentando crear una textura pequeña en cada punto del arranque. El corte quedó entre dos líneas seguidas, y la de
en medio era la que enseña el fotograma, `SDL_GL_SwapWindow`. **Enseñar los primeros fotogramas deja a OpenGL incapaz de crear nada
más**, siempre desde el noveno. La sincronía vertical, el tamaño de la ventana, la pantalla completa o esperar hasta 50 ms entre
fotogramas no cambian nada. Lo que lo cambia es cuántos se saltan al principio: con 4 sigue rompiéndose, y con 16 no. El parche se
salta 32, medio segundo en el que el juego todavía está leyendo el disco y no ha dibujado nada.

*Por qué* pasa, dentro de Mesa, no se sabe.

### La alineación que se tiraba

El juego pide que ciertos búferes empiecen en un múltiplo de 32, con una macro que se escribe distinta para cada compilador:

```c
#if defined(__MWERKS__) || defined(__GNUC__)
#define ATTRIBUTE_ALIGN(num) __attribute__((aligned(num)))
#elif defined(_MSC_VER)
#define ATTRIBUTE_ALIGN(num)
```

Con las convenciones de Visual C++, clang define `_MSC_VER` y no `__GNUC__`, así que tomaba la segunda rama: **todas las
alineaciones que pide el juego se perdían, sin un aviso**, y el registro se llenaba de `address not 32Byte aligned`. La macro está
en dos cabeceras, y en la otra esa rama usa `__declspec(align())`, que tiene que ir delante de la declaración: escrito detrás, como
aquí, no hace nada. El parche hace que clang tome la rama de GCC en las dos, porque la entiende.

Y al lado, otra de la misma familia: la memoria que hace de RAM auxiliar de la GameCube salía de un `malloc` normal, que promete un
múltiplo de 16, y el juego comprueba que sea de 32. Ahora pide 32.

### Lo demás

- **La ventana** es de 1920×1080, que es lo que recibe una app en la consola. Y el antialiasing empieza apagado, porque así se jugó;
  `settings.ini` lo enciende.
- **Ocho archivos que clang rechaza** y GCC deja pasar con `-fpermissive`: números usados como enumeraciones, un `operator new` que
  recibe un tamaño de 32 bits, dos cabeceras que faltan. Y una variable compartida entre C y C++, `arena_memory`: con las
  convenciones de Visual C++, su nombre es uno en C y otro en C++.

## Lo que añade este repositorio

- **`src/uwp/main.cpp`**, la entrada. En la consola un programa no empieza en `main()`: el sistema crea una ventana y se la entrega.
  SDL hace todo ese baile si se le pide, y esto se lo pide. Antes, lleva el juego a la carpeta propia de la app: el juego lo abre
  todo con rutas relativas —el disco, la partida, los ajustes—, y la carpeta donde está instalado es de solo lectura. También copia
  allí los dos sombreadores. Y le pide al juego su registro completo, que si no lo tira, y deja tres archivos: lo que dice el juego,
  sus errores y cómo arrancó.
- **`src/compat/`**, tres cabeceras pequeñas que Visual C++ no tiene: `dirent.h`, `strings.h` y `unistd.h`, con solo lo que usa el
  proyecto.
- **`tools/`** y **`package/`**: los guiones y el manifiesto.

## Dos cosas del paquete que importan

**La versión de Mesa, 25.2.6.** La consola no tiene OpenGL: se lo da Mesa, sobre Direct3D 12. Con la 24.3.0-rc2, el juego muere con
una violación de acceso dentro de Mesa, también hacia el fotograma 200; con la 25.2.6, la que llevaba cuando se jugó, no. Esa está
ya compilada para la consola en un commit que ya no cuelga de ninguna rama. `preparar.ps1` lo pide por su número, y GitHub lo sirve
mientras lo conserve. Si un día no lo hace, el guion lo dice, y el paquete lleva la 25.1.1 que viene con SDL2.

**Las bibliotecas de C++ de Microsoft, fuera.** Van como dependencia, `Microsoft.VCLibs.x64.14.00.appx`. Con sus DLL dentro, el
paquete se instala y después no se abre: `0x8027025B`.

## El disco sin el relleno

Un disco de GameCube ocupa siempre 1,36 GB, y este juego usa 27 MB. Un `.ciso` es el mismo disco con solo los bloques que tienen
algo —aquí, 15 de 2 MB— y una lista al principio que dice cuáles son. El proyecto ya lo lee. `disco.py` encuentra los bloques usados
leyendo la lista de archivos del propio disco, no buscando ceros, porque un disco de verdad va relleno de números al azar.

## Lo que no hace

- **No sobrevive a salir a Home.** En modo desarrollador la consola cierra la app, y al volver empieza de nuevo.
- **Lo rápido que va apenas se ha medido.** En la prueba que llegó por primera vez a la pantalla de título, solo dos fotogramas
  pasaron de 20 ms, los dos al arrancar. De ahí en adelante, lo comprobado es que se juega: una partida y el pueblo, con el mando.

## Cómo se ha comprobado

El 2026-12-27 se siguieron los pasos 2, 3, 5 y 6 de [INSTALL.es.md](INSTALL.es.md) desde una carpeta vacía, con las órdenes de esa
página y en una ventana que solo conocía Windows, Git, Python y Visual Studio:

- **Bajar, compilar, empaquetar y firmar, y preparar el disco.** Tardó algo menos de 3 minutos, en un PC de 24 hilos. Volver a
  ejecutar `preparar.ps1` no cambia nada.
- **El programa**, comparado archivo por archivo con el que se jugó en la consola. De sus 3.998 archivos, 3.925 salen idénticos, y
  en 70 lo único que cambia es la carpeta donde se compilaron. Los otros tres son la entrada, porque las cabeceras C++/WinRT de
  Microsoft eran de una versión anterior; `pc_settings.c`, porque entonces el antialiasing se apagó a mano, en `settings.ini`; y
  `pc_main.c`, que podía leer unos ajustes de un archivo para ir probando, y aquí los lleva fijos en los valores con los que se
  jugó.
- **SDL2 y las cuatro bibliotecas de Mesa** son, byte a byte, las de aquel paquete.
- **El disco sin el relleno.** Con el propio código del proyecto, los 10 archivos, el programa y el módulo que el juego saca del
  `.ciso` son idénticos a los que saca del disco entero.

**El paquete hecho ese día no se ha instalado en una consola.** El que se jugó allí, el 2026-09-17, se compiló del mismo commit, y
leía el disco entero, un `.iso`, de una carpeta llamada `rom`.
