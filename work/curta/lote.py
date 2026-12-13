"""Sequential 16-bit Cycles render. Reuse valid PNGs after an interruption."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
from monta import D, shots, check

# (maximum samples, minimum adaptive samples, noise threshold).
# Shot 05 has two sampling passes, listed separately in batches().
PROFILES = {
    "01": (30, 8, 0.026),
    "02": (30, 10, 0.024),
    "02b": (26, 10, 0.024),
    "03": (26, 8, 0.026),
    "04": (26, 8, 0.026),
    "05": (24, 17, 0.018),
    "06": (29, 8, 0.026),
    "07": (28, 8, 0.025),
    "08": (28, 8, 0.025),
    "09": (29, 8, 0.026),
    "10": (28, 8, 0.026),
    "11": (26, 8, 0.026),
    "12": (32, 9, 0.024),
}


def batches(key):
    if key == "05":
        yield (64, 17, 0.018), [40, *range(1, 23)]
        yield PROFILES[key], [f for f in range(23, 97) if f != 40]
    else:
        yield PROFILES[key], list(range(1, shots[key] + 1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threads", type=int, default=4, choices=range(1, 13))
    parser.add_argument("--device", default="cpu", choices=("cpu", "cuda"))
    parser.add_argument("keys", nargs="*", help="Optional shot IDs")
    args = parser.parse_args()
    exe = os.getenv("BLENDER") or shutil.which("blender")
    if not exe:
        parser.error("Set BLENDER to the executable path or run recriar.py --film")
    projects = json.loads((D / "projetos.json").read_text(encoding="utf8"))
    device = ["cpu"] if args.device == "cpu" else []

    def render(scene, action, *settings):
        command = [
            exe,
            "-b",
            "--factory-startup",
            str(scene),
            "-t",
            str(args.threads),
            "--python-exit-code",
            "1",
            "-P",
            str(D / (action + ".py")),
            "--",
            *map(str, settings),
        ]
        subprocess.run(command, check=True, cwd=D.parent.parent)

    for key in args.keys or shots:
        title, name, hero = projects[key]
        scene = D / (name + ".blend")
        if not scene.is_file():
            raise FileNotFoundError(scene)
        folder = "t" + key
        print(key, title, flush=True)
        for (samples, minimum, threshold), frames in batches(key):
            render(
                scene,
                "desenhar",
                folder,
                *device,
                f"fios={args.threads}",
                f"amostra={minimum},{threshold},4",
                "resume",
                "draw",
                1920,
                samples,
                *frames,
            )
        check(D / folder, shots[key], 1920, True)
        render(scene, "pacote", "pk" + key, hero)


if __name__ == "__main__":
    main()
