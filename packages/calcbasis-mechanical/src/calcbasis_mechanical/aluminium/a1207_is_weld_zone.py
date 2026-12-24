"""mechanical/A-1207 — members with metal softened by welding (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, bad, choice, load, need, positive
from ._is8147 import IS_NOTE, compare, is8147

CALC_ID = "mechanical/A-1207"


def _formula(v, ctx):
    if v["welded_stress"] > v["permissible_stress"] * (1.0 + EPS):
        raise bad("The permissible stress near the weld is above that of the parent metal.", "Check the two stresses.")
    if v["haz_area"] is not None:
        soft = v["haz_area"]
    else:
        soft = v["zone_width"] * need(v, "thickness", "The soft area") * need(v, "directions", "The soft area")
    if soft > v["area"] * (1.0 + EPS):
        raise bad("The softened area is larger than the whole section.", "Check the area and the soft zones.")
    if v["condition"] == "annealed":
        soft = 0.0
        ctx.warn("no_softening", "Alloys in the O or M condition keep their strength after welding.")
    lost = soft * (v["permissible_stress"] - v["welded_stress"]) / v["permissible_stress"]
    left = v["area"] - lost
    out = {
        "haz_area": soft,
        "deduction": lost,
        "effective_area": left,
        "permissible_load": left * v["permissible_stress"] / 1.0e3,
    }
    out["average_stress"] = out["permissible_load"] * 1.0e3 / v["area"]
    compare(ctx, out, v["force"], out["permissible_load"], "force")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium sections softened by welding, permissible load (IS 8147)",
        version="1.0.0",
        summary=(
            "Heat-affected area beside welds, its deduction, and the permissible tensile or shear load of a "
            "welded aluminium section by IS 8147."
        ),
        keywords=(
            "IS 8147 heat affected zone 25 mm",
            "welded aluminium member permissible stress reduction",
            "heat affected zone deduction aluminium tie",
            "铝合金 印标 焊接热影响区 25 mm",
            "铝合金 IS 8147 焊接 面积扣减",
        ),
        inputs=(
            choice(
                "condition",
                "hardened for heat-treated or work-hardened alloys, annealed for the O and M conditions.",
                "hardened",
                "annealed",
                default="hardened",
                default_reason="The common structural alloys are heat-treated.",
            ),
            positive("area", "Area of the section, less holes.", "mm**2", "A"),
            positive(
                "permissible_stress",
                "Permissible stress of the parent metal: axial tension, or shear for a shear check.",
                "MPa",
                "p",
            ),
            positive(
                "welded_stress",
                "Permissible stress near welds for the same kind of stress, table 15 of the code.",
                "MPa",
                "p_w",
            ),
            positive(
                "haz_area",
                "Softened area in the section. Leave out to use the zone width.",
                "mm**2",
                "A_haz",
                required=False,
            ),
            positive("thickness", "Thickness of the metal beside the weld.", "mm", "t", required=False),
            Param(
                "directions",
                (
                    "Number of plate parts that the heat enters: 2 for a lengthwise butt weld, 3 for a tee with "
                    "fillet welds."
                ),
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1,
                hard_max=12,
                required=False,
            ),
            positive(
                "zone_width",
                "Reach of the soft zone from the middle of a butt weld or the root of a fillet weld.",
                "mm",
                "b_haz",
                hard_max=25.0,
                default=25.0,
                default_reason="25 mm by the code; less only if tests show it.",
            ),
            load("force", "Load on the section.", "kN", "P", required=False),
        ),
        outputs=(
            Output("permissible_load", "Permissible load.", "kN", "P_p"),
            Output("effective_area", "Area after the deduction.", "mm**2", "A_e"),
            Output("deduction", "Area lost by softening.", "mm**2", "ΔA"),
            Output("haz_area", "Softened area that counts.", "mm**2", "A_h"),
            Output("average_stress", "Permissible load over the whole area.", "MPa", "p_m"),
            Output("utilization", "Load over permissible load; at most 1.", "1", "U"),
        ),
        formulas=(
            "A_h = A_haz or n·b_haz·t (0 for the O and M conditions)",
            "ΔA = A_h·(p − p_w)/p",
            "A_e = A − ΔA",
            "P_p = A_e·p",
            "p_m = P_p/A, U = P/P_p",
        ),
        assumptions=(
            "Stresses are elastic and come from working loads without load factors.",
            "The section with the largest softened area governs.",
        ),
        limitations=(
            IS_NOTE,
            "Struts follow other rules: see A-2405.",
            "Welds across the whole section soften all of it: enter the whole area as haz_area.",
        ),
        sources=(is8147("9.3.2, 9.3.3 and 8.1.2.1", "Effect of welding."),),
        related=(
            "mechanical/A-1201",
            "mechanical/A-1205",
            "mechanical/A-2405",
            "mechanical/A-6410",
        ),
        formula=_formula,
    )
)
