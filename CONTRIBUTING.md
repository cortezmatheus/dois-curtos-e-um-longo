# Contributing to Two Short, One Long

Start with a [single shot](docs/build.md) or the [web player](docs/index.html). A small, reproducible change is useful even if you cannot render the full film.

## A first contribution

- Improve a caption or the Portuguese and English notes. The sound cues are in [docs/media](docs/media) and the notes are in [docs/shots.js](docs/shots.js).
- Try a different interpretation of a gesture, such as the timing of Bento’s fingers in [shot 05](work/curta/toque.py). Include a still or a short comparison and explain the intent.
- Report a build issue with your OS, Blender and Python versions, the command you ran and the first relevant error. Remove personal paths from logs and screenshots.

## Check a change

Run the checks in a clean checkout with the dependencies from [requirements.txt](requirements.txt) installed.

```sh
python -m unittest discover -s tests -v
python recriar.py --list
```

For scene changes, generate a preview of the affected shot. In a new directory, `python recriar.py 05 --preview` renders the first contact. For sound changes, run `python recriar.py --audio` and listen around the cut. For player changes, open the site at both desktop and mobile widths, switch language, jump to a shot and try the frame controls.

## Pull requests

Give the shot ID, the change, and what you verified. Keep generated Blender files, build outputs, render caches and personal logs out of Git. The existing screening copy and thumbnails are intentional. Large project files belong in a release.

Contribute only work you can share under the project’s licenses. Source code uses [GPL-3.0-only](LICENSE). Artwork, scene data, sound, film and documentation use [CC BY 4.0](LICENSE-ART.txt). Document external sources or generation tools for any new artwork. Discussion in English or Portuguese is welcome.
