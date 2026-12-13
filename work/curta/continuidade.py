"""Detect accidental freezes, jumps and single-frame artifacts during production.
The sampled luma is for diagnostics only. No image files are written."""

from pathlib import Path
import numpy as np
import subprocess as sp, sys
from monta import D, dest, shots


def check_motion(source, spec, preview=False):
    if isinstance(source, Path) and source.is_dir():
        args = ["-framerate", "24", "-start_number", "1", "-i", str(source / "%04d.png")]
    else:
        args = ["-i", str(source)]
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-nostdin",
        "-xerror",
        "-threads",
        "2",
        "-filter_threads",
        "2",
        *args,
        "-vf",
        "scale=256:144:flags=area,format=gray",
        "-an",
        "-f",
        "rawvideo",
        "-",
    ]
    data = sp.run(command, capture_output=True, check=True).stdout
    im = np.frombuffer(data, dtype=np.uint8).reshape(-1, 144, 256).astype(np.int16)
    first = 0
    for tag in spec:
        length = shots[tag]
        frame = im[first : first + length]
        assert len(frame) == length
        first += length
        speed = np.abs(np.diff(frame, axis=0)).mean(axis=(1, 2))
        luma = frame.mean(axis=(1, 2))
        jitter = np.mean(np.abs(frame[2:] + frame[:-2] - frame[1:-1] * 2), axis=(1, 2))
        shimmer = np.mean(np.abs(frame[2:] - frame[:-2]), axis=(1, 2))
        spike = np.maximum(0.0, (jitter - shimmer) * 0.5)

        def hi(a, k=2):
            return ", ".join("%d (%.2f)" % (j + k, a[j]) for j in a.argsort()[-3:][::-1])

        print(
            "%s %3d | luma %.1f–%.1f | menor movimento %.3f no %d | maior %s | impulsos %s"
            % (
                tag,
                length,
                luma.min(),
                luma.max(),
                speed.min(),
                speed.argmin() + 2,
                hi(speed),
                hi(spike),
            ),
            flush=True,
        )
        assert not any(t < 0.00001 for t in speed), (tag, "congelamento", np.where(speed < 0.00001))
    assert first == len(im), (first, len(im))


if __name__ == "__main__":
    for opt in sys.argv[1:]:
        if opt == "previa":
            check_motion(dest / "Estudos" / "Curta-previa.mp4", list(shots), True)
        elif opt == "filme":
            check_motion(dest / "Dois-Curtos-e-Um-Longo.mp4", list(shots))
        elif opt == "toque":
            check_motion(dest / "O-Primeiro-Toque.mp4", ["05"])
        else:
            check_motion(D / opt, [opt.removeprefix("pv").removeprefix("t")])
