"""mechanical/L-3306 — vortex shedding: critical velocity, Strouhal and Scruton numbers, EN 1991-1-4 Annex E.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_wind import DAMPING, DENSITY, FREQUENCY, MASS, en1991_1_4, interpolate, length, need, scruton

CALC_ID = "mechanical/L-3306"
STROUHAL_CIRCLE = 0.18  # Table E.1
RECTANGLE = ((0.5, 0.12), (1.0, 0.12), (2.0, 0.06), (3.0, 0.06), (3.5, 0.15), (5.0, 0.11), (10.0, 0.09))  # Figure E.1


def strouhal(v) -> float:
    if v["section"] == "circular":
        return STROUHAL_CIRCLE
    if v["section"] == "given":
        need(v, CALC_ID, ("strouhal_number",), "section given")
        return v["strouhal_number"]
    need(v, CALC_ID, ("depth",), "a rectangular section")
    ratio = v["depth"] / v["width"]
    if not 0.5 - 1e-9 <= ratio <= 10.0 + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: d/b = {ratio:.3g} is outside 0.5 to 10; the code does not allow extrapolation.",
            hint="Use section given with a Strouhal number from tests.",
        )
    return interpolate(RECTANGLE, ratio)


def _formula(v, ctx):
    b = v["width"]
    st = strouhal(v)
    vcrit = b * v["natural_frequency"] / st
    limit = 1.25 * v["mean_velocity"]
    out = {
        "critical_velocity": vcrit,
        "strouhal": st,
        "velocity_limit": limit,
        "velocity_ratio": vcrit / limit,
        "reynolds_number": b * vcrit / v["kinematic_viscosity"],
    }
    if (v["log_decrement"] is None) != (v["equivalent_mass"] is None):
        need(v, CALC_ID, ("log_decrement", "equivalent_mass"), "the Scruton number")
    if v["log_decrement"] is not None:
        out["scruton_number"] = scruton(v["log_decrement"], v["equivalent_mass"], v["air_density"], b)
    slender = True
    if v["length"] is not None:
        out["slenderness"] = max(v["length"], b) / min(v["length"], b)
        slender = out["slenderness"] > 6.0
    if vcrit <= limit and slender:
        ctx.warn("investigate", "v_crit does not exceed 1.25 v_m: the effect of vortex shedding must be investigated.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vortex shedding: critical wind velocity (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Critical wind velocity v_crit = b n/St for vortex shedding by EN 1991-1-4 Annex E.1, with the Strouhal "
            "number of circular and sharp-edged rectangular sections, the 1.25 v_m criterion, the Scruton number and "
            "the Reynolds number at the critical velocity."
        ),
        keywords=(
            "EN 1991-1-4",
            "vortex shedding",
            "critical wind velocity",
            "Strouhal number",
            "Scruton number",
            "vortex induced vibration",
            "欧标涡激振动",
            "临界风速",
            "斯特劳哈尔数",
            "斯克鲁顿数",
        ),  # fmt: skip
        inputs=(
            Param(
                "section",
                "circular, rectangular (sharp corners) or given (your own Strouhal number).",
                kind="choice",
                choices=("circular", "rectangular", "given"),
            ),  # fmt: skip
            length("width", "Crosswind width where the modal deflection is largest; outer diameter of a circle.", "b"),
            length("depth", "Depth of a rectangular section along the wind.", "d", required=False),
            Param(
                "strouhal_number",
                "Strouhal number, for section given.",
                symbol="St",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),  # fmt: skip
            FREQUENCY,
            Param(
                "mean_velocity",
                "Characteristic 10-minute mean wind velocity where shedding occurs.",
                unit="m/s",
                symbol="v_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            length("length", "Length or height of the structure, for the slenderness criterion.", "l", required=False),
            DAMPING,
            MASS,
            DENSITY,
            Param(
                "kinematic_viscosity",
                "Kinematic viscosity of the air.",
                unit="m^2/s",
                symbol="ν",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=15e-6,
                default_reason="Value given in E.1.3.4.",
            ),  # fmt: skip
        ),
        outputs=(
            Output("critical_velocity", "Critical wind velocity of the mode.", "m/s", "v_crit"),
            Output("velocity_limit", "Limit 1.25 v_m above which no check is needed.", "m/s", "1.25 v_m"),
            Output("velocity_ratio", "Critical velocity over the limit.", "1", "R_v"),
            Output("strouhal", "Strouhal number used.", "1", "S_t"),
            Output("scruton_number", "Scruton number.", "1", "Sc"),
            Output("reynolds_number", "Reynolds number at the critical velocity.", "1", "Re"),
            Output("slenderness", "Largest over smallest crosswind dimension.", "1", "l/b", intermediate=True),
        ),
        formulas=(
            "v_crit = b n_y/St",
            "no check needed when v_crit > 1.25 v_m",
            "Sc = 2 δ_s m_e/(ρ b²)",
            "Re = b v_crit/ν",
        ),
        assumptions=(
            "The Strouhal number of a circular section is 0.18 at every Reynolds number.",
            "Rectangular sections follow the lines of Figure E.1, read at their corner points.",
        ),
        limitations=(
            "Does not give the cross-wind amplitude or force (E.1.5).",
            "Where the ratio of largest to smallest crosswind dimension is 6 or less the code does not ask for the check.",
        ),
        sources=(
            en1991_1_4(
                "Annex E.1.2 and E.1.3, expressions (E.1), (E.2), (E.4), (E.5), Table E.1, Figure E.1",
                "St = 0.18 for circles, Figure E.1 for rectangles with 0.5 ≤ d/b ≤ 10; ν = 15·10⁻⁶ m²/s.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-3305", "mechanical/L-3309", "mechanical/L-3004"),
        formula=_formula,
    )
)
