"""mechanical/K-1102 — vertical dynamic factors of ISO 8686-1: own weight, hoisting, sudden release."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import GRAVITY, OLD_ISO, optional_zero, positive

CALC_ID = "mechanical/K-1102"
CLASSES = {"HC1": (0.2, 1.00, 1.3), "HC2": (0.4, 1.05, 1.6), "HC3": (0.6, 1.10, 1.9), "HC4": (0.8, 1.15, 2.2)}


def _formula(v, ctx):
    rise, least, top = CLASSES[v["hoist_class"]]
    lift = min(least + rise * max(v["hoist_speed"] - 0.2, 0.0), top)
    load, own = v["load_mass"] * GRAVITY, v["crane_mass"] * GRAVITY
    share = v["vibration_share"]
    out = {
        "own_factor_high": 1.0 + share,
        "own_factor_low": 1.0 - share,
        "hoist_factor": lift,
        "hoist_force": lift * load,
        "force_down": lift * load + (1.0 + share) * own,
    }
    if v["released_mass"] > 0.0:
        part = v["released_mass"] / v["load_mass"]
        back = 0.5 if v["release"] == "slow" else 1.0
        out["release_factor"] = 1.0 - part * (1.0 + back)
        out["release_force"] = out["release_factor"] * load
        out["force_after_release"] = out["release_force"] + (1.0 - share) * own
        if part > 1.0:
            ctx.warn("too_much_released", "The released mass is larger than the load. Check both numbers.")
        elif out["release_factor"] < 0.0:
            ctx.warn(
                "pulls_up", "The crane springs back so far that the rope force pulls up. Check tipping to the rear."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hoisting and release factors of a crane (ISO 8686-1)",
        version="1.0.0",
        summary="Dynamic factors for the self weight of a crane, for lifting a load off the ground by hoisting class and speed, and for a load that is suddenly dropped, by ISO 8686-1:1989.",
        keywords=(
            "ISO 8686-1 dynamic factor phi2",
            "hoisting class HC1 HC4 dynamic factor",
            "grab crane drops its load shock",
            "起升动载系数 φ2 起升状态级别",
            "抓斗起重机 突然卸载 反弹力",
            "起升冲击系数 φ1",
        ),
        inputs=(
            Param(
                "hoist_class",
                "Hoisting class, from HC1 for soft cranes to HC4 for stiff cranes with rough lifts.",
                kind="choice",
                choices=("HC1", "HC2", "HC3", "HC4"),
                symbol="class",
            ),
            Param(
                "hoist_speed",
                "Steady hoisting speed at the moment the load leaves the ground.",
                unit="m/s",
                symbol="v_h",
                hard_min=0.0,
                hard_max=10.0,
            ),
            positive("load_mass", "Hoisted load with lifting gear.", "t", "m"),
            optional_zero("crane_mass", "Mass of the crane part that you check.", "t", "m_G", "load only"),
            Param(
                "vibration_share",
                "Vibration of the self weight, 0 to 0.1.",
                symbol="α",
                default=0.1,
                default_reason="upper value of clause 6.1.1",
                hard_min=0.0,
                hard_max=0.1,
            ),
            optional_zero("released_mass", "Part of the load that is dropped.", "t", "Δm", "nothing is dropped"),
            Param(
                "release",
                "slow: grab or similar. fast: magnet or similar.",
                kind="choice",
                choices=("slow", "fast"),
                symbol="release",
                default="fast",
                default_reason="larger rebound",
            ),
        ),
        outputs=(
            Output("hoist_factor", "Factor for the hoisted load.", "1", "φ_2"),
            Output("own_factor_high", "Factor for self weight that adds to the load.", "1", "φ_1+"),
            Output("own_factor_low", "Factor for self weight that relieves.", "1", "φ_1-"),
            Output("hoist_force", "Force of the load with its factor.", "kN", "F_2"),
            Output("force_down", "Largest force of load and crane part.", "kN", "F"),
            Output("release_factor", "Factor for the load after the drop. Negative: it pulls up.", "1", "φ_3"),
            Output("release_force", "Force of the load at the rebound.", "kN", "F_3"),
            Output("force_after_release", "This force with the self weight of the crane part.", "kN", "F_min"),
        ),
        formulas=(
            "φ_1 = 1 ± α, 0 ≤ α ≤ 0.1",
            "φ_2 = φ_2min + β_2·(v_h − 0.2) ≤ φ_2max, φ_2 = φ_2min for v_h ≤ 0.2 m/s",
            "β_2 = 0.2, 0.4, 0.6, 0.8; φ_2min = 1.00, 1.05, 1.10, 1.15; φ_2max = 1.3, 1.6, 1.9, 2.2 (HC1 to HC4)",
            "φ_3 = 1 − (Δm/m)·(1 + β_3), β_3 = 0.5 (slow), 1.0 (fast)",
            "F_2 = φ_2·m·g, F = F_2 + (1 + α)·m_G·g, F_3 = φ_3·m·g, F_min = F_3 + (1 − α)·m_G·g",
        ),
        assumptions=(
            "v_h is in m/s in the formula.",
            "Load and crane part reach their largest values at the same time.",
        ),
        limitations=(
            OLD_ISO,
            "The newer edition of this standard uses other rules for the hoisting factor. Do not mix the two.",
            "With a creep speed or stepless control the speed at lift-off can be lower than the full speed. Ask the maker.",
            "A calculation with masses and springs gives a closer value. See the page for lifting off the ground.",
        ),
        sources=(
            Source(
                title="ISO 8686-1:1989, Cranes: Design principles for loads and load combinations, Part 1: General",
                publisher="International Organization for Standardization",
                license_status="method_cited",
                year=1989,
                section="clauses 6.1.1 and 6.1.2, table 2",
                url="https://archive.org/details/gov.in.is.iso.8686.1.1989",
                note="Factors for self weight, hoisting and release. Read as machine text in the identical Indian Standard.",
            ),
        ),
        related=("mechanical/K-1110", "mechanical/K-1104", "mechanical/K-1504", "mechanical/K-1108"),
        formula=_formula,
    )
)
