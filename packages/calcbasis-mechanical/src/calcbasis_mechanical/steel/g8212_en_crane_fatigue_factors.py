"""mechanical/G-8212 — fatigue damage equivalent factors for crane runways, EN 1991-3 2.12 and EN 1993-6 9."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8212"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# Table 2.12, classes S0 to S9.
LAMBDA_NORMAL = (0.198, 0.250, 0.315, 0.397, 0.500, 0.630, 0.794, 1.00, 1.260, 1.587)
LAMBDA_SHEAR = (0.379, 0.436, 0.500, 0.575, 0.660, 0.758, 0.871, 1.00, 1.149, 1.320)
# Table 2.11 upper limits of the classes of total number of cycles U0 to U9 and of load spectrum Q0 to Q5.
CYCLE_LIMITS = (1.6e4, 3.15e4, 6.3e4, 1.25e5, 2.5e5, 5.0e5, 1.0e6, 2.0e6, 4.0e6, 8.0e6)
SPECTRUM_LIMITS = (0.0313, 0.0625, 0.125, 0.25, 0.5, 1.0)
CLASSES = tuple(f"S{i}" for i in range(10))
N_REF = 2.0e6

EN_1991 = Source(
    title="EN 1991-3:2006, Eurocode 1, Actions on structures, Part 3: Actions induced by cranes and machinery",
    publisher="CEN",
    license_status="method_cited",
    section="2.12.1, Tables 2.11 and 2.12, (2.16) to (2.19)",
    note="Fatigue damage equivalent wheel load Q_e = φ_fat·λ_i·Q_max,i (2.16), related to N = 2×10⁶ cycles. "
    "Table 2.11 classifies the crane by load spectrum class Q0 to Q5 (k_Q) and class of total number of working "
    "cycles U0 to U9 (C) into S0 to S9; in every cell the class index equals U + Q − 5, and not less than 0. "
    "Table 2.12 gives λ for normal stresses (S-N slope m = 3) and shear stresses (m = 5). λ_1 = (k_Q)^(1/m) and "
    "λ_2 = (C/N)^(1/m) by (2.17) and (2.18). φ_fat,1 = (1 + φ_1)/2, φ_fat,2 = (1 + φ_2)/2 (2.19). Method cited; "
    "Table 2.12 values reproduced as numbers. Checked against a public copy of EN 1991-3:2006 (PDF pages 35 to "
    "36) on 2026-12-20.",
)
EN_1993_6 = Source(
    title="EN 1993-6:2007, Eurocode 3, Design of steel structures, Part 6: Crane supporting structures, 9.2 to 9.4",
    publisher="CEN",
    license_status="method_cited",
    section="9.2, 9.3.2 (9.1) and (9.2), 9.4.2 (9.3) to (9.5) and NOTE to (5)",
    note="Δσ_E2 = |σ_p,max − σ_p,min| and Δτ_E2 = |τ_p,max − τ_p,min| under Q_e. Damage "
    "D = [γ_Ff·Δσ_E2/(Δσ_c/γ_Mf)]³ + [γ_Ff·Δτ_E2/(Δτ_c/γ_Mf)]⁵, and for several cranes ΣD_i + D_dup ≤ 1. "
    "Recommended γ_Ff = 1.0. Recommended λ_dup: Table 2.12 value two classes below the lower crane class for two "
    "cranes, three classes below the lowest for three or more. Method cited; text not reproduced. Checked against "
    "a public copy of EN 1993-6:2007 (PDF pages 36 to 38) on 2026-12-20.",
)


def _class_index(value, limits, name, hint):
    for i, limit in enumerate(limits):
        if value <= limit:
            return i
    raise CalcError("invalid_value", f"The {name} is above the last class of Table 2.11.", hint=hint)


def _formula(v, ctx):
    out = {}
    kq, cycles = v["spectrum_factor"], v["working_cycles"]
    if v["crane_class"] is not None:
        s = CLASSES.index(v["crane_class"])
    else:
        if kq is None or cycles is None:
            raise CalcError(
                "missing_input",
                "Enter the crane class S, or both k_Q and the total number of working cycles C.",
                hint="Give crane_class, or spectrum_factor and working_cycles.",
            )
        q = _class_index(kq, SPECTRUM_LIMITS, "load spectrum factor", "k_Q must not exceed 1.0.")
        u = _class_index(cycles, CYCLE_LIMITS, "number of cycles", "C must not exceed 8×10⁶ in Table 2.11.")
        out["spectrum_class"] = float(q)
        out["cycle_class"] = float(u)
        s = max(0, u + q - 5)
    out["crane_class_index"] = float(s)
    out["lambda_normal"] = LAMBDA_NORMAL[s]
    out["lambda_shear"] = LAMBDA_SHEAR[s]
    if kq is not None and cycles is not None:
        out["lambda_direct_normal"] = (kq * cycles / N_REF) ** (1.0 / 3.0)
        out["lambda_direct_shear"] = (kq * cycles / N_REF) ** (1.0 / 5.0)
    phi_fat = (1.0 + v["dynamic_factor"]) / 2.0
    out["phi_fat"] = phi_fat
    qmax = v["max_wheel_load"]
    out["equivalent_load_normal"] = phi_fat * LAMBDA_NORMAL[s] * qmax
    out["equivalent_load_shear"] = phi_fat * LAMBDA_SHEAR[s] * qmax
    if v["cranes_together"] is not None:
        drop = 2 if v["cranes_together"] < 3 else 3
        sd = s - drop
        if sd < 0:
            ctx.warn("dup_below_s0", "The λ_dup class is below S0; the S0 value is used, which is conservative.")
            sd = 0
        out["lambda_dup_normal"] = LAMBDA_NORMAL[sd]
        out["lambda_dup_shear"] = LAMBDA_SHEAR[sd]
    d = 0.0
    used = False
    gf, gm = v["gamma_ff"], v["gamma_mf"]
    for rng, cat, m, key in (
        (v["stress_range"], v["detail_category"], 3, "normal"),
        (v["shear_stress_range"], v["shear_detail_category"], 5, "shear"),
    ):
        if (rng is None) != (cat is None):
            raise CalcError(
                "missing_input",
                f"The {key} stress damage needs both the stress range and the detail category.",
                hint="Enter the range and its detail category together, or neither.",
            )
        if rng is not None:
            if gm is None:
                raise CalcError(
                    "missing_input",
                    "The damage check needs the partial factor γ_Mf.",
                    hint="Enter gamma_mf (EN 1993-1-9 Table 3.1 is recommended).",
                )
            d += (gf * rng / (cat / gm)) ** m
            used = True
    if used:
        out["damage"] = d
        if d > 1.0:
            ctx.warn("damage_exceeded", "The damage exceeds 1.0.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue damage equivalent factors for crane runways (EN 1991-3, EN 1993-6)",
        version="1.0.0",
        summary=(
            "Classifies a crane from its load spectrum factor and number of working cycles, returns the "
            "damage equivalent factors λ for normal and shear stresses, the dynamic factor φ_fat and the "
            "equivalent wheel loads Q_e, the λ_dup for cranes acting together, and the fatigue damage from "
            "stress ranges under Q_e, per EN 1991-3 2.12 and EN 1993-6 chapter 9."
        ),
        keywords=(
            "EN 1991-3 2.12 damage equivalent factor lambda crane",
            "crane classification S0 S9 Table 2.11 2.12",
            "fatigue equivalent wheel load Qe phi fat lambda Qmax",
            "EN 1993-6 9.4 crane runway fatigue damage lambda dup",
            "欧标 吊车梁 疲劳 损伤等效系数 λ",
            "吊车 疲劳等效轮压 Qe",
            "吊车分级 S0 至 S9 欧标",
        ),
        inputs=(
            Param("max_wheel_load", "Maximum characteristic wheel load Q_max,i.", unit="kN", symbol="Q_{max}", **_POS),
            Param(
                "dynamic_factor",
                "Dynamic factor φ_1 or φ_2 of EN 1991-3 for the effect considered.",
                unit="1",
                symbol="φ",
                hard_min=1.0,
            ),
            Param(
                "crane_class",
                "Crane class S0 to S9, if specified; otherwise it is found from k_Q and C.",
                kind="choice",
                choices=CLASSES,
                required=False,
            ),
            Param(
                "spectrum_factor",
                "Load spectrum factor k_Q for all tasks of the crane.",
                unit="1",
                symbol="k_Q",
                required=False,
                **_POS,
            ),
            Param(
                "working_cycles",
                "Total number C of working cycles in the design life (use stress cycles if more, 9.3.2(3)).",
                unit="1",
                symbol="C",
                required=False,
                **_POS,
            ),
            Param(
                "cranes_together",
                "Number of cranes occasionally acting together (the class entered is the lowest of them).",
                unit="1",
                required=False,
                hard_min=2.0,
            ),
            Param("stress_range", "Direct stress range Δσ_E2 under Q_e.", unit="MPa", required=False, hard_min=0.0),
            Param("detail_category", "Detail category Δσ_c.", unit="MPa", required=False, **_POS),
            Param(
                "shear_stress_range",
                "Shear stress range Δτ_E2 under Q_e.",
                unit="MPa",
                required=False,
                hard_min=0.0,
            ),
            Param("shear_detail_category", "Detail category Δτ_c.", unit="MPa", required=False, **_POS),
            Param(
                "gamma_ff",
                "Partial factor for fatigue loads γ_Ff.",
                unit="1",
                default=1.0,
                default_reason="Recommended value of EN 1993-6 9.2(1).",
                **_POS,
            ),
            Param("gamma_mf", "Partial factor for fatigue strength γ_Mf.", unit="1", required=False, **_POS),
        ),
        outputs=(
            Output("spectrum_class", "Load spectrum class Q0 to Q5 (index).", "1"),
            Output("cycle_class", "Class of total number of cycles U0 to U9 (index).", "1"),
            Output("crane_class_index", "Crane class S0 to S9 (index).", "1", "S"),
            Output("lambda_normal", "λ for normal stresses (Table 2.12).", "1", "λ_σ"),
            Output("lambda_shear", "λ for shear stresses (Table 2.12).", "1", "λ_τ"),
            Output("lambda_direct_normal", "(k_Q·C/N)^(1/3) from (2.17) and (2.18).", "1"),
            Output("lambda_direct_shear", "(k_Q·C/N)^(1/5) from (2.17) and (2.18).", "1"),
            Output("phi_fat", "Damage equivalent dynamic factor φ_fat.", "1", "φ_fat"),
            Output("equivalent_load_normal", "Q_e for normal stresses.", "kN", "Q_e,σ"),
            Output("equivalent_load_shear", "Q_e for shear stresses.", "kN", "Q_e,τ"),
            Output("lambda_dup_normal", "λ_dup for normal stresses.", "1", "λ_dup,σ"),
            Output("lambda_dup_shear", "λ_dup for shear stresses.", "1", "λ_dup,τ"),
            Output("damage", "Fatigue damage D by (9.4).", "1", "D"),
        ),
        formulas=(
            "S = max(0, U + Q − 5)   (Table 2.11)",
            "Q_e = φ_fat·λ_i·Q_max,i   (2.16); φ_fat = (1 + φ)/2   (2.19)",
            "λ_1·λ_2 = (k_Q)^(1/m)·(C/N)^(1/m), N = 2×10⁶, m = 3 or 5",
            "λ_dup: λ two classes below the lower class (2 cranes), three below (3 or more)",
            "D = [γ_Ff·Δσ_E2/(Δσ_c/γ_Mf)]³ + [γ_Ff·Δτ_E2/(Δτ_c/γ_Mf)]⁵ ≤ 1   (9.4)",
        ),
        assumptions=(
            "Normal service conditions; the simplified fatigue load model of EN 1991-3 2.12.1(4) applies.",
            "The table λ values assume a Gaussian spectrum, Miner's rule and slopes m = 3 and m = 5.",
        ),
        limitations=(
            "Stress ranges under Q_e come from the user's analysis; detail categories from EN 1993-1-9 Tables 8.1 to 8.10.",
            "National Annex values of λ_dup, γ_Ff and γ_Mf may differ from the recommendations.",
            "GB 50017 crane girder fatigue is mechanical/G-8211.",
        ),
        sources=(EN_1991, EN_1993_6),
        related=("mechanical/G-8211", "mechanical/G-8302", "mechanical/G-8208"),
        formula=_formula,
    )
)
