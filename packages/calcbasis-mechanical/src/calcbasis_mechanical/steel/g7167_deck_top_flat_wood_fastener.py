"""mechanical/G-7167 — screw or nail through the top flat at a side lap into a wood support, AISI S310-20 D1.1.4.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_deck import s310
from ._aisi_s100 import available, basis_param

CALC_ID = "mechanical/G-7167"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    screw = v["fastener"] == "screw"
    d, depth, full, stitch = v["diameter"], v["penetration"], v["full_penetration"], v["stitch_strength"]
    if screw == (full is not None):
        raise CalcError(
            "invalid_value" if screw else "missing_input",
            f"{CALC_ID}: full_penetration is needed for a nail and not used for a screw. No result is returned.",
            hint="For a nail take it from table D1.1.4.2-2 of AISI S310-20. A screw reaches its full strength at 7·d.",
        )
    if screw != (stitch is not None):
        raise CalcError(
            "missing_input" if screw else "invalid_value",
            f"{CALC_ID}: stitch_strength is needed for a screw and not used for a nail. No result is returned.",
            hint="It is the strength of the screw between the two sheets, from mechanical/G-7120 without tilting.",
        )
    full = 7.0 * d if screw else full
    least = 4.0 * d if screw else full / 3.0
    if depth < least * (1 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the penetration must be at least {least:.4g} mm. No result is returned.",
            hint="Use a longer fastener.",
        )
    share = min(depth / full, 1.0)
    held = share * v["strength_factor"] * v["thickness"]
    nominal = min(max(held, stitch or 0.0), v["fastener_strength"])
    out = {
        "nominal_strength": nominal,
        "available_strength": available(nominal, v["design_basis"], (0.55, 3.00, 0.50)),
        "held_strength": held,
        "penetration_factor": share,
    }
    if screw:
        out["sidelap_ratio"] = stitch / nominal
    if v["shear"] is not None:
        out["utilisation"] = v["shear"] / out["available_strength"]
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The shear force is above the available strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Metal roof side lap fastener through the top flat into wood: shear strength (AISI S310)",
        version="1.0.0",
        summary=(
            "Shear strength of a wood screw or nail that goes through the raised side lap of a metal panel into a wood "
            "support, with or without insulation, from the two sheets and the depth in the wood."
        ),
        keywords=(
            "metal roof screw through rib into wood purlin",
            "side lap fastener top flat wood support",
            "post-frame building roof diaphragm lap screw",
            "AISI S310 D1.1.4.3 top flat",
            "金属屋面 波峰 螺钉 木檩条 抗剪",
            "压型钢板 波峰 搭接 钉 木支座",
            "搭接边 螺钉 穿波峰 木梁 AISI S310",
        ),
        inputs=(
            basis_param(),
            Param("fastener", "Wood screw or nail.", kind="choice", choices=("screw", "nail")),
            Param("diameter", "Nominal diameter.", unit="mm", symbol="d", **_POS),
            Param("penetration", "Depth in the wood, of the threaded part for a screw.", unit="mm", symbol="h", **_POS),
            Param(
                "full_penetration",
                "Depth for full strength of a nail, from table D1.1.4.2-2 for the wood group.",
                unit="mm",
                symbol="h_f",
                required=False,
                **_POS,
            ),
            Param(
                "strength_factor",
                "Strength per mm of sheet at full depth, from table D1.1.4.3-1 for the fastener size.",
                unit="kN/mm",
                symbol="p_t",
                **_POS,
            ),
            Param(
                "thickness",
                "Base steel thickness of the thinner sheet at the side lap.",
                unit="mm",
                symbol="t",
                hard_min=0.35,
                hard_max=1.91,
            ),
            Param(
                "stitch_strength",
                "Nominal strength of the screw between the two sheets alone.",
                unit="kN",
                symbol="P_ns",
                required=False,
                **_POS,
            ),
            Param(
                "fastener_strength",
                "Shear strength of the fastener itself, from its maker.",
                unit="kN",
                symbol="P_ss",
                **_POS,
            ),
            Param(
                "shear",
                "Shear force on the fastener, for the utilisation.",
                unit="kN",
                symbol="V",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "Available shear strength.", "kN", "P_a"),
            Output("nominal_strength", "Nominal shear strength.", "kN", "P_nf"),
            Output("sidelap_ratio", "Strength between the sheets over the nominal strength.", "1", "α_s"),
            Output("utilisation", "Force over strength.", "1", "η"),
            Output("held_strength", "Strength of the fastener held by the wood.", "kN", "P_h", intermediate=True),
            Output("penetration_factor", "Part of the full strength in the wood.", "1", "k_h", intermediate=True),
        ),
        formulas=(
            "P_nf = min(max(P_h, P_ns), P_ss) (screw), min(P_h, P_ss) (nail)",
            "P_h = k_h·p_t·t, k_h = h/h_f ≤ 1",
            "Screw: h_f = 7·d, h ≥ 4·d. Nail: h ≥ h_f/3",
            "P_a = 0.55·P_nf (LRFD), 0.50·P_nf (LSD), P_nf/3.00 (ASD)",
            "α_s = P_ns/P_nf",
        ),
        assumptions=(
            "The fastener is at a side lap inside the diaphragm, through both sheets.",
            "α_s goes into the connection factor β of the diaphragm.",
        ),
        limitations=(
            "Fasteners through the top flat inside the panel width count for nothing, and so do those at an edge panel unless "
            "a detail carries the shear to the support.",
            "Factors for diaphragms, not for single connections. Uplift needs its own check.",
        ),
        sources=(s310("D1.1.4.1, D1.1.4.3, D1.3.2.2 and table D1.1.4.3-1"),),
        related=("mechanical/G-7162", "mechanical/G-7131", "mechanical/G-7165"),
        formula=_formula,
    )
)
