# Three notes in the dark

[Watch the film](https://cortezmatheus.github.io/dois-curtos-e-um-longo/) · [Source](../README.md) · [Build guide](build.md)

Bento has a lamp and a switch. Lume can answer him, but she has neither. The rhythm had to carry the conversation across two very different bodies. At five seconds Bento plays two short notes and holds the third. At eleven seconds Lume answers an octave higher. They share a language before they touch.

| A composition study | The render at shot 05, frame 40 |
| --- | --- |
| ![An early image of a jellyfish touching a diving helmet](boards/04.jpg) | ![The final 3D scene with a hand opening beneath Lume](stills/05-wide.jpg) |

## From twelve boards to thirteen shots

The first animatic used twelve AI-generated composition studies. We split one beat into two shots so Bento had time to listen. The new shot kept the number **02b**. The hide-and-seek beat also moved ahead of first contact. The [production notebook](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/storyboard.zip) keeps the original order, prompts, 3D lighting test and animatic.

The final frames come from Blender geometry, lighting and cameras. [Lume’s bell](../work/anatomy.py) contracts along a radial mesh. [The hand rig](../work/curta/mecanica.py) solves the elbow from the shoulder, wrist and bend direction. The fingers follow the movement with small delays. The rendered shots use keyframes and shape keys that remain editable in Blender.

## The problem with the helmet

Moving water highlights read as unstable shadows on Bento’s helmet, rivets and hand. The most useful review note was that the rest of the frame already worked. That let us keep the environment, fit a dark gasket below the visor, and light the metal separately. The [bronze pass](../work/curta/refino.py) links a light to a collection of metal parts and moves the blue reflection with Lume. The [visor pass](../work/curta/lente.py) trims geometry hidden under the rim.

## A score made of numbers

The [score](../work/farol_som.py) plays the call at 5, 11, 26 and 39 seconds. The [instruments](../work/synthesis.py) combine partials, pitch envelopes and filtered noise. A separate [effects pass](../work/curta/som.py) times clicks, servos and the water to the animated gestures. The two passes share a 48 kHz stereo clock. At 24 fps each picture frame spans exactly 2,000 audio samples per channel.

## Render ledger

The preproduction folder was created on **12 December 2026 at 11:59**. The final master was written on **13 December at 07:54**, São Paulo time. That gives about **19 h 55 min** including reviews, revisions, rendering, interruptions and encoding. Earlier animation experiments and the later open-source packaging are outside that interval.

The following values sum the `RenderTime` field from each final Blender PNG, rounded only for display. They exclude previews, discarded attempts and time spent between renders. Cycles ran on a Ryzen 7 5800X and a GTX 1650 in different batches. These are measurements for this production. Your own build can differ.

| Shot | Start | Frames | Render time | Project |
| --- | ---: | ---: | ---: | --- |
| [01 · The patrol](../work/curta/ronda.py) | 0 s | 96 | 2:03:35 | [Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/01-the-patrol.blend) |
| [02 · Loose contact](../work/curta/sinal.py) | 4 s | 90 | 2:06:49 | [Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/02-loose-contact.blend) |
| [02b · Listening](../work/curta/escuta.py) | 7.75 s | 54 | 0:46:53 | [Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/02b-listening.blend) |
| [03 · The blue echo](../work/curta/eco.py) | 10 s | 84 | 0:59:57 | [Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/03-the-blue-echo.blend) |
| [04 · Hide and seek](../work/curta/brinca.py) | 13.5 s | 60 | 0:33:11 | [Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/04-hide-and-seek.blend) |
| [05 · First contact](../work/curta/toque.py) | 16 s | 96 | 1:42:13 | [Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/05-first-contact.blend) |
| [06 · Up above](../work/curta/distancia.py) | 20 s | 60 | 1:04:11 | [Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/06-up-above.blend) |
| [07 · A thread of light](../work/curta/sopro.py) | 22.5 s | 36 | 0:27:05 | [Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/07-a-thread-of-light.blend) |
| [08 · The last charge](../work/curta/reserva.py) | 24 s | 36 | 1:01:10 | [Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/08-the-last-charge.blend) |
| [09 · The choice](../work/curta/decisao.py) | 25.5 s | 84 | 1:34:39 | [Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/09-the-choice.blend) |
| [10 · In the dark](../work/curta/ruptura.py) | 29 s | 96 | 0:54:15 | [Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/10-in-the-dark.blend) |
| [11 · The reply](../work/curta/resposta.py) | 33 s | 120 | 1:27:00 | [Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/11-the-reply.blend) |
| [12 · A new beacon](../work/curta/abraco.py) | 38 s | 96 | 0:51:09 | [Blender](https://github.com/cortezmatheus/dois-curtos-e-um-longo/releases/download/v1.0.0/12-a-new-beacon.blend) |
| **Total** | | **1,008** | **15:32:07** | |

Shot 05 has 23 frames rendered with a cap of 64 samples and 73 with a cap of 24. The [batch script](../work/curta/lote.py) keeps that split. The last 16 frames of shot 12 were finished on the CPU.

## What was checked

- Rebuilt all 13 scenes from the published Python sources and compared mesh vertices, shape keys, animation curves, camera names, markers and packed texture contents with the working scenes.
- Generated the stereo WAV again and compared it byte for byte with the production track.
- Rendered fresh preview frames for shots 04 and 05. Reused the 1,008 finished full-resolution frames to exercise resume, clip packaging and final encoding. The resulting MP4 matched the original byte for byte on the production machine.
- Opened the public scene copies in Blender, checked their packed media and sampled camera positions. Rendered a reference image from each strip in the rebuilt edit.

File checksums for the downloadable materials are in [SHA256SUMS](../SHA256SUMS). The original per-frame timing data is summarized in [render-times.csv](render-times.csv).
