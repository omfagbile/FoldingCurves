# FoldingCurves

A collection of tools for visualising & analysing folding curves.

This repository accompanies my Undergraduate Research Support Scheme (URSS) project titled “The Hausdorff dimension of the boundaries of self-avoiding plane-filling square-grid folding curves” conducted at the University of Warwick under the supervision of Dr Helena Verrill.

## Features

- **Jupyter notebook:** The main notebook `Boundaries of square-grid folding curves.ipynb` explains the underlying theory, new results, and demonstrates code implementation.
- **Python library (foldingcurves/):** Core functions to generate and analyze folding curves.
- **Output folder:** Contains generated images and data from analyses.
- **manim_dragon.py**: used manim to create paper folding animations (see [example](https://x.com/omfagbile/status/1979325997788156007)). See manim documentation for usage details.


## Reproduce the revised manuscript (December 2026)

The boundary calculations are independent of graphics. They require only
NumPy; importing `foldingcurves.squaregrid` does **not** import turtle, Tk,
or canvasvg, or open a window. The sign convention is that `+` turns
clockwise and `-` turns anticlockwise, as in *Dimension and rigidity of
square-grid folding boundaries* (O. M. Fagbile, revised December 2026).

### Installation and checks

From the repository root, using CPython 3.12 (tested with NumPy 2.3.5):

```sh
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m foldingcurves.reproduce --depth 5 > reproduction.json
```

On Linux, to explicitly remove display settings:

```sh
env -u DISPLAY -u WAYLAND_DISPLAY python -m unittest discover -s tests -v
env -u DISPLAY -u WAYLAND_DISPLAY python -m foldingcurves.reproduce --example II --depth 40
```

The JSON command calculates the ordered substitutions, six- and four-type
matrices, rooted reachable classes, exact path counts, spectral radii,
Hausdorff dimensions and critical-measure classifications for the seven
examples. Use `--example dragon`, `--example symmetric-five` or
`--example I` through `--example V` to select an example.

### Programmatic use

```python
from foldingcurves.squaregrid import FoldingSequence
from foldingcurves.analysis import rooted_path_counts, spectral_radius

f = FoldingSequence("++--+-+---+-++-++-+---++")  # manuscript word I
B6 = f.boundary_six_type_matrix()  # R, r, L, l, S, s
M = f.boundary_counting_matrix()  # A={R,l}, B={L,r}, C={S}, D={s}
print(f.boundary_rules())
print(M)
print(rooted_path_counts(M, 5))  # (3125, 57853, 57853, 57853)
print(spectral_radius(M, root=0), spectral_radius(M, root=1))  # 5, 7
```

Rows are sources and columns are targets; parallel edges count as separate
occurrences. The four-class quotient checks `B6 @ J == J @ M`;
`membership_matrix()` returns J. This is an exact **counting** quotient,
not a four-type geometric IFS. The existing
`boundary_morphism_adjacency_matrix()` retains its four-class convention
and optional representative subset; use `boundary_six_type_matrix()` for
the actual six-letter matrix (not a six-letter argument to the legacy method).
Counts use arbitrary-precision integers and depth zero counts the empty
path. For the radii, the code uses strongly connected blocks to avoid
spurious splitting of repeated eigenvalues in reducible matrices.

### Expected results

The following are computed from the sign strings, checked against the
paper's substitutions, and tested independently by half-step cancellation
and actual exposed diamond sides at depths 0–3.

| Example | Radius A | Radius B | Dimension A | Dimension B | N_A(5) | N_B(5) | Critical measure A / B |
|---|---:|---:|---:|---:|---:|---:|---|
| Heighway dragon | 1.695621 | 1.695621 | 1.523627 | 1.523627 | 15 | 10 | finite / finite |
| Symmetric five-fold | 3 | 3 | 1.365212 | 1.365212 | 243 | 243 | finite / finite |
| I (R25-556) | 5 | 7 | 1 | 1.209062 | 3125 | 57853 | finite / finite |
| II (R16-59) | 4 | 4 | 1 | 1 | 2958 | 2617 | infinite / infinite |
| III (R16-21) | 4 | 4 | 1 | 1 | 1024 | 7737 | finite / infinite |
| IV (R9-4) | 3 | 3 | 1 | 1 | 243 | 485 | finite / finite |
| V (R9-5) | 3 | 3 | 1 | 1 | 243 | 243 | finite / finite |

Here critical measure is Hausdorff measure at each side's own dimension,
and finite means finite and positive. The whole boundary uses the larger
of the two rooted radii. The suite also checks the paper's residue test
for edge partition, reversal/reflection orientations of IV, the five-fold
perimeters, and word II's exact normalized path count recurrence through
depth 40. The catalogue identifiers match the paper's Arndt–Handl attribution.

Dimensions and measure labels **use** the manuscript's theorems under its
self-avoidance and plane-filling hypotheses. The code does not establish
the hypotheses for arbitrary input, prove the limiting geometry or the
tube asymptotics, or compute Hausdorff measure numerically. Radii are
floating-point approximations; the component comparison uses a tolerance
of 1e-9, so near ties for new examples require exact analysis.

### Optional drawings

Existing calls to `FoldingSequence.turtledraw_foldingcurve`,
`draw_sqauregrid_word` (historical spelling), `draw_midgrid_word`, and
`save_canvas_svg` are retained. The corrected alias `draw_squaregrid_word`
is also available. Install canvasvg separately, and ensure your Python has
Tk support and a graphical display (on Linux a virtual X display works):

```sh
python -m pip install canvasvg
```

```python
from foldingcurves.squaregrid import FoldingSequence
FoldingSequence("+").turtledraw_foldingcurve(
    5, filename="dragon.svg", draw_boundary=True)
```

To exercise actual SVG export on a machine with a display, run
`FOLDINGCURVES_GUI_SMOKE=1 python -m unittest discover -s tests -v`.
On a headless Linux machine with Xvfb installed, use
`FOLDINGCURVES_GUI_SMOKE=1 xvfb-run -a python -m unittest discover -s tests -v`.
The default test suite uses a mocked turtle/canvasvg backend to verify
drawing calls and lazy initialization. Real display export was not tested
in the headless reproduction environment.

## Nice pictures

![Graph directed construction of the boundary of Heighway's dragon](output/example1/graph-direct%20construction%20of%20Heighway's%20dragon%20boundary.jpg)

![](output/example2/graph-direct%20construction.jpg)

![](output/example4/graph-directed_construction.jpg)
