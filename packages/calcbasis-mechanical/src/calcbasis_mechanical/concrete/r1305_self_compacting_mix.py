"""mechanical/R-1305 — Mix design of self-compacting concrete (JGJ/T 283)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, positive
from ._mix import CUBE, jgj55

CALC_ID = "mechanical/R-1305"
jgj283 = _read(
    "JGJ/T 283-2012, Technical specification for application of self-compacting concrete",
    _MOHURD,
    2012,
    _LIBRARY + "5187fbafce.html",
)
# volume of the stones in a cubic metre for each filling class (Table 5.2.1)
STONES = {"SF1": (0.32, 0.35), "SF2": (0.30, 0.33), "SF3": (0.28, 0.30)}
# strength factor of the mineral admixture and its largest share of the binder
MINERALS = {"fly_ash": (0.4, 0.30), "slag": (0.9, 0.40)}


def _formula(v, ctx):
    grade = v["cube_strength"]
    scatter = v["scatter"]
    if scatter is None:
        scatter = 4.0 if grade <= 20.0 else (5.0 if grade < 50.0 else 6.0)
    target = grade + 1.645 * scatter if grade < 60.0 else 1.15 * grade
    low, high = STONES[v["filling_class"]]
    stone_volume = v["stone_volume"] if v["stone_volume"] is not None else (low + high) / 2.0
    if not low * (1.0 - 1e-9) <= stone_volume <= high * (1.0 + 1e-9):
        ctx.warn(
            "stone_volume",
            f"For {v['filling_class']} the stones should fill {low:.2f} to {high:.2f} m³ of a cubic metre (Table 5.2.1).",
        )
    share = v["mineral_share"] / 100.0
    factor, most = MINERALS[v["mineral"]]
    if share < 0.2 * (1.0 - 1e-9):
        ctx.warn("few_minerals", "The mineral admixture should be at least 20 % of the binder.")
    if share > most * (1.0 + 1e-9):
        ctx.warn(
            "many_minerals",
            f"The strength factor holds up to {100.0 * most:.0f} % of this admixture. Rely on trial mixes.",
        )
    cement_strength = v["cement_strength"] if v["cement_strength"] is not None else 1.1 * float(v["cement_class"])
    ratio = 0.42 * cement_strength * (1.0 - share + share * factor) / (target + 1.2)
    if v["largest_ratio"] is not None:
        ratio = min(ratio, v["largest_ratio"])
    mortar = 1.0 - stone_volume
    sand_volume = mortar * v["sand_part"]
    paste = mortar - sand_volume
    binder_density = 1.0 / (share / v["mineral_density"] + (1.0 - share) / v["cement_density"])
    air = v["air"] / 1000.0
    binder = (paste - air) / (1.0 / binder_density + ratio / v["water_density"])
    if ratio >= 0.45:
        ctx.warn("high_ratio", "The water-binder ratio should be below 0.45 (5.1.2).")
    if not 400.0 * (1.0 - 1e-9) <= binder <= 550.0 * (1.0 + 1e-9):
        ctx.warn(
            "binder_outside",
            "The binder should be 400 to 550 kg/m³ (5.1.2). Change the volume of stones or the share of sand.",
        )
    return {
        "stone": stone_volume * v["stone_density"],
        "sand": sand_volume * v["sand_density"],
        "binder": binder,
        "cement": binder * (1.0 - share),
        "mineral_mass": binder * share,
        "water": binder * ratio,
        "admixture": binder * v["admixture_share"] / 100.0,
        "water_binder_ratio": ratio,
        "target_strength": target,
        "paste_volume": paste,
        "stone_volume_used": stone_volume,
        "sand_volume": sand_volume,
        "binder_density": binder_density,
        "mass": stone_volume * v["stone_density"] + sand_volume * v["sand_density"] + binder * (1.0 + ratio),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mix design of self-compacting concrete (JGJ/T 283)",
        version="1.0.0",
        summary="Stone, sand, binder, cement, mineral admixture, water and superplasticizer of one cubic metre of self-compacting concrete by the method of absolute volumes, to JGJ/T 283, 5.2.1.",
        keywords=(
            "self-compacting concrete",
            "self-consolidating concrete",
            "SCC",
            "mix design",
            "absolute volume",
            "paste volume",
            "water-binder ratio",
            "自密实混凝土",
            "配合比",
            "绝对体积法",
            "胶凝材料",
            "水胶比",
            "JGJ/T 283",
        ),
        inputs=(
            CUBE,
            Param(
                "filling_class",
                "SF1, SF2 or SF3: class of the slump flow.",
                kind="choice",
                choices=("SF1", "SF2", "SF3"),
                default="SF2",
                default_reason="for most ordinary structures",
            ),
            positive(
                "stone_volume",
                "Volume of the stones in a cubic metre. Left out: the middle of the range in Table 5.2.1.",
                "m**3",
                "V_g",
                False,
            ),
            Param(
                "sand_part",
                "Volume of the sand over that of the mortar.",
                unit="1",
                symbol="Φ_s",
                default=0.435,
                default_reason="middle of 0.42 to 0.45",
                hard_min=0.3,
                hard_max=0.6,
            ),
            Param("mineral", "Mineral admixture in the binder.", kind="choice", choices=("fly_ash", "slag")),
            Param(
                "mineral_share",
                "Mineral admixture as a share of the binder.",
                unit="percent",
                symbol="β",
                default=30.0,
                default_reason="most for which the factor of fly ash holds",
                hard_min=0.0,
                hard_max=70.0,
            ),
            Param(
                "cement_class",
                "Strength class of the cement.",
                kind="choice",
                choices=("42.5", "52.5"),
                default="42.5",
                default_reason="usual for structures",
            ),
            positive(
                "cement_strength",
                "Measured strength of the cement at 28 days. Left out: 1.1 times the class.",
                "MPa",
                "f_ce",
                False,
            ),
            positive(
                "scatter",
                "Standard deviation of the strength. Left out: the value of JGJ 55, Table 4.0.2.",
                "MPa",
                "σ_m",
                False,
            ),
            positive("largest_ratio", "Largest water-binder ratio for durability.", "1", "w_max", False),
            Param(
                "stone_density",
                "Apparent density of the stones.",
                unit="kg/m**3",
                symbol="ρ_g",
                default=2700.0,
                default_reason="typical; use the measured one",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sand_density",
                "Apparent density of the sand.",
                unit="kg/m**3",
                symbol="ρ_s",
                default=2650.0,
                default_reason="typical; use the measured one",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cement_density",
                "Density of the cement.",
                unit="kg/m**3",
                symbol="ρ_c",
                default=3100.0,
                default_reason="typical; use the measured one",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("mineral_density", "Density of the mineral admixture.", "kg/m**3", "ρ_m"),
            Param(
                "water_density",
                "Density of the mixing water.",
                unit="kg/m**3",
                symbol="ρ_w",
                default=1000.0,
                default_reason="clean water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air",
                "Litres of air in a cubic metre, 10 to 20.",
                unit="L",
                symbol="V_a",
                default=15.0,
                default_reason="middle of 10 to 20 L",
                hard_min=0.0,
                hard_max=80.0,
            ),
            Param(
                "admixture_share",
                "Superplasticizer as a share of the binder. Find it by tests.",
                unit="percent",
                symbol="α",
                default=1.0,
                default_reason="a start for the tests",
                hard_min=0.0,
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("binder", "Cement and mineral admixture.", "kg", "m_b"),
            Output("cement", "Cement.", "kg", "m_c"),
            Output("mineral_mass", "Mineral admixture.", "kg", "m_m"),
            Output("water", "Water.", "kg", "m_w"),
            Output("sand", "Sand.", "kg", "m_s"),
            Output("stone", "Stones.", "kg", "m_g"),
            Output("admixture", "Superplasticizer.", "kg", "m_ca"),
            Output("water_binder_ratio", "Water over binder.", "1", "k_w"),
            Output("target_strength", "Target strength of the mix.", "MPa", "f_cu0"),
            Output("paste_volume", "Volume of the paste.", "m**3", "V_p"),
            Output("stone_volume_used", "Volume of the stones in this mix.", "m**3", "v_g"),
            Output("sand_volume", "Volume of the sand.", "m**3", "V_s"),
            Output("binder_density", "Density of the binder.", "kg/m**3", "ρ_b"),
            Output("mass", "Mass of a cubic metre without the superplasticizer.", "kg", "m_t"),
        ),
        formulas=(
            "m_g = v_g·ρ_g, V_m = 1 − v_g",
            "V_s = V_m·Φ_s, m_s = V_s·ρ_s, V_p = V_m − V_s",
            "ρ_b = 1/[β/ρ_m + (1 − β)/ρ_c]",
            "k_w = 0.42·f_ce·(1 − β + β·γ)/(f_cu0 + 1.2), at most w_max",
            "γ = 0.4 for fly ash, 0.9 for slag",
            "m_b = (V_p − V_a)/(1/ρ_b + k_w/ρ_w)",
            "m_w = m_b·k_w, m_m = m_b·β, m_c = m_b − m_m, m_ca = m_b·α",
            "f_cu0 = f_cuk + 1.645·σ_m below C60, else 1.15·f_cuk (JGJ 55)",
            "m_t = m_g + m_s + m_b + m_w",
        ),
        assumptions=(
            "All masses and volumes are for one cubic metre of placed concrete.",
            "Sand and stones are dry. Take the water in them off the mixing water.",
        ),
        limitations=(
            "Follows JGJ/T 283-2012 and JGJ 55-2011. No newer edition was found in December 2026; check before use.",
            "This is the first trial mix. Trial batches must confirm filling, passing and strength (5.2.2).",
            "The strength formula is for crushed stone and common cement.",
        ),
        sources=(
            jgj283("5.2.1", "All steps of the mix."),
            jgj283("5.1.2", "Ratio and binder."),
            jgj55("4.0.1 and 4.0.2", "Target strength."),
        ),
        related=(
            "mechanical/R-1301",
            "mechanical/R-1302",
            "mechanical/R-1306",
        ),
        formula=_formula,
    )
)
