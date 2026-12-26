"""mechanical/Y-2503 — largest chip thickness in hobbing (Hoffmeister)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import HOBBING_EQ

CALC_ID = "mechanical/Y-2503"


def _formula(v, ctx):
    module, tilt = v["module"], math.radians(v["helix_angle"])
    steps = v["gashes"] / v["starts"]
    thickness = (
        4.9
        * module
        * v["teeth"] ** (9.25e-3 * tilt - 0.542)
        * math.exp(-0.015 * (tilt + v["profile_shift"]))
        * (v["hob_diameter"] / (2.0 * module)) ** (-8.25e-3 * tilt - 0.225)
        * steps**-0.877
        * (v["axial_feed"] / module) ** 0.511
        * (v["depth"] / module) ** 0.319
    )
    out = {"chip_thickness": thickness, "effective_gashes": steps}
    if v["target_thickness"] is not None:
        out["allowed_feed"] = v["axial_feed"] * (v["target_thickness"] / thickness) ** (1.0 / 0.511)
        if out["allowed_feed"] < v["axial_feed"]:
            ctx.warn("chip_too_thick", "The chip is thicker than allowed: lower the feed to allowed_feed.")
    if v["depth"] > 3.5 * module:
        ctx.warn("deep_cut", "The depth is more than 3.5 modules; a gear is usually cut to about 2.25 modules.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Largest chip thickness in hobbing (Hoffmeister)",
        version="1.0.0",
        summary="Largest chip thickness at the tip of a hob after the equation of Hoffmeister, and the axial feed that keeps it at a chosen limit.",
        keywords=(
            "hobbing",
            "chip thickness",
            "Hoffmeister",
            "axial feed",
            "gear cutting",
            "滚齿",
            "切屑厚度",
            "轴向进给",
            "滚刀",
        ),
        inputs=(
            Param("module", "Normal module.", unit="mm", symbol="m_n", hard_min=0.0, hard_min_exclusive=True),
            Param("teeth", "Number of teeth of the gear.", symbol="z_2", hard_min=1.0, whole=True),
            Param(
                "helix_angle",
                "Helix angle of the gear.",
                unit="deg",
                symbol="β",
                required=False,
                default=0.0,
                default_reason="spur gear",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "profile_shift",
                "Profile shift coefficient.",
                symbol="x",
                required=False,
                default=0.0,
                default_reason="no profile shift",
                hard_max=2.0,
                hard_min=-1.0,
            ),
            Param(
                "hob_diameter",
                "Tip diameter of the hob.",
                unit="mm",
                symbol="d_a0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("gashes", "Number of gashes of the hob.", symbol="n_i", hard_min=1.0, whole=True),
            Param(
                "starts",
                "Number of starts of the hob.",
                symbol="z_0",
                required=False,
                default=1.0,
                default_reason="single start hob",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "axial_feed",
                "Axial feed per turn of the gear.",
                unit="mm/rev",
                symbol="f_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("depth", "Depth of the cut.", unit="mm", symbol="T", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "target_thickness",
                "Chip thickness that is allowed.",
                unit="mm",
                symbol="h_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("chip_thickness", "Largest chip thickness at the tip.", "mm", "h_x"),
            Output("effective_gashes", "Gashes per start.", "1", "i"),
            Output("allowed_feed", "Axial feed at the allowed chip thickness.", "mm/rev", "f_x"),
        ),
        formulas=(
            "i = n_i/z_0",
            "h_x = 4.9·m_n·z_2^(0.00925·β − 0.542)·e^(−0.015·β)·e^(−0.015·x)·(d_a0/(2·m_n))^(−0.00825·β − 0.225)·i^−0.877·(f_a/m_n)^0.511·(T/m_n)^0.319",
            "f_x = f_a·(h_t/h_x)^(1/0.511)",
        ),
        assumptions=(
            "The hob cuts at full depth and is fed along the axis of the gear.",
            "The helix angle goes into the equation in radians, as the source says.",
        ),
        limitations=(
            "The equation is a fit to simulated cuts and does not hold for the entry of the hob or for radial infeed.",
            "The source gives no range of validity.",
        ),
        sources=(HOBBING_EQ,),
        related=(
            "mechanical/Y-2501",
            "mechanical/Y-2505",
            "mechanical/Y-2101",
        ),
        formula=_formula,
    )
)
