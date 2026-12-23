"""mechanical/D-1101 — moisture on wet and dry basis and the water to remove."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, INFLIBNET, positive, scope_error

CALC_ID = "mechanical/D-1101"


def ratio(calc_id: str, value: float, basis: str) -> float:
    """Water per dry solid."""
    if basis == "dry":
        return value
    if value >= 1.0:
        raise scope_error(calc_id, "on wet basis the moisture stays below 100 %.", "Set basis to dry.")
    return value / (1.0 - value)


def _formula(v, ctx):
    first = ratio(CALC_ID, v["moisture"], v["basis"])
    out = {"dry_basis": first, "wet_basis": first / (1.0 + first)}
    if v["wet_mass"] is not None:
        out["dry_solid"] = v["wet_mass"] / (1.0 + first)
        out["water"] = v["wet_mass"] - out["dry_solid"]
    if v["final_moisture"] is None:
        return out
    last = ratio(CALC_ID, v["final_moisture"], v["basis"])
    if last > first:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the final moisture is higher than the first one.",
            hint="Check whether the two were swapped.",
        )
    out["final_dry_basis"] = last
    out["final_wet_basis"] = last / (1.0 + last)
    out["removed_per_solid"] = first - last
    out["mass_loss"] = (first - last) / (1.0 + first)
    if v["wet_mass"] is not None:
        out["water_removed"] = out["dry_solid"] * (first - last)
        out["final_mass"] = out["dry_solid"] * (1.0 + last)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Moisture on wet and dry basis, water to remove",
        version="1.0.0",
        summary=(
            "Converts moisture between wet basis (per kg of wet material) and dry basis (per kg of dry solid), "
            "and gives the water to remove and the mass left when a material is dried."
        ),
        keywords=(
            "moisture content wet basis",
            "moisture content dry basis",
            "water removal drying",
            "dry solid mass",
            "weight loss on drying",
            "湿基含水率",
            "干基含水率",
            "含水率换算",
            "脱水量",
            "绝干物料",
            "干燥失重",
        ),
        inputs=(
            Param(
                "basis",
                "Basis of the moisture values given: wet is water per wet material, dry is water per dry solid.",
                kind="choice",
                choices=("wet", "dry"),
                required=True,
            ),
            Param(
                "moisture",
                "Moisture of the material. As a fraction, or in percent with the unit %.",
                unit="1",
                symbol="w",
                hard_min=0.0,
            ),
            Param(
                "final_moisture",
                "Moisture after drying, on the same basis.",
                unit="1",
                symbol="w_2",
                required=False,
                hard_min=0.0,
            ),
            positive(
                "wet_mass",
                "Mass of the material before drying. Masses can also be read as kg/h.",
                "kg",
                "m",
                required=False,
            ),
        ),
        outputs=(
            Output("dry_basis", "Water per dry solid at the start.", "1", "X_1"),
            Output("wet_basis", "Water per wet material at the start.", "1", "x_1"),
            Output("dry_solid", "Dry solid.", "kg", "m_s"),
            Output("water", "Water in the material at the start.", "kg", "m_w"),
            Output("final_dry_basis", "Water per dry solid at the end.", "1", "X_2"),
            Output("final_wet_basis", "Water per wet material at the end.", "1", "x_2"),
            Output("removed_per_solid", "Water removed per dry solid.", "1", "ΔX"),
            Output("mass_loss", "Share of the mass lost.", "1", "y_m"),
            Output("water_removed", "Water removed.", "kg", "m_v"),
            Output("final_mass", "Mass after drying.", "kg", "m_2"),
        ),
        formulas=(
            "X = x/(1 − x), x = X/(1 + X)",
            "m_s = m/(1 + X_1), m_w = m − m_s",
            "ΔX = X_1 − X_2, y_m = ΔX/(1 + X_1)",
            "m_v = m_s·ΔX, m_2 = m_s·(1 + X_2)",
        ),
        assumptions=(("Only water leaves; the dry solid stays the same."),),
        limitations=(
            (
                "Equal steps on wet basis are not equal amounts of water. Use the dry basis for drying times and "
                "balances."
            ),
        ),
        sources=(
            BALANCE,
            INFLIBNET,
        ),
        related=(
            "mechanical/D-4004",
            "mechanical/D-4101",
        ),
        formula=_formula,
    )
)
