"""mechanical/G-7673 — falsework post of used steel of unknown grade under axial load and bending, after FHWA-RD-93-032, 2.1.2.2, 2.3.4, 2.3.6 and 2.3.9."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7673"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_PSI = 0.006894757293168


def _formula(v, ctx):
    slender = v["unsupported_length"] / v["radius_of_gyration"]
    if slender > 120.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slenderness is above 120. The guide allows no load on such a post. No result is returned.",
            hint="Brace the post or take one with a larger radius of gyration.",
        )
    share = 1.33 if v["load_group"] == "with_wind" else 1.0
    factor = 1.5 if v["at_traffic_opening"] == "yes" else 1.0
    axial = (16000.0 - 0.38 * slender**2) * _PSI * share
    area = v["area"]
    pressed = factor * v["axial_load"] * 1000.0 / area
    out = {
        "slenderness": slender,
        "axial_stress": pressed,
        "allowable_axial_stress": axial,
        "axial_use": pressed / axial,
    }
    use = pressed / axial
    moment = v["moment"]
    if moment > 0.0:
        needed = ("section_modulus", "depth", "flange_width", "flange_thickness")
        if any(v[name] is None for name in needed):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a moment needs the section modulus, depth and flange size. No result is returned.",
                hint="Give section_modulus, depth, flange_width and flange_thickness.",
            )
        ratio = v["unsupported_length"] * v["depth"] / (v["flange_width"] * v["flange_thickness"])
        allowed = min(12.0e6 / ratio, 22000.0) * _PSI * share
        bent = moment * 1.0e6 / v["section_modulus"]
        use += bent / allowed
        out |= {"bending_stress": bent, "allowable_bending_stress": allowed}
    out |= {"combined_use": use, "allowable_axial_load": axial * area / factor / 1000.0}
    if use > 1.0:
        ctx.warn("overstressed", "The post is overstressed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel falsework post of unknown grade: compression and bending",
        version="1.0.0",
        summary="Allowable axial load and combined stress of a falsework post of used steel whose grade is not known, with the higher load next to open traffic.",
        keywords=(
            "falsework post column allowable load",
            "used steel column unknown grade 16000 - 0.38(L/r)^2",
            "falsework tower leg combined stress",
            "shoring steel post near traffic opening",
            "支架 立柱 钢管 旧钢材 容许荷载",
            "桥梁 现浇支架 钢立柱 压弯",
            "临时支墩 长细比 120",
        ),
        inputs=(
            Param(
                "axial_load", "Axial load of the post without the increase for traffic.", unit="kN", symbol="P", **_POS
            ),
            Param("area", "Area of the section.", unit="mm^2", symbol="A", **_POS),
            Param("unsupported_length", "Unsupported length.", unit="mm", symbol="L", **_POS),
            Param("radius_of_gyration", "Least radius of gyration.", unit="mm", symbol="r", **_POS),
            Param(
                "moment",
                "Bending moment at the same section, with any increase for traffic already in it.",
                unit="kN*m",
                symbol="M",
                default=0.0,
                default_reason="Axial load only.",
                hard_min=0.0,
            ),
            Param(
                "section_modulus",
                "Section modulus on the compression side.",
                unit="mm^3",
                symbol="S",
                required=False,
                **_POS,
            ),
            Param("depth", "Depth of the section.", unit="mm", symbol="d", required=False, **_POS),
            Param("flange_width", "Width of the compression flange.", unit="mm", symbol="b", required=False, **_POS),
            Param(
                "flange_thickness",
                "Thickness of the compression flange.",
                unit="mm",
                symbol="t",
                required=False,
                **_POS,
            ),
            Param(
                "load_group",
                "'with_wind' for load groups III and IV, which allow 133 % of the basic stress.",
                kind="choice",
                choices=("without_wind", "with_wind"),
                default="without_wind",
                default_reason="Load groups I and II.",
            ),
            Param(
                "at_traffic_opening",
                "Whether the post carries falsework over or right beside an open road.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="No traffic near the post.",
            ),
        ),
        outputs=(
            Output("combined_use", "Sum of the axial and bending ratios. At most 1.", "1", "η"),
            Output(
                "allowable_axial_load",
                "Axial load that the post carries without bending, before the increase for traffic.",
                "kN",
                "P_a",
            ),
            Output("slenderness", "Slenderness of the post.", "1", "L/r"),
            Output("axial_stress", "Axial stress, with the increase for traffic.", "MPa", "f_a"),
            Output("allowable_axial_stress", "Allowable axial stress.", "MPa", "F_a"),
            Output("axial_use", "Axial ratio.", "1", "η_a", intermediate=True),
            Output("bending_stress", "Bending stress.", "MPa", "f_b"),
            Output("allowable_bending_stress", "Allowable bending stress.", "MPa", "F_b"),
        ),
        formulas=(
            "F_a = c·(16,000 − 0.38·(L/r)²) psi, L/r ≤ 120",
            "F_b = c·min(12,000,000/(L·d/(b·t)); 22,000) psi",
            "c = 1 (groups I and II) or 1.33 (groups III and IV, with wind)",
            "f_a = k·P/A; k = 1.5 beside an open road, 1 elsewhere",
            "f_b = M/S",
            "η = f_a/F_a + f_b/F_b ≤ 1",
            "P_a = F_a·A/k",
        ),
        assumptions=(
            "The load acts along the axis, apart from the moment that is entered.",
            "The section has no loss from corrosion, holes or bends.",
        ),
        limitations=(
            "The deflection of the post does not raise the moment in this sum. Add second order moments to the moment.",
            "Bending about both axes, screw jacks, sand jacks, base plates and splices are not covered.",
            "A post beside open traffic must also hold 8.9 kN (2,000 lb) sideways at the base and 4.45 kN (1,000 lb) at the cap.",
            "The guide dates from 1993 and works with allowable stresses. Check the falsework rules of the road authority, which come first.",
        ),
        sources=(
            fhwa(
                "temporary_works",
                "2.1.2.2, 2.3.2, 2.3.4, 2.3.6 and 2.3.9",
                "Allowable stresses for salvaged steel, Table 2.3 and Equation 2-2.",
            ),
        ),
        related=(
            "mechanical/G-7672",
            "mechanical/G-7674",
        ),
        formula=_formula,
    )
)
