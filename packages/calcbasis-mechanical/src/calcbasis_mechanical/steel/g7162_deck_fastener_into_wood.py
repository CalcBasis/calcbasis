"""mechanical/G-7162 — screw or nail from steel deck into a wood support, AISI S310-20 D1.1.4.2 and D5.2.3."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_deck import s310
from ._aisi_s100 import available, basis_param

CALC_ID = "mechanical/G-7162"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, depth = v["diameter"], v["penetration"]
    if v["fastener"] == "screw":
        if v["full_penetration"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: full_penetration is for nails only. No result is returned.",
                hint="Leave it out: a screw reaches its full strength at 7·d.",
            )
        full, least = 7.0 * d, 4.0 * d
    else:
        full = v["full_penetration"]
        if full is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a nail needs full_penetration. No result is returned.",
                hint="Take the depth for full strength from table D1.1.4.2-2 of AISI S310-20 for the wood group.",
            )
        least = full / 3.0
    if depth < least * (1 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the penetration must be at least {least:.4g} mm. No result is returned.",
            hint="Use a longer fastener.",
        )
    share = min(depth / full, 1.0)
    wood = share * v["wood_factor"] * v["specific_gravity"]
    sheet = v["sheet_factor"] * v["thickness"] * d * v["tensile_strength"] / 1e3
    nominal = min(wood, sheet, v["fastener_strength"])
    out = {
        "nominal_strength": nominal,
        "available_strength": available(nominal, v["design_basis"], (0.55, 3.00, 0.50)),
        "flexibility": 1.5 * 28.8 / (1000.0 * sqrt(v["thickness"])),
        "wood_strength": wood,
        "sheet_strength": sheet,
        "penetration_factor": share,
    }
    if v["shear"] is not None:
        out["utilisation"] = v["shear"] / out["available_strength"]
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The shear force is above the available strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Screw or nail from steel deck into a wood support: shear strength and flexibility (AISI S310)",
        version="1.0.0",
        summary=(
            "Shear strength of a wood screw or nail that holds steel deck or panel on a wood support, from bearing in the wood "
            "and in the sheet and the depth in the wood, and its flexibility for the diaphragm stiffness."
        ),
        keywords=(
            "steel deck screw into wood support shear",
            "metal panel nail wood purlin diaphragm strength",
            "AISI S310 D1.1.4 wood support connection",
            "post-frame metal roof fastener shear",
            "压型钢板 木支座 螺钉 抗剪",
            "钢板 木檩条 钉 连接 横隔板 AISI S310",
            "木结构 金属屋面 紧固件 抗剪 美标",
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
                "wood_factor",
                "Strength in the wood per unit of specific gravity, from table D1.1.4.2-1 for the fastener size.",
                unit="kN",
                symbol="p_w",
                **_POS,
            ),
            Param(
                "sheet_factor",
                "Factor for bearing in the sheet, from the same table.",
                unit="1",
                symbol="k_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "specific_gravity", "Specific gravity of the wood.", unit="1", symbol="G_w", hard_min=0.2, hard_max=1.0
            ),
            Param("thickness", "Base steel thickness of the sheet under the head.", unit="mm", symbol="t", **_POS),
            Param("tensile_strength", "Tensile strength of the sheet.", unit="MPa", symbol="F_u", **_POS),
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
            Output("flexibility", "Flexibility of the fastener for the diaphragm.", "mm/kN", "S_f"),
            Output("utilisation", "Force over strength.", "1", "η"),
            Output("wood_strength", "Strength in the wood.", "kN", "P_w", intermediate=True),
            Output("sheet_strength", "Strength in the sheet.", "kN", "P_s", intermediate=True),
            Output("penetration_factor", "Part of the full strength in the wood.", "1", "k_h", intermediate=True),
        ),
        formulas=(
            "P_nf = min(P_w, P_s, P_ss)",
            "P_w = k_h·p_w·G_w, k_h = h/h_f ≤ 1",
            "Screw: h_f = 7·d, h ≥ 4·d. Nail: h ≥ h_f/3",
            "P_s = k_s·t·d·F_u",
            "P_a = 0.55·P_nf (LRFD), 0.50·P_nf (LSD), P_nf/3.00 (ASD)",
            "S_f = 1.5·28.8/(1000·√t), t in mm, S_f in mm/kN",
        ),
        assumptions=(
            "The fastener goes through the bottom flat of the panel, which lies on the wood.",
            "The wood is dry and seasoned. Spacing and edge distances follow the wood and the steel rules.",
        ),
        limitations=(
            "Not for fasteners through the top flat or through insulation.",
            "Pull-out and pull-over under uplift need their own check. Factors for diaphragms, not for single connections.",
        ),
        sources=(s310("D1.1.4.1, D1.1.4.2, D5.2.3"),),
        related=("mechanical/G-7131", "mechanical/G-7132", "mechanical/G-7140"),
        formula=_formula,
    )
)
