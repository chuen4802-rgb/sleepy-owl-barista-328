# NOTES — sleepy-owl-barista-328

Competition: u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db
"Brewed to Perfection: A Sleepy Owl Barista's First Latte Art" (program/v1,
1024x1024 PNG/JPEG <= 1MiB at /output/entry.png).

## Composition options considered

1. **Owl behind counter, cup foreground right (chosen).** Owl big at
   center-left, pitcher mid-frame, oversized cup lower-right so the wonky
   heart is large enough to be the comedy payoff. Morning cafe told with
   three quiet props: arched sunrise window, pendant lamp, chalk menu board
   (lines/dots only, no text), plus a shelf of spare cups.
2. Top-down cup with owl peeking over the rim — heart would be biggest, but
   apron, pouring action and half-closed eye all get squeezed; rejected.
3. Side profile owl pouring — loses the two-eye sleepy expression, which is
   the charm; rejected.

## Key choices / iterations (each rendered and eyeballed)

- Sleepiness: left eyelid past halfway (only a crescent + pupil shows),
  right lid drooping, under-eye bags, drooping lashes, pupils locked
  down-right on the cup; brows softened from angry bars to drooping curves;
  tiny tongue-tip of concentration under the beak.
- Messy feathers: v1 long striped capsules read as sticks, v2 tapered
  spikes read as a crown; final = short soft uneven tufts + one bent-over
  feather + one flopped ear tuft.
- Apron: teal bib with cream pinstripes, coral stitched heart (drawn
  straight, wonk=0, as a foil to the latte heart), waist tie band, pocket with
  spoon and towel. Neck strap removed — every routing crossed the face or
  read as raised arms; strap buttons on the bib corners imply it.
- Wonky heart: parametric heart deformed (left lobe fattened x1.18, right
  lobe squeezed x0.55 and dropped, tip bent right), squashed 0.52 for cup
  perspective; escaped milk blob, crema bubbles, and a drip down the cup
  front sell the "first attempt" joke.
- Milk stream given a soft tan shadow edge so the white thread reads
  against the pale wall; steam as smooth sampled S-curves (v2 zigzag
  read as lightning).

## Technique

Pure stdlib. 2x supersampled RGB buffer, scanline ellipse/polygon/capsule
primitives, box downsample, PNG via struct+zlib. Fully deterministic
(no randomness); verified identical sha256 across runs.
