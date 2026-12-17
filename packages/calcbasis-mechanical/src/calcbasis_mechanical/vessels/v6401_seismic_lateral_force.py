"""mechanical/V-6401 — seismic base shear and its vertical distribution (ASCE 7 equivalent lateral force)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6401"

ASCE = Source(
    title="ASCE/SEI 7-16, Minimum Design Loads and Associated Criteria for Buildings and Other Structures, "
    "Section 12.8: equivalent lateral force procedure",
    license_status="method_cited",
    note="V = C_s·W with C_s = S_DS/(R/I_e), not more than S_D1/(T·R/I_e) for T ≤ T_L or S_D1·T_L/(T²·R/I_e) "
    "beyond, and not less than 0.044·S_DS·I_e ≥ 0.01 nor, where S_1 ≥ 0.6 g, 0.5·S_1/(R/I_e); the force at "
    "level x is C_vx·V with C_vx = w_x·h_x^k/Σ w_i·h_i^k, k = 1 up to T = 0.5 s, 2 from 2.5 s, linear between. "
    "The standard was not read. The equations (12.8-1 to 12.8-6, 12.8-11, 12.8-12) were read in a published "
    "worked example (SkyCiv, 'ASCE 7-16 seismic load calculation example', a five-storey frame with "
    "V = 577.159 kips), which is reproduced in the verification cases to six figures. Chapter 15 of the "
    "standard raises the minimum coefficient for nonbuilding structures not similar to buildings, such as "
    "vessels and stacks, and gives their R values; that chapter was not found in a readable public source, so "
    "its minimum is not applied here and a note says so whenever the minimum governs.",
)


def exponent(period: float) -> float:
    return min(2.0, max(1.0, 1.0 + (period - 0.5) / 2.0))


def coefficient(sds: float, sd1: float, s1: float, r: float, ie: float, period: float, tl: float) -> dict:
    basic = sds / (r / ie)
    upper = sd1 / (period * r / ie) if period <= tl else sd1 * tl / (period**2 * r / ie)
    lower = max(0.044 * sds * ie, 0.01)
    if s1 >= 0.6:
        lower = max(lower, 0.5 * s1 / (r / ie))
    return {"basic": basic, "upper": upper, "lower": lower, "design": max(min(basic, upper), lower)}


def _formula(v, ctx):
    period = v["period"]
    c = coefficient(
        v["sds"], v["sd1"], v["s1"], v["response_modification"], v["importance_factor"], period, v["long_period"]
    )
    k = exponent(period)
    rows = v["levels"]
    weight = sum(row["weight"] for row in rows)
    shear = c["design"] * weight
    norm = sum(row["weight"] * row["height"] ** k for row in rows)
    forces = [row["weight"] * row["height"] ** k / norm * shear for row in rows]
    moment = sum(f * row["height"] for f, row in zip(forces, rows, strict=True))
    if len(rows) > 1:
        ctx.warn(
            "level_forces",
            "Lateral force at each level: "
            + "; ".join(
                f"level {i} ({row['height']:g} m): {f:.4g} kN"
                for i, (f, row) in enumerate(zip(forces, rows, strict=True), 1)
            )
            + ".",
        )
    if c["design"] == c["lower"] and c["lower"] > min(c["basic"], c["upper"]):
        ctx.warn(
            "minimum_coefficient_governs",
            f"The minimum coefficient of Section 12.8 governs (C_s = {c['lower']:.4f}). For vessels, stacks and "
            "other nonbuilding structures not similar to buildings, Chapter 15 sets a higher minimum that is not "
            "applied here: check it in the standard.",
        )
    return {
        "base_shear": shear,
        "overturning_moment": moment,
        "response_coefficient": c["design"],
        "seismic_weight": weight,
        "force_height": moment / shear,
        "distribution_exponent": k,
        "coefficient_basic": c["basic"],
        "coefficient_upper": c["upper"],
        "coefficient_lower": c["lower"],
    }


def _accel(name: str, text: str, symbol: str, zero: bool = False) -> Param:
    return Param(name, text, unit="1", symbol=symbol, hard_min=0.0, hard_min_exclusive=not zero, hard_max=10.0)


register(
    Calculation(
        id=CALC_ID,
        name="Seismic base shear by the equivalent lateral force procedure (ASCE 7)",
        version="1.0.0",
        summary=(
            "Seismic response coefficient, base shear, forces at each mass level and base overturning moment of "
            "a vessel or its supporting structure by the ASCE 7-16 equivalent lateral force procedure, from the "
            "design spectral accelerations, R, the importance factor and the fundamental period."
        ),
        keywords=(
            "seismic base shear",
            "equivalent lateral force",
            "ASCE 7 seismic",
            "seismic response coefficient",
            "earthquake load vessel",
            "overturning moment",
            "地震载荷",
            "等效侧力法",
            "底部剪力",
            "地震弯矩",
            "地震力",
        ),
        inputs=(
            _accel("sds", "Design spectral response acceleration at short periods, S_DS, as a fraction of g.", "S_DS"),
            _accel("sd1", "Design spectral response acceleration at 1 s, S_D1, as a fraction of g.", "S_D1"),
            _accel("s1", "Mapped spectral response acceleration at 1 s, S_1, as a fraction of g.", "S_1", zero=True),
            Param(
                "response_modification",
                "Response modification coefficient R of the structure type, from the standard's tables. No default.",
                symbol="R",
                hard_min=1.0,
                hard_max=8.0,
            ),
            Param(
                "importance_factor",
                "Seismic importance factor I_e of the risk category (1.0, 1.25 or 1.5). No default.",
                symbol="I_e",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "period",
                "Fundamental period of the vessel or structure (V-6305 for a vertical vessel).",
                unit="s",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "long_period",
                "Long-period transition period T_L of the site, from the standard's maps.",
                unit="s",
                symbol="T_L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "levels",
                "Mass levels: the effective seismic weight lumped at each level and its height above the base. "
                "One row for a single lumped mass.",
                kind="table",
                fields=(
                    Param(
                        "weight",
                        "Effective seismic weight at the level.",
                        unit="kN",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "height", "Height of the level above the base.", unit="m", hard_min=0.0, hard_min_exclusive=True
                    ),
                ),
                min_rows=1,
                max_rows=40,
            ),
        ),
        outputs=(
            Output("base_shear", "Seismic base shear.", "kN", "V"),
            Output("overturning_moment", "Overturning moment at the base.", "kN*m", "M_0"),
            Output("response_coefficient", "Seismic response coefficient.", "1", "C_s"),
            Output("seismic_weight", "Total effective seismic weight.", "kN", "W"),
            Output("force_height", "Height of the resultant lateral force.", "m", "z_F"),
            Output("distribution_exponent", "Exponent k of the vertical distribution.", "1", "k", intermediate=True),
            Output("coefficient_basic", "S_DS/(R/I_e).", "1", "C_s0", intermediate=True),
            Output("coefficient_upper", "Upper limit from the period.", "1", "C_s,max", intermediate=True),
            Output("coefficient_lower", "Lower limit of Section 12.8.", "1", "C_s,min", intermediate=True),
        ),
        formulas=(
            "C_s = S_DS/(R/I_e) ≤ S_D1/(T·R/I_e) for T ≤ T_L, or S_D1·T_L/(T²·R/I_e) for T > T_L",
            "C_s ≥ max(0.044·S_DS·I_e, 0.01), and ≥ 0.5·S_1/(R/I_e) where S_1 ≥ 0.6",
            "V = C_s·W, W = Σ w_i",
            "F_x = V·w_x·h_x^k/Σ w_i·h_i^k, k = 1 + (T − 0.5)/2 limited to 1…2",
            "M_0 = Σ F_x·h_x",
        ),
        assumptions=(
            "Strength-level earthquake forces; multiply by 0.7 for allowable stress design combinations.",
            "The period comes from analysis of the vessel with its operating contents.",
        ),
        limitations=(
            "The higher minimum coefficient and other rules of Chapter 15 for nonbuilding structures are not "
            "applied; R, I_e and the site accelerations are inputs taken from the standard.",
            "Vertical earthquake effects, sloshing of liquid contents and anchorage design are separate.",
        ),
        sources=(ASCE,),
        related=("mechanical/V-6305", "mechanical/V-6304", "mechanical/V-6101", "mechanical/V-6104"),
        formula=_formula,
    )
)
