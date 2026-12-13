"""Edit the individual shots directly from their Blender frame sequences, one color transformation only."""

from pathlib import Path
import subprocess as sp, sys, os, math, wave
from monta import check, shots, call, probe, D, dest


def join(
    tags,
    src,
    target,
    width,
    track="som-42.wav",
    preview=False,
    fade=(0.0, 0.0),
    quality=15,
    small=False,
):
    fps = 24
    span = sum(shots[k] for k in tags)
    t0 = sum(list(shots.values())[: list(shots).index(tags[0])]) / fps
    length = span / fps
    height = width * 9 // 16
    assert height * 16 == width * 9 and not height % 2
    folder = Path(target).parent
    folder.mkdir(exist_ok=True, parents=True)
    args = [
        "ffmpeg",
        "-y",
        "-nostdin",
        "-hide_banner",
        "-v",
        "error",
        "-filter_complex_threads",
        "3",
    ]
    vf = ""
    for j, (tag, source) in enumerate(zip(tags, src)):
        loc = D / source
        wx, hy, dep = check(loc, shots[tag], None, True)
        if not preview:
            assert (wx, hy) == ((1920, 1080) if small else (width, height))
        args += ["-threads", "2", "-framerate", fps, "-start_number", 1, "-i", loc / "%04d.png"]
        vf += f"[{j}:v]scale={width}:{height}:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,trim=end_frame={shots[tag]},setpts=PTS-STARTPTS[v{j}];"
    args += ["-ss", f"{t0:.6f}", "-t", f"{length:.6f}", "-i", D / track]
    vf += "".join("[v%d]" % k for k in range(len(tags))) + "concat=n=%d:v=1:a=0" % len(tags)
    af = "anull"
    if fade[0]:
        vf += f",fade=in:st=0:d={fade[0]}"
        af += f",afade=in:st=0:d={fade[0]}"
    if fade[1]:
        vf += f",fade=out:st={length-fade[1]:.6f}:d={fade[1]}"
        af += f",afade=out:st={length-fade[1]:.6f}:d={fade[1]}"
    vf += "[edit]"
    work = folder / (Path(target).stem + ".parcial.mp4")
    title = "Dois Curtos e Um Longo"
    if small:
        # First-generation downsample from the 16-bit plates. Balance the bit
        # allocation between very quiet faces and the fine trails of the shoal.
        video = [
            "-filter_complex",
            vf,
            "-map",
            "[edit]",
            "-threads",
            "5",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-preset",
            "slow",
            "-g",
            48,
            "-profile:v",
            "high",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-passlogfile",
            D / "copia-leve",
            "-x264-params",
            "aq-mode=3:aq-strength=0.86:rc-lookahead=64",
        ]
        for kb in [1600, 1480]:
            rate = ["-b:v", str(kb) + "k"]
            call(*args, *video, *rate, "-pass", 1, "-an", "-f", "null", "-")
            call(
                *args,
                *video,
                *rate,
                "-pass",
                2,
                "-map",
                str(len(tags)) + ":a:0",
                "-af",
                af,
                "-c:a",
                "aac",
                "-ar",
                48000,
                "-b:a",
                "160k",
                "-metadata",
                "title=" + title,
                "-movflags",
                "+faststart",
                work,
            )
            if work.stat().st_size < 9_600_000:
                break
        assert work.stat().st_size < 9_600_000
        probe(work, span)
        with work.open("r+b") as stream:
            os.fsync(stream.fileno())
        os.replace(work, target)
        print("Cópia leve", target, target.stat().st_size, flush=True)
        return
    args += [
        "-filter_complex",
        vf,
        "-map",
        "[edit]",
        "-map",
        str(len(tags)) + ":a:0",
        "-af",
        af,
        "-c:a",
        "aac",
        "-ar",
        48000,
        "-b:a",
        "320k",
        "-threads",
        "4",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        str(quality),
        "-preset",
        "medium" if preview else "slow",
        "-g",
        48,
        "-profile:v",
        "high",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-metadata",
        "title=" + title,
        "-movflags",
        "+faststart",
        work,
    ]
    call(*args)
    probe(work, span)
    with work.open("r+b") as stream:
        os.fsync(stream.fileno())
    os.replace(work, target)
    print("Pronto", target, flush=True)


if __name__ == "__main__":
    flag = sys.argv[1]
    if flag == "filme":
        join(
            list(shots),
            ["t" + k for k in shots],
            dest / "Dois-Curtos-e-Um-Longo.mp4",
            1920,
            fade=(0.328, 0.617),
            quality=14,
        )
    elif flag == "leve":
        join(
            list(shots),
            ["t" + k for k in shots],
            dest / "Dois-Curtos-Para-Enviar.mp4",
            1280,
            fade=(0.328, 0.617),
            small=True,
        )
    else:
        raise SystemExit("Choose filme (1080p) or leve (720p).")
