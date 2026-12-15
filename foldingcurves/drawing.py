"""Optional turtle/SVG rendering; no GUI or canvasvg imports until drawing."""

import io
from contextlib import redirect_stdout, redirect_stderr
import numpy as np


def _turtle():
    import turtle
    return turtle


def _drawing_screen():
    """Create (or reuse) turtle's default screen only when requested."""
    screen = _turtle().Screen()
    screen._root.withdraw()
    return screen


# Helpers for drawing
ANGLE_90 = 90
FONTNAME = "Times New Roman"
FONTTYPE = "normal"
FONTSIZE = 12

# Helper to quietly save SVG (suppress stdout/stderr)
def save_canvas_svg(filename: str, reset_after: bool = True):
    import canvasvg

    t = _drawing_screen()
    t.update()
    buf_out, buf_err = io.StringIO(), io.StringIO()
    with redirect_stdout(buf_out), redirect_stderr(buf_err):
        canvasvg.saveall(filename, t.getcanvas())
    if reset_after:
        t.clear()

def _turtle_turn_right(radius: float, angle: float = 90.0) -> None:
    """
    Turn right by `angle` degrees. If `radius > 0`, draw a clockwise arc
    of that radius and extent instead of a sharp turn.
    """
    if radius and radius > 0:
        _turtle().circle(-radius, extent=angle)  # clockwise arc
    else:
        _turtle().right(angle)

def _turtle_turn_left(radius: float, angle: float = 90.0) -> None:
    """
    Turn left by `angle` degrees. If `radius > 0`, draw a counterclockwise arc
    of that radius and extent instead of a sharp turn.
    """
    if radius and radius > 0:
        _turtle().circle(radius, extent=angle)   # counterclockwise arc
    else:
        _turtle().left(angle)

def draw_sqauregrid_word(word: str,
                                step: float,
                                initial_angle: float = 0.0,
                                rounded_corners: float = 0.2,
                                pen_colour: str = "black",
                                pen_width: float = 2.5,
                                arrow_head: bool = True,
                                label: bool = False) -> None:
    """Axis-aligned: 'A'/'B' forward, '+' right 90°, '-' left 90°."""
    _drawing_screen()
    turtle = _turtle()
    turtle.tracer(0)         # no per-move repaint
    turtle.ht()              # hide turtle
    turtle.pencolor(pen_colour)
    turtle.pensize(pen_width)
    turtle.penup(); turtle.home(); turtle.setheading(initial_angle); turtle.pendown()

    radius = rounded_corners * step

    turtle.forward(radius)
    for ch in word:
        if ch == "A":
            turtle.forward(0.5 * (step - 2*radius))
            if label:
                turtle.write(ch, align = "center", font = (FONTNAME, FONTSIZE, FONTTYPE))
            turtle.forward(0.5 * (step - 2*radius))
        if ch == "B":
            turtle.forward(0.5 * (step - 2*radius))
            if label:
                turtle.write(ch, align = "right", font = (FONTNAME, FONTSIZE, FONTTYPE))
            turtle.forward(0.5 * (step - 2*radius))
        elif ch == "+":
            if label:
                turtle.write(ch, align="left", font = (FONTNAME, FONTSIZE, FONTTYPE))
            _turtle_turn_right(radius=radius, angle=ANGLE_90)
        elif ch == "-":
            if label:
                turtle.write(ch, align="left", font = (FONTNAME, FONTSIZE, FONTTYPE))
            _turtle_turn_left(radius=radius, angle=ANGLE_90)

    turtle.forward(radius)

    if arrow_head:
        turtle.st()


def draw_midgrid_word(word: str,
                             step: float,
                             initial_angle: float,
                             rounded_corners: float = 0.2,
                             pen_colour: str = "black",
                             pen_width: float = 2.5,
                             arrow_head: bool = False,
                             label: bool = False) -> None:
    """
    Draw curve of word over {R,r,L,l,S,s}
    R / r  = half-step, right turn 90°, half-step;  L / l = half-step, left turn 90°, half-step; S/s = full step.
    Each diagonal segment has length √2 * step.
    """
    _drawing_screen()
    turtle = _turtle()
    turtle.tracer(0)         # no per-move repaint
    turtle.ht()              # hide turtle
    turtle.pencolor(pen_colour)
    turtle.pensize(pen_width)
    turtle.penup(); turtle.home(); turtle.setheading(initial_angle); turtle.pendown()

    full = step * np.sqrt(2.0)
    half = 0.5 * full
    radius =  rounded_corners * full

    # initial half step

    # interior
    for ch in word:
        if ch in ("R", "r"):
            turtle.forward(half-radius)
            if label:
                turtle.write(ch, font = (FONTNAME, FONTSIZE, FONTTYPE))
            _turtle_turn_right(radius=radius, angle=ANGLE_90)
            turtle.forward(half-radius)
        elif ch in ("L", "l"):
            turtle.forward(half-radius)
            if label:
                turtle.write(ch, font = (FONTNAME, FONTSIZE, FONTTYPE))
            _turtle_turn_left(radius=radius, angle=ANGLE_90)
            turtle.forward(half-radius)
        elif ch in ("S", "s"):
            turtle.forward(0.5*full)
            if label:
                turtle.write(ch, font = (FONTNAME, FONTSIZE, FONTTYPE))
            turtle.forward(0.5*full)

    if arrow_head:
        turtle.st()
