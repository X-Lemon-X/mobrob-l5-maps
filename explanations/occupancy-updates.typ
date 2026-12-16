// How the two occupancy grid updates work (beam- and cell-oriented).
// Build: typst compile explanations/occupancy-updates.typ

#set document(title: "How the occupancy grid updates work")
#set page(paper: "a4", margin: (x: 2.2cm, y: 2.4cm), numbering: "1")
#set text(size: 10.5pt)
#set par(justify: true)
#set heading(numbering: "1.")
#show heading.where(level: 1): it => block(above: 1.6em, below: 0.9em, it)
#show raw.where(block: false): box.with(fill: luma(242), inset: (x: 2pt), outset: (y: 2pt), radius: 2pt)

#let note(body) = block(
  fill: rgb("#eef4fa"), inset: 10pt, radius: 4pt, width: 100%, stroke: (left: 2pt + rgb("#1f4e79")), body,
)
#let algo(title, body) = block(
  fill: luma(246), inset: 10pt, radius: 4pt, width: 100%,
  [*#title* #v(0.3em) #body],
)

// ---------- drawing helpers: one small scene, drawn for both updates ----------
#let cell = 0.40cm
#let free-col = rgb("#cfe3f5")
#let hit-col = rgb("#c0392b")
#let beam-col = rgb("#1f4e79")
#let nx = 16
#let ny = 13
#let rx = 0.5 // robot position, in cells
#let ry = 6.5
#let wall-x = 13.7 // a straight wall the scanner sees
#let beam-step = 8 // deg between beams; exaggerated so the gaps are visible
#let beam-angles = range(-24, 25, step: beam-step)
#let measured(a) = (wall-x - rx) / calc.cos(a * 1deg)
#let to-pt(x, y) = (x * cell, (ny - y) * cell)
#let cell-of(x, y) = (int(calc.floor(x)), int(calc.floor(y)))

#let beam-mode-cells() = {
  let free = ()
  let hit = ()
  for a in beam-angles {
    let z = measured(a)
    hit.push(cell-of(rx + z * calc.cos(a * 1deg), ry + z * calc.sin(a * 1deg)))
    let s = 0.0
    while s < z {
      let c = cell-of(rx + s * calc.cos(a * 1deg), ry + s * calc.sin(a * 1deg))
      if c not in free { free.push(c) }
      s += 0.5 // half a cell, like SAMPLES_PER_CELL = 2
    }
  }
  (free.filter(c => c not in hit), hit)
}

#let cell-mode-cells() = {
  let free = ()
  let hit = ()
  for i in range(nx) {
    for j in range(ny) {
      let dx = i + 0.5 - rx
      let dy = j + 0.5 - ry
      let r = calc.sqrt(dx * dx + dy * dy)
      let k = int(calc.round((calc.atan2(dx, dy).deg() - beam-angles.first()) / beam-step))
      if k >= 0 and k < beam-angles.len() {
        let z = measured(beam-angles.at(k))
        if calc.abs(r - z) <= 0.5 { hit.push((i, j)) } else if r < z { free.push((i, j)) }
      }
    }
  }
  (free, hit)
}

