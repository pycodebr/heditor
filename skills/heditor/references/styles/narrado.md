---
style: narrado
name: Narrado (faceless narration over real proof)
family: fixed-style
best_for: faceless Reels and paid ads where the voice (the owner's own recording or his cloned voice from an approved script) walks through real material: what an offer unlocks item by item (members area, course covers, bonuses, deadline), a tool or website working step by step, a concept explained with live charts and code, a recommendation shown on its own pages; 40–90 s; organic with a comment CTA or paid with a "Learn more" CTA
reference: created in production (Dec 2026) for an education brand: three approved faceless Reels narrated by the owner's cloned voice (an offer showcase with screen recordings of the members area and cards captured from the sales page, a step-by-step tool walkthrough on captured pages, nine algorithms animated on a live chart); the offer showcase was then turned into a paid ad by swapping only the spoken CTA and the CTA card
---
# Narrado (faceless narration over real proof)

Nobody is on camera. The **voice narrates from frame 0** and the screen shows **the real thing being described, at the moment it is named**: screen recordings of the product inside clean browser windows, cards and panels captured from the real page, the code running, the chart changing, the course cover sliding in. Motion graphics do not decorate; they **point, count and stamp**: a counter that climbs on every item spoken, a label that names what is on screen, a seal that lands on the key condition, a checklist that sums everything up, a deadline that stays pinned on top. The viewer leaves having *seen* what they get, not just heard about it.

The core metaphor: **a guided tour with the lights on**. The narrator is the guide; the screen is the exhibit; every noun has a picture.

Why it works: a cloned or recorded voice removes the recording session, real screens and captured cards are proof that a generated still cannot give, and the counter plus the pinned deadline give a list-shaped speech a sense of accumulation and urgency without inventing anything.

## When to use / when not to

Use it when:
- the speech is a list or a walkthrough whose items exist as screens, pages, files or recordings (an offer and its bonuses, the inside of a members area, an app's features, a tool used step by step, algorithms or concepts that can be drawn as a live chart);
- there is no camera recording, or the person's face adds nothing (the proof is the material);
- the owner approved a script and a cloned voice, or recorded a clean voice-over.

Avoid it when the person's face and presence are the argument (authority formats, `keynote`), for symbolic storytelling without real material (`copy-noir`, `vox`), for a reaction to a post where the speaker should be seen (`reacao`), or when the material cannot be shown (private data that cannot be masked, third-party screens without permission).

## Script shapes that fit (pre-production)

1. **Offer showcase:** hook with the condition and the deadline → "look at everything it unlocks" → one item per sentence, each with its screen → the one condition that exists only in this offer (a regular term crossed out, the better one stamped) → bonuses with their own label and deadline → outside the product (events, libraries) → "same condition as…" + the deadline → CTA.
2. **Tool walkthrough:** what the tool shows that nothing else does → the example on screen → one step per sentence with the camera moving inside the captured page (zoom on the code, on the arrow, on the variable) → the result → CTA.
3. **Concept chain:** "from X to Y in N steps" → a live chart or diagram that changes base and model on each step, the line of code of the step on top, a counter N/N → loop back to the first frame.

Write numbers, acronyms and product names the way they are said in the spoken text sent to the voice; keep the approved spelling in the captions. Prices are never said or shown unless the owner approves them for that piece.

## Signature moves

1. **Pinned context chip** (offers): a rounded chip at the top of the safe area with a pulsing dot and the condition plus deadline ("OFFER · UNTIL 31/12, 11:59 PM"), on screen from the hook to the CTA.
2. **Item counter:** "ITEMS UNLOCKED 00/14" under the chip, with a thin progress bar; each spoken item adds one with a pop sound and a short scale bump. The total must equal the items actually named.
3. **Real screens in windows:** screen recordings cut to 1280×720 (crop out admin bars, account names, producer menus) inside a dark browser window with three dots and a label ("MEMBERS AREA · COURSE NAME"); vertical material (an app, an agent, a phone video) goes inside a phone frame. Windows enter with a short rise and a slight 3D tilt on the word that names them.
4. **Covers and cards as a deck:** course covers jump in one by one on their names; cards captured from the sales page pass like a deck of cards, one per sentence.
5. **Item label:** a two-line label (title + one factual subtitle) that appears with the item and leaves with it.
6. **The stamp:** the one condition worth a seal (lifetime instead of a term, a bonus only until the date): the regular term on a card, a red strike on the word that contrasts it, the seal landing with a flash, a shake and a stamp sound.
7. **Summary list:** before the CTA, every item returns as a two-column checklist with gold checks, entering in a fast cascade.
8. **Deadline clock:** the end date grows on its word, the time on its word, and a year bar fills to the end.
9. **CTA card:** organic: "COMMENT <WORD>" with the word huge; paid: "TAP / Learn more" as a gold pill button, the spoken sentence under it, chevrons falling toward the platform button, the deadline line and the handle. The card holds 4 s after the voice.

## Frame and layout (1080×1920)

```
y 236–302    pinned chip (offers); keep it ≥ 270 when the piece will run as a paid ad
y 318–370    item counter
y 400–1150   the exhibit: window 960×540 (or phone 310×640), covers row, cards (≤ 940 wide), stamps, lists
y 1180–1260  captions, 1 line, ≤ 4 words / 24 characters
y > 1260     atmosphere only (dust, grid, glow)
```

Paid-ad variant: everything critical inside the brand's paid safe area (`../captions-and-layout.md`, Paid-ad variant); move the chip below y 270 and keep the CTA card above the captions.

## Palette and typography

Take the palette from the page or product being shown, so the video looks like the offer: for example navy `#0b1a26` with gold `#edc580` / `#f9e6bd` and ink `#eef3f8` for a premium offer page, or near-black with green for a technical explainer. One accent for the active word, the counter and the seals; red `#ff6b5a` only for the strike and the pulsing dot.

Fonts: Geist (titles 900, labels 700–800, captions 800) and JetBrains Mono (chip, counter, small labels, deadline lines, letter-spacing 2–8 px).

## Caption system

- Groups of up to 4 words / 24 characters, one line at y ~1180, white `#eef3f8` 50 px weight 800; the active word in the accent (gold on navy ≥ 7:1). Hidden while the hook already shows the same words big.
- Every spoken word appears at its start; spelling follows the approved script, not the ASR (colloquial "pra/tá" stay as written).

## Sound design

- Voice first (`voice` mix for organic, `presence` allowed for paid). A steady, slightly epic bed (e.g. Mixkit "Epical Drums", `music:677`), one section change at the summary, fade out in the CTA hold.
- SFX: whoosh when a window opens, pop on every counter item (alternating variants), stamp on the seal, clock tick on the deadline, bass impact on the CTA. Keep them ≥ 20 dB under the voice.

## Implementation notes

- Drive the whole page from one pure function `render(t)` called by a single GSAP tween from 0 to the duration, so any frame renders out of order (Colab segments, previews).
- Look up every beat time from the reviewed words (`rk.finder(words)`), never by hand; items of the counter are the times of their nouns.
- Keep a `FACT_NUMBERS` map of every number that appears on screen with its source and assert in the build that no other number is visible.
- Cut screen recordings with ffmpeg (`crop`, `scale=1280:720`, `fps=30`, `-g 15` for seek-friendly keyframes) in an `assets.sh` that can be re-run.
- Turning an organic version into a paid ad: regenerate or re-record **only the CTA sentence**, splice it in the silence before the old CTA (match loudness, keep the same gap), shift only the CTA words in `words-reviewed.json`, swap the CTA card and keep every other frame identical. Report the paid-safe-area elements the organic layout leaves outside.

## Pitfalls found in production

- A cloned voice reads acronyms as words: spell them for the voice ("I, A") and check the ASR; some engines ignore speed settings, so set the pace in post (atempo 1.10–1.15 to ~3.8 words/s).
- Screen recordings carry private details (account name, admin menu, producer bar): crop them before they reach the composition.
- Counters drift from the speech when an item is added to the script later: derive the total from the item list in the build.
- A CTA card with three lines plus chevrons can collide with the captions at y 1180: measure the block bottom in a preview frame.

## Variations (so it does not become a template)

Change at least two per video: the exhibit device (browser windows, phone, editor, live chart, captured page with a moving camera), the palette source, the counter shape (N/N, progress ring, checklist that fills), the stamp object (seal, strike, ticket, badge), the CTA device and the music.
