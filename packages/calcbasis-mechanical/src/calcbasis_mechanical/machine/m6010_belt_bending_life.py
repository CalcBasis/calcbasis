"""mechanical/M-6010 — stresses in a belt and its bending life."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-6010"
LIFE = Source(
    title="Belt stresses and linear damage for the bends of one turn",
    license_status="own_derivation",
    note="Each pulley bends the belt once per turn. The stress there is the pull over the section, plus the pull of the centrifugal force, plus the bending stress E_b·t/(D + t). The damage of all "
    "bends is added up along one S-N line.",
)


def _formula(v, ctx):
    t, speed = v["thickness"], v["belt_speed"]
    area = v["width"] * t
    spin = v["density"] * speed**2 / 1e6
    passes = speed * 1e3 / v["belt_length"]  # turns of the belt per second
    levels = []
    for row in v["pulleys"]:
        pull = row["tension"] or v["tight_tension"]
        if pull > v["tight_tension"] * (1.0 + 1e-9):
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: the tension at a pulley is higher than tight_tension.",
                hint="tight_tension is the highest tension in the belt; give lower ones for the other pulleys.",
            )
        levels.append((pull / area, v["bending_modulus"] * t / (row["diameter"] + t)))
    peaks = [a + spin + b for a, b in levels]
    worst = max(range(len(peaks)), key=lambda j: peaks[j])
    out = {
        "tension_stress": v["tight_tension"] / area,
        "centrifugal_stress": spin,
        "bending_stress": max(b for _, b in levels),
        "maximum_stress": peaks[worst],
        "worst_pulley": worst + 1,
        "turns_per_second": passes,
        "bends_per_second": passes * len(peaks),
        "bending_share": 100.0 * levels[worst][1] / peaks[worst],
    }
    if v["allowable_stress"] is not None:
        out["utilization"] = peaks[worst] / v["allowable_stress"]
        rest = v["allowable_stress"] - levels[worst][0] - spin
        if rest > 0.0:
            smallest = v["bending_modulus"] * t / rest - t
            if smallest > 0.0:
                out["smallest_diameter"] = smallest
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("overstressed", "The highest stress in the belt is above the allowable one.")
    if v["reference_stress"] is not None or v["reference_bends"] is not None:
        need(CALC_ID, v, "the life", "reference_stress", "reference_bends", "life_exponent")
        m, ref = v["life_exponent"], v["reference_stress"]
        harms = [(p / ref) ** m for p in peaks]
        turns = v["reference_bends"] / sum(harms)
        out.update(
            life_turns=turns,
            life=turns / passes / 3600.0,
            worst_share=100.0 * harms[worst] / sum(harms),
            life_without_bends=v["reference_bends"] / len(peaks) / passes / 3600.0,
        )
        if v["wanted_life"] is not None:
            out["load_reserve"] = (out["life"] / v["wanted_life"]) ** (1.0 / m)
            if out["load_reserve"] < 1.0 - 1e-9:
                ctx.warn("life_short", "The belt does not reach the wanted life. Larger pulleys help most.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Belt stress and bending life",
        version="1.0.0",
        summary="Tension, centrifugal and bending stress of a belt on its pulleys, the most stressed point, the bends per second and the life from an S-N line of the belt.",
        keywords=(
            "belt bending stress",
            "belt life",
            "belt fatigue",
            "flat belt stress",
            "belt flex frequency",
            "minimum pulley diameter belt",
            "带的弯曲应力",
            "传动带寿命",
            "皮带疲劳寿命",
            "带的最大应力",
            "弯曲频率",
        ),
        inputs=(
            positive("tight_tension", "Tension on the tight side, without centrifugal force.", "N", "F_1"),
            positive("width", "Width of the belt.", "mm", "b"),
            positive("thickness", "Thickness of the belt.", "mm", "t"),
            positive("bending_modulus", "Modulus of elasticity of the belt in bending.", "MPa", "E_b"),
            positive("belt_speed", "Speed of the belt.", "m/s", "v"),
            positive("belt_length", "Length of the belt.", "mm", "L"),
            Param(
                "density",
                "Density of the belt.",
                unit="kg/m**3",
                symbol="ρ",
                default=1100.0,
                default_reason="rubber and polyamide",
                hard_min=0.0,
            ),
            Param(
                "pulleys",
                "All pulleys and rollers that bend the belt.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    Param(
                        "diameter",
                        "Diameter of the pulley.",
                        unit="mm",
                        symbol="D_j",
                        required=True,
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "tension",
                        "Higher belt tension at this pulley. Left out or 0, it is that of the tight side.",
                        unit="N",
                        symbol="F_j",
                        default=0.0,
                        default_reason="0 stands for the tight side",
                        hard_min=0.0,
                    ),
                ),
            ),
            optional("allowable_stress", "Allowable stress of the belt.", "MPa", "σ_zul"),
            optional("reference_stress", "Stress at a point of the S-N line of the belt.", "MPa", "σ_N"),
            optional("reference_bends", "Bends until failure at this stress.", None, "N_0"),
            Param(
                "life_exponent",
                "Slope exponent of the S-N line, N ~ σ^(−m).",
                symbol="m",
                required=False,
                hard_min=1.0,
                hard_max=30.0,
            ),
            optional("wanted_life", "Wanted life.", "h", "L_w"),
        ),
        outputs=(
            Output("tension_stress", "Stress from the pull on the tight side.", "MPa", "σ_1"),
            Output("centrifugal_stress", "Stress from the centrifugal force.", "MPa", "σ_c"),
            Output("bending_stress", "Largest bending stress.", "MPa", "σ_b"),
            Output("maximum_stress", "Largest stress in the belt.", "MPa", "σ_max"),
            Output("worst_pulley", "Row of the pulley where it occurs.", "1", "j_m"),
            Output("bending_share", "Bending in the largest stress.", "percent", "q_b"),
            Output("utilization", "Largest stress over allowable stress.", "1", "u"),
            Output("smallest_diameter", "Smallest diameter at that place for the allowable stress.", "mm", "D_min"),
            Output("turns_per_second", "Turns of the belt per second.", "Hz", "f"),
            Output("bends_per_second", "Bends per second.", "Hz", "f_b"),
            Output("life", "Running time until failure.", "h", "L_h"),
            Output("life_turns", "Turns of the belt until failure.", "1", "N_u"),
            Output("worst_share", "Share of the worst pulley in the damage.", "percent", "q_D"),
            Output("life_without_bends", "Running time if every bend had the stress of the reference.", "h", "L_r"),
            Output("load_reserve", "Factor on all stresses for the wanted life.", "1", "S_L"),
        ),
        formulas=(
            "σ_1 = F_1/(b·t), σ_c = ρ·v², σ_bj = E_b·t/(D_j + t)",
            "σ_j = F_j/(b·t) + σ_c + σ_bj, σ_max = max σ_j",
            "f = v/L, f_b = z·f with z pulleys, D_min = E_b·t/(σ_zul − F_j/(b·t) − σ_c) − t",
            "N_u = N_0/Σ(σ_j/σ_N)^m, L_h = N_u/f",
            "S_L = (L_h/L_w)^(1/m)",
        ),
        assumptions=(
            "The belt is flat, bends about its middle and has one modulus over the thickness.",
            "The damage adds up linearly, and the S-N line of the belt holds for the largest stress of each bend.",
        ),
        limitations=(
            "The modulus and the S-N line must come from the belt maker or from tests; they differ between belts by a multiple.",
            "Many bends per second heat the belt. This heat, oil, slip and pulleys that are out of line often end the life of a belt before fatigue does.",
            "Bends to the other side do more harm than counted here.",
        ),
        sources=(LIFE,),
        related=("mechanical/M-6003", "mechanical/M-6005", "mechanical/M-6004"),
        formula=_formula,
    )
)
