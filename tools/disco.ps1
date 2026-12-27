# Comprueba tu disco y lo deja listo para subirlo a la consola: paquetes\animal-crossing.ciso
#   disco.ps1 -Disco 'D:\discos\Animal Crossing (USA).iso'
# Es el mismo disco sin el relleno. El tuyo no se toca.
param([Parameter(Mandatory)][string]$Disco)
. (Join-Path $PSScriptRoot 'comun.ps1')
Confirm-Ruta $Disco 'Es la ruta que has puesto en -Disco.'
$python = Find-Python
$ciso = Join-Path $paquetes 'animal-crossing.ciso'
New-Item -ItemType Directory -Force $paquetes | Out-Null
Invoke-Paso 'disco' { & $python -X utf8 (Join-Path $PSScriptRoot 'disco.py') $Disco $ciso }
Write-Host ('listo: {0}  ({1:N1} MB)' -f $ciso, ((Get-Item -LiteralPath $ciso).Length / 1MB)) -ForegroundColor Green
