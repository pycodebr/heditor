"""Style `colagem-registrada`: registered paper layers that lift, peel and reassemble.

Clean-room reference implementation for heditor (Dec 2026). One object stays on screen the whole
video, made of registered paper layers (same centre, same size, pixel-aligned). When the narration
names a part, its layer lifts on the word and the layer beneath — present all along — is revealed.
At the end everything returns in reverse order and the closed object from frame 0 is restored.
Recipe and rules: references/styles/colagem-registrada.md. This is not the `camadas` style (no
speaker, no room): the stack itself is the subject.

    heditor new <work> <video> --style colagem-registrada   # scaffolds this file and DESIGN.md
    # prepare.py (BLOCKS); heditor prepare; heditor words
    # generate ONE registered layer set into <work>/gen/ (one source, same size/crop per layer),
    # write beats.json, then:
    heditor produce <work> colagem-registrada 0            # music: beats.json "music" (default music:955)

beats.json = {"paper": "gen/papel.png",
              "stack": {"cx": 540, "cy": 920, "width": 780,
                        "parts": [{"id": "pele", "src": "gen/pele.png", "label": "PELE",
                                   "lift_at": ["pele", 0], "lift_to": [180, -240], "lift_rot": -10,
                                   "mech": "lift|peel|window", "hold": true}, ...],
                        "stamp": {"at": ["núcleo", 0], "text": "O NÚCLEO", "x": 540, "y": 1260, "rot": -4},
                        "return_span": 3.0},
              "big": [[token, after], ...], "keep": [[[token, after], [token, after]], ...],
              "cta": {"label": "Subject", "sub": "(dates as spoken or allowed)", "hold": 5.0},
              "music": {"main": "music:955", "drop": 0.0, "gain_db": -1},
              "allowed_numbers": [...], "max_duration": 75}
  times   every "at"/"lift_at" is [spoken token, after_seconds] (token without punctuation; the
          finder is case/punctuation-insensitive but accents must match) or seconds of the cut
  parts   ordered outside -> inside; all images must share (w, h) — the build asserts registration.
          "hold": true keeps the layer hovering near the stack (exploded view) until the return;
          otherwise it drifts to lift_to and fades to 55% opacity. The reassembly always happens,
          in reverse order, inside the final `return_span` seconds before voice_end.
  mech    lift (default) / peel (clip-path curls to a corner) / window (torn window opens in place)
  stamp   one paper stamp on the key part, after its token ("text" must be spoken or in DESIGN.md)
Every number on screen must be spoken (or listed in allowed_numbers with the reason in DESIGN.md).
"""
import html
import json
import math
import os
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, os.environ.get("HEDITOR_KIT", str(Path.home() / ".heditor/kit")))
import reelkit as rk  # noqa: E402

WORK = Path(__file__).resolve().parent
SEED = 20261231
CTA_HOLD = 5.0
DEFAULT_MUSIC = "music:955"          # soft piano under an explanatory narration
CAP_W = 900
SMALL_PX = 66
BIG_MAX, BIG_MIN, BIG_W = 230, 120, 860
INK = "#171512"
PAPER_BG = "#e9e4d8"
ACCENT = "#b8432f"
FONT_IT = Path.home() / ".heditor/assets/fonts/InstrumentSerif-Italic.ttf"
RETURN_STAGGER = 0.14
RETURN_DUR = 0.55


# ---------------------------------------------------------------- data

def load():
    words_file = WORK / "words-reviewed.json" if (WORK / "words-reviewed.json").exists() else WORK / "words.json"
    words = rk.load_words(words_file)
    edl = json.loads((WORK / "edl.json").read_text())
    return words, round(edl["voice_duration"], 3), edl.get("pauses", [])


def load_beats(words, voice_end):
    path = WORK / "beats.json"
    if path.exists():
        return json.loads(path.read_text())
    # runnable baseline (never a delivery): one paper board, no stack — write beats.json from the speech
    longest = sorted((w for w in words if len(rk.plain(w["word"])) >= 7), key=lambda w: -len(rk.plain(w["word"])))
    big = [[rk.plain(w["word"]), round(w["start"] - 0.05, 2)] for w in longest[:4]]
    return {"stack": {"cx": 540, "cy": 920, "width": 780, "parts": []}, "big": big}


