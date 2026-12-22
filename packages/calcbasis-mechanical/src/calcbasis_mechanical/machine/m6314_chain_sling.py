"""mechanical/M-6314 — short link lifting chain and chain slings (IS 8324)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import GRAVITY, positive
from ._strength import optional

CALC_ID = "mechanical/M-6314"
IS_8324 = Source(
    title="IS 8324:1988, Code of practice for safe use and maintenance of non-calibrated round steel link lifting chains and chain slings "
    "(first revision)",
    publisher="Bureau of Indian Standards, 1988",
    license_status="cite_only",
    section="3.2, 3.3 and 6.3, tables 1 to 3",
    url="https://law.resource.org/pub/in/bis/S08/is.8324.1988.pdf",
    note="Mean stresses of the grades, factors of the uniform load method, trigonometric method, reduction for heat and acid, and the wear "
    "limit. EN 818 was not read; it uses the same grades but other rules for heat.",
)
STRESS = {"M4": 100.0, "S6": 157.5, "T8": 200.0}
# share of the working load limit up to 200, 300, 350, 400 and 475 °C
HEAT = {"M4": (1.0, 1.0, 0.85, 0.75, 0.5), "S6": (1.0, 0.9, 0.75, 0.75, 0.0), "T8": (1.0, 0.9, 0.75, 0.75, 0.0)}
STEPS = (200.0, 300.0, 350.0, 400.0, 475.0)


def _legs(calc_id: str, legs: str, method: str, angle: float) -> float:
    if legs == "1":
        return 1.0
    if angle > 60.0 * (1.0 + 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: the sling legs lean {angle:g}° from the vertical, more than the allowed 60°.",
            hint="Use longer legs or a spreader beam, so that the angle to the vertical is at most 60°.",
        )
    many = legs != "2"
    if method == "uniform_load":
        steep = angle <= 45.0 * (1.0 + 1e-12)
        return (2.1 if steep else 1.5) if many else (1.4 if steep else 1.0)
    return (3.0 if many else 2.0) * math.cos(math.radians(angle))


def _formula(v, ctx):
    grade, d, heat = v["grade"], v["diameter"], v["temperature"]
    if heat < -40.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at {heat:g} °C the standard gives no working load.",
            hint="Below −40 °C ask the maker of the chain.",
        )
    share = next((s for limit, s in zip(STEPS, HEAT[grade], strict=True) if heat <= limit), 0.0)
    if share == 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: chain of grade {grade} must not be used at {heat:g} °C.",
            hint="Grade M4 may be used up to 475 °C, grades S6 and T8 up to 400 °C.",
        )
    if v["acid"] == "yes":
        if grade != "M4":
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: chain of grade {grade} must not be used in acid or acid fumes.",
                hint="Choose grade M4, which may be used there with half of its load.",
            )
        share = min(share, 0.5)
    area = math.pi / 2.0 * d * d
    single = STRESS[grade] * area
    factor = _legs(CALC_ID, v["legs"], v["method"], v["leg_angle"])
    allowed = single * factor * share / GRAVITY / 1e3
    out = {
        "single_limit": single / GRAVITY / 1e3,
        "sling_limit": single * factor / GRAVITY / 1e3,
        "working_load": allowed,
        "breaking_force": 4.0 * single / 1e3,
        "proof_force": 2.0 * single / 1e3,
        "smallest_worn_diameter": 0.9 * d,
        "smallest_worn_thickness": 0.8 * d,
        "leg_factor": factor,
        "heat_factor": share,
    }
    load = v["load"]
    if load is not None:
        out["utilization"] = load / allowed
        out["required_diameter"] = d * math.sqrt(load / allowed)
        if load > allowed * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is above the {allowed:.4g} t that this sling may carry.")
    for name, limit, what in (
        ("worn_diameter", 0.9 * d, "a mean diameter"),
        ("worn_thickness", 0.8 * d, "a thickness"),
    ):
        if v[name] is not None and v[name] < limit * (1.0 - 1e-9):
            ctx.warn("worn_out", f"The links are worn below {what} of {limit:.4g} mm. Take the chain out of use.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lifting chain and chain sling: working load limit",
        version="1.0.0",
        summary="Working load limit of a short link lifting chain of grade M4, S6 or T8 and of slings with one to four legs, with leg angle, heat, "
        "acid and wear.",
        keywords=(
            "chain sling",
            "lifting chain working load limit",
            "grade 80 chain",
            "grade 8 chain sling WLL",
            "sling angle factor",
            "round link chain",
            "EN 818",
            "chain sling wear limit",
            "起重链条",
            "吊链 额定载荷",
            "链条吊索具",
            "80 级链条",
            "圆环链选型",
            "多肢吊链夹角",
        ),
        inputs=(
            Param("grade", "Grade of the chain: M4 (40), S6 (63) or T8 (80).", kind="choice", choices=tuple(STRESS)),
            positive("diameter", "Nominal diameter of the chain steel.", "mm", "d"),
            Param(
                "legs",
                "Number of legs of the sling.",
                kind="choice",
                choices=("1", "2", "3", "4"),
                default="1",
                default_reason="single chain",
            ),
            Param(
                "leg_angle",
                "Largest angle between a leg and the vertical.",
                unit="deg",
                symbol="β",
                default=60.0,
                default_reason="largest allowed angle",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "method",
                "Rating method: uniform load with fixed factors, or trigonometric with the real angle.",
                kind="choice",
                choices=("uniform_load", "trigonometric"),
                default="uniform_load",
                default_reason="usual marking of slings",
            ),
            Param(
                "temperature",
                "Highest temperature of the chain in service.",
                unit="degC",
                symbol="T",
                default=20.0,
                default_reason="room temperature",
            ),
            Param(
                "acid",
                "Whether the chain is used in acid or acid fumes.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="dry workshop",
            ),
            optional("load", "Mass to be lifted.", "t", "m"),
            optional("worn_thickness", "Thickness left where the links touch, at the most worn link.", "mm", "s_w"),
            optional(
                "worn_diameter", "Mean diameter of a link worn at several points of one cross-section.", "mm", "d_w"
            ),
        ),
        outputs=(
            Output("working_load", "Mass that the sling may lift under these conditions.", "t", "m_zul"),
            Output("single_limit", "Working load limit of one chain.", "t", "m_1"),
            Output("sling_limit", "Working load limit of the sling without heat and acid.", "t", "m_n"),
            Output("utilization", "Load over the working load.", "1", "m/m_zul"),
            Output("required_diameter", "Least diameter of this grade for the load.", "mm", "d_req"),
            Output("proof_force", "Proof force of one chain.", "kN", "F_e"),
            Output("breaking_force", "Least breaking force of one chain.", "kN", "F_m"),
            Output(
                "smallest_worn_thickness",
                "Thickness at the contact point at which the chain must be scrapped.",
                "mm",
                "s_min",
            ),
            Output("smallest_worn_diameter", "Mean diameter at which the chain must be scrapped.", "mm", "d_min"),
            Output("leg_factor", "Factor for the legs.", "1", "k_n", intermediate=True),
            Output("heat_factor", "Share left by heat or acid.", "1", "k_T", intermediate=True),
        ),
        formulas=(
            "m_1 = σ_w·(π·d²/2)/g, σ_w = 100 (M4), 157.5 (S6), 200 (T8) MPa",
            "F_e = 2·σ_w·(π·d²/2), F_m = 4·σ_w·(π·d²/2)",
            "m_n = k_n·m_1, m_zul = k_T·m_n, d_req = d·√(m/m_zul)",
            "uniform load: 2 legs k_n = 1.4 up to 45°, 1 up to 60°; 3 or 4 legs 2.1 and 1.5",
            "trigonometric: 2 legs k_n = 2·cos β, 3 or 4 legs k_n = 3·cos β",
            "M4: k_T = 1, 1, 0.85, 0.75, 0.5 up to 200, 300, 350, 400, 475 °C",
            "S6, T8: k_T = 1, 0.9, 0.75, 0.75 up to 200, 300, 350, 400 °C",
            "acid: only M4, k_T at most 0.5; s_min = 0.8·d, d_min = 0.9·d",
        ),
        assumptions=(
            "Legs of equal length, load hanging evenly and at rest, no knots, twists or sharp edges.",
            "Four legs count as three, because one of them may hang loose.",
        ),
        limitations=(
            "The marked load on the tag of the sling goes first. Tables round the value to preferred numbers.",
            "EN 818 and ASME B30.9 have other limits, above all for heat. Use the standard that holds where you work.",
            "Calibrated hoist chain, leaf chain and hooks are not covered.",
        ),
        sources=(IS_8324,),
        related=("mechanical/G-9306", "mechanical/M-6401"),
        formula=_formula,
    )
)
