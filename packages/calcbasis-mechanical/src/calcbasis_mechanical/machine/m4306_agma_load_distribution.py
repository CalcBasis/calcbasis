"""mechanical/M-4306 — AGMA load distribution factor of gears."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._agma import ENCLOSURE, NOTES, SHIGLEY, alignment, check_width, proportion
from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-4306"


def _formula(v, ctx):
    width, diameter = v["face_width"], v["pinion_diameter"]
    check_width(CALC_ID, width, diameter)
    crown = 0.8 if v["crowned"] == "yes" else 1.0
    offset, span = v["pinion_offset"], v["bearing_span"]
    if (offset is None) != (span is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: only one of the offset of the pinion and the bearing distance is given.",
            hint="Give pinion_offset together with bearing_span, or leave both out for a pinion near the middle.",
        )
    place = 0.0 if offset is None else offset / span
    if place > 0.5:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the pinion lies {offset:g} mm from the middle of bearings {span:g} mm apart, so outside them.",
            hint="The equations hold for a pinion between its bearings: pinion_offset up to half of bearing_span.",
        )
    seat = 1.1 if place >= 0.175 else 1.0
    fitted = 0.8 if v["adjusted_or_lapped"] == "yes" else 1.0
    shape, mesh = proportion(width, diameter), alignment(v["enclosure"], width)
    parts = crown * shape * seat, crown * mesh * fitted
    factor = 1.0 + parts[0] + parts[1]
    out = {
        "distribution_factor": factor,
        "proportion_part": parts[0],
        "alignment_part": parts[1],
        "proportion_factor": shape,
        "alignment_factor": mesh,
        "position_factor": seat,
    }
    if v["tangential_force"] is not None:
        out["line_load"] = factor * v["tangential_force"] * 1e3 / width
    return out


def _yes_no(name: str, text: str) -> Param:
    return Param(name, text, kind="choice", choices=("no", "yes"), default="no", default_reason="on the safe side")


register(
    Calculation(
        id=CALC_ID,
        name="AGMA load distribution factor of gears",
        version="1.0.0",
        summary="Load distribution factor K_m of a gear pair from the face width, the pinion diameter, the place of the pinion between its "
        "bearings, crowning and the accuracy of the housing.",
        keywords=(
            "load distribution factor",
            "Km factor",
            "face load distribution",
            "pinion proportion factor",
            "mesh alignment factor",
            "Cpf Cma",
            "crowned teeth",
            "AGMA 载荷分布系数",
            "齿向载荷分布",
            "偏载系数",
            "齿宽载荷不均",
        ),
        inputs=(
            positive("face_width", "Net face width of the narrower gear.", "mm", "F"),
            positive("pinion_diameter", "Pitch diameter of the pinion.", "mm", "d_P"),
            ENCLOSURE,
            _yes_no("crowned", "Whether the teeth are crowned."),
            _yes_no("adjusted_or_lapped", "Whether the gears are adjusted at assembly or lapped together."),
            Param(
                "pinion_offset",
                "Distance of the middle of the pinion from the middle between its bearings. Left out, the pinion sits near the middle.",
                unit="mm",
                symbol="S_1",
                required=False,
                hard_min=0.0,
            ),
            optional("bearing_span", "Distance between the bearings of the pinion shaft.", "mm", "S"),
            optional("tangential_force", "Tangential force at the pitch circle.", "kN", "W_t"),
        ),
        outputs=(
            Output("distribution_factor", "Load distribution factor.", "1", "K_m"),
            Output("proportion_part", "Part from the bending and twisting of the pinion.", "1", "e_1"),
            Output("alignment_part", "Part from the misalignment of the shafts.", "1", "e_2"),
            Output("line_load", "Highest load per width.", "N/mm", "w_max"),
            Output("proportion_factor", "Pinion proportion factor.", "1", "C_pf", intermediate=True),
            Output("alignment_factor", "Mesh alignment factor.", "1", "C_ma", intermediate=True),
            Output("position_factor", "Factor for the place of the pinion.", "1", "C_pm", intermediate=True),
        ),
        formulas=(
            "K_m = 1 + e_1 + e_2, e_1 = C_mc·C_pf·C_pm, e_2 = C_mc·C_ma·C_e",
            "f = F/25.4 (F in mm), q = F/(10·d_P) ≥ 0.05",
            "f ≤ 1: C_pf = q − 0.025",
            "1 < f ≤ 17: C_pf = q − 0.0375 + 0.0125·f",
            "17 < f ≤ 40: C_pf = q − 0.1109 + 0.0207·f − 0.000228·f²",
            "C_ma = A + B·f + C·f² (A, B, C for the kind of gear unit)",
            "C_mc = 0.8 crowned, else 1; C_e = 0.8 adjusted or lapped, else 1",
            "C_pm = 1.1 for S_1/S ≥ 0.175, else 1; w_max = K_m·W_t/F",
        ),
        assumptions=(
            "The pinion sits between two bearings and the teeth touch over the whole width under load.",
            "The narrower gear is no wider than twice the pinion diameter and 1016 mm.",
        ),
        limitations=(
            "Overhung pinions need a contact analysis or a higher factor.",
            "The factor is an average from practice; a measured contact pattern tells more.",
        ),
        sources=(SHIGLEY, NOTES),
        related=("mechanical/M-4305", "mechanical/M-4307", "mechanical/M-4309"),
        formula=_formula,
    )
)
