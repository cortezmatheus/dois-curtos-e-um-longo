/* Frame numbers in the player are zero-based. Blender starts each shot at 1. */
"use strict";

const el = id => document.getElementById(id);
const film = document.querySelector("video");
const repo = "https://github.com/cortezmatheus/dois-curtos-e-um-longo";
const fps = 24;
const lastFrame = 1007;
const shots = window.filmShots;
let pt = new URLSearchParams(location.search).get("lang") === "pt";
let active = -1;
let playbackFrame = null;
let pendingFrame = null;
let buffering = false;
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const pad = n => String(n).padStart(2, "0");
const words = {
  shots: ["Shots", "Planos"],
  files: ["Downloads", "Arquivos"],
  film: ["An open animated short", "Um curta de animação aberto"],
  first: ["Two Short,", "Dois Curtos"],
  last: ["One Long", "e Um Longo"],
  watch: ["Play film", "Assistir"],
  by: ["A film by", "Um filme de"],
  with: ["made with Codex & Blender", "feito com Codex e Blender"],
  hd: ["Download 1080p", "Baixar em 1080p"],
  shot: ["Shot", "Plano"],
  source: ["Shot code", "Ver código"],
  board: ["Storyboard", "Storyboard"],
  drag: ["Drag to compare", "Arraste pra comparar"],
  archive: ["Inside the film", "Por dentro do curta"],
  intro: [
    "Bento has one charge left. A small jellyfish answers his call. Their three notes run through the lights, the animation and the score.",
    "Bento só tem mais uma carga. Uma pequena água-viva responde ao seu chamado. As três notas dos dois se repetem nas luzes, na animação e na trilha."
  ],
  rebuild: ["Rebuild it in Python", "Recriar em Python"],
  all: ["All 13 editable shots", "Os 13 planos editáveis"],
  edit: ["Timeline & clips", "Montagem e clipes"],
  book: ["Storyboard & animatic", "Storyboard e animatic"],
  sound: ["Music & Foley", "Trilha e efeitos sonoros"],
  stills: ["16-bit stills", "Fotogramas de 16 bits"],
  art: ["Art · CC BY 4.0", "Arte · CC BY 4.0"],
  lic: ["Code · GPL 3.0", "Código · GPL 3.0"]
};
const word = key => words[key][pt ? 1 : 0];

function fromFrame(index) {
  return Math.max(0, Math.min(lastFrame, index));
}
function asFrame(seconds) {
  return fromFrame(Math.floor(seconds * fps + 0.0001));
}
function shotFor(frame) {
  return shots.findIndex(s => frame < s.start + s.frames);
}
function preview(s) {
  return "stills/" + s.id + (["01", "05", "11", "12"].includes(s.id) ? "-wide" : "") + ".jpg";
}
function slideTo(button) {
  const rail = el("rail");
  const pos = button.getBoundingClientRect();
  const bounds = rail.getBoundingClientRect();
  if (pos.left < bounds.left || pos.right > bounds.right) {
    rail.scrollTo({left: rail.scrollLeft + (pos.left - bounds.left) - (bounds.width - pos.width) / 2,
      behavior: reducedMotion.matches ? "instant" : "smooth"});
  }
}
function show(index, force = false) {
  const frame = fromFrame(index);
  const k = shotFor(frame);
  el("time").textContent = [Math.floor(frame / 1440), Math.floor(frame / fps) % 60, frame % fps].map(pad).join(":");
  if (k === active && !force) return;
  active = k;
  const s = shots[k];
  const title = pt ? s.pt : s.en;
  el("index").textContent = s.id;
  el("shot-title").textContent = title;
  el("note").textContent = pt ? s.nota : s.note;
  el("stats").textContent = s.frames + (pt ? " quadros" : " frames") + "  ·  " +
    (s.frames / fps).toLocaleString(pt ? "pt-BR" : "en") + " s  ·  " +
    Math.round(s.seconds / 60) + (pt ? " min de render" : " min render time");
  el("blend").href = repo + "/releases/download/v1.0.0/" + s.asset;
  el("get").textContent = ".blend  ·  " + s.mb + " MB";
  el("blend").setAttribute("aria-label", (pt ? "Baixar " : "Download ") + title + " · .blend · " + s.mb + " MB");
  el("source").href = repo + "/blob/main/work/curta/" + s.script + ".py";
  el("board").src = "boards/" + s.board + ".jpg";
  el("final").src = preview(s);
  el("board").alt = "Storyboard · " + title;
  el("final").alt = "Cycles · " + title;
  for (const [i, b] of Array.from(el("rail").children).entries()) {
    b.setAttribute("aria-pressed", i === k ? "true" : "false");
    if (i === k) slideTo(b);
  }
}
function reveal() {
  el("poster").hidden = true;
  film.controls = true;
}
async function seek(frame) {
  film.pause();
  reveal();
  pendingFrame = fromFrame(frame);
  show(pendingFrame);
  if (buffering) return;
  buffering = true;
  try {
    if (!film.readyState) {
      await new Promise(resolve => film.addEventListener("loadedmetadata", resolve, {once:true}));
    }
    // A simple local HTTP server may send the entire file with no byte ranges.
    // Only in this case, buffer the small web copy on the first seek.
    const emptyRange = !film.seekable.length || film.seekable.end(film.seekable.length - 1) === 0;
    if (emptyRange && /^https?:/.test(film.currentSrc)) {
      const response = await fetch(film.currentSrc);
      if (!response.ok) throw new Error("Video unavailable");
      const media = URL.createObjectURL(await response.blob());
      film.src = media;
      await new Promise(resolve => film.addEventListener("loadedmetadata", resolve, {once:true}));
    }
    film.currentTime = (pendingFrame + 0.5) / fps;
    show(pendingFrame);
  } catch {
    show(asFrame(film.currentTime));
  } finally {
    buffering = false;
    pendingFrame = null;
  }
}
function step(delta) {
  seek((pendingFrame ?? asFrame(film.currentTime)) + delta);
}
function changeLanguage() {
  document.documentElement.lang = pt ? "pt-BR" : "en";
  for (const node of document.querySelectorAll("[data-key]")) {
    node.textContent = word(node.dataset.key);
  }
  el("lang").textContent = pt ? "EN" : "PT";
  el("lang").lang = pt ? "en" : "pt-BR";
  el("lang").setAttribute("aria-label", pt ? "Read in English" : "Ler em português");
  el("ratio").setAttribute("aria-label", pt ? "Revelar o storyboard" : "Reveal storyboard");
  el("prev").setAttribute("aria-label", pt ? "Quadro anterior" : "Previous frame");
  el("next-frame").setAttribute("aria-label", pt ? "Próximo quadro" : "Next frame");
  el("rail").setAttribute("aria-label", pt ? "Escolher plano" : "Shot selector");
  film.setAttribute("aria-label", pt ? "Dois Curtos e Um Longo" : "Two Short, One Long");
  for (const [i, s] of shots.entries()) {
    const title = word("shot") + " " + s.id + " · " + (pt ? s.pt : s.en);
    const button = el("rail").children[i];
    button.setAttribute("aria-label", title);
    button.title = title;
  }
  show(pendingFrame ?? asFrame(film.currentTime), true);
}