def timer(words):
    find = rk.finder(words)

    def at(spec, default=None):
        if spec is None:
            return default
        if isinstance(spec, (int, float)):
            return float(spec)
        token, after = rk.plain(str(spec[0])), float(spec[1]) if len(spec) > 1 else 0.0
        try:
            return float(find(token, after))
        except KeyError:
            raise AssertionError(f"token not found in the speech: {spec}") from None
    return at


def word_index(words, at, spec):
    t = at(spec)
    for i, w in enumerate(words):
        if abs(w["start"] - t) < 1e-6:
            return i
    raise AssertionError(f"no word at {spec}")


# ---------------------------------------------------------------- captions (vox grammar, dark ink on paper)

def _font(size):
    from PIL import ImageFont
    return ImageFont.truetype(str(FONT_IT), size)


def text_w(text, size):
    return _font(size).getlength(text)


def big_size(text):
    size = BIG_MAX
    while size > BIG_MIN and text_w(text, size) > BIG_W:
        size -= 4
    return size


FUNCTION_WORDS = {"a", "o", "as", "os", "e", "de", "da", "do", "das", "dos", "em", "no", "na", "nos", "nas", "um",
                  "uma", "que", "com", "pra", "para", "por", "se", "é", "está", "foi", "ser", "the", "of", "to", "and", "in", "on", "at", "for"}
CLAUSE_START = {"que", "e", "mas", "porque", "quando", "com", "da", "do", "de", "no", "na", "pelo", "pela", "pra",
                "para", "em", "that", "and", "but", "with", "when"}


def _phrases(words, big_idx, keep):
    starts = {a for a, _ in keep}
    inside = {i for a, b in keep for i in range(a, b)}
    out, cur = [], []
    for i, w in enumerate(words):
        if cur and (w["start"] - words[cur[-1]]["end"] > 0.7 or i in starts):
            out.append(cur)
            cur = []
        cur.append(i)
        if i in inside:
            continue
        if w["shown"].strip()[-1:] in ".?!;:,":
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out, inside


