"""mechanical/J-9106 — detailing of timber joints and floors in earthquakes (Eurocode 8)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..loads._en_seismic import en1998_1
from ._common import missing

CALC_ID = "mechanical/J-9106"


def _formula(v, ctx):
    out, uses = {}, []
    if v["bolt_diameter"] is not None:
        out["bolt_use"] = v["bolt_diameter"] / 16.0
        if v["connectors"] == "no":
            uses.append(out["bolt_use"])
            if v["bolt_diameter"] >= 16.0:
                ctx.warn("large_bolts", "Bolts and dowels of 16 mm or more need timber connectors (8.5.2).")
    if v["joint_shear_stress"] is not None:
        if v["shear_strength"] is None:
            raise missing(CALC_ID, "the shear stress needs shear_strength.", "Give the design shear strength.")
        out["joint_use"] = 1.3 * v["joint_shear_stress"] / v["shear_strength"]
        uses.append(out["joint_use"])
        if out["joint_use"] > 1.0 + 1e-9:
            ctx.warn("brittle_joint", "The carpentry joint can fail in shear, which is brittle (8.6).")
    if v["joist_depth"] is not None:
        if v["joist_width"] is None:
            raise missing(CALC_ID, "the joists need their width.", "Give joist_width.")
        out["joist_ratio"] = v["joist_depth"] / v["joist_width"]
        if v["blocking"] == "no":
            uses.append(out["joist_ratio"] / 4.0)
            if out["joist_ratio"] >= 4.0:
                ctx.warn("slender_joists", "Joists four times as deep as wide need blocking (8.5.3).")
    if v["nail_spacing"] is not None:
        spacing = v["nail_spacing"]
        if v["ground_acceleration"] * v["soil_factor"] >= 0.2 * (1.0 - 1e-9):
            spacing = min(spacing, max(0.75 * spacing, v["least_nail_spacing"] or 0.0))
        out["reduced_spacing"] = spacing
    if not out:
        raise missing(CALC_ID, "nothing to check.", "Give a bolt, a joint, joists or nails.")
    if uses:
        out["utilization"] = max(uses)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Detailing of timber joints and floors in earthquakes (Eurocode 8)",
        version="1.0.0",
        summary="Checks bolts, carpentry joints, joists and the nails of floor sheets of a dissipative timber building against the earthquake rules of Eurocode 8.",
        keywords=(
            "seismic detailing",
            "carpentry joint",
            "diaphragm nails",
            "dissipative zone",
            "抗震构造",
            "榫卯",
            "楼盖钉间距",
            "耗能区",
            "EN 1998-1",
            "Eurocode 8",
            "timber",
            "木结构",
        ),
        inputs=(
            Param("ground_acceleration", "Design ground acceleration a_g over g.", symbol="α", hard_min=0.0),
            Param(
                "soil_factor",
                "Soil factor.",
                symbol="S",
                required=False,
                default=1.0,
                default_reason="rock",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolt_diameter",
                "Largest bolt or dowel in joints of timber with timber or steel.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "connectors",
                "These bolts sit in timber connectors.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="plain bolts",
            ),
            Param(
                "joint_shear_stress",
                "Design shear stress in a carpentry joint.",
                unit="MPa",
                symbol="τ_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Design shear strength of its timber.",
                unit="MPa",
                symbol="f_v,d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joist_width",
                "Width of the floor joists.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "joist_depth",
                "Depth of the floor joists.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "blocking",
                "Blocking between the joists over their full depth.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="joists without blocking",
            ),
            Param(
                "nail_spacing",
                "Spacing of the sheet nails from the design for gravity and wind.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "least_nail_spacing",
                "Least spacing that EN 1995-1-1 allows for these nails.",
                unit="mm",
                symbol="s_min",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("bolt_use", "Diameter over 16 mm.", "1", "u_d"),
            Output("joint_use", "Shear stress with the factor 1.3 over the strength.", "1", "u_v"),
            Output("joist_ratio", "Depth over width of the joists.", "1", "r_h"),
            Output("reduced_spacing", "Spacing of the nails where the floor is interrupted.", "mm", "s_r"),
        ),
        formulas=(
            "d < 16 mm, unless with connectors",
            "u_v = 1.3·τ_d/f_v,d ≤ 1",
            "h/b < 4 without blocking",
            "s_r = max(0.75·s, s_min) if α·S ≥ 0.2",
        ),
        assumptions=("Items that are left out are not checked.",),
        limitations=(
            "Follows EN 1998-1:2004, 8.5 and 8.6. A National Annex and a second generation of the standard can differ.",
            "In the floor sheets the increases of 1.2 for nails at the edges and 1.5 for their spacing on staggered sheets must not be used.",
            "Dowels, smooth nails and staples need something that holds them against pulling out, and tension across the grain needs plates against splitting.",
            "Other members and joints need enough overstrength over the parts that yield, above all anchor ties and the joints of floors with walls. The standard gives no number.",
        ),
        sources=(
            en1998_1(
                "8.5.2, 8.5.3 and 8.6",
                "Diameter of 16 mm, ratio of 4, 25 % closer nails and the factor 1.3 for carpentry joints.",
            ),
        ),
        related=(
            "mechanical/J-9105",
            "mechanical/J-8111",
            "mechanical/J-8201",
        ),
        formula=_formula,
    )
)
