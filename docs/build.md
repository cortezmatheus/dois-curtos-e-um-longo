# Building the film

[Watch](https://cortezmatheus.github.io/dois-curtos-e-um-longo/) · [Home](../README.md) · [Shot timings](production.md)

## Pick a starting point

The quickest way to work on the animation is to open one [packed Blender shot](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/tag/v1.0.0). Press Space to play the camera view. Use the timeline markers to find the main poses. Open *Fotograma* to see the reference render. To change a cut, unzip [edit.zip](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/edit.zip) and open `Montagem.blend` with `Planos/` beside it.

You can also run `python download.py 05 edit` from a checkout. It needs Python 3.11 or newer, checks each SHA-256 digest and preserves existing files that differ. The downloads are independent of the scene generator. If you change a shot, export a new clip at 24 fps and replace its strip in your own copy of the edit.

## Build from source

The production system ran Blender 5.2.0 LTS, CPython 3.14, NumPy 2.5.2, OpenCV 5.0.0.93 and FFmpeg 8.1.2 on Windows. The ordinary Python interpreter generates textures, builds the sound and manages render jobs. Blender has its own interpreter for the scene scripts. Install dependencies only in your external Python environment.

```sh
python -m venv .venv
```

Activate that environment with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS and Linux. Install `requirements.txt` for a compatible environment or `requirements-production.txt` to match the production package versions. The pinned versions require a compatible Python build.

```sh
python -m pip install -r requirements.txt
python recriar.py --list
python recriar.py 05 --preview
```

The launcher searches `BLENDER`, your PATH and the common Windows and macOS locations. A custom path can be supplied directly.

```powershell
python recriar.py 05 --preview --blender "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
```

Run the generator in a clean checkout. These scripts use the Blender 5.2 API. Portability to other versions and operating systems has not been verified. The included player uses relative paths. Open `docs/index.html` directly for local playback or serve `docs/` over HTTP for caption support.

## What happens during a build

1. `work/maps.py` draws the underwater light field and the channels of Lume’s bell. `work/farol/modelo.py` builds the shared Blender scene.
2. `recriar.py` opens the base scene in a new Blender process for each shot. Look up the resulting file in [projetos.json](../work/curta/projetos.json). Shot 05 goes through a second lighting pass.
3. `--preview` renders an eight-sample 896 × 504 still. `--audio` creates the music and effects separately from the images. The score and Foley passes share [synthesis.py](../work/synthesis.py) and start from a fixed noise seed.
4. `--film` runs the [render queue](../work/curta/lote.py), validates the 16-bit PNG sequence, embeds per-shot sound and reference images into the editable scenes, and exports each clip with FFmpeg.
5. [montagem.py](../work/curta/montagem.py) assembles the 1080p master from the PNGs. [edicao.py](../work/curta/edicao.py) also builds a Blender video editing timeline with the 13 clips and the complete WAV.

## Render settings and recovery

```sh
python recriar.py --film --threads 4
```

Use `--device cuda` instead of relying on the default CPU path if Cycles detects an NVIDIA CUDA device. GPU rendering still uses the CPU for orchestration, compositing, denoising and encoding. The original production switched devices between batches. Small differences in noise and color are possible across builds, devices and drivers.

A full render needs space for 1,008 PNGs, scene files, intermediates and the final edit. Keep at least 20 GB free. The launcher keeps completed scenes and checks PNG dimensions and chunk checksums before skipping a frame. A restart resumes those checkpoints. A partial image is written under a separate name until Cycles finishes it.

**A cache hit does not check whether you edited the source.** Keep work in progress in a separate folder. To rebuild after changing a script, create a fresh checkout and bring over your source edits. Save manual Blender edits under a new name before running another build.

| Output | Path |
| --- | --- |
| Rendered frames for shot 05 | `work/curta/t05/0001.png` through `0096.png` |
| Music and sound effects | `work/curta/som-42.wav` |
| Finished 1080p H.264 film | `outputs/Filme/Dois-Curtos-e-Um-Longo.mp4` |
| Packed scenes | `outputs/Filme/Blender/` |
| Edit and clips | `outputs/Filme/Montagem.blend` and `outputs/Filme/Planos/` |
| Reference stills | `outputs/Filme/Fotogramas/` |

To produce the small web encode after the full render, run `python work/curta/montagem.py leve`. The 720p file is encoded directly from the source frames.

## Before distributing your own render

Blender can store absolute file paths in saved projects, packed images and frame metadata. Review your own copies for personal paths before sharing. The official release contains cleaned copies with relative media paths. The editable data files are licensed under CC BY 4.0, and the generator is GPL-3.0-only.
