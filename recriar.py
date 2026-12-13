"""Build Two Short, One Long from source, one shot at a time."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "work"
SCENES = WORK / "curta"
CONTACT = WORK / "farol" / "contato.blend"
OUTPUT = ROOT / "outputs" / "Filme"
SHOTS = {
    "01": "ronda",
    "02": "sinal",
    "02b": "escuta",
    "03": "eco",
    "04": "brinca",
    "05": "toque",
    "06": "distancia",
    "07": "sopro",
    "08": "reserva",
    "09": "decisao",
    "10": "ruptura",
    "11": "resposta",
    "12": "abraco",
}
SPEC = json.loads((SCENES / "projetos.json").read_text(encoding="utf8"))


def find_blender():
    for candidate in (
        os.getenv("BLENDER"),
        shutil.which("blender"),
        "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe",
        "/Applications/Blender.app/Contents/MacOS/Blender",
    ):
        if candidate and (shutil.which(candidate) or Path(candidate).is_file()):
            return candidate


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("shots", nargs="*", metavar="SHOT", help="Shot IDs, e.g. 05 or 02b")
    p.add_argument("--blender", default=find_blender(), help="Path to Blender 5.2 LTS")
    p.add_argument(
        "--threads", type=int, default=4, choices=range(1, 13), help="CPU thread limit for Cycles"
    )
    p.add_argument("--device", choices=("cpu", "cuda"), default="cpu", help="Cycles render device")
    p.add_argument(
        "--audio", "--som", action="store_true", help="Synthesize the stereo score and Foley"
    )
    p.add_argument(
        "--preview", "--quadro", action="store_true", help="Render one 896 x 504 study per shot"
    )
    p.add_argument("--all", "--todos", action="store_true", help="Build all 13 scenes")
    p.add_argument(
        "--film",
        "--filme",
        action="store_true",
        help="Render, package, and edit the complete 1080p film",
    )
    p.add_argument("--list", action="store_true", help="List shot IDs and preview frames")
    return p


def run(*argv):
    print(">", *argv, flush=True)
    opts = {"cwd": ROOT, "check": True}
    if os.name == "nt":
        opts["creationflags"] = sp.BELOW_NORMAL_PRIORITY_CLASS
    sp.run([str(a) for a in argv], **opts)


def python(path, *args):
    run(sys.executable, "-X", "utf8", path, *args)


def blender(args, path, *params, scene=None, editing=False):
    template = ["--app-template", "Video_Editing"] if editing else []
    run(
        args.blender,
        "-b",
        "--factory-startup",
        *template,
        *([scene] if scene else []),
        "-t",
        args.threads,
        "--python-exit-code",
        1,
        "-P",
        path,
        "--",
        *params,
    )


def audio():
    if not (WORK / "farol_som.wav").is_file():
        python(WORK / "farol_som.py")
    if not all((SCENES / n).is_file() for n in ("som-42.wav", "som-05.wav")):
        python(SCENES / "som.py")
    print(SCENES / "som-42.wav", flush=True)


def build(args, selected):
    if not CONTACT.is_file():
        if not all((WORK / n).is_file() for n in ("Abismo.png", "Corais.png")):
            python(WORK / "maps.py")
        blender(args, WORK / "farol" / "modelo.py", 3840, 156, "base", "cpu")
        if not CONTACT.is_file():
            raise FileNotFoundError(CONTACT)
    for key in selected:
        title, name, frame = SPEC[key]
        scene = SCENES / (name + ".blend")
        print(f"\n{key}  {title}", flush=True)
        if not scene.is_file():
            if key == "05":
                # Preserve the animation from the contact pass, then isolate the
                # brass lighting without disturbing the glass or the environment.
                intermediate = SCENES / "toqueV2.blend"
                if not intermediate.is_file():
                    blender(args, SCENES / "toque.py", "toqueV2", "save", "leve", scene=CONTACT)
                blender(args, SCENES / "metalteste.py", name, 7, "save", "leve", scene=intermediate)
            else:
                blender(args, SCENES / (SHOTS[key] + ".py"), name, "save", "leve", scene=CONTACT)
        if not scene.is_file():
            raise FileNotFoundError(scene)
        print(scene, flush=True)
        if args.preview:
            device = ["cpu"] if args.device == "cpu" else []
            blender(
                args,
                SCENES / "desenhar.py",
                "prova" + key,
                *device,
                "fios=" + str(args.threads),
                "resume",
                "draw",
                896,
                8,
                frame,
                scene=scene,
            )


def film(args):
    python(SCENES / "lote.py", "--device", args.device, "--threads", args.threads)
    python(SCENES / "midia.py", *SHOTS.keys(), "verificar")
    python(SCENES / "montagem.py", "filme")
    if not (OUTPUT / "Montagem.blend").exists():
        blender(args, SCENES / "edicao.py", editing=True)
    print(OUTPUT / "Dois-Curtos-e-Um-Longo.mp4")


def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    selected = list(SHOTS) if args.all or args.film else list(dict.fromkeys(args.shots))
    if args.list or (not selected and not args.audio):
        if not args.list:
            p.print_help()
        for key in SHOTS:
            title, file, frame = SPEC[key]
            print(f"{key:3}  {title:22}  {file}.blend   #{frame}")
        return
    for key in selected:
        if key not in SHOTS:
            p.error("Unknown shot. Choose from " + ", ".join(SHOTS))
    if selected:
        exe = args.blender and (shutil.which(args.blender) or args.blender)
        if not exe or not Path(exe).is_file():
            p.error("Install Blender 5.2 LTS or set --blender to its executable.")
        args.blender = str(Path(exe).resolve())
        os.environ["BLENDER"] = args.blender
    if args.film and not all(shutil.which(q) for q in ("ffmpeg", "ffprobe")):
        p.error("The full film needs ffmpeg and ffprobe on PATH.")
    os.environ["PYTHONUTF8"] = "1"
    if args.audio or args.film:
        audio()
    if selected:
        build(args, selected)
    if args.film:
        film(args)


if __name__ == "__main__":
    main()
