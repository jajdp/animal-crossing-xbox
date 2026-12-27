# Compilarlo e instalarlo

*(English: [INSTALL.md](INSTALL.md))*

De una carpeta vacía al juego en la consola. Los pasos 2, 3, 5 y 6 se siguieron así, con las órdenes de esta página, antes de
publicarla. En un PC de 24 hilos con una conexión rápida tardan unos 3 minutos. El paquete hecho ese día no se ha instalado en una
consola: [lo que se comprobó, y lo que no](HOW-IT-WORKS.es.md#cómo-se-ha-comprobado).

## 1. Lo que necesita el PC

| | |
|---|---|
| **Windows** | 10 u 11, de 64 bits, y unos 3 GB libres en la unidad donde se compila |
| **[Git](https://git-scm.com/downloads/win)** | Cualquier versión reciente |
| **[Python](https://www.python.org/downloads/windows/)** | 3.8 o más nuevo |
| **[Visual Studio 2022](https://visualstudio.microsoft.com/vs/older-downloads/)** | Basta el Community, que es gratis. En su instalador: la carga de trabajo **Desarrollo para el escritorio con C++** (*Desktop development with C++*) y, en **Componentes individuales**, **Universal Windows Platform tools** (`Microsoft.VisualStudio.ComponentGroup.UWP.Support`), que su buscador encuentra por el nombre |
| **Tu propio disco** | *Animal Crossing* de GameCube, la versión americana, como archivo `.iso` o `.gcm`. Si el tuyo está en otro formato, el paso 6 dice cómo convertirlo |

Si falta algo, los guiones se paran enseguida y dicen qué.

**Todas las órdenes de esta página van en el mismo sitio:**

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde la carpeta que se crea para esto, `C:\acgc`.

## 2. Bajarlo todo

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Estas líneas crean la carpeta, `C:\acgc`, y entran en ella.

```powershell
mkdir C:\acgc
cd C:\acgc
git clone https://github.com/jajdp/animal-crossing-xbox
powershell -ExecutionPolicy Bypass -File animal-crossing-xbox\tools\preparar.ps1
```

La carpeta puede ser otra, siempre que su ruta sea corta y **no lleve espacios**.

`preparar.ps1` trae el proyecto del juego, los compiladores y las bibliotecas de la consola, y le aplica nuestro parche al proyecto.
Nada del juego en sí: esa parte es tuya. Baja unos 500 MB, y con una conexión rápida tarda uno o dos minutos.

**Ha ido bien si** termina con una línea verde, `todo listo en C:\acgc`. Si se corta a medias, vuelve a ejecutarlo: lo que ya está
se queda como está.

## 3. Compilar el juego

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde `C:\acgc` (escribe antes `cd C:\acgc`).

```powershell
powershell -ExecutionPolicy Bypass -File animal-crossing-xbox\tools\compilar.ps1
```

Un minuto y medio, más o menos. Enseña cada parte según termina, y va con prioridad baja, así que el PC se puede seguir usando.

**Ha ido bien si** la última línea es `listo: C:\acgc\game\build-uwp\AnimalCrossing.exe`, de unos 10 MB.

## 4. El certificado

Una consola solo instala paquetes firmados, y la firma es tuya. **Una vez y nunca más**, crea un certificado:

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde cualquier carpeta.

```powershell
New-SelfSignedCertificate -Type Custom -Subject 'CN=My Xbox packages' -FriendlyName 'My Xbox packages' `
    -KeyUsage DigitalSignature -CertStoreLocation 'Cert:\CurrentUser\My' -NotAfter (Get-Date).AddYears(5) `
    -TextExtension @('2.5.29.37={text}1.3.6.1.5.5.7.3.3', '2.5.29.19={text}')
```

Se queda en tu usuario de Windows, y la consola no necesita una copia.

## 5. El paquete

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde `C:\acgc` (escribe antes `cd C:\acgc`).

```powershell
powershell -ExecutionPolicy Bypass -File animal-crossing-xbox\tools\empaquetar.ps1 -Version 1.0.0.0
```

**Ha ido bien si** termina con `listo: C:\acgc\paquetes\AnimalCrossing_1.0.0.0_x64.msix`, de unos 8 MB. Al lado deja
`Microsoft.VCLibs.x64.14.00.appx`, las bibliotecas de C++ de Microsoft, que la consola pide. Si ya tenías otros certificados tuyos,
se para y los enumera: elige uno con `-Certificado 'CN=My Xbox packages'`.

El paquete sale con unas imágenes sencillas: una A sobre un fondo oscuro. Para poner las tuyas, mira [ASSETS.es.md](ASSETS.es.md).

## 6. Tu disco

El juego no va en el paquete: lo lee de tu disco. Un disco ocupa 1,36 GB, pero casi todo es relleno, y el portal de la consola rechaza
a veces archivos tan grandes. Esto comprueba que el tuyo es el que hace falta y lo deja sin el relleno, en unos 30 MB. Pon en la línea la
ruta de **tu** disco:

> **Dónde se escribe:** en **PowerShell** —pulsa la tecla **Windows**, escribe `powershell` y pulsa **Enter**—, en una
> ventana **normal**, no «como administrador». Desde `C:\acgc` (escribe antes `cd C:\acgc`).

```powershell
powershell -ExecutionPolicy Bypass -File animal-crossing-xbox\tools\disco.ps1 -Disco 'D:\discs\Animal Crossing (USA).iso'
```

**Ha ido bien si** termina con `listo: C:\acgc\paquetes\animal-crossing.ciso`. El tuyo no se toca.

Si el tuyo acaba en `.rvz`, `.gcz` o `.wia`, conviértelo antes con [Dolphin](https://dolphin-emu.org/download/): botón derecho sobre
el juego, **Convertir archivo…** (*Convert File…*), formato **ISO**, **Convertir**.

## 7. Instalarlo

La consola tiene que estar en **modo desarrollador** ([cómo se activa](https://learn.microsoft.com/es-es/windows/uwp/xbox-apps/devkit-activation)),
**con un perfil iniciado** y con su portal encendido: en **Dev Home**, pestaña **Home**, **Remote Access Settings**, marca
**Enable Xbox Device Portal** y pon un usuario y una contraseña. La dirección la enseña ahí el propio Dev Home.

1. En el PC, abre esa dirección en un navegador: `https://`, los números de la consola y `:11443` al final. El navegador avisa de
   que el sitio no es de confianza, porque el certificado es de la propia consola: sigue adelante y escribe ese usuario y esa
   contraseña.
2. En **Home**, dentro de **My games & apps**, pulsa **Add**.
3. Elige `C:\acgc\paquetes\AnimalCrossing_1.0.0.0_x64.msix` y pulsa **Next**.
4. Como dependencia, elige `C:\acgc\paquetes\Microsoft.VCLibs.x64.14.00.appx`, y pulsa **Start**.

**Ha ido bien si** **Animal Crossing** aparece en esa lista.

## 8. Darle el disco

1. En la consola, abre **Animal Crossing** una vez. La pantalla se queda en negro, porque todavía no tiene disco: esa primera vez es la
   que crea su carpeta. Sal con el botón **Xbox**, que lo cierra.
2. En el portal, **File explorer** → **LocalAppData** → la carpeta que empieza por `AnimalCrossing` → `LocalState`. Elige ahí
   `C:\acgc\paquetes\animal-crossing.ciso` y pulsa **Upload**. ⚠ Tal cual, no dentro de un `.zip`: lo que descomprime la propia
   consola, el juego no lo puede leer.
3. Ábrelo otra vez.

**Ha ido bien si** sale la pantalla de título. El disco se queda allí: al actualizar el juego no hay que volver a subirlo.

## 9. Jugar

| GameCube | Mando de Xbox |
|---|---|
| A, B, X e Y | Los mismos |
| Start | **Menú**, y también **Ver** |
| L y R | **LT** y **RT**, y también **LB** para la L |
| Z | **RB** |
| Palanca de control, palanca C y cruceta | Palanca izquierda, palanca derecha y cruceta |

⚠ **Salir con el botón Xbox cierra el juego**: es lo que hace el modo desarrollador. Guarda antes, con el giroide que hay junto a tu
casa: lo que no hubieras guardado se pierde, y para el juego es lo mismo que apagar la GameCube.

Los ajustes del port están en `LocalState\settings.ini`, que el juego crea la primera vez: el volumen, el antialiasing, que empieza
apagado, o `disable_resetti = 1`, para que no aparezca el señor Resetti. Para cambiarlos: cierra el juego, baja ese archivo con el **File
explorer** del portal, edítalo, borra el de la consola y sube el tuyo. El port tiene también un menú para esto, pero solo se abre con un
teclado, con **Esc**.

## 10. Actualizarlo o quitarlo

**Un paquete nuevo**, con otras imágenes o porque esta receta ha cambiado: `git -C animal-crossing-xbox pull`, y después otra vez los
pasos 2 (solo su última línea), 3 y 5, subiendo la versión cada vez: la consola no admite un paquete distinto con el mismo número,
ni uno más bajo. Se instala encima: la partida, los ajustes y el disco se quedan.

**Quitarlo de la consola**: en Dev Home, sobre el juego, el botón **Ver** y **Uninstall**. ⚠ Se lleva **tu pueblo**: es
`LocalState\save\card_a\DobutsunomoriP_MURA.gci`, y el **File explorer** del portal deja bajarlo antes.

**Del PC**: borra `C:\acgc`, y el certificado si no lo usas para nada más: en `certmgr.msc`, dentro de **Personal**, y la copia que
Windows deja en **Entidades de certificación intermedias**.

## Cuando algo sale mal

| Lo que ves | Lo que es |
|---|---|
| `A Visual Studio 2022 le falta: …` | Ese componente no está instalado: añádelo con el instalador de Visual Studio |
| `Falta Python 3.8 o más nuevo` | No hay Python, o es viejo. Un Windows nuevo trae un `python` que solo abre la Tienda: ese no vale |
| Falla `preparar-1-juego` o `preparar-3-sdl2` | No hay conexión, o se ha cortado. Vuelve a ejecutarlo |
| `No se ha podido bajar la Mesa 25.2.6`, en amarillo | Si hay conexión, es que GitHub ya no conserva esa copia de Mesa, la que llevaba el juego cuando se jugó. Sigue adelante con la 25.1.1, que no se ha probado con este juego |
| `ese disco está comprimido` | Hay que convertirlo antes (paso 6) |
| `ese disco es …, revisión …` | Es otra versión del juego: solo sirve la americana, `GAFE01`, revisión 0 |
| La consola rechaza el paquete, o lo instala y sigue siendo el de antes | La versión no ha subido: el paso 5 con un `-Version` más alto |
| El juego está instalado, y al abrirlo no hace nada | No hay ningún perfil iniciado en la consola: pasa después de cada reinicio |
| Falla la subida del disco | El juego no se ha abierto todavía: hasta entonces no existe su carpeta (paso 8) |
| La pantalla se queda en negro | El disco no está en `LocalState`, o se subió dentro de un `.zip` (paso 8) |

Lo que el juego cuenta de sí mismo está en `LocalState\salida.txt` y `LocalState\errores.txt`. Cuando encuentra el disco, el primero
dice `[PC] Disc image: animal-crossing.ciso (CISO, GAFE01)`.
