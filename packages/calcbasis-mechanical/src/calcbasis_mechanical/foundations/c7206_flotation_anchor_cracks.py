"""mechanical/C-7206 — Crack control and corrosion class of flotation anchors (JGJ 476)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import gb50010
from ._gb import jgj476, positive
from ._pile_body import tension_crack

CALC_ID = "mechanical/C-7206"
SCOPE = "Follows JGJ 476-2019. Regional codes may set other values."


def _formula(v, ctx):
    size, level = v["anchor_diameter"], v["design_class"]
    area, pull = math.pi * size**2 / 4.0, v["service_load"] * 1000.0
    stress, prestress = pull / area, v["prestress"]
    result = {"grout_stress": stress}
    if level == "C":
        if prestress is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: prestressed anchors belong to class A or B.",
                hint="Leave prestress out for class C, or use the stricter check.",
            )
        lost = [n for n in ("bar_count", "bar_diameter", "cover", "grout_strength") if v[n] is None]
        if lost:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the crack width also needs {', '.join(lost)}.",
                hint="cover is the grout outside the bars.",
            )
        bars, d = int(v["bar_count"]), v["bar_diameter"]
        if bars * d**2 >= 0.5 * size**2:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bars fill more than half of the hole.",
                hint="Check the diameters. All are in mm.",
            )
        data = (v["cover"], area, v["grout_strength"], v["steel_modulus"], 1.0)
        width, steel, ratio, share = tension_crack(pull, bars, d, *data)
        use = 100.0 * width / v["crack_limit"]
        result |= {
            "crack_width": width,
            "steel_stress": steel,
            "effective_ratio": 100.0 * ratio,
            "strain_factor": share,
        }
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("cracks_too_wide", f"The cracks are {width:.3g} mm wide, more than {v['crack_limit']:g} mm.")
    else:
        lost = [n for n in ("prestress", "grout_strength")[: 1 if level == "A" else 2] if v[n] is None]
        if lost:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: class {level} also needs {', '.join(lost)}.",
                hint="prestress is the pressure in the grout after all losses, grout_strength its characteristic tensile strength.",
            )
        help_ = v["grout_strength"] if level == "B" else 0.0
        use = 100.0 * stress / (prestress + help_)
        result |= {"net_stress": stress - prestress, "least_prestress": max(stress - help_, 0.0)}
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "may_crack",
                f"The pull gives {stress:.4g} MPa in the grout, more than the {prestress + help_:.4g} MPa that it can take.",
            )
    protection = 1.0 if v["ground"] == "corrosive" and v["use"] == "permanent" else 2.0
    return {"utilization": use, **result, "protection_class": protection, "protection_layers": 3.0 - protection}


register(
    Calculation(
        id=CALC_ID,
        name="Crack control and corrosion class of flotation anchors (JGJ 476)",
        version="1.0.0",
        summary="Tension in the grout or crack width of an anchor against uplift, by the design class of the uplift protection, and its corrosion protection class, to JGJ 476-2019, 7.5.8 and 7.5.9.",
        keywords=(
            "anti-flotation anchor",
            "crack width anchor",
            "grout tension",
            "corrosion protection",
            "prestressed anchor",
            "uplift anchor",
            "抗浮锚杆裂缝",
            "锚杆裂缝控制",
            "锚固体裂缝",
            "锚杆防腐等级",
            "抗浮设计等级",
            "预应力抗浮锚杆",
            "JGJ 476",
        ),
        inputs=(
            Param(
                "design_class",
                "Design class of the uplift protection: A no tension in the grout, B no cracks, C limited cracks (甲, 乙, 丙 in the standard).",
                kind="choice",
                choices=("A", "B", "C"),
            ),
            positive("anchor_diameter", "Diameter of the grout body.", "mm", "D"),
            positive("service_load", "Pull on the anchor, characteristic combination.", "kN", "N_k"),
            positive("prestress", "Class A and B: pressure in the grout after all losses.", "MPa", "σ_pc", False),
            positive(
                "grout_strength",
                "Class B and C: characteristic tensile strength of the grout or mortar.",
                "MPa",
                "f_tk",
                False,
            ),
            Param(
                "bar_count",
                "Class C: number of ribbed bars.",
                unit="1",
                symbol="n",
                whole=True,
                required=False,
                hard_min=1.0,
            ),
            positive("bar_diameter", "Class C: diameter of the bars.", "mm", "d", False),
            positive("cover", "Class C: grout outside the bars.", "mm", "c_s", False),
            positive(
                "steel_modulus",
                "Elastic modulus of the bars.",
                "MPa",
                "E_s",
                default=200000.0,
                default_reason="ribbed bars (GB/T 50010)",
            ),
            Param(
                "crack_limit",
                "Largest allowed crack width.",
                unit="mm",
                symbol="w_lim",
                default=0.2,
                default_reason="JGJ 476, commentary on 7.5.8, for the formula of GB/T 50010",
                hard_min=0.05,
                hard_max=0.4,
            ),
            Param(
                "ground",
                "Ground and ground water: do they attack steel or concrete?",
                kind="choice",
                choices=("corrosive", "harmless"),
                default="corrosive",
                default_reason="the stricter protection",
            ),
            Param(
                "use",
                "Permanent anchor, or only for the time of construction.",
                kind="choice",
                choices=("permanent", "temporary"),
                default="permanent",
                default_reason="the stricter protection",
            ),
        ),
        outputs=(
            Output(
                "utilization", "Tension over what the grout can take, or crack width over its limit.", "percent", "η"
            ),
            Output("grout_stress", "Tension in the grout section from the pull.", "MPa", "σ_ck"),
            Output("net_stress", "Tension that is left after the prestress.", "MPa", "σ_n"),
            Output("least_prestress", "Smallest prestress that meets the class.", "MPa", "σ_min"),
            Output("crack_width", "Largest crack width.", "mm", "w_max"),
            Output("steel_stress", "Stress in the bars.", "MPa", "σ_s"),
            Output("effective_ratio", "Steel ratio in the crack formula.", "percent", "ρ_te"),
            Output("strain_factor", "Factor for the uneven strain of the bars.", "1", "ψ"),
            Output("protection_class", "Corrosion protection: 1 for class I, 2 for class II.", "1", "P_c"),
            Output("protection_layers", "Least number of protection layers around the steel.", "1", "n_p"),
        ),
        formulas=(
            "σ_ck = 4·N_k/(π·D²)",
            "A: σ_ck − σ_pc ≤ 0, η = σ_ck/σ_pc",
            "B: σ_ck − σ_pc ≤ f_tk, η = σ_ck/(σ_pc + f_tk)",
            "C: w_max ≤ w_lim, η = w_max/w_lim",
            "w_max = 2.7·ψ·σ_s/E_s·(1.9·c_s + 0.08·d/ρ_te)",
            "ψ = 1.1 − 0.65·f_tk/(ρ_te·σ_s), within 0.2 and 1",
            "ρ_te = A_s/A ≥ 0.01, σ_s = N_k/A_s",
            "corrosive and permanent: class I, two layers; otherwise class II, one layer",
        ),
        assumptions=(
            "The pull spreads evenly over the grout section. The steel in this section is left out, on the safe side for A and B.",
            "The cover counts with 20 to 65 mm in the crack formula (GB/T 50010, 7.1.2).",
        ),
        limitations=(
            SCOPE,
            "The formulas of 7.5.8 are pictures that the readable copy lacks. They were rebuilt from the text, which names both stresses and their limits, and agree with JGJ 94, 5.8.8.",
            "The crack formula is for ribbed bars. For strands and threaded prestressing bars it gives widths that are too large, as the commentary says.",
            "The limits by environment (Table 7.1.11-2) and the protection details (Table 7.5.9-2, Appendix F) are not included. In corrosive water a smaller crack limit may apply.",
        ),
        sources=(
            jgj476("7.5.8 with commentary, 7.5.9", "Crack control by class, crack limit, and corrosion protection."),
            gb50010("7.1.2", "Crack width of a member in tension."),
        ),
        related=(
            "mechanical/C-7204",
            "mechanical/C-7205",
            "mechanical/C-6805",
            "mechanical/C-1414",
        ),
        formula=_formula,
    )
)
