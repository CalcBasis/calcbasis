"""mechanical/C-9607 — Piles pressed in below a building while it grows (top-down method, JGJ/T 186)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj186, not_negative, positive

CALC_ID = "mechanical/C-9607"
SCOPE = "Follows JGJ/T 186-2009, 4.3 and Appendix A."


def cap_factor(shape: float) -> float:
    """Factor of the mean settlement of a loaded rectangle, formula A.0.7-4."""
    root = math.sqrt(1.0 + shape * shape)
    return (
        2.0
        / math.pi
        * (math.log(shape + root) + shape * math.log((1.0 + root) / shape) + (1.0 + shape**3 - root**3) / (3.0 * shape))
    )


def _formula(v, ctx):
    before, between_, after = v["load_before"], v["load_open"], v["load_after"]
    length, width, count = v["cap_length"], v["cap_width"], v["pile_count"]
    if width > length:
        length, width = width, length
    area = length * width
    if count != round(count):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: pile_count must be a whole number.", hint="Number of piles below the cap."
        )
    radius = v["pile_diameter"] / 2.0
    net = area - count * math.pi * radius**2
    cap = v["soil_modulus"] * width / ((1.0 - v["poisson_ratio"] ** 2) * cap_factor(length / width))
    piles = count ** (1.0 - v["group_exponent"]) * v["pile_stiffness"]
    reach = 2.5 * v["shear_ratio"] * (1.0 - v["poisson_ratio"]) * v["pile_length"]
    own = math.sqrt(area / (count * math.pi))
    if own <= radius:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the piles fill the whole cap.",
            hint="Check the number and the diameter of the piles.",
        )
    if reach <= own:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the piles are too short and too far apart for this method.",
            hint="The reach of a pile must be larger than its share of the cap.",
        )
    link = 1.0 - math.log(own / radius) / math.log(reach / radius)
    if piles + cap * (1.0 - 2.0 * link) <= 0.0 or piles <= cap * link:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cap is stiffer than the pile group allows in this method.",
            hint="Use more or stiffer piles, or a cap on soil only.",
        )
    soil_share = (1.0 - link) * cap / (piles + cap * (1.0 - 2.0 * link))
    pile_share = 1.0 - soil_share
    done1, done2 = v["consolidation_before"] / 100.0, v["consolidation_open"] / 100.0
    early = before + between_
    moved = pile_share * (1.0 - done2) * early
    total = early + v["cap_weight"] + after
    soil = early + v["cap_weight"] + soil_share * after - moved
    pile = total - soil
    base = v["soil_use"] * v["soil_resistance"] * net
    single = v["pile_use"] * v["pile_resistance"]
    needed = max((total - base) / single, 0.0)
    result = {
        "cap_stiffness": cap,
        "group_stiffness": piles,
        "interaction": link,
        "soil_share": 100.0 * soil_share,
        "soil_load": soil,
        "pile_load": pile,
        "load_per_pile": pile / count,
        "needed_piles": float(math.ceil(needed - 1e-9)),
        "soil_utilization": 100.0 * soil / base,
        "total_utilization": 100.0 * total / (count * single + base),
        "early_utilization": 100.0 * (early + v["cap_weight"]) / (v["soil_resistance"] * net),
    }
    if result["soil_utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn("soil_overloaded", f"The soil carries {result['soil_utilization']:.4g} % of its allowed share.")
    if result["total_utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn("too_few_piles", f"The foundation needs {result['needed_piles']:.0f} piles.")
    if result["early_utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "early_load_too_large",
            "Before the piles are tied to the cap the soil alone carries more than its bearing capacity.",
        )
    first = 1000.0 * before / cap
    now = first * done1
    result |= {"settlement_before": now}
    depth = v["settlement_depth"]
    if depth is not None:
        if depth <= v["pile_length"]:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: settlement_depth must be larger than pile_length.",
                hint="The stiffness of the improved soil needs soil below the pile tips.",
            )
        better = depth / (depth - v["pile_length"]) * cap
        joint = (piles + cap * (1.0 - 2.0 * link)) / (1.0 - cap / piles * link**2)
        heave = (
            1000.0
            * count
            * math.pi
            * radius**2
            * v["pile_length"]
            / area
            * v["volume_factor"]
            * v["work_factor"]
            * v["heave_factor"]
        )
        open_ = cap / better * (1000.0 * early / cap) * (1.0 - done1) * done2
        late = 1000.0 * (
            v["load_after_quasi"] if v["load_after_quasi"] is not None else after
        ) / joint + 1000.0 * early / joint * (1.0 - done2)
        result |= {
            "heave": heave,
            "settlement_open": open_,
            "settlement_after": late,
            "settlement": now - heave + open_ + late,
            "settlement_without_heave": now + open_ + late,
        }
        if v["allowed_settlement"] is not None:
            use = 100.0 * result["settlement_without_heave"] / v["allowed_settlement"]
            result["settlement_utilization"] = use
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn("settles_too_much", f"The settlement is {use:.4g} % of the allowed value.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Piles pressed in below a building while it grows (top-down method, JGJ/T 186)",
        version="1.0.0",
        summary="Load shared by soil and piles, number of piles and settlement of a foundation that first stands on soil and gets its piles through holes in the cap while the building goes up.",
        keywords=(
            "边盖边压桩",
            "房子边盖边压桩",
            "press piles in while the building goes up",
            "top-down piles",
            "composite pile foundation",
            "load sharing",
            "pressed-in pile",
            "jacked pile",
            "cap on soil",
            "settlement",
            "逆作复合桩基",
            "逆作法",
            "锚杆静压桩",
            "封桩",
            "桩土分担",
            "荷载分担比",
            "补桩",
            "JGJ 186",
        ),
        inputs=(
            positive(
                "load_before",
                "Load of the building before the piles are pressed in, characteristic value.",
                "kN",
                "F_1",
            ),
            not_negative(
                "load_open", "Load added while the piles go in, before the holes in the cap are closed.", "kN", "F_2"
            ),
            not_negative("load_after", "Load added after the piles are tied to the cap.", "kN", "F_3"),
            not_negative(
                "load_after_quasi",
                "The same as quasi-permanent value for the settlement. Left out, the characteristic value.",
                "kN",
                "F_3q",
                False,
            ),
            not_negative("cap_weight", "Weight of the cap and the soil on it.", "kN", "G"),
            positive("cap_length", "Length of the cap.", "m", "L_c"),
            positive("cap_width", "Width of the cap.", "m", "B_c"),
            Param("pile_count", "Number of piles.", unit="1", symbol="n", hard_min=1.0, hard_max=2000.0),
            positive("pile_diameter", "Diameter of the pile, or of the circle of the same area.", "m", "d"),
            positive("pile_length", "Length of the pile in the soil.", "m", "l_p"),
            positive("pile_stiffness", "Stiffness of one pile, load over settlement, from a load test.", "kN/m", "k_p"),
            positive("pile_resistance", "Ultimate capacity of one pile, characteristic value.", "kN", "Q_uk"),
            positive(
                "soil_resistance", "Bearing capacity of the soil after depth and width corrections.", "kPa", "f_a"
            ),
            positive("soil_modulus", "Deformation modulus of the soil, mean over the settlement depth.", "kPa", "E_0"),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the soil: 0.25 to 0.35 for clay, 0.2 to 0.25 for sand.",
                unit="1",
                symbol="ν",
                hard_min=0.0,
                hard_max=0.49,
            ),
            Param(
                "group_exponent",
                "Exponent of the pile group: 0.5 for clay, 0.3 to 0.4 for sand.",
                unit="1",
                symbol="ω",
                hard_min=0.0,
                hard_max=1.0,
                default=0.5,
                default_reason="value for clay, gives the softer pile group",
            ),
            Param(
                "shear_ratio",
                "Mean shear modulus along the pile over the one at its tip.",
                unit="1",
                symbol="ρ",
                hard_min=0.05,
                hard_max=1.0,
                default=1.0,
                default_reason="value for even soil",
            ),
            Param(
                "consolidation_before",
                "Consolidation under the first load when the piles go in.",
                unit="percent",
                symbol="U_t1",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "consolidation_open",
                "Consolidation under the loads so far when the holes are closed.",
                unit="percent",
                symbol="U_t2",
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "soil_use",
                "Share of the bearing capacity of the soil in use.",
                unit="1",
                symbol="ξ",
                hard_min=0.1,
                hard_max=1.0,
                default=0.5,
                default_reason="value of 4.3.6",
            ),
            Param(
                "pile_use",
                "Share of the ultimate capacity of the pile in use. 0.8 for eccentric load.",
                unit="1",
                symbol="ζ",
                hard_min=0.1,
                hard_max=0.9,
                default=0.8,
                default_reason="lower value of 4.3.6",
            ),
            positive(
                "settlement_depth",
                "Settlement depth of the cap on soil. Needed for the full settlement.",
                "m",
                "z_n",
                False,
            ),
            Param(
                "volume_factor",
                "Factor of the volume change, 0.7 to 0.95.",
                unit="1",
                symbol="K_1",
                hard_min=0.0,
                hard_max=1.0,
                default=0.7,
                default_reason="lower value of A.0.3, gives less heave",
            ),
            Param(
                "work_factor",
                "Factor of the way of work, 0.55 to 0.8.",
                unit="1",
                symbol="K_2",
                hard_min=0.0,
                hard_max=1.0,
                default=0.55,
                default_reason="lower value of A.0.3, gives less heave",
            ),
            Param(
                "heave_factor",
                "Factor of the vertical part, 0.33 to 0.4.",
                unit="1",
                symbol="K_v",
                hard_min=0.0,
                hard_max=1.0,
                default=0.33,
                default_reason="lower value of A.0.3, gives less heave",
            ),
            positive("allowed_settlement", "Allowed settlement.", "mm", "s_lim", False),
        ),
        outputs=(
            Output("cap_stiffness", "Stiffness of the cap on the soil.", "kN/m", "K_r"),
            Output("group_stiffness", "Stiffness of the pile group.", "kN/m", "K_p"),
            Output("interaction", "Influence of the piles on the cap.", "1", "α_rp"),
            Output("soil_share", "Share of the soil in the load after closing.", "percent", "λ_s"),
            Output("soil_load", "Load on the soil at the end.", "kN", "P_s"),
            Output("pile_load", "Load on all piles at the end.", "kN", "P_p"),
            Output("load_per_pile", "Mean load of a pile.", "kN", "P_1"),
            Output("needed_piles", "Least number of piles.", "1", "n_min"),
            Output("soil_utilization", "Load on the soil over its allowed share.", "percent", "η_s"),
            Output("total_utilization", "Whole load over the capacity of piles and soil.", "percent", "η_t"),
            Output(
                "early_utilization",
                "Load on the soil before the holes are closed over its bearing capacity.",
                "percent",
                "η_e",
            ),
            Output("settlement_before", "Settlement before the piles go in.", "mm", "s_1"),
            Output("heave", "Heave from the piles.", "mm", "s_2"),
            Output("settlement_open", "Settlement until the holes are closed.", "mm", "s_3"),
            Output("settlement_after", "Settlement after that.", "mm", "s_4"),
            Output("settlement", "Final settlement with the heave.", "mm", "s"),
            Output("settlement_without_heave", "Final settlement without the heave.", "mm", "s_0"),
            Output("settlement_utilization", "Settlement without heave over the allowed one.", "percent", "η_d"),
        ),
        formulas=(
            "λ_s = (1 − α_rp)·K_r/(K_p + K_r·(1 − 2·α_rp))",
            "P_s = F_1 + F_2 + G + λ_s·F_3 − (1 − λ_s)·(1 − U_t2)·(F_1 + F_2)",
            "n_min = (F_k − ξ·f_a·A_c)/(ζ·Q_uk)",
            "K_r = E_0·B_c/((1 − ν²)·p_m)",
            "K_p = n^(1 − ω)·k_p",
            "α_rp = 1 − ln(r_r/r_p)/ln(r_m/r_p)",
            "s = s_1 − s_2 + s_3 + s_4",
        ),
        assumptions=(
            "The soil alone carries the load until the holes in the cap are closed.",
            "r_r is the radius of the share of the cap for one pile and r_m = 2.5·ρ·(1 − ν)·l_p the reach of a pile.",
            "The check of the settlement leaves out the heave, on the safe side.",
        ),
        limitations=(
            SCOPE,
            "The stiffness of one pile is your input. The formula of the standard for it is not in this calculation.",
            "The load of a single pile with moments follows the usual rule for pile caps (C-6002). The printed formula 4.3.8 has a square too many.",
            "The formula for the stiffness of the cap is used as printed, with the width of the cap. The theory behind it has the length there. For a long cap the printed form gives a softer cap by the ratio of the sides, so the soil gets less load and the settlement is larger.",
            "The check against the bearing capacity before closing is our own addition. The cap needs its own strength check at all stages.",
        ),
        sources=(
            jgj186("4.3", "Loads on soil and piles, number of piles."),
            jgj186("Appendix A", "Settlement in the four stages and the stiffness of cap and piles."),
        ),
        related=(
            "mechanical/C-6111",
            "mechanical/C-6112",
            "mechanical/C-9606",
            "mechanical/C-3001",
        ),
        formula=_formula,
    )
)
