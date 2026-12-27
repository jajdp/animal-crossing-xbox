# Arma y firma lo que se instala en la consola: paquetes\AnimalCrossing_<versión>_x64.msix
#   empaquetar.ps1 -Version 1.0.0.0
# La versión tiene que subir en cada paquete nuevo: la consola no cambia uno por otro que lleve la misma.
param(
    [Parameter(Mandatory)][ValidatePattern('^\d+\.\d+\.\d+\.\d+$')][string]$Version,
    # El certificado de firma: su asunto («CN=...») o su huella. Si solo tienes uno, no hace falta decirlo.
    [string]$Certificado
)
. (Join-Path $PSScriptRoot 'comun.ps1')
$exe = Join-Path $arbol 'build-uwp\AnimalCrossing.exe'
Confirm-Ruta $exe 'Falta el juego compilado: ejecuta antes compilar.ps1.'
# La Mesa con la que se jugó; y, si preparar.ps1 no la pudo bajar, la que viene con SDL2.
$opengl = if (Test-Path -LiteralPath "$mesa\x64\bin\opengl32.dll") { "$mesa\x64\bin" } else { "$dep\x64\bin" }
$python = Find-Python
Import-VisualStudio

# --- con qué se firma ------------------------------------------------------------------------------------------------
$mios = @(Get-ChildItem Cert:\CurrentUser\My -CodeSigningCert | Where-Object { $_.HasPrivateKey -and $_.NotAfter -gt (Get-Date) })
if ($Certificado) { $mios = @($mios | Where-Object { $_.Subject -eq $Certificado -or $_.Thumbprint -eq $Certificado }) }
if ($mios.Count -eq 0) { throw 'No hay ningún certificado con el que firmar. La guía de instalación dice cómo se crea uno.' }
if ($mios.Count -gt 1) {
    $mios | ForEach-Object { Write-Host "   $($_.Subject)   $($_.Thumbprint)" }
    throw 'Hay varios certificados de firma: elige uno con -Certificado «CN=...» o con su huella.'
}
$cert = $mios[0]

# --- el montaje ------------------------------------------------------------------------------------------------------
$plantilla = Join-Path $repo 'package'
[xml]$x = Get-Content -LiteralPath "$plantilla\Package.appxmanifest" -Raw -Encoding utf8
$x.Package.Identity.Version = $Version
$x.Package.Identity.Publisher = $cert.Subject
$nombre = "$($x.Package.Identity.Name)_${Version}_x64"
$montaje = Join-Path $paquetes "montaje\$nombre"
New-Item -ItemType Directory -Force "$montaje\Assets", "$montaje\shaders" | Out-Null
$x.Save("$montaje\AppxManifest.xml")
if (Test-Path -LiteralPath "$plantilla\Assets") { Copy-Item -Path "$plantilla\Assets\*.png" -Destination "$montaje\Assets" -Force }
Invoke-Paso 'empaquetar-1-imagenes' { & $python -X utf8 (Join-Path $PSScriptRoot 'mosaicos.py') "$montaje\Assets" }
Copy-Item -LiteralPath $exe, "$dep\x64\bin\SDL2.dll" -Destination $montaje -Force
foreach ($dll in 'opengl32.dll', 'libgallium_wgl.dll', 'z-1.dll', 'dxil.dll') { Copy-Item -LiteralPath "$opengl\$dll" -Destination $montaje -Force }
Copy-Item -LiteralPath "$arbol\pc\shaders\default.vert", "$arbol\pc\shaders\default.frag" -Destination "$montaje\shaders" -Force

# --- empaquetar y firmar ---------------------------------------------------------------------------------------------
$msix = Join-Path $paquetes "$nombre.msix"
Invoke-Paso 'empaquetar-2-paquete' { & makeappx pack /o /d $montaje /p $msix }
Invoke-Paso 'empaquetar-3-firma' { & signtool sign /fd SHA256 /sha1 $cert.Thumbprint $msix }
# Las bibliotecas de C++ de Microsoft, que el paquete pide aparte: vienen con Visual Studio.
$vclibs = Join-Path $env:ExtensionSdkDir 'Microsoft.VCLibs\14.0\Appx\Retail\x64\Microsoft.VCLibs.x64.14.00.appx'
Confirm-Ruta $vclibs 'Es la biblioteca que el paquete necesita, y tendría que venir con Visual Studio.'
Copy-Item -LiteralPath $vclibs -Destination $paquetes -Force
Write-Host ('listo: {0}  ({1:N1} MB), firmado por {2}' -f $msix, ((Get-Item -LiteralPath $msix).Length / 1MB), $cert.Subject) -ForegroundColor Green
Write-Host "       con lo que necesita al lado: $(Split-Path -Leaf $vclibs)" -ForegroundColor Green