#let scene(cells, wedges: false) = box(width: nx * cell, height: ny * cell, clip: true, {
  let (free, hit) = cells
  let square(c, fill) = place(
    dx: c.at(0) * cell, dy: (ny - 1 - c.at(1)) * cell,
    rect(width: cell, height: cell, fill: fill, stroke: none),
  )
  for c in free { square(c, free-col) }
  for c in hit { square(c, hit-col) }
  for i in range(nx + 1) {
    place(line(start: (i * cell, 0pt), end: (i * cell, ny * cell), stroke: 0.25pt + luma(185)))
  }
  for j in range(ny + 1) {
    place(line(start: (0pt, j * cell), end: (nx * cell, j * cell), stroke: 0.25pt + luma(185)))
  }
  place(line(start: to-pt(wall-x, 0), end: to-pt(wall-x, ny), stroke: 1.4pt + luma(60)))
  if wedges {
    for a in beam-angles {
      for edge in (a - beam-step / 2, a + beam-step / 2) {
        let length = measured(edge) + 1
        place(line(
          start: to-pt(rx, ry),
          end: to-pt(rx + length * calc.cos(edge * 1deg), ry + length * calc.sin(edge * 1deg)),
          stroke: (paint: luma(110), thickness: 0.4pt, dash: "dashed"),
        ))
      }
    }
  }
  for a in beam-angles {
    let z = measured(a)
    place(line(
      start: to-pt(rx, ry),
      end: to-pt(rx + z * calc.cos(a * 1deg), ry + z * calc.sin(a * 1deg)),
      stroke: 0.8pt + beam-col,
    ))
  }
  place(dx: rx * cell - 3pt, dy: (ny - ry) * cell - 3pt, circle(radius: 3pt, fill: black))
})

#let legend = {
  let swatch(fill) = box(width: 8pt, height: 8pt, fill: fill, baseline: 1pt)
  set text(size: 9pt)
  [#swatch(free-col) free (gets $l_"free"$) #h(1em) #swatch(hit-col) occupied (gets $l_"occ"$)
    #h(1em) #box(width: 14pt, line(length: 14pt, stroke: 0.8pt + beam-col), baseline: -3pt) beam
    #h(1em) #box(width: 14pt, line(length: 14pt, stroke: 1.4pt + luma(60)), baseline: -3pt) wall]
}

// ------------------------------------ document ------------------------------------

#align(center)[
  #text(size: 18pt, weight: "bold")[How the occupancy grid updates work]
  #v(0.2em)
  #text(size: 11pt, fill: luma(80))[Beam-oriented and cell-oriented updates in `mobrob_mapping`]
]
#v(1em)

The mapper builds a map from laser scans taken at known poses. The map is a grid of square
cells, 5 cm each. Every cell holds one number: how sure we are that something is there. This
note explains what that number is, how one scan changes it, and the two ways of deciding which
cells a scan says something about: walking along each beam (*beam-oriented*) and asking each
cell which beam covers it (*cell-oriented*).

= The probability in each cell

== Occupied or free, and how sure

Each cell $m_i$ is either occupied or free. We never know which for certain, so we keep a
probability $p(m_i | z_(1:t))$: how likely the cell is occupied, given all scans $z_1 ... z_t$
so far. At the start nothing is known, so every cell is at $p = 0.5$.

Two assumptions keep this simple, and both are standard for occupancy grids:
- *Cells are independent.* Each cell is updated on its own, as if its neighbours did not exist.
- *The world does not move.* A wall seen once is assumed to still be there later.

== Log-odds: turning Bayes' rule into a sum

Updating a probability with Bayes' rule after every scan means multiplying and normalising.
The grid stores the *log-odds* instead:

$ L = ln frac(p, 1 - p) quad <==> quad p = frac(1, 1 + e^(-L)) $

With log-odds, the Bayes update for one cell is just an addition:

$ L_t = L_(t-1) + underbrace(ln frac(p(m_i | z_t), 1 - p(m_i | z_t)), "what this scan says") - underbrace(L_0, "prior") $

The prior is $p = 0.5$, so $L_0 = ln 1 = 0$ and drops out. What a scan says about a cell is
given by the *inverse sensor model*: a cell the beam passed through is probably free, the cell
where the beam ended is probably occupied, and every other cell gets no information. In our
code that is three possible numbers:

#align(center, table(
  columns: 4,
  align: (left, center, center, left),
  stroke: none,
  inset: (x: 8pt, y: 5pt),
  table.hline(),
  table.header([*Cell*], [*$p$ used*], [*Log-odds added*], [*Setting*]),
  table.hline(stroke: 0.5pt),
  [beam ended here], [0.70], [$l_"occ" = +0.85$], [`p_occ`],
  [beam passed through], [0.35], [$l_"free" = -0.62$], [`p_free`],
  [anything else], [0.50], [$0$ (nothing added)], [],
  table.hline(),
))

