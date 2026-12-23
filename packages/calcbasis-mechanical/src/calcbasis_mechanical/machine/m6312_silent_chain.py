"""mechanical/M-6312 — inverted tooth (silent) chain drive: width, length and centre distance."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-6312"
RAMSEY = Source(
    title="Inverted tooth chains and sprockets for power transmission: drive selection",
    publisher="Ramsey Products",
    license_status="method_cited",
    section="Drive selection, table of R, drive selection example",
    url="https://ramseychain.com/download/literature/catalogs/pt_chain_master/A4_PT_English_web.pdf",
    note="Read on 2026-12-23 for the width formula of the RP and RPV chains in metric units and an example with 26 kW. Its "
    "length of 143.7 pitches leaves out the small last term of the formula; the full sum is 144.02.",
)
RAMSEY_INCH = Source(
    title="Inverted tooth chains and sprockets for power transmission: drive selection (inch edition)",
    publisher="Ramsey Products, reprinted by Accent Bearings",
    license_status="method_cited",
    section="Drive selection, drive selection example, service factors",
    url="https://accentbearings.com/wp-content/uploads/ramsey-chain-sprocket-catalog.pdf",
    note="Read on 2026-12-23 for the width formulas in inches, that of the SC chain included, an example with 35 hp, service factors, and "
    "the advice on teeth, wrap and ratio.",
)
GEOMETRY = Source(
    title="Length of a chain over two sprockets and its solution for the centre distance",
    license_status="own_derivation",
    note="The usual approximation for the open drive. The table of T in the catalog is (S/(2·π))².",
)
INCH = 25.4
PITCHES = {"3/8": 0.375, "1/2": 0.5, "5/8": 0.625, "3/4": 0.75, "1": 1.0, "1-1/2": 1.5, "2": 2.0}
FACTORS = {
    "RP": {"3/8": 0.922, "1/2": 1.0, "5/8": 1.0, "3/4": 1.0, "1": 1.0, "1-1/2": 1.0, "2": 1.0},
    "RPV_side_guide": {"3/8": 1.5, "1/2": 1.8, "3/4": 1.6, "1": 1.5, "1-1/2": 1.1, "2": 1.0},
    "RPV_center_guide": {"3/8": 1.5, "1/2": 1.8, "3/4": 1.3, "1": 1.2, "1-1/2": 1.1, "2": 1.0},
}
FPM = 0.00508  # m/s
HORSEPOWER = 745.69987158227  # W
FASTEST = {"RP": 7000.0 * FPM, "SC": 6500.0 * FPM}


def width_for(series: str, name: str, power: float, speed: float, teeth: int) -> float:
    """Width in mm for a design power in kW and a chain speed in m/s."""
    pitch, fpm, hp = PITCHES[name], speed / FPM, power * 1e3 / HORSEPOWER
    if series == "SC":
        room = 425.0 - fpm / (teeth - 8)
        scale = 18000.0
    else:
        factor = FACTORS[series].get(name)
        if factor is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the RPV chains are not made with a pitch of {name} in.",
                hint="Take another pitch or the series RP.",
            )
        room = factor * (1.0 - 1.34e-8 * fpm**2)
        scale = 22.3
    if room <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at {speed:.3g} m/s the chain has no capacity left.",
            hint="Take a smaller pitch or fewer teeth.",
        )
    return scale * hp / (pitch * fpm * room) * INCH


def _formula(v, ctx):
    series, name = v["series"], v["pitch"]
    pitch = PITCHES[name] * INCH
    small = whole(CALC_ID, v["small_teeth"], "the input small_teeth", 12)
    speed = pitch * small * v["fast_speed"] / 60e3
    design = v["power"] * v["service_factor"]
    width = width_for(series, name, design, speed, small)
    out = {
        "design_power": design,
        "chain_speed": speed,
        "needed_width": width,
        "chain_pull": v["power"] * 1e3 / speed,
        "small_pitch_diameter": pitch / math.sin(math.pi / small),
        "pitch_length": pitch,
    }
    if small < 21:
        ctx.warn(
            "few_teeth", "The maker advises at least 21 teeth on the small sprocket for a long life and quiet running."
        )
    if speed > FASTEST.get(series, math.inf):
        ctx.warn("fast_chain", f"The chain runs at {speed:.3g} m/s, above the range of the series {series}.")
    if v["chain_width"] is not None:
        out["width_use"] = width / v["chain_width"]
        out["allowed_power"] = v["power"] * v["chain_width"] / width
        if out["width_use"] > 1.0 + 1e-9:
            ctx.warn("chain_too_narrow", "The chain is narrower than needed.")
    if v["large_teeth"] is not None and v["slow_speed"] is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: both large_teeth and slow_speed are given.",
            hint="Give one of the two.",
        )
    large = None
    if v["large_teeth"] is not None:
        large = whole(CALC_ID, v["large_teeth"], "the input large_teeth", 12)
    elif v["slow_speed"] is not None:
        large = math.floor(small * v["fast_speed"] / v["slow_speed"] + 0.5)
    if large is None:
        if v["centre_distance"] is not None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the length needs the teeth of the second sprocket.",
                hint="Give large_teeth or slow_speed.",
            )
        return out
    if large < small:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the slow sprocket has fewer teeth than the fast one.",
            hint="Exchange the two sprockets: small_teeth and fast_speed belong to the fast shaft.",
        )
    out |= {
        "large_teeth_result": large,
        "slow_speed_result": v["fast_speed"] * small / large,
        "large_pitch_diameter": pitch / math.sin(math.pi / large),
    }
    if large > 8 * small:
        ctx.warn("high_ratio", "The ratio is above 8. Use two steps.")
    if v["centre_distance"] is None:
        return out
    centre = v["centre_distance"] / pitch
    if centre * pitch <= (out["small_pitch_diameter"] + out["large_pitch_diameter"]) / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the sprockets would touch at this centre distance.",
            hint="Give a longer centre_distance.",
        )
    total, spread = small + large, (large - small) / (2.0 * math.pi)
    length = 2.0 * centre + total / 2.0 + spread**2 / centre
    links = 2 * math.floor(length / 2.0 + 0.5 + 1e-9)
    straight = links - total / 2.0
    corrected = (straight + math.sqrt(straight**2 - 8.0 * spread**2)) / 4.0
    share = (out["large_pitch_diameter"] - out["small_pitch_diameter"]) / (2.0 * corrected * pitch)
    wrap = 180.0 - 2.0 * math.degrees(math.asin(share))
    out |= {
        "exact_length": length,
        "chain_length": links,
        "corrected_centre_distance": corrected * pitch,
        "wrap_angle": wrap,
    }
    if wrap < 120.0:
        ctx.warn("small_wrap", "The chain wraps the small sprocket on less than 120°. Move the shafts apart.")
    if corrected > 60.0:
        ctx.warn("long_drive", "The centre distance is above 60 pitches, the usual limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Inverted tooth (silent) chain drive",
        version="1.0.0",
        summary="Width of a silent chain for a power and a speed after the formulas of Ramsey, with teeth, chain length, corrected centre "
        "distance and wrap angle.",
        keywords=(
            "silent chain",
            "inverted tooth chain",
            "silent chain width",
            "silent chain horsepower",
            "inverted tooth chain drive selection",
            "toothed chain drive",
            "ANSI B29.2",
            "齿形链",
            "无声链",
            "齿形链传动 宽度",
            "齿形链 选型",
        ),
        inputs=(
            positive("power", "Power to transmit.", "kW", "P"),
            positive(
                "service_factor",
                "Factor for the machine and the motor: 1.0 light belt conveyor, 1.2 centrifugal pump, 1.3 centrifugal fan, 1.6 piston "
                "compressor with one or two cylinders; add 0.2 for a fixed centre distance.",
                None,
                "f_s",
                required=False,
                default=1.0,
                default_reason="steady load",
            ),
            Param(
                "series",
                "Series of Ramsey. RP: common drives; RPV: high power and speed, guided at the sides or in the middle; SC: older standard "
                "drives.",
                kind="choice",
                choices=(*FACTORS, "SC"),
            ),
            Param("pitch", "Pitch of the chain in inches.", kind="choice", choices=tuple(PITCHES)),
            positive("small_teeth", "Number of teeth on the fast, small sprocket; 21 or more is best.", None, "z_1"),
            positive("fast_speed", "Speed of the small sprocket.", "rpm", "n_1"),
            optional("large_teeth", "Number of teeth on the large sprocket. Give it or the slow speed.", None, "z_2"),
            optional("slow_speed", "Wanted speed of the large sprocket. The number of teeth is rounded.", "rpm", "n_2"),
            optional("centre_distance", "Wanted distance of the shafts.", "mm", "a_0"),
            optional("chain_width", "Width of the chosen chain, to check it.", "mm", "b"),
        ),
        outputs=(
            Output("needed_width", "Width that the chain needs.", "mm", "b_min"),
            Output("width_use", "Needed over chosen width.", "1", "u_b"),
            Output("allowed_power", "Power that the chosen chain may transmit.", "kW", "P_b"),
            Output("chain_speed", "Speed of the chain.", "m/s", "v"),
            Output("chain_pull", "Pull in the tight strand from the power.", "N", "F"),
            Output("design_power", "Power with the service factor.", "kW", "P_d"),
            Output("large_teeth_result", "Number of teeth on the large sprocket.", "1", "z_2"),
            Output("slow_speed_result", "Speed of the large sprocket.", "rpm", "n_2"),
            Output("chain_length", "Length of the chain in pitches, the nearest even number.", "1", "L"),
            Output("corrected_centre_distance", "Distance of the shafts for this length.", "mm", "a"),
            Output("wrap_angle", "Angle of wrap on the small sprocket.", "deg", "β_1"),
            Output("small_pitch_diameter", "Pitch diameter of the small sprocket.", "mm", "d_1"),
            Output("large_pitch_diameter", "Pitch diameter of the large sprocket.", "mm", "d_2"),
            Output("exact_length", "Length before rounding, in pitches.", "1", "L_0", True),
            Output("pitch_length", "Pitch.", "mm", "p", True),
        ),
        formulas=(
            "P_d = f_s·P, v = p·z_1·n_1, F = P/v",
            "RP, RPV: b_min = 22.3·P_d/(p·v·R·(1 − 1.34·10^(−8)·v²)), P_d in hp, p and b_min in in, v in ft/min",
            "SC: b_min = 18000·P_d/(p·v·(425 − v/(z_1 − 8))), same units",
            "z_2 = z_1·n_1/n_2, d = p/sin(180°/z)",
            "L_0 = 2·a_0/p + (z_1 + z_2)/2 + ((z_2 − z_1)/(2·π))²·p/a_0, L = nearest even number",
            "a = p/4·(m + √(m² − 8·((z_2 − z_1)/(2·π))²)), m = L − (z_1 + z_2)/2",
            "β_1 = 180° − 2·arcsin((d_2 − d_1)/(2·a))",
        ),
        assumptions=(
            "Two sprockets, both on one side of the chain, with the lubrication that the maker prescribes for this speed.",
            "The width factor R of the series and pitch is that of the catalog.",
        ),
        limitations=(
            "The formulas belong to the chains of Ramsey. Other makers rate their chains differently; use their tables.",
            "The pitch must suit the speed of the small sprocket. The chart of the catalog for this was not read; choose the smallest pitch "
            "that gives a sensible width.",
            "Duplex and serpentine drives, idlers and oil flow are not covered.",
            "ANSI B29.2, the standard for these chains, was not read.",
        ),
        sources=(RAMSEY, RAMSEY_INCH, GEOMETRY),
        related=("mechanical/M-6303", "mechanical/M-6304", "mechanical/M-6305", "mechanical/M-6309"),
        formula=_formula,
    )
)
