"""mechanical/L-4401 — wind load on an open equipment frame with shielding, GB 51006-2014 7.4.13 and Appendix B."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb51006 import CONDITIONS, design_pressure, gb51006

CALC_ID = "mechanical/L-4401"


def _formula(v, ctx):
    pressure = design_pressure(v, ctx) * v["height_factor"] * v["gust_factor"]
    area, beam = v["level_area"], v["floor_beam_area"]
    if beam > area:
        raise CalcError("invalid_value", f"{CALC_ID}: floor_beam_area is part of level_area.", hint="Give the beams of the first frame that carry the closed floor.")  # fmt: skip
    floor = 1.0 - 0.2 * beam / area
    shield = (
        1.0 if v["equipment_shielded"] == "no" else math.exp(-1.4 * (v["frame_coefficient"] * v["solidity"]) ** 1.5)
    )
    structure = floor * v["frame_coefficient"] * pressure * area
    equipment = shield * pressure * v["equipment_area"]
    out = {
        "level_force": structure + equipment,
        "structure_force": structure,
        "equipment_force": equipment,
        "floor_factor": floor,
        "equipment_factor": shield,
        "design_pressure": pressure / (v["height_factor"] * v["gust_factor"]),
    }
    if v["cross_structure_force"] is not None:
        out["simultaneous_cross_force"] = 0.5 * v["cross_structure_force"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on an open equipment frame with shielding (GB 51006)",
        version="1.0.0",
        summary="Wind force on one level of an open process frame by the overall method of GB 51006-2014 Appendix B: shielded frames, closed floors, equipment behind the frames and the force in the other direction.",
        keywords=(
            "GB 51006",
            "open frame structure wind",
            "process structure",
            "shielding factor",
            "solidity ratio",
            "equipment in frame",
            "multiple frames",
            "石化构架风荷载",
            "开敞式框架",
            "遮挡折减",
            "挡风系数",
            "设备构架",
        ),
        inputs=(
            Param(
                "basic_wind_pressure",
                "Basic wind pressure of the site (mechanical/L-4001).",
                unit="kN/m^2",
                symbol="w_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "height_factor",
                "Height factor of the wind pressure at the level (mechanical/L-4003).",
                symbol="μ_z",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "condition",
                "Load condition; the water test uses 0.15 and work with an outdoor crane 0.30 kN/m² instead of the site pressure.",
                kind="choice",
                choices=CONDITIONS,
                default="operation",
                default_reason="Normal operation.",
            ),
            Param(
                "gust_factor",
                "Along-wind vibration factor at the level (mechanical/L-4201).",
                symbol="β_z",
                default=1.0,
                default_reason="Stiff structure, no vibration factor.",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "frame_coefficient",
                "Overall shape coefficient of all frames together, from Tables B.0.1-1 to B.0.1-5 for the number of frames, S/B and the solidity.",
                symbol="μ_sw",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=12.0,
            ),
            Param(
                "solidity",
                "Solidity ratio: area of the governing frame over its outline.",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "level_area",
                "Wind area of members and attachments of the governing frame that belongs to the level.",
                unit="m^2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_beam_area",
                "Area of the beams of the first frame that carry a closed floor.",
                unit="m^2",
                symbol="A_f",
                default=0.0,
                default_reason="Grating floor.",
                hard_min=0.0,
            ),
            Param(
                "equipment_area",
                "Sum of shape coefficient times wind area for the equipment and pipes of the level.",
                unit="m^2",
                symbol="A_e",
                default=0.0,
                default_reason="No equipment.",
                hard_min=0.0,
            ),
            Param(
                "equipment_shielded",
                "Whether the frames stand in front of the equipment; not above the top floor, nor for wind through an unbraced side.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="No reduction, safe side.",
            ),
            Param(
                "cross_structure_force",
                "Force on members and attachments for wind in the other main direction.",
                unit="kN",
                symbol="F_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("level_force", "Wind force on the level.", "kN", "F"),
            Output("structure_force", "Part on members and attachments of all frames.", "kN", "F_f"),
            Output("equipment_force", "Part on equipment and pipes.", "kN", "F_e"),
            Output("floor_factor", "Factor for a closed floor.", "1", "η_f"),
            Output("equipment_factor", "Shielding factor of the equipment.", "1", "η_e"),
            Output("design_pressure", "Basic wind pressure used.", "kN/m^2", "w_d"),
            Output("simultaneous_cross_force", "Force that acts at the same time in the other direction.", "kN", "F_y"),
        ),
        formulas=(
            "F_f = η_f μ_sw β_z μ_z w_d A_s, η_f = 1 − 0.2 A_f/A_s",
            "F_e = η_e β_z μ_z w_d A_e, η_e = exp[−1.4 (μ_sw φ)^1.5]",
            "F = F_f + F_e, F_y = 0.5 F_c",
            "w_d = max(w_0, 0.35) in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane (kN/m²)",
        ),
        assumptions=(
            "The governing frame is the larger of the first windward frame and the mean of all frames.",
            "μ_sw already holds the wind on all frames behind each other, so only one frame area is given.",
        ),
        limitations=(
            "The coefficient tables of Appendix B are not included; interpolate μ_sw there.",
            "Frames above 30 m that are more than 1.5 times as high as wide need the vibration factor (7.4.2).",
            "Between two frames only one brace of an X, V or chevron pair counts in the area.",
            "Plans with a length to width ratio below 2 also need wind along the diagonal (7.4.15).",
        ),
        sources=(
            gb51006(
                "7.4.13, 7.4.14, Appendix B, Eq. 7.4.13, B.0.2",
                "Overall method with floor and shielding factors; the commentary example gives 0.949 and 0.1447.",
            ),
            gb51006(
                "7.4.1",
                "Basic wind pressure at least 0.35 kN/m² in operation and maintenance, 0.15 in the water test, 0.30 with an outdoor crane.",
            ),
        ),
        related=(
            "mechanical/L-4001",
            "mechanical/L-4003",
            "mechanical/L-4408",
            "mechanical/L-4405",
        ),
        formula=_formula,
    )
)
