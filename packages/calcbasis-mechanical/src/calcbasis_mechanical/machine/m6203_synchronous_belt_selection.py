"""mechanical/M-6203 — power rating and width of a synchronous belt (ISO 5295)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import bisect, optional

CALC_ID = "mechanical/M-6203"
ISO_5295 = Source(
    title="ISO 5295:2017, Synchronous belts - Calculation of power rating and drive centre distance",
    publisher="ISO, 2017",
    license_status="cite_only",
    section="clauses 5, 6, 9 and 10",
    url="https://cdn.standards.iteh.ai/samples/70626/ec7f1c0dbaa943458b162687d54a27ef/ISO-5295-2017.pdf",
    note="Read in the public preview: base rating, teeth in mesh factor and width factor. The table of the base widths is not reproduced; the "
    "allowable tensions belong to the belt standards or the belt maker.",
)


def _formula(v, ctx):
    teeth = whole(CALC_ID, v["small_teeth"], "the number of teeth of the small pulley", 6)
    speed = v["pitch"] * teeth * v["small_speed"] / 60e3
    mesh = math.floor(v["teeth_in_mesh"] + 1e-9)
    if mesh < 2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: only {v['teeth_in_mesh']:g} teeth are in mesh.",
            hint="At least 6 teeth in mesh carry fully; use a larger pulley or a longer centre distance (mechanical/M-6202).",
        )
    grip = 1.0 if mesh >= 6 else 1.0 - 0.2 * (6 - mesh)
    allow, mass, base = v["allowable_tension"], v["mass_per_length"], v["base_width"]
    flung = mass * speed**2
    design = v["power"] * v["service_factor"]

    def rating(width: float) -> float:
        share = width / base
        return (grip * share**1.14 * allow - share * flung) * speed / 1e3

    out = {
        "belt_speed": speed,
        "mesh_factor": grip,
        "design_power": design,
        "base_power": (allow - flung) * speed / 1e3,
        "effective_pull": 1e3 * design / speed,
        "centrifugal_tension": flung,
    }
    if grip <= 0.0 or allow <= flung:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the belt has no tension left to pull with at {speed:.4g} m/s and {mesh} teeth in mesh.",
            hint="Use a lower speed, a smaller pitch or more teeth in mesh.",
        )
    if rating(base) >= design:
        out["required_width"] = bisect(lambda b: rating(b) - design, base * 1e-4, base)
    else:
        ctx.warn(
            "wider_than_base",
            f"Even the widest belt of this pitch, {base:g} mm, carries only {rating(base):.4g} kW. Use a larger pitch or pulley.",
        )
    width = v["belt_width"]
    if width is not None:
        if width > base * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the belt is wider than the base width of {base:g} mm.",
                hint="base_width is the width of the widest standard belt of the pitch, to which the allowable tension belongs.",
            )
        out["width_factor"] = (width / base) ** 1.14
        out["rated_power"] = rating(width)
        out["utilization"] = 100.0 * design / rating(width) if rating(width) > 0.0 else math.inf
        if rating(width) <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a belt {width:g} mm wide has no power left at this speed.",
                hint="Use a wider belt.",
            )
        if rating(width) < design * (1.0 - 1e-9):
            ctx.warn(
                "belt_too_narrow", f"The belt carries {rating(width):.4g} kW, less than the {design:.4g} kW needed."
            )
    if mesh < 6:
        ctx.warn("few_teeth", f"Only {mesh} teeth are in mesh; each tooth below 6 takes 20 % off the rating.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Synchronous belt power rating and width (ISO 5295)",
        version="1.0.0",
        summary="Power that a timing belt of a given width carries and the width needed for a power, from the allowable tension of the pitch, the belt "
        "speed and the teeth in mesh, by ISO 5295.",
        keywords=(
            "synchronous belt selection",
            "timing belt power rating",
            "timing belt width",
            "teeth in mesh factor",
            "ISO 5295",
            "同步带选型",
            "同步带额定功率",
            "同步带宽度",
            "啮合齿数系数",
            "带宽系数",
        ),
        inputs=(
            positive("power", "Power to transmit.", "kW", "P_n"),
            Param(
                "service_factor",
                "Service factor for the kind of drive and machine and the hours per day.",
                symbol="K",
                default=1.0,
                default_reason="power already includes it",
                hard_min=1.0,
            ),
            positive("pitch", "Pitch of the belt.", "mm", "p"),
            positive("small_teeth", "Number of teeth of the small pulley.", None, "z_1"),
            positive("small_speed", "Speed of the small pulley.", "rpm", "n_1"),
            positive("teeth_in_mesh", "Teeth of the small pulley in mesh, from mechanical/M-6202.", None, "z_m"),
            positive("allowable_tension", "Allowable working tension of a belt with the base width.", "N", "T_a"),
            positive("mass_per_length", "Mass per length of a belt with the base width.", "kg/m", "m"),
            positive("base_width", "Base width: that of the widest standard belt of this pitch.", "mm", "b_so"),
            optional("belt_width", "Width of the belt to be checked.", "mm", "b_s"),
        ),
        outputs=(
            Output("required_width", "Smallest belt width for the power.", "mm", "b_min"),
            Output("rated_power", "Power that the belt of the given width carries.", "kW", "P"),
            Output("utilization", "Design power over rated power.", "percent", "u"),
            Output("base_power", "Power of a belt with the base width and 6 teeth in mesh.", "kW", "P_0"),
            Output("design_power", "Power with the service factor.", "kW", "P_d"),
            Output("mesh_factor", "Factor for the teeth in mesh.", "1", "k_z"),
            Output("width_factor", "Factor for the width.", "1", "k_w"),
            Output("belt_speed", "Speed of the belt.", "m/s", "v"),
            Output("effective_pull", "Pull at the design power.", "N", "F_u"),
            Output("centrifugal_tension", "Centrifugal tension of a belt with the base width.", "N", "F_c"),
        ),
        formulas=(
            "v = p·z_1·n_1/60, P_0 = (T_a − m·v²)·v, F_c = m·v²",
            "k_z = 1 for z_m ≥ 6, k_z = 1 − 0.2·(6 − z_m) for z_m < 6, z_m rounded down",
            "k_w = (b_s/b_so)^1.14",
            "P = (k_z·k_w·T_a − (b_s/b_so)·m·v²)·v",
            "P_d = K·P_n, F_u = P_d/v, u = P_d/P",
            "b_min: P(b_min) = P_d",
        ),
        assumptions=(
            "The teeth in mesh are counted on the small pulley, whose teeth carry the most.",
            "The width factor is used unrounded; the standard rounds it to two decimals.",
        ),
        limitations=(
            "Choose the next standard width above the smallest one.",
            "The allowable tension depends on the belt construction; take it with its base width and mass from the same source.",
            "Curved tooth belts are often rated by the maker's own power tables instead.",
        ),
        sources=(ISO_5295,),
        related=("mechanical/M-6202", "mechanical/M-6005", "mechanical/M-6206"),
        formula=_formula,
    )
)
