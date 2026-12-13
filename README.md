<div align="center">

# Two Short, One Long

*Dois Curtos e Um Longo* · [Ler em português](README.pt-BR.md)

**[Watch the film](https://cortezmatheus.github.io/dois-curtos-e-um-longo/)** &nbsp; · &nbsp; [Download 1080p](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/two-short-one-long-1080p.mp4) &nbsp; · &nbsp; [Get the 13 Blender files](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/tag/v1.0.0) &nbsp; · &nbsp; [Production notes](docs/production.md)

[![A tiny jellyfish touches a brass robot’s visor with a thread of light. Watch Two Short, One Long.](docs/stills/05-wide.jpg)](https://cortezmatheus.github.io/dois-curtos-e-um-longo/)

**42 seconds &nbsp; · &nbsp; 1,008 frames &nbsp; · &nbsp; 24 fps &nbsp; · &nbsp; Blender 5.2 LTS**

</div>

Bento is running out of power on the ocean floor. He taps his lamp twice, then holds the switch down. Six seconds later, something in the dark taps back.

I asked Codex to open Blender and make an animation. We worked through the storyboards, reviewed the motion and changed the way the water reflected on Bento’s helmet. This is the resulting film, with the Python that builds the characters, animates the shots and synthesizes the soundtrack.

## Try the moment above

**In Blender** · Download [05-first-contact.blend](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/05-first-contact.blend) (110 MB). Open it in Blender 5.2 LTS. Go to frame **40**. Switch between *Cena 3D* and *Fotograma* to see the editable scene and the finished render. The textures, sound and animation are packed in the file.

**From Python** · With Blender 5.2 LTS and Python 3.11+ installed, run these commands in a fresh virtual environment.

```sh
git clone https://github.com/cortezmatheus/dois-curtos-e-um-longo.git
cd dois-curtos-e-um-longo
python -m pip install -r requirements.txt
python recriar.py 05 --preview
```

Open `work/curta/toqueV3.blend` or the quick render at `work/curta/prova05/0040.png`. The preview uses eight samples at 896 × 504. Set `BLENDER` or pass `--blender` if the executable lives outside the default locations.

## Find a piece to change

| What you see or hear | Where to start |
| --- | --- |
| The three-note call and its answer | [Score](work/farol_som.py) · [Instruments](work/synthesis.py) · [Mechanical sounds](work/curta/som.py) |
| A hand that hesitates before it opens | [Arm and fingers](work/curta/mecanica.py) · [Contact timing](work/curta/toque.py) |
| Light moving across the rivets | [Gasket and visor](work/curta/lente.py) · [Metal lighting](work/curta/refino.py) |
| Lume and the school of jellyfish | [Anatomy](work/anatomy.py) · [School](work/curta/colonia.py) · [The reply](work/curta/resposta.py) |
| The final cut | [Shot lengths](work/curta/monta.py) · [FFmpeg assembly](work/curta/montagem.py) · [Blender timeline](work/curta/edicao.py) |

[![Bento on patrol in a kelp forest](docs/stills/01.jpg)](https://cortezmatheus.github.io/dois-curtos-e-um-longo/#shots)

## Run the pipeline

| Command | Result |
| --- | --- |
| `python recriar.py --list` | All shot IDs, output names and preview frames |
| `python recriar.py --audio` | 42 seconds of stereo sound at `work/curta/som-42.wav` |
| `python recriar.py 02b 05 11` | Three editable scenes without rendering a frame |
| `python recriar.py --all` | All 13 Blender scenes |
| `python recriar.py --film --threads 4` | 1080p film, packed scenes, clips, stills and an editable cut |
| `python download.py 05 music` | Verified downloads of the finished shot and soundtrack |
| `python download.py --all` | All release materials, about 2.33 GB |

The full render requires FFmpeg with libx264 and AAC, plus FFprobe. Allow **at least 20 GB of free space** and several hours. Cycles defaults to CPU. Add `--device cuda` to use an NVIDIA CUDA device. Re-running resumes valid frames and reuses scenes. **Use a fresh checkout when changing animation or materials** to avoid reusing older work. See the [build guide](docs/build.md) for details.

## How long did it take?

The first production folder and the final master are **19 hours 55 minutes** apart, including reviews, tests and interruptions. Summing the Blender `RenderTime` metadata from the 1,008 final frames gives **15 hours 32 minutes**. A Ryzen 7 5800X and a GTX 1650 rendered different parts of the film. [See the shot breakdown](docs/production.md).

## Credits and reuse

A film by [@cortezmatheus](https://github.com/cortezmatheus), made with OpenAI Codex. The [storyboard package](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/storyboard.zip) includes AI-generated reference images, prompts and an early animatic. The final film uses 3D scenes rendered locally in Cycles. Python generates the music and effects from oscillators, noise and filters.

- **Source code** · [GNU GPL 3.0 only](LICENSE)
- **Film, sound, artwork, scene data and documentation** · [CC BY 4.0](LICENSE-ART.txt)

For remixes, credit **Two Short, One Long by @cortezmatheus**, link to [this repository](https://github.com/cortezmatheus/dois-curtos-e-um-longo) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and describe your changes.

[Contributing](CONTRIBUTING.md) · [Checksums](SHA256SUMS) · [Português](README.pt-BR.md)
