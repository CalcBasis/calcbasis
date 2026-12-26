"""mechanical/N-5113 — face area and length of an air handling unit."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own

CALC_ID = "mechanical/N-5113"


def _formula(v, ctx):
    needed = v["air_flow"] / 3600.0 / v["face_velocity"]
    wide, high, wall = v["inner_width"], v["inner_height"], 2.0 * v["panel"] / 1000.0
    out = {
        "needed_area": needed,
        "square_side": needed**0.5,
        "total_length": sum(s["length"] for s in v["sections"]) + wall,
    }
    if high is not None and wide is None:
        raise missing(CALC_ID, "the width is missing.", "Give inner_width too.")
    if wide is not None:
        out["needed_height"] = needed / wide
        out["outer_width"] = wide + wall
    if high is not None:
        speed = v["air_flow"] / 3600.0 / (wide * high)
        out["velocity"] = speed
        out["highest_velocity"] = max(speed / s["free_share"] for s in v["sections"])
        out["outer_height"] = high + wall
        if speed > v["face_velocity"] * (1.0 + 1e-9):
            ctx.warn("too_fast", "The chosen cross-section is faster than the design velocity.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air handling unit: cross-section, face velocity and length",
        version="1.0.0",
        summary=(
            "Inner cross-section of an air handling unit from the air flow and the face velocity, the height for "
            "a given width, the real velocities of the sections, and the length with the access sections."
        ),
        keywords=(
            "air handling unit size",
            "AHU dimensions",
            "coil face velocity",
            "AHU cross section",
            "unit length",
            "face area",
            "空调箱尺寸",
            "空调箱断面",
            "迎面风速",
            "功能段长度",
            "组合式空调机组",
            "空调机房布置",
        ),
        inputs=(
            Param(
                "air_flow", "Air flow of the unit.", unit="m**3/h", symbol="V_a", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "face_velocity",
                "Velocity to design for.",
                unit="m/s",
                symbol="v_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
                default=2.5,
                default_reason="usual limit without drift eliminator, an assumption",
            ),
            Param(
                "inner_width",
                "Inner width of the unit.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "inner_height",
                "Inner height of the unit.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "sections",
                "Sections in the direction of the air.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    Param(
                        "length",
                        "Length of the section.",
                        unit="m",
                        symbol="l_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "free_share",
                        "Free share of the cross-section, such as the face of a coil or filter within the casing.",
                        symbol="f_i",
                        hard_min=0.05,
                        hard_max=1.0,
                        default=1.0,
                        default_reason="full cross-section",
                    ),
                ),
            ),
            Param(
                "panel",
                "Thickness of the casing.",
                unit="mm",
                symbol="s_p",
                hard_min=0.0,
                default=50.0,
                default_reason="usual insulated panel",
            ),
        ),
        outputs=(
            Output("needed_area", "Cross-section needed.", "m**2", "A_n"),
            Output("needed_height", "Height needed with the given width.", "m", "H_n"),
            Output("velocity", "Velocity in the chosen cross-section.", "m/s", "v"),
            Output("highest_velocity", "Highest velocity in a section.", "m/s", "v_m"),
            Output("total_length", "Length with the casing.", "m", "L_t"),
            Output("outer_width", "Outer width.", "m", "B_o"),
            Output("outer_height", "Outer height.", "m", "H_o"),
            Output("square_side", "Side of a square cross-section.", "m", "a_q"),
        ),
        formulas=(
            "A_n = V_a/(3600·v_d)",
            "H_n = A_n/B",
            "v = V_a/(3600·B·H)",
            "v_m = max(v/f_i)",
            "L_t = Σ l_i + 2·s_p",
            "B_o = B + 2·s_p, H_o = H + 2·s_p",
            "a_q = A_n^0.5",
        ),
        assumptions=("The air fills the whole cross-section evenly.",),
        limitations=(
            "Behind wet coils more than about 2.5 m/s carries water along. The maker gives the limit.",
            "Leave the same width beside the unit to pull out coils, and room for doors.",
            "Base frame, connections and dampers come on top.",
        ),
        sources=(own("Continuity", "Flow is velocity times cross-section; lengths of the sections add up."),),
        related=(
            "mechanical/N-5114",
            "mechanical/N-5101",
            "mechanical/N-5102",
        ),
        formula=_formula,
    )
)