So one scan is: add $+0.85$ to every occupied cell, add $-0.62$ to every free cell, done. This
is `OccupancyGrid.update` in `occupancy_grid.py`, and it is the same for both update types.
The two types only differ in *which* cells end up in the free and occupied lists.

== A cell over several scans

#align(center, table(
  columns: 4,
  align: center,
  stroke: none,
  inset: (x: 10pt, y: 4pt),
  table.hline(),
  table.header([*Scans seen so far*], [*$L$*], [*$p$*], [*Shown in RViz*]),
  table.hline(stroke: 0.5pt),
  [none], [0], [0.50], [unknown (−1)],
  [1 hit], [+0.85], [0.70], [70],
  [2 hits], [+1.69], [0.84], [84],
  [3 hits], [+2.54], [0.93], [93],
  [1 hit, then 1 pass-through], [+0.23], [0.56], [56],
  [3 pass-throughs], [−1.86], [0.13], [13],
  table.hline(),
))

Two choices are visible here:
- $|l_"free"| < l_"occ"$, so one stray pass-through cannot erase a wall: a hit followed by a
  pass-through still leaves the cell above 0.5. Thin walls, which a beam may just miss, survive.
- $L$ is *clamped* to $plus.minus 5$, which means $p$ stays between 0.007 and 0.993 (`clamp`).
  Without the clamp a wall seen for minutes would need minutes of pass-throughs to disappear.
  With it, about 9 pass-throughs turn a "sure" wall back to free, so the map can still change.

A cell whose $L$ is exactly 0 has never been seen and is published as −1 (unknown). Anything
else is published as $p$ in percent (`to_occupancy_percent`).

#note[*Each cell changes at most once per scan.* Both updates first collect the free and
occupied cells as lists of unique indices, then add. A cell crossed by ten beams of one scan
still gets $l_"free"$ once, not ten times, so cells close to the robot (where beams bunch
together) do not become "free" ten times faster than cells far away.]

= What one beam tells us

Before either update looks at cells, every beam is sorted into one of four cases
(`beam_lengths` in `occupancy_grid.py`, shared by both updates so they cannot disagree):

#align(center, table(
  columns: 3,
  align: (left, left, left),
  stroke: none,
  inset: (x: 8pt, y: 5pt),
  table.hline(),
  table.header([*Reading $z$*], [*Free up to*], [*Hit at the end?*]),
  table.hline(stroke: 0.5pt),
  [`range_min` $<= z <=$ `range_max`], [$z$], [yes],
  [$z >$ `range_max`], [`range_max`], [no: too far to trust the end point],
  [$z = infinity$ (no return)], [nothing, or `range_max` if `free_on_no_return`], [no],
  [$z <$ `range_min`], [nothing: it is the robot's own body], [no],
  table.hline(),
))

The result per beam is a *length* (how far it clears cells) and a yes/no for *ends in a hit*.
Our settings use `range_min` = 0.8 m, `range_max` = 12 m and ignore `inf` readings, because in
our scan converter an `inf` means "nothing in the height band", not "the space is free".

= Beam-oriented update: walk along each beam

#algo[Beam-oriented update, for one scan (`_beam_oriented_cells`)][
  + For each beam $k$, its direction in the map is $theta + theta_k$ (robot heading plus beam
    angle).
  + *Hit cells:* the cell containing the end point $(x + z_k cos(theta + theta_k),
    y + z_k sin(theta + theta_k))$, for every beam that ends in a hit.
  + *Passed cells:* put sample points along the beam every 2.5 cm (half a cell), from the
    scanner to the beam's length, and take the cells they fall in.
  + *Free cells* = passed cells minus hit cells (if any beam ended in a cell, that cell is
    occupied for this scan, even if another beam passed through it).
  + Add $l_"free"$ to the free cells and $l_"occ"$ to the hit cells.
]

