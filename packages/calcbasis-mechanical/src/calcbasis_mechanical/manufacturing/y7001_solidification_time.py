"""mechanical/Y-7001 — casting modulus and solidification time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import COOLING, cylinder_surface, need, reject_unused, round_area, scope_error

CALC_ID = "mechanical/Y-7001"


FIELDS = {
    "block": ("length", "width", "thickness"),
    "cylinder": ("length", "diameter"),
    "ball": ("diameter",),
    "own": ("own_volume", "own_surface"),
}


def _formula(v, ctx):
    shape = v["shape"]
    used = FIELDS[shape]
    need(CALC_ID, v, used, f"the shape {shape}")
    every = {name for names in FIELDS.values() for name in names}
    reject_unused(CALC_ID, v, tuple(sorted(every - set(used))), f"the shape {shape}")
    if shape == "own":
        volume, surface = v["own_volume"], v["own_surface"]
    elif shape == "block":
        a, b, c = v["length"] / 10.0, v["width"] / 10.0, v["thickness"] / 10.0
        volume, surface = a * b * c, 2.0 * (a * b + b * c + a * c)
    elif shape == "cylinder":
        d, length = v["diameter"] / 10.0, v["length"] / 10.0
        volume, surface = round_area(d) * length, cylinder_surface(d, length)
    else:
        d = v["diameter"] / 10.0
        volume, surface = math.pi * d**3 / 6.0, math.pi * d**2
    if volume**2 * 36.0 * math.pi > surface**3 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "no body has so little surface for its volume.", "A ball has the least surface.")
    cooling = surface - v["covered_surface"]
    if cooling <= 0.0:
        raise scope_error(CALC_ID, "no surface is left that cools.", "Lower covered_surface.")
    modulus = volume / cooling
    if v["mold_constant"] is not None:
        reject_unused(CALC_ID, v, ("trial_modulus", "trial_time"), "a given mould constant")
        constant = v["mold_constant"]
    else:
        need(CALC_ID, v, ("trial_modulus", "trial_time"), "a time without mold_constant")
        constant = v["trial_time"] / v["trial_modulus"] ** 2
    return {
        "volume": volume,
        "cooling_surface": cooling,
        "modulus": modulus,
        "time": constant * modulus**2,
        "used_constant": constant,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Casting modulus and solidification time",
        version="1.0.0",
        summary="Volume, cooling surface and modulus of a block, a cylinder, a ball or a shape with known volume and surface, and the time to freeze from the mould constant or from a trial casting.",
        keywords=(
            "Chvorinov",
            "solidification time",
            "casting modulus",
            "mould constant",
            "mold constant",
            "凝固时间",
            "铸件模数",
            "铸型常数",
        ),
        inputs=(
            Param("shape", "Shape of the casting.", kind="choice", choices=("block", "cylinder", "ball", "own")),
            Param(
                "length",
                "Length of the block or the cylinder.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the block.",
                unit="mm",
                symbol="W",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Thickness of the block.",
                unit="mm",
                symbol="T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diameter",
                "Diameter of the cylinder or the ball.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "own_volume",
                "Volume of another shape.",
                unit="cm**3",
                symbol="V_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "own_surface",
                "Whole surface of another shape.",
                unit="cm**2",
                symbol="A_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "covered_surface",
                "Surface that does not cool, such as the joint with a riser.",
                unit="cm**2",
                symbol="A_n",
                required=False,
                default=0.0,
                default_reason="all surfaces cool",
                hard_min=0.0,
            ),
            Param(
                "mold_constant",
                "Mould constant B in t = B·M².",
                unit="min/cm**2",
                symbol="B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "trial_modulus",
                "Modulus of a trial casting in the same metal and sand.",
                unit="cm",
                symbol="M_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "trial_time",
                "Time to freeze of the trial casting.",
                unit="min",
                symbol="t_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("volume", "Volume.", "cm**3", "V"),
            Output("cooling_surface", "Surface that cools.", "cm**2", "A"),
            Output("modulus", "Modulus.", "cm", "M"),
            Output("time", "Time to freeze.", "min", "t_s"),
            Output("used_constant", "Mould constant used.", "min/cm**2", "B_u"),
        ),
        formulas=(
            "M = V/A",
            "t_s = B_u·M²",
            "B_u = t_1/M_1² (from a trial casting)",
        ),
        assumptions=(
            "The mould is thick and stays cool at its outside.",
            "The heat flows straight into the mould; corners and curves are not corrected.",
        ),
        limitations=(
            "The mould constant holds for one metal, sand and pouring temperature.",
            "For thin castings and metal moulds the heat transfer at the surface governs and the time goes with the modulus and not with its square.",
        ),
        sources=(COOLING,),
        related=(
            "mechanical/Y-7005",
            "mechanical/Y-7003",
            "mechanical/H-2201",
        ),
        formula=_formula,
    )
)
