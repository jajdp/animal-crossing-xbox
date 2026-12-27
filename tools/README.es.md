# tools/

*(English: [README.md](README.md))*

Se ejecutan en este orden, como dice [`../docs/INSTALL.es.md`](../docs/INSTALL.es.md):

| | |
|---|---|
| `preparar.ps1` | Baja el proyecto del juego y aquello con lo que se compila, y aplica el parche |
| `compilar.ps1` | Compila el juego. Lo compila siempre todo, en un minuto o poco más |
| `empaquetar.ps1 -Version 1.0.0.0` | Lo empaqueta y lo firma con tu certificado |
| `disco.ps1 -Disco <tu disco>` | Comprueba tu disco y lo deja listo para subirlo. Basta con una vez |

Estos son los que usan ellos, y no se ejecutan solos:

| | |
|---|---|
| `comun.ps1` | Lo que comparten los otros cuatro |
| `construir_uwp.py` | Compila el juego para la consola, leyendo en el propio proyecto cómo se compila |
| `mosaicos.py` | Dibuja las imágenes que falten en el paquete |
| `disco.py` | Le quita el relleno al disco |

No hay ninguna ruta que editar: todo va en la carpeta que contiene a este repositorio. Cada paso deja todo lo que dice en
`registros\`, al lado.

`-Version` tiene que subir en cada paquete. La consola no cambia un paquete instalado por otro que lleve la misma versión, y el
fallo parece que la compilación nueva está rota.
