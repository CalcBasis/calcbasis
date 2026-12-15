"""mechanical/P-241 — ASME B31.3 allowance for occasional pressure and temperature variations."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-241"

BASES = ("owner_approved", "self_limiting")

B313_VARIATION = Source(
    title="ASME B31.3, Process Piping, para. 302.2.4, allowances for pressure and temperature variations",
    license_status="method_cited",
    note="With the owner's approval the pressure rating or the allowable stress at the temperature of the "
    "variation may be exceeded by not more than 33 % for no more than 10 h at any one time and 100 h per year, "
    "or by not more than 20 % for no more than 50 h at any one time and 500 h per year. A self-limiting "
    "variation such as a relieving event may exceed it by 20 % within the 50 h and 500 h limits without that "
    "approval. Further conditions: no cast iron or other non-ductile pressure parts, nominal pressure stress "
    "below yield at temperature, longitudinal stresses within their limits, fewer than 1000 variations over "
    "the life of the system, and the pressure never above the test pressure. The code was not read; on "
    "2026-12-15 the percentages, durations and conditions were checked against a published summary of the "
    "paragraph (Little P.Eng. Engineering).",
    url="https://www.littlepeng.com/single-post/2017/08/02/asme-b313-allowances-for-pressure-and-temperature-variations",
)


def permitted_percent(basis: str, event_hours: float, annual_hours: float) -> float:
    if basis == "owner_approved" and event_hours <= 10.0 and annual_hours <= 100.0:
        return 33.0
    if event_hours <= 50.0 and annual_hours <= 500.0:
        return 20.0
    return 0.0


def _formula(v, ctx):
    p_var, p_allow = v["variation_pressure"], v["allowable_pressure"]
    event, annual, basis = v["event_duration"], v["annual_duration"], v["basis"]
    limit = permitted_percent(basis, event, annual)
    over = 100.0 * (p_var / p_allow - 1.0)
    out = {
        "overpressure": over,
        "permitted_overpressure": limit,
        "permitted_pressure": p_allow * (1.0 + limit / 100.0),
    }
    if event > annual:
        ctx.warn(
            "event_longer_than_year_total", "One event lasts longer than the yearly total given; check the inputs."
        )
    if over <= 0.0:
        ctx.warn("within_design", "The pressure is not above the allowable pressure; no variation allowance is needed.")
        return out
    if limit == 0.0:
        ctx.warn(
            "duration_outside_allowance",
            "The durations are beyond 50 h at one time or 500 h per year, so no variation allowance applies; "
            "design for this condition as a normal operating case.",
        )
    elif over > limit:
        ctx.warn(
            "variation_exceeds_allowance",
            f"The pressure is {over:.1f} % above the allowable pressure; {limit:g} % is permitted for these durations.",
        )
    if basis == "owner_approved" and limit == 20.0 and over > 20.0 and (event > 10.0 or annual > 100.0):
        ctx.warn(
            "short_duration_tier_missed",
            "The 33 % allowance needs no more than 10 h at one time and 100 h per year.",
        )
    test, count = v["test_pressure"], v["lifetime_variations"]
    if test is not None and p_var > test:
        ctx.warn(
            "above_test_pressure", "The pressure during the variation is above the test pressure, which is not allowed."
        )
    if count is not None and count >= 1000.0:
        ctx.warn(
            "too_many_variations", "The allowance is limited to fewer than 1000 variations over the life of the system."
        )
    ctx.warn(
        "conditions_to_confirm",
        "Also confirm the conditions this calculation cannot see: no cast iron or other non-ductile pressure "
        "parts, nominal pressure stress below yield at temperature, longitudinal stresses within their limits"
        + (", and the owner's approval." if basis == "owner_approved" else "."),
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.3 allowance for occasional pressure variations",
        version="1.0.0",
        summary=(
            "Checks a short-time pressure excursion above the allowable pressure against ASME B31.3 para. "
            "302.2.4: up to 33 % for at most 10 h at a time and 100 h per year or 20 % for at most 50 h at a "
            "time and 500 h per year with the owner's approval, and 20 % for self-limiting events."
        ),
        keywords=(
            "pressure excursion",
            "occasional variation",
            "B31.3 302.2.4",
            "overpressure allowance",
            "relief accumulation piping",
            "short-term overpressure",
            "压力短时超限",
            "超压许可",
            "压力温度波动",
        ),
        inputs=(
            Param(
                "variation_pressure",
                "Gauge pressure during the variation.",
                unit="MPa",
                symbol="P_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_pressure",
                "Pressure rating of the weakest component, or the pressure that gives the allowable stress, at "
                "the temperature during the variation (mechanical/P-202, P-113).",
                unit="MPa",
                symbol="P_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("event_duration", "Longest single variation.", unit="h", symbol="t_e", hard_min=0.0),
            Param(
                "annual_duration",
                "Total time above the allowable pressure in a year.",
                unit="h",
                symbol="t_y",
                hard_min=0.0,
                hard_max=8784.0,
            ),
            Param(
                "basis",
                "owner_approved: the variation is accepted by the owner and shown safe over the service life. "
                "self_limiting: the variation limits itself, as accumulation during a relieving event does. "
                "No default.",
                kind="choice",
                choices=BASES,
            ),
            Param(
                "test_pressure",
                "Pressure of the leak test the system passed. Give it to check that the variation stays below it.",
                unit="MPa",
                symbol="P_T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lifetime_variations",
                "Number of variations expected over the life of the system.",
                symbol="N",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("overpressure", "Pressure above the allowable pressure.", "percent"),
            Output("permitted_overpressure", "Allowance for these durations and this basis.", "percent"),
            Output("permitted_pressure", "Highest pressure permitted during the variation.", "MPa", "P_max"),
        ),
        formulas=(
            "overpressure = 100·(P_v/P_a − 1)",
            "permitted = 33 % (owner approved, t_e ≤ 10 h, t_y ≤ 100 h); 20 % (t_e ≤ 50 h, t_y ≤ 500 h); otherwise 0",
            "P_max = P_a·(1 + permitted/100)",
        ),
        assumptions=(
            "The allowable pressure is taken at the metal temperature during the variation, so a temperature "
            "excursion enters through a lower allowable pressure.",
            "Metallic piping in the normal fluid service category, below the creep range.",
        ),
        limitations=(
            "Only the percentage and duration limits are checked; the other conditions of the paragraph are "
            "listed in a note and remain with the designer.",
            "Not for Category M, high pressure (Chapter IX) or elevated temperature fluid service, which have "
            "their own rules, and not for other codes: ASME B31.1 has different limits.",
            "Does not replace the relief system design; accumulation limits of the protected equipment may be tighter.",
        ),
        sources=(B313_VARIATION,),
        related=("mechanical/P-202", "mechanical/P-201", "mechanical/P-113", "mechanical/P-227"),
        formula=_formula,
    )
)
