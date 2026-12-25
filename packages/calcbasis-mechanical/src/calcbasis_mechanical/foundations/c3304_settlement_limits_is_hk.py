"""mechanical/C-3304 — Allowed settlement of buildings (IS 1904, Hong Kong)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import hk_foundations, is1904, not_negative, positive

CALC_ID = "mechanical/C-3304"
SCOPE = (
    "Follows IS 1904:1986 or the Hong Kong Code of Practice for Foundations 2017. The values of IS 1904 are a guide."
)
# largest settlement in mm and angular distortion: footings on sand or hard clay, footings on plastic clay, rafts on both
LIMITS = {
    "steel": ((50.0, 1 / 300), (50.0, 1 / 300), (75.0, 1 / 300), (100.0, 1 / 300)),
    "reinforced_concrete": ((50.0, 1 / 666), (75.0, 1 / 666), (75.0, 1 / 500), (100.0, 1 / 500)),
    "frame_with_panel_walls": ((60.0, 1 / 500), (75.0, 1 / 500), (75.0, 1 / 400), (125.0, 1 / 300)),
    "water_tower_or_silo": ((50.0, 1 / 666), (75.0, 1 / 666), (100.0, 1 / 400), (125.0, 1 / 400)),
}


def _formula(v, ctx):
    distance = v["distance"]
    difference = v["difference"]
    distortion = difference / 1000.0 / distance
    if difference > v["settlement"] * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the difference is larger than the largest settlement.",
            hint="settlement is the value of the point that settles most.",
        )
    if v["code"] == "hong_kong":
        largest, limit = 30.0, 1.0 / 500.0
    else:
        structure = v["structure"]
        if structure is None or v["ground"] is None or v["foundation"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: IS 1904 needs structure, ground and foundation.",
                hint="The table has a column for each kind of ground and foundation.",
            )
        raft = v["foundation"] == "raft"
        if structure == "bearing_wall":
            if raft:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the table has no values for load bearing walls on a raft.",
                    hint="Agree on the limits with the designer of the walls.",
                )
            if v["wall_height"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a load bearing wall needs wall_height.",
                    hint="Height of the wall from the footing.",
                )
            slender = distance / v["wall_height"]
            if not 2.0 * (1.0 - 1e-9) <= slender <= 7.0 * (1.0 + 1e-9):
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the table covers walls with a length of 2 to 7 heights.",
                    hint="distance is the length of the wall that deflects.",
                )
            largest, limit = 60.0, 0.0002 + (0.0004 - 0.0002) * (slender - 2.0) / 5.0
        else:
            largest, limit = LIMITS[structure][(2 if raft else 0) + (1 if v["ground"] == "plastic_clay" else 0)]
    if v["settlement"] > largest * (1.0 + 1e-9):
        ctx.warn("settlement_too_large", "The largest settlement is above the limit.")
    if distortion > limit * (1.0 + 1e-9):
        ctx.warn("distortion_too_large", "The angular distortion is above the limit.")
    result = {
        "utilization": max(v["settlement"] / largest, distortion / limit),
        "allowed_settlement": largest,
        "distortion": distortion,
        "allowed_distortion": limit,
        "allowed_difference": 1000.0 * limit * distance,
    }
    if v["wind_rotation"] is not None:
        if v["code"] != "hong_kong":
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: wind_rotation is a check of the Hong Kong code only.",
                hint="Leave it out for IS 1904.",
            )
        result["wind_utilization"] = v["wind_rotation"] * 500.0
        if result["wind_utilization"] > 1.0 + 1e-9:
            ctx.warn("wind_rotation_too_large", "The rotation from wind is above 1:500.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Allowed settlement of buildings (IS 1904, Hong Kong)",
        version="1.0.0",
        summary="Check of the largest settlement, the difference between columns and the angular distortion against IS 1904:1986 or the Hong Kong foundation code 2017.",
        keywords=(
            "settlement allowed by IS 1904",
            "permissible settlement",
            "differential settlement",
            "angular distortion",
            "allowable settlement",
            "tilt",
            "IS 1904",
            "Hong Kong",
            "容许沉降",
            "允许沉降",
            "差异沉降",
            "角变形",
            "香港地基守则",
            "印度规范",
        ),
        inputs=(
            Param("code", "Code for the limits.", kind="choice", choices=("is1904", "hong_kong")),
            positive("settlement", "Largest settlement.", "mm", "s"),
            not_negative("difference", "Difference in settlement between the two points.", "mm", "Δs"),
            positive(
                "distance",
                "Distance between the two points: the columns, or the length of the part of a wall or raft that deflects.",
                "m",
                "L",
            ),
            Param(
                "structure",
                "Kind of building, for IS 1904.",
                kind="choice",
                choices=(
                    "steel",
                    "reinforced_concrete",
                    "frame_with_panel_walls",
                    "bearing_wall",
                    "water_tower_or_silo",
                ),
                required=False,
            ),
            Param(
                "ground",
                "Ground below the foundation, for IS 1904.",
                kind="choice",
                choices=("sand_or_hard_clay", "plastic_clay"),
                required=False,
            ),
            Param(
                "foundation",
                "Kind of foundation, for IS 1904.",
                kind="choice",
                choices=("isolated", "raft"),
                required=False,
            ),
            positive("wall_height", "Height of a load bearing wall from the footing.", "m", "H", False),
            not_negative("wind_rotation", "Rotation of the foundation from wind, Hong Kong only.", "1", "θ_w", False),
        ),
        outputs=(
            Output("utilization", "Larger of the two ratios to the limits.", "1", "η"),
            Output("allowed_settlement", "Allowed largest settlement.", "mm", "s_a"),
            Output("distortion", "Angular distortion.", "1", "θ"),
            Output("allowed_distortion", "Allowed angular distortion.", "1", "θ_a"),
            Output("allowed_difference", "Allowed difference over this distance.", "mm", "Δs_a"),
            Output("wind_utilization", "Rotation from wind over its limit.", "1", "η_w"),
        ),
        formulas=(
            "θ = Δs/L",
            "η = max(s/s_a, θ/θ_a), Δs_a = θ_a·L",
            "s_a and θ_a from Table 1 of IS 1904; Hong Kong: s_a = 30 mm, θ_a = 1/500",
            "η_w = θ_w·500",
            "bearing walls: θ_a from 1/5000 at L/H = 2 to 1/2500 at L/H = 7",
        ),
        assumptions=(
            "For a frame with panel walls the values hold for steel and concrete frames alike.",
            "The settlement on clay counts the permanent loads only, about half of the live load among them (IS 1904, 16.3.2).",
        ),
        limitations=(
            SCOPE,
            "The table of IS 1904 is a guide; the designer of the building sets the final limits.",
            "In Hong Kong larger values can be agreed when the building is shown to stand them.",
        ),
        sources=(
            is1904("16.3 and Table 1", "Permissible settlement, difference and angular distortion."),
            hk_foundations("2.3.2", "Limits of 30 mm and 1:500, and 1:500 for the rotation from wind."),
        ),
        related=(
            "mechanical/C-3301",
            "mechanical/C-3303",
            "mechanical/C-3302",
        ),
        formula=_formula,
    )
)
