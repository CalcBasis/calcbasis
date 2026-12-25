"""mechanical/R-8407 — Strength in a fire, zone method (EN 1992-1-2)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    CYLINDER,
    check_range,
)
from ._fire_en import AGGREGATE, BAR_PROCESS, SCOPE_FIRE, concrete_in_fire, en1992_fire, steel_in_fire

CALC_ID = "mechanical/R-8407"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("en1992", f, fy, CALC_ID)
    heat = [v[f"zone_{i}"] for i in range(1, 7)]
    zones = [t for t in heat if t is not None]
    if heat[: len(zones)] != zones:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a zone is left out between two others.",
            hint="Fill the zones from the hot face inwards.",
        )
    if any(b > a * (1.0 + 1e-9) for a, b in zip(zones, zones[1:], strict=False)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the zones must get cooler from the face inwards.",
            hint="zone_1 is at the hot face.",
        )
    middle = v["middle_temperature"]
    count = len(zones)
    each = [concrete_in_fire(v["aggregate"], t)[0] for t in zones]
    mean = (1.0 - 0.2 / count) / count * sum(each)
    core = concrete_in_fire(v["aggregate"], middle)[0]
    if core <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the concrete has no strength left at the middle.",
            hint="Make the part thicker or the fire shorter.",
        )
    two = v["hot_sides"] == "two"
    half = v["thickness"] / 2.0 if two else v["thickness"]
    slender = v["member"] == "column_or_wall"
    damage = half * (1.0 - min((mean / core) ** (1.3 if slender else 1.0), 1.0))
    left = v["thickness"] - (2.0 if two else 1.0) * damage
    result = {
        "damaged_depth": damage,
        "reduced_thickness": left,
        "mean_factor": mean,
        "middle_factor": core,
        "concrete_stress": core * f,
        "zones": float(count),
    }
    steel, d = v["steel_area"], v["effective_depth"]
    if steel is not None:
        if slender or not two or d is None or v["bar_temperature"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the bending strength needs a beam with two hot sides, effective_depth and bar_temperature.",
                hint="thickness is then the width of the beam.",
            )
        factor = steel_in_fire(v["bar_process"], v["bar_temperature"])[0]
        if factor <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: at {v['bar_temperature']:g} °C the bars have no strength left.",
                hint="Check bar_temperature; the strength of steel ends at 1200 °C.",
            )
        pull = steel * factor * fy
        block_depth = pull / (left * core * f)
        if block_depth > 0.5 * d:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the bars are too strong for the concrete that is left.",
                hint="Make the beam wider, or count fewer bars.",
            )
        strength = pull * (d - block_depth / 2.0) / 1e6
        result.update({"bar_factor": factor, "block_depth": block_depth, "bending_strength": strength})
        if v["moment"] is not None:
            result["utilization"] = 100.0 * v["moment"] / strength
            if v["moment"] > strength * (1.0 + 1e-9):
                ctx.warn("overloaded", "The moment in the fire is above the strength.")
    elif d is not None or v["bar_temperature"] is not None or v["moment"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the bending strength needs steel_area.",
            hint="Give steel_area, or leave the other inputs for bending out.",
        )
    if v["length"] is not None:
        if not slender:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: length belongs to column_or_wall.", hint="Leave it out for a beam."
            )
        side = v["length"] - (2.0 * damage if v["hot_ends"] == "yes" else 0.0)
        if side <= 0.0:
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: nothing is left of the length.", hint="Check length and the temperatures."
            )
        result["concrete_force"] = left * side * core * f / 1e3
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Strength in a fire, zone method (EN 1992-1-2)",
        version="1.0.1",
        summary="Depth of the damaged concrete at a surface in a fire from the mean temperatures of zones, and the strength of the smaller section that is left, by the zone method of EN 1992-1-2, Annex B.2.",
        keywords=(
            "fire",
            "zone method",
            "damaged zone",
            "reduced section",
            "temperature",
            "Annex B",
            "EN 1992-1-2",
            "Eurocode 2",
            "欧标",
            "抗火",
            "分区法",
            "损伤层厚度",
        ),
        inputs=(
            Param(
                "member",
                "beam_or_slab, or column_or_wall, for which second order effects count.",
                kind="choice",
                choices=("beam_or_slab", "column_or_wall"),
            ),
            Param(
                "hot_sides",
                "two: fire on both opposite sides. one: fire on one side only.",
                kind="choice",
                choices=("two", "one"),
            ),
            positive("thickness", "Whole thickness between the two sides. For a beam its width.", "mm", "b"),
            positive(
                "zone_1",
                "Mean temperature of zone 1, at the hot face. The zones have equal depth and fill half of the thickness, or all of it for one hot side.",
                "degC",
                "θ_1",
            ),
            positive("zone_2", "Mean temperature of zone 2.", "degC", "θ_2"),
            positive("zone_3", "Mean temperature of zone 3.", "degC", "θ_3"),
            positive("zone_4", "Mean temperature of zone 4.", "degC", "θ_4", False),
            positive("zone_5", "Mean temperature of zone 5.", "degC", "θ_5", False),
            positive("zone_6", "Mean temperature of zone 6.", "degC", "θ_6", False),
            positive(
                "middle_temperature",
                "Temperature at the middle plane, or at the cold face for one hot side.",
                "degC",
                "θ_M",
            ),
            AGGREGATE,
            CYLINDER,
            Param(
                "yield_strength",
                "Characteristic yield strength of the bars.",
                unit="MPa",
                symbol="f_yk",
                default=500.0,
                default_reason="B500 bars",
                hard_min=250.0,
                hard_max=600.0,
            ),
            positive(
                "steel_area",
                "Bars in tension, for the bending strength of a beam that is pulled at the bottom.",
                "mm**2",
                "A_s",
                False,
            ),
            positive("effective_depth", "Effective depth of these bars.", "mm", "d", False),
            positive("bar_temperature", "Mean temperature of these bars.", "degC", "θ_s", False),
            BAR_PROCESS,
            positive("moment", "Design moment in the fire, for a check.", "kN*m", "M_fi", False),
            positive(
                "length",
                "Other side of a column, or the length of a wall, for the force of the concrete.",
                "mm",
                "h",
                False,
            ),
            Param(
                "hot_ends",
                "yes: fire acts on the ends of this length as well.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="a column with fire on all sides",
            ),
        ),
        outputs=(
            Output("damaged_depth", "Depth of the damaged concrete at each hot side.", "mm", "a_z"),
            Output("reduced_thickness", "Thickness that is left.", "mm", "b_r"),
            Output("concrete_stress", "Strength of the concrete that is left.", "MPa", "f_cM"),
            Output("mean_factor", "Mean strength of the zones over the strength when cold.", "1", "k_cm"),
            Output("middle_factor", "The same at the middle.", "1", "k_cM"),
            Output("bending_strength", "Bending strength in the fire.", "kN*m", "M_R"),
            Output("utilization", "Moment over strength.", "percent", "η"),
            Output("block_depth", "Depth of the pressed concrete, with an even stress.", "mm", "x_b"),
            Output("bar_factor", "Strength of the bars over that when cold.", "1", "k_s"),
            Output(
                "concrete_force",
                "Axial force that the concrete can carry, without bars and without second order effects.",
                "kN",
                "N_c",
            ),
            Output("zones", "Number of zones.", "1", "n"),
        ),
        formulas=(
            "w = b/2 for two hot sides, w = b for one",
            "k_c for θ from Table 3.1 of EN 1992-1-2",
            "k_cm = (1 − 0.2/n)/n·Σk_c(θ_i)",
            "Beams, slabs: a_z = w·(1 − k_cm/k_cM); columns, walls: a_z = w·[1 − (k_cm/k_cM)^1.3]",
            "b_r = b − 2·a_z, or b − a_z for one hot side, f_cM = k_cM·f_ck",
            "x_b = A_s·k_s·f_yk/(b_r·f_cM), M_R = A_s·k_s·f_yk·(d − x_b/2)",
            "N_c = b_r·h_r·f_cM, h_r = h − 2·a_z with hot ends, else h",
        ),
        assumptions=(
            "The partial factors in a fire are 1.0.",
            "The concrete that is left has the strength of the middle.",
            "The top of a beam is cold, so its height stays.",
        ),
        limitations=(
            SCOPE_FIRE,
            "You need the temperatures, for example from Annex A of EN 1992-1-2 or from a test. This page does not work them out.",
            "The code gives the method for the standard fire only.",
            "The bars keep their place but not their strength. Bars outside the smaller section still count, with their temperature.",
            "Concrete that falls off and shear need their own checks.",
            "Columns also need second order effects in the fire.",
        ),
        sources=(
            en1992_fire("Annex B.2, Expressions (B.11) to (B.13)", "Zone method."),
            en1992_fire("Tables 3.1 and 3.2a", "Strength of hot concrete and steel."),
        ),
        related=(
            "mechanical/R-8406",
            "mechanical/R-8404",
            "mechanical/R-8401",
            "mechanical/R-8409",
        ),
        formula=_formula,
    )
)
