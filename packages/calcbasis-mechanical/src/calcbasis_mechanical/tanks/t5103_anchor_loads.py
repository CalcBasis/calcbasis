"""mechanical/T-5103 — uplift load cases of tank anchors."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, OTHER_EDITIONS, api650, optional_zero, positive

CALC_ID = "mechanical/T-5103"

# case: (factor on the pressure, roof plate counts, wind on the roof, moment, vertical earthquake, bolt stress, shell stress);
# a stress as text is a multiple of the yield strength.
CASES = {
    "design_pressure": (1.0, True, False, False, False, 105.0, 140.0),
    "test_pressure": (1.0, True, False, False, False, 140.0, 170.0),
    "failure_pressure": (1.5, True, False, False, False, "1.0", "1.0"),
    "wind": (0.0, False, True, True, False, "0.8", 170.0),
    "seismic": (0.0, False, False, True, True, "0.8", 170.0),
    "pressure_wind": (0.4, True, True, True, False, 140.0, 170.0),
    "pressure_seismic": (0.4, True, False, True, True, "0.8", 170.0),
    "frangible_roof": (3.0, True, False, False, False, "1.0", "1.0"),
}


def _formula(v, ctx):
    factor, plate, wind, moment, quake, bolt, shell = CASES[v["load_case"]]
    d = v["diameter"]
    needed = [("pressure", factor > 0.0), ("overturning_moment", moment), ("roof_wind_pressure", wind)]
    missing = [name for name, wanted in needed if wanted and v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the load case {v['load_case']} needs {', '.join(missing)}.",
            hint="For a tank without wind uplift on the roof set roof_wind_pressure to 0.",
        )
    pressure = factor * v["pressure"] if factor else 0.0
    if wind:
        pressure += v["roof_wind_pressure"]
    if plate:
        pressure -= 0.08 * v["roof_thickness"]
    uplift = 0.785 * d**2 * pressure
    if moment:
        uplift += 4.0 * v["overturning_moment"] / d
    uplift -= v["dead_load"] * (1.0 - 0.4 * v["vertical_acceleration"] if quake else 1.0)
    allowable = float(bolt) * v["anchor_yield"] if isinstance(bolt, str) else bolt
    load = max(uplift, 0.0) / v["anchors"]
    fewest = float(max(4, math.ceil(math.pi * d / 3.0 * (1.0 - 1e-12))))
    result = {
        "net_uplift": uplift,
        "anchor_load": load,
        "allowable_stress": allowable,
        "required_area": 1000.0 * load / allowable,
        "fewest_anchors": fewest,
        "anchor_spacing": math.pi * d / v["anchors"],
    }
    if not isinstance(shell, str):
        result["shell_stress_limit"] = shell
    elif v["shell_yield"] is not None:
        result["shell_stress_limit"] = v["shell_yield"]
    if uplift <= 0.0:
        ctx.warn("no_uplift", "The dead load is larger than the uplift. This load case puts no load on the anchors.")
    if v["anchors"] < fewest:
        ctx.warn("too_few_anchors", "API 650 asks for at least four anchors and for no more than 3 m between them.")
    if v["anchor_area"] is not None:
        result["anchor_stress"] = 1000.0 * load / v["anchor_area"]
        result["utilization"] = 100.0 * result["anchor_stress"] / allowable
        if result["anchor_stress"] > allowable * (1.0 + 1e-9):
            ctx.warn("anchor_too_small", "The anchor stress is above the allowable stress of this load case.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 anchor loads of a storage tank",
        version="1.0.0",
        summary=(
            "Net uplift of a storage tank by internal pressure, wind or earthquake, the load and root area of each anchor bolt, and the "
            "allowable stress of each load case of API 650."
        ),
        keywords=(
            "tank anchor bolt",
            "tank anchorage uplift",
            "net uplift load cases",
            "anchor bolt tank pressure wind",
            "储罐锚栓",
            "储罐地脚螺栓",
            "锚栓上拔力",
            "储罐锚固",
        ),
        inputs=(
            Param(
                "load_case",
                "Uplift load case of Table 5-21a.",
                kind="choice",
                choices=tuple(CASES),
            ),
            DIAMETER,
            positive("dead_load", "Dead load on the shell that holds the tank down in this case.", "kN", "W"),
            positive("anchors", "Number of anchors, equally spaced.", None, "N", hard_max=1000.0),
            positive("anchor_yield", "Yield strength of the anchors.", "MPa", "F_y"),
            positive(
                "pressure",
                "Internal pressure of the case: design, test or failure pressure.",
                "kPa",
                "P",
                required=False,
            ),
            optional_zero(
                "roof_thickness",
                "Thickness of the roof plate.",
                "mm",
                "t_h",
                "roof plate not counted, on the safe side",
            ),
            Param(
                "roof_wind_pressure",
                "Wind uplift pressure on the roof.",
                unit="kPa",
                symbol="P_WR",
                required=False,
                hard_min=0.0,
            ),
            positive(
                "overturning_moment",
                "Moment of the wind on the shell, or the ringwall moment of the earthquake.",
                "kN*m",
                "M",
                required=False,
            ),
            optional_zero(
                "vertical_acceleration",
                "Vertical design acceleration in g, for the cases with an earthquake.",
                None,
                "A_v",
                "vertical acceleration not specified",
                hard_max=1.0,
            ),
            positive("anchor_area", "Corroded root area of one anchor, for a check.", "mm**2", "A_b", required=False),
            positive(
                "shell_yield",
                "Yield strength of the bottom shell course, for the failure and the frangible roof case.",
                "MPa",
                "F_ty",
                required=False,
            ),
        ),
        outputs=(
            Output("net_uplift", "Net uplift; negative where the dead load is larger.", "kN", "U"),
            Output("anchor_load", "Load of one anchor.", "kN", "T_b"),
            Output("required_area", "Smallest root area of one anchor.", "mm**2", "A_req"),
            Output("allowable_stress", "Allowable tension of the anchor.", "MPa", "σ_all"),
            Output("anchor_stress", "Tension in the given anchor.", "MPa", "σ_b"),
            Output("utilization", "Tension over allowable tension.", "percent", "η"),
            Output("shell_stress_limit", "Allowable local stress in the shell at the anchor.", "MPa", "σ_s"),
            Output("fewest_anchors", "Smallest number of anchors.", "1", "N_min"),
            Output("anchor_spacing", "Distance between the anchors along the shell.", "m", "s"),
        ),
        formulas=(
            "pressure: U = 0.785·D²·(f·P − 0.08·t_h) − W; f = 1 for design and test, 1.5 for failure, 3 for a frangible roof",
            "wind: U = 0.785·D²·P_WR + 4·M/D − W",
            "earthquake: U = 4·M/D − W·(1 − 0.4·A_v)",
            "pressure and wind: U = 0.785·D²·(0.4·P + P_WR − 0.08·t_h) + 4·M/D − W",
            "pressure and earthquake: U = 0.785·D²·(0.4·P − 0.08·t_h) + 4·M/D − W·(1 − 0.4·A_v)",
            "T_b = U/N, A_req = T_b/σ_all, σ_b = T_b/A_b, η = σ_b/σ_all, P in kPa, t_h in mm, D in m, U in kN",
            "σ_all = 105 MPa for design pressure, 140 MPa for test pressure and pressure with wind, F_y for failure and frangible roof, "
            "0.8·F_y for the others",
            "N_min = max(4, π·D/3 m rounded up), s = π·D/N",
        ),
        assumptions=(
            "The anchors share the uplift like bolts of a circular flange. 0.08·t_h is the weight of the roof plate in kPa.",
            "The liquid does not hold the shell down.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "W is the shell with the dead load on it: without the roof plate for the cases with pressure, with it for wind or earthquake "
            "alone. Use nominal thicknesses for the failure and the frangible roof case, corroded ones for the others.",
            "Run every load case that applies; the largest root area counts. Bolts need a diameter of at least 25 mm plus corrosion allowance.",
            "Anchor chairs, embedment and foundation need their own checks. Appendix E asks for at least six anchors.",
        ),
        sources=(
            api650("5.12 with Table 5-21a", "Uplift load cases, allowable stresses, number and spacing of anchors."),
        ),
        related=("mechanical/T-5101", "mechanical/T-6008", "mechanical/T-1006"),
        formula=_formula,
    )
)
