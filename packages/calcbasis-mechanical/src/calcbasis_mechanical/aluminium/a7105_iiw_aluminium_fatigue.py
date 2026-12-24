"""mechanical/A-7105 — fatigue check of welded aluminium joints (IIW recommendations 2008)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1999 import EPS, bad, choice, need, passes, positive
from ._iiw import IIW_NOTE, SN, iiw

CALC_ID = "mechanical/A-7105"
PARENT = {"5000_6000": 71.0, "7000": 80.0}
NOTCH_FAT, NOTCH_KNEE, SHEAR_KNEE = 71.0, 1.0e7, 1.0e8
CONSTANT_SLOPE = 22.0
DAMAGE = {"constant": 1.0, "variable": 0.5, "variable_mean": 0.2}  # table 4.3-1 and its note
THICKNESS = {"attachment_as_welded": 0.3, "attachment_toe_ground": 0.2, "butt_as_welded": 0.2, "other": 0.1}
REFERENCE_THICKNESS = 25.0
LIMIT = {"nominal": 1.5, "base_metal": 1.5, "hot_spot": 2.0}  # share of the proof strength
LOW_CYCLES = 1.0e4


def mean_stress_factor(ratio, residual):
    """f(R) of 3.5.1."""
    top, shift, end = {"low": (1.6, 1.2, 0.5), "medium": (1.3, 0.9, -0.25), "high": (1.0, 1.0, -1.0)}[residual]
    if ratio is None or residual == "high" or ratio > end:
        return 1.0
    return top if ratio < -1.0 else shift - 0.4 * ratio


def _side(blocks, curves, factor, limit):
    """Damage sum, equivalent range and resistance of one kind of stress."""

    def strength(cycles):
        return min(curve.strength(cycles) for curve in curves)

    total = sum(b["cycles"] for b in blocks)
    damage = sum(b["cycles"] / min(curve.life(factor * b["stress_range"]) for curve in curves) for b in blocks)
    return damage, strength(total * limit / damage), strength(total), total


def _formula(v, ctx):
    method, loading, gamma = v["method"], v["loading"], v["gamma_m"]
    blocks, shear = v["spectrum"], v["shear_spectrum"]
    if loading == "constant" and (len(blocks) > 1 or (shear and len(shear) > 1)):
        raise bad("A constant load has one stress range.", "Give one row, or choose a variable loading.")
    limit = DAMAGE[loading]

    def beyond(slope):
        return CONSTANT_SLOPE if loading == "constant" else 2.0 * slope - 1.0

    fat = v["fat_class"] if method != "notch" or v["fat_class"] is not None else NOTCH_FAT
    if fat is None:
        need(v, "fat_class", f"Method {method}", "Take fat_class from A-7104.")
    enhance = mean_stress_factor(v["stress_ratio"], v["residual_stress"])
    thin = 1.0
    if v["thickness"] is not None and method != "notch":
        effective = max(v["thickness"], 0.5 * (v["toe_distance"] or 0.0))
        if effective > REFERENCE_THICKNESS:
            kind = need(v, "joint_kind", "A thickness above 25 mm")
            thin = (REFERENCE_THICKNESS / effective) ** THICKNESS[kind]
    design = fat * enhance * thin / gamma
    slope = 5.0 if method == "base_metal" else 3.0
    curves = [SN(design, slope, NOTCH_KNEE, beyond(slope))]
    if method in ("nominal", "hot_spot"):
        curves.append(SN(PARENT[v["alloy"]] / gamma, 5.0, NOTCH_KNEE, beyond(5.0)))
    damage, equal, strength, total = _side(blocks, curves, v["gamma_f"], limit)
    out = {
        "design_class": design,
        "damage": damage,
        "damage_limit": limit,
        "equivalent_range": equal,
        "resistance": strength,
        "ratio_factor": enhance,
        "thickness_factor": thin,
        "life_factor": limit / damage,
    }
    use = damage / limit
    largest = v["gamma_f"] * max(b["stress_range"] for b in blocks)
    proof = v["proof_strength"]
    if proof is not None and method in LIMIT and largest > LIMIT[method] * proof * (1.0 + EPS):
        ctx.warn("beyond_elastic", "The stress range is above the elastic range that the curves are meant for.")
    if shear:
        curve = [SN(need(v, "shear_class", "A shear stress") / gamma, 5.0, SHEAR_KNEE, beyond(5.0))]
        shear_damage, shear_equal, shear_strength, _ = _side(shear, curve, v["gamma_f"], limit)
        share = (equal / strength) ** 2 + (shear_equal / shear_strength) ** 2
        out |= {
            "shear_damage": shear_damage,
            "shear_equivalent": shear_equal,
            "shear_resistance": shear_strength,
            "interaction": share,
        }
        use = max(use, shear_damage / limit, share)
        if proof is not None:
            peak = v["gamma_f"] * max(b["stress_range"] for b in shear)
            if peak > 1.5 / 3.0**0.5 * proof * (1.0 + EPS):
                ctx.warn("beyond_elastic", "The shear stress range is above the elastic range of the curves.")
    out["utilization"] = use
    if total < LOW_CYCLES:
        ctx.warn("low_cycles", "Below 10 000 cycles the curves are not proven.")
    if method == "notch":
        ctx.warn("check_metal", "Check the metal beside the weld as well, with the hot spot stress and base_metal.")
    if enhance > 1.0 and method != "base_metal":
        ctx.warn("residual_stress", "A gain from the stress ratio needs proof that residual stress is low.")
    passes(ctx, use, "The joint")
    return out


def _blocks(name, description, symbol, **extra):
    return Param(
        name,
        description,
        kind="table",
        fields=(
            positive("stress_range", "Stress range from the characteristic loads.", "MPa", symbol, soft_max=300.0),
            positive("cycles", "Number of cycles.", "1", "n_i", hard_max=1.0e12),
        ),
        min_rows=1,
        max_rows=100,
        **extra,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue check of welded aluminium joints (IIW)",
        version="1.0.0",
        summary=(
            "Damage and utilization of a welded aluminium joint by the IIW rules, with nominal, hot spot or notch stress, "
            "constant or varying loads, stress ratio, plate thickness and shear."
        ),
        keywords=(
            "aluminium weld fatigue check IIW",
            "effective notch stress FAT 71 aluminium",
            "aluminum welded joint Miner sum 0.5",
            "aluminium weld normal and shear stress fatigue",
            "铝合金 焊接接头 疲劳校核 IIW",
            "铝合金 缺口应力法 FAT 71",
            "铝焊缝 变幅 疲劳 累积损伤",
        ),
        inputs=(
            choice(
                "method",
                "Kind of stress: nominal, hot_spot (structural stress at the toe), notch (peak stress with a radius of "
                "1 mm) or base_metal (no weld).",
                "nominal",
                "hot_spot",
                "notch",
                "base_metal",
            ),
            _blocks("spectrum", "Normal stress ranges with their cycles over the whole life.", "Δσ_i"),
            choice(
                "loading",
                "constant (one stress range), variable, or variable_mean (the mean stress also varies strongly).",
                "constant",
                "variable",
                "variable_mean",
            ),
            positive(
                "fat_class",
                "Fatigue class at 2 million cycles, from A-7104. For notch stress 71 MPa if left out.",
                "MPa",
                "FAT",
                required=False,
                soft_min=12.0,
                soft_max=80.0,
            ),
            choice(
                "alloy",
                "Alloy series. The curve of the metal without weld is an upper limit for nominal and hot spot stress.",
                *PARENT,
                default="5000_6000",
                default_reason="The lower curve.",
            ),
            positive(
                "gamma_m",
                "Partial factor for the fatigue strength.",
                "1",
                "γ_M",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=2.0,
            ),
            positive(
                "gamma_f",
                "Partial factor for the fatigue load.",
                "1",
                "γ_F",
                hard_max=2.0,
                default=1.0,
                default_reason="Stress ranges are then design values.",
            ),
            Param(
                "stress_ratio",
                "Smallest over largest stress, with residual stress. Without it there is no gain.",
                unit="1",
                symbol="R",
                required=False,
                hard_max=1.0,
            ),
            choice(
                "residual_stress",
                "high (usual for welds), medium (small thin parts with short welds) or low (no weld, or stress relieved).",
                "high",
                "medium",
                "low",
                default="high",
                default_reason="The normal case for welded parts.",
            ),
            positive("thickness", "Thickness of the plate.", "mm", "t", required=False),
            positive("toe_distance", "Distance between the two toes, over the attachment.", "mm", "L", required=False),
            choice(
                "joint_kind",
                "For plates above 25 mm: attachment_as_welded (also cruciform joints), attachment_toe_ground, "
                "butt_as_welded, or other (ground flush, along the stress, plate edge, no weld).",
                *THICKNESS,
                required=False,
            ),
            _blocks("shear_spectrum", "Shear stress ranges with their cycles, if any.", "Δτ_i", required=False),
            positive("shear_class", "Fatigue class for shear, from A-7104.", "MPa", "FAT_τ", required=False),
            positive(
                "proof_strength",
                "0.2 % proof strength, to compare with the stress range.",
                "MPa",
                "f_o",
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Largest of the damage ratios and the interaction.", "1", "U"),
            Output("damage", "Damage sum of the normal stress.", "1", "D_σ"),
            Output("damage_limit", "Damage sum that is allowed.", "1", "D"),
            Output("life_factor", "How many times the joint lasts the given loads (normal stress).", "1", "k_L"),
            Output("equivalent_range", "Constant stress range with the same effect.", "MPa", "Δσ_eq"),
            Output("resistance", "Stress range that the joint stands for all cycles.", "MPa", "Δσ_R"),
            Output("shear_damage", "Damage sum of the shear stress.", "1", "D_τ"),
            Output("shear_equivalent", "Constant shear stress range with the same effect.", "MPa", "Δτ_eq"),
            Output("shear_resistance", "Shear stress range that the joint stands.", "MPa", "Δτ_R"),
            Output("interaction", "Sum of the squares for normal and shear stress.", "1", "I"),
            Output("design_class", "Fatigue class with all factors.", "MPa", "FAT_d"),
            Output("ratio_factor", "Factor for the stress ratio.", "1", "f_R", intermediate=True),
            Output("thickness_factor", "Factor for the thickness.", "1", "f_t", intermediate=True),
        ),
        formulas=(
            "FAT_d = FAT·f_R·f_t/γ_M",
            "f_R = 1.2 − 0.4·R for −1 ≤ R ≤ 0.5 (low), 0.9 − 0.4·R for −1 ≤ R ≤ −0.25 (medium), 1 (high)",
            "f_t = (25/max(t, L/2))^n ≤ 1, n = 0.3, 0.2, 0.2 or 0.1",
            "N_i = 2·10⁶·(FAT_d/Δσ_i)^m_1 above the knee, N_L·(Δσ_L/Δσ_i)^m_2 below",
            "m_1 = 3 (welds), 5 (metal, shear); N_L = 10⁷, for shear 10⁸; m_2 = 22 (constant), 2·m_1 − 1 (variable)",
            "D_σ = Σ n_i/N_i ≤ D, D = 1, 0.5 or 0.2",
            "Δσ_eq = Δσ_R(D/D_σ·Σ n_i), Δσ_R = Δσ_R(Σ n_i)",
            "I = (Δσ_eq/Δσ_R)² + (Δτ_eq/Δτ_R)² ≤ 1",
            "U = max(D_σ/D, D_τ/D, I)",
        ),
        assumptions=(
            "Below R = −1 the factor f_R stays 1.6 (low) or 1.3 (medium).",
            "The curve of the metal without weld limits the strength at high stress. It gets no gain from R; that is our "
            "choice, on the safe side.",
            "The equivalent range is read from the same curve. Above the knee, or below it, that is the formula of the "
            "document.",
            "The interaction limit of 1 is the one for aluminium, which the document calls semi-ductile.",
        ),
        limitations=(
            IIW_NOTE,
            "If normal and shear stress rise and fall together, the largest principal stress with a spectrum is an "
            "alternative.",
            "Metal temperature up to 70 °C, no corrosion.",
            "Offsets beyond those in the class raise the stress: include them first.",
            "Notch stress needs plates of at least 5 mm. For mild notches see W-34.",
            "Eurocode 9 has other curves: see A-7006 and A-7008.",
        ),
        sources=(iiw("3.2 to 3.5, 4.2 and 4.3; equations (3.3) to (3.6) and (4.2) to (4.6)", "Rules for aluminium."),),
        related=("mechanical/A-7104", "mechanical/A-7010", "mechanical/A-7008", "mechanical/W-34"),
        formula=_formula,
    )
)
