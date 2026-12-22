"""mechanical/L-7001 — ground type, EN 1998-1 3.1.2 and Table 3.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_seismic import en1998_1

CALC_ID = "mechanical/L-7001"

NAMES = ("A", "B", "C", "D", "E", "S1", "S2")


def _formula(v, ctx):
    out = {}
    if v["special_soil"] != "none":
        index = 5 if v["special_soil"] == "soft_plastic_clay" else 6
        ctx.warn("special_study", "Ground type S1 or S2: a special study must define the seismic action.")
    elif v["layers"]:
        layers = [(r["thickness"], r["shear_wave_velocity"]) for r in v["layers"]]
        total = sum(h for h, _ in layers)
        if total < 30.0 * (1 - 1e-9):
            if layers[-1][1] <= 800.0:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the layers reach only {total:.3g} m; 30 m are needed.",
                    hint="Add layers, or end with rock above 800 m/s.",
                )
            layers[-1] = (layers[-1][0] + 30.0 - total, layers[-1][1])
        rest, time = 30.0, 0.0
        for h, speed in layers:
            part = min(h, rest)
            time += part / speed
            rest -= part
        velocity = 30.0 / time
        out["average_velocity"] = velocity
        cover = slow = 0.0
        for h, speed in layers:
            if speed > 800.0:
                break
            cover += h
            slow += h / speed
        else:
            cover = 0.0
        index = _by_value(velocity, 800.0, 360.0, 180.0)
        if 5.0 <= cover <= 20.0 and cover / slow <= 360.0:
            index = 4
        elif index == 0 and cover > 5.0:
            index = 1
            ctx.warn("weak_cover", "More than 5 m of weaker material lies on the rock: not type A.")
    else:
        given = [n for n in ("average_velocity", "spt_blow_count", "undrained_strength") if v[n] is not None]
        if not given:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give layers, average_velocity, spt_blow_count or undrained_strength.",
                hint="The shear wave velocity has priority.",
            )
        if given[0] == "average_velocity":
            index = _by_value(v["average_velocity"], 800.0, 360.0, 180.0)
            out["average_velocity"] = v["average_velocity"]
        elif given[0] == "spt_blow_count":
            index = 1 + _by_value(v["spt_blow_count"], 50.0, 15.0, 0.0)
        else:
            index = 1 + _by_value(v["undrained_strength"], 250.0, 70.0, 0.0)
    ctx.warn("ground_type", f"Ground type {NAMES[index]}.")
    return {"ground_type_index": index, **out}


def _by_value(x: float, first: float, second: float, third: float) -> int:
    if x > first:
        return 0
    if x >= second:
        return 1
    return 2 if x >= third else 3


register(
    Calculation(
        id=CALC_ID,
        name="Ground type from a soil profile (EN 1998-1)",
        version="1.0.0",
        summary="Ground type A to E, S1 or S2 of Eurocode 8 from the average shear wave velocity of the top 30 m, the blow count or the undrained strength, by EN 1998-1 3.1.2.",
        keywords=(
            "EN 1998-1",
            "Eurocode 8",
            "ground type",
            "soil class",
            "vs30",
            "shear wave velocity",
            "site class",
            "欧标场地类别",
            "场地类别 A B C D E",
            "30 m 平均剪切波速",
            "等效剪切波速",
        ),
        inputs=(
            Param(
                "layers",
                "Soil layers from the surface down to at least 30 m, or down to rock above 800 m/s.",
                kind="table",
                fields=(
                    Param("thickness", "Thickness.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "shear_wave_velocity",
                        "Shear wave velocity.",
                        unit="m/s",
                        symbol="v",
                        hard_max=6000.0,
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=100,
                required=False,
            ),
            Param(
                "average_velocity",
                "Average shear wave velocity of the top 30 m, when no layers are given.",
                unit="m/s",
                symbol="v_s,30",
                required=False,
                hard_max=6000.0,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spt_blow_count",
                "Blow count of the standard penetration test for 30 cm, when no velocity is known.",
                symbol="N_SPT",
                required=False,
                hard_min=0.0,
                hard_max=500.0,
            ),
            Param(
                "undrained_strength",
                "Undrained shear strength, when neither is known.",
                unit="kPa",
                symbol="c_u",
                required=False,
                hard_min=0.0,
                hard_max=5000.0,
            ),
            Param(
                "special_soil",
                "soft_plastic_clay: a layer of at least 10 m of soft clay or silt with plasticity index above 40 and high water content (S1); liquefiable_or_sensitive (S2).",
                kind="choice",
                choices=("none", "soft_plastic_clay", "liquefiable_or_sensitive"),
                default="none",
                default_reason="Must be checked by the ground investigation.",
            ),
        ),
        outputs=(
            Output("ground_type_index", "0 = A, 1 = B, 2 = C, 3 = D, 4 = E, 5 = S1, 6 = S2.", "1", "type"),
            Output("average_velocity", "Average shear wave velocity of the top 30 m.", "m/s", "v_s,30"),
        ),
        formulas=(
            "v_s,30 = 30/Σ(h_i/v_i)",
            "A: v_s,30 > 800; B: 360 to 800; C: 180 to 360; D: < 180 m/s",
            "N_SPT: B > 50, C 15 to 50, D < 15; c_u: B > 250, C 70 to 250, D < 70 kPa",
            "E: 5 to 20 m with v_s ≤ 360 m/s on ground with v_s > 800 m/s",
        ),
        assumptions=(
            "A value on a limit belongs to the type whose range names it: 800 and 360 m/s to B, 180 m/s to C.",
            "Below the last layer above 800 m/s the rock continues to 30 m.",
            "Type E is tested with the average velocity of the layers above the rock.",
        ),
        limitations=(
            "The words of Table 3.1 on the kind of deposit must also be checked.",
            "The National Annex can use a scheme that includes the deep geology.",
        ),
        sources=(
            en1998_1(
                "3.1.2, Table 3.1 and expression (3.1)",
                "Limits of v_s,30, N_SPT and c_u; at most 5 m of weaker material for type A; type E for about 5 m to 20 m of alluvium.",
            ),
        ),
        related=(
            "mechanical/L-7003",
            "mechanical/L-8002",
        ),
        formula=_formula,
    )
)
