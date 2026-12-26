"""mechanical/N-1210 — fresh air system of a dwelling."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import JGJ_440_AIR, missing, scope_error

CALC_ID = "mechanical/N-1210"


def _changes(area: float) -> float:
    """Table 4.2.1 of JGJ/T 440, 1/h."""
    return 0.70 if area <= 10.0 else 0.60 if area <= 20.0 else 0.50 if area <= 50.0 else 0.45


def _formula(v, ctx):
    rooms, height = v["bedrooms"], v["height"]
    if sum(r["area"] for r in rooms) + v["living_area"] > v["floor_area"] * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, "the rooms are larger than the dwelling.", "Check floor_area and the areas of the rooms."
        )
    if v["indoor_co2"] <= v["outdoor_co2"]:
        raise scope_error(
            CALC_ID, "the outdoor air has too much carbon dioxide.", "indoor_co2 must exceed outdoor_co2."
        )
    per_person = v["floor_area"] / v["persons"]
    changes = _changes(per_person)
    dilute = v["generation"] / (1000.0 * (v["indoor_co2"] - v["outdoor_co2"]))
    beds = [max(r["area"] * height * changes, r["sleepers"] * dilute) for r in rooms]
    living = v["living_area"] * height * changes
    least = v["floor_area"] * height * changes
    out = {
        "design_flow": max(least, sum(beds) + living),
        "minimum_flow": least,
        "rooms_flow": sum(beds) + living,
        "living_flow": living,
        "largest_bedroom_flow": max(beds),
        "air_changes": changes,
        "area_per_person": per_person,
    }
    dust = v["indoor_dust"], v["outdoor_dust"]
    if (dust[0] is None) != (dust[1] is None):
        raise missing(CALC_ID, "the filter needs both concentrations.", "Give indoor_dust and outdoor_dust.")
    if dust[0] is not None:
        out["filter_efficiency"] = max(0.0, 1.0 - dust[0] / dust[1]) if dust[1] > 0.0 else 0.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fresh air system of a dwelling: air flow and fine dust filter (JGJ/T 440)",
        version="1.0.0",
        summary=(
            "Design air flow of the fresh air system of a dwelling after JGJ/T 440-2018 from its area, height and "
            "persons, the flow of each bedroom with the check for carbon dioxide, and the efficiency of the "
            "filters for fine dust."
        ),
        keywords=(
            "dwelling ventilation",
            "residential fresh air system",
            "bedroom CO2",
            "air changes per person area",
            "PM2.5 filter dwelling",
            "whole house ventilation",
            "住宅新风系统",
            "住宅新风量",
            "卧室新风量",
            "人均居住面积",
            "综合净化效率",
            "换气次数法",
        ),
        inputs=(
            Param(
                "floor_area",
                "Living area of the dwelling.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Clear height of the rooms.",
                unit="m",
                symbol="h_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param("persons", "Persons who live there.", symbol="n_p", hard_min=1.0, hard_max=100.0, whole=True),
            Param(
                "bedrooms",
                "Bedrooms.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    Param(
                        "area",
                        "Floor area of the bedroom.",
                        unit="m**2",
                        symbol="A_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "sleepers", "Persons who sleep in it.", symbol="n_i", hard_min=1.0, hard_max=20.0, whole=True
                    ),
                ),
            ),
            Param(
                "living_area",
                "Floor area of the living room.",
                unit="m**2",
                symbol="A_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "generation",
                "Carbon dioxide that a sleeping adult breathes out.",
                unit="L/h",
                symbol="g_c",
                hard_min=0.0,
                default=14.4,
                default_reason="sleeping adult, explanation of clause 4.2.2",
            ),
            Param(
                "indoor_co2",
                "Highest share of carbon dioxide in the air of the room.",
                symbol="y_2",
                hard_min=0.0,
                hard_max=0.05,
                default=0.001,
                default_reason="0.1 %, clause 4.2.2",
            ),
            Param(
                "outdoor_co2",
                "Share of carbon dioxide in the outdoor air.",
                symbol="y_0",
                hard_min=0.0,
                hard_max=0.05,
                default=0.0004,
                default_reason="0.04 %, clause 4.2.2",
            ),
            Param(
                "indoor_dust",
                "Fine dust (PM2.5) allowed in the rooms.",
                unit="ug/m**3",
                symbol="C_in",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "outdoor_dust",
                "Fine dust outdoors: mean of the days exceeded on five days a year.",
                unit="ug/m**3",
                symbol="C_out",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("design_flow", "Design flow of the fresh air.", "m**3/h", "Q_o"),
            Output("minimum_flow", "Flow from the air changes of the whole dwelling.", "m**3/h", "Q_min"),
            Output("rooms_flow", "Sum of bedrooms and living room.", "m**3/h", "Q_r"),
            Output("living_flow", "Flow of the living room.", "m**3/h", "Q_w"),
            Output("largest_bedroom_flow", "Largest flow of a bedroom.", "m**3/h", "Q_bm"),
            Output("air_changes", "Air changes of the table.", "1/h", "n"),
            Output("area_per_person", "Living area per person.", "m**2", "F_p"),
            Output("filter_efficiency", "Efficiency needed for fine dust.", "1", "E_p"),
        ),
        formulas=(
            "F_p = A_f/n_p",
            "n = 0.70 (F_p ≤ 10 m²), 0.60 (≤ 20 m²), 0.50 (≤ 50 m²), 0.45 (> 50 m²) 1/h",
            "Q_min = A_f·h_r·n",
            "Q_bi = max[A_i·h_r·n, n_i·g_c/(1000·(y_2 − y_0))], Q_bm = max(Q_bi)",
            "Q_w = A_w·h_r·n",
            "Q_r = Σ Q_bi + Q_w",
            "Q_o = max(Q_min, Q_r)",
            "E_p = 1 − C_in/C_out",
        ),
        assumptions=(
            "The outdoor air goes to bedrooms and living room and leaves through kitchen and bathroom.",
            "The room does not hold sources of dust, and leaks bring in none.",
        ),
        limitations=(
            "The flow is for the fresh air system. Range hood and bathroom fan need their own make-up air.",
            (
                "The standard takes the efficiency from the outdoor air only. For leaks, sources and air cleaners use "
                "mechanical/N-1204."
            ),
            "JGJ/T 440 is a recommended standard. The air changes are those of GB 50736.",
        ),
        sources=(JGJ_440_AIR,),
        related=(
            "mechanical/N-1201",
            "mechanical/N-1203",
            "mechanical/N-5110",
        ),
        formula=_formula,
    )
)