All beams are done at once with numpy: a table of beams × sample distances, with the samples
past each beam's end masked out. Sampling every half cell instead of using Bresenham's line
algorithm is simpler and vectorises well. Its only cost is that a ray just touching the
corner of a cell may skip it.

#figure(
  scene(beam-mode-cells()),
  caption: [Beam-oriented update on a toy scene: 7 beams, 8° apart, hitting a wall. Each beam is
    a line of zero width, so only the cells it crosses change. Far from the robot the beams
    spread apart and the cells between them, and most of the wall, stay unknown.],
)
#align(center, legend)

== The gaps between beams

The assignment allows treating each beam as a line of zero width, and this update does exactly
that. The price is gaps. Two neighbouring beams $Delta theta$ apart are $r Delta theta$ apart at
distance $r$. Our scanner has $Delta theta = 0.5° = 0.0087$ rad:

#align(center, table(
  columns: 3,
  align: center,
  stroke: none,
  inset: (x: 10pt, y: 4pt),
  table.hline(),
  table.header([*Distance $r$*], [*Gap $r Delta theta$*], [*In 5 cm cells*]),
  table.hline(stroke: 0.5pt),
  [1 m], [0.9 cm], [0.2],
  [5 m], [4.4 cm], [0.9],
  [12 m], [10.5 cm], [2.1],
  table.hline(),
))

Beyond about $0.05 slash 0.0087 approx 5.7$ m the gap is wider than a cell, so cells start being
skipped. A far wall appears as a dotted line in one scan and only fills in as the robot moves
and sees it from other places.

= Cell-oriented update: each cell finds its beam

This is the inverse range sensor model from Thrun, Burgard and Fox, _Probabilistic Robotics_,
chapter 9. Instead of walking out from the robot along beams, it goes over the cells near the
robot and asks, for each one: which beam covers you, and what did that beam measure?

#algo[Cell-oriented update, for one scan (`cell_oriented_cells` in `cell_update.py`)][
  + Take every cell in the square of half side `range_max` around the scanner (clipped to the
    map). With 12 m and 5 cm cells that is $480 times 480 approx 230 thin 000$ cells, whatever
    the number of beams.
  + For each cell centre $(x_i, y_i)$ compute its distance and its bearing relative to the
    scanner's heading:
    $ r = sqrt((x_i - x)^2 + (y_i - y)^2), quad phi = op("atan2")(y_i - y, x_i - x) - theta $
  + The *covering beam* is the beam whose angle is closest to $phi$:
    $ k = op("round")((phi - theta_"min") / (Delta theta)) $
    wrapped around one full turn. If beam $k$ does not exist in this scan (the cell is outside
    the field of view), the cell is skipped.
  + Compare the cell's distance $r$ with that beam's reading $z_k$ (thickness $alpha$ =
    `hit_thickness_m` = 5 cm):
    $ "cell is" cases(
      "occupied" & "if beam" k "ends in a hit and" |r - z_k| <= alpha / 2,
      "free" & "else if" r < "length of beam" k,
      "unchanged" & "otherwise (behind the hit, or no data)",
    ) $
  + Add $l_"free"$ to the free cells and $l_"occ"$ to the occupied cells.
]

#figure(
  scene(cell-mode-cells(), wedges: true),
  caption: [The same scene with the cell-oriented update. The dashed lines are the borders
    halfway between neighbouring beams: every cell between two dashed lines belongs to the beam
    in the middle. Each beam now covers a wedge that widens with distance, so there are no gaps,
    and the wall is a solid band one cell thick.],
)
#align(center, legend)

== Why it has no gaps

Every cell in the field of view has *some* nearest beam, so every cell is decided by exactly
one beam. The set of cells a beam owns is a wedge (a narrow triangle) with its tip at the
scanner: one cell wide close to the robot, about two cells wide at 12 m. The hit band is the
arc of that wedge at distance $z_k$, which is why the wall comes out solid.

