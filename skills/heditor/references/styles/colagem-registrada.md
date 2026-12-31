---
style: colagem-registrada
name: Colagem Registrada (registered paper layers)
family: fixed-style
best_for: explaining what is inside or how something comes apart and goes back together — anatomy, machines, objects, places, processes — in one locked-off paper world; faceless narration or a short spoken explanation where one object stays on screen and changes inside
reference: clean-room prototype (Dec 2026) from the registered-layer collage grammar (paper stacks that lift, peel and reassemble); reference build in templates/styles/colagem-registrada/
---

# Colagem Registrada (registered paper layers)

One object occupies the whole vertical and changes **inside**. Its registered paper layers stack pixel-for-pixel on the same centre and scale: the outer layer lifts away and the layer beneath is revealed, then everything returns in reverse order. The viewer always knows where they are because the object never leaves, never cuts and never swaps for a diagram — it opens.

The reference implementation is `templates/styles/colagem-registrada/build.py`, driven by a `beats.json` written from the speech. This is **not** the `camadas` style: here there is no speaker and no room behind anyone — the stack itself is the subject.

## When to use / when not to

Use it when:

- the speech explains something **by inside or by parts**: body, organ, hand, machine, engine, building, terrain, recipe, package;
- one object can carry the whole explanation and the narration names its parts in order;
- the payoff is the reassembly: everything returns to its place in reverse order at the end.

Avoid it when:

- the speech needs a talking head, screens, people reacting or locations that change (`vox`, `narrado`, `reacao`);
- the parts cannot be drawn as registered layers from one source image or one generated set;
- the correct answer needs several unrelated objects at once (use `circuito` for a system board, `impacto` for an argument).

## Signature moves

1. **The stack on frame 0.** The closed object sits centred on textured paper, caption lands on its first spoken words. No title card, no speaker.
2. **Lift on the word.** When the narration names the outer part, that layer lifts with a slight rotation and drifts toward a corner, scale up ~8%, contact shadow softening as it leaves. The layer beneath was there all along — no cut, no fade.
3. **Peel / window (optional mains).** A `peel` part curls away from one corner (`clip-path` polygon animated in stepped targets); a `window` part opens a hand-drawn window onto the layer beneath. Use at most one of each per stack.
4. **Exploded hold.** Lifted layers hover near the object (not off-screen) while the narration lists the inner parts; a paper label tied to each part appears on its word.
5. **Stamp on the key part.** The word that matters gets a rotated paper stamp (serif caps on a torn card) landing with a small punch, after the layer that carries it is revealed.
6. **Reverse reassembly.** In the final third every lifted layer returns in exact reverse order, rotation and shadow settling back; the closed object from frame 0 is restored before the CTA. This return is the payoff — never end on the exploded view.
7. **Boil edge (the print feel).** Layer edges use a torn/sewn clip-path and the whole stack breathes 1–2 px at a slow boil cadence (stepped keyframes, seeded — never `Math.random`). The boil is texture, not deformation: silhouettes do not wobble more than ~3 px.

## Frame and layout

Canvas 1080×1920, 30 fps. One registered stack, centred; captions below it; nothing competes with the object.

```
y 0–260      paper margin (atmosphere only)
y 300–560    hook caption zone (serif, dark ink on paper) — only in the first seconds
y 460–1380   THE STACK: every layer shares centre (540, ~900) and the same width
y 1420–1580  captions (word-by-word serif block)
y > 1620     atmosphere only (Reels UI lives here)
```

- Safe area: the stack and every label stay inside x 80–1000, y 270–1620. Lifted layers may bleed toward a corner but their part must remain identifiable; if a lift needs to leave the frame, keep its label pinned near the stack.
- Shadow discipline: one soft shadow per layer, same direction (down-right), deepening while the layer is seated and flattening as it lifts. Two light directions in one stack reads as a paste-up error.

## Palette and typography

