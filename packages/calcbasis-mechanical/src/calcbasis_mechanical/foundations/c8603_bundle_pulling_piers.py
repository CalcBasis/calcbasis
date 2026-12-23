"""mechanical/C-8603 — Bundle pulling load on heat exchanger piers (GB 51006)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import gb51006, not_negative, positive, statics

CALC_ID = "mechanical/C-8603"
SCOPE = "Follows GB 51006-2014. Other countries use other shares of the bundle weight."


def _formula(v, ctx):
    pull = v["pull_factor"] * v["bundle_weight"]
    fixed = v["fixed_share"] * v["equipment_weight"]
    sliding = v["equipment_weight"] - fixed
    couple = pull * v["centre_height"] / v["saddle_distance"]
    arm = v["pier_height"]
    safety = v["load_factor"]
    result = {
        "pulling_load": pull,
        "couple": couple,
        "fixed_load_largest": fixed + couple,
        "fixed_load_smallest": fixed - couple,
        "sliding_load_largest": sliding + couple,
        "sliding_load_smallest": sliding - couple,
        "shear": pull,
        "base_moment": pull * arm,
        "design_shear": safety * pull,
        "design_moment": safety * pull * arm,
    }
    if min(fixed, sliding) < couple * (1.0 - 1e-9):
        ctx.warn(
            "uplift", "One saddle lifts off its pier while the bundle is pulled. Its anchor bolts must hold it down."
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bundle pulling load on heat exchanger piers (GB 51006)",
        version="1.0.0",
        summary="Horizontal load when the tube bundle of a heat exchanger is pulled, and what it does to the two piers and their footings, to GB 51006-2014, 5.5.",
        keywords=(
            "bundle pulling",
            "tube bundle pull",
            "heat exchanger foundation",
            "exchanger pier",
            "maintenance load",
            "saddle support",
            "抽芯荷载",
            "抽芯力",
            "换热器基础",
            "冷换设备",
            "卧式设备基础",
            "鞍座",
            "检修荷载",
            "GB 51006",
        ),
        inputs=(
            positive("bundle_weight", "Weight of the tube bundle.", "kN", "G_bk"),
            Param(
                "pull_factor",
                "Pulling load over the weight of the bundle.",
                unit="1",
                symbol="k_b",
                default=1.0,
                default_reason="the rule of the standard; the commentary knows projects with 0.3 to 0.5 for clean service",
                hard_min=0.1,
                hard_max=3.0,
            ),
            positive(
                "equipment_weight",
                "Weight of the exchanger during maintenance, empty and with its bundle, on both saddles.",
                "kN",
                "G",
            ),
            Param(
                "fixed_share",
                "Share of this weight on the fixed saddle.",
                unit="1",
                symbol="s_f",
                default=0.5,
                default_reason="the centre of gravity lies midway between the saddles",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("saddle_distance", "Distance between the saddles.", "m", "L"),
            not_negative(
                "centre_height", "Height of the axis of the exchanger above the top of the piers.", "m", "h_c"
            ),
            not_negative(
                "pier_height",
                "Height of the top of the pier above the section in question, for example the underside of the footing.",
                "m",
                "H",
            ),
            Param(
                "load_factor",
                "Partial factor of the maintenance load.",
                unit="1",
                symbol="γ_Q",
                default=1.3,
                default_reason="8.2.2 of the standard",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("pulling_load", "Pulling load at the axis of the exchanger, characteristic.", "kN", "F_bk"),
            Output("couple", "Load that moves from one pier to the other.", "kN", "ΔN"),
            Output("fixed_load_largest", "Largest load on the pier with the fixed saddle.", "kN", "N_f1"),
            Output("fixed_load_smallest", "Smallest load on this pier, negative for uplift.", "kN", "N_f2"),
            Output("sliding_load_largest", "Largest load on the pier with the sliding saddle.", "kN", "N_s1"),
            Output("sliding_load_smallest", "Smallest load on this pier, negative for uplift.", "kN", "N_s2"),
            Output("shear", "Horizontal load on the pier with the fixed saddle.", "kN", "V_k"),
            Output("base_moment", "Moment of this load at the section.", "kN*m", "M_k"),
            Output("design_shear", "Horizontal load with the partial factor.", "kN", "V_d"),
            Output("design_moment", "Moment with the partial factor.", "kN*m", "M_d"),
        ),
        formulas=(
            "F_bk = k_b·G_bk",
            "ΔN = F_bk·h_c/L",
            "N_f1 = s_f·G + ΔN, N_f2 = s_f·G − ΔN",
            "N_s1 = (1 − s_f)·G + ΔN, N_s2 = (1 − s_f)·G − ΔN",
            "V_k = F_bk, M_k = F_bk·H",
            "V_d = γ_Q·V_k, M_d = γ_Q·M_k",
        ),
        assumptions=(
            "The load acts along the exchanger at the height of its axis, in either direction.",
            "The fixed saddle takes all of the horizontal load; friction below the sliding saddle is left out, on the safe side for the fixed pier.",
            "The shell stays closed as a beam between the saddles.",
        ),
        limitations=(
            SCOPE,
            "Exchangers with fixed tube sheets have no such load.",
            "For stacked exchangers, or several on one platform, the load of the worst one is enough (5.5.2). For a stack, centre_height goes up to the axis of the one that is pulled.",
            "A bundle puller that braces itself against the shell flange puts less on the foundation.",
            "The pushing load that puts the bundle back acts the other way and has the same size here.",
        ),
        sources=(
            gb51006(
                "5.5.1, 5.5.2, 8.2.2",
                "Pulling load equal to the weight of the bundle, at the axis; partial factor 1.3.",
            ),
            statics,
        ),
        related=(
            "mechanical/V-8320",
            "mechanical/C-8604",
            "mechanical/C-2001",
            "mechanical/V-6010",
        ),
        formula=_formula,
    )
)