The model in the book has one more condition: a cell is skipped if its bearing is more than
$beta slash 2$ away from the nearest beam ($beta$ = beam width). With the nearest beam, $phi$
is never more than $Delta theta slash 2$ away, so taking $beta = Delta theta$ makes that
condition hold everywhere inside the field of view, and our "beam exists" check covers the
rest.

== A worked example

The scanner is at $(0, 0)$ facing $theta = 0$. Beam $k$ points at $phi = 30°$ and measured
$z_k = 3.00$ m (a hit). Three cells under that beam:

#align(center, table(
  columns: 4,
  align: (center, center, left, left),
  stroke: none,
  inset: (x: 8pt, y: 4pt),
  table.hline(),
  table.header([*Cell distance $r$*], [*$|r - z_k|$*], [*Rule that applies*], [*Result*]),
  table.hline(stroke: 0.5pt),
  [1.20 m], [1.80 m], [$r < 3.00$], [free, $L$ += −0.62],
  [3.02 m], [0.02 m], [$|r - z_k| <= 0.025$], [occupied, $L$ += +0.85],
  [3.40 m], [0.40 m], [behind the wall], [unchanged],
  table.hline(),
))

= The two updates side by side

#align(center, table(
  columns: 3,
  align: (left, left, left),
  stroke: none,
  inset: (x: 8pt, y: 5pt),
  table.hline(),
  table.header([], [*Beam-oriented*], [*Cell-oriented*]),
  table.hline(stroke: 0.5pt),
  [Loops over], [beams, then points along each], [cells near the robot],
  [A beam is], [a line, zero width], [a wedge, widens with distance],
  [Gaps far away], [yes, beyond about 5.7 m], [none],
  [Wall in one scan], [dotted, one cell per beam], [solid band],
  [Work per scan], [grows with beams × range], [fixed, about 230 thousand cells],
  [Code], [`occupancy_grid.py`], [`cell_update.py`],
  table.hline(),
))

On a synthetic test (723 beams 0.5° apart, mostly reading 11 m, plus some `inf` and too-short
readings) the two gave:

#align(center, table(
  columns: 4,
  align: (left, right, right, right),
  stroke: none,
  inset: (x: 10pt, y: 4pt),
  table.hline(),
  table.header([*Update*], [*Free cells*], [*Occupied cells*], [*Time per scan*]),
  table.hline(stroke: 0.5pt),
  [beam], [114 569], [660], [25 ms],
  [cell], [138 738], [1 265], [14 ms],
  table.hline(),
))

They agree where both say something: 97% of the beam update's occupied cells are also occupied
in the cell update, and only 64 of its free cells disagree (at the edge of the wall band). The
cell update covers about 20% more free cells and twice the wall cells, and was faster, because
it does a fixed amount of work with no sorting of duplicate cells. Both fit in the 50 ms
between scans at 20 Hz. These timings come from one run on one machine; the node logs the real
"ms per update" every 5 s.

= Settings

All in `mobrob_mapping/config/mapper.yaml`:

#align(center, table(
  columns: 3,
  align: (left, left, left),
  stroke: none,
  inset: (x: 8pt, y: 4pt),
  table.hline(),
  table.header([*Parameter*], [*Value*], [*Meaning*]),
  table.hline(stroke: 0.5pt),
  [`update_mode`], [`beam`], [`beam` or `cell`: which update to run],
  [`resolution`], [0.05 m], [cell size],
  [`p_occ`], [0.7], [$l_"occ" = +0.85$ for the cell where a beam ended],
  [`p_free`], [0.35], [$l_"free" = -0.62$ for a cell a beam passed through],
  [`clamp`], [5.0], [$|L| <= 5$, so the map can still change],
  [`range_max`], [12 m], [beams clear cells up to here; longer readings give no hit],
  [`free_on_no_return`], [`false`], [`inf` readings are ignored],
  [`hit_thickness_m`], [0.05 m], [cell update: depth $alpha$ of the occupied band],
  table.hline(),
))
