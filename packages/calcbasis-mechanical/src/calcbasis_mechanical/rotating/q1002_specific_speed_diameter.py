"""mechanical/Q-1002 — specific speed and specific diameter of a pump, fan or compressor stage."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CORDIER_NUMBERS, G, one_of

CALC_ID = "mechanical/Q-1002"


SPEED = (2.0 * math.pi**2) ** 0.25
WIDTH = (math.pi**2 / 8.0) ** 0.25


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("head", "pressure_rise", "specific_work"))
    if given == "head":
        work = G * v["head"]
    elif given == "specific_work":
        work = 1000.0 * v["specific_work"]
    else:
        if v["density"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the pressure rise needs the density.",
                hint="Give the density at the inlet.",
            )
        work = 1000.0 * v["pressure_rise"] / v["density"]
    work /= v["stages"]
    root = math.sqrt(v["flow"] / 3600.0 / (2.0 if v["suction"] == "double" else 1.0))
    speed, size = v["speed"], v["impeller_diameter"]
    sigma, delta = v["wanted_speed_number"], v["wanted_diameter_number"]
    if speed is None and size is None and sigma is None and delta is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: there is nothing to compare the duty with.",
            hint="Give speed, impeller_diameter, wanted_speed_number or wanted_diameter_number.",
        )
    out = {"stage_work": work}
    if speed is not None:
        out["speed_number"] = SPEED * speed / 60.0 * root / work**0.75
        out["angular_specific_speed"] = speed * math.pi / 30.0 * root / work**0.75
    if size is not None:
        out["angular_specific_diameter"] = size / 1000.0 * work**0.25 / root
        out["diameter_number"] = WIDTH * out["angular_specific_diameter"]
    if sigma is not None:
        out["needed_speed"] = 60.0 * sigma * work**0.75 / (SPEED * root)
    if delta is not None:
        out["needed_diameter"] = 1000.0 * delta * root / (WIDTH * work**0.25)
    a = out.get("speed_number", sigma)
    b = out.get("diameter_number", delta)
    if a is not None and b is not None:
        out["flow_coefficient"] = 1.0 / (a * b**3)
        out["head_coefficient"] = 1.0 / (a * b) ** 2
        out["tip_speed"] = math.sqrt(2.0 * work) * a * b
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Specific speed and specific diameter of a pump, fan or compressor stage",
        version="1.0.0",
        summary="Dimensionless specific speed and specific diameter of a flow machine as used in the Cordier diagram, in the form σ and δ and in the form with the angular speed, for a machine that exists, or the speed and impeller diameter that belong to a chosen point of the diagram.",
        keywords=(
            "specific speed",
            "specific diameter",
            "Cordier diagram",
            "machine selection",
            "flow coefficient",
            "head coefficient",
            "比转速",
            "比直径",
            "科迪尔图",
            "机型选择",
            "相似理论",
        ),
        inputs=(
            Param(
                "flow",
                "Volume flow at the inlet, for the whole machine.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head",
                "Head of the machine.",
                unit="m",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_rise",
                "Pressure rise, for a machine whose density hardly changes.",
                unit="kPa",
                symbol="Δp",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density, with the pressure rise.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "specific_work",
                "Work per mass, for example the isentropic or polytropic head of a compressor.",
                unit="kJ/kg",
                symbol="Y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stages",
                "Number of equal stages.",
                symbol="N",
                required=False,
                default=1,
                default_reason="one stage",
                hard_min=1.0,
                whole=True,
                hard_max=100.0,
            ),
            Param(
                "suction",
                "Single or double inlet.",
                kind="choice",
                choices=("single", "double"),
                required=False,
                default="single",
                default_reason="one inlet",
            ),
            Param("speed", "Speed.", unit="rpm", symbol="n", required=False, hard_min=0.0, hard_min_exclusive=True),
            Param(
                "impeller_diameter",
                "Outer diameter of the impeller.",
                unit="mm",
                symbol="D_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_speed_number",
                "Speed number σ of the point that is wanted.",
                symbol="σ_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_diameter_number",
                "Diameter number δ of that point.",
                symbol="δ_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("stage_work", "Work of one stage.", "J/kg", "Y_s"),
            Output("speed_number", "Speed number σ.", "1", "σ"),
            Output("angular_specific_speed", "Specific speed with the angular speed, the type number.", "1", "ω_s"),
            Output("diameter_number", "Diameter number δ.", "1", "δ"),
            Output("angular_specific_diameter", "Specific diameter D·Y^0.25/√q.", "1", "D_s"),
            Output("flow_coefficient", "Flow coefficient of the point, 1/(σ·δ³).", "1", "φ"),
            Output("head_coefficient", "Head coefficient of the point, 1/(σ²·δ²).", "1", "ψ"),
            Output("tip_speed", "Tip speed.", "m/s", "u_2"),
            Output("needed_speed", "Speed for the wanted speed number.", "rpm", "n_w"),
            Output("needed_diameter", "Impeller diameter for the wanted diameter number.", "mm", "D_w"),
        ),
        formulas=(
            "σ = (2·π²)^0.25·(n/60)·√q/Y_s^0.75, ω_s = ω·√q/Y_s^0.75",
            "δ = (π²/8)^0.25·D_2·Y_s^0.25/√q, D_s = D_2·Y_s^0.25/√q",
            "φ = q/[(π/4)·D_2²·u_2] = 1/(σ·δ³), ψ = 2·Y_s/u_2² = 1/(σ²·δ²)",
            "Y_s = g·H/N, Δp/(ρ·N) or Y/N; q is the flow of one inlet",
        ),
        assumptions=(
            "The numbers describe the best efficiency point.",
            "All stages do the same work.",
        ),
        limitations=(
            "The Cordier diagram itself, the line of good machines, is not built in: read the wanted numbers from a diagram that uses the same definitions.",
            "For a gas the flow is that at the inlet, so in a machine with several stages the numbers hold for the first stage only.",
            "Efficiency also depends on size, clearance and roughness.",
        ),
        sources=(CORDIER_NUMBERS,),
        related=(
            "mechanical/Q-1001",
            "mechanical/Q-1005",
            "mechanical/Q-7101",
        ),
        formula=_formula,
    )
)
