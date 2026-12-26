"""mechanical/J-1204 — masonry mortar mixes and their grades (IS 1905)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import IS_MORTAR, IS_SCOPE, is1905, wrong

CALC_ID = "mechanical/J-1204"


_MIXES = {  # Table 1: parts of cement, lime, pozzolana, ready mixture and sand, then the strength in MPa
    ("H1", "cement"): (1.0, 0.25, 0.0, 0.0, 3.0, 10.0),
    ("H2", "cement"): (1.0, 0.25, 0.0, 0.0, 4.0, 7.5),
    ("H2", "cement_lime"): (1.0, 0.5, 0.0, 0.0, 4.5, 6.0),
    ("M1", "cement"): (1.0, 0.0, 0.0, 0.0, 5.0, 5.0),
    ("M1", "cement_lime"): (1.0, 1.0, 0.0, 0.0, 6.0, 3.0),
    ("M1", "lp_40"): (0.0, 0.0, 0.0, 1.0, 1.5, 3.0),
    ("M2", "cement"): (1.0, 0.0, 0.0, 0.0, 6.0, 3.0),
    ("M2", "cement_lime"): (1.0, 2.0, 0.0, 0.0, 9.0, 2.0),
    ("M2", "lime"): (0.0, 1.0, 0.0, 0.0, 2.0, 2.0),
    ("M2", "lime_pozzolana"): (0.0, 1.0, 1.0, 0.0, 1.0, 2.0),
    ("M2", "lime_pozzolana_rich"): (0.0, 1.0, 2.0, 0.0, 0.0, 2.0),
    ("M2", "lp_40"): (0.0, 0.0, 0.0, 1.0, 1.75, 2.0),
    ("M3", "cement"): (1.0, 0.0, 0.0, 0.0, 7.0, 1.5),
    ("M3", "cement_lime"): (1.0, 3.0, 0.0, 0.0, 12.0, 1.5),
    ("M3", "lime"): (0.0, 1.0, 0.0, 0.0, 3.0, 1.5),
    ("M3", "lime_pozzolana"): (0.0, 1.0, 2.0, 0.0, 1.0, 1.5),
    ("M3", "lime_pozzolana_rich"): (0.0, 1.0, 3.0, 0.0, 0.0, 1.5),
    ("M3", "lp_40"): (0.0, 0.0, 0.0, 1.0, 2.0, 1.5),
    ("L1", "cement"): (1.0, 0.0, 0.0, 0.0, 8.0, 0.7),
    ("L1", "lime_pozzolana"): (0.0, 1.0, 1.0, 0.0, 2.0, 0.7),
    ("L1", "lime_pozzolana_rich"): (0.0, 1.0, 2.0, 0.0, 1.0, 0.7),
    ("L1", "lp_40"): (0.0, 0.0, 0.0, 1.0, 2.25, 0.7),
    ("L1", "lp_20"): (0.0, 0.0, 0.0, 1.0, 1.5, 0.7),
    ("L2", "fat_lime"): (0.0, 1.0, 0.0, 0.0, 3.0, 0.5),
    ("L2", "lime_pozzolana"): (0.0, 1.0, 1.0, 0.0, 2.0, 0.5),
    ("L2", "lp_7"): (0.0, 0.0, 0.0, 1.0, 1.5, 0.5),
}


def _formula(v, ctx):
    mix = _MIXES.get((v["mortar"], v["binder"]))
    if mix is None:
        known = ", ".join(binder for grade, binder in _MIXES if grade == v["mortar"])
        raise wrong(CALC_ID, "Table 1 has no such mix for this grade.", f"For {v['mortar']} choose one of: {known}.")
    *parts, strength = mix
    one = v["batch_volume"] / sum(parts)
    names = ("cement", "lime", "pozzolana", "mixture", "sand")
    out = {"strength": strength}
    out |= {f"{name}_parts": part for name, part in zip(names, parts, strict=True)}
    out |= {name: part * one for name, part in zip(names, parts, strict=True)}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Masonry mortar mixes and their grades (IS 1905)",
        version="1.0.0",
        summary="Parts of cement, lime, pozzolana and sand for each mortar grade from H1 to L2, with the least strength at 28 days and the loose volume of each material in a batch.",
        keywords=(
            "mortar mix",
            "mortar grade",
            "cement lime mortar",
            "lime pozzolana mortar",
            "mix by volume",
            "砂浆配比",
            "砂浆等级",
            "水泥石灰砂浆",
            "石灰火山灰砂浆",
            "IS 1905",
            "Indian Standard",
            "印度标准砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            IS_MORTAR,
            Param(
                "binder",
                "cement: cement and sand, with a quarter part of lime for H1 and H2. cement_lime: more lime. lime: eminently hydraulic lime. lime_pozzolana: lime of class B with pozzolana. lime_pozzolana_rich: more pozzolana, lime of class B or C. lp_40, lp_20, lp_7: ready lime-pozzolana mixture of that grade. fat_lime: lime of class B and sand.",
                kind="choice",
                choices=(
                    "cement",
                    "cement_lime",
                    "lime",
                    "lime_pozzolana",
                    "lime_pozzolana_rich",
                    "lp_40",
                    "lp_20",
                    "lp_7",
                    "fat_lime",
                ),
                required=False,
                default="cement",
                default_reason="most common",
            ),
            Param(
                "batch_volume",
                "Loose volume of all dry materials of the batch together.",
                unit="m**3",
                symbol="V",
                required=False,
                default=1.0,
                default_reason="shares for 1 m³ of dry materials",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("strength", "Least compressive strength at 28 days.", "MPa", "f_28"),
            Output("cement_parts", "Parts of cement by loose volume.", "1", "n_c"),
            Output("lime_parts", "Parts of lime.", "1", "n_l"),
            Output("pozzolana_parts", "Parts of pozzolana.", "1", "n_p"),
            Output("mixture_parts", "Parts of the ready lime-pozzolana mixture.", "1", "n_m"),
            Output("sand_parts", "Parts of sand.", "1", "n_s"),
            Output("cement", "Loose volume of cement.", "m**3", "V_c"),
            Output("lime", "Loose volume of lime.", "m**3", "V_l"),
            Output("pozzolana", "Loose volume of pozzolana.", "m**3", "V_p"),
            Output("mixture", "Loose volume of the ready mixture.", "m**3", "V_m"),
            Output("sand", "Loose volume of sand.", "m**3", "V_s"),
        ),
        formulas=("V_s = V·n_s/(n_c + n_l + n_p + n_m + n_s)",),
        assumptions=(
            "Parts are loose volumes of dry material, as in the table. The mortar itself takes less room than the sum, since the binder fills the gaps in the sand.",
            "Sand of good grading, as IS 2116 asks for.",
        ),
        limitations=(
            IS_SCOPE,
            "The strengths are the least values of the table, not a result for your materials. Test cubes of the mortar.",
            "For cement mortars M1 and weaker the code advises a quarter part of lime or a plasticizer, so that the mortar is easier to work.",
        ),
        sources=(is1905("3.2.1, Table 1", "Mix proportions and strengths of mortars for masonry."),),
        related=(
            "mechanical/J-1108",
            "mechanical/J-1201",
            "mechanical/J-1202",
        ),
        formula=_formula,
    )
)
