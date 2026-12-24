"""mechanical/R-5601 — Shear of a concrete wall with a steel plate inside (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    jgj3,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-5601"


def _formula(v, ctx):
    quake = v["design_case"] == "seismic"
    fc, ft, _ = CONCRETE[v["concrete"]]
    b, h, h0 = v["thickness"], v["length"], v["effective_length"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_length must be below length.",
            hint="It runs to the middle of the bars and shapes at the end in tension.",
        )
    plate = v["plate_thickness"]
    if v["plate_length"] > h:
        raise CalcError("invalid_value", f"{CALC_ID}: the plate is longer than the wall.", hint="Check plate_length.")
    span = min(max(v["shear_span"], 1.5), 2.2)
    gamma = 0.85 if quake else 1.0
    area = plate * v["plate_length"]
    ends = (0.25 if quake else 0.3) / span * v["shape_strength"] * v["shape_area"]
    sheet = (0.5 if quake else 0.6) / (span - 0.5) * v["plate_strength"] * area
    axial = min(v["axial_force"] * 1000.0, 0.2 * fc * b * h)
    stone = ((0.4 if quake else 0.5) * ft * b * h0 + (0.10 if quake else 0.13) * axial * v["web_share"]) / (span - 0.5)
    bars = (0.8 if quake else 1.0) * v["bar_strength"] * v["bar_area"] / v["bar_spacing"] * h0
    factor = 0.25 if not quake else 0.20 if v["shear_span"] > 2.5 * (1.0 + 1e-9) else 0.15
    shear = v["shear_force"] * 1000.0
    rest = max(shear - (ends + sheet) / gamma, 0.0)
    limit = factor * fc * b * h0 / gamma
    strength = (stone + bars + ends + sheet) / gamma
    result = {
        "strength": strength / 1000.0,
        "utilization": 100.0 * shear / strength,
        "concrete_shear": rest / 1000.0,
        "concrete_limit": limit / 1000.0,
        "section_use": 100.0 * rest / limit,
        "concrete_part": stone / gamma / 1000.0,
        "bar_part": bars / gamma / 1000.0,
        "shape_part": ends / gamma / 1000.0,
        "plate_part": sheet / gamma / 1000.0,
        "used_shear_span": span,
        "bar_ratio": 100.0 * v["bar_area"] / (b * v["bar_spacing"]),
    }
    if v["all_shape_area"] is not None:
        net = b * h - v["all_shape_area"] - area
        result["axial_ratio"] = (
            v["axial_force"]
            * 1000.0
            / (fc * net + v["shape_strength"] * v["all_shape_area"] + v["plate_strength"] * area)
        )
    if shear > strength * (1.0 + 1e-9) or rest > limit * (1.0 + 1e-9):
        ctx.warn("overloaded", "The shear is above the strength or above the limit of the section.")
    if plate < 10.0 * (1.0 - 1e-9) or plate > b / 15.0 * (1.0 + 1e-9):
        ctx.warn("plate_thickness", "The plate should be at least 10 mm thick and at most 1/15 of the wall.")
    if result["bar_ratio"] < 0.4 * (1.0 - 1e-9) or v["bar_spacing"] > 200.0 * (1.0 + 1e-9):
        ctx.warn("wall_bars", "The bars of the wall should be at least 0.4 % and at most 200 mm apart.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear of a concrete wall with a steel plate inside (JGJ 3)",
        version="1.0.0",
        summary="Shear strength and section limit of a concrete shear wall with a steel plate inside and steel shapes at its ends, with and without an earthquake, to JGJ 3-2010, 11.4.12 to 11.4.15.",
        keywords=(
            "composite shear wall",
            "steel plate concrete wall",
            "core wall",
            "encased steel plate",
            "JGJ 3",
            "钢板混凝土剪力墙",
            "型钢混凝土剪力墙",
            "组合剪力墙",
            "受剪承载力",
            "核心筒",
        ),
        inputs=(
            Param(
                "design_case",
                "permanent: without an earthquake. seismic: with an earthquake.",
                kind="choice",
                choices=("permanent", "seismic"),
            ),
            positive(
                "shear_force",
                "Design shear force. For an earthquake with the increase for the seismic grade.",
                "kN",
                "V",
            ),
            not_negative("axial_force", "Design axial force of the wall, compression.", "kN", "N"),
            positive("shear_span", "Shear span ratio M/(V·h_w0) at the section.", "1", "λ"),
            positive("length", "Length of the wall section.", "mm", "h_w"),
            positive("thickness", "Thickness of the wall.", "mm", "b_w"),
            positive("effective_length", "Effective length of the section.", "mm", "h_w0"),
            CONCRETE_GRADE,
            positive(
                "shape_area", "Area of the steel shape at one end, the smaller end if they differ.", "mm**2", "A_a1"
            ),
            positive("shape_strength", "Design strength of the steel shapes.", "MPa", "f_a"),
            positive("plate_thickness", "Thickness of the steel plate.", "mm", "t_sp"),
            positive("plate_length", "Length of the steel plate along the wall.", "mm", "l_sp"),
            positive("plate_strength", "Design strength of the plate.", "MPa", "f_sp"),
            positive("bar_area", "Level bars in one layer up the wall, both faces together.", "mm**2", "A_sh"),
            positive("bar_spacing", "Vertical spacing of these bars.", "mm", "s"),
            Param(
                "bar_strength",
                "Design strength of these bars.",
                unit="MPa",
                symbol="f_yv",
                default=360.0,
                default_reason="HRB400 bars",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "web_share",
                "Area of the web over the area of a wall with flanges, A_w/A.",
                unit="1",
                symbol="k_A",
                default=1.0,
                default_reason="rectangular wall",
                hard_min=0.1,
                hard_max=1.0,
            ),
            positive(
                "all_shape_area", "Area of all steel shapes in the wall, for the axial ratio.", "mm**2", "A_a", False
            ),
        ),
        outputs=(
            Output("strength", "Shear strength.", "kN", "V_u"),
            Output("utilization", "Shear over the strength.", "percent", "η"),
            Output("concrete_shear", "Shear that is left for the reinforced concrete.", "kN", "V_cw"),
            Output("concrete_limit", "Its limit from the size of the section.", "kN", "V_max"),
            Output("section_use", "This shear over the limit.", "percent", "η_c"),
            Output("concrete_part", "Part of the concrete in the strength.", "kN", "V_c"),
            Output("bar_part", "Part of the level bars.", "kN", "V_s"),
            Output("shape_part", "Part of the steel shapes.", "kN", "V_a"),
            Output("plate_part", "Part of the plate.", "kN", "V_p"),
            Output("used_shear_span", "Shear span ratio in the formulas.", "1", "λ_u"),
            Output("bar_ratio", "Ratio of the level bars.", "percent", "ρ_sh"),
            Output("axial_ratio", "Axial ratio, if axial_force is that of the gravity loads.", "1", "μ_N"),
        ),
        formulas=(
            "λ_u = λ, from 1.5 to 2.2; A_sp = t_sp·l_sp; N ≤ 0.2·f_c·b_w·h_w",
            "permanent: V_u = (0.5·f_t·b_w·h_w0 + 0.13·N·k_A)/(λ_u − 0.5) + f_yv·(A_sh/s)·h_w0 + 0.3·f_a·A_a1/λ_u + 0.6·f_sp·A_sp/(λ_u − 0.5)",
            "seismic: V_u = [(0.4·f_t·b_w·h_w0 + 0.1·N·k_A)/(λ_u − 0.5) + 0.8·f_yv·(A_sh/s)·h_w0 + 0.25·f_a·A_a1/λ_u + 0.5·f_sp·A_sp/(λ_u − 0.5)]/γ_RE, γ_RE = 0.85",
            "V_cw = V − V_a − V_p",
            "permanent: V_max = 0.25·f_c·b_w·h_w0",
            "seismic: V_max = 0.20·f_c·b_w·h_w0/γ_RE for λ > 2.5, else 0.15·f_c·b_w·h_w0/γ_RE",
            "ρ_sh = A_sh/(b_w·s)",
            "μ_N = N/[f_c·(b_w·h_w − A_a − A_sp) + f_a·A_a + f_sp·A_sp]",
        ),
        assumptions=(
            "The parts of the concrete, bars, shapes and plate add up.",
            "The axial force helps, so it must be the smallest one that goes with this shear.",
        ),
        limitations=(
            SCOPE_WALL,
            "For walls with a plate inside. A wall with steel shapes at its ends but no plate follows JGJ 138.",
            "Near the base take the shear span at half of h_w0 above it.",
            "The plate needs studs at most 300 mm apart and a weld to the steel frame around it.",
            "Bending with axial force needs its own check.",
        ),
        sources=(
            jgj3("11.4.12, 11.4.13", "Section limit and shear strength."),
            jgj3("11.4.14, 11.4.15", "Axial ratio, thickness of the plate and least bars."),
        ),
        related=(
            "mechanical/R-5003",
            "mechanical/R-5004",
            "mechanical/R-5101",
        ),
        formula=_formula,
    )
)
