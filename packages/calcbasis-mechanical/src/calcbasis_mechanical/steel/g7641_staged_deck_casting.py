"""mechanical/G-7641 — steel stress, deck stress and uplift while a bridge deck is cast in stages, after the FHWA superstructure manual 6.5.3.3."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7641"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KSI = 6.894757293168361  # MPa


def _formula(v, ctx):
    bare, total, most, least = 0.0, 0.0, 0.0, 0.0
    composite, tension = 0.0, 0.0
    up, down, smallest = 0.0, 0.0, None
    factor = v["load_factor"]
    for row in v["stages"]:
        bare += row["noncomposite_moment"]
        composite += row["composite_moment"]
        most, least = max(most, bare), min(least, bare)
        tension = min(tension, composite)
        if row["reaction"] >= 0.0:
            up += row["reaction"]
        else:
            down += row["reaction"]
        net = 0.9 * up + down
        smallest = net if smallest is None else min(smallest, net)
    total = bare + composite
    peak = max(most, -least)
    out = {
        "steel_moment": factor * peak,
        "top_flange_stress": factor * peak * 1.0e3 / v["top_modulus"],
        "bottom_flange_stress": factor * peak * 1.0e3 / v["bottom_modulus"],
        "least_reaction": smallest,
        "final_moment": total,
        "greatest_sagging": most,
        "greatest_hogging": least,
        "deck_moment": tension,
    }
    if smallest < 0.0:
        ctx.warn(
            "uplift", "The girder can lift off this support in one of the stages. Change the casts or hold it down."
        )
    if tension < 0.0:
        names = ("deck_distance", "composite_inertia", "modular_ratio", "concrete_strength")
        if any(v[n] is None for n in names):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a later stage pulls on hardened deck. No result is returned.",
                hint="Enter deck_distance, composite_inertia, modular_ratio and concrete_strength.",
            )
        stress = -factor * tension * 1.0e6 * v["deck_distance"] / (v["composite_inertia"] * 1.0e4 * v["modular_ratio"])
        limit = 0.9 * 0.24 * sqrt(v["concrete_strength"] / _KSI) * _KSI
        out |= {"deck_stress": stress, "deck_stress_limit": limit, "deck_ratio": stress / limit}
        if stress > limit:
            ctx.warn(
                "deck_cracking",
                "The hardened deck can crack. Provide 1 % longitudinal reinforcement there or change the casts.",
            )
        if v["deck_width"] is not None and v["deck_thickness"] is not None:
            out["deck_force"] = stress * v["deck_width"] * v["deck_thickness"] / 1000.0
            out["transfer_length"] = v["deck_width"] / 2.0
            if v["stud_resistance"] is not None:
                out["studs_needed"] = out["deck_force"] / v["stud_resistance"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bridge deck cast in stages: girder stress, deck cracking and uplift (AASHTO LRFD)",
        version="1.0.0",
        summary="Adds up the moments and reactions of each deck cast. Gives the largest moment on the bare steel girder, the tension that later casts put in hardened deck, the studs that this force needs, and the least reaction at a support.",
        keywords=(
            "deck placement sequence steel girder bridge",
            "deck casting stages moment bare steel girder",
            "concrete deck tension from later pour cracking",
            "uplift at end support during deck pour",
            "桥面板 分段浇筑 顺序 钢梁应力",
            "混凝土桥面 后浇 拉应力 开裂",
            "浇筑阶段 端支座 上拔",
        ),
        inputs=(
            Param(
                "stages",
                "Stages in order: steel weight, forms, then each cast. Put the moment in the column that fits the state of the section.",
                kind="table",
                symbol="S",
                fields=(
                    Param(
                        "noncomposite_moment",
                        "Moment of this stage while the section is bare steel, sagging positive.",
                        unit="kN*m",
                        symbol="M_n",
                    ),
                    Param(
                        "composite_moment",
                        "Moment of this stage when the deck at the section has hardened, sagging positive.",
                        unit="kN*m",
                        symbol="M_c",
                    ),
                    Param(
                        "reaction",
                        "Reaction of this stage at the support that may lift, upward positive.",
                        unit="kN",
                        symbol="R",
                    ),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "top_modulus",
                "Section modulus of the steel girder at the top flange.",
                unit="cm^3",
                symbol="S_t",
                **_POS,
            ),
            Param(
                "bottom_modulus",
                "Section modulus of the steel girder at the bottom flange.",
                unit="cm^3",
                symbol="S_b",
                **_POS,
            ),
            Param(
                "load_factor",
                "Load factor for the weight of steel, forms and concrete.",
                unit="1",
                symbol="γ",
                default=1.4,
                default_reason="AASHTO LRFD special load combination for loads on the erected steel. Strength I uses 1.25.",
                **_POS,
            ),
            Param(
                "deck_distance",
                "Distance from the composite neutral axis to the top of the deck.",
                unit="mm",
                symbol="y_d",
                required=False,
                **_POS,
            ),
            Param(
                "composite_inertia",
                "Short-term moment of inertia of the composite section, in steel units.",
                unit="cm^4",
                symbol="I_c",
                required=False,
                **_POS,
            ),
            Param("modular_ratio", "Short-term modular ratio.", unit="1", symbol="n", required=False, **_POS),
            Param(
                "concrete_strength",
                "Compressive strength of the deck concrete at the time of the later cast.",
                unit="MPa",
                symbol="f'_c",
                required=False,
                **_POS,
            ),
            Param("deck_width", "Effective width of the deck.", unit="mm", symbol="b_s", required=False, **_POS),
            Param(
                "deck_thickness", "Structural thickness of the deck.", unit="mm", symbol="t_s", required=False, **_POS
            ),
            Param(
                "stud_resistance",
                "Factored shear resistance of one stud.",
                unit="kN",
                symbol="Q_r",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("steel_moment", "Largest factored moment on the bare steel girder.", "kN*m", "M_f"),
            Output("top_flange_stress", "Stress in the top flange from this moment.", "MPa", "f_t"),
            Output("bottom_flange_stress", "Stress in the bottom flange from this moment.", "MPa", "f_b"),
            Output("deck_stress", "Factored tension in the hardened deck.", "MPa", "f_d"),
            Output("deck_stress_limit", "Largest tension without 1 % reinforcement.", "MPa", "f_lim"),
            Output("deck_ratio", "Use of this limit.", "1", "η_d"),
            Output("deck_force", "Tension force in the deck.", "kN", "T_d"),
            Output("transfer_length", "Length over which studs pass this force to the girder.", "mm", "L_t"),
            Output("studs_needed", "Studs needed over this length.", "1", "N_s"),
            Output("least_reaction", "Least reaction in any stage. A negative value is uplift.", "kN", "R_min"),
            Output("final_moment", "Sum of all moments, without load factor.", "kN*m", "M_tot"),
            Output(
                "greatest_sagging",
                "Largest sagging sum on bare steel, without load factor.",
                "kN*m",
                "M_pos",
                intermediate=True,
            ),
            Output(
                "greatest_hogging",
                "Largest hogging sum on bare steel, without load factor.",
                "kN*m",
                "M_neg",
                intermediate=True,
            ),
            Output(
                "deck_moment",
                "Largest hogging sum on the composite section, without load factor.",
                "kN*m",
                "M_d",
                intermediate=True,
            ),
        ),
        formulas=(
            "M_f = γ·max|ΣM_n| over the stages; f_t = M_f/S_t, f_b = M_f/S_b",
            "f_d = γ·|M_d|·y_d/(I_c·n), M_d = min ΣM_c",
            "f_lim = 0.9·0.24·√f'_c (f'_c in ksi)",
            "T_d = f_d·b_s·t_s, L_t = b_s/2, N_s = T_d/Q_r",
            "R_min = min(0.9·ΣR_up − ΣR_down)",
        ),
        assumptions=(
            "The moments come from an analysis of each stage in which hardened deck is composite.",
            "The deck is normal-weight concrete.",
            "The force leaves the deck along a 45-degree line from the end of the cast.",
        ),
        limitations=(
            "One section and one support for each run. Check the largest moment, the end of each earlier cast and every end support.",
            "Lateral bending from overhang brackets and the buckling checks of the girder are separate.",
            "If a support lifts, the stage analysis must be done again without it.",
            "The distance to the top of the deck gives the stress at the surface.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "superstructures",
                "6.5.3.3 (pages 6.319 to 6.334)",
                "The example gives 2,889 kip-ft on bare steel, 24.60 ksi in the bottom flange and 0.384 ksi in the deck.",
            ),
        ),
        related=(
            "mechanical/G-7179",
            "mechanical/G-7189",
        ),
        formula=_formula,
    )
)
