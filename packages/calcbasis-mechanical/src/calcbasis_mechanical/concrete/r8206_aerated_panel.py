"""mechanical/R-8206 — Reinforced aerated concrete panel in bending (JGJ/T 17)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative, positive
from ..loads._gb_live_sources import gb55001
from ._strengthen import (
    STEEL_MODULUS,
)

CALC_ID = "mechanical/R-8206"
jgj17 = _read(
    "JGJ/T 17-2020, Technical standard for application of autoclaved aerated concrete product",
    _MOHURD,
    2020,
    _LIBRARY + "9644b003a7.html",
)
# table 3.2.2, values for panels: design and characteristic strength in compression and tension; table 3.2.3: modulus for sand, for fly ash
CLASSES = {
    "A3.5": (2.02, 0.32, 0.45, 1900.0, 1700.0),
    "A5.0": (2.89, 0.35, 0.49, 2300.0, 2000.0),
    "A7.5": (3.91, 0.39, 0.55, 2300.0, 2000.0),
}


def _formula(v, ctx):
    b, h, h0, span = v["width"], v["thickness"], v["effective_depth"], 1000.0 * v["span"]
    if h0 >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below thickness.",
            hint="Measure it from the top face to the lower bars.",
        )
    fc, ft, ftk, sand, ash = CLASSES[v["strength_class"]]
    modulus = sand if v["raw_material"] == "sand" else ash
    strip = b / 1000.0
    dead, live = v["dead_load"] * strip, v["live_load"] * strip
    design = v["dead_factor"] * dead + v["live_factor"] * live
    whole, lasting = dead + live, dead + v["lasting_share"] * live
    arm = span**2 / 8.0
    moment, shear = design * arm, design * span / 2.0
    x = v["steel_strength"] * v["bars"] / (fc * b)
    if x > 0.5 * h0:
        ctx.warn("much_steel", "There are more bars than allowed. The strength is taken with the largest amount.")
        x = 0.5 * h0
    strength = 0.75 * fc * b * x * (h0 - x / 2.0)
    shear_strength = 0.45 * ft * b * h0
    ratio = STEEL_MODULUS / modulus
    turned = (ratio - 1.0) * v["bars"]
    middle = (b * h * h / 2.0 + turned * h0) / (b * h + turned)
    inertia = b * h**3 / 12.0 + b * h * (middle - h / 2.0) ** 2 + turned * (h0 - middle) ** 2
    stress = whole * arm * (h - middle) / inertia
    short = 0.85 * modulus * inertia
    lasting_stiffness = short * whole / (lasting * (v["creep_factor"] - 1.0) + whole)
    sag = 5.0 * whole * span**4 / (384.0 * lasting_stiffness)
    uses = (
        100.0 * moment / strength,
        100.0 * shear / shear_strength,
        100.0 * stress / ftk,
        100.0 * sag / (span / 200.0),
    )
    for use, code, words in zip(
        uses,
        ("bending", "shear", "cracks", "deflection"),
        ("too weak in bending", "too weak in shear", "likely to crack in use", "too soft"),
        strict=True,
    ):
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(code, f"The panel is {words}.")
    return {
        "bending_utilization": uses[0],
        "shear_utilization": uses[1],
        "crack_utilization": uses[2],
        "deflection_utilization": uses[3],
        "moment": moment / 1e6,
        "bending_strength": strength / 1e6,
        "shear": shear / 1e3,
        "shear_strength": shear_strength / 1e3,
        "edge_stress": stress,
        "deflection": sag,
        "stiffness": lasting_stiffness / 1e9,
        "depth": x,
        "largest_bars": 0.5 * h0 * fc * b / v["steel_strength"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced aerated concrete panel in bending (JGJ/T 17)",
        version="1.0.0",
        summary="Bending strength, shear strength, crack check and deflection of a simply supported roof or floor panel of autoclaved aerated concrete with bars, to JGJ/T 17.",
        keywords=(
            "autoclaved aerated concrete",
            "AAC",
            "ALC panel",
            "roof panel",
            "floor panel",
            "bending",
            "deflection",
            "蒸压加气混凝土",
            "加气混凝土板",
            "配筋板材",
            "屋面板",
            "楼板",
            "受弯",
            "挠度",
            "JGJ/T 17",
        ),
        inputs=(
            positive("span", "Span of the panel between the centres of its supports.", "m", "l_0"),
            Param(
                "width",
                "Width of the panel.",
                unit="mm",
                symbol="b",
                default=600.0,
                default_reason="usual panel",
                hard_min=200.0,
                hard_max=1000.0,
            ),
            positive("thickness", "Thickness of the panel.", "mm", "h"),
            positive("effective_depth", "Depth from the top face to the lower bars. The cover is 20 mm.", "mm", "h_0"),
            Param(
                "strength_class",
                "Strength class of the aerated concrete. Panels need A3.5 at least.",
                kind="choice",
                choices=("A3.5", "A5.0", "A7.5"),
                default="A5.0",
                default_reason="common for floor panels",
            ),
            Param(
                "raw_material",
                "The panel is made of cement, lime and sand, or of cement, lime and fly ash.",
                kind="choice",
                choices=("sand", "fly_ash"),
                default="sand",
                default_reason="common today",
            ),
            positive("bars", "Lower bars in the panel.", "mm**2", "A_s"),
            positive("steel_strength", "Design strength of these bars.", "MPa", "f_y"),
            not_negative(
                "dead_load", "Weight of the panel with bars and moisture and of all layers on it.", "kN/m**2", "g_k"
            ),
            not_negative("live_load", "Live load.", "kN/m**2", "q_k"),
            Param(
                "lasting_share",
                "Part of the live load that is always there.",
                unit="1",
                symbol="ψ_q",
                default=0.4,
                default_reason="dwellings",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "dead_factor",
                "Partial factor of the dead load.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "live_factor",
                "Partial factor of the live load.",
                unit="1",
                symbol="γ_Q",
                default=1.5,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "creep_factor",
                "Growth of the deflection with time.",
                unit="1",
                symbol="θ",
                default=2.0,
                default_reason="5.4.5",
                hard_min=1.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("bending_utilization", "Moment against the strength.", "percent", "η_M"),
            Output("shear_utilization", "Shear force against the strength.", "percent", "η_V"),
            Output(
                "crack_utilization", "Tension at the lower face against the characteristic strength.", "percent", "η_t"
            ),
            Output("deflection_utilization", "Deflection against 1/200 of the span.", "percent", "η_f"),
            Output("moment", "Design moment.", "kN*m", "M"),
            Output("bending_strength", "Bending strength.", "kN*m", "M_u"),
            Output("shear", "Design shear force.", "kN", "V"),
            Output("shear_strength", "Shear strength.", "kN", "V_u"),
            Output("edge_stress", "Tension at the lower face.", "MPa", "σ_t"),
            Output("deflection", "Deflection with creep.", "mm", "f"),
            Output("stiffness", "Stiffness for lasting loads.", "kN*m**2", "B"),
            Output("depth", "Depth of the stress block.", "mm", "x"),
            Output("largest_bars", "Most bars that count.", "mm**2", "A_max"),
        ),
        formulas=(
            "M_u = 0.75·f_c·b·x·(h_0 − x/2), f_c·b·x = f_y·A_s, x ≤ 0.5·h_0",
            "V_u = 0.45·f_t·b·h_0",
            "M = (γ_G·g_k + γ_Q·q_k)·b·l_0²/8, V = (γ_G·g_k + γ_Q·q_k)·b·l_0/2",
            "σ_t = M_k/W ≤ f_tk, M_k = (g_k + q_k)·b·l_0²/8",
            "B = M_k/(M_q·(θ − 1) + M_k)·0.85·E_c·I_0, M_q = (g_k + ψ_q·q_k)·b·l_0²/8",
            "f = 5·(g_k + q_k)·b·l_0⁴/(384·B) ≤ l_0/200",
            "A_max = 0.5·h_0·f_c·b/f_y",
        ),
        assumptions=(
            "The panel rests freely on two supports, and the load is even.",
            "The bars are turned into concrete with E_s = 200000 MPa for the uncracked section.",
            "0.75 stands for the factor 1.33 on the strength of aerated concrete members (5.1.2).",
        ),
        limitations=(
            "Follows JGJ/T 17-2020, with load factors of GB 55001-2021.",
            "The strengths are those for panels, with a scatter of 10 % at most in the works test.",
            "The upper bars do not count. The bars must be welded into mats with three cross bars at the ends (5.5.17).",
            "The maker of the panel guarantees its strength. Prefer the maker's load table where there is one.",
            "Panels in a wall under wind are bent as well, but their fixings need their own check.",
        ),
        sources=(
            jgj17("5.4.1 to 5.4.5, 3.2.2, 3.2.3, 5.1.2", "Reinforced panels in bending, strengths and modulus."),
            gb55001("3.1.13", "Load factors."),
        ),
        related=(
            "mechanical/R-3001",
            "mechanical/R-8203",
            "mechanical/R-2401",
        ),
        formula=_formula,
    )
)
