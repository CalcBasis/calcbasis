"""mechanical/L-2002 — wind directionality and importance factors, ASCE 7-02 Tables 6-4 and 6-1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-2002"

DIRECTIONALITY = {  # Table 6-4
    "building_main_frame": 0.85,
    "building_cladding": 0.85,
    "arched_roof": 0.85,
    "square_chimney_or_tank": 0.90,
    "hexagonal_chimney_or_tank": 0.95,
    "round_chimney_or_tank": 0.95,
    "solid_sign": 0.85,
    "open_sign_or_lattice_frame": 0.85,
    "trussed_tower_triangular_or_rectangular": 0.85,
    "trussed_tower_other": 0.95,
}
IMPORTANCE = {"I": 0.87, "II": 1.0, "III": 1.15, "IV": 1.15}  # Table 6-1
HURRICANE_SPEED = 100.0 * 0.44704


def _formula(v, ctx):
    warn_edition(ctx)
    kd = DIRECTIONALITY[v["structure"]] if v["load_combinations"] == "asce" else 1.0
    if v["load_combinations"] != "asce":
        ctx.warn(
            "not_calibrated", "K_d may be used only with the load combinations of ASCE 7-02 2.3 and 2.4; 1.0 was taken."
        )
    out = {"directionality_factor": kd}
    if v["occupancy_category"] is not None:
        imp = IMPORTANCE[v["occupancy_category"]]
        if v["occupancy_category"] == "I" and v["hurricane_prone"] == "yes":
            if v["wind_speed"] is None:
                ctx.warn(
                    "speed_missing",
                    "Category I in a hurricane-prone region: the factor is 0.77 above 100 mph; 0.87 was kept because no wind speed was given.",
                )
            elif v["wind_speed"] > HURRICANE_SPEED * (1.0 + 1e-9):
                imp = 0.77
        out["importance_factor"] = imp
        out["combined_factor"] = kd * imp
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind directionality factor K_d and importance factor (ASCE 7-02)",
        version="1.0.0",
        summary="Wind directionality factor K_d by type of structure and the wind importance factor I by occupancy category, to ASCE 7-02, for the velocity pressure.",
        keywords=(
            "ASCE 7-02",
            "wind directionality factor",
            "Kd",
            "wind importance factor",
            "hurricane prone region",
            "美标风荷载",
            "风向系数",
            "风荷载重要性系数",
        ),
        inputs=(
            Param("structure", "Type of structure (Table 6-4).", kind="choice", choices=tuple(DIRECTIONALITY)),
            Param(
                "occupancy_category",
                "Occupancy category (Table 1-1), to report the importance factor.",
                kind="choice",
                choices=tuple(IMPORTANCE),
                required=False,
            ),
            Param(
                "hurricane_prone",
                "Site in a hurricane-prone region.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="Outside hurricane-prone regions.",
            ),
            Param(
                "wind_speed",
                "Basic wind speed, 3-second gust; it matters for category I in hurricane-prone regions.",
                unit="m/s",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_combinations",
                "asce: the wind load goes into the load combinations of ASCE 7; other: any other combinations.",
                kind="choice",
                choices=("asce", "other"),
                default="asce",
                default_reason="Load combinations of the same standard.",
            ),
        ),
        outputs=(
            Output("directionality_factor", "Wind directionality factor.", "1", "K_d"),
            Output("importance_factor", "Wind importance factor.", "1", "I"),
            Output("combined_factor", "Product of both factors.", "1", "K_d I"),
        ),
        formulas=(
            "K_d = 0.85 for buildings, arched roofs, signs, lattice frames and triangular or rectangular towers",
            "K_d = 0.90 for square, 0.95 for hexagonal and round chimneys and tanks; 0.95 for other towers",
            "I = 0.87, 1.00, 1.15, 1.15 for categories I to IV; category I in hurricane-prone regions above 100 mph: 0.77",
            "combinations other than ASCE 7: K_d = 1.0",
        ),
        assumptions=("The importance factor belongs to the wind speed map of the 2002 edition.",),
        limitations=(
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
            "Do not use this importance factor with wind speeds that already belong to a risk category.",
        ),
        sources=(asce7_02("6.5.4.4, 6.5.5, Tables 6-1 and 6-4", "Directionality and importance factors for wind."),),
        related=(
            "mechanical/L-2007",
            "mechanical/L-2006",
        ),
        formula=_formula,
    )
)
