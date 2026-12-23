"""mechanical/T-9102 — allowable compression in low-pressure tank walls (API 620, 5.5.4)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import CORROSION, positive

CALC_ID = "mechanical/T-9102"
PSI = 6.894757293168e-3  # MPa
API620 = Source(
    title="API Standard 620, Design and Construction of Large, Welded, Low-Pressure Storage Tanks, 10th edition, February 2002",
    publisher="American Petroleum Institute",
    license_status="method_cited",
    year=2002,
    section="5.5.3.3, 5.5.4, Figures 5-1 and F-1",
    url="https://law.resource.org/pub/us/cfr/ibr/002/api.620.2002.pdf",
    note="Compressive stress limits and the curve for tension with compression. Read in the copy that US federal regulations incorporate by reference (49 CFR 195).",
)
TOP = 15000.0 * PSI


def simple_limit(ratio: float) -> float:
    """S_cs in MPa for a thickness-to-radius ratio (5.5.4.2)."""
    if ratio < 0.00667:
        return 1.8e6 * ratio * PSI
    return min(10150.0 + 277400.0 * ratio, 15000.0) * PSI


def partner(share: float) -> float:
    """The other factor on the curve N² + M·N + M² = 1."""
    return 0.0 if share >= 1.0 else (math.sqrt(4.0 - 3.0 * share**2) - share) / 2.0


def _formula(v, ctx):
    net = v["thickness"] - v["corrosion_allowance"]
    if net <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the corrosion allowance uses up the whole plate.",
            hint="thickness includes the corrosion allowance.",
        )
    r1, r2 = v["meridional_radius"], v["latitudinal_radius"]
    along, around = v["meridional_force"] / net, v["latitudinal_force"] / net
    if along >= 0.0 and around >= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: no direction is in compression.",
            hint="Compression is entered as a negative force. For tension alone the allowable tensile stress counts.",
        )
    if r1 is None and around < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the rules do not cover a cylinder that is compressed around its girth.",
            hint="Use mechanical/T-5206 or a vessel calculation for external pressure.",
        )
    ratio_along = net / r2 / 1000.0  # meridional stress buckles with R2, latitudinal stress with R1
    ratio_around = 0.0 if r1 is None else net / r1 / 1000.0
    result = {"meridional_stress": along, "latitudinal_stress": around}
    if along <= 0.0 and around <= 0.0:
        pairs = sorted(((-along, ratio_along), (-around, ratio_around)), key=lambda p: -p[0])
        (large, ratio), (small, small_ratio) = pairs
        limit = simple_limit(ratio)
        use = (large + 0.8 * small) / limit
        if small > 0.0:
            use = max(use, 1.8 * small / simple_limit(small_ratio))
        result |= {"simple_limit": limit, "allowable_compression": limit - 0.8 * small, "governing": 1.0}
    else:
        if v["allowable_tension"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: tension in the other direction needs the allowable tensile stress.",
                hint="Give allowable_tension, S_ts of API 620, Table 5-1.",
            )
        pressed, ratio, pulled = (-along, ratio_along, around) if along < 0.0 else (-around, ratio_around, along)
        limit, tension = simple_limit(ratio), v["allowable_tension"]
        by_curve = partner(pulled / tension) * TOP
        allowed = min(limit, by_curve)
        allowed_tension = min(partner(pressed / TOP), v["joint_efficiency"]) * tension
        parts = [part / most for part, most in ((pressed, allowed), (pulled, allowed_tension)) if most > 0.0]
        use = max([*parts, pressed / limit, pulled / tension])
        result |= {
            "simple_limit": limit,
            "allowable_compression": allowed,
            "allowable_tension_here": allowed_tension,
            "governing": 1.0 if limit <= by_curve else 2.0,
        }
    result["utilization"] = 100.0 * use
    if use > 1.0 + 1e-9:
        ctx.warn("overstressed", "The wall can buckle, or tension and compression together are too high.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 620 allowable compressive stress in tank walls",
        version="1.0.0",
        summary="Allowable compressive stress in the wall of a low-pressure storage tank by API 620, 5.5.4, with compression in one or both directions, or compression together with tension.",
        keywords=(
            "API 620 allowable compressive stress",
            "biaxial stress low-pressure tank",
            "API 620 Figure 5-1",
            "compression and tension tank wall",
            "低压储罐许用压应力",
            "双向应力 储罐",
            "API 620 压应力",
        ),
        inputs=(
            positive("thickness", "Wall thickness with corrosion allowance.", "mm", "t"),
            CORROSION,
            positive(
                "meridional_radius",
                "Radius of curvature R_1 of the wall in the meridional direction. Leave out for a cylinder or cone.",
                "m",
                "R_1",
                required=False,
            ),
            positive(
                "latitudinal_radius",
                "Length R_2 of the normal from the wall to the axis of the tank; the radius of a cylinder.",
                "m",
                "R_2",
            ),
            Param(
                "meridional_force",
                "Force in the wall along the meridian for each unit of width, compression negative.",
                unit="N/mm",
                symbol="T_1",
            ),
            Param(
                "latitudinal_force",
                "Force in the wall around the tank for each unit of width, compression negative.",
                unit="N/mm",
                symbol="T_2",
                default=0.0,
                default_reason="no force around the tank",
            ),
            positive(
                "allowable_tension",
                "Allowable tensile stress S_ts of the steel. Needed where one direction is in tension.",
                "MPa",
                "S_ts",
                required=False,
            ),
            Param(
                "joint_efficiency",
                "Efficiency of the welds in tension.",
                unit="1",
                symbol="E",
                default=1.0,
                default_reason="fully radiographed double-welded butt joints",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("utilization", "Stresses over what is allowed.", "percent", "η"),
            Output("allowable_compression", "Allowable compressive stress in this case.", "MPa", "S_ca"),
            Output("simple_limit", "Allowable stress for compression in one direction alone.", "MPa", "S_cs"),
            Output("allowable_tension_here", "Allowable tensile stress next to the compression.", "MPa", "S_ta"),
            Output("meridional_stress", "Stress along the meridian.", "MPa", "s_1"),
            Output("latitudinal_stress", "Stress around the tank.", "MPa", "s_2"),
            Output("governing", "1 = buckling, 2 = tension and compression together.", "1", "i"),
        ),
        formulas=(
            "s_i = T_i/(t − c), ρ = (t − c)/R; R = R_2 for stress along the meridian, R_1 for stress around the tank",
            "S_cs = 1,800,000·ρ psi for ρ < 0.00667, 10,150 + 277,400·ρ psi up to 0.0175, 15,000 psi above",
            "Compression in both directions: (s_l + 0.8·s_s)/S_cs ≤ 1 and 1.8·s_s/S_cs ≤ 1; s_l larger, s_s smaller stress, each S_cs with its own R",
            "Tension and compression: M = s_c/15,000 psi, N = s_t/S_ts, N² + M·N + M² = 1",
            "S_ca = min(S_cs, M(N)·15,000 psi), S_ta = min(N(M), E)·S_ts",
        ),
        assumptions=(
            "Butt-welded walls of steel with a yield strength of 30,000 to 38,000 psi (207 to 262 MPa), as in Figure 5-1.",
        ),
        limitations=(
            "Follows API 620, 10th edition (2002). Later editions were not read; compare with the edition that applies to your tank.",
            "Lap-welded joints can lower the values further (5.5.4.7). The compression ring at the roof has its own rule (5.12.4.3).",
            "The extra 20 % for bending of the whole cylinder and the increase for wind and earthquake (5.5.4.6) are left out, on the safe side.",
            "If the compression is below 5 % of the tension, API 620 also allows the plain tensile rule.",
        ),
        sources=(API620,),
        related=("mechanical/T-2004", "mechanical/T-5206", "mechanical/T-6007"),
        formula=_formula,
    )
)