| Role | Hex |
|---|---|
| Paper | `#e9e4d8` (texture image or flat + grain overlay) |
| Ink (captions, labels) | `#1a1712` |
| Accent (the one saturated part/stamp) | `#b8432f` (brick red) — exactly one accent per stack |
| Layer tones | desaturated neighbours of the object as shot; inner layers slightly warmer |

Fonts: **Instrument Serif Italic** for captions and key words (same family as `vox`, installed by `setup.sh`); **Geist** 700 small caps for part labels. Body text under 44 px does not exist in this style: labels are 48–56 px, stamps 64–84 px.

## Caption system

Serif revealed word by word on the paper (dark ink, no scrim), key word of the line set big with a blur-in — the `vox` caption grammar, kept because it reads as print. Contrasts: ink `#1a1712` on paper `#e9e4d8` ≈ 12:1. Nothing is shown before it is spoken; a part label appears **on its noun**, never before.

## Beats schema (`beats.json`)

```json
{
  "paper": "gen/papel.png",
  "stack": {
    "cx": 540, "cy": 920, "width": 780,
    "parts": [
      {"id": "pele", "src": "gen/pele.png", "label": "PELE",
       "lift_at": ["pele", 0], "lift_to": [180, -240], "lift_rot": -10, "hold": true},
      {"id": "musculo", "src": "gen/musculo.png", "label": "MÚSCULO",
       "lift_at": ["músculo", 0], "lift_to": [-200, 120], "lift_rot": 8}
    ],
    "stamp": {"at": ["núcleo", 0], "text": "O NÚCLEO", "x": 540, "y": 1260, "rot": -4}
  },
  "big": [["núcleo", 0]],
  "music": {"main": "music:955", "drop": 0.0, "gain_db": -1},
  "allowed_numbers": [],
  "max_duration": 75
}
```

- `parts` are ordered **outside → inside**. Every part image is the same subject at the same size/crop (registered); the build asserts identical dimensions.
- `lift_at` is a spoken token `[token, after_seconds]` (or seconds). `return` is automatic: parts reassemble in reverse order during the last `return_span` seconds before `voice_end` (default: the final 25% of the speech, minimum 2.5 s).
- `hold: true` = the layer hovers near the stack (exploded view); otherwise it drifts toward its corner and stays visible at reduced opacity.
- Optional per part: `"mech": "lift" | "peel" | "window"`, `"enter": "drop" | "fade"`.
- `stamp` lands once, after its token; `big` sets key words huge in the caption block.
- Every number on screen must be spoken or listed in `allowed_numbers` with the reason in DESIGN.md.

## Scene grammar (one stack per video; vary the mechanics)

| Beat | What happens |
|---|---|
| Hook (0–3 s) | Closed stack, push-in 1.03 → 1.06; caption sets the question |
| Outer part named | Outer layer lifts on the word; label appears tied to it |
| Inner parts listed | Each lift on its noun; exploded view accumulates; one stamp on the key part |
| The mechanism | One `peel` or `window` on the part being explained, held while it is described |
| Turn | Camera punch to 1.12 on the answer word; caption key word big |
| Reassembly | Layers return in reverse order, settling into the frame-0 stack |
| CTA | Closed object small in a paper card; handle + Follow pill (museum-label grammar from `vox`) |

Rules: one object, one stack, one accent. A second stack in the same video is a second video. If the speech changes subject, cut to a new stack only after the previous one has reassembled.

## Transitions and motion vocabulary

- Lift: `y`/`x` to the target offset, `rotation` to `lift_rot`, `scale 1 → 1.08`, 0.7–0.9 s `power3.inOut`, shadow flattens (`opacity .35 → .12`, blur up). Stepped "stop-motion" feel: ease `steps(1)` is **not** available in GSAP tweens — approximate the 7 qps mechanics with `power2.inOut` plus the boil overlay; do not fake it with many tiny tweens.
- Peel: `clip-path` polygon from full quad to a collapsed corner over 0.8 s on the spoken verb.
- Window: an inset torn `clip-path` grows from a point to the window rect; the layer beneath shows through.
- Return: reverse order, 0.55 s `power2.out` each, staggered 0.12 s, landing exactly on the closed stack.
- Boil: CSS keyframe jitter (±1.5 px translate, 0.35 s steps(2) alternate) on the stack wrapper only — never on captions.

