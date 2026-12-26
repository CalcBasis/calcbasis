"""mechanical/J-8406 — vibration of a timber footbridge from pedestrians (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_BRIDGE_SCOPE, en1995_bridge, on_line

CALC_ID = "mechanical/J-8406"


_GROUP = 13.0


def _formula(v, ctx):
    mass, damping = v["mass"] * v["span"], v["damping"]
    up, stream = v["vertical_frequency"], 0.6 * v["deck_width"] * v["span"]
    vertical, sideways = [], []
    out = {"stream_people": stream, "total_mass": mass}
    if up <= 5.0:
        one = (200.0 if up <= 2.5 else 100.0) / (mass * damping)
        # Figure B.1
        many = on_line(max(up, 1.0), (1.0, 1.5, 2.5, 5.0), (0.33, 1.0, 1.0, 0.0))
        out["vertical_factor"] = many
        out["vertical_one"] = one
        out["vertical_group"] = 0.23 * one * _GROUP * many
        out["vertical_stream"] = 0.23 * one * stream * many
        vertical = [one, out["vertical_group"], out["vertical_stream"]]
        if 2.5 < up <= 3.5:
            out["vertical_runner"] = 600.0 / (mass * damping)
            vertical.append(out["vertical_runner"])
    else:
        ctx.warn("stiff_bridge", "Above 5 Hz people do not excite the bridge up and down.")
    side = v["horizontal_frequency"]
    if side is not None and 0.5 <= side <= 2.5:
        one = 50.0 / (mass * damping)
        many = on_line(max(side, 1.25), (1.25, 2.5), (1.0, 0.0))  # Figure B.2
        out["horizontal_one"] = one
        out["horizontal_group"] = 0.18 * one * _GROUP * many
        out["horizontal_stream"] = 0.18 * one * stream * many
        sideways = [one, out["horizontal_group"], out["horizontal_stream"]]
    uses = [max(vertical) / v["vertical_limit"]] if vertical and v["vertical_limit"] else []
    if sideways and v["horizontal_limit"]:
        uses.append(max(sideways) / v["horizontal_limit"])
    if uses:
        out["utilization"] = max(uses)
        if max(uses) > 1.0 + 1e-9:
            ctx.warn("lively_bridge", "The bridge is livelier than you accept. Add mass, damping or stiffness.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vibration of a timber footbridge from pedestrians (Eurocode 5)",
        version="1.0.0",
        summary="Vertical and sideways acceleration of a simply supported timber footbridge from one person, a group, a stream of people and a runner.",
        keywords=(
            "footbridge vibration",
            "pedestrian",
            "acceleration",
            "natural frequency",
            "人行桥",
            "行人振动",
            "加速度",
            "自振频率",
            "EN 1995-2",
            "timber bridge",
            "木桥",
            "Eurocode 5",
            "timber",
            "木结构",
        ),
        inputs=(
            Param("span", "Span of the bridge.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "mass", "Mass of the bridge per metre.", unit="kg/m", symbol="m", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "deck_width", "Clear width of the deck.", unit="m", symbol="b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "damping",
                "Damping ratio, for example 0.010 without and 0.015 with mechanical joints.",
                symbol="ζ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.2,
            ),
            Param(
                "vertical_frequency",
                "First natural frequency of the vertical vibration.",
                unit="Hz",
                symbol="f_vert",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "horizontal_frequency",
                "First natural frequency of the sideways vibration.",
                unit="Hz",
                symbol="f_hor",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vertical_limit",
                "Largest vertical acceleration that you accept.",
                unit="m/s**2",
                symbol="a_lim",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "horizontal_limit",
                "Largest sideways acceleration that you accept.",
                unit="m/s**2",
                symbol="a_hlim",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("vertical_one", "Vertical acceleration from one person.", "m/s**2", "a_v1"),
            Output("vertical_group", "Vertical acceleration from a group of 13.", "m/s**2", "a_vg"),
            Output("vertical_stream", "Vertical acceleration from a stream of people.", "m/s**2", "a_vs"),
            Output("vertical_runner", "Vertical acceleration from one runner.", "m/s**2", "a_vr"),
            Output("horizontal_one", "Sideways acceleration from one person.", "m/s**2", "a_h1"),
            Output("horizontal_group", "Sideways acceleration from a group of 13.", "m/s**2", "a_hg"),
            Output("horizontal_stream", "Sideways acceleration from a stream of people.", "m/s**2", "a_hs"),
            Output("stream_people", "People in the stream.", "1", "n_s"),
            Output("vertical_factor", "Factor k_vert for several people.", "1", "k_v"),
            Output("total_mass", "Mass of the bridge.", "kg", "M"),
            Output("utilization", "Largest acceleration over its limit.", "1", "u"),
        ),
        formulas=(
            "a_v1 = 200/(M·ζ) up to 2.5 Hz, 100/(M·ζ) up to 5 Hz, M = m·l",
            "a_v = 0.23·a_v1·n·k_v",
            "a_vr = 600/(M·ζ) from 2.5 to 3.5 Hz",
            "a_h1 = 50/(M·ζ) from 0.5 to 2.5 Hz, a_h = 0.18·a_h1·n·k_h",
            "n = 13 (group) or 0.6·b·l (stream)",
        ),
        assumptions=(
            "The bridge is a simply supported beam or truss.",
            "The mass is that of the bridge alone, without people.",
        ),
        limitations=(
            EC5_BRIDGE_SCOPE,
            "The annex gives no limits for the acceleration. They come from EN 1990, Annex A2, or from the owner.",
            "The factors for several people are read from Figures B.1 and B.2: straight lines through 0.33 at 1 Hz, 1 from 1.5 to 2.5 Hz and 0 at 5 Hz, and sideways 1 up to 1.25 Hz and 0 at 2.5 Hz.",
            "Sideways frequencies outside of 0.5 to 2.5 Hz give no result.",
            "Lively bridges need a dynamic analysis with their real shape and damping.",
        ),
        sources=(en1995_bridge("Annex B", "Equations B.1 to B.5 and Figures B.1 and B.2."),),
        related=(
            "mechanical/J-9201",
            "mechanical/J-8403",
            "mechanical/J-6411",
        ),
        formula=_formula,
    )
)
