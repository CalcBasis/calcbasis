"""mechanical/J-9101 — earthquake forces on a light timber building (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..loads._gb_seismic_sources import gb50011
from ._common import GB_SCOPE, gb50005, scope_error

CALC_ID = "mechanical/J-9101"


def _formula(v, ctx):
    rows = v["storeys"]
    if v["storey"] > len(rows):
        raise scope_error(CALC_ID, f"the building has {len(rows)} storeys.", "Give the number of one of them.")
    if any(up["height"] <= down["height"] for down, up in zip(rows, rows[1:], strict=False)):
        raise scope_error(CALC_ID, "the storeys must go up from the ground.", "Give heights above the ground.")
    weight = sum(row["weight"] for row in rows) * (1.0 if len(rows) == 1 else 0.85)
    base = v["seismic_coefficient"] * weight
    total = sum(row["weight"] * row["height"] for row in rows)
    forces = [base * row["weight"] * row["height"] / total for row in rows]
    chosen = int(v["storey"]) - 1
    return {
        "storey_shear": sum(forces[chosen:]) * (1.15 if v["weak_storey"] == "yes" else 1.0),
        "storey_force": forces[chosen],
        "base_shear": base,
        "equivalent_weight": weight,
        "roof_joint_force": 1.2 * forces[-1],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Earthquake forces on a light timber building (GB 50005)",
        version="1.0.0",
        summary="Base shear, storey forces and storey shears of a light timber frame building of up to three storeys, with the full seismic coefficient that GB 50005 asks for.",
        keywords=(
            "earthquake",
            "seismic",
            "base shear",
            "storey shear",
            "地震作用",
            "底部剪力法",
            "楼层剪力",
            "抗震",
            "GB 50005",
            "timber",
            "light timber frame",
            "木结构",
            "轻型木结构",
        ),
        inputs=(
            Param(
                "seismic_coefficient",
                "Largest horizontal seismic coefficient of the site for frequent earthquakes, from mechanical/L-8003.",
                symbol="α_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "storeys",
                "Storeys from the ground up.",
                kind="table",
                fields=(
                    Param(
                        "weight",
                        "Representative gravity load at the top of the storey.",
                        unit="kN",
                        symbol="G_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "height",
                        "Height of this level above the ground.",
                        unit="m",
                        symbol="H_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=3,
            ),
            Param(
                "storey",
                "Storey that is wanted, counted from 1 at the ground.",
                symbol="i",
                required=False,
                default=1.0,
                default_reason="the lowest storey",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "weak_storey",
                "yes: this storey is weak or soft, and its shear rises by 1.15.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a regular building",
            ),
        ),
        outputs=(
            Output("storey_shear", "Characteristic shear force in this storey.", "kN", "V_i"),
            Output("storey_force", "Force at the top of this storey.", "kN", "F_i"),
            Output("base_shear", "Base shear.", "kN", "F_Ek"),
            Output("equivalent_weight", "Gravity load that counts.", "kN", "G_eq"),
            Output(
                "roof_joint_force",
                "Force at the top of the building for the joint between roof and wall, with the factor 1.2.",
                "kN",
                "F_r",
            ),
        ),
        formulas=(
            "F_Ek = α_1·G_eq, α_1 = α_max",
            "G_eq = 0.85·ΣG_i, one storey: G_1",
            "F_i = G_i·H_i·F_Ek/Σ(G_j·H_j)",
            "V_i = Σ F_j from storey i up, times 1.15 for a weak storey",
            "F_r = 1.2·F_n",
        ),
        assumptions=(
            "The mass sits at the levels, and the building is regular along its height.",
            "No extra force acts at the top, since these buildings are stiff.",
        ),
        limitations=(
            GB_SCOPE,
            "The results are characteristic values. Combine them with the partial factor for earthquakes before design.",
            "Irregular buildings need a response spectrum analysis (4.2.8). Post and beam or old timber houses need their own period, about 0.4 s to 0.7 s for traditional frames: use mechanical/L-8101.",
        ),
        sources=(
            gb50005("4.2.6, 4.2.9, 4.2.13", "Full coefficient, damping of 0.05 and the factors 1.15 and 1.2."),
            gb50011("5.2.1", "Base shear method with the equivalent weight of 0.85."),
        ),
        related=(
            "mechanical/L-8101",
            "mechanical/L-8003",
            "mechanical/J-9102",
            "mechanical/J-8007",
        ),
        formula=_formula,
    )
)
