# Las imágenes del paquete

*(English: [ASSETS.md](ASSETS.md))*

**Aquí no hay nada que tengas que hacer.** Las imágenes que falten se dibujan al empaquetar: un fondo oscuro con una **A**. Las que
hubo en la consola se hicieron con el arte del propio juego, que es de Nintendo, así que no están aquí
([`../NOTICE.es.md`](../NOTICE.es.md)).

## Poner las tuyas

1. Crea la carpeta `C:\acgc\animal-crossing-xbox\package\Assets` y copia en ella tus PNG, con los nombres de la tabla. Las que no
   pongas se dibujan.
2. Haz otra vez el paquete, el paso 5 de [INSTALL.es.md](INSTALL.es.md#5-el-paquete), con un `-Version` **más alto**: con el mismo,
   la consola se queda con las imágenes de antes.

| Archivo | Medida | Qué hace la consola con él |
|---|---|---|
| `Square150x150Logo.png` | 150×150 | **El mosaico que se ve** en Mis juegos y aplicaciones |
| `SplashScreen.png` | 620×300 | **La pantalla de carga** |
| `Square44x44Logo.png` | 44×44 | El icono pequeño, en las listas |
| `StoreLogo.png` | 50×50 | El logotipo del paquete |

Las dos primeras son las que importan. Lo que es fácil equivocar:

- **Las medidas exactas.** La consola no te las reescala: una medida rara sale recortada o con márgenes.
- **PNG, con transparencia de verdad donde la quieras.** El `BackgroundColor` del manifiesto es `transparent`: por donde tu imagen
  sea transparente se ve el panel de la consola.
- **Sin textos dentro del archivo.** Un PNG exportado por una herramienta de capturas puede llevar dentro una ruta o el nombre de
  una máquina, que es una cosa rara que entregar junto a una imagen.

Para volver a las sencillas, borra esa carpeta `Assets`. Git no mira lo que pongas en ella, así que actualizar este repositorio no
la toca.
