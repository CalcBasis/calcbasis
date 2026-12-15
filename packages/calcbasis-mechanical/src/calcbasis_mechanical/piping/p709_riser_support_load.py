"""mechanical/P-709 — load on the supports of a vertical pipe run."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p703_span_deflection_slope import WEIGHT_PER_LENGTH

CALC_ID = "mechanical/P-709"

STATICS = Source(
    title="Static equilibrium of a vertical pipe run",
    license_status="own_derivation",
    note="The supports of a riser carry its whole weight: distributed weight times height plus concentrated "
    "weights. The axial stress in the wall at a support is the weight carried there divided by the metal "
    "area. Equal sharing between several rigid supports is an assumption, not a result: thermal growth "
    "between two rigid supports shifts load from one to the other, which is why the calculation also reports "
    "the case of one support carrying everything.",
)


def _formula(v, ctx):
    n = v["support_count"]
    if abs(n - round(n)) > 1e-9:
        raise CalcError("invalid_value", "support_count must be a whole number.", hint="Use 1, 2, 3 ...")
    n = int(round(n))
    total = v["weight_per_length"] * v["height"] + (v["concentrated_weight"] or 0.0) * 1e3  # N
    out = {"total_weight": total / 1e3, "load_per_support": total / n / 1e3}
    od, t = v["outside_diameter"], v["wall_thickness"]
    if (od is None) != (t is None):
        raise CalcError(
            "missing_input",
            "outside_diameter and wall_thickness must be given together.",
            hint="Give both to get the axial stress, or neither.",
        )
    if od is not None:
        if 2.0 * t >= od:
            raise CalcError("out_of_scope", "The wall thickness must be less than half the outside diameter.")
        metal = math.pi * (od - t) * t  # mm²
        out["axial_stress"] = total / metal
    if n > 1:
        ctx.warn(
            "load_sharing_assumed",
            f"Equal sharing between {n} supports assumes they all stay in contact. With rigid supports, "
            "thermal growth of the riser can lift it off all but one; design each rigid support for the full "
            f"{total / 1e3:.2f} kN or use spring supports for the others.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Riser support load",
        version="1.0.0",
        summary=(
            "Weight carried by the supports of a vertical pipe run: distributed weight times height plus "
            "valves and other concentrated weights, shared between the supports, and the axial stress this "
            "puts in the pipe wall when one support carries it all."
        ),
        keywords=(
            "riser support load",
            "vertical pipe support",
            "riser clamp load",
            "pipe riser weight",
            "axial stress from weight",
            "立管支承载荷",
            "立管支架",
            "立管管卡荷载",
        ),
        inputs=(
            Param(
                WEIGHT_PER_LENGTH.name,
                "Total weight per unit length: pipe metal plus contents plus insulation and cladding "
                "(mechanical/P-105 gives the pipe and water weights). Use the water-filled weight for the "
                "hydrotest case.",
                unit="N/m",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height of the vertical run carried by these supports.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "concentrated_weight",
                "Sum of concentrated weights on the run: valves, flanges, and the share of connected "
                "horizontal pipe that hangs on the riser. Optional.",
                unit="kN",
                symbol="W_c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "support_count",
                "Number of supports assumed to share the weight equally.",
                symbol="n",
                default=1.0,
                default_reason="one support carrying the whole riser is the safe assumption for rigid supports",
                hard_min=1.0,
                hard_max=100.0,
            ),
            Param(
                "outside_diameter",
                "Outside diameter of the pipe. Optional; with wall_thickness it gives the axial stress.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Wall thickness of the pipe, less corrosion allowance if the corroded condition is checked. Optional.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("load_per_support", "Weight on each support with equal sharing.", "kN", "F_s"),
            Output("total_weight", "Whole weight of the run.", "kN", "W"),
            Output(
                "axial_stress",
                "Axial stress in the pipe wall next to a single support carrying the whole weight: "
                "compressive above a support at the bottom, tensile below one at the top.",
                "MPa",
                "σ_a",
            ),
        ),
        formulas=(
            "W = w·H + W_c",
            "F_s = W/n",
            "σ_a = W/A_m, A_m = π·(D − t)·t",
        ),
        assumptions=(
            "Static weight only; no thermal, wind, seismic or dynamic load.",
            "Supports share the weight equally only if all remain in contact.",
            "The axial stress is the average over the wall section.",
        ),
        limitations=(
            "Local stress in the pipe wall at shear lugs, trunnions or riser clamps is not calculated.",
            "A rigid support at more than one elevation restrains thermal growth; check the expansion "
            "(mechanical/P-601) and the restrained stress (mechanical/P-602).",
            "Compressive buckling of a tall, slender riser supported only at its base is not checked; guides "
            "are needed.",
            "The capacity of clamps, lugs, hanger rods and the structure is taken from their own ratings.",
        ),
        sources=(STATICS,),
        related=("mechanical/P-105", "mechanical/P-701", "mechanical/P-601", "mechanical/P-606"),
        formula=_formula,
    )
)
