"""Reproducible outputs for the print, the screening and the editable timeline."""

from pathlib import Path
import sys, os, shutil, json, hashlib
from monta import D, dest, shots, probe, check, validate, call

specs = json.loads((D / "projetos.json").read_text(encoding="utf8"))
assert set(specs) == set(shots)
specs = {k: specs[k] for k in shots}
orders = list(shots)
covers = dest / "Fotogramas"
package = dest / "Blender"
movies = dest / "Planos"
thumbs = dest / "Miniaturas"
for root in (covers, movies, thumbs):
    root.mkdir(exist_ok=True, parents=True)


def clip(tag):
    return movies / (tag + ".mp4")


def plate(tag):
    return covers / ("05-Bronze.png" if tag == "05" else tag + ".png")


def project(tag):
    return package / (tag + " - " + specs[tag][0] + (" - Bronze" if tag == "05" else "") + ".blend")


def addr(tag):
    return sum(shots[k] for k in orders[: orders.index(tag)])


def copy(src, dst):
    # Keep the existing deliverables and any later local revisions intact.
    if dst.exists():
        return
    work = dst.with_name(dst.name + ".part")
    shutil.copyfile(src, work)
    with work.open("r+b") as f:
        os.fsync(f.fileno())
    assert hashlib.sha256(work.read_bytes()).digest() == hashlib.sha256(src.read_bytes()).digest()
    os.replace(work, dst)


def thumb(img, out, w):
    if out.exists():
        return
    work = out.with_suffix(".part.jpg")
    call(
        "ffmpeg",
        "-nostdin",
        "-hide_banner",
        "-v",
        "error",
        "-y",
        "-filter_threads",
        "2",
        "-i",
        img,
        "-vf",
        f"scale={w}:-2:flags=lanczos+accurate_rnd+full_chroma_int,format=yuvj444p",
        "-frames:v",
        "1",
        "-threads",
        "2",
        "-q:v",
        "2",
        work,
    )
    os.replace(work, out)


def art(tag):
    src = D / ("t" + tag) / ("%04d.png" % specs[tag][2])
    assert validate(src, 1920, 1080)[2] == 16
    copy(src, plate(tag))
    assert validate(plate(tag), 1920, 1080)[2] == 16
    thumb(plate(tag), thumbs / (tag + ".jpg"), 512)
    if tag == "05":
        thumb(plate(tag), thumbs / "Capa.jpg", 1728)
        copy(D / "som-42.wav", dest / "Trilha.wav")
    print("Fotograma", tag, flush=True)


def cut(k):
    name = specs[k][0]
    count = shots[k]
    target = clip(k)
    if not target.exists():
        base = D / ("t" + k)
        check(base, count, 1920, True)
        work = target.with_suffix(".part.mp4")
        vf = "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1"
        # Short closed GOPs are responsive when scrubbing the cut in Blender.
        call(
            "ffmpeg",
            "-hide_banner",
            "-v",
            "error",
            "-nostdin",
            "-y",
            "-filter_threads",
            2,
            "-threads",
            2,
            "-framerate",
            24,
            "-start_number",
            1,
            "-i",
            base / "%04d.png",
            "-ss",
            f"{addr(k)/24:.6f}",
            "-t",
            f"{count/24:.6f}",
            "-i",
            D / "som-42.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-threads",
            2,
            "-profile:v",
            "high",
            "-crf",
            11,
            "-preset",
            "medium",
            "-g",
            12,
            "-keyint_min",
            12,
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-c:a",
            "aac",
            "-ar",
            48000,
            "-b:a",
            "320k",
            "-metadata",
            "title=" + name,
            "-movflags",
            "+faststart",
            work,
        )
        probe(work, count)
        with work.open("r+b") as f:
            os.fsync(f.fileno())
        os.replace(work, target)
    else:
        probe(target, count)
    print("Plano", k, target.stat().st_size, flush=True)


def end():
    for k in shots:
        assert project(k).exists(), project(k)
        assert plate(k).exists() and (thumbs / (k + ".jpg")).exists()
        assert clip(k).exists()
    print("Coleção de", len(shots), "planos concluída.", flush=True)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        if arg == "verificar":
            end()
        elif arg.startswith("capa"):
            art(arg[4:])
        else:
            art(arg)
            cut(arg)
