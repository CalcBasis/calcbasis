"""mechanical/H-7203 — solar heat gain coefficient of a window to GB 50176."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import coefficient, fraction, gb50176
from ._windows import part_table

CALC_ID = "mechanical/H-7203"


GB_SUN = gb50176(
    "Section C.7, table B.4.1-2",
    "Read for the solar heat gain coefficient of windows and curtain walls from their parts.",
)


def _formula(v, ctx):
    glass, frames = v["glass"], v["frames"] or []
    frame_area = sum(r["area"] for r in frames)
    whole = frame_area + sum(r["area"] for r in glass)
    through = sum(r["area"] * r["solar_transmittance"] for r in glass) / whole
    around = sum(r["area"] * r["absorptance"] * min(r["transmittance"] / v["outer_coefficient"], 1.0) for r in frames)
    gain = through + around / whole
    out = {
        "shgc": gain,
        "shaded_shgc": v["shading_coefficient"] * gain,
        "window_area": whole,
        "frame_share": frame_area / whole,
        "glass_part": through,
        "frame_part": around / whole,
    }
    if v["irradiance"] is not None:
        out["heat_gain"] = out["shaded_shgc"] * whole * v["irradiance"]
    if v["largest_shgc"] is not None and out["shaded_shgc"] > v["largest_shgc"] * (1.0 + 1e-9):
        ctx.warn("limit_exceeded", "The window lets in more sun than allowed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Solar heat gain coefficient SHGC of a window or curtain wall (GB 50176)",
        version="1.0.0",
        summary=(
            "Share of the sunlight on a window that ends up as heat in the room, from the glass, the frame and "
            "the opaque panels, with a shading device outside, and the heat it brings."
        ),
        keywords=(
            "solar heat gain coefficient",
            "SHGC",
            "g-value window",
            "solar gain through window",
            "window shading coefficient",
            "curtain wall solar gain",
            "太阳得热系数",
            "遮阳系数",
            "整窗太阳得热",
            "玻璃太阳能总透射比",
            "窗户得热",
            "GB 50176 遮阳",
        ),
        inputs=(
            part_table(
                "glass",
                "Glass panes.",
                fraction("solar_transmittance", "Total solar transmittance g of the pane.", "g_i"),
                min_rows=1,
            ),
            part_table(
                "frames",
                "Frame members and opaque panels.",
                coefficient("transmittance", "Heat transfer coefficient of the part.", "K_i"),
                fraction("absorptance", "Solar absorptance of the part.", "ρ_i"),
            ),
            coefficient(
                "outer_coefficient",
                "Surface coefficient outside.",
                "α_e",
                default=19.0,
                default_reason="GB 50176-2016 table B.4.1-2: summer",
            ),
            fraction(
                "shading_coefficient",
                "Shading coefficient of the device outside, from mechanical/H-7204.",
                "SC_s",
                default=1.0,
                default_reason="no shading device",
            ),
            Param(
                "irradiance",
                "Solar irradiance on the window, for the heat gain.",
                unit="W/m**2",
                symbol="I",
                hard_min=0.0,
                hard_max=1500.0,
                required=False,
            ),
            fraction(
                "largest_shgc",
                "Largest solar heat gain coefficient that is allowed, to compare.",
                "S_max",
                required=False,
            ),
        ),
        outputs=(
            Output("shgc", "Solar heat gain coefficient of the window.", "1", "S_w"),
            Output("shaded_shgc", "Solar heat gain coefficient with the shading device.", "1", "S"),
            Output("window_area", "Area of the window.", "m**2", "A_w"),
            Output("frame_share", "Share of the frame in the area.", "1", "f"),
            Output("glass_part", "Part that comes through the glass.", "1", "S_g"),
            Output("frame_part", "Part that comes through the frame.", "1", "S_f"),
            Output("heat_gain", "Solar heat gain of the room.", "W", "Q_s"),
        ),
        formulas=(
            "S_g = Σ g_i·A_i/A_w, S_f = Σ ρ_i·K_i/α_e·A_i/A_w",
            "S_w = S_g + S_f (C.7), A_w = Σ A_i",
            "S = SC_s·S_w",
            "Q_s = S·A_w·I",
        ),
        assumptions=("The total solar transmittance of the glass is that for the sun square to the pane.",),
        limitations=(
            "Sun at a flat angle passes less than given here.",
            "The heat from the difference of the air temperatures is a separate part: see mechanical/H-7201.",
            "Blinds between the panes or inside are not included.",
        ),
        sources=(GB_SUN,),
        related=(
            "mechanical/H-7201",
            "mechanical/H-7204",
            "mechanical/H-7006",
            "mechanical/H-4302",
        ),
        formula=_formula,
    )
)
