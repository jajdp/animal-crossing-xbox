# Building and installing it

*(Español: [INSTALL.es.md](INSTALL.es.md))*

From an empty folder to the game on the console. Steps 2, 3, 5 and 6 were followed that way, with the commands on this page,
before publishing it. On a 24-thread PC with a fast connection they take about 3 minutes. The package made that day has not been installed on a console:
[what was checked, and what was not](HOW-IT-WORKS.md#how-this-was-verified).

## 1. What the PC needs

| | |
|---|---|
| **Windows** | 10 or 11, 64-bit, and some 3 GB free on the drive you build on |
| **[Git](https://git-scm.com/downloads/win)** | Any recent version |
| **[Python](https://www.python.org/downloads/windows/)** | 3.8 or newer |
| **[Visual Studio 2022](https://visualstudio.microsoft.com/vs/older-downloads/)** | Community is enough, and free. In its installer: the **Desktop development with C++** workload, and under **Individual components**, **Universal Windows Platform tools** (`Microsoft.VisualStudio.ComponentGroup.UWP.Support`), which its search box finds by name |
| **Your own disc** | *Animal Crossing* for GameCube, the American version, as an `.iso` or `.gcm` file. If yours is in another format, step 6 says how to convert it |

If something is missing, the scripts stop at once and say what.

**Every command on this page goes in the same place:**

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From the folder made for this, `C:\acgc`.

## 2. Download everything

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. These lines make the folder, `C:\acgc`, and go into it.

```powershell
mkdir C:\acgc
cd C:\acgc
git clone https://github.com/jajdp/animal-crossing-xbox
powershell -ExecutionPolicy Bypass -File animal-crossing-xbox\tools\preparar.ps1
```

The folder can be another one, as long as its path is short and **has no spaces**.

`preparar.ps1` brings the game's project, the compilers and the libraries for the console, and applies our patch to the project.
Nothing of the game itself: that part is yours. It downloads some 500 MB, and with a fast connection it takes a minute or two.

**It worked if** it ends with a green line, `todo listo en C:\acgc`. If it is cut halfway, run it again: what is already there is
left alone.

## 3. Build the game

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From `C:\acgc` (type `cd C:\acgc` first).

```powershell
powershell -ExecutionPolicy Bypass -File animal-crossing-xbox\tools\compilar.ps1
```

About a minute and a half. It shows each part as it finishes, and it runs at low priority, so the PC stays usable.

**It worked if** the last line is `listo: C:\acgc\game\build-uwp\AnimalCrossing.exe`, some 10 MB.

## 4. The certificate

A console only installs signed packages, and the signature is yours. **Once and never again**, create a certificate:

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From any folder.

```powershell
New-SelfSignedCertificate -Type Custom -Subject 'CN=My Xbox packages' -FriendlyName 'My Xbox packages' `
    -KeyUsage DigitalSignature -CertStoreLocation 'Cert:\CurrentUser\My' -NotAfter (Get-Date).AddYears(5) `
    -TextExtension @('2.5.29.37={text}1.3.6.1.5.5.7.3.3', '2.5.29.19={text}')
```

It stays in your Windows user, and the console does not need a copy.

## 5. The package

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From `C:\acgc` (type `cd C:\acgc` first).

```powershell
powershell -ExecutionPolicy Bypass -File animal-crossing-xbox\tools\empaquetar.ps1 -Version 1.0.0.0
```

**It worked if** it ends with `listo: C:\acgc\paquetes\AnimalCrossing_1.0.0.0_x64.msix`, some 8 MB. Next to it, it leaves
`Microsoft.VCLibs.x64.14.00.appx`, Microsoft's C++ libraries, which the console asks for. If you already had certificates of your
own it stops and lists them: pick one with `-Certificado 'CN=My Xbox packages'`.

The package comes out with plain images: an A on a dark background. To use your own, see [ASSETS.md](ASSETS.md).

## 6. Your disc

The game is not in the package: it reads it from your disc. A disc takes 1.36 GB, but almost all of it is padding, and the console's
portal sometimes rejects files that big. This checks that yours is the right one and leaves it without the padding, at some 30 MB. Put
the path of **your** disc in the line:

> **Where to type this:** in **PowerShell** — press the **Windows** key, type `powershell` and press **Enter** — in a
> **normal** window, not “as administrator”. From `C:\acgc` (type `cd C:\acgc` first).

```powershell
powershell -ExecutionPolicy Bypass -File animal-crossing-xbox\tools\disco.ps1 -Disco 'D:\discs\Animal Crossing (USA).iso'
```

**It worked if** it ends with `listo: C:\acgc\paquetes\animal-crossing.ciso`. Yours is not touched.

If yours ends in `.rvz`, `.gcz` or `.wia`, convert it first with [Dolphin](https://dolphin-emu.org/download/): right click on the
game, **Convert File…**, format **ISO**, **Convert**.

## 7. Install it

The console has to be in **Developer Mode** ([how to turn it on](https://learn.microsoft.com/windows/uwp/xbox-apps/devkit-activation)),
**with a profile signed in**, and with its portal enabled: in **Dev Home**, on the **Home** tab, **Remote Access Settings**,
tick **Enable Xbox Device Portal** and set a user name and a password. Dev Home shows the address there.

1. On the PC, open that address in a browser: `https://`, the console's numbers and `:11443` at the end. The browser warns that
   the site is not trusted, because the certificate is the console's own: go on anyway, and type that user name and password.
2. On **Home**, under **My games & apps**, press **Add**.
3. Choose `C:\acgc\paquetes\AnimalCrossing_1.0.0.0_x64.msix` and press **Next**.
4. As a dependency, choose `C:\acgc\paquetes\Microsoft.VCLibs.x64.14.00.appx`, and press **Start**.

**It worked if** **Animal Crossing** shows up in that list.

## 8. Give it the disc

1. On the console, open **Animal Crossing** once. The screen stays black, because it has no disc yet: that first run is what creates
   its folder. Leave it with the **Xbox** button, which closes it.
2. In the portal, **File explorer** → **LocalAppData** → the folder that starts with `AnimalCrossing` → `LocalState`. Choose
   `C:\acgc\paquetes\animal-crossing.ciso` there and press **Upload**. ⚠ As it is, not inside a `.zip`: what the console unpacks by
   itself, the game cannot read.
3. Open it again.

**It worked if** the title screen shows up. The disc stays there: updating the game does not ask for it again.

## 9. Play

| GameCube | Xbox controller |
|---|---|
| A, B, X and Y | The same ones |
| Start | **Menu**, and also **View** |
| L and R | **LT** and **RT**, and also **LB** for L |
| Z | **RB** |
| Control stick, C stick and D-pad | Left stick, right stick and D-pad |

⚠ **Going out with the Xbox button closes the game**: that is what Developer Mode does. Save first, with the gyroid by your house:
what you had not saved is lost, and to the game it is the same as switching the GameCube off.

The port's settings are in `LocalState\settings.ini`, which the game creates the first time: the volume, the antialiasing, which
starts turned off, or `disable_resetti = 1`, to keep Mr. Resetti away. To change them: close the game, download that file with the
portal's **File explorer**, edit it, delete the one on the console and upload yours. The port also has a menu for this, but it only
opens with a keyboard, with **Esc**.

## 10. Update it, or remove it

**A new package**, with new images or because this recipe has changed: `git -C animal-crossing-xbox pull`, then steps 2 (only its
last line), 3 and 5 again, with the version one higher each time — the console refuses a different package with the same number, and
a lower one. Install it on top: the save, the settings and the disc stay.

**Remove it from the console**: in Dev Home, on the game, the **View** button and **Uninstall**. ⚠ It takes **your town** with it:
it is `LocalState\save\card_a\DobutsunomoriP_MURA.gci`, and the portal's **File explorer** lets you download it first.

**From the PC**: delete `C:\acgc`, and the certificate if you do not use it for anything else: in `certmgr.msc`, under
**Personal**, and the copy Windows leaves under **Intermediate Certification Authorities**.

## When it goes wrong

| What you see | What it is |
|---|---|
| `A Visual Studio 2022 le falta: …` | That component is not installed: add it with the Visual Studio Installer |
| `Falta Python 3.8 o más nuevo` | There is no Python, or it is an old one. A new Windows has a `python` that only opens the Store: that is not it |
| `preparar-1-juego` or `preparar-3-sdl2` fails | There is no connection, or it was cut. Run it again |
| `No se ha podido bajar la Mesa 25.2.6`, in yellow | With a connection, it means that GitHub no longer keeps that copy of Mesa, the one the game was played with. It goes on with 25.1.1, which has not been tried with this game |
| `ese disco está comprimido` | It has to be converted first (step 6) |
| `ese disco es …, revisión …` | It is another version of the game: only the American one works, `GAFE01`, revision 0 |
| The console rejects the package, or installs it and it is still the old one | The version did not go up: step 5 with a higher `-Version` |
| The game is installed, and opening it does nothing | Nobody is signed in on the console: it happens after every restart |
| Uploading the disc fails | The game has not been opened yet: its folder does not exist until then (step 8) |
| The screen stays black | The disc is not in `LocalState`, or it was uploaded inside a `.zip` (step 8) |

What the game says about itself is in `LocalState\salida.txt` and `LocalState\errores.txt`. When it finds the disc, the first one
says `[PC] Disc image: animal-crossing.ciso (CISO, GAFE01)`.
