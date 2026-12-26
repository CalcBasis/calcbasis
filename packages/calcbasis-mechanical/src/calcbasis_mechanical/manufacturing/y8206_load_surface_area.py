"""mechanical/Y-8206 — surface area of a batch of parts."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import PIECE_AREA, need, one_of, reject_unused, scope_error

CALC_ID = "mechanical/Y-8206"


FIELDS = {"rod": ("diameter",), "ring": ("diameter", "bore"), "plate": ("width", "thickness")}


def _formula(v, ctx):
    shape, length = v["shape"], v["length"]
    used = FIELDS[shape]
    need(CALC_ID, v, used, f"the shape {shape}")
    others = tuple(sorted({n for names in FIELDS.values() for n in names} - set(used)))
    reject_unused(CALC_ID, v, others, f"the shape {shape}")
    if shape == "plate":
        width, thick = v["width"], v["thickness"]
        surface = 2.0 * (length * width + width * thick + length * thick)
        volume = length * width * thick
    else:
        outer, inner = v["diameter"], v["bore"] or 0.0
        if inner >= outer:
            raise scope_error(CALC_ID, "the bore is not smaller than the diameter.", "Check both diameters.")
        surface = math.pi * (outer + inner) * length + 0.5 * math.pi * (outer**2 - inner**2)
        volume = 0.25 * math.pi * (outer**2 - inner**2) * length
    surface *= v["area_factor"] / 100.0
    mass = volume * v["density"] / 1000.0
    out = {"piece_area": surface, "piece_mass": mass, "area_per_mass": 10.0 * surface / mass}
    if v["load_mass"] is not None and v["pieces"] is not None:
        one_of(CALC_ID, v, ("load_mass", "pieces"))
    if v["load_mass"] is not None or v["pieces"] is not None:
        count = v["pieces"] if v["pieces"] is not None else 1000.0 * v["load_mass"] / mass
        out["load_pieces"] = count
        out["load_area"] = count * surface / 100.0
        if v["current_density"] is not None:
            out["load_current"] = v["current_density"] * out["load_area"]
    elif v["current_density"] is not None:
        one_of(CALC_ID, v, ("load_mass", "pieces"))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Surface area of a batch of parts",
        version="1.0.0",
        summary="Surface and mass of one piece and of a load of rods, tubes, discs with a hole or plates, the area per kilogram and the plating current.",
        keywords=(
            "surface area per kg",
            "barrel plating load",
            "batch surface",
            "plating current",
            "零件表面积",
            "滚镀装载量",
            "每公斤表面积",
            "电镀电流",
        ),
        inputs=(
            Param(
                "shape",
                "Shape of the pieces: rod, tube or washer (ring), or plate.",
                kind="choice",
                choices=("rod", "ring", "plate"),
            ),
            Param(
                "diameter",
                "Outer diameter of the rod or the ring.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bore",
                "Inner diameter of the ring.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the rod, the ring or the plate.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the plate.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Thickness of the plate.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the metal.",
                unit="g/cm**3",
                symbol="ρ",
                required=False,
                default=7.85,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area_factor",
                "Real surface over the surface of the simple shape, for threads and knurls.",
                symbol="k_A",
                required=False,
                default=1.0,
                default_reason="smooth",
                hard_min=1.0,
            ),
            Param(
                "load_mass",
                "Mass of the load.",
                unit="kg",
                symbol="m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pieces",
                "Number of pieces, in place of the mass.",
                symbol="n",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "current_density",
                "Current density, to get the current.",
                unit="A/dm**2",
                symbol="j",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("piece_area", "Surface of one piece.", "cm**2", "A_1"),
            Output("piece_mass", "Mass of one piece.", "g", "m_1"),
            Output("area_per_mass", "Surface per mass.", "dm**2/kg", "a_m"),
            Output("load_pieces", "Number of pieces in the load.", "1", "n_l"),
            Output("load_area", "Surface of the load.", "dm**2", "A_l"),
            Output("load_current", "Current for the load.", "A", "I"),
        ),
        formulas=(
            "A_1 = k_A·(π·D·L + π·D²/2) (rod)",
            "A_1 = k_A·(π·(D + d)·L + π·(D² − d²)/2) (ring)",
            "a_m = A_1/m_1, A_l = n_l·A_1, I = j·A_l",
        ),
        assumptions=("The bore of a ring is counted as surface.",),
        limitations=(
            "Deep bores are wetted but hardly plated; for the current count only what the field reaches.",
            "Baking against hydrogen embrittlement follows the plating standard and is not covered.",
        ),
        sources=(PIECE_AREA,),
        related=(
            "mechanical/Y-8202",
            "mechanical/Y-8205",
        ),
        formula=_formula,
    )
)
