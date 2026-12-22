"""mechanical/L-7115 — seismic force on non-structural elements, EN 1998-1 4.3.5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_seismic import GRAVITY, GROUND_ACCELERATION, en1998_1

CALC_ID = "mechanical/L-7115"


def _formula(v, ctx):
    if v["height"] > v["building_height"] * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the element height z is above the building height H.",
            hint="For an element on the roof use z = H.",
        )
    base = v["ground_acceleration"] / GRAVITY * v["soil_factor"]
    tuning = 1.0 + (1.0 - v["element_period"] / v["building_period"]) ** 2
    computed = base * (3.0 * (1.0 + v["height"] / v["building_height"]) / tuning - 0.5)
    coefficient = max(computed, base)
    if computed < base:
        ctx.warn("minimum_coefficient", "Expression (4.25) gives less than α S; the minimum S_a = α S is used.")
    return {
        "seismic_force": coefficient * v["weight"] * v["importance_factor"] / v["behaviour_factor"],
        "seismic_coefficient": coefficient,
        "ground_ratio": v["ground_acceleration"] / GRAVITY,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic force on non-structural elements and equipment (EN 1998-1)",
        version="1.0.0",
        summary=(
            "Horizontal force F_a = S_a W_a γ_a/q_a on parapets, signs, partitions, tanks and equipment in a building by "
            "EN 1998-1 4.3.5, with the seismic coefficient S_a from the height in the building and the period ratio "
            "T_a/T_1."
        ),
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "non-structural elements",
            "equipment anchorage",
            "appendages",
            "seismic coefficient Sa",
            "欧标非结构构件",
            "欧标设备抗震",
            "附属构件地震力",
        ),  # fmt: skip
        inputs=(
            Param(
                "weight", "Weight of the element.", unit="kN", symbol="W_a", hard_min=0.0, hard_min_exclusive=True
            ),  # fmt: skip
            GROUND_ACCELERATION,
            Param(
                "soil_factor",
                "Soil factor of the ground type (Tables 3.2 and 3.3, see mechanical/L-7003).",
                symbol="S",
                hard_min=0.5,
                hard_max=3.0,
            ),
            Param(
                "height",
                "Height of the element above the foundation or a rigid basement.",
                unit="m",
                symbol="z",
                hard_min=0.0,
            ),
            Param(
                "building_height",
                "Height of the building from the same level.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("element_period", "Fundamental period of the element.", unit="s", symbol="T_a", hard_min=0.0),
            Param(
                "building_period",
                "Fundamental period of the building in the direction considered.",
                unit="s",
                symbol="T_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "behaviour_factor",
                "Behaviour factor of the element: up to 1.0 for cantilevering parapets, signs and masts or tanks on legs "
                "that are unbraced over more than half their height; up to 2.0 for walls, partitions, facades, braced "
                "masts and tanks, and anchorage of cabinets and ceilings.",
                symbol="q_a",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "importance_factor",
                "Importance factor of the element: at least 1.5 for life safety equipment and for tanks with toxic or "
                "explosive contents.",
                symbol="γ_a",
                hard_min=1.0,
                hard_max=3.0,
                default=1.0,
                default_reason="All other elements (4.3.5.3(2)).",
            ),
        ),
        outputs=(
            Output("seismic_force", "Horizontal seismic force at the centre of mass.", "kN", "F_a"),
            Output("seismic_coefficient", "Seismic coefficient.", "1", "S_a"),
            Output("ground_ratio", "Design ground acceleration over gravity.", "1", "α"),
        ),
        formulas=(
            "F_a = S_a W_a γ_a/q_a",
            "S_a = α S {3(1 + z/H)/[1 + (1 − T_a/T_1)²] − 0.5} ≥ α S",
            "α = a_g/g",
        ),
        assumptions=("The force acts at the centre of mass in the most unfavourable horizontal direction.",),
        limitations=(
            "Elements of great importance or danger need floor response spectra (4.3.5.1(2)).",
            "Anchor design and relative displacements between floors are separate.",
        ),
        sources=(
            en1998_1(
                "4.3.5.2(2), (3), expressions (4.24) and (4.25); 4.3.5.3; 4.3.5.4, Table 4.4",
                "q_a limits 1.0 and 2.0; γ_a at least 1.5 for the listed elements, otherwise 1.0.",
            ),
        ),
        related=("mechanical/L-7002", "mechanical/L-7003", "mechanical/L-8201"),
        formula=_formula,
    )
)
