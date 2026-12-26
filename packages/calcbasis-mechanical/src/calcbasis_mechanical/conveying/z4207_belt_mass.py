"""mechanical/Z-4207 — mass per metre and thickness of a rubber conveyor belt."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BELT_COVER, BELT_LAYERS

CALC_ID = "mechanical/Z-4207"


def _formula(v, ctx):
    covers = v["cover_density"] * (v["top_cover"] + v["back_cover"]) / 1000.0
    area = v["carcass_mass"] + covers
    out = {
        "line_mass": area * v["belt_width"] / 1000.0,
        "area_mass": area,
        "thickness": v["carcass_thickness"] + v["top_cover"] + v["back_cover"],
        "cover_share": covers / area,
    }
    if v["belt_length"] is not None:
        out["belt_mass"] = out["line_mass"] * v["belt_length"] / 1000.0
    low, high = {"textile": (1.0, 3.0), "pvc": (0.8, 1.2), "steel_cord": (4.0, max(4.0, v["top_cover"]))}[v["carcass"]]
    if not low * (1.0 - 1e-9) <= v["back_cover"] <= high * (1.0 + 1e-9):
        ctx.warn("back_cover", f"The code has {low:g} to {high:g} mm as usual back cover for this belt.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mass per metre and thickness of a rubber conveyor belt",
        version="1.0.0",
        summary="Mass per metre and thickness of a conveyor belt from its carcass and covers, the share of the covers, the mass of the whole belt, and the back cover against the usual range of IS 11592.",
        keywords=(
            "belt mass per metre",
            "belt weight",
            "cover thickness",
            "carcass mass",
            "belt thickness",
            "输送带质量",
            "每米重量",
            "覆盖胶厚度",
            "带芯",
            "带厚",
        ),
        inputs=(
            Param("carcass", "Kind of carcass.", kind="choice", choices=("textile", "pvc", "steel_cord")),
            Param("belt_width", "Width of the belt.", unit="mm", symbol="B", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "carcass_mass",
                "Mass of the carcass per area, with the rubber between plies or around cords.",
                unit="kg/m**2",
                symbol="m_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "carcass_thickness",
                "Thickness of the carcass.",
                unit="mm",
                symbol="t_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("top_cover", "Thickness of the top cover.", unit="mm", symbol="t_1", hard_min=0.0),
            Param("back_cover", "Thickness of the back cover.", unit="mm", symbol="t_2", hard_min=0.0),
            Param(
                "cover_density",
                "Density of the covers.",
                unit="kg/m**3",
                symbol="ρ_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_length",
                "Length of the whole belt.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("line_mass", "Mass per length.", "kg/m", "q_B"),
            Output("area_mass", "Mass per area.", "kg/m**2", "m_a"),
            Output("thickness", "Thickness of the belt.", "mm", "t"),
            Output("cover_share", "Covers over the whole mass.", "1", "k_c"),
            Output("belt_mass", "Mass of the whole belt.", "t", "m_B"),
        ),
        formulas=(
            "m_a = m_k + ρ_c·(t_1 + t_2)/1000",
            "q_B = m_a·B/1000, t = t_k + t_1 + t_2",
        ),
        assumptions=("Covers reach over the whole width, and edges have the mass of the rest.",),
        limitations=(
            "Data sheets are more exact than this sum.",
            "The range of the code is a usual one, not a limit: tandem drives that wear the back may need more than 3 mm.",
        ),
        sources=(
            BELT_COVER,
            BELT_LAYERS,
        ),
        related=(
            "mechanical/Z-2101",
            "mechanical/Z-4209",
            "mechanical/Z-3101",
        ),
        formula=_formula,
    )
)
