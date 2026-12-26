"""mechanical/L-6209 — alternative design force of diaphragms with R_s, NEHRP Provisions 2015, 12.10.3."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._nehrp2015 import provisions

CALC_ID = "mechanical/L-6209"
SHAPE = {"buckling_restrained_brace": 0.3, "moment_frame": 0.7, "dual_system": 0.85, "other": 1.0}
# Table 12.10-1: shear-controlled, flexure-controlled
RS = {
    "cast_in_place_concrete": (1.5, 2.0),
    "precast_elastic": (0.7, 0.7),
    "precast_basic": (1.0, 1.0),
    "precast_reduced": (1.4, 1.4),
    "wood_sheathed": (3.0, None),
}


def _formula(v, ctx):
    n, sds, ie = int(v["stories"]), v["sds"], v["importance"]
    rs = RS[v["diaphragm"]][v["control"] == "flexure"]
    if rs is None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: Table 12.10-1 has no flexure-controlled wood diaphragm.",
            hint="Take shear for a wood-sheathed diaphragm.",
        )
    zs = SHAPE[v["system"]]
    share = 1.0 - 1.0 / n
    gamma1, gamma2 = 1.0 + zs / 2.0 * share, 0.9 * zs * share**2
    cs2 = min((0.15 * n + 0.25) * ie * sds, ie * sds, ie * v["sd1"] / (0.03 * (n - 1))) if n >= 2 else 0.0
    cp0 = 0.4 * sds * ie
    cpn = sqrt((gamma1 * v["overstrength"] * v["cs"]) ** 2 + (gamma2 * cs2) ** 2)
    x = v["height_ratio"]
    part = x if n <= 2 else max(x - 0.8, 0.0) / 0.2
    cpx = cp0 + (cpn - cp0) * part
    ratio, least = cpx / rs, 0.2 * sds * ie
    if ratio < least:
        ctx.warn("least_force", "The least force of 0.2 S_DS I_e w_px governs.")
    force = max(ratio, least) * v["weight"]
    return {
        "diaphragm_force": force,
        "collector_force": force * (1.0 if v["light_frame_shear_walls"] == "yes" else 1.5),
        "acceleration_coefficient": cpx,
        "reduction_factor": rs,
        "coefficient_base": cp0,
        "coefficient_top": cpn,
        "higher_mode_coefficient": cs2,
        "first_mode_factor": gamma1,
        "higher_mode_factor": gamma2,
    }


def _positive(name, text, symbol, **kw):
    return Param(name, text, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Seismic force on diaphragms with the factor R_s (NEHRP 2015)",
        version="1.0.0",
        summary="Design force of a floor or roof diaphragm and of its collectors after the alternative provisions of the 2015 NEHRP Provisions: first mode with overstrength, higher modes, and the diaphragm reduction factor R_s.",
        keywords=(
            "alternative diaphragm design force",
            "diaphragm design force reduction factor Rs",
            "precast concrete diaphragm seismic force",
            "Cpx Cp0 Cpn",
            "collector seismic force 1.5",
            "隔板替代设计力法 Rs",
            "楼板隔板地震力",
            "预制楼盖 隔板 地震力",
        ),
        inputs=(
            Param("stories", "Number of stories above the base.", symbol="n", whole=True, hard_min=1, hard_max=200),
            Param(
                "height_ratio",
                "Height of the diaphragm above the base divided by the structural height.",
                symbol="h_x/h_n",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            _positive("weight", "Weight tributary to the diaphragm.", "w_px", unit="kN"),
            _positive("sds", "Design spectral acceleration at short periods, in g.", "S_DS", hard_max=5.0),
            _positive("sd1", "Design spectral acceleration at 1 s, in g.", "S_D1", hard_max=5.0),
            _positive("cs", "Seismic response coefficient of the structure.", "C_s", hard_max=2.0),
            Param(
                "overstrength", "Overstrength factor of the seismic system.", symbol="Ω_0", hard_min=1.0, hard_max=4.0
            ),
            Param(
                "system",
                "Seismic system. dual_system: with special or intermediate moment frames for at least 25 % of the force.",
                kind="choice",
                choices=tuple(SHAPE),
            ),
            Param(
                "diaphragm",
                "Diaphragm. Precast: elastic, basic or reduced design option.",
                kind="choice",
                choices=tuple(RS),
            ),
            Param(
                "control",
                "What limits the strength of the diaphragm.",
                kind="choice",
                choices=("shear", "flexure"),
                default="shear",
                default_reason="Gives the larger force.",
            ),
            Param(
                "importance",
                "Importance factor.",
                symbol="I_e",
                default=1.0,
                default_reason="Risk category I or II.",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "light_frame_shear_walls",
                "Whether light-frame shear walls alone brace the structure.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Collectors then take 1.5 times the force.",
            ),
        ),
        outputs=(
            Output("diaphragm_force", "In-plane design force of the diaphragm.", "kN", "F_px"),
            Output("collector_force", "Design force of the collectors in design categories C to F.", "kN", "F_col"),
            Output("acceleration_coefficient", "Design acceleration coefficient at the level.", "1", "C_px"),
            Output("reduction_factor", "Diaphragm design force reduction factor.", "1", "R_s"),
            Output("coefficient_base", "Coefficient at the base.", "1", "C_p0", True),
            Output("coefficient_top", "Coefficient at the structural height.", "1", "C_pn", True),
            Output("higher_mode_coefficient", "Higher mode seismic response coefficient.", "1", "C_s2", True),
            Output("first_mode_factor", "Contribution factor of the first mode.", "1", "Γ_m1", True),
            Output("higher_mode_factor", "Contribution factor of the higher modes.", "1", "Γ_m2", True),
        ),
        formulas=(
            "F_px = C_px w_px / R_s ≥ 0.2 S_DS I_e w_px; collectors: 1.5 F_px",
            "C_p0 = 0.4 S_DS I_e; C_pn = √((Γ_m1 Ω_0 C_s)² + (Γ_m2 C_s2)²)",
            "C_s2 = min((0.15 n + 0.25) I_e S_DS, I_e S_DS, I_e S_D1 / (0.03 (n - 1))); 0 for n = 1",
            "Γ_m1 = 1 + z_s/2 (1 - 1/n); Γ_m2 = 0.9 z_s (1 - 1/n)²",
            "C_px linear from C_p0 at the base to C_pn at the top (n ≤ 2); C_p0 up to 0.8 h_n, then linear to C_pn (n ≥ 3)",
        ),
        assumptions=("The force acts in one of the two main directions; both must be checked.",),
        limitations=(
            "Forces of transfer diaphragms, times the overstrength factor, come on top.",
            "The Provisions ask for this method for precast diaphragms in categories C to F, and allow it for cast-in-place concrete, wood, and precast in category B.",
            "Each precast option has its own rules for connectors and detailing.",
            "The 2020 edition of the Provisions replaced this one.",
        ),
        sources=(
            provisions(
                "12.10, 12.10.3.1 to 12.10.3.5, Eq. 12.10-4 to 12.10-12, Table 12.10-1",
                "Forces, coefficients, collectors and reduction factors.",
            ),
        ),
        related=("mechanical/L-6104", "mechanical/L-6004"),
        formula=_formula,
    )
)
