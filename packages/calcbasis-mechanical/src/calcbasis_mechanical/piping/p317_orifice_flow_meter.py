"""mechanical/P-317 — orifice plate flow meter for liquids: flow from the differential (ISO 5167-2 form)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DENSITY, DIAMETER, VISCOSITY

CALC_ID = "mechanical/P-317"

READER_HARRIS = Source(
    title="Reader-Harris/Gallagher discharge coefficient equation for orifice plates (form of ISO 5167-2:2003)",
    license_status="method_cited",
    note="C = 0.5961 + 0.0261·β² − 0.216·β⁸ + 0.000521·(10⁶·β/Re_D)^0.7 + (0.0188 + 0.0063·A)·β^3.5·(10⁶/Re_D)^0.3 "
    "+ (0.043 + 0.080·e^(−10·L1) − 0.123·e^(−7·L1))·(1 − 0.11·A)·β⁴/(1 − β⁴) − 0.031·(M2′ − 0.8·M2′^1.1)·β^1.3, "
    "with A = (19000·β/Re_D)^0.8 and M2′ = 2·L2′/(1 − β), plus 0.011·(0.75 − β)·(2.8 − D/25.4) when D is below "
    "71.12 mm. Written from the equation as given in the open-source fluids library (MIT licence) and compared "
    "with it number for number; the standard itself and its limits of use were not read, and the limits "
    "quoted here are those listed in the fluids documentation.",
    url="https://fluids.readthedocs.io/fluids.flow_meter.html",
)

TAPPINGS = Param(
    "tappings",
    "Position of the pressure tappings: corner, flange (25.4 mm each side of the plate) or d_and_d2 (one pipe "
    "diameter upstream, half a diameter downstream). No default: the coefficient depends on it.",
    kind="choice",
    choices=("corner", "flange", "d_and_d2"),
)
ORIFICE_DIAMETER = Param(
    "orifice_diameter",
    "Bore of the orifice at flowing temperature.",
    unit="mm",
    symbol="d_o",
    hard_min=0.0,
    hard_min_exclusive=True,
)
DIFFERENTIAL = Param(
    "differential_pressure",
    "Differential pressure measured between the tappings.",
    unit="kPa",
    symbol="Δp",
    hard_min=0.0,
    hard_min_exclusive=True,
)


def discharge_coefficient(beta: float, reynolds: float, pipe_d: float, tappings: str) -> float:
    """Reader-Harris/Gallagher coefficient. pipe_d in metres."""
    if tappings == "corner":
        l1 = l2 = 0.0
    elif tappings == "flange":
        l1 = l2 = 0.0254 / pipe_d
    else:
        l1, l2 = 1.0, 0.47
    a = (19000.0 * beta / reynolds) ** 0.8
    m2 = 2.0 * l2 / (1.0 - beta)
    c = (
        0.5961
        + 0.0261 * beta**2
        - 0.216 * beta**8
        + 0.000521 * (1e6 * beta / reynolds) ** 0.7
        + (0.0188 + 0.0063 * a) * beta**3.5 * (1e6 / reynolds) ** 0.3
        + (0.043 + 0.080 * math.exp(-10.0 * l1) - 0.123 * math.exp(-7.0 * l1))
        * (1.0 - 0.11 * a)
        * beta**4
        / (1.0 - beta**4)
        - 0.031 * (m2 - 0.8 * m2**1.1) * beta**1.3
    )
    if pipe_d < 0.07112:
        c += 0.011 * (0.75 - beta) * (2.8 - pipe_d / 0.0254)
    return c


def loss_ratio(beta: float, c: float) -> float:
    root = math.sqrt(1.0 - beta**4 * (1.0 - c**2))
    return (root - c * beta**2) / (root + c * beta**2)


def check_geometry(calc_id: str, pipe_d: float, bore: float) -> float:
    if bore >= pipe_d:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the orifice bore ({bore * 1e3:g} mm) must be smaller than the pipe bore ({pipe_d * 1e3:g} mm).",
            hint="Check the two diameters.",
        )
    return bore / pipe_d


def solve_mass_flow(
    pipe_d: float, bore: float, dp: float, rho: float, mu: float, tappings: str, expansibility: float = 1.0
) -> tuple[float, float, float]:
    """Mass flow in kg/s, discharge coefficient and pipe Reynolds number, iterating C on Re_D. SI units."""
    beta = bore / pipe_d
    base = expansibility * math.pi / 4.0 * bore**2 * math.sqrt(2.0 * dp * rho / (1.0 - beta**4))
    c = 0.606
    for _ in range(100):
        mass = c * base
        reynolds = 4.0 * mass / (math.pi * pipe_d * mu)
        new = discharge_coefficient(beta, reynolds, pipe_d, tappings)
        if abs(new - c) <= 1e-14:
            c = new
            break
        c = new
    mass = c * base
    return mass, c, 4.0 * mass / (math.pi * pipe_d * mu)


def warn_limits(ctx, pipe_d: float, bore: float, reynolds: float, tappings: str, dp: float) -> None:
    beta = bore / pipe_d
    problems = []
    if bore < 0.0125:
        problems.append(f"bore {bore * 1e3:g} mm is below 12.5 mm")
    if not 0.05 <= pipe_d <= 1.0:
        problems.append(f"pipe bore {pipe_d * 1e3:g} mm is outside 50 to 1000 mm")
    if not 0.1 <= beta <= 0.75:
        problems.append(f"β = {beta:.3f} is outside 0.10 to 0.75")
    if tappings == "flange":
        minimum = max(5000.0, 170.0 * beta**2 * pipe_d * 1e3)
    else:
        minimum = 5000.0 if beta <= 0.56 else 16000.0 * beta**2
    if reynolds < minimum:
        problems.append(f"Re_D = {reynolds:.0f} is below the minimum of {minimum:.0f} for this plate")
    if dp > 250e3:
        problems.append(f"the differential {dp / 1e3:g} kPa is above 250 kPa")
    if problems:
        ctx.warn(
            "outside_standard_limits",
            "Outside the range over which the discharge coefficient equation is established: "
            + "; ".join(problems)
            + ". The coefficient is extrapolated and its uncertainty is not known.",
        )


def _formula(v, ctx):
    pipe_d = v["inside_diameter"] * 1e-3
    bore = v["orifice_diameter"] * 1e-3
    dp = v["differential_pressure"] * 1e3
    rho, mu = v["density"], v["dynamic_viscosity"] * 1e-3
    beta = check_geometry(CALC_ID, pipe_d, bore)
    mass, c, reynolds = solve_mass_flow(pipe_d, bore, dp, rho, mu, v["tappings"])
    warn_limits(ctx, pipe_d, bore, reynolds, v["tappings"], dp)
    return {
        "volumetric_flow": mass / rho * 3600.0,
        "mass_flow": mass,
        "discharge_coefficient": c,
        "permanent_pressure_loss": dp * loss_ratio(beta, c) / 1e3,
        "beta_ratio": beta,
        "reynolds_number": reynolds,
        "flow_coefficient": c / math.sqrt(1.0 - beta**4),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Orifice plate flow meter (liquid)",
        version="1.0.0",
        summary=(
            "Liquid flow through a square-edged concentric orifice plate from the measured differential "
            "pressure: q_m = C/√(1 − β⁴)·(π/4)·d_o²·√(2·Δp·ρ), with the discharge coefficient C from the "
            "Reader-Harris/Gallagher equation for corner, flange or D and D/2 tappings, iterated on the pipe "
            "Reynolds number. Also gives the permanent pressure loss."
        ),
        keywords=(
            "orifice plate flow meter",
            "orifice flow calculation",
            "Reader-Harris Gallagher",
            "ISO 5167 orifice",
            "discharge coefficient orifice",
            "孔板流量计",
            "孔板流量计算",
            "流出系数",
        ),
        inputs=(DIAMETER, ORIFICE_DIAMETER, DIFFERENTIAL, DENSITY, VISCOSITY, TAPPINGS),
        outputs=(
            Output("volumetric_flow", "Volumetric flow at flowing density.", "m**3/h", "Q"),
            Output("mass_flow", "Mass flow.", "kg/s", "ṁ"),
            Output("discharge_coefficient", "Discharge coefficient at the solved Reynolds number.", "1", "C"),
            Output("permanent_pressure_loss", "Unrecovered pressure loss across the plate.", "kPa", "Δϖ"),
            Output("beta_ratio", "Bore over pipe inside diameter.", "1", "β"),
            Output("reynolds_number", "Reynolds number on the pipe bore.", "1", "Re_D"),
            Output(
                "flow_coefficient", "C·E, with the velocity of approach factor E = 1/√(1 − β⁴).", "1", intermediate=True
            ),
        ),
        formulas=(
            "q_m = C/√(1 − β⁴)·(π/4)·d_o²·√(2·Δp·ρ)",
            "C = f(β, Re_D, tappings) (Reader-Harris/Gallagher)",
            "Re_D = 4·q_m/(π·d·μ)",
            "Δϖ = Δp·(√(1 − β⁴·(1 − C²)) − C·β²)/(√(1 − β⁴·(1 − C²)) + C·β²)",
        ),
        assumptions=(
            "Square-edged concentric plate, pipe running full, single-phase liquid, fully developed flow "
            "(the straight lengths the standard asks for are present).",
            "Diameters are those at flowing temperature.",
        ),
        limitations=(
            "Not for gases or steam: they need the expansibility factor (mechanical/P-413).",
            "No measurement uncertainty is calculated.",
            "Outside the listed limits of bore, pipe size, β and Reynolds number the coefficient is "
            "extrapolated; the calculation warns and still returns a value.",
            "Not for conical-entrance, quarter-circle, eccentric or segmental plates.",
        ),
        sources=(READER_HARRIS,),
        related=("mechanical/P-316", "mechanical/P-413", "mechanical/P-301", "mechanical/P-335"),
        formula=_formula,
    )
)
