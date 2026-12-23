"""mechanical/G-7140 — deck support fastener under shear and uplift, AISI S310-20 D3.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_deck import s310
from ._aisi_s100 import basis_param
from .g7131_steel_deck_diaphragm_strength import CONNECTION

CALC_ID = "mechanical/G-7140"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
INDEX = {"LRFD": 0, "ASD": 1, "LSD": 2}


def _factor(basis, factors):
    """φ, or 1/Ω for ASD."""
    value = factors[INDEX[basis]]
    return 1.0 / value if basis == "ASD" else value


def _need(v, *names):
    for name in names:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is needed for this fastener. No result is returned.",
                hint=f"Enter {name}.",
            )


def _formula(v, ctx):
    basis, kind, tension = v["design_basis"], v["fastener"], v["tension"]
    shear = v["shear_strength"]
    if kind == "arc_spot_weld":
        _need(v, "pullover_strength")
        ratio = tension / (_factor(basis, (0.60, 2.5, 0.50)) * v["pullover_strength"])
        part = ratio**1.5
        shares = {"weld_share": 1.0 if part <= 0.15 else max(0.0, 1.0 - part) ** (1.0 / 1.5)}
    elif kind == "screw_into_steel":
        _need(v, "pullover_strength", "pullout_strength")
        whole = _factor(basis, CONNECTION[(v["load_type"], "screw")])
        over = (1.10 * _factor(basis, (0.65, 2.35, 0.55)) - 0.71 * tension / v["pullover_strength"]) / whole
        pull = (1.15 * _factor(basis, (0.60, 2.55, 0.50)) - tension / v["pullout_strength"]) / whole
        shares = {"pullover_share": min(1.0, over), "pullout_share": min(1.0, pull)}
        if v["screw_tensile_strength"] is not None:
            screw = 1.3 - tension / (_factor(basis, (0.50, 3.0, 0.40)) * v["screw_tensile_strength"])
            shares["screw_share"] = min(1.0, screw)
    else:
        _need(v, "pullover_strength", "pullout_available")
        least = min(_factor(basis, (0.50, 3.00, 0.40)) * v["pullover_strength"], v["pullout_available"])
        shares = {"fastener_share": 1.0 - tension / least}
    least = min(shares.values())
    if least <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the uplift leaves no shear strength in the fastener. No result is returned.",
            hint="Use more or stronger fasteners.",
        )
    if tension == 0.0 and least < 1.0:
        ctx.warn(
            "no_tension",
            "Without uplift the full shear strength counts. The interaction equation of the standard gives less at T = 0.",
        )
    return {"reduced_shear_strength": least * shear, "reduction": least, **shares}


register(
    Calculation(
        id=CALC_ID,
        name="Steel deck fastener under shear and wind uplift (AISI S310)",
        version="1.0.0",
        summary=(
            "Nominal shear strength that a weld, screw or power-actuated fastener keeps for diaphragm action while wind lifts "
            "the deck. The result goes into the diaphragm calculation in place of the full strength."
        ),
        keywords=(
            "steel deck fastener combined shear and uplift",
            "diaphragm shear with wind uplift interaction",
            "arc spot weld shear tension interaction deck",
            "deck screw pull-over pull-out with diaphragm shear",
            "屋面板 连接件 剪力 风吸力 共同作用",
            "压型钢板 横隔板 风吸 折减",
            "AISI S310 剪拉相关 自攻螺钉 点焊 射钉",
        ),
        inputs=(
            basis_param(),
            Param(
                "fastener",
                "Arc spot weld, screw into steel, or power-actuated fastener.",
                kind="choice",
                choices=("arc_spot_weld", "screw_into_steel", "power_actuated"),
            ),
            Param(
                "load_type",
                "Load on the diaphragm, for the factor of the diaphragm with screws: wind or other.",
                kind="choice",
                choices=("wind", "other"),
                default="wind",
                default_reason="Uplift comes from wind.",
            ),
            Param(
                "tension",
                "Uplift on one fastener: service load for ASD, factored load for LRFD and LSD.",
                unit="kN",
                symbol="T",
                hard_min=0.0,
            ),
            Param(
                "shear_strength",
                "Nominal shear strength of the fastener without uplift.",
                unit="kN",
                symbol="P_nf",
                **_POS,
            ),
            Param(
                "pullover_strength",
                "Nominal pull-over strength of the fastener. For a weld its nominal tension strength.",
                unit="kN",
                symbol="P_nov",
                required=False,
                **_POS,
            ),
            Param(
                "pullout_strength",
                "Screw: nominal pull-out strength.",
                unit="kN",
                symbol="P_not",
                required=False,
                **_POS,
            ),
            Param(
                "screw_tensile_strength",
                "Screw: nominal breaking strength in tension, when breaking of the screw governs.",
                unit="kN",
                symbol="P_nts",
                required=False,
                **_POS,
            ),
            Param(
                "pullout_available",
                "Power-actuated fastener: available pull-out strength from its tests, with their factor.",
                unit="kN",
                symbol="P_aot",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("reduced_shear_strength", "Nominal shear strength together with the uplift.", "kN", "P_nft"),
            Output("reduction", "Reduced over full strength.", "1", "r"),
            Output("weld_share", "Share left in the weld.", "1", "r_w", intermediate=True),
            Output("pullover_share", "Share left with pull-over.", "1", "r_ov", intermediate=True),
            Output("pullout_share", "Share left with pull-out.", "1", "r_ot", intermediate=True),
            Output("screw_share", "Share left with breaking of the screw.", "1", "r_s", intermediate=True),
            Output("fastener_share", "Share left in the power-actuated fastener.", "1", "r_p", intermediate=True),
        ),
        formulas=(
            "P_nft = r·P_nf, r = min(shares) ≤ 1. ASD: 1/Ω in place of each φ",
            "Weld: r_w = 1 for (T/(φ_t·P_nov))^1.5 ≤ 0.15",
            "Weld: r_w = (1 − (T/(φ_t·P_nov))^1.5)^(1/1.5) above",
            "Weld: φ_t = 0.60 (LRFD), 0.50 (LSD), Ω_t = 2.5",
            "Screw: r_ov = (1.10·φ − 0.71·T/P_nov)/φ_d, φ = 0.65, 0.55 (LSD), Ω = 2.35",
            "Screw: r_ot = (1.15·φ − T/P_not)/φ_d, φ = 0.60, 0.50 (LSD), Ω = 2.55",
            "Screw: r_s = 1.3 − T/(φ_t·P_nts), φ_t = 0.50, 0.40 (LSD), Ω_t = 3.0",
            "φ_d wind: 0.80, 0.75 (LSD), Ω_d = 2.00; other: 0.70, 0.55 (LSD), Ω_d = 2.30",
            "Power-actuated: r_p = 1 − T/min(φ_ov·P_nov, P_aot)",
            "Power-actuated: φ_ov = 0.50, 0.40 (LSD), Ω_ov = 3.00",
        ),
        assumptions=(
            "Put P_nft in place of P_nf in mechanical/G-7131 for the support fasteners. The side lap connections and the edge "
            "fasteners between supports may keep their full strength.",
            "The three shares of a screw are the three limit states of the standard; the least counts.",
        ),
        limitations=(
            "Screws no. 12 or 14 for pull-over, sheet 0.724 to 1.13 mm; support at least 2.5 times as thick as the sheet.",
            "Support 0.754 to 1.84 mm thick for the pull-out equation. Outside these limits the standard asks for tests.",
            "Supports of wood and insulation between deck and support are not covered.",
            "The fastener also needs its own check for uplift alone.",
        ),
        sources=(s310("D3.1.1, D3.1.2.1, D3.1.3, table B1.1-1"),),
        related=("mechanical/G-7131", "mechanical/G-7120", "mechanical/G-7121", "mechanical/G-7127"),
        formula=_formula,
    )
)
