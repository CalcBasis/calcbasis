"""mechanical/L-1003 — structural importance factor γ0 and design-life adjustment factor γL, GB 55001-2021."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-1003"

# safety class -> γ0 for persistent and transient design situations
IMPORTANCE = {"I": 1.1, "II": 1.0, "III": 0.9}
# design working life (years) -> γL for floor and roof live loads
LIFE_POINTS = ((5.0, 0.9), (50.0, 1.0), (100.0, 1.1))

GB_55001 = Source(
    title="GB 55001-2021, General code for engineering structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="3.1.12, Table 3.1.12; 3.1.16, Table 3.1.16",
    note="γ0 not less than 1.1, 1.0 and 0.9 for safety classes I, II and III in persistent and transient "
    "design situations and 1.0 in accidental and seismic ones; γL for floor and roof live loads 0.9, 1.0 and "
    "1.1 for design working lives of 5, 50 and 100 years, not less than the linear interpolation between "
    "them; for snow and wind the return period is taken equal to the design working life. Read from a "
    "public full-text copy (yuanlin8.com building code library).",
)
GB_50009 = Source(
    title="GB 50009-2012, Load code for the design of building structures",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="3.2.5, Table 3.2.5",
    note="The same γL values and interpolation rule in the earlier load code, read from a public full-text "
    "copy (yuanlin8.com building code library).",
)


def life_factor(life: float) -> float:
    for (x0, y0), (x1, y1) in zip(LIFE_POINTS[:-1], LIFE_POINTS[1:], strict=True):
        if life <= x1:
            return y0 + (y1 - y0) * (life - x0) / (x1 - x0)
    return LIFE_POINTS[-1][1]


def _formula(v, ctx):
    situation = v["design_situation"]
    gamma0 = IMPORTANCE[v["safety_class"]] if situation == "persistent_transient" else 1.0
    life = v["design_working_life"]
    if all(abs(life - x) > 1e-9 for x, _ in LIFE_POINTS):
        ctx.warn(
            "interpolated_life_factor",
            f"A design working life of {life:g} years is not in Table 3.1.16; γL was interpolated linearly, "
            "which the code gives as the least value.",
        )
    return {
        "importance_factor": gamma0,
        "live_load_life_factor": life_factor(life),
        "wind_snow_return_period": life,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Importance factor γ0 and design-life factor γL (GB 55001)",
        version="1.0.0",
        summary=(
            "Structural importance factor γ0 from the safety class and the design situation, and the "
            "adjustment factor γL for floor and roof live loads from the design working life, by GB 55001-2021 "
            "3.1.12 and 3.1.16 (the same γL as GB 50009-2012 3.2.5). Lives between 5, 50 and 100 years are "
            "interpolated linearly. For wind and snow the code adjusts the return period instead, so the "
            "return period to use is returned as well. Both factors are minimum values."
        ),
        keywords=(
            "GB 55001",
            "GB 50009",
            "importance factor",
            "structural importance factor",
            "safety class",
            "design working life",
            "design life adjustment factor",
            "gamma L",
            "结构重要性系数",
            "安全等级",
            "设计工作年限",
            "设计使用年限",
            "荷载调整系数",
            "γL",
            "γ0",
        ),
        inputs=(
            Param(
                "safety_class",
                "Safety class of the structure or member: I (serious consequences of failure), II (ordinary), "
                "III (minor).",
                kind="choice",
                choices=tuple(IMPORTANCE),
            ),
            Param(
                "design_situation",
                "Design situation: persistent_transient, or accidental_seismic (γ0 = 1.0 in every safety class).",
                kind="choice",
                choices=("persistent_transient", "accidental_seismic"),
                default="persistent_transient",
                default_reason="the ordinary design situation for the ultimate limit state",
            ),
            Param(
                "design_working_life",
                "Design working life of the structure.",
                unit="year",
                symbol="T_L",
                hard_min=5.0,
                hard_max=100.0,
                range_reason="Table 3.1.16 covers 5 to 100 years; it gives no rule outside that range",
            ),
        ),
        outputs=(
            Output("importance_factor", "Structural importance factor (least value).", "1", "γ_0"),
            Output("live_load_life_factor", "Design-life adjustment factor for floor and roof live loads.", "1", "γ_L"),
            Output(
                "wind_snow_return_period",
                "Return period to use for wind and snow, equal to the design working life.",
                "year",
                "R",
            ),
        ),
        formulas=(
            "γ_0 = 1.1, 1.0, 0.9 (safety class I, II, III; persistent and transient)",
            "γ_0 = 1.0 (accidental and seismic)",
            "γ_L = 0.9, 1.0, 1.1 at T_L = 5, 50, 100 years, linear between",
        ),
        assumptions=(
            "A building structure; γL applies to floor and roof live loads whose characteristic value grows with time.",
        ),
        limitations=(
            "γL is 1.0 for live loads whose characteristic value can be controlled (GB 50009 3.2.5 note 2); "
            "that case is not separated here.",
            "Other sectors (bridges, ports, hydraulic works) have their own factors in GB 55001; only the "
            "building values are given.",
            "The wind and snow values for the returned return period come from mechanical/L-1006.",
        ),
        sources=(GB_55001, GB_50009),
        related=("mechanical/L-1005", "mechanical/L-1006"),
        formula=_formula,
    )
)
