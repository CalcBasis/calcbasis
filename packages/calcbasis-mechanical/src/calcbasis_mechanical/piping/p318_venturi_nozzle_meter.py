"""mechanical/P-318 — venturi tube and flow nozzle meters for liquids: flow from the differential."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DENSITY, DIAMETER, VISCOSITY
from .p317_orifice_flow_meter import DIFFERENTIAL, check_geometry, loss_ratio

CALC_ID = "mechanical/P-318"

COEFFICIENTS = Source(
    title="Discharge coefficients of flow nozzles and classical venturi tubes (forms of ISO 5167-3 and -4)",
    license_status="method_cited",
    note="ISA 1932 nozzle: C = 0.9900 − 0.2262·β^4.1 − (0.00175·β² − 0.0033·β^4.15)·(10⁶/Re_D)^1.15. Long radius "
    "nozzle: C = 0.9965 − 0.00653·β^0.5·(10⁶/Re_D)^0.5. Venturi nozzle: C = 0.9858 − 0.196·β^4.5. Classical "
    "venturi tube: C = 0.984 (as-cast convergent), 0.995 (machined convergent), 0.985 (rough-welded sheet-iron "
    "convergent). Written from the expressions and constants in the open-source fluids library (MIT licence), "
    "functions C_ISA_1932_nozzle, C_long_radius_nozzle, C_venturi_nozzle and the venturi tube constants, and "
    "compared with it. The standards were not read: their limits of use (pipe size, β, Reynolds number, "
    "roughness) are not checked here, and the venturi tube values are the constants the standard gives for the "
    "middle of its range, without its Reynolds-number dependence.",
    url="https://fluids.readthedocs.io/fluids.flow_meter.html",
)

METERS = (
    "isa_1932_nozzle",
    "long_radius_nozzle",
    "venturi_nozzle",
    "venturi_tube_as_cast",
    "venturi_tube_machined",
    "venturi_tube_rough_welded",
)
VENTURI_C = {"venturi_tube_as_cast": 0.984, "venturi_tube_machined": 0.995, "venturi_tube_rough_welded": 0.985}


def discharge_coefficient(meter: str, beta: float, reynolds: float) -> float:
    if meter == "isa_1932_nozzle":
        return 0.9900 - 0.2262 * beta**4.1 - (0.00175 * beta**2 - 0.0033 * beta**4.15) * (1e6 / reynolds) ** 1.15
    if meter == "long_radius_nozzle":
        return 0.9965 - 0.00653 * math.sqrt(beta) * math.sqrt(1e6 / reynolds)
    if meter == "venturi_nozzle":
        return 0.9858 - 0.196 * beta**4.5
    return VENTURI_C[meter]


def _formula(v, ctx):
    pipe_d = v["inside_diameter"] * 1e-3
    throat = v["throat_diameter"] * 1e-3
    dp = v["differential_pressure"] * 1e3
    rho, mu = v["density"], v["dynamic_viscosity"] * 1e-3
    meter = v["meter_type"]
    beta = check_geometry(CALC_ID, pipe_d, throat)
    base = math.pi / 4.0 * throat**2 * math.sqrt(2.0 * dp * rho / (1.0 - beta**4))
    c = 0.98
    for _ in range(100):
        reynolds = 4.0 * c * base / (math.pi * pipe_d * mu)
        new = discharge_coefficient(meter, beta, reynolds)
        if abs(new - c) <= 1e-14:
            c = new
            break
        c = new
    mass = c * base
    reynolds = 4.0 * mass / (math.pi * pipe_d * mu)
    out = {
        "volumetric_flow": mass / rho * 3600.0,
        "mass_flow": mass,
        "discharge_coefficient": c,
        "beta_ratio": beta,
        "reynolds_number": reynolds,
        "flow_coefficient": c / math.sqrt(1.0 - beta**4),
        "throat_velocity": mass / rho / (math.pi / 4.0 * throat**2),
    }
    if meter in ("isa_1932_nozzle", "long_radius_nozzle"):
        out["permanent_pressure_loss"] = dp * loss_ratio(beta, c) / 1e3
    else:
        ctx.warn(
            "pressure_loss_not_given",
            "No permanent pressure loss is given for this meter type: the diffuser recovers most of the "
            "differential, and the loss depends on the diffuser angle. A classical venturi tube typically "
            "loses about 5 to 20 % of the differential (indicative range).",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Venturi tube and flow nozzle meter (liquid)",
        version="1.0.0",
        summary=(
            "Liquid flow through a classical venturi tube or a flow nozzle (ISA 1932, long radius or venturi "
            "nozzle) from the measured differential pressure: q_m = C/√(1 − β⁴)·(π/4)·d²·√(2·Δp·ρ), with the "
            "discharge coefficient of the meter type, iterated on the pipe Reynolds number where it depends "
            "on it. Gives the permanent pressure loss for the ISA 1932 and long radius nozzles."
        ),
        keywords=(
            "venturi meter",
            "venturi tube flow calculation",
            "flow nozzle",
            "ISA 1932 nozzle",
            "long radius nozzle",
            "ISO 5167 venturi",
            "文丘里流量计",
            "喷嘴流量计",
            "长径喷嘴",
        ),
        inputs=(
            DIAMETER,
            Param(
                "throat_diameter",
                "Diameter of the venturi throat or nozzle bore at flowing temperature.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            DIFFERENTIAL,
            DENSITY,
            VISCOSITY,
            Param(
                "meter_type",
                "isa_1932_nozzle, long_radius_nozzle, venturi_nozzle, or a classical venturi tube with an "
                "as-cast, machined or rough-welded convergent section. No default: the coefficient depends on it.",
                kind="choice",
                choices=METERS,
            ),
        ),
        outputs=(
            Output("volumetric_flow", "Volumetric flow at flowing density.", "m**3/h", "Q"),
            Output("mass_flow", "Mass flow.", "kg/s", "ṁ"),
            Output("discharge_coefficient", "Discharge coefficient used.", "1", "C"),
            Output(
                "permanent_pressure_loss",
                "Unrecovered pressure loss; ISA 1932 and long radius nozzles only.",
                "kPa",
                "Δϖ",
            ),
            Output("beta_ratio", "Throat over pipe inside diameter.", "1", "β"),
            Output("reynolds_number", "Reynolds number on the pipe bore.", "1", "Re_D"),
            Output("throat_velocity", "Mean velocity in the throat.", "m/s", "v_t", intermediate=True),
            Output("flow_coefficient", "C/√(1 − β⁴).", "1", intermediate=True),
        ),
        formulas=(
            "q_m = C/√(1 − β⁴)·(π/4)·d²·√(2·Δp·ρ), β = d/D",
            "C = 0.9900 − 0.2262·β^4.1 − (0.00175·β² − 0.0033·β^4.15)·(10⁶/Re_D)^1.15 (ISA 1932 nozzle)",
            "C = 0.9965 − 0.00653·β^0.5·(10⁶/Re_D)^0.5 (long radius nozzle)",
            "C = 0.9858 − 0.196·β^4.5 (venturi nozzle)",
            "C = 0.984, 0.995, 0.985 (venturi tube: as-cast, machined, rough-welded)",
            "Δϖ = Δp·(√(1 − β⁴·(1 − C²)) − C·β²)/(√(1 − β⁴·(1 − C²)) + C·β²) (nozzles)",
        ),
        assumptions=(
            "Pipe running full of single-phase liquid with fully developed flow; the straight lengths "
            "the standard requires are present.",
            "Diameters are those at flowing temperature.",
            "For the nozzles, the downstream tapping is at the plane where an orifice's would be, so the "
            "orifice formula for the unrecovered loss applies.",
        ),
        limitations=(
            "The limits of use of ISO 5167-3 and -4 (pipe size, β, Reynolds number, roughness) are not "
            "checked, because the standards were not read; check them before relying on the coefficient.",
            "The venturi tube coefficients are constants without Reynolds-number correction.",
            "Not for gases or steam, which need the expansibility factor.",
            "No measurement uncertainty is calculated.",
        ),
        sources=(COEFFICIENTS,),
        related=("mechanical/P-317", "mechanical/P-413", "mechanical/P-301"),
        formula=_formula,
    )
)
