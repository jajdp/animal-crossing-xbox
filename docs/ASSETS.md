# The package's images

*(Español: [ASSETS.es.md](ASSETS.es.md))*

**There is nothing you have to do here.** The images that are missing are drawn while packaging: a dark background with an **A**.
The ones that were on the console were made from the game's own art, which belongs to Nintendo, so they are not here
([`../NOTICE.md`](../NOTICE.md)).

## Putting your own

1. Create the folder `C:\acgc\animal-crossing-xbox\package\Assets` and copy your PNG files into it, with the names in the table. The
   ones you do not put are drawn.
2. Make the package again, step 5 of [INSTALL.md](INSTALL.md#5-the-package), with a **higher** `-Version`: with the same one, the
   console keeps the old images.

| File | Size | What the console does with it |
|---|---|---|
| `Square150x150Logo.png` | 150×150 | **The tile you see** in My games & apps |
| `SplashScreen.png` | 620×300 | **The loading screen** |
| `Square44x44Logo.png` | 44×44 | The small icon, in lists |
| `StoreLogo.png` | 50×50 | The package's logo |

The first two are the ones that matter. Things that are easy to get wrong:

- **Exact sizes.** The console does not rescale them for you; an odd size shows up cropped or padded.
- **PNG, with real transparency where you want it.** `BackgroundColor` in the manifest is `transparent`: the dashboard shows through
  whatever is transparent in your image.
- **No text inside the file.** A PNG exported by a screenshot tool can carry a path or a machine name, which is a strange thing to
  hand over along with an image.

To go back to the plain ones, delete that `Assets` folder. Git ignores what you put in it, so updating this repository does not
touch it.
