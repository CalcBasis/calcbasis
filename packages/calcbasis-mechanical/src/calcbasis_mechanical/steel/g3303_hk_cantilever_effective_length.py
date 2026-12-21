"""mechanical/G-3303 — effective length of cantilevers for lateral-torsional buckling, Hong Kong steel code 2011."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3303"

# Table 8.1: support condition -> tip condition -> (normal, destabilizing) factor on L.
TABLE = {
    "continuous_lateral_top": {"free": (3.0, 7.5), "lateral": (2.7, 7.5), "torsional": (2.4, 4.5),
                               "lateral_torsional": (2.1, 3.6)},
    "continuous_partial_torsional": {"free": (2.0, 5.0), "lateral": (1.8, 5.0), "torsional": (1.6, 3.0),
                                     "lateral_torsional": (1.4, 2.4)},
    "continuous_lateral_torsional": {"free": (1.0, 2.5), "lateral": (0.9, 2.5), "torsional": (0.8, 1.5),
                                     "lateral_torsional": (0.7, 1.2)},
    "fully_restrained": {"free": (0.8, 1.4), "lateral": (0.7, 1.4), "torsional": (0.6, 0.6),
                         "lateral_torsional": (0.5, 0.5)},
}  # fmt: skip

HK = Source(
    title="Code of Practice for the Structural Use of Steel 2011, Buildings Department, Hong Kong, 8.3.3 and 8.3.4.3",
    license_status="method_cited",
    note="Table 8.1 effective lengths of cantilevers without intermediate restraint, normal and destabilizing "
    "loads, for four support conditions (a) continuous with lateral restraint to the top flange, (b) continuous "
    "with partial torsional restraint, (c) continuous with lateral and torsional restraint, (d) restrained "
    "laterally, torsionally and against rotation on plan) and four tip conditions (free, lateral restraint to the "
    "top flange, torsional restraint, lateral and torsional restraint). 8.3.4.3.1: with a dominant moment at the "
    "tip the effective length is increased by the greater of 30 % of its value or 0.3L. 8.3.3: loads are "
    "destabilizing when applied to the top flange with the load and flange free to move relative to the shear "
    "centre. Read on the PDF published free by the Buildings Department.",
)


def _formula(v, ctx):
    length = v["length"]
    normal, destab = TABLE[v["support"]][v["tip"]]
    factor = destab if v["loading"] == "destabilizing" else normal
    le = factor * length
    increase = 0.0
    if v["tip_moment"] == "dominant":
        increase = max(0.3 * le, 0.3 * length)
    out = {"table_factor": factor, "tip_moment_increase": increase, "effective_length": le + increase}
    if v["radius_minor"] is not None:
        out["slenderness"] = (le + increase) * 1000.0 / v["radius_minor"]
    else:
        out["slenderness"] = None
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cantilever effective length for lateral-torsional buckling (Hong Kong steel code)",
        version="1.0.0",
        summary=(
            "Effective length L_E of a steel cantilever for lateral-torsional buckling from the support and tip "
            "restraint conditions and the loading condition, by table 8.1 of the Hong Kong Code of Practice for the "
            "Structural Use of Steel 2011, with the increase for a dominant tip moment."
        ),
        keywords=(
            "cantilever effective length lateral torsional buckling",
            "cantilever beam LE table",
            "destabilizing load cantilever",
            "悬臂梁 计算长度 侧扭屈曲",
            "悬臂梁 有效长度",
            "悬臂 失稳荷载 有效长度",
        ),
        inputs=(
            Param("length", "Cantilever length L.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param("support", "Restraint at the support.", kind="choice", choices=tuple(TABLE), symbol="support"),
            Param(
                "tip",
                "Restraint at the tip.",
                kind="choice",
                choices=("free", "lateral", "torsional", "lateral_torsional"),
                symbol="tip",
            ),
            Param(
                "loading",
                "Loading condition (8.3.3).",
                kind="choice",
                choices=("normal", "destabilizing"),
                symbol="load",
                required=False,
                default="normal",
                default_reason="Load not on a free top flange.",
            ),
            Param(
                "tip_moment",
                "A dominant moment at the tip.",
                kind="choice",
                choices=("none", "dominant"),
                symbol="M_tip",
                required=False,
                default="none",
                default_reason="Loads along the cantilever.",
            ),
            Param(
                "radius_minor",
                "Minor-axis radius of gyration, for λ = L_E/r_y.",
                unit="mm",
                symbol="r_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("effective_length", "L_E including the tip moment increase.", "m", "L_E"),
            Output("slenderness", "L_E/r_y.", "", "λ"),
            Output("table_factor", "Factor of table 8.1.", "", "k", intermediate=True),
            Output(
                "tip_moment_increase", "max(0.3k·L, 0.3L) for a dominant tip moment.", "m", "ΔL_E", intermediate=True
            ),
        ),  # fmt: skip
        formulas=(
            "L_E = k·L,   k from table 8.1",
            "dominant tip moment:  L_E + max(0.3·k·L, 0.3·L)",
        ),
        assumptions=("The cantilever has no intermediate lateral restraint.",),
        limitations=(
            "Cantilevers with intermediate restraints (8.3.4.3.2), loads applied far above the top flange and the "
            "NCCI SN006 and AISC approaches are not covered.",
        ),
        sources=(HK,),
        related=("mechanical/G-4609", "mechanical/G-3305"),
        formula=_formula,
    )
)
