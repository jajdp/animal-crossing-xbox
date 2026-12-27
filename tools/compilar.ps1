# Compila el juego para la consola: game\build-uwp\AnimalCrossing.exe
# Se puede repetir las veces que haga falta. Compila siempre todo: son muchos archivos, pero pequeños.
. (Join-Path $PSScriptRoot 'comun.ps1')
Confirm-Ruta "$arbol\pc\CMakeLists.txt" 'Falta el proyecto del juego: ejecuta preparar.ps1.'
Confirm-Ruta "$dep\x64\lib\SDL2.lib" 'Falta SDL2: ejecuta preparar.ps1.'
Confirm-Ruta "$mingw\bin\ninja.exe" 'Faltan GCC, CMake y ninja: ejecuta preparar.ps1.'
Confirm-Ruta "$llvm\bin\clang.exe" 'Falta clang: ejecuta preparar.ps1.'
$python = Find-Python

# --- cómo se compila para el PC --------------------------------------------------------------------------------------
# No llega a compilarse: basta con prepararlo para que ninja diga qué órdenes daría, y de ahí sale lo que hay que hacer. Por eso SDL2
# se le da por encontrada, con las cabeceras de la que va en la consola.
$gcc = $mingw -replace '\\', '/'
Invoke-Paso 'compilar-1-pc' {
    & "$mingw\bin\cmake.exe" -S "$arbol\pc" -B "$arbol\build-pc" -G Ninja "-DCMAKE_MAKE_PROGRAM=$gcc/bin/ninja.exe" `
        "-DCMAKE_C_COMPILER=$gcc/bin/gcc.exe" "-DCMAKE_CXX_COMPILER=$gcc/bin/g++.exe" -DCMAKE_DISABLE_FIND_PACKAGE_SDL2=ON `
        -DSDL2_FOUND=ON "-DSDL2_INCLUDE_DIRS=$($dep -replace '\\', '/')/x64/include/SDL2" -DSDL2_LIBRARIES=SDL2
}
Invoke-Paso 'compilar-2-ordenes' { & "$mingw\bin\ninja.exe" -C "$arbol\build-pc" -t commands }

# --- para la consola -------------------------------------------------------------------------------------------------
Import-VisualStudio
Invoke-Paso 'compilar-3-consola' {
    & $python -X utf8 (Join-Path $PSScriptRoot 'construir_uwp.py') --arbol $arbol --llvm $llvm --dep $dep `
        --ordenes (Join-Path $registros 'compilar-2-ordenes.log')
}
$exe = Join-Path $arbol 'build-uwp\AnimalCrossing.exe'
Confirm-Ruta $exe 'La compilación no ha dejado el programa.'
Write-Host ('listo: {0}  ({1:N1} MB)' -f $exe, ((Get-Item -LiteralPath $exe).Length / 1MB)) -ForegroundColor Green
