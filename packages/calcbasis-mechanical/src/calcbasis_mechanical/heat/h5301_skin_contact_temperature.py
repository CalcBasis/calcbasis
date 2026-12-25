"""mechanical/H-5301 — skin temperature on a hot surface."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._common import own, positive, scope_error, temperature
from ._transient import erfcx

CALC_ID = "mechanical/H-5301"


TOUCH = Source(
    title="A New Approach to Defining Human Touch Temperature Standards",
    publisher="E. Ungar and K. Stroud, NASA Johnson Space Center",
    year=2010,
    license_status="method_cited",
    section="Equations 2 and 3",
    url="https://ntrs.nasa.gov/api/citations/20100020960/downloads/20100020960.pdf",
    note=(
        "Read for the model of Hatton and Halfdanarson: conductivity and diffusivity of the skin, its temperature, the "
        "contact conductance, the depth of 0.25 mm and pain at 44 °C."
    ),
)
SKIN = own(
    "Two thick bodies that touch through a contact resistance",
    "Solved from the equation of conduction with the Laplace transform and checked against a finite volume solution, "
    "because the printed equation in the source is hard to read.",
)
K_SKIN, A_SKIN, DEPTH = 0.54, 1.3e-7, 2.5e-4


def _response(seconds, effusivity, conductance):
    skin = K_SKIN / math.sqrt(A_SKIN)
    kappa = conductance * (effusivity + skin) / (effusivity * K_SKIN)
    root = math.sqrt(A_SKIN * seconds)
    xi = DEPTH / (2.0 * root)
    # exp(κX + κ²aτ)·erfc(ξ + κ√(aτ)) = exp(−ξ²)·erfcx(ξ + κ√(aτ))
    return effusivity / (effusivity + skin) * (math.erfc(xi) - math.exp(-xi * xi) * erfcx(xi + kappa * root))


def _formula(v, ctx):
    start, pain, touched = v["skin_temperature"], v["pain_temperature"], v["object_temperature"]
    if not start < pain:
        raise scope_error(CALC_ID, "pain_temperature must lie above skin_temperature.", "Check both.")
    if touched <= start:
        raise scope_error(CALC_ID, "the object is not hotter than the skin.", "For cold objects see mechanical/H-5302.")
    effusivity = math.sqrt(v["conductivity"] * v["density"] * v["specific_heat"])
    conductance = v["contact_conductance"]
    if not 1.0 <= effusivity <= 1e5 or not 1.0 <= conductance <= 1e6:
        raise scope_error(CALC_ID, "material or contact lie far outside those of real objects.", "Check the inputs.")
    share = _response(v["contact_time"], effusivity, conductance)
    if share < 1e-6:
        raise scope_error(CALC_ID, "the time is too short for heat to reach the tissue.", "Take 0.1 s or more.")
    skin = K_SKIN / math.sqrt(A_SKIN)
    out = {
        "tissue_temperature": start + share * (touched - start),
        "allowed_temperature": start + (pain - start) / share,
        "final_tissue": start + effusivity / (effusivity + skin) * (touched - start),
        "response": share,
    }
    wanted = (pain - start) / (touched - start)
    if _response(600.0, effusivity, conductance) >= wanted:
        low, high = 1e-3, 600.0
        for _ in range(100):
            middle = math.sqrt(low * high)
            low, high = (middle, high) if _response(middle, effusivity, conductance) < wanted else (low, middle)
        out["time_to_pain"] = high
    if out["tissue_temperature"] > pain:
        ctx.warn("pain", "The contact hurts before the time is over and may burn the skin.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Skin temperature on touching a hot surface and time to pain",
        version="1.0.0",
        summary=(
            "Temperature below the skin of a fingertip on a hot thick object, the time until pain begins, and the "
            "object temperature that can be touched for a given time, with the contact resistance of the finger."
        ),
        keywords=(
            "touch temperature",
            "skin contact temperature hot surface",
            "time to pain contact burn",
            "burn hazard touch",
            "safe touch time",
            "皮肤接触温度",
            "触摸热表面",
            "烫伤接触时间",
            "接触热表面疼痛时间",
            "可触摸温度",
        ),
        inputs=(
            temperature("object_temperature", "Temperature of the object before it is touched.", "t_o"),
            positive("conductivity", "Thermal conductivity of the touched material.", "W/(m*K)", "k"),
            positive("density", "Density of the material.", "kg/m**3", "ρ"),
            positive("specific_heat", "Specific heat of the material.", "J/(kg*K)", "c"),
            positive("contact_time", "Time of contact.", "s", "τ", hard_max=600.0),
            temperature(
                "skin_temperature",
                "Temperature of the skin before.",
                "t_h",
                default=32.5,
                default_reason="fingertip at rest, from the source",
            ),
            positive(
                "contact_conductance",
                "Conductance of the contact between skin and object.",
                "W/(m**2*K)",
                "H",
                default=1000.0,
                default_reason="fitted to tests on people in the source",
            ),
            temperature(
                "pain_temperature",
                "Temperature between epidermis and dermis at which pain begins.",
                "t_p",
                default=44.0,
                default_reason="from the source",
            ),
        ),
        outputs=(
            Output(
                "tissue_temperature",
                "Temperature 0.25 mm below the skin surface at the end of the contact.",
                "degC",
                "t_x",
            ),
            Output("allowed_temperature", "Object temperature that just does not hurt within the time.", "degC", "t_m"),
            Output("time_to_pain", "Time until pain begins, when it does within 600 s.", "s", "τ_p"),
            Output(
                "final_tissue",
                "Temperature below the skin after a very long contact with a thick object.",
                "degC",
                "t_e",
            ),
            Output(
                "response",
                "Share of the difference between object and skin that reaches the tissue in the time.",
                "1",
                "F",
            ),
        ),
        formulas=(
            "F(τ) = b/(b + b_h)·(erfc(ξ) − exp(κ·X + κ²·a_h·τ)·erfc(ξ + κ·√(a_h·τ))), ξ = X/(2·√(a_h·τ))",
            "b = √(k·ρ·c), b_h = k_h/√a_h, κ = H·(b + b_h)/(b·k_h)",
            "t_x = t_h + F·(t_o − t_h), t_m = t_h + (t_p − t_h)/F, F(τ_p) = (t_p − t_h)/(t_o − t_h)",
            "t_e = t_h + b/(b + b_h)·(t_o − t_h)",
            "k_h = 0.54 W/(m·K), a_h = 1.3·10⁻⁷ m²/s, X = 0.25 mm",
        ),
        assumptions=(
            ("Skin and object are thick bodies of even temperature that touch at the time 0; blood flow is left out."),
            "The numbers of the skin are those that matched tests of pain on touching with the finger.",
        ),
        limitations=(
            (
                "Pain comes before a burn, but people, skin thickness and grip differ: this is an estimate, not a "
                "medical limit."
            ),
            (
                "Thin sheet, foil and cladding over insulation cool under the finger, so they can be hotter; coatings "
                "change the result."
            ),
            "Where a safety standard or law sets a limit, that limit governs.",
        ),
        sources=(
            TOUCH,
            SKIN,
        ),
        related=(
            "mechanical/H-5302",
            "mechanical/P-803",
            "mechanical/H-2102",
        ),
        formula=_formula,
    )
)
