"""Master from indiv. 16-bit Cycles frames. This script only multiplexes and verifies the shots."""

from pathlib import Path
import sys, subprocess, json, wave, struct, zlib
import numpy as np

D = Path(__file__).resolve().parent
dest = D.parent.parent / "outputs" / "Filme"
shots = {
    "01": 96,
    "02": 90,
    "02b": 54,
    "03": 84,
    "04": 60,
    "05": 96,
    "06": 60,
    "07": 36,
    "08": 36,
    "09": 84,
    "10": 96,
    "11": 120,
    "12": 96,
}


def call(*args, quiet=False):
    return subprocess.run(
        [str(k) for k in args],
        check=True,
        capture_output=quiet,
        text=True,
        encoding="utf8",
        errors="replace",
    )


def validate(path, w=None, h=None, deep=True):
    with path.open("rb") as a:
        if a.read(8) != b"\x89PNG\r\n\x1a\n":
            raise ValueError(path)
        while True:
            length, name = struct.unpack("!I4s", a.read(8))
            if name == b"IHDR" or deep:
                data = a.read(length)
                crc = struct.unpack("!I", a.read(4))[0]
                assert zlib.crc32(name + data) == crc, path
                if name == b"IHDR":
                    x, y, bits = struct.unpack("!IIB", data[:9])
                    assert x * 9 == y * 16
                    if w:
                        assert (x, y) == (w, h), (path, (x, y))
            else:
                a.seek(length + 4, 1)
            if name == b"IEND":
                break
    return x, y, bits


def check(src, n, w=None, deep=True):
    results = set()
    for j in range(1, n + 1):
        results.add(validate(src / ("%04d.png" % j), w, w * 9 // 16 if w else None, deep))
    assert len(results) == 1
    print(src.name, n, results, flush=True)
    return results.pop()


def probe(path, n):
    data = call(
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "stream=codec_name,codec_type,width,height,pix_fmt,r_frame_rate,duration,nb_frames,channels,sample_rate",
        "-of",
        "json",
        path,
        quiet=True,
    )
    streams = json.loads(data.stdout)["streams"]
    print(path.name, *streams, flush=True)
    video = next(i for i in streams if i["codec_type"] == "video")
    assert video["r_frame_rate"] == "24/1" and int(video["nb_frames"]) == n
    for st in streams:
        assert abs(float(st["duration"]) - n / 24) < 0.002
    call("ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", path, "-f", "null", "-")


def encode(
    path,
    src,
    n,
    sound=None,
    quality="16",
    speed="slow",
    title="O primeiro toque",
    gain=1.0,
    color=None,
):
    x, y, bits = check(src, n)
    args = [
        "ffmpeg",
        "-hide_banner",
        "-nostdin",
        "-y",
        "-v",
        "error",
        "-framerate",
        24,
        "-start_number",
        1,
        "-i",
        src / "%04d.png",
    ]
    if sound:
        args += [
            "-i",
            sound,
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-af",
            "volume=" + str(gain),
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-ar",
            48000,
        ]
    else:
        args += ["-an"]
    vf = "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p"
    if color:
        vf = color + "," + vf
    args += [
        "-vf",
        vf,
        "-threads",
        "6",
        "-preset",
        speed,
        "-c:v",
        "libx264",
        "-crf",
        quality,
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-profile:v",
        "high",
        "-metadata",
        "title=" + title,
        "-g",
        "48",
        "-movflags",
        "+faststart",
        path,
    ]
    call(*args)
    probe(path, n)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "teste":
        encode(
            dest / "Estudos" / "Toque-luz-revista.mp4",
            D / "toqueV2",
            96,
            D / "som-05.wav",
            "13",
            "medium",
            gain=1.61,
        )
    elif mode == "bronze":
        encode(
            dest / "Estudos" / "Bento-Bronze.mp4",
            D / "toqueV3",
            96,
            D / "som-05.wav",
            "13",
            "medium",
            gain=1.61,
        )
    elif mode == "toque":
        encode(
            dest / "O-Primeiro-Toque.mp4", D / "t05", 96, D / "som-05.wav", "14", "slow", gain=1.61
        )
    elif mode == "check":
        check(D / sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), True)
    elif mode == "mp4":
        probe(Path(sys.argv[2]), int(sys.argv[3]))
