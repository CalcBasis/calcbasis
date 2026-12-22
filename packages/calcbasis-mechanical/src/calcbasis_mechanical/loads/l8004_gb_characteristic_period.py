"""mechanical/L-8004 — characteristic period Tg, GB 55002-2021 Table 4.2.2-2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_seismic_sources import GB_55002_42

CALC_ID = "mechanical/L-8004"

SITE_CLASSES = ("I0", "I1", "II", "III", "IV")
GROUPS = ("1", "2", "3")
PERIOD = {
    "1": (0.20, 0.25, 0.35, 0.45, 0.65),
    "2": (0.25, 0.30, 0.40, 0.55, 0.75),
    "3": (0.30, 0.35, 0.45, 0.65, 0.90),
}
RARE_INCREMENT = 0.05

GROUP_PARAM = Param(
    "design_group",
    "Design seismic group of the site: 1, 2 or 3 (Tg of site class II 0.35, 0.40 or 0.45 s in GB 18306).",
    kind="choice",
    choices=GROUPS,
)
SITE_PARAM = Param(
    "site_class",
    "Site class from the equivalent shear wave velocity and the overburden thickness: I0, I1, II, III or IV.",
    kind="choice",
    choices=SITE_CLASSES,
)


def characteristic_period(group: str, site: str, level: str = "frequent") -> float:
    tg = PERIOD[group][SITE_CLASSES.index(site)]
    return tg + RARE_INCREMENT if level == "rare" else tg


def _formula(v, ctx):
    level = v["earthquake_level"]
    base = characteristic_period(v["design_group"], v["site_class"])
    return {"characteristic_period": characteristic_period(v["design_group"], v["site_class"], level),
            "table_period": base}  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Characteristic period Tg of the seismic response spectrum (GB 55002)",
        version="1.0.0",
        summary=(
            "Characteristic period Tg of the design response spectrum from the design seismic group and the "
            "site class, by GB 55002-2021 Table 4.2.2-2 (the same values as GB 50011 Table 5.1.4-2), with "
            "0.05 s added for rare earthquakes."
        ),
        keywords=(
            "GB 55002",
            "GB 50011",
            "characteristic period",
            "Tg",
            "site class",
            "design seismic group",
            "response spectrum",
            "特征周期",
            "场地类别",
            "设计地震分组",
            "反应谱",
            "抗震",
        ),
        inputs=(
            GROUP_PARAM,
            SITE_PARAM,
            Param(
                "earthquake_level",
                "Earthquake level: frequent and fortification use the table, rare adds 0.05 s.",
                kind="choice",
                choices=("frequent", "fortification", "rare"),
                default="frequent",
                default_reason="the frequent earthquake is the level of the ordinary member strength check",
            ),
        ),
        outputs=(
            Output("characteristic_period", "Characteristic period for the earthquake level.", "s", "T_g"),
            Output(
                "table_period",
                "Period of Table 4.2.2-2, before the rare-earthquake increment.",
                "s",
                "T_g,0",
                intermediate=True,
            ),  # fmt: skip
        ),
        formulas=(
            "T_g = 0.20, 0.25, 0.35, 0.45, 0.65 s (group 1; site I0, I1, II, III, IV)",
            "T_g = 0.25, 0.30, 0.40, 0.55, 0.75 s (group 2); 0.30, 0.35, 0.45, 0.65, 0.90 s (group 3)",
            "T_g,rare = T_g + 0.05 s",
        ),
        assumptions=("The site class and the design group are known.",),
        limitations=(
            "Where the shear wave velocity and overburden thickness lie within ±15 % of a site class boundary "
            "the code asks for interpolation of Tg; that is not done here.",
            "Site classification itself (equivalent shear wave velocity, overburden thickness) is not part of "
            "this calculation.",
        ),
        sources=(GB_55002_42,),
        related=("mechanical/L-8003", "mechanical/L-8005"),
        formula=_formula,
    )
)
