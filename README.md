# Founder Shorts: Motion Style System

![Founder Shorts style system](assets/00-hero.png)

A reusable editing system for 30 to 60 second vertical shorts cut from long-form talks: a talking head, plus an animated visual for every sentence. It covers 5 layouts, 24 visuals, 4 caption treatments and one pure black and white palette.

Reverse-engineered from a study of a dozen founder-interview shorts, then rebuilt on a pure black, monochrome palette. All images in this repo are original illustrations; no frames from source videos are included.

**Contents:** [Core idea](#core-idea) · [Palette](#1-palette) · [Type](#2-type) · [Layouts](#3-layouts) · [Visual library](#4-visual-library) · [Captions](#5-captions) · [Motion](#6-motion) · [Story structure](#7-story-structure) · [Picking the clip](#8-picking-the-clip) · [Editing brief template](#9-editing-brief-template) · [Build notes](#10-build-notes-after-effects--premiere-pro)

---

## Core idea

- The speaker stays on screen the whole time. A visual above him explains every sentence.
- Visuals morph inside their container instead of cutting. Hard cuts happen only when the concept changes.
- Light is rationed. Soft white carries everything, pure white with a glow marks the answer, and one strong bloom lands on the payoff.
- The story opens on a specific number and closes the loop on the same object it introduced.

**Why it works:** the human anchor never leaves, so the visuals can change every 3 to 6 seconds without the viewer losing the thread. Strict light rationing on pure black makes the one highlighted moment land, and closing on the opening object makes a clip pulled from long-form feel complete.

---

## 1. Palette

![Palette and type](assets/02-palette-type.png)

Pure black, no hue. Emphasis comes from **brightness and glow**, not color.

| Role | Hex | Use |
|---|---|---|
| Background | `#000000` | Everywhere. No gradients, no tint. |
| Card top | `#141414` | Card gradient start (layout A) |
| Card bottom | `#050505` | Card gradient end |
| Title bar | `#1F1F1F` | Block behind title-card words |
| Line grey | `#2B2B2B` | Card borders; grid is white at 4.5% |
| Dim ink | `#FFFFFF` at 38% | Inactive caption words, faint data lines |
| Particle grey | `#D9D9D9` | Stipple fills, dots, crowds, globes |
| Ink | `#E8E8E8` | Soft white for all text and lines |
| Pure white + glow | `#FFFFFF` | The answer, active UI, line heads |
| Bloom | `#FFFFFF` glow | The payoff only, once per reel |

The same tokens are in [`tokens/palette.json`](tokens/palette.json). Change them there and in `tools/render_diagrams.py` to re-theme everything.

**Rationing rules**
- Three brightness levels do the work of color: dim (38%), soft white (`#E8E8E8`) and pure white with glow.
- Only one element at a time gets pure white with glow. That's how the viewer knows where to look.
- The strong bloom is used once per reel, on the payoff. If it shows up twice, the payoff loses its weight.
- Spotlights and the glow behind the speaker are white at 7 to 16% opacity, never more. The black must stay black.

---

## 2. Type

| Role | Font | Substitutes |
|---|---|---|
| Running captions, labels, UI text | Montserrat SemiBold / Bold | Poppins |
| Idea lockups, emotional words, handwriting | Instrument Serif Italic | Editorial New Italic, Playfair Display Italic |
| Number lockups, hard claims | Inter ExtraBold | SF Pro Display Bold |
| Quote cards, text interludes | Playfair Display ExtraBold, all caps | Bodoni Moda Bold |
| Title cards | Inter ExtraBold Italic on a Highlight bar | Barlow Condensed ExtraBold Italic |

**Rule:** serif italic for ideas, bold sans for numbers, serif caps for statements, Montserrat for everything that runs.

---

## 3. Layouts

![Layouts](assets/01-layouts.png)

Choose the layout from the **source footage**, not the topic. Visuals, captions and palette stay the same in all five.

| Layout | Source footage | Build |
|---|---|---|
| **A. Panel split** | Studio interview, clean background | Speaker cut out onto pure black with a faint white radial glow (7%). Rounded near-black card (x 28, y 184, 1024 x 600 at 1080 x 1920) above, line-art strip above the card, caption at y ~880. |
| **B. Dark stage** | Studio interview lit dark | No card. Visuals float in the top half under a soft white spotlight (16%). Grade the speaker footage down so it blends into `#000000`. |
| **C. Event split** | Stage talk, podcast, panel | Hard split at 50%. Graphics on top, raw footage untouched below, a 2px white rule on the seam, caption just above it. |
| **D. Selfie band** | Phone or webcam recording | Keep the room. A dark band covers the top ~36% and fades into the footage. Visual inside the band, caption just above the head. |
| **E. Text interlude** | Any | 1 to 2 seconds. Full-frame speaker, one huge serif caps word over the chest, small running caption under it. Use 1 to 2 times per reel. |

---

## 4. Visual library

![Visual library](assets/04-visual-library.png)

One visual per sentence. Pick by what the speaker is saying. Each visual works inside a card (layout A) or floating on the dark stage (layouts B to D).

| # | Visual | Use when the speaker says... | Animation |
|---|---|---|---|
| 01 | Plateau / breakout | stuck, ceiling, breakthrough | Many faint lines rise and flatten at one value; one bright line breaks out. Glowing comet head. |
| 02 | Growth bars | revenue, deals, scale over time | Bars grow left to right, last bar in pure white, a dashed trend line draws over them. |
| 03 | Tall vs tiny | "you vs the top", gaps | Tiny white bar appears, then the tall pure-white bar grows. Number lockup beside it. |
| 04 | Two paths, one goal | fast vs slow route | Two curves draw toward one glowing endpoint, dots per step, labels per path. |
| 05 | Half reveal | "half the reason", percentages | Marker draws the circle, stippled half fills, side label morphs. |
| 06 | Cause-effect chain | if A, then B, then C | Columns fill left to right with x10 tags and arrows. |
| 07 | Signal waveforms | saying vs thinking vs doing | Two noisy waves, then a bright step line that actually climbs. |
| 08 | Vertical gauge | ambition, level, threshold | Ruler draws on, markers slide to their values. |
| 09 | Rolling counter | ages, years, counts | Serif number rolls up (24 to 25), previous value fades. |
| 10 | Particle globe / map | the world, markets, scale | Dots assemble into a sphere or map and slowly rotate. |
| 11 | Crowd grid | everybody, the audience | Dot-people fill row by row; a serif word lands above. |
| 12 | Particle funnel to logo | filtering, selection, institutions | Particles fall and narrow into a glowing logo tile. |
| 13 | 3D device stage | apps, tools, the internet | Laptop and phone under a spotlight; slow push-in; screen content animates. |
| 14 | UI mock + notes | comments, feedback, self-critique | Blurred comments panel; notes card slides in beside it. |
| 15 | Chat box + toggle | AI tools, easy vs hard | Prompt types into the box; toggle slides to the chosen side. |
| 16 | Story object | "I sat down and wrote..." | Board or notebook; question writes on, underline draws, bullets type in. |
| 17 | Framed footage | film clips, news, people | Clip plays inside a thin white rounded frame; people cropped into circles. |
| 18 | Line-art icon strip | scene setting | Thin white buildings, desks, devices and people draw on above every visual. One object drawn brighter than the rest. |
| 19 | Quote card | the whole sentence is the point | Serif caps, key words white, rest dim, one word in pure white with a glow. Words reveal in groups. |
| 20 | Title card | naming a concept, chapter breaks | Italic bold words on highlight bars, staggered; faint large symbol behind. |
| 21 | Callback + answer | the realization | Return to the story object; old notes wipe; the answer is written in pure white and circled. |
| 22 | Full-frame payoff | the last line | Text over a dot crowd; the one bloom moment of the reel. |
| 23 | Big number stat | years, sizes, revenue | Number counts up in bold sans, unit smaller, thin white rule underneath. |
| 24 | Glowing growth curve | a skill or market taking off | Curve draws with a faint white fill under it; serif word top left. |

**End card:** the creator's own brand image plus "Follow for more" with a short white underline. Build one per client; don't reuse another creator's.

---

## 5. Captions

![Captions](assets/03-captions.png)

| Treatment | When | Spec (1080 x 1920) |
|---|---|---|
| **A. Running caption** | Default, most of the reel | One line of 2 to 5 words, Montserrat SemiBold ~38px. The full phrase is visible: the spoken word is white and underlined, the rest dim ink. No pop, no bounce, no boxes. |
| **B. Idea lockup** | The key line of a beat | Setup line (Montserrat 40px) / one serif italic word (~240px) / tail line. Words fade and blur up, 6 to 8 frames each. |
| **C. Number lockup** | A number or hard claim | Same structure, Inter ExtraBold number (~180px). |
| **D. Statement card** | The whole sentence matters | Playfair caps block, key words white, rest dim, one glowing word. Replaces the visual for that beat. |

**Hook variant:** for the first ~8 seconds, show single words that alternate Montserrat Bold and serif italic, to set the rhythm.

**Limit:** one lockup or statement card per beat. If everything is big, nothing lands.

---

## 6. Motion

- **Write-on:** every line, underline and stroke draws on (Trim Paths). Shapes don't just fade in.
- **Morph, don't cut:** a visual dims and the next one draws over it in the same container. Hard cut only on a new concept.
- **Easing:** ease in-out, 12 to 20 frames per move at 25fps. No bounce, no overshoot.
- **Bloom:** every line head and key point gets a soft white glow.
- **Particles:** assemble on entry, disperse on exit, about 20 frames each way.
- **3D objects:** slow push-in (5 to 8% over the beat) under a soft white top spotlight.
- **Pace:** a new visual every 3 to 6 seconds, timed to sentences, not words.
- **Speaker:** cut between angles at sentence breaks, with 5 to 10% punch-ins on lockup lines.

---

## 7. Story structure

![Story structure](assets/05-story-structure.png)

| Beat | Time (35s cut) | Content | Typical visual |
|---|---|---|---|
| 1. Hook | 0 to 4s | Specific number plus the problem | Plateau, big number, title card |
| 2. Method | 4 to 12s | What they did about it | Story object appears |
| 3. Reframe | 12 to 19s | Honest critique or comparison | Two paths, tall vs tiny, UI mock, half reveal |
| 4. Insight | 19 to 27s | The realization, said plainly | Cause-effect chain plus the big lockup |
| 5. Callback | 27 to 31s | The answer | Same story object, answer written in and circled |
| 6. Payoff | 31 to 33.5s | One-line takeaway | Full-frame payoff, the bloom moment |
| 7. End card | 33.5 to 35s | Brand plus follow | Client end card |

---

## 8. Picking the clip

1. Transcribe the full video with timestamps.
2. Find a self-contained arc: specific problem > what they did > realization > payoff. It must make sense without earlier context.
3. Keep only sentences you can draw. Every line needs a noun or number that maps to a visual in the library.
4. Pick one story object to open and close on. If the speaker never names one, use a graph that returns at the end.
5. Cut to 30 to 40 seconds by removing filler, repeats and side stories. Keep the natural pause before the insight line.

---

## 9. Editing brief template

```
Source: [long-form title / file]   Source in-out: [00:00:00 - 00:00:00]
Layout: [A panel / B dark stage / C event split / D selfie band]
Target length: [30-40s]            Format: 9:16, 1080x1920, 25fps
Story object: [board / notebook / graph]
End card: [file]                   Palette: [pure black default / overrides]

| Beat | Source TC | Line (verbatim) | Caption (A/B/C/D) | Lockup word | Visual # | Icon strip |
|------|-----------|-----------------|-------------------|-------------|----------|------------|
| Hook |           |                 |                   |             |          |            |
| ...  |           |                 |                   |             |          |            |

Flags: [missing footage, unclear audio, claims to verify]
```

---

## 10. Build notes (After Effects / Premiere Pro)

- **Comp:** 1080 x 1920, 25fps. Build one precomp per beat for the card (1024 x 600) so morphs stay inside one parent.
- **Background:** solid `#000000`, plus a large feathered white ellipse at 7% opacity behind the speaker.
- **Card:** a rounded rectangle (radius 32) with a gradient from `#141414` to `#050505`, a 1px white stroke at 16%, a 56px white grid at 4.5%, and a white outer glow at about 6%.
- **Speaker cutout (A):** Roto Brush, or a background-removal pass before the edit.
- **Running captions:** a text layer with an animator (Fill Color to dim ink) and a Range Selector based on Words, keyed per word. The underline is a shape layer that follows the active word. In Premiere, build it once as a Motion Graphics Template.
- **Lockups:** three text layers (setup, big word, tail), each with an Opacity + Blur animator per word.
- **Highlight bars:** a solid in `#1F1F1F` behind each title-card line, with its scale X animated from 0 to 100 a few frames before the text.
- **Stipple:** Fractal Noise (high contrast, small scale) as a luma matte over `#D9D9D9`, or a tiled dot PNG.
- **Bloom:** duplicate the layer, add Gaussian Blur (20 to 40), and set it to Add.
- **Particles:** Trapcode Particular or Stardust, with dot size 1 to 3px, `#D9D9D9` at 25 to 90% opacity.

---

## Regenerating the images

The images in `assets/` are rendered from HTML with `tools/render_diagrams.py`. Palette tokens sit at the top of the script.

```bash
pip install playwright && python -m playwright install chromium
mkdir fonts && cd fonts
npm pack @fontsource/montserrat @fontsource/instrument-serif @fontsource/inter @fontsource/playfair-display
for f in *.tgz; do tar xzf "$f" && mv package "${f%%-[0-9]*}"; done && cd ..
FONTS_DIR=./fonts python tools/render_diagrams.py assets
```

Render a single sheet: `python tools/render_diagrams.py assets 04-visual-library`
