"""mechanical/Y-8204 — coating mass and thickness."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import COAT_BALANCE, one_of, scope_error

CALC_ID = "mechanical/Y-8204"


def _formula(v, ctx):
    both = v["sides"] == "both"
    share = v["first_side_share"] / 100.0 if both else 1.0
    if not both and v["first_side_share"] != 50.0:
        raise scope_error(CALC_ID, "first_side_share needs a mass counted on both sides.", "Set sides to both.")
    if one_of(CALC_ID, v, ("coating_mass", "thickness")) == "thickness":
        if share <= 0.0:
            raise scope_error(CALC_ID, "the first side has no coating.", "Give the coated side as the first one.")
        mass = v["thickness"] * v["coating_density"] / share
    else:
        mass = v["coating_mass"]
    first = share * mass / v["coating_density"]
    second = (1.0 - share) * mass / v["coating_density"]
    out = {"first_side": first, "second_side": second, "mass_per_area": mass}
    if v["sheet_thickness"] is not None:
        out["total_thickness"] = v["sheet_thickness"] + (first + second) / 1000.0
        out["mass_per_tonne"] = mass / (v["sheet_density"] * v["sheet_thickness"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Coating mass and thickness",
        version="1.0.0",
        summary="Thickness per side from the coating mass per area and back, for sheet coated on both sides with different masses or for parts, with the zinc per tonne of sheet.",
        keywords=(
            "galvanizing",
            "zinc coating mass",
            "g/m2 to micron",
            "Z275",
            "coating thickness",
            "镀锌量",
            "锌层厚度",
            "镀锌层重量",
            "克每平方米",
        ),
        inputs=(
            Param(
                "coating_mass",
                "Coating mass per area, as the sum of the sides given in sides.",
                unit="g/m**2",
                symbol="m_A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Thickness on one side, to get the mass.",
                unit="um",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("sides", "Number of sides over which the mass is counted.", kind="choice", choices=("one", "both")),
            Param(
                "coating_density",
                "Density of the coating.",
                unit="g/cm**3",
                symbol="ρ",
                required=False,
                default=7.14,
                default_reason="zinc",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_side_share",
                "Share of the first side when both sides differ.",
                unit="percent",
                symbol="p_1",
                required=False,
                default=50.0,
                default_reason="both sides alike",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "sheet_thickness",
                "Thickness of the bare sheet, for the zinc per tonne.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sheet_density",
                "Density of the sheet.",
                unit="g/cm**3",
                symbol="ρ_s",
                required=False,
                default=7.85,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("first_side", "Thickness on the first side.", "um", "s_1"),
            Output("second_side", "Thickness on the second side; zero when one side is counted.", "um", "s_2"),
            Output("mass_per_area", "Coating mass over the sides counted.", "g/m**2", "m_t"),
            Output("total_thickness", "Sheet with the coating.", "mm", "h_t"),
            Output("mass_per_tonne", "Coating per tonne of bare sheet.", "kg/tonne", "m_s"),
        ),
        formulas=(
            "s_1 = p_1·m_A/ρ, s_2 = (1 − p_1)·m_A/ρ",
            "m_t = ρ·(s_1 + s_2)",
            "m_s = m_t/(ρ_s·h)",
        ),
        assumptions=("The coating is dense and even.",),
        limitations=(
            "Coatings from hot dipping of parts contain iron and are a little lighter than zinc.",
            "Designations such as Z275 count both sides together and are minimum means of a test; look up the rule in the product standard.",
        ),
        sources=(COAT_BALANCE,),
        related=(
            "mechanical/Y-8202",
            "mechanical/G-8603",
            "mechanical/A-8306",
        ),
        formula=_formula,
    )
)
