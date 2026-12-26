"""mechanical/N-2201 — cooling load of walls and roofs by the CLTD."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_CLTD

CALC_ID = "mechanical/N-2201"


def _formula(v, ctx):
    add = v["correction"]
    rows = v["parts"]
    area = sum(r["area"] for r in rows)
    load = sum(r["transmittance"] * r["area"] * (r["cltd"] + add) for r in rows)
    conductance = sum(r["transmittance"] * r["area"] for r in rows)
    if all(r["cltd"] + add <= 0.0 for r in rows):
        ctx.warn("no_load", "No part has a positive temperature difference. The envelope cools the zone at this hour.")
    out = {
        "load": load,
        "area": area,
        "load_per_area": load / area,
        "mean_transmittance": conductance / area,
        "mean_cltd": load / conductance if conductance > 0.0 else 0.0,
        "largest": max(r["transmittance"] * r["area"] * (r["cltd"] + add) for r in rows),
    }
    if v["floor_area"] is not None:
        out["floor_load"] = load / v["floor_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling load of walls, roofs and doors by the cooling load temperature difference (CLTD)",
        version="1.0.0",
        summary=(
            "Cooling load that the sun and the warm air put through opaque walls, roofs and doors with the "
            "cooling load temperature difference of the ASHRAE tables, part by part, with the load per area of "
            "floor."
        ),
        keywords=(
            "cooling load temperature difference",
            "CLTD method",
            "wall cooling load",
            "roof cooling load",
            "opaque envelope cooling load",
            "冷负荷温差",
            "CLTD 法",
            "外墙冷负荷",
            "屋面冷负荷",
            "围护结构冷负荷",
        ),
        inputs=(
            Param(
                "parts",
                "Walls, roofs and opaque doors of the zone at this hour.",
                kind="table",
                min_rows=1,
                max_rows=60,
                fields=(
                    Param(
                        "transmittance",
                        "Heat transfer coefficient (U value) of the part.",
                        unit="W/(m**2*K)",
                        symbol="U",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("area", "Area of the part.", unit="m**2", symbol="A", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "cltd",
                        "Cooling load temperature difference of the part at this hour, from the tables for its construction, direction and hour.",
                        unit="delta_degC",
                        symbol="CLTD",
                        hard_min=-30.0,
                        hard_max=80.0,
                    ),
                ),
            ),
            Param(
                "correction",
                "Correction added to every cooling load temperature difference, for a room or a mean outdoor temperature that differs from the one the table was made for. Look it up; the lecture gives none.",
                unit="delta_degC",
                symbol="ΔCLTD",
                hard_min=-25.0,
                hard_max=25.0,
                default=0.0,
                default_reason="the table is used as it stands",
            ),
            Param(
                "floor_area",
                "Floor area of the zone, for the load per area.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("load", "Cooling load of all the parts.", "W", "Q"),
            Output("area", "Area of all the parts.", "m**2", "A"),
            Output("load_per_area", "Load per m² of the parts.", "W/m**2", "q"),
            Output("mean_transmittance", "Area weighted mean of the heat transfer coefficients.", "W/(m**2*K)", "U_m"),
            Output("mean_cltd", "Area weighted mean of the corrected temperature differences.", "delta_degC", "CLTD_m"),
            Output("largest", "Load of the part with the largest load.", "W", "Q_max"),
            Output("floor_load", "Load per m² of floor.", "W/m**2", "q_f"),
        ),
        formulas=(
            "Q = Σ U·A·(CLTD + ΔCLTD)",
            "U_m = Σ U·A / Σ A, CLTD_m = Σ U·A·(CLTD + ΔCLTD) / Σ U·A",
            "q = Q / Σ A, q_f = Q / A_f",
        ),
        assumptions=(
            (
                "The cooling load temperature difference already holds the sun on the surface, the heat the wall "
                "stores and the delay, so no sol-air temperature and no decrement factor are used here."
            ),
            "All the parts belong to the same hour.",
        ),
        limitations=(
            (
                "The tables of cooling load temperature differences are not part of this calculation. They are "
                "inputs, and they hold for one set of conditions: another latitude, another month, another colour or "
                "another mean outdoor temperature needs the correction that the handbook gives."
            ),
            (
                "The method is a table method. Where the building is heavy or the use is unusual, an hourly "
                "simulation is more accurate."
            ),
            (
                "Glass is not meant here. Its conduction can be put in as a part, but its sun belongs in "
                "mechanical/N-2202."
            ),
        ),
        sources=(NPTEL_CLTD,),
        related=(
            "mechanical/N-2101",
            "mechanical/N-2202",
            "mechanical/N-2106",
            "mechanical/N-2204",
            "mechanical/H-7006",
        ),
        formula=_formula,
    )
)
