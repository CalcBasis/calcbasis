"""mechanical/Q-3105 — radial thrust of a pump impeller and shaft deflection."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import OVERHANG_BEAM, RADIAL_THRUST, G

CALC_ID = "mechanical/Q-3105"


def _formula(v, ctx):
    if v["outlet_width"] >= v["impeller_diameter"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the outlet is wider than the impeller diameter.", hint="Check outlet_width."
        )
    thrust = v["radial_coefficient"] * v["density"] * G * v["head"] * v["impeller_diameter"] * v["outlet_width"] * 1e-6
    load = thrust + v["impeller_mass"] * G
    arm, span = v["overhang"] / 1000.0, v["bearing_span"] / 1000.0
    modulus = v["elastic_modulus"] * 1e9
    second = [math.pi * (v[k] / 1000.0) ** 4 / 64.0 for k in ("overhang_diameter", "span_diameter")]
    moment = load * arm
    sag = 1000.0 * load * arm**2 / (3.0 * modulus) * (arm / second[0] + span / second[1])
    if v["overhang"] < 1.5 * v["overhang_diameter"]:
        ctx.warn("short_overhang", "The overhang is short against its diameter: shear adds to the deflection.")
    out = {
        "radial_thrust": thrust,
        "total_load": load,
        "near_bearing": load * (1.0 + arm / span),
        "far_bearing": load * arm / span,
        "bending_moment": moment,
        "bending_stress": 32.0 * moment / (math.pi * (v["overhang_diameter"] / 1000.0) ** 3) / 1e6,
        "deflection": sag,
    }
    if v["ring_clearance"] is not None:
        out["clearance_use"] = sag / (0.5 * v["ring_clearance"])
        if out["clearance_use"] >= 1.0:
            ctx.warn("contact", "The shaft bends more than the radial clearance: the wear rings touch.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Radial thrust of a pump impeller and shaft deflection",
        version="1.0.0",
        summary="Radial thrust on the impeller of a centrifugal pump from the head and a coefficient, with the loads of both bearings, the bending stress and the deflection of an overhung shaft compared with the clearance of the wear ring.",
        keywords=(
            "radial thrust",
            "radial force",
            "volute",
            "shaft deflection",
            "overhung impeller",
            "wear ring contact",
            "bearing load",
            "径向力",
            "轴挠度",
            "悬臂叶轮",
            "口环碰磨",
            "轴承载荷",
        ),
        inputs=(
            Param(
                "head",
                "Head of the stage at the flow looked at.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "impeller_diameter",
                "Outer diameter of the impeller.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outlet_width",
                "Outlet width of the impeller with its shrouds.",
                unit="mm",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "radial_coefficient",
                "Coefficient of the radial thrust at this flow. For a pump with a vaned diffuser 0.09 is an upper estimate; for a volute take it from the maker or a chart.",
                symbol="K",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "density",
                "Density of the liquid.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1000.0,
                default_reason="cold water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "impeller_mass",
                "Mass of the impeller, added to the thrust.",
                unit="kg",
                symbol="m",
                required=False,
                default=0.0,
                default_reason="weight neglected",
                hard_min=0.0,
            ),
            Param(
                "overhang",
                "Distance from the middle of the impeller to the near bearing.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_span",
                "Distance between the two bearings.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "overhang_diameter",
                "Shaft diameter between the impeller and the near bearing.",
                unit="mm",
                symbol="d_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "span_diameter",
                "Shaft diameter between the bearings.",
                unit="mm",
                symbol="d_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus of the shaft.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ring_clearance",
                "Diametral clearance of the wear ring.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("radial_thrust", "Radial thrust.", "N", "F_r"),
            Output("total_load", "Radial thrust and weight, taken in one direction.", "N", "F"),
            Output("near_bearing", "Load of the bearing next to the impeller.", "N", "F_A"),
            Output("far_bearing", "Load of the other bearing, in the opposite direction.", "N", "F_B"),
            Output("bending_moment", "Bending moment at the near bearing.", "N*m", "M"),
            Output("bending_stress", "Bending stress of the overhung shaft there.", "MPa", "σ"),
            Output("deflection", "Deflection at the impeller.", "mm", "y"),
            Output("clearance_use", "Deflection over the radial clearance.", "1", "u"),
        ),
        formulas=(
            "F_r = K·ρ·g·H·D·B",
            "F_A = F·(1 + a/l), F_B = F·a/l",
            "M = F·a, σ = 32·M/(π·d_a³)",
            "y = F·a²/(3·E)·(a/I_a + l/I_l), I = π·d⁴/64",
        ),
        assumptions=(
            "Thrust and weight act in the same direction, which is the worst case.",
            "The bearings are rigid and do not hold the shaft against tilting.",
            "The shaft has one diameter on each side of the near bearing.",
        ),
        limitations=(
            "The coefficient changes with the flow: check the smallest and the largest flow, not only the best point.",
            "Thrust that turns with the shaft and thrust in surge or recirculation are not covered.",
            "Clearance of the bearings and the support by the liquid in the wear ring are left out.",
        ),
        sources=(
            RADIAL_THRUST,
            OVERHANG_BEAM,
        ),
        related=(
            "mechanical/Q-3101",
            "mechanical/Q-3009",
            "mechanical/M-2101",
        ),
        formula=_formula,
    )
)
