"""mechanical/R-2606 — Immediate and long-term deflection of a beam (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    TEE_WIDTHS,
    beam_section,
    cracked_section,
    uncracked_section,
)
from ._aci import (
    E_STEEL,
    FC,
    SCOPE_CODES,
    WEIGHT,
    aci318,
    check_range,
    modulus,
    rupture,
)

CALC_ID = "mechanical/R-2606"
TIMES = {"3_months": 1.0, "6_months": 1.2, "12_months": 1.4, "5_years": 2.0}
SHAPES = {"beam": 5.0 / 48.0, "cantilever": 1.0 / 4.0}


def _formula(v, ctx):
    f = v["concrete_strength"]
    check_range("aci318_95", f, None, CALC_ID)
    s = beam_section(v, CALC_ID)
    kind = v["concrete_weight"]
    ec = v["concrete_modulus"]
    if ec is None:
        if kind != "normal":
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: lightweight concrete needs concrete_modulus.",
                hint="8.5.1 gives w^1.5·33·√f'c in psi, with the unit weight w in lb/ft³.",
            )
        ec = modulus(f)
    ratio = E_STEEL / ec
    plain = s._replace(steel=0.0, top=0.0)
    middle, gross = uncracked_section(plain, ratio)
    x, cracked = cracked_section(s, ratio)
    cracked = min(cracked, gross)
    fr = rupture(f, kind)
    crack = fr * gross / (s.height - middle)
    dead, live = v["dead_moment"] * 1e6, v["live_moment"] * 1e6
    share = v["sustained_share"]
    span = v["span"] * 1000.0

    def inertia(moment):
        if moment <= crack:
            return gross
        part = (crack / moment) ** 3
        return part * gross + (1.0 - part) * cracked

    factor = SHAPES[v["support"]] if v["shape_factor"] is None else v["shape_factor"]

    def sag(moment):
        return factor * moment * span**2 / (ec * inertia(moment))

    lasting = TIMES[v["long_time"]] / (1.0 + 50.0 * s.top / (s.web * s.depth))
    dead_sag, whole = sag(dead), sag(dead + live)
    live_sag = whole - dead_sag
    later = lasting * sag(dead + share * live)
    result = {
        "dead_deflection": dead_sag,
        "live_deflection": live_sag,
        "added_deflection": later,
        "partition_deflection": later + live_sag,
        "total_deflection": whole + later,
        "effective_inertia": inertia(dead + live),
        "gross_inertia": gross,
        "cracked_inertia": cracked,
        "neutral_axis": x,
        "cracking_moment": crack / 1e6,
        "time_factor": lasting,
    }
    if live_sag > 0.0:
        result["live_ratio"] = span / live_sag
    if later + live_sag > 0.0:
        result["partition_ratio"] = span / (later + live_sag)
    checks = {
        "flat_roof": (live_sag, 180.0),
        "floor": (live_sag, 360.0),
        "with_partitions": (later + live_sag, 480.0),
        "with_tough_partitions": (later + live_sag, 240.0),
    }
    value, part = checks[v["use"]]
    result["allowed_deflection"] = span / part
    result["utilization"] = 100.0 * value * part / span
    if result["utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn("deflection_too_large", f"The deflection is above span/{part:.0f} of Table 9.5(b).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Immediate and long-term deflection of a beam (ACI 318-95)",
        version="1.0.0",
        summary="Deflection of a simply supported beam or cantilever with the effective moment of inertia, for dead and live load and with creep and shrinkage, against the limits of ACI 318-95, 9.5.2.",
        keywords=(
            "deflection",
            "effective moment of inertia",
            "cracking moment",
            "long-term deflection",
            "creep",
            "shrinkage",
            "ACI 318",
            "span over 360",
            "挠度",
            "有效惯性矩",
            "长期挠度",
            "开裂弯矩",
            "美标挠度",
        ),
        inputs=(
            positive("span", "Span of the beam, or length of the cantilever.", "m", "l"),
            not_negative("dead_moment", "Largest moment from the dead load, without load factor.", "kN*m", "M_D"),
            not_negative("live_moment", "Largest moment from the live load, without load factor.", "kN*m", "M_L"),
            Param(
                "sustained_share",
                "Part of the live load that stays for a long time.",
                unit="1",
                symbol="ψ",
                default=0.0,
                default_reason="only the dead load stays",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "support",
                "beam: simply supported. cantilever: held at one end.",
                kind="choice",
                choices=("beam", "cantilever"),
                default="beam",
                default_reason="the most common case",
            ),
            positive(
                "shape_factor",
                "Factor of the deflection for the shape of the moment diagram. Leave it out for an even load: 5/48 for a beam, 1/4 for a cantilever.",
                "1",
                "k",
                False,
            ),
            positive("width", "Width of the web.", "mm", "b_w"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive("effective_depth", "Effective depth.", "mm", "d"),
            positive("steel_area", "Area of the tension bars at the largest moment.", "mm**2", "A_s"),
            *TEE_WIDTHS,
            zero(
                "compression_steel",
                "Area of the bars in compression at the same section.",
                "mm**2",
                "A_s2",
                "no compression steel",
            ),
            positive("compression_cover", "From the compressed edge to the centre of these bars.", "mm", "d_2", False),
            FC,
            WEIGHT,
            positive(
                "concrete_modulus",
                "Modulus of the concrete. Leave it out for normal weight concrete.",
                "MPa",
                "E_c",
                False,
            ),
            Param(
                "long_time",
                "How long the sustained load acts.",
                kind="choice",
                choices=("3_months", "6_months", "12_months", "5_years"),
                default="5_years",
                default_reason="the whole life of the building",
            ),
            Param(
                "use",
                "What the limit is for. flat_roof and floor: nothing brittle attached, live load only. with_partitions: parts attached that large deflections damage. with_tough_partitions: attached parts that are not easily damaged.",
                kind="choice",
                choices=("flat_roof", "floor", "with_partitions", "with_tough_partitions"),
            ),
        ),
        outputs=(
            Output("utilization", "Deflection over the limit for this use.", "percent", "η"),
            Output("allowed_deflection", "Limit of Table 9.5(b).", "mm", "a_max"),
            Output("live_deflection", "Immediate deflection from the live load.", "mm", "a_L"),
            Output("dead_deflection", "Immediate deflection from the dead load.", "mm", "a_D"),
            Output("added_deflection", "Added deflection from creep and shrinkage.", "mm", "a_t"),
            Output(
                "partition_deflection",
                "Deflection after the attachment of partitions: creep, shrinkage and live load.",
                "mm",
                "a_p",
            ),
            Output("total_deflection", "Whole deflection.", "mm", "a"),
            Output("live_ratio", "Span over live load deflection.", "1", "r_L"),
            Output("partition_ratio", "Span over the deflection after attachment.", "1", "r_p"),
            Output("effective_inertia", "Effective moment of inertia with all loads.", "mm**4", "I_e"),
            Output("gross_inertia", "Moment of inertia of the concrete section.", "mm**4", "I_g"),
            Output("cracked_inertia", "Moment of inertia of the cracked section.", "mm**4", "I_cr"),
            Output("neutral_axis", "Depth of the neutral axis of the cracked section.", "mm", "x"),
            Output("cracking_moment", "Moment at the first crack.", "kN*m", "M_cr"),
            Output("time_factor", "Factor for creep and shrinkage.", "1", "λ"),
        ),
        formulas=(
            "I_e = (M_cr/M)³·I_g + [1 − (M_cr/M)³]·I_cr ≤ I_g",
            "M_cr = f_r·I_g/y_t, f_r = 7.5·√f_ck in psi",
            "a(M) = k·M·l²/(E_c·I_e), E_c = 57000·√f_ck in psi",
            "a_D = a(M_D), a_L = a(M_D + M_L) − a_D",
            "a_t = λ·a(M_D + ψ·M_L), λ = ξ/(1 + 50·ρ_2)",
            "ρ_2 = A_s2/(b_w·d), ξ = 1.0, 1.2, 1.4 or 2.0 for 3, 6, 12 months or 5 years",
            "a_p = a_t + a_L, a = a_D + a_L + a_t",
            "a_max = l/180 for flat roofs, l/360 for floors, l/480 or l/240 with partitions",
            "r_L = l/a_L, r_p = l/a_p",
        ),
        assumptions=(
            "The cracked section has linear stresses and no tension in the concrete. Bars count with E_s = 29000000 psi.",
            "The whole creep and shrinkage is counted as coming after the partitions, which is on the safe side.",
            "f_r is multiplied by 0.85 or 0.75 for lightweight concrete.",
        ),
        limitations=(
            SCOPE_CODES,
            "For continuous beams, take the mean of the effective inertia at the middle and at the supports yourself (9.5.2.4).",
            "The deflection of a real beam can differ clearly from the calculated one.",
            "Not for prestressed beams or two-way slabs.",
        ),
        sources=(
            aci318("9.5.2.3", "Effective moment of inertia."),
            aci318("9.5.2.5", "Long-term deflection."),
            aci318("9.5.2.6", "Limits, Table 9.5(b)."),
            aci318("8.5", "Modulus of concrete and steel."),
        ),
        related=(
            "mechanical/R-2601",
            "mechanical/R-3006",
            "mechanical/R-2513",
            "mechanical/R-2704",
        ),
        formula=_formula,
    )
)
