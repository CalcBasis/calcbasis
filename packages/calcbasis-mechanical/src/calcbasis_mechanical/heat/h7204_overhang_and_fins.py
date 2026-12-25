"""mechanical/H-7204 — shading of a window by an overhang and side fins to GB 50176."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import gb50176, positive, scope_error
from ._windows import direct_share

CALC_ID = "mechanical/H-7204"


GB_SHADE = gb50176(
    "Clauses 9.1.1 and 9.1.2, sections C.8 and C.9",
    "Read for the shading coefficient, the shapes of the shadow of overhangs and fins and the diffuse light that "
    "passes them.",
)


def _formula(v, ctx):
    wide, high, over, side = v["window_width"], v["window_height"], v["overhang"], v["fins"]
    slope, turn = math.radians(v["overhang_slope"]), math.radians(v["fin_turn"])
    azimuth = math.radians(v["solar_azimuth"])
    if over == 0.0 and side == 0.0:
        raise CalcError("missing_input", f"{CALC_ID}: give an overhang, fins or both.", hint="Give a depth.")
    direct, half = v["direct_irradiance"], 0.5 * v["diffuse_irradiance"]
    if direct + half <= 0.0:
        raise scope_error(CALC_ID, "there is no light.", "Give the irradiances.")
    climb = math.tan(math.radians(v["solar_altitude"])) / math.cos(azimuth)
    down = max(over * (math.cos(slope) * climb + math.sin(slope)), 0.0)
    across = side * abs(math.cos(turn) * math.tan(azimuth) - math.sin(turn))
    top = direct_share(high, wide, down, over * math.cos(slope) * abs(math.tan(azimuth)))
    flank = direct_share(wide, high, across, side * math.cos(turn) * climb)
    view, spread = v["vertical_view"], v["horizontal_view"]
    if view is None:
        view = 90.0
        if over:
            view = math.degrees(math.atan2(high / 2.0 - over * math.sin(slope), over * math.cos(slope)))
            view = min(max(view, 0.0), 90.0)
    if spread is None:
        spread = 180.0
        if side:
            reach, shift = side * math.cos(turn), side * math.sin(turn)
            spread = math.degrees(math.atan2(wide / 2.0 + shift, reach) + math.atan2(wide / 2.0 - shift, reach))
            spread = min(max(spread, 0.0), 180.0)
    whole = direct + half
    first = (direct * top + half * view / 90.0) / whole
    second = (direct * flank + half * spread / 180.0) / whole
    return {
        "shading_coefficient": first * second,
        "overhang_coefficient": first,
        "fin_coefficient": second,
        "overhang_direct": top,
        "fin_direct": flank,
        "overhang_diffuse": view / 90.0,
        "fin_diffuse": spread / 180.0,
        "overhang_shadow": down,
        "fin_shadow": across,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shading coefficient of a window with an overhang and side fins (GB 50176)",
        version="1.0.0",
        summary=(
            "Share of the sun that reaches a window under an overhang, between side fins or both, for a given "
            "place of the sun, with the size of the shadow and the shading coefficient of the device."
        ),
        keywords=(
            "overhang shading",
            "window overhang depth",
            "side fin shading",
            "shading coefficient of overhang",
            "sunlit fraction of window",
            "external shading device",
            "水平遮阳",
            "垂直遮阳",
            "遮阳板挑出长度",
            "建筑遮阳系数",
            "外遮阳",
            "组合遮阳",
        ),
        inputs=(
            positive("window_width", "Width of the window.", "mm", "W"),
            positive("window_height", "Height of the window.", "mm", "H"),
            Param(
                "overhang",
                "Depth of the overhang at the top edge, as wide as the window.",
                unit="mm",
                symbol="L_h",
                hard_min=0.0,
                default=0.0,
                default_reason="no overhang",
            ),
            Param(
                "overhang_slope",
                "Angle by which the outer edge of the overhang hangs down; negative if it points up.",
                unit="deg",
                symbol="δ",
                hard_min=-80.0,
                hard_max=80.0,
                default=0.0,
                default_reason="level overhang",
            ),
            Param(
                "fins",
                "Depth of the fins at both sides, as high as the window.",
                unit="mm",
                symbol="L_v",
                hard_min=0.0,
                default=0.0,
                default_reason="no fins",
            ),
            Param(
                "fin_turn",
                "Angle by which the fins turn from square to the wall, positive to the side on which solar_azimuth is positive.",
                unit="deg",
                symbol="t_s",
                hard_min=-80.0,
                hard_max=80.0,
                default=0.0,
                default_reason="fins square to the wall",
            ),
            Param(
                "solar_altitude",
                "Height of the sun over the horizon.",
                unit="deg",
                symbol="h_s",
                hard_min=0.0,
                hard_max=89.9,
            ),
            Param(
                "solar_azimuth",
                "Azimuth of the sun less that of the wall.",
                unit="deg",
                symbol="ε",
                hard_min=-89.9,
                hard_max=89.9,
            ),
            Param(
                "direct_irradiance",
                "Direct solar irradiance on the plane of the window.",
                unit="W/m**2",
                symbol="I_D",
                hard_min=0.0,
                hard_max=1400.0,
            ),
            Param(
                "diffuse_irradiance",
                "Diffuse solar irradiance on level ground.",
                unit="W/m**2",
                symbol="I_d",
                hard_min=0.0,
                hard_max=1000.0,
            ),
            Param(
                "vertical_view",
                "Vertical view angle of the window past the overhang; left out, it is taken from the middle of the window.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=90.0,
                required=False,
            ),
            Param(
                "horizontal_view",
                "Horizontal view angle of the window between the fins; left out, it is taken from the middle of the window.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=180.0,
                required=False,
            ),
        ),
        outputs=(
            Output("shading_coefficient", "Shading coefficient of overhang and fins together.", "1", "SC_s"),
            Output("overhang_coefficient", "Shading coefficient of the overhang.", "1", "SC_h"),
            Output("fin_coefficient", "Shading coefficient of the fins.", "1", "SC_v"),
            Output("overhang_direct", "Direct sun that passes the overhang.", "1", "X_Dh"),
            Output("fin_direct", "Direct sun that passes the fins.", "1", "X_Dv"),
            Output("overhang_diffuse", "Diffuse light that passes the overhang.", "1", "X_dh"),
            Output("fin_diffuse", "Diffuse light that passes the fins.", "1", "X_dv"),
            Output("overhang_shadow", "Height of the shadow of the overhang.", "mm", "s_h"),
            Output("fin_shadow", "Width of the shadow of a fin.", "mm", "s_v"),
        ),
        formulas=(
            "s_h = L_h·(cos δ·tan h_s/cos ε + sin δ), sideways L_h·cos δ·|tan ε| (C.8.1)",
            "s_v = L_v·|cos t_s·tan ε − sin t_s|, downwards L_v·cos t_s·tan h_s/cos ε (C.8.2)",
            "X_D = sunlit area over W·H by the three shapes of tables C.8.1 and C.8.2-1",
            "X_dh = α/90°, X_dv = β/180° (C.9)",
            "SC = (I_D·X_D + 0.5·I_d·X_d)/(I_D + 0.5·I_d) (9.1.1)",
            "SC_s = SC_h·SC_v (9.1.2)",
        ),
        assumptions=(
            (
                "The overhang starts at the top edge of the glass and is as wide as the window; fins stand at both "
                "side edges."
            ),
            "The view angles are those from the middle of the window, which the code leaves open.",
        ),
        limitations=(
            (
                "The sign of the slope is defined here by the geometry, since the text and the formula of clause "
                "C.8.1 disagree about it."
            ),
            "Light that the ground and the shading itself reflect is not included.",
            "For a season, take the irradiances of each hour: the ratio of the sums is the seasonal value.",
        ),
        sources=(GB_SHADE,),
        related=(
            "mechanical/H-7203",
            "mechanical/H-4302",
            "mechanical/H-4303",
        ),
        formula=_formula,
    )
)
