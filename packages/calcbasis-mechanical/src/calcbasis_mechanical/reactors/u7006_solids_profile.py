"""mechanical/U-7006 — solids over the height of a slurry bubble column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._bubbles import GRAVITY
from ._common import exp_or_zero, nonnegative, own, positive, scope_error

CALC_ID = "mechanical/U-7006"


SOLIDS_REPORT = Source(
    title="Hydrodynamics of three-phase slurry Fischer-Tropsch bubble column reactors, final report (DOE/PC/90012-10, "
    "September 1990)",
    publisher="Texas A&M University for the US Department of Energy",
    license_status="public_domain",
    section="Chapter IV, equations 4.1 to 4.15",
    url="https://www.osti.gov/servlets/purl/5752379",
    note="Read as page images for the model, the settling velocity by Kato, which agreed with the tests, and the "
    "correlation of the report for the mixing of the solids.",
)


def _formula(v, ctx):
    u, d = v["gas_velocity"], v["column_diameter"]
    liquid = 1.0 - v["solids"] / v["solids_density"]
    if liquid <= 0.4:
        raise scope_error(CALC_ID, "the slurry would be a paste.", "Check solids and solids_density.")
    settling = 1.33 * (v["terminal_velocity"] / 1000.0) ** 0.75 * u**0.25 * liquid**2.5
    froude, reynolds = u / math.sqrt(GRAVITY * d), u * d * v["liquid_density"] / v["liquid_viscosity"] * 1000.0
    if not (0.014 <= froude <= 0.271 and 283.0 <= reynolds <= 7140.0):
        ctx.warn("outside_tests", "Fr or Re lies outside the tests behind the mixing coefficient.")
    peclet = 8.4 * (froude**6 / reynolds) ** 0.107
    mixing = u * d / peclet
    down, height, mean = liquid * settling, v["expanded_height"], v["solids"]
    number = down * height / mixing
    flow = v["slurry_velocity"] / 1000.0 / (1.0 - v["gas_holdup"])

    def share(x: float) -> float:
        if flow == 0.0:
            return exp_or_zero(-number * x) * (number / -math.expm1(-number) if number > 1e-12 else 1.0)
        # (w − v·exp(z))/(w − v) with z = (w − v)·(x − 1)·H/E, written so that w = v does no harm.
        z = (flow - down) * (x - 1.0) * height / mixing
        if z > 600.0:
            raise scope_error(CALC_ID, "the solids do not get up with this flow.", "Raise slurry_velocity.")
        slope = math.expm1(z) / z if abs(z) > 1e-12 else 1.0
        return 1.0 + down * (1.0 - x) * height / mixing * slope

    out = {
        "concentration": mean * share(v["level"]),
        "bottom": mean * share(0.0),
        "top": mean * share(1.0),
        "settling_velocity": 1000.0 * settling,
        "dispersion": 1e4 * mixing,
        "settling_number": number,
        "peclet": peclet,
    }
    if out["bottom"] > 0.5 * v["solids_density"]:
        ctx.warn("dense_bottom", "The bottom would be packed with solids: they will settle out.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Solids over the height of a slurry bubble column",
        version="1.0.0",
        summary=(
            "Concentration of catalyst or other solids over the height of a slurry bubble column with the "
            "sedimentation and dispersion model, at rest or with slurry flowing up, with the settling velocity "
            "and the mixing of the solids."
        ),
        keywords=(
            "axial solids distribution",
            "slurry bubble column catalyst profile",
            "sedimentation dispersion model",
            "solids dispersion coefficient",
            "Kato",
            "Fischer-Tropsch slurry",
            "浆态鼓泡塔",
            "固体轴向分布",
            "催化剂沉降",
            "沉降扩散模型",
            "固体扩散系数",
            "浆态床",
        ),
        inputs=(
            Param(
                "gas_velocity",
                "Superficial gas velocity.",
                unit="m/s",
                symbol="u_G",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("column_diameter", "Inner diameter of the column.", "m", "d_c"),
            positive("expanded_height", "Height of the bubbling slurry.", "m", "H_G"),
            Param(
                "gas_holdup",
                "Gas share of the bubbling slurry; needed with a slurry flow.",
                unit="1",
                symbol="ε_G",
                hard_min=0.0,
                hard_max=0.8,
                required=False,
                default=0.0,
                default_reason="only used with a slurry flow",
            ),
            positive(
                "terminal_velocity", "Settling velocity of one particle in the liquid (see S-1001).", "mm/s", "u_t"
            ),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_L"),
            positive("liquid_viscosity", "Viscosity of the liquid.", "mPa*s", "μ_L"),
            positive("solids_density", "Density of the particles, with liquid in the pores.", "kg/m**3", "ρ_s"),
            positive(
                "solids",
                "Solids per volume of slurry: the mean of the column without slurry flow, that of the feed with flow.",
                "kg/m**3",
                "C_m",
            ),
            nonnegative(
                "slurry_velocity",
                "Superficial velocity of the slurry upwards.",
                "mm/s",
                "u_s",
                required=False,
                default=0.0,
                default_reason="no slurry flow",
            ),
            Param(
                "level",
                "Height at which the concentration is wanted, as a share of the bubbling height.",
                unit="1",
                symbol="x",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
                default=0.5,
                default_reason="middle of the column",
            ),
        ),
        outputs=(
            Output("concentration", "Solids per volume of slurry at the level.", "kg/m**3", "C_x"),
            Output("bottom", "Solids at the bottom.", "kg/m**3", "C_B"),
            Output("top", "Solids at the top.", "kg/m**3", "C_T"),
            Output("settling_velocity", "Settling velocity among the other particles.", "mm/s", "u_p"),
            Output("dispersion", "Mixing coefficient of the solids.", "cm**2/s", "E_s"),
            Output("settling_number", "Settling against mixing over the height.", "1", "N_s"),
            Output("peclet", "Péclet number of the solids.", "1", "Pe_s"),
        ),
        formulas=(
            "u_p = 1.33·u_t^0.75·u_G^0.25·φ_L^2.5, φ_L = 1 − C_m/ρ_s",
            "E_s = u_G·d_c/Pe_s, Pe_s = 8.4·(Fr^6/Re)^0.107, Fr = u_G/√(g·d_c), Re = u_G·d_c·ρ_L/μ_L",
            "no flow: C_x = C_B·exp(−N_s·x), C_B = C_m·N_s/[1 − exp(−N_s)], N_s = φ_L·u_p·H_G/E_s",
            "flow: C_x = C_m·{w − φ_L·u_p·exp[(w − φ_L·u_p)·(x − 1)·H_G/E_s]}/(w − φ_L·u_p), w = u_s/(1 − ε_G)",
        ),
        assumptions=(
            "Particles of one size, holdup and mixing the same over the height.",
            "With flow the slurry leaves at the top with the solids of the feed, as it must in the steady state.",
        ),
        limitations=(
            (
                "The mixing was measured with particles of 20 to 44 µm in wax at 265 °C, in columns of 51 and 210 mm, "
                "for Fr of 0.014 to 0.271 and Re of 283 to 7140."
            ),
            "Particles of a few micrometres stay evenly spread, as the tests showed.",
            "The lift at the bottom must be strong enough: a layer that rests on the distributor is not covered.",
        ),
        sources=(
            SOLIDS_REPORT,
            own(
                "Profile with slurry flow",
                "Steady balance of the solids with settling, mixing and flow, closed by the outlet that carries the solids of the feed.",
            ),
        ),
        related=(
            "mechanical/U-7005",
            "mechanical/U-7201",
            "mechanical/U-3106",
            "mechanical/S-1001",
        ),
        formula=_formula,
    )
)
