"""mechanical/P-316 — restriction orifice for liquids: permanent pressure drop or bore for a required drop."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DIAMETER, FLOW

CALC_ID = "mechanical/P-316"

ORIFICE = Source(
    title="Orifice plate flow equation and permanent pressure loss (form of ISO 5167-2)",
    license_status="method_cited",
    note="Q = C·A_o·√(2·Δp/(ρ·(1 − β⁴))) for the differential Δp across the plate, and the unrecovered loss "
    "Δϖ = Δp·(√(1 − β⁴·(1 − C²)) − C·β²)/(√(1 − β⁴·(1 − C²)) + C·β²). The loss ratio was compared with the "
    "open-source fluids library (MIT licence). The discharge coefficient is an input here, not the "
    "Reader-Harris/Gallagher equation of the standard; the standard itself was not consulted.",
    url="https://fluids.readthedocs.io/fluids.flow_meter.html",
)


def orifice_state(q: float, rho: float, pipe_d: float, bore: float, c: float) -> dict:
    beta = bore / pipe_d
    area = math.pi / 4.0 * bore**2
    tap = rho / 2.0 * (1.0 - beta**4) * (q / (c * area)) ** 2
    root = math.sqrt(1.0 - beta**4 * (1.0 - c**2))
    ratio = (root - c * beta**2) / (root + c * beta**2)
    return {"beta": beta, "tap": tap, "loss": tap * ratio, "ratio": ratio, "velocity": q / area}


def _formula(v, ctx):
    pipe_d = v["inside_diameter"] * 1e-3
    q = v["volumetric_flow"] / 3600.0
    rho, c = v["density"], v["discharge_coefficient"]
    bore, target = v["orifice_diameter"], v["pressure_drop"]
    if (bore is None) == (target is None):
        raise CalcError(
            "missing_input" if bore is None else "invalid_value",
            f"{CALC_ID}: give either orifice_diameter (to get the pressure drop) or pressure_drop (to get the "
            "bore), " + ("neither was given." if bore is None else "not both."),
            hint="Leave out the quantity you want calculated.",
        )
    if bore is not None:
        bore *= 1e-3
        if bore >= pipe_d:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the orifice bore ({bore * 1e3:g} mm) must be smaller than the pipe bore "
                f"({pipe_d * 1e3:g} mm).",
                hint="Check the two diameters.",
            )
    else:
        target *= 1e3
        low, high = 1e-6 * pipe_d, pipe_d * (1.0 - 1e-12)
        for _ in range(200):
            mid = 0.5 * (low + high)
            if orifice_state(q, rho, pipe_d, mid, c)["loss"] > target:
                low = mid
            else:
                high = mid
            if high - low <= 1e-13 * pipe_d:
                break
        bore = 0.5 * (low + high)
    state = orifice_state(q, rho, pipe_d, bore, c)
    pipe_velocity = q / (math.pi / 4.0 * pipe_d**2)
    if not 0.2 <= state["beta"] <= 0.75:
        ctx.warn(
            "beta_outside_usual_range",
            f"β = {state['beta']:.3f} is outside 0.2 to 0.75. A constant discharge coefficient is a poor "
            "assumption there: very small bores behave as nozzles in a wall, and large bores are sensitive to "
            "edge condition and Reynolds number.",
        )
    if state["velocity"] > 20.0:
        ctx.warn(
            "high_orifice_velocity",
            f"The velocity in the bore is {state['velocity']:.1f} m/s. Check for cavitation (the pressure at the "
            "vena contracta falls below the downstream pressure by about the unrecovered part of the "
            "differential), noise and erosion; a large drop is better split over several plates in series.",
        )
    return {
        "pressure_drop": state["loss"] / 1e3,
        "orifice_diameter": bore * 1e3,
        "beta_ratio": state["beta"],
        "tap_differential": state["tap"] / 1e3,
        "loss_coefficient": state["loss"] / (rho * pipe_velocity**2 / 2.0),
        "orifice_velocity": state["velocity"],
        "pipe_velocity": pipe_velocity,
        "loss_ratio": state["ratio"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Restriction orifice for liquids",
        version="1.0.0",
        summary=(
            "Permanent pressure drop of a liquid through a restriction orifice plate, or the bore that gives a "
            "required drop. The differential across the plate follows Q = C·A_o·√(2·Δp/(ρ·(1 − β⁴))) and the "
            "unrecovered part is Δϖ = Δp·(√(1 − β⁴·(1 − C²)) − C·β²)/(√(1 − β⁴·(1 − C²)) + C·β²). Also gives the "
            "resistance coefficient K referred to the pipe velocity."
        ),
        keywords=(
            "restriction orifice sizing",
            "orifice plate pressure drop",
            "permanent pressure loss orifice",
            "RO sizing liquid",
            "orifice K factor",
            "限流孔板",
            "孔板压降",
            "孔板孔径计算",
        ),
        inputs=(
            DIAMETER,
            FLOW,
            Param(
                "density",
                "Liquid density at flowing conditions. No default.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "orifice_diameter",
                "Bore of the orifice. Give this to get the pressure drop.",
                unit="mm",
                symbol="d_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_drop",
                "Required permanent (unrecovered) pressure drop. Give this to get the bore.",
                unit="kPa",
                symbol="Δϖ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient C of the plate.",
                symbol="C",
                default=0.61,
                default_reason="sharp-edged thin plate in turbulent flow; ISO 5167 values lie between about 0.60 "
                "and 0.62 over the usual range. Thick plates (thickness above about half the bore) reattach and "
                "run nearer 0.8",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.55,
                soft_max=0.9,
                range_reason="orifice discharge coefficients lie between about 0.6 (sharp thin plate) and 0.85 "
                "(thick plate).",
            ),
        ),
        outputs=(
            Output("pressure_drop", "Permanent pressure drop, calculated or as given.", "kPa", "Δϖ"),
            Output("orifice_diameter", "Orifice bore, calculated or as given.", "mm", "d_o"),
            Output("beta_ratio", "Bore over pipe inside diameter.", "1", "β"),
            Output("loss_coefficient", "Resistance coefficient K = Δϖ/(ρ·v²/2) on the pipe velocity.", "1", "K"),
            Output("tap_differential", "Differential pressure across the plate before recovery.", "kPa", "Δp"),
            Output("orifice_velocity", "Mean velocity in the bore.", "m/s", "v_o"),
            Output("pipe_velocity", "Mean velocity in the pipe.", "m/s", "v", intermediate=True),
            Output("loss_ratio", "Unrecovered fraction of the differential, Δϖ/Δp.", "1", intermediate=True),
        ),
        formulas=(
            "β = d_o/d",
            "Δp = (ρ/2)·(1 − β⁴)·(Q/(C·A_o))²",
            "Δϖ = Δp·(√(1 − β⁴·(1 − C²)) − C·β²)/(√(1 − β⁴·(1 − C²)) + C·β²)",
            "K = Δϖ/(ρ·v²/2)",
        ),
        assumptions=(
            "Incompressible, single-phase turbulent flow through a concentric plate in a full pipe.",
            "The discharge coefficient is constant at the value given.",
        ),
        limitations=(
            "No cavitation or flashing check: when the pressure at the vena contracta approaches the vapour "
            "pressure the flow chokes and the plate is damaged; use several stages or a different device.",
            "Not for gases or steam, which need the expansibility factor and a critical-flow check (mechanical/P-408).",
            "For flow measurement the coefficient must come from ISO 5167 with its tapping and straight-length "
            "rules; this calculation is for restriction duty.",
        ),
        sources=(ORIFICE,),
        related=("mechanical/P-335", "mechanical/P-311", "mechanical/P-314", "mechanical/P-408"),
        formula=_formula,
    )
)
