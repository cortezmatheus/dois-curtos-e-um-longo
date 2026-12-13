from pathlib import Path

exec(compile((Path(__file__).parent / "base.py").read_text(encoding="utf8"), "base.py", "exec"))
N = s.frame_end
src("oficina")
if int(args[1]) >= 7:
    src("refino")
    finish_metal(int(args[1]))
elif int(args[1]) < 4:
    oficina(int(args[1]))
else:
    src("fundicao")
    finish_bento(int(args[1]))
s.cycles.adaptive_min_samples = 17
s.cycles.adaptive_threshold = 0.018
s.cycles.samples = 64
finish(40)
render_list()
