"""mechanical/G-7788 — load combinations of nuclear facilities, ANSI/AISC N690-24 section NB2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7788"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# factors in the order of the standard: D, F, R_o, L, H, roof (L_r, S or R), T_o, C, W, E_o, E_s, W_t, P_a, R_a and T_a, Y
LRFD = (
    (1.4, 1.4, 1.4, 0.0, 0.0, 0.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    (1.2, 1.2, 1.2, 1.6, 1.6, 0.5, 1.2, 1.4, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    (1.2, 1.2, 1.2, 0.8, 0.8, 1.6, 1.2, 1.4, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    (1.2, 1.2, 1.2, 0.8, 1.6, 0.5, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    (1.2, 1.2, 1.2, 0.8, 1.6, 0.2, 1.0, 1.0, 0.0, 1.6, 0.0, 0.0, 0.0, 0.0, 0.0),
    (1.0, 1.0, 1.0, 0.8, 1.0, 0.0, 1.0, 1.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0),
    (1.0, 1.0, 1.0, 0.8, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0),
    (1.0, 1.0, 0.0, 0.8, 1.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.2, 1.0, 0.0),
    (1.0, 1.0, 0.0, 0.8, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.7, 0.0, 1.0, 1.0, 1.0),
)
ASD = (
    (1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    (1.0, 1.0, 1.0, 0.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    (1.0, 1.0, 0.0, 0.75, 0.75, 0.75, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    (1.0, 1.0, 1.0, 0.75, 0.75, 0.75, 1.0, 1.0, 0.6, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    (1.0, 1.0, 1.0, 0.75, 0.75, 0.75, 1.0, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0),
    (1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 1.0, 1.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0),
    (1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0),
    (1.0, 1.0, 0.0, 1.0, 1.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 0.0),
    (1.0, 1.0, 0.0, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.7, 0.0, 1.0, 1.0, 1.0),
)


def _formula(v, ctx):
    asd = v["design_method"] == "ASD"
    table, start = (ASD, 10) if asd else (LRFD, 1)
    if not any(x for x in v.values() if isinstance(x, float)):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: no load is entered. No result is returned.",
            hint="Enter the effect of each load on the member.",
        )
    roof = [v["roof_live"], v["snow"], v["rain"]]
    shaking = [abs(v[n]) for n in ("wind", "operating_earthquake", "shutdown_earthquake", "tornado")]

    def total(row, side, with_break):
        # side +1: largest value, -1: smallest value. Each passing load only counts if it adds to that side.
        dead = 0.0
        for factor, load in ((row[0], v["dead"]), (row[1], v["fluid"])):
            against = load * side < 0.0
            dead += load * ((0.60 if asd else 0.90 * factor) if against else factor)
        loads = [
            (row[2], v["operating_pipe"]),
            (row[3], v["live"]),
            (row[4], v["soil"]),
            (row[5], side * max(side * r for r in roof)),
            (row[6], v["operating_thermal"]),
            (row[7], v["crane"]),
        ]
        loads += [(f, side * x) for f, x in zip(row[8:12], shaking, strict=True)]
        loads += [(row[12], v["accident_pressure"]), (row[13], v["accident_pipe"]), (row[13], v["accident_thermal"])]
        if with_break:
            loads += [(row[14], v[n]) for n in ("break_reaction", "break_jet", "break_missile")]
        return dead + sum(f * x for f, x in loads if x * side > 0.0)

    out, high, low = {}, [], []
    raised = 1.6 if v["action"] == "bending_or_compression" else 1.5
    for i, row in enumerate(table):
        large, small = total(row, 1.0, True), total(row, -1.0, True)
        out[f"largest_{i + 1}"], out[f"smallest_{i + 1}"] = large, small
        level = raised if asd and i >= 5 else 1.0
        high.append(large / level)
        low.append(small / level)
    out["largest"], out["smallest"] = max(high), min(low)
    out["largest_number"], out["smallest_number"] = (
        float(start + high.index(max(high))),
        float(start + low.index(min(low))),
    )
    out["largest_without_break"], out["smallest_without_break"] = (
        total(table[8], 1.0, False),
        total(table[8], -1.0, False),
    )
    if out["largest"] > 0.0 > out["smallest"]:
        ctx.warn("sign_changes", "The force changes its sign. Check the member and its joints for both values.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Load combinations for safety-related steel structures in nuclear facilities (AISC N690-24)",
        version="1.0.0",
        summary="Largest and smallest force in a member from the nine LRFD or nine ASD load combinations for safety-related nuclear steel structures, with earthquake, tornado and pipe break accident loads.",
        keywords=(
            "AISC N690",
            "nuclear facility steel structure",
            "核设施 钢结构 AISC N690",
            "nuclear load combinations",
            "NB2 load combinations",
            "safe shutdown earthquake combination",
            "operating basis earthquake combination",
            "pipe break accident load combination",
            "tornado load combination nuclear",
            "核电 荷载组合",
            "安全停堆地震 组合",
            "运行基准地震 组合",
            "事故压力 荷载组合",
            "核安全相关 钢结构",
        ),
        inputs=(
            Param("dead", "Dead load.", unit="kN", symbol="D", default=0.0, default_reason="Load not present."),
            Param("live", "Live load.", unit="kN", symbol="L", default=0.0, default_reason="Load not present."),
            Param(
                "roof_live", "Roof live load.", unit="kN", symbol="L_r", default=0.0, default_reason="Load not present."
            ),
            Param(
                "snow",
                "Snow load for risk category IV.",
                unit="kN",
                symbol="S",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param("rain", "Rain load.", unit="kN", symbol="R", default=0.0, default_reason="Load not present."),
            Param(
                "crane",
                "Rated capacity of the crane, with the forces from its movement.",
                unit="kN",
                symbol="C",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "fluid",
                "Fluids with known density and height.",
                unit="kN",
                symbol="F",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "soil",
                "Soil, water in soil or bulk material.",
                unit="kN",
                symbol="H",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "operating_thermal",
                "Thermal effects in operation.",
                unit="kN",
                symbol="T_o",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "operating_pipe",
                "Pipe reactions in operation.",
                unit="kN",
                symbol="R_o",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "wind",
                "Wind load for risk category IV. Counted in both directions.",
                unit="kN",
                symbol="W",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "operating_earthquake",
                "Operating basis earthquake. Counted in both directions. Leave out when it is not part of the design basis.",
                unit="kN",
                symbol="E_o",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "shutdown_earthquake",
                "Safe shutdown earthquake. Counted in both directions.",
                unit="kN",
                symbol="E_s",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "tornado",
                "Design tornado with its missiles. Counted in both directions.",
                unit="kN",
                symbol="W_t",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "accident_pressure",
                "Pressure in a pipe break accident.",
                unit="kN",
                symbol="P_a",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "accident_pipe",
                "Pipe and equipment reactions in the accident, with those in operation.",
                unit="kN",
                symbol="R_a",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "accident_thermal",
                "Thermal loads in the accident, with those in operation.",
                unit="kN",
                symbol="T_a",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "break_reaction",
                "Reaction of the broken pipe.",
                unit="kN",
                symbol="Y_r",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "break_jet",
                "Jet from the broken pipe.",
                unit="kN",
                symbol="Y_j",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "break_missile",
                "Missile impact from the accident, such as pipe whip.",
                unit="kN",
                symbol="Y_m",
                default=0.0,
                default_reason="Load not present.",
            ),
            Param(
                "design_method",
                "LRFD or ASD. The forces must be of this method.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Common in new designs.",
            ),
            Param(
                "action",
                "For ASD: the allowable strength may be 1.6 times higher in combinations 15 to 18, but only 1.5 times for axial tension or shear.",
                kind="choice",
                choices=("bending_or_compression", "tension_or_shear"),
                default="tension_or_shear",
                default_reason="Safe side.",
            ),
        ),
        outputs=(
            Output(
                "largest",
                "Largest force. For ASD, combinations 15 to 18 are divided by the higher allowable strength.",
                "kN",
                "N_max",
            ),
            Output(
                "largest_number",
                "Number of its combination, NB2-1 to NB2-9 for LRFD, NB2-10 to NB2-18 for ASD.",
                "1",
                "i_max",
            ),
            Output("smallest", "Smallest force, for uplift or a change of sign.", "kN", "N_min"),
            Output("smallest_number", "Number of its combination.", "1", "i_min"),
            Output(
                "largest_without_break",
                "Last combination without the loads of the broken pipe, largest value. It must be satisfied first.",
                "kN",
                "N_9a",
            ),
            Output("smallest_without_break", "The same, smallest value.", "kN", "N_9b"),
            Output("largest_1", "Combination 1 of the method, largest value.", "kN", "X_1", intermediate=True),
            Output("largest_2", "Combination 2 of the method, largest value.", "kN", "X_2", intermediate=True),
            Output("largest_3", "Combination 3 of the method, largest value.", "kN", "X_3", intermediate=True),
            Output("largest_4", "Combination 4 of the method, largest value.", "kN", "X_4", intermediate=True),
            Output("largest_5", "Combination 5 of the method, largest value.", "kN", "X_5", intermediate=True),
            Output("largest_6", "Combination 6 of the method, largest value.", "kN", "X_6", intermediate=True),
            Output("largest_7", "Combination 7 of the method, largest value.", "kN", "X_7", intermediate=True),
            Output("largest_8", "Combination 8 of the method, largest value.", "kN", "X_8", intermediate=True),
            Output("largest_9", "Combination 9 of the method, largest value.", "kN", "X_9", intermediate=True),
            Output("smallest_1", "Combination 1 of the method, smallest value.", "kN", "Z_1", intermediate=True),
            Output("smallest_2", "Combination 2 of the method, smallest value.", "kN", "Z_2", intermediate=True),
            Output("smallest_3", "Combination 3 of the method, smallest value.", "kN", "Z_3", intermediate=True),
            Output("smallest_4", "Combination 4 of the method, smallest value.", "kN", "Z_4", intermediate=True),
            Output("smallest_5", "Combination 5 of the method, smallest value.", "kN", "Z_5", intermediate=True),
            Output("smallest_6", "Combination 6 of the method, smallest value.", "kN", "Z_6", intermediate=True),
            Output("smallest_7", "Combination 7 of the method, smallest value.", "kN", "Z_7", intermediate=True),
            Output("smallest_8", "Combination 8 of the method, smallest value.", "kN", "Z_8", intermediate=True),
            Output("smallest_9", "Combination 9 of the method, smallest value.", "kN", "Z_9", intermediate=True),
        ),
        formulas=(
            "Q = max(L_r, S, R), Y = Y_r + Y_j + Y_m",
            "NB2-1: 1.4·(D + R_o + F) + T_o + C",
            "NB2-2: 1.2·(D + R_o + F) + 1.6·(L + H) + 0.5·Q + 1.2·T_o + 1.4·C",
            "NB2-3: 1.2·(D + R_o + F) + 1.6·Q + 0.8·(L + H) + 1.2·T_o + 1.4·C",
            "NB2-4: 1.2·(D + F + R_o) + W + 0.8·L + 1.6·H + 0.5·Q + T_o + C",
            "NB2-5: 1.2·(D + F + R_o) + 1.6·E_o + 0.8·L + 1.6·H + 0.2·Q + T_o + C",
            "NB2-6: D + 0.8·L + C + T_o + R_o + E_s + F + H",
            "NB2-7: D + 0.8·L + T_o + R_o + W_t + F + H",
            "NB2-8: D + 0.8·L + C + 1.2·P_a + R_a + T_a + F + H",
            "NB2-9: D + 0.8·L + P_a + R_a + T_a + Y + 0.7·E_s + F + H",
            "NB2-10: D + L + R_o + F + H + T_o + C",
            "NB2-11: D + Q + R_o + F + H + T_o + C",
            "NB2-12: D + F + 0.75·(L + H + Q) + T_o + C",
            "NB2-13: D + R_o + F + 0.6·W + 0.75·(L + H + Q) + C + T_o",
            "NB2-14: D + R_o + F + E_o + 0.75·(L + H + Q) + C + T_o",
            "NB2-15: D + L + C + R_o + T_o + E_s + F + H",
            "NB2-16: D + L + R_o + T_o + W_t + F + H",
            "NB2-17: D + L + C + P_a + R_a + T_a + F + H",
            "NB2-18: D + L + P_a + R_a + T_a + Y + 0.7·E_s + F + H",
            "D or F that stabilizes: 0.90 of its factor (LRFD), 0.60 (ASD)",
        ),
        assumptions=(
            "Every load except D and F is left out where it would reduce the result, because the loads need not act together.",
            "Each value is the effect of one load on the same force of the same member. For moments or stresses use the same numbers in kN.",
            "Wind, tornado and earthquake act in both directions with the same size.",
        ),
        limitations=(
            "Dynamic load factors for the accident loads must already be in the values.",
            "The crane may be left out with the safe shutdown earthquake when both together are less likely than 1 in a million.",
            "Forces of members with second-order effects cannot be added. Analyze each combination instead.",
            "Hydrodynamic loads from a loss of coolant are not in the list. Add them to the accident loads.",
            "The licensing basis of the plant can ask for other combinations.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC N690-24, Specification for Safety-Related Steel Structures for Nuclear Facilities, October 4, 2024",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section NB2, equations NB2-1 to NB2-18, sections NB2.5d and NB2.6d",
                note="Loads, LRFD and ASD combinations, stabilizing dead load and higher allowable strength. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-1001",
            "mechanical/G-7785",
            "mechanical/G-7786",
        ),
        formula=_formula,
    )
)
