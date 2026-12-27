# Trae el proyecto del juego y lo que necesita para compilarse, en las versiones con las que está probado, y le aplica el parche.
# Se puede repetir: lo que ya está se queda como está. No baja nada de Nintendo.
. (Join-Path $PSScriptRoot 'comun.ps1')
if (-not (Get-Command git -EA SilentlyContinue)) { throw 'Falta Git: https://git-scm.com/downloads/win' }
$null = Find-Python                        # hace falta después: que lo diga ya, si no está
$env:GIT_TERMINAL_PROMPT = '0'             # si una dirección ya no existe, que falle en vez de pedir una contraseña
$descargas = Join-Path $raiz 'descargas'

# Un repositorio en un commit concreto, sin su historia y con sus finales de línea tal como los publica: el parche los necesita.
function Get-Arbol([string]$destino, [string]$url, [string]$commit) {
    & git init -q $destino
    & git -C $destino config core.autocrlf input
    & git -C $destino fetch -q --depth 1 $url $commit
    if ($LASTEXITCODE -eq 0) { & git -C $destino -c advice.detachedHead=false checkout -q FETCH_HEAD }
}

# Un archivo, comprobado por su SHA-256.
function Get-Archivo([string]$url, [string]$destino, [string]$huella) {
    if (-not (Test-Path -LiteralPath $destino)) {
        New-Item -ItemType Directory -Force (Split-Path -Parent $destino) | Out-Null
        & curl.exe --fail -sSL -o "$destino.parte" $url
        if ($LASTEXITCODE) { throw "No se ha podido bajar $url" }
        Move-Item -LiteralPath "$destino.parte" $destino -Force
    }
    $es = (Get-FileHash -LiteralPath $destino -Algorithm SHA256).Hash
    if ($es -ne $huella) { throw "$destino no es el archivo que se esperaba (SHA-256 $es): apártalo y repite." }
}

# Un .zip, descomprimido en su sitio. $dentro es la carpeta que trae por dentro.
function Get-Carpeta([string]$nombre, [string]$destino, [string]$url, [string]$huella, [string]$dentro) {
    if (Test-Path -LiteralPath $destino) { Write-Host "== $nombre ya estaba" -ForegroundColor Cyan; return }
    Write-Host "== $nombre" -ForegroundColor Cyan
    Get-Archivo $url "$descargas\$nombre.zip" $huella
    New-Item -ItemType Directory -Force "$descargas\$nombre" | Out-Null
    & "$env:SystemRoot\System32\tar.exe" -xf "$descargas\$nombre.zip" -C "$descargas\$nombre"
    if ($LASTEXITCODE) { throw "No se ha podido descomprimir $nombre.zip" }
    Move-Item -LiteralPath "$descargas\$nombre\$dentro" $destino
    Write-Host '   bien' -ForegroundColor Green
}

# --- el proyecto del juego -------------------------------------------------------------------------------------------
if (Test-Path -LiteralPath "$arbol\pc\CMakeLists.txt") { Write-Host '== el juego ya estaba' -ForegroundColor Cyan } else {
    Invoke-Paso 'preparar-1-juego' { Get-Arbol $arbol 'https://github.com/birabittoh/ACGC-PC-Port' '915fb86ba9a6c2144dabda9143d93af7a3f92be7' }
}
if (Select-String -LiteralPath "$arbol\pc\src\pc_main.c" -Pattern 'ACGC_UWP' -SimpleMatch -Quiet) {
    Write-Host '== el parche ya estaba puesto' -ForegroundColor Cyan
} else {
    Invoke-Paso 'preparar-2-parche' { & git -C $arbol apply --whitespace=nowarn (Join-Path $repo 'patches\01-xbox.patch') }
}

# --- las bibliotecas de la consola, ya compiladas --------------------------------------------------------------------
if (Test-Path -LiteralPath "$dep\x64\bin\SDL2.dll") { Write-Host '== SDL2 ya estaba' -ForegroundColor Cyan } else {
    Invoke-Paso 'preparar-3-sdl2' { Get-Arbol $dep 'https://github.com/worleydl/uwp-dep' '0ec87d2406b47743772e2787654275a6f6c0e284' }
}
# Mesa 25.2.6, la que se jugó. Está en un commit que ya no cuelga de ninguna rama, y GitHub lo sirve mientras lo conserve.
if (Test-Path -LiteralPath "$mesa\x64\bin\opengl32.dll") { Write-Host '== Mesa ya estaba' -ForegroundColor Cyan } else {
    try {
        Invoke-Paso 'preparar-4-mesa' { Get-Arbol $mesa 'https://github.com/XboxEmulationHub/uwp-dep' 'b794346c0ec3df6e6c785f9915cbc308bf1129a9' }
    } catch {
        Write-Warning ('No se ha podido bajar la Mesa 25.2.6, la que se jugó. Si hay conexión, es que GitHub ya no la conserva: el paquete ' +
            'llevará la 25.1.1 que viene con SDL2, y con esa no se ha probado este juego. Para intentarlo otra vez, repite este guion.')
    }
}

# --- con qué se compila ----------------------------------------------------------------------------------------------
Get-Carpeta 'winlibs' $mingw ('https://github.com/brechtsanders/winlibs_mingw/releases/download/16.2.0posix-23.1.3-14.0.0-ucrt-r3/' +
    'winlibs-x86_64-posix-seh-gcc-16.2.0-mingw-w64ucrt-14.0.0-r3.zip') '3C69305081E4A647144339A936244FCF7D3D9E558319E1AD7BE2CD2886D4B6A1' 'mingw64'
Get-Carpeta 'llvm-mingw' $llvm 'https://github.com/mstorsjo/llvm-mingw/releases/download/20260616/llvm-mingw-20260616-ucrt-x86_64.zip' `
    'B9B68A4D276E16FA25802AABA458E4638F64B3884C290AACCDC2D87083B6CA35' 'llvm-mingw-20260616-ucrt-x86_64'
Write-Host "todo listo en $raiz. La carpeta «descargas» ya no hace falta." -ForegroundColor Green