def _split(idx, words, big_idx, inside, max_words, max_chars):
    def size(ch):
        return sum(len(words[j]["shown"]) + 1 for j in ch if j not in big_idx)
    if (len(idx) <= max_words and size(idx) <= max_chars) or all(i in inside for i in idx[:-1]):
        return [idx]
    best = None
    for k in range(1, len(idx)):
        left, right = idx[:k], idx[k:]
        if idx[k - 1] in inside or rk.plain(words[idx[k - 1]]["word"]) in FUNCTION_WORDS:
            continue
        cost = abs(size(left) - size(right)) + (0 if len(left) <= max_words else 50)
        if rk.plain(words[idx[k]]["word"]) in CLAUSE_START:
            cost -= 10
        if best is None or cost < best[0]:
            best = (cost, k)
    k = (len(idx) // 2) if best is None else best[1]
    return (_split(idx[:k], words, big_idx, inside, max_words, max_chars)
            + _split(idx[k:], words, big_idx, inside, max_words, max_chars))


def caption_groups(words, big_idx, voice_end, keep=(), max_words=6, max_chars=34, big_hold=1.3):
    phrases, inside = _phrases(words, big_idx, keep)
    groups = []
    for ph in phrases:
        groups += _split(ph, words, big_idx, inside, max_words, max_chars)
    starts_keep = {a for a, _ in keep}
    merged, g = [], 0
    while g < len(groups):
        cur = list(groups[g])
        while g + 1 < len(groups):
            bigs = [i for i in cur if i in big_idx]
            nxt = groups[g + 1]
            if not bigs or nxt[0] in starts_keep or any(i in big_idx for i in nxt):
                break
            if words[nxt[0]]["start"] - words[bigs[-1]]["start"] >= big_hold:
                break
            small = sum(len(words[j]["shown"]) + 1 for j in cur + nxt if j not in big_idx)
            if small > 64:
                break
            cur += nxt
            g += 1
        merged.append(cur)
        g += 1
    groups = merged
    caps = []
    for g, idx in enumerate(groups):
        ws = [words[i] for i in idx]
        start = ws[0]["start"]
        nxt = words[groups[g + 1][0]]["start"] if g + 1 < len(groups) else voice_end
        end = max(ws[-1]["end"] + 0.12, min(nxt, ws[-1]["end"] + 1.4))
        end = min(end, nxt, voice_end)
        caps.append({"id": f"cap-{g}", "start": round(start, 3), "end": round(end, 3),
                     "text": " ".join(w["shown"] for w in ws), "idx": idx,
                     "words": [{"word": w["word"], "shown": w["shown"], "start": w["start"], "end": w["end"]}
                               for w in ws]})
    return caps


# ---------------------------------------------------------------- media

def part_img(src, name):
    """Registered layer image at native size (JPEG when opaque, PNG when it carries alpha)."""
    from PIL import Image
    srcp = WORK / src
    im = Image.open(srcp)
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        out = WORK / "composition/assets/colagem" / f"{name}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        if not out.exists() or out.stat().st_mtime < srcp.stat().st_mtime:
            im.convert("RGBA").save(out)
        return f"colagem/{out.name}", im.size
    out = WORK / "composition/assets/colagem" / f"{name}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists() or out.stat().st_mtime < srcp.stat().st_mtime:
        im.convert("RGB").save(out, quality=92)
    return f"colagem/{out.name}", im.size


def paper_img(src, name):
    """Full-stage paper background (cover crop to 1080x1920)."""
    from PIL import Image
    out = WORK / "composition/assets/colagem" / f"{name}.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    srcp = WORK / src
    if not out.exists() or out.stat().st_mtime < srcp.stat().st_mtime:
        im = Image.open(srcp).convert("RGB")
        s = max(1080 / im.width, 1920 / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        im = im.crop(((im.width - 1080) // 2, (im.height - 1920) // 2,
                      (im.width - 1080) // 2 + 1080, (im.height - 1920) // 2 + 1920))
        im.save(out, quality=90)
    return f"colagem/{out.name}"


def torn_clip(rng, n=14):
    pts = []
    for k in range(n):
        pts.append(f"{k * 100 / (n - 1):.1f}% {rng.uniform(0, 3.5):.1f}%")
    for k in range(n):
        pts.append(f"{100 - rng.uniform(0, 3.5):.1f}% {k * 100 / (n - 1):.1f}%")
    for k in range(n):
        pts.append(f"{100 - k * 100 / (n - 1):.1f}% {100 - rng.uniform(0, 3.5):.1f}%")
    for k in range(n):
        pts.append(f"{rng.uniform(0, 3.5):.1f}% {100 - rng.uniform(0, 3.5):.1f}%")
    return "polygon(" + ",".join(pts) + ")"


# ---------------------------------------------------------------- page

CSS = r"""
@font-face{font-family:IS;src:url('assets/InstrumentSerif-Italic.ttf');font-display:block}
@font-face{font-family:ISR;src:url('assets/InstrumentSerif-Regular.ttf');font-display:block}
@font-face{font-family:Geist;src:url('assets/Geist-VF.ttf');font-weight:100 900;font-display:block}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1080px;height:1920px;overflow:hidden;background:#e9e4d8}
#stage{position:relative;width:1080px;height:1920px;overflow:hidden;background:#e9e4d8}
#world{position:absolute;inset:0}
.paper-bg{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover}
#stackwrap{position:absolute;inset:0;animation:boil .35s steps(2) infinite alternate}
@keyframes boil{from{transform:translate(0,0)}to{transform:translate(1.2px,-1px)}}
#stack{position:absolute;left:0;top:0;width:1080px;height:1920px}
.part{position:absolute;transform-origin:50% 50%;will-change:transform,opacity;isolation:isolate}
.part img{display:block;width:100%}
.psh{position:absolute;opacity:.5;filter:brightness(0) blur(10px);transform-origin:50% 50%;will-change:transform,opacity}
.part .sh{display:none}
.lbl{position:absolute;transform:translate(-50%,-50%) rotate(var(--r,0deg));background:#f4efe2;color:#171512;
  font:700 52px/1 Geist;letter-spacing:.04em;padding:14px 22px 16px;border:2px solid #171512;
  box-shadow:0 10px 18px rgba(20,16,10,.25);opacity:0;white-space:nowrap;z-index:95}
.stamp{position:absolute;transform:translate(-50%,-50%) rotate(var(--r,-4deg));color:#b8432f;
  border:6px solid #b8432f;border-radius:10px;font:400 76px/1 ISR;letter-spacing:.06em;
  padding:16px 26px 20px;opacity:0;background:rgba(244,239,226,.55)}
.vc{position:absolute;left:90px;width:900px;display:flex;flex-wrap:wrap;justify-content:center;
  align-items:baseline;transform:translateY(-50%);z-index:30}
.vc .w{font:400 66px/1.08 IS;color:#171512;opacity:0;display:inline-block;white-space:nowrap;margin:0 .12em}
.vc .w.big{flex-basis:100%;text-align:center;line-height:.9;letter-spacing:-.01em;margin:.02em 0 .06em}
#card{position:absolute;inset:0;opacity:0;z-index:40}
#card .papercard{position:absolute;left:190px;top:330px;width:700px;background:#f4efe2;padding:26px 26px 90px;
  box-shadow:0 26px 44px rgba(20,16,10,.30),0 2px 5px rgba(20,16,10,.20);transform:rotate(-2deg)}
#card .papercard .inner{position:relative;overflow:hidden;background:#ddd5c2}
#card .papercard img{display:block;width:100%}
#card .tape{position:absolute;width:170px;height:52px;background:rgba(236,230,214,.85);
  box-shadow:0 1px 2px rgba(0,0,0,.12)}
#card .t1{left:120px;top:300px;transform:rotate(-34deg)}
#card .t2{right:120px;top:300px;transform:rotate(32deg)}
#placard{position:absolute;left:90px;width:900px;top:1180px;text-align:center;color:#171512}
#placard .lb{font:400 84px/1 IS}
#placard .sb{font:400 56px/1.2 ISR;margin-top:10px;color:#2a2722}
#placard .rule{width:260px;height:2px;background:#171512;opacity:.55;margin:30px auto 30px}
#placard .hd{display:flex;align-items:center;justify-content:center;gap:26px}
#placard .hd span{font:400 60px/1 IS}
.fbtn{position:relative;font:600 38px/1 Geist;color:#171512;border:3px solid #171512;border-radius:44px;
  padding:16px 0;overflow:hidden;width:330px;text-align:center;white-space:nowrap}
.fbtn .fill{position:absolute;inset:0;background:#171512;transform:scaleX(0);transform-origin:0 50%}
.fbtn .t{position:relative}
.fbtn .t2{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
  color:#f6f3ec;opacity:0}
#tap{position:absolute;width:90px;height:90px;margin:-45px 0 0 -45px;border-radius:50%;
  border:4px solid #171512;opacity:0;z-index:45}
#vig{position:absolute;inset:0;z-index:61;pointer-events:none;
  background:radial-gradient(ellipse 78% 62% at 50% 50%,rgba(60,48,28,0) 55%,rgba(60,48,28,.28) 100%)}
#grain{position:absolute;inset:-60px;z-index:62;pointer-events:none;background:url(assets/grain.png);
  opacity:.14;mix-blend-mode:multiply}
"""


def page(duration, world_html, caps_html, card_html, js, keys):
    return f"""<!doctype html><html lang="pt"><head><meta charset="utf-8"><title>colagem-registrada</title>
<script src="assets/gsap.min.js"></script><style>{CSS}</style></head><body>
<main id="stage" data-composition-id="main" data-start="0" data-duration="{duration:.4f}" data-width="1080" data-height="1920" data-fps="30">
<div id="world">{world_html}</div>
{caps_html}
{card_html}
<div id="vig"></div><div id="grain"></div>
<audio id="master" class="clip" data-start="0" data-duration="{duration:.4f}" data-track-index="100" src="assets/master.wav" data-volume="1"></audio>
</main>
<script>window.K={json.dumps(keys, ensure_ascii=False)};</script>
<script>{rk.BASE_JS}{js}
window.__timelines=window.__timelines||{{}};window.__timelines.main=tl;</script>
</body></html>"""


# ---------------------------------------------------------------- build

def build(track=None, drop_s=0.0):
    rk.setup_assets(WORK)
    a = WORK / "composition/assets"
    for f in ("InstrumentSerif-Italic.ttf", "InstrumentSerif-Regular.ttf"):
        src = Path.home() / ".heditor/assets/fonts" / f
        if src.exists() and not (a / f).exists():
            (a / f).write_bytes(src.read_bytes())
    rk.prepare_voice(WORK)
    words, voice_end, pauses = load()
    at = timer(words)
    b = load_beats(words, voice_end)
    rng = random.Random(SEED)
    cta = b.get("cta", {})
    hold = float(cta.get("hold", CTA_HOLD))
    duration = round(voice_end + hold, 3)
    stack = b.get("stack", {})
    cx = float(stack.get("cx", 540))
    cy = float(stack.get("cy", 920))
    width = float(stack.get("width", 780))
    parts = stack.get("parts", [])
    return_span = float(stack.get("return_span") or max(2.5, min(4.5, voice_end * 0.25)))

    def sfx(t, cat, gain, ctx, length=None, variant=0):
        ev = {"time": round(max(0.0, t), 3), "category": cat, "variant": variant, "gain_db": gain, "context": ctx}
        if length:
            ev["length"] = length
        sound.append(ev)

    sound = []

    # media: paper + registered layers (registration is asserted, never assumed) -------------------
    world = []
    if b.get("paper"):
        world.append(f'<img class="paper-bg" src="assets/{paper_img(b["paper"], "paper")}">')
    else:
        world.append(f'<div class="paper-bg" style="background:{PAPER_BG}"></div>')

    sizes = []
    part_urls = []
    for i, p in enumerate(parts):
        url, size = part_img(p["src"], f"part{i}")
        sizes.append(size)
        part_urls.append(url)
    if sizes:
        assert len(set(sizes)) == 1, (f"registered layers must share one (w, h); got {sizes} from "
                                      f"{[p['src'] for p in parts]} — rebuild the layer set from one source")
    pw, ph = sizes[0] if sizes else (width, width)
    ph_h = round(width * ph / pw)

    stack_html = []
    part_js = []
    lift_times = []
    n = len(parts)
    for i, p in enumerate(parts):
        pid = f"pt{i}"
        mech = p.get("mech", "lift")
        lift_at = at(p.get("lift_at"), 0.0 if i == 0 else voice_end)
        lift_times.append(lift_at)
        dx, dy = (p.get("lift_to") or [0, 0])[:2]
        rot = float(p.get("lift_rot", 0))
        hold_layer = bool(p.get("hold", False))
        clip = ""
        if mech == "peel":
            clip = f'clip-path:{torn_clip(rng, 10)};'
        shadow_style = (f"left:{cx - width / 2 + 26:.0f}px;top:{cy - ph_h / 2 + 34:.0f}px;width:{width:.0f}px;"
                        f"z-index:{60 + 10 * i}")
        if mech == "peel":
            shadow_style += ";opacity:.0"
        stack_html.append(f'<img class="psh" id="ps{i}" src="assets/{part_urls[i]}" style="{shadow_style}">')
        z = (30 if mech == "peel" else (70 + 10 * i))  # increasing: innermost on top
        clip = f"z-index:{z};" + clip
        stack_html.append(f'<div class="part" id="{pid}" style="left:{cx - width / 2:.0f}px;top:{cy - ph_h / 2:.0f}px;'
                          f'width:{width:.0f}px;{clip}"><img src="assets/{part_urls[i]}" alt=""></div>')
        # entrance: the closed stack settles in over the first half second
        part_js.append(f"S('#{pid}',{{opacity:1}},0);")
        if i == 0:
            part_js.append(f"FT('#{pid}',{{opacity:0,scale:.96}},{{opacity:1,scale:1,duration:.5,ease:'power2.out'}},0);")
        if mech == "lift" and i == n - 1:
            pass  # innermost part: the reveal itself, never lifted
        elif mech == "lift":
            dur = 0.85
            part_js.append(f"S('#{pid}',{{zIndex:95}},0);")  # veil outranks the stack while it lifts (gsap-craft.md)
            part_js.append(
                f"TO('#{pid}',{{x:{dx},y:{dy},rotation:{rot},scale:1.08,duration:{dur},ease:'power3.inOut'}},"
                f"{lift_at:.3f});")
            end_op = 1.0 if hold_layer else 0.55
            part_js.append(f"TO('#{pid}',{{opacity:{end_op},duration:.4}},"
                           f"{min(voice_end, lift_at + dur):.3f});")
            part_js.append(f"TO('#ps{i}',{{x:{dx},y:{dy},rotation:{rot},scale:1.08,opacity:.35,duration:{dur},"
                           f"ease:'none'}},{lift_at:.3f});")
            sfx(lift_at, "page_turn", -27, f"layer lifts: {p.get('label', p['src'])}", 0.6, variant=i % 3)
        elif mech == "peel":
            # curl to the top-right corner: clip-path collapse + small drift, then hold
            full = "polygon(0% 0%,100% 0%,100% 100%,0% 100%)"
            gone = "polygon(100% 0%,100% 0%,100% 100%,100% 100%)"
            part_js.append(f"S('#{pid}',{{clipPath:'{full}'}},{max(0.0, lift_at - 0.01):.3f});")
            part_js.append(f"TO('#{pid}',{{clipPath:'{gone}',x:{dx},y:{dy},rotation:{rot},duration:.8,"
                           f"ease:'power2.inOut'}},{lift_at:.3f});")
            part_js.append(f"TO('#ps{i}',{{opacity:.3,duration:.8}},{lift_at:.3f});")
            part_js.append(f"S('#{pid}',{{zIndex:96}},0);")
            sfx(lift_at, "swipe", -28, f"layer peels: {p.get('label', p['src'])}", 0.6, variant=i % 3)
        elif mech == "window":
            # torn window grows in place over the layer beneath (the part itself stays put)
            wx, wy, ww, wh = (p.get("window") or [0.25, 0.3, 0.5, 0.4])
            x0, y0 = wx * 100, wy * 100
            x1, y1 = (wx + ww) * 100, (wy + wh) * 100
            closed = "polygon(50% 50%,50% 50%,50% 50%,50% 50%)"
            open_ = (f"polygon({x0:.0f}% {y0:.0f}%,{x1:.0f}% {y0:.0f}%,{x1:.0f}% {y1:.0f}%,"
                     f"{x0:.0f}% {y1:.0f}%)")
            part_js.append(f"S('#{pid}',{{clipPath:'{closed}'}},{max(0.0, lift_at - 0.01):.3f});")
            part_js.append(f"TO('#{pid}',{{clipPath:'{open_}',duration:.7,ease:'power2.out'}},{lift_at:.3f});")
            sfx(lift_at, "swipe", -28, f"window opens: {p.get('label', p['src'])}", 0.6, variant=i % 3)
        else:
            raise AssertionError(f"unknown mech {mech!r} for part {p.get('src')} (lift|peel|window)")
        # label pinned to the part, on its word (lift_at, or "label_at" when set)
        if p.get("label"):
            lt = at(p["label_at"], lift_at) if p.get("label_at") else lift_at
            lx = cx
            ly = cy
            if mech != "window":
                lx = cx + float(dx) * 0.8
                ly = cy + float(dy) * 0.8
            if mech == "peel":
                lx, ly = cx + width * 0.30, cy + ph_h * 0.10
            lrot = float(p.get("label_rot", -3))
            stack_html.append(f'<div class="lbl" id="lb{i}" style="left:{lx:.0f}px;top:{ly:.0f}px;--r:{lrot}deg">'
                              f'{html.escape(str(p["label"]))}</div>')
            part_js.append(f"FT('#lb{i}',{{opacity:0,scale:.7}},{{opacity:1,scale:1,duration:.3,"
                           f"ease:'back.out(2)'}},{lt:.3f});")
            sfx(lt, "pop", -29, f"label: {p['label']}", 0.25)

    # reassembly: reverse order inside the final return_span --------------------------------------
    ret_start = max(0.0, voice_end - return_span)
    ret_order = list(range(n - 1, -1, -1))
    for k, i in enumerate(ret_order):
        p = parts[i]
        mech = p.get("mech", "lift")
        t = ret_start + k * RETURN_STAGGER
        if mech == "lift":
            part_js.append(f"TO('#pt{i}',{{x:0,y:0,rotation:0,scale:1,duration:{RETURN_DUR},"
                           f"ease:'power2.out'}},{t:.3f});")
            if not p.get("hold", False):
                part_js.append(f"TO('#pt{i}',{{opacity:1,duration:.3}},{t:.3f});")
            part_js.append(f"TO('#ps{i}',{{x:0,y:0,rotation:0,scale:1,opacity:.5,duration:{RETURN_DUR},"
                           f"ease:'power2.out'}},{t:.3f});")
        elif mech == "peel":
            full = "polygon(0% 0%,100% 0%,100% 100%,0% 100%)"
            part_js.append(f"TO('#pt{i}',{{clipPath:'{full}',x:0,y:0,rotation:0,duration:{RETURN_DUR},"
                           f"ease:'power2.out'}},{t:.3f});")
            part_js.append(f"TO('#ps{i}',{{opacity:.5,duration:{RETURN_DUR}}},{t:.3f});")
        elif mech == "window":
            closed = "polygon(50% 50%,50% 50%,50% 50%,50% 50%)"
            part_js.append(f"TO('#pt{i}',{{clipPath:'{closed}',duration:{RETURN_DUR},ease:'power2.out'}},{t:.3f});")
        part_js.append(f"TO('#lb{i}',{{opacity:0,duration:.25}},{t:.3f});")
        sfx(t + RETURN_DUR - 0.05, "pop", -26, f"layer settles: {p.get('label', p['src'])}", 0.25)

    # stamp ------------------------------------------------------------
    stamp_js = []
    stamp = stack.get("stamp")
    if stamp and parts:
        st = at(stamp["at"])
        sx, sy = float(stamp.get("x", cx)), float(stamp.get("y", cy + ph_h * 0.38))
        srot = float(stamp.get("rot", -4))
        stack_html.append(f'<div class="stamp" id="stamp" style="left:{sx:.0f}px;top:{sy:.0f}px;--r:{srot}deg">'
                          f'{html.escape(str(stamp.get("text", "")))}</div>')
        stamp_js.append(f"FT('#stamp',{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:.22,"
                        f"ease:'power4.in'}},{st:.3f});")
        stamp_js.append(f"TO('#stamp',{{opacity:0,duration:.3}},{max(st + 0.4, ret_start - 0.05):.3f});")
        sfx(st, "stamp", -20, "key part stamp", 0.3)

    # slow push-in on the whole stack (camera breath, never a cut) --------------------------------
    part_js.append(f"FT('#stack',{{scale:1.03}},{{scale:1.07,duration:{voice_end:.3f},ease:'none'}},0);")

    world.append(f'<div id="stackwrap"><div id="stack">{"".join(stack_html)}</div></div>')

    # captions ---------------------------------------------------------
    big_idx = {word_index(words, at, spec) for spec in b.get("big", [])}
    keep = [tuple(word_index(words, at, spec) for spec in span) for span in b.get("keep", [])]
    caps = caption_groups(words, big_idx, voice_end, keep)
    cap_html, cap_js = [], []
    for c in caps:
        spans = []
        for j, i in enumerate(c["idx"]):
            w = words[i]
            if i in big_idx:
                spans.append(f'<span id="{c["id"]}-w{j}" class="w big" style="font-size:{big_size(w["shown"])}px">'
                             f'{html.escape(w["shown"].strip(".,;:"))}</span>')
            else:
                spans.append(f'<span id="{c["id"]}-w{j}" class="w">{html.escape(w["shown"])}</span>')
        cap_html.append(f'<div id="{c["id"]}" class="vc" style="top:1500px">{"".join(spans)}</div>')
        for j, i in enumerate(c["idx"]):
            w = words[i]
            t = max(0.0, w["start"] - 0.03)
            if i in big_idx:
                cap_js.append(f"FT('#{c['id']}-w{j}',{{opacity:0,filter:'blur(16px)',scale:1.07}},{{opacity:1,"
                              f"filter:'blur(0px)',scale:1,duration:.42,ease:'power2.out'}},{t:.3f});")
            else:
                cap_js.append(f"FT('#{c['id']}-w{j}',{{opacity:0,filter:'blur(7px)',y:8}},{{opacity:1,"
                              f"filter:'blur(0px)',y:0,duration:.2,ease:'power1.out'}},{t:.3f});")
        cap_js.append(f"TO('#{c['id']}',{{opacity:0,filter:'blur(8px)',duration:.18}},"
                      f"{max(c['start'], c['end'] - 0.16):.3f});")

    # CTA: reassembled object as a taped paper card ------------------------------------------------
    brand = rk.load_brand(WORK)
    card_html, card_js = "", []
    if parts:
        top_url = part_urls[0]  # the closed object = the outer layer alone reads as the whole
        c0 = voice_end + 0.05
        card_html = (
            f'<div id="card"><div class="papercard"><div class="inner">'
            f'<img src="assets/{top_url}" alt=""></div></div><i class="tape t1"></i><i class="tape t2"></i>'
            f'<div id="placard"><div class="lb">{html.escape(str(cta.get("label", "")))}</div>'
            + (f'<div class="sb">{html.escape(str(cta["sub"]))}</div>' if cta.get("sub") else "")
            + f'<div class="rule"></div><div class="hd"><span>{html.escape(brand["handle"])}</span>'
              f'<div class="fbtn" id="fbtn"><i class="fill"></i><span class="t">{html.escape(brand["follow"])}</span>'
              f'<span class="t2">✓ {html.escape(brand["following"])}</span></div></div></div>'
              f'<div id="tap"></div></div>')
        fb = c0 + 2.2
        lab_y = 1180
        hd_top = lab_y + 84 + (50 if cta.get("sub") else 0) + 62
        tx, ty = 540 + 180, hd_top + 38
        card_js = [
            f"FT('#card',{{opacity:0,filter:'blur(18px)'}},{{opacity:1,filter:'blur(0px)',duration:.6,"
            f"ease:'power2.out'}},{c0 - 0.15:.3f});",
            f"FT('#placard .lb',{{opacity:0,y:16}},{{opacity:1,y:0,duration:.6}},{c0 + 0.4:.3f});",
            f"FT('#placard .sb',{{opacity:0}},{{opacity:1,duration:.5}},{c0 + 0.7:.3f});",
            f"FT('#placard .rule',{{scaleX:0}},{{scaleX:1,duration:.5}},{c0 + 0.9:.3f});",
            f"FT('#placard .hd',{{opacity:0,y:12}},{{opacity:1,y:0,duration:.5}},{c0 + 1.1:.3f});",
            f"S('#tap',{{left:{tx:.0f},top:{ty:.0f},scale:.3,opacity:0}},0);",
            f"FT('#tap',{{scale:.3,opacity:.85}},{{scale:2.1,opacity:0,duration:.6,ease:'power2.out'}},{fb:.3f});",
            f"TO('#fbtn .fill',{{scaleX:1,duration:.35,ease:'power2.out'}},{fb + 0.05:.3f});",
            f"TO('#fbtn .t',{{opacity:0,duration:.15}},{fb + 0.1:.3f});",
            f"TO('#fbtn .t2',{{opacity:1,duration:.2}},{fb + 0.2:.3f});",
        ]
        sfx(c0 - 0.15, "page_turn", -24, "paper card CTA", 0.6)
        sfx(fb, "mouse_click", -20, "follow tap", 0.2)
        sfx(fb + 0.25, "success_chime", -27, "following", 0.9)

    # music ------------------------------------------------------------
    mus = b.get("music", {})
    main = track if track and track not in ("colagem-registrada", "none") else mus.get("main", DEFAULT_MUSIC)
    if isinstance(main, str) and main.startswith("music:"):
        main = rk.music_path(main)
    elif isinstance(main, str) and not os.path.isabs(main):
        main = str((WORK / main).resolve())
    drop = float(drop_s or mus.get("drop", 0.0))
    g = float(mus.get("gain_db", -1))
    music = [{"start": 0.0, "end": voice_end, "mode": "full", "gain_db": g, "track": main, "src": drop,
              "fade_in": 0.5, "fade_out": 0.05},
             {"start": voice_end, "end": duration, "mode": "full", "gain_db": g + 3, "track": main,
              "src": drop + voice_end, "fade_in": 0.05, "fade_out": 1.4}]

    keys = {"voice_end": voice_end, "duration": duration, "seed": SEED,
            "rigStates": {"hero": {"x": 0, "y": 0, "scale": 1}}, "rig": [[0.0, "hero"]],
            "return_start": round(ret_start, 3)}
    for k, t in enumerate(lift_times):
        keys[f"lift_{k}"] = round(t, 3)
    js = "".join(part_js) + "".join(stamp_js) + "".join(cap_js) + "".join(card_js)
    markup = page(duration, "".join(world), "".join(cap_html), card_html, js, keys)
    (WORK / "composition/index.html").write_text(markup)
    plan = {"style": "colagem-registrada", "duration": duration, "voice_end": voice_end, "keys": keys,
            "captions": [{k: v for k, v in c.items() if k != "idx"} for c in caps],
            "sound_events": sorted(sound, key=lambda e: e["time"]), "music": music, "mix": "voice",
            "duck_open": [[p["out_start"], p["out_end"]] for p in pauses],
            "allowed_numbers": b.get("allowed_numbers", [])}
    if b.get("max_duration"):
        plan["max_duration"] = b["max_duration"]
    (WORK / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2))
    (WORK / "captions.json").write_text(json.dumps(plan["captions"], ensure_ascii=False, indent=2))
    return plan


def sfx_lib():
    return rk.sfx_library()
