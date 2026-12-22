"""mechanical/L-9101 — vehicle impact force, EN 1991-1-7 4.3 and GB 50009-2012 10.3.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_accidental import en1991_1_7
from ._gb_live_sources import gb50009

CALC_ID = "mechanical/L-9101"

# traffic -> force along travel on a column or wall, force on a superstructure, kN (Tables 4.1 and 4.2)
ROADS = {
    "main_road": (1000.0, 500.0),
    "rural_road": (750.0, 375.0),
    "urban_road": (500.0, 250.0),
    "courtyard_or_garage_lorries": (150.0, 75.0),
    "courtyard_or_garage_cars": (50.0, 75.0),
}


def _formula(v, ctx):
    if v["standard"] == "gb":
        if v["member"] == "superstructure":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: GB 50009 10.3.2 gives no force on a superstructure.",
                hint="Use member support, or standard en.",
            )
        force = v["vehicle_mass"] * v["speed"] / v["impact_time"]
        height = 0.5 if v["vehicle"] == "small" else 1.5
        return {
            "force_along": force,
            "force_across": 0.5 * force,
            "lowest_height": height,
            "highest_height": height,
        }
    traffic = v["traffic"]
    if traffic is None:
        raise CalcError("missing_input", f"{CALC_ID}: standard en needs traffic.", hint="The type of road or yard.")
    support, above = ROADS[traffic]
    if v["member"] == "superstructure":
        if v["clearance"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a superstructure needs its clearance above the road.",
                hint="The physical clearance at the point of impact.",
            )
        low, high = v["full_force_clearance"], v["free_clearance"]
        if high <= low:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: free_clearance must be above full_force_clearance.",
                hint="Recommended 6.0 m and 5.0 m.",
            )
        factor = min(max((high - v["clearance"]) / (high - low), 0.0), 1.0)
        if factor == 0.0:
            ctx.warn("no_impact", "The clearance is large enough: no impact on the superstructure is considered.")
        return {"force_along": factor * above, "clearance_factor": factor}
    cars = traffic == "courtyard_or_garage_cars"
    width = 1.5 if v["member_width"] is None else min(1.5, v["member_width"])
    return {
        "force_along": support,
        "force_across": 0.5 * support,
        "lowest_height": 0.5,
        "highest_height": 0.5 if cars else 1.5,
        "area_height": 0.25 if cars else 0.5,
        "area_width": width,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vehicle impact force on columns, walls and bridges",
        version="1.0.0",
        summary="Equivalent static force of a road vehicle that hits a column, a wall or a structure above the road, with its height and area, by EN 1991-1-7 4.3 or GB 50009-2012 10.3.2.",
        keywords=(
            "EN 1991-1-7",
            "GB 50009",
            "vehicle impact",
            "vehicle collision",
            "car impact on column",
            "lorry impact",
            "accidental action",
            "车辆撞击力",
            "汽车撞击荷载",
            "车库柱撞击",
            "偶然荷载",
        ),
        inputs=(
            Param(
                "standard",
                "en: EN 1991-1-7 with recommended values; gb: GB 50009-2012.",
                kind="choice",
                choices=("en", "gb"),
            ),
            Param(
                "member",
                "support: column or wall next to the road; superstructure: beam or deck above it (en only).",
                kind="choice",
                choices=("support", "superstructure"),
                default="support",
                default_reason="Most common case.",
            ),
            Param(
                "traffic",
                "Road or yard, for standard en. main_road: motorways, country national and main roads. Lorry: gross weight above 3.5 t.",
                kind="choice",
                choices=tuple(ROADS),
                required=False,
            ),
            Param(
                "member_width",
                "Width of the member that is hit, for the loaded area (en).",
                unit="m",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clearance",
                "Clearance between the road and the superstructure (en).",
                unit="m",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "full_force_clearance",
                "Clearance up to which the full force acts, plus allowances for sag, deflection and settlement (en).",
                unit="m",
                symbol="h_0",
                default=5.0,
                default_reason="Recommended value.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "free_clearance",
                "Clearance from which no impact is considered, plus the same allowances and future resurfacing (en).",
                unit="m",
                symbol="h_1",
                default=6.0,
                default_reason="Recommended value.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vehicle_mass",
                "Mass of the vehicle with its load (gb).",
                unit="t",
                symbol="m",
                default=15.0,
                default_reason="GB 50009 10.3.2, when no data are known.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Speed of the vehicle (gb).",
                unit="m/s",
                symbol="v",
                default=22.2,
                default_reason="GB 50009 10.3.2, when no data are known.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "impact_time",
                "Duration of the impact (gb).",
                unit="s",
                symbol="t",
                default=1.0,
                default_reason="GB 50009 10.3.2, when no data are known.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vehicle",
                "Size of the vehicle, for the height of the force (gb).",
                kind="choice",
                choices=("small", "large"),
                default="large",
                default_reason="Belongs to the default mass of 15 t.",
            ),
        ),
        outputs=(
            Output("force_along", "Force in the direction of travel.", "kN", "F_dx"),
            Output(
                "force_across",
                "Force perpendicular to the direction of travel. Not at the same time as the other.",
                "kN",
                "F_dy",
            ),
            Output("lowest_height", "Lowest height of the force above the road.", "m", "h_low"),
            Output("highest_height", "Highest height of the force above the road.", "m", "h_high"),
            Output("area_height", "Height of the loaded area.", "m", "a"),
            Output("area_width", "Width of the loaded area.", "m", "b_a"),
            Output("clearance_factor", "Reduction factor for the clearance.", "1", "r_F"),
        ),
        formulas=(
            "GB: F_dx = m v/t, F_dy = 0.5 F_dx",
            "EN: F_dx = 1000, 750, 500, 150, 50 kN by road type, F_dy = 0.5 F_dx",
            "EN superstructure: F = r_F F_dx, r_F = (h_1 − h)/(h_1 − h_0), 0 to 1, F_dx = 500, 375, 250, 75 kN",
        ),
        assumptions=(
            "Hard impact: the vehicle absorbs the energy.",
            "The two directions are not combined.",
        ),
        limitations=(
            "The forces are indicative; the National Annex or the project can set others.",
            "Barriers, distance from the road (EN 1991-1-7 Annex C, mechanical/L-9106) and rail traffic are not included.",
        ),
        sources=(
            en1991_1_7(
                "4.3.1, Table 4.1 and Figure 4.1; 4.3.2, Table 4.2 and Figure 4.2",
                "Forces, heights 0.5 m to 1.5 m, areas 0.25 m or 0.5 m by at most 1.5 m, clearances 5.0 m and 6.0 m.",
            ),
            gb50009(
                "10.3.2, expression (10.3.2)",
                "Mass 15 t, speed 22.2 m/s and time 1.0 s when no data are known; heights 0.5 m and 1.5 m; 50 % across.",
            ),
        ),
        related=(
            "mechanical/L-9106",
            "mechanical/L-9102",
            "mechanical/L-1214",
        ),
        formula=_formula,
    )
)
