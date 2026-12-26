"""mechanical/H-6004 — insulation of a buried steam pipe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-6004"


LAYERS = own(
    "Resistances in series up to the surface of the ground",
    "Layers of a cylinder and the exact resistance of a round pipe below a plane surface. The thickness is found by bisection, as the temperature of the jacket falls steadily with it while the layer conducts less than the ground.",
)
C104 = Source(
    title="CJJ/T 104-2014 Technical specification for directly buried steam heating pipeline in city (城镇供热直埋蒸汽管道技术规程)",
    publisher="Ministry of Housing and Urban-Rural Development of the People's Republic of China",
    year=2014,
    license_status="method_cited",
    section="Clause 6.1.5",
    url="https://www.yuanlin8.com/guifan/nuantong/b1c861b3.html",
    note="Read for the limits: 50 °C at the jacket, and at the joint of two materials 0.8 of the safe temperature of the outer one. Its own equations are not used.",
)


def _formula(v, ctx):
    d = v["pipe_diameter"] / 1000.0
    hot, cold, k_g, k_o = (
        v["steam_temperature"],
        v["ground_temperature"],
        v["ground_conductivity"],
        v["outer_conductivity"],
    )
    if hot <= cold:
        raise scope_error(CALC_ID, "the pipe is not warmer than the ground.", "Check the temperatures.")
    inner = 0.0
    for row in v["inner_layers"]:
        wide = d + row["thickness"] / 500.0
        inner += math.log(wide / d) / (2.0 * math.pi * row["conductivity"])
        d = wide
    deep = v["depth"] + (k_g / v["surface_coefficient"] if v["surface_coefficient"] is not None else 0.0)
    most = 2.0 * v["depth"] / 1.05
    if d >= most:
        raise scope_error(CALC_ID, "the pipe with its inner layers is not wholly in the ground.", "Raise the depth.")

    def state(s: float) -> tuple[float, float, float, float]:
        outer = math.log((d + 2.0 * s) / d) / (2.0 * math.pi * k_o)
        ground = math.acosh(2.0 * deep / (d + 2.0 * s)) / (2.0 * math.pi * k_g)
        q = (hot - cold) / (inner + outer + ground)
        return cold + q * ground, q, outer, ground

    limit = v["jacket_limit"]
    if v["outer_thickness"] is not None:
        s = v["outer_thickness"] / 1000.0
        if d + 2.0 * s >= most:
            raise scope_error(CALC_ID, "the jacket is not wholly in the ground.", "Raise the depth.")
    else:
        if limit <= cold:
            raise scope_error(CALC_ID, "the limit is not above the ground temperature.", "Raise the limit.")
        if k_o >= k_g:
            raise scope_error(CALC_ID, "the outer layer conducts no less than the ground.", "Check k_o.")
        low, high = 0.0, (most - d) / 2.0
        if state(high)[0] > limit:
            text = f"even {high * 1000.0:.0f} mm leaves the jacket at {state(high)[0]:.1f} °C."
            raise scope_error(CALC_ID, text, "Add inner layers, or bury the pipe less deep.")
        if state(low)[0] > limit:
            for _ in range(80):
                middle = (low + high) / 2.0
                low, high = (middle, high) if state(middle)[0] > limit else (low, middle)
            s = high
        else:
            s = 0.0
            ctx.warn("no_outer_layer", "The inner layers alone keep the jacket below its limit.")
    jacket, q, outer, ground = state(s)
    joint = jacket + q * outer
    if jacket > limit + 1e-6:
        ctx.warn("hot_jacket", "The jacket is hotter than its limit: make the insulation thicker.")
    out = {
        "thickness": s * 1000.0,
        "jacket_temperature": jacket,
        "joint_temperature": joint,
        "heat_loss": q,
        "jacket_diameter": (d + 2.0 * s) * 1000.0,
        "ground_resistance": ground,
        "insulation_resistance": inner + outer,
    }
    if v["outer_limit"] is not None:
        if v["outer_limit"] <= 0.0:
            raise scope_error(CALC_ID, "the safe temperature has to be above 0 °C.", "Check outer_limit.")
        allowed = v["limit_factor"] * v["outer_limit"]
        out["joint_allowed"] = allowed
        out["joint_utilization"] = joint / allowed
        if joint > allowed:
            ctx.warn("hot_joint", "The outer layer begins too hot: make the inner layers thicker.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buried steam pipe: outer layer that keeps the jacket cool",
        version="1.0.0",
        summary=(
            "Thickness of the outer insulation layer that keeps the jacket of a directly buried steam pipe at its "
            "limit, with inner layers of other materials or a gap, the temperature at each joint against the "
            "limit of the outer material, and the heat loss."
        ),
        keywords=(
            "buried steam pipe insulation",
            "direct buried steam pipe",
            "steam pipe jacket temperature underground",
            "composite insulation buried pipe",
            "interface temperature insulation layers",
            "直埋蒸汽管 保温",
            "直埋蒸汽管道 保温层",
            "复合保温 界面温度",
            "外护管 50℃",
            "钢套钢 保温计算",
            "蒸汽直埋管 散热",
        ),
        inputs=(
            temperature("steam_temperature", "Temperature of the steam pipe.", "t_s"),
            positive("pipe_diameter", "Outside diameter of the steam pipe.", "mm", "d"),
            Param(
                "inner_layers",
                "Inner layers from the pipe outwards; a gap of air or vacuum enters with its effective conductivity.",
                kind="table",
                fields=(
                    positive("thickness", "Thickness of the layer.", "mm", "s_i"),
                    positive("conductivity", "Conductivity of the layer at its mean temperature.", "W/(m*K)", "k_i"),
                ),
                min_rows=0,
                max_rows=6,
            ),
            positive(
                "outer_conductivity", "Conductivity of the outer layer at its mean temperature.", "W/(m*K)", "k_o"
            ),
            positive(
                "outer_thickness",
                "Thickness of the outer layer, to check a given one; left out, the one needed is found.",
                "mm",
                "s_o",
                required=False,
            ),
            temperature("outer_limit", "Safe temperature of the material of the outer layer.", "t_lim", required=False),
            Param(
                "limit_factor",
                "Share of the safe temperature allowed at the joint.",
                unit="1",
                symbol="f",
                required=False,
                default=0.8,
                default_reason="CJJ/T 104-2014 clause 6.1.5",
                hard_min=0.1,
                hard_max=1.0,
            ),
            temperature(
                "jacket_limit",
                "Highest temperature of the jacket.",
                "t_J,max",
                required=False,
                default=50.0,
                default_reason="CJJ/T 104-2014 clause 6.1.5",
            ),
            positive("depth", "Depth of the axis of the pipe.", "m", "H"),
            positive("ground_conductivity", "Thermal conductivity of the ground.", "W/(m*K)", "k_g"),
            temperature(
                "ground_temperature", "Undisturbed temperature of the ground at the depth of the pipes.", "t_g"
            ),
            positive(
                "surface_coefficient",
                "Surface coefficient between the ground and the air; left out, the surface of the ground keeps its temperature.",
                "W/(m**2*K)",
                "h",
                required=False,
            ),
        ),
        outputs=(
            Output("thickness", "Thickness of the outer layer, needed or given.", "mm", "s"),
            Output("jacket_temperature", "Mean temperature of the jacket.", "degC", "t_J"),
            Output("joint_temperature", "Temperature where the outer layer begins.", "degC", "t_o"),
            Output("joint_allowed", "Temperature allowed there.", "degC", "t_o,max"),
            Output("joint_utilization", "Temperature there over the allowed one.", "1", "u_o"),
            Output("heat_loss", "Heat loss per metre.", "W/m", "q"),
            Output("jacket_diameter", "Diameter over the outer layer.", "mm", "D"),
            Output("ground_resistance", "Resistance of the ground.", "m*K/W", "R_g"),
            Output("insulation_resistance", "Resistance of all layers.", "m*K/W", "R_i"),
        ),
        formulas=(
            "D = D_o + 2·s, D_o the diameter over the inner layers",
            ("R_i = Σ ln(D_i/D_{i−1})/(2·π·k_i) + ln(D/D_o)/(2·π·k_o), R_g = arcosh(2·H'/D)/(2·π·k_g), H' = H + k_g/h"),
            "q = (t_s − t_g)/(R_i + R_g), t_J = t_g + q·R_g",
            "s: the least thickness with t_J ≤ t_J,max",
            "t_o = t_J + q·ln(D/D_o)/(2·π·k_o), t_o,max = f·t_lim, u_o = t_o/t_o,max",
        ),
        assumptions=(
            "Steady state; the ground is even and its conductivity constant.",
            "Steel pipe and jacket have no resistance; supports and wet insulation are left out.",
            "The conductivities belong to the mean temperature of each layer.",
        ),
        limitations=(
            "A thicker outer layer makes the joint hotter: when the joint is too hot, add to the inner layers.",
            "Fixed supports and bends lose far more and have to be checked by themselves.",
            "The thickness of a layer changes its mean temperature: repeat with the conductivity that fits.",
            "Two or more pipes in one trench warm each other: see mechanical/H-6001.",
        ),
        sources=(
            LAYERS,
            C104,
        ),
        related=(
            "mechanical/H-6001",
            "mechanical/H-6003",
            "mechanical/P-812",
            "mechanical/H-5011",
        ),
        formula=_formula,
    )
)