for (const s of shots) {
  const b = document.createElement("button");
  b.type = "button";
  const image = new Image();
  image.src = "stills/" + s.id + ".jpg";
  image.alt = "";
  b.append(image, document.createTextNode(s.id));
  b.addEventListener("click", () => {
    seek(s.start);
    if (el("screen").getBoundingClientRect().bottom < innerHeight * .33) {
      el("screen").scrollIntoView({block:"start", behavior: reducedMotion.matches ? "instant" : "smooth"});
    }
  });
  el("rail").appendChild(b);
}
el("lang").addEventListener("click", () => {
  pt = !pt;
  changeLanguage();
  if (location.protocol.startsWith("http")) {
    const u = new URL(location.href);
    if (pt) u.searchParams.set("lang", "pt");
    else u.searchParams.delete("lang");
    history.replaceState(null, "", u);
  }
});
el("prev").addEventListener("click", () => step(-1));
el("next-frame").addEventListener("click", () => step(1));
el("ratio").addEventListener("input", event => {
  el("split").style.setProperty("--split", event.target.value + "%");
});
el("poster").addEventListener("click", async () => {
  reveal();
  try {
    await film.play();
  } catch {
    film.controls = true;
  }
});
film.addEventListener("play", () => {
  reveal();
  if (film.requestVideoFrameCallback && playbackFrame === null) {
    const tick = (_, data) => {
      show(asFrame(data.mediaTime));
      playbackFrame = film.paused ? null : film.requestVideoFrameCallback(tick);
    };
    playbackFrame = film.requestVideoFrameCallback(tick);
  }
});
film.addEventListener("pause", () => {
  if (playbackFrame !== null && film.cancelVideoFrameCallback) {
    film.cancelVideoFrameCallback(playbackFrame);
    playbackFrame = null;
  }
  show(pendingFrame ?? asFrame(film.currentTime));
});
film.addEventListener("timeupdate", () => {
  if (playbackFrame === null) show(pendingFrame ?? asFrame(film.currentTime));
});
film.addEventListener("seeked", () => show(asFrame(film.currentTime)));
document.addEventListener("keydown", e => {
  if (e.altKey || e.ctrlKey || e.metaKey || e.target.matches("input,textarea")) return;
  if (e.key === "," || e.key === ".") {
    e.preventDefault();
    step(e.key === "," ? -1 : 1);
  }
});
changeLanguage();
if (!film.currentTime && film.paused) {
  film.controls = false;
  el("poster").hidden = false;
}
