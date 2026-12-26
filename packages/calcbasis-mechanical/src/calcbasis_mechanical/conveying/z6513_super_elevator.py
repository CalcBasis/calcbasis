"""mechanical/Z-6513 — super capacity bucket elevator: flow and chain pull (IS 12941)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SUPER_BUCKETS, SUPER_ELEVATOR, G, scope_error

CALC_ID = "mechanical/Z-6513"


def _formula(v, ctx):
    litres, mass, gap, wheel, lump = SUPER_BUCKETS[v["bucket"]]
    if v["filling"] > 0.75 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the code allows a filling of 0.75 at the most.", "Take a larger bucket.")
    if v["impact_factor"] < 0.5 * (1.0 - 1e-9):
        raise scope_error(CALC_ID, "the code asks for an impact factor of at least 0.5.", "Raise impact_factor.")
    lift, speed = v["lift"], v["speed"]
    goods = litres * v["bulk_density"] / 1000.0 / gap  # kg/m with full buckets
    chain, buckets, stuff = G * lift * v["chain_mass"], G * lift * mass / gap, G * lift * goods
    dig = 12.0 * G * goods * v["impact_factor"] * wheel
    total = chain + buckets + stuff + dig + G * v["take_up_mass"] / 2.0
    out = {
        "capacity": 3.6 * v["filling"] * goods * speed,
        "chain_pull": total,
        "design_load": total / 2.0 * v["service_factor"],
        "chain_part": chain,
        "bucket_part": buckets,
        "material_part": stuff,
        "pick_up_part": dig,
        "lift_power": v["filling"] * (stuff + dig) * speed / 1000.0,
        "allowed_lump": lump,
        "bucket_volume": litres,
        "bucket_mass": mass,
        "bucket_spacing": 1000.0 * gap,
        "boot_wheel": 1000.0 * wheel,
    }
    if v["efficiency"] is not None:
        out["motor_power"] = out["lift_power"] / v["efficiency"]
    if not 0.9 * 0.61 * (1.0 - 1e-6) <= speed <= 1.1 * 0.61 * (1.0 + 1e-6):
        ctx.warn(
            "speed_unusual",
            "The code recommends 0.61 m/s, a tenth less for abrasive and a tenth more for smooth material.",
        )
    if v["largest_lump"] is not None and v["largest_lump"] > lump * (1.0 + 1e-9):
        ctx.warn("lump_too_large", "The lumps are larger than table 2 allows for this bucket.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Super capacity bucket elevator: flow and chain pull (IS 12941)",
        version="1.0.0",
        summary="Flow, chain pull and design load per strand of an elevator with large buckets between two chains, for the ten bucket sizes of the Indian code, with its check of filling, speed and lump size.",
        keywords=(
            "super capacity elevator",
            "continuous bucket elevator",
            "double strand chain",
            "IS 12941",
            "大容量斗提机",
            "双链斗式提升机",
            "板链斗提",
            "连续料斗",
        ),
        inputs=(
            Param(
                "bucket",
                "Length and projection of the bucket in millimetres.",
                kind="choice",
                choices=(
                    "405x325",
                    "510x325",
                    "610x325",
                    "760x325",
                    "915x325",
                    "610x455",
                    "760x455",
                    "915x455",
                    "1065x455",
                    "1220x455",
                ),
            ),
            Param(
                "filling",
                "Filling of the buckets, not above 0.75.",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "speed",
                "Speed of the chain.",
                unit="m/s",
                symbol="V",
                required=False,
                default=0.61,
                default_reason="table 2 of the code, for mildly abrasive material",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("lift", "Lift of the elevator.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "chain_mass",
                "Mass per length of both chain strands with attachments.",
                unit="kg/m",
                symbol="W_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "impact_factor",
                "Impact factor of the pick-up, at least 0.5.",
                symbol="ζ",
                required=False,
                default=0.5,
                default_reason="least value of the code",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("take_up_mass", "Mass of the take-up with its added weights.", unit="kg", symbol="P_t", hard_min=0.0),
            Param("service_factor", "Service factor of the chain.", symbol="SF", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "largest_lump",
                "Largest lump of a material of even size.",
                unit="mm",
                symbol="a_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency of the drive.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("capacity", "Flow.", "t/h", "T"),
            Output("chain_pull", "Pull of both strands at the head, given in newton.", "N", "P_to"),
            Output("design_load", "Design load per strand.", "N", "P_D"),
            Output("chain_part", "Part of the chain in the pull.", "N", "P_c"),
            Output("bucket_part", "Part of the buckets.", "N", "P_b"),
            Output("material_part", "Part of the material, with buckets full to the brim.", "N", "P_m"),
            Output("pick_up_part", "Part of the pick-up at the boot.", "N", "P_d"),
            Output("lift_power", "Power for the lift and the pick-up with the real filling.", "kW", "P_h"),
            Output("motor_power", "Motor power for this.", "kW", "P_M"),
            Output("allowed_lump", "Largest lump of an even size after table 2.", "mm", "a_zul"),
            Output("bucket_volume", "Volume of a full bucket, table 2.", "L", "C"),
            Output("bucket_mass", "Mass of a bucket, table 2.", "kg", "W_b"),
            Output("bucket_spacing", "Distance of the buckets, table 2.", "mm", "S"),
            Output("boot_wheel", "Pitch diameter of the boot wheel, table 2.", "mm", "D_b"),
        ),
        formulas=(
            "T = 3.6·F·C·ρ·V/(1000·S)",
            "P_to = P_c + P_b + P_m + P_d + g·P_t/2, P_D = P_to·SF/2",
            "P_c = g·H·W_c, P_b = g·H·W_b/S",
            "P_m = g·H·C·ρ/(1000·S), P_d = 12·g·C·ρ·ζ·D_b/(1000·S)",
        ),
        assumptions=(
            "The buckets hang end to end between two strands of chain, and the elevator stands upright.",
            "As in the code, the chain is checked with buckets full to the brim, and the flow with the real filling.",
        ),
        limitations=(
            "The code writes forces in kilograms. They are turned into newtons here with 9.80665 m/s².",
            "The code has no formula for the power. The power given here is lift and pick-up only.",
        ),
        sources=(SUPER_ELEVATOR,),
        related=(
            "mechanical/Z-6501",
            "mechanical/Z-6503",
            "mechanical/Z-6504",
            "mechanical/Z-6507",
        ),
        formula=_formula,
    )
)