## Sound design

| Action | Category | gain_db | length |
|---|---|---|---|
| Layer lifts | `page_turn` (vary variant) | −27 | 0.5 |
| Peel / window | `swipe` | −28 | 0.6 |
| Stamp lands | `stamp` | −20 | 0.3 |
| Part settles on return | `pop` | −26 | 0.25 |
| Punch on the answer | `bass_impact` (in a gap) | −22 | 0.5 |
| CTA tap / following | `mouse_click` / `success_chime` | −20 / −27 | — |

**Music:** `music:955` (soft piano) at −1 dB under the voice for explanatory narration; `music:167` for mechanical/process subjects. One music bed, no silence gaps inside the speech; a 0.3 s duck before the stamp.

## CTA design inside the style

The reassembled object shrinks into a taped paper card (tape corners, slight rotation), the subject name in serif under it, `@handle` + Follow pill that fills on the tap — the museum-label grammar of `vox`, warmed into paper. Hold ≥ 4.5 s total (voice_end → duration) so the CTA gate passes.

## Implementation notes

- Build order in the page: paper background → stack wrapper (`#stack`, boil class) → parts bottom-to-top (`<img>` registered at the same centre/size) → labels → stamp → captions → CTA card → grain/vignette overlays.
- Registration is a build-time assert: all part images must share `(w, h)`; a mismatch fails `produce` with the offending file named. Generate the layer set from **one source** (photo differences, one 3D render pass per layer, or one generated image edited in place) — never independent images per layer.
- Real people/named subjects: licensed real photo only, never a generated likeness. Record every source and licence in DESIGN.md.
- Captions live in the plan exactly as rendered (`plan["captions"]`); keep `max_duration` declared for >70 s speeches.

## Pitfalls (from the prototype)

- **Static `z-index` does not survive the seeked render.** The render seeks frame after frame in order, so a layer that starts on top and lifts keeps painting on top even after it has moved away (the first prototypes showed the innermost disc permanently in front in the MP4 while previews looked right). Rule: assign the seated order with increasing `z-index` (innermost highest), then **tween** each veil to `zIndex:95` with a `set` at time 0 so it outranks the stack while lifting. Verify on frames extracted from the rendered MP4 (`ffmpeg -ss`), never from previews alone.
- **Labels are siblings, not children, of the parts.** A label inside a part div inherits the part's stacking context and gets covered when the layer beneath moves; pin labels in a top layer (z-index 95+) anchored to each part's lifted home.
- **Unregistered layers are instantly visible.** A few px of drift between layers reads as a printing error; verify with a difference overlay before `produce`, not from the preview sheet.
- **Two accents fight.** The stamp is the only saturated element besides the key part; if the object already has a brand colour, the stamp goes neutral ink.
- **Lifting without returning breaks the payoff.** If the speech ends before the return span, lengthen the last sentence's hold — do not skip the reassembly.
- **Small labels vanish.** A part label under 48 px or outside x 80–1000 fails the contact-sheet review; pin it to the part, not to the corner.
- **Boil on captions.** The jitter wrapper wraps the stack only; text that boils reads as a render bug.

## Variations (so it does not become a template)

- Paper → dark charcoal board with light ink (buildings, engines at night).
- Lift → peel as the main mechanic for flat subjects (maps, soil, pages).
- Stamp → hand-drawn circle drawn on the key part (DrawSVG) instead of a paper stamp.
- Exploded hold skipped for fast lists; reassembly carries the ending alone.
