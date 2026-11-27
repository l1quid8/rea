# Claude.app — mouse-touch background REA

Source (read-only, not extracted from app.asar):
`/Applications/Claude.app/Contents/Resources/ion-dist/assets/v1/c9d397622-Ddkc2XHN.js` (35,394 B)
Local copy in this folder is the same installed file, for reference only. Do not redistribute.

## Identity
- Internal key: `code-landing-texture-recent` (localStorage, remembers last 3 looks)
- DOM marker: `e.dataset.landingTexture = "canvas"`, `canvas.dataset.look = <look>`
- Looks (42-char sequences, chosen per visit seed, avoiding recent): `mixed`, `lettered`, `figured`
  e.g. mixed = `ab0cAde1fEgh2iGjk3lHmn4oKpq5rMst6uRvw7xSyz8nT9eW`
- Atlas: 96 printable ASCII + `·`, 16 cols x 6 rows, rasterised once on a 2D canvas
  (`measureText("Mg|")` / `"0"`), uploaded as R8 texture + RGBA8UI ink-box texture.

## Pipeline (WebGL2, `#version 300 es`, low-power, antialias:false, fails on software GL)
1. Wind pass — fullscreen triangle to an offscreen framebuffer at 1x2 samples/cell.
   PCG-hashed value/gradient noise (`noise`/`swirl`, salts 0x51-0x72), 4-octave gusts,
   strands, one long swell per pane, eddies/fine/tiny curl folds.
   Output: r=strength, gb=blow direction, a=calm*shown.
   Calm ellipse thins it behind the centred card: CALM=(250,80) CSS px, CARD_Y=0.45, left=0.3.
2. Glyph pass — `drawArrays(TRIANGLES, 0, 6*cells)`, no buffers. Vertex shader hashes
   cell id (PCG, seed), skips cell if hash >= u_fill (fill=1) or no wind nearby
   (skipUnseen), picks glyph from the look sequence stepping at `u_flick=1.2` per-cell pace,
   emits only the glyph's ink box. Fragment: lights strokes facing the wind
   (`u_friction=0.6`), rest light 0.03, glow tint via smoothstep(0.04,0.3,...).

## Mouse touch (`pe()` tracker + `tapsAt` / `warmthAt` GLSL)
- Listeners on the parent pane: `pointermove` (mouse only), `pointerdown` (button 0,
  ignored on interactive elements), `pointerleave`, `keydown` (just extends budget).
- Move: speed low-pass (tau 80 ms); a wake segment is emitted every >=18 px and >=35 ms,
  max 48 segments, lifetime 2.4 s. Force = stir(1) * smoothstep(speed, 60..800 px/s)
  * len/(len+90); under 0.04 it is dropped — slow drift does nothing.
  Per frame each wake decays exp(-age/0.65), radius grows 50+40*age px.
  In shader, wakes are line segments (not points): `warmth += z*exp(-d^2/r^2)`,
  saturated `1-exp(-1.5*warmth)`. Warmth lights glyphs even with no wind, and adds
  vec2(0.25,0.05)*warm to the wind term. No push, no front — move only "warms".
- Click/tap: max 6 taps, lifetime 3.6 s. Expanding front `620*(1-exp(-age/1.3))` px,
  width 85+60*age, pushes air outward 44*swell px, rings at 130 px wavelength,
  makes roused cells cycle glyphs faster (+6 * tapsAt.w steps) and glow blue.
  Easter egg: every 3rd tap has negative force (-1.15) and the shader divides distance
  by `heart(dir)` — the ripple front is heart-shaped.
- Distortion: hand effects are sampled at `p + 24*noise(p/95)` so ripples are never
  perfect circles.

## Config (object `f`, top of file)
- strength: base dark/light 0.26, cap 0.9, rest 0.03
- surface: fill 1, weight 300 (400 below DPR 1.5), glyphCss 9
- wind: energy 1, friction .6, flick 1.2, lull .5, streak .4, detail .6, edge .75,
  curl .65, wisp .5, tail .35, sweep .3, morph 3, revealS 4
- glow: amount 1, headroom 3, dark [0.1,0.68,1] (the blue in the screenshots), light [0,0.25,1]
- touch: stir 1, ripple 1, slow 60 px/s, fast 800 px/s
- grid: cellCss 6.5 (cell 6.5x13 CSS px), min 24x8, max 21M device px
- per-visit wind (seeded): heading ~18-42 deg (mirrored half the time), speed 42-64,
  gust 380-560 x 120-190 px, bend 60-110 / scale 300-440
- power: 40 ms frames (10 ms while rippling, 83 ms backoff), 180 s budget then settles
  over 8 s, resumes over 3 s on interaction, GPU-stall retry 60 s doubling to 480 s,
  pauses when hidden/unfocused, disabled under prefers-contrast/forced-colors.
