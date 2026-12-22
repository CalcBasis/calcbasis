"""mechanical/M-2104 — critical speed of a light shaft with one disk."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._shaft import BORE_CHECK, INNER_DIAMETER, OUTER_DIAMETER, nasa_rp1123, section
from ._vibration import ELASTIC_MODULUS, GRAVITY, OPERATING_SPEED, compare_speed, rpm

CALC_ID = "mechanical/M-2104"

BEAM = Source(
    title="Deflection of a uniform beam under a point load",
    license_status="own_derivation",
    note="Deflection at the load from the elastic line: a²b²/(3EIL) between two hinged bearings, a³b³/(3EIL³) "
    "between two clamped bearings, c²(L + c)/(3EI) on an overhang c beside a hinged span L, c³/(3EI) on a "
    "clamped cantilever. Bearings of stiffness k_B add (b² + a²)/(L²·k_B) for hinged bearings on both sides and "
    "(c² + (L + c)²)/(L²·k_B) for the overhang.",
)


def _formula(v, ctx):
    kind, span, position = v["arrangement"], v["bearing_span"], v["disk_position"]
    ei = v["elastic_modulus"] * 0.5 * section(v["outer_diameter"], v["inner_diameter"] / v["outer_diameter"])[0]
    bearing = v["bearing_stiffness"]
    if kind != "cantilever" and span is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: arrangement {kind} needs bearing_span.",
            hint="Only a cantilever does without it.",
        )
    if kind.startswith("between") and position >= span:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: disk_position must be smaller than bearing_span for a disk between the bearings.",
            hint='For a disk outside the bearings choose the arrangement "overhung".',
        )
    extra = 0.0
    if kind == "between_hinged":
        a, b = position, span - position
        flexibility = a * a * b * b / (3.0 * ei * span)
        extra = (a * a + b * b) / (span * span)
    elif kind == "between_clamped":
        a, b = position, span - position
        flexibility = (a * b) ** 3 / (3.0 * ei * span**3)
    elif kind == "overhung":
        flexibility = position**2 * (span + position) / (3.0 * ei)
        extra = (position**2 + (span + position) ** 2) / (span * span)
    else:
        flexibility = position**3 / (3.0 * ei)
    if bearing is not None:
        if extra == 0.0:
            ctx.warn("bearing_stiffness_ignored", "bearing_stiffness is used only with hinged bearings.")
        else:
            flexibility += extra / (bearing * 1e3)
    stiffness = 1.0 / flexibility  # N/mm
    omega = math.sqrt(stiffness * 1e3 / v["disk_mass"])
    out = {
        "critical_speed": rpm(omega),
        "natural_frequency": omega / (2.0 * math.pi),
        "shaft_stiffness": stiffness / 1e3,
        "static_deflection": v["disk_mass"] * GRAVITY * flexibility,
    }
    compare_speed(ctx, out, v["operating_speed"], out["critical_speed"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Critical speed of a shaft with a single disk",
        version="1.0.0",
        summary=(
            "First bending critical speed of a uniform shaft whose own mass is small, with one disk between two "
            "bearings, on an overhang or on a clamped end, rigid or elastic bearings, and how close the operating "
            "speed comes to it."
        ),
        keywords=(
            "critical speed",
            "whirling speed",
            "Laval rotor",
            "Jeffcott rotor",
            "overhung rotor",
            "shaft whirling",
            "natural frequency of a shaft",
            "临界转速",
            "单圆盘转子",
            "悬臂转子",
            "轴的临界转速",
            "共振转速",
        ),
        inputs=(
            Param(
                "arrangement",
                "between_hinged: disk between two bearings that let the shaft tilt (single ball or self-aligning "
                "bearings). between_clamped: bearings that hold the shaft straight. overhung: disk outside a span "
                "of two hinged bearings. cantilever: shaft clamped at one end.",
                kind="choice",
                choices=("between_hinged", "between_clamped", "overhung", "cantilever"),
            ),
            Param(
                "disk_mass",
                "Mass of the disk.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "disk_position",
                "Distance of the disk from the nearest bearing on its side: from one bearing for a disk between "
                "them, from the outer bearing for an overhung disk, from the clamped end for a cantilever.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_span",
                "Distance between the bearings (not for a cantilever).",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            OUTER_DIAMETER,
            INNER_DIAMETER,
            ELASTIC_MODULUS,
            Param(
                "bearing_stiffness",
                "Radial stiffness of each of the two bearings with its housing (optional; rigid when left out).",
                unit="kN/mm",
                symbol="k_B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            OPERATING_SPEED,
        ),
        outputs=(
            Output("critical_speed", "First critical speed.", "rpm", "n_c"),
            Output("speed_ratio", "Operating speed over critical speed.", "1", "n/n_c"),
            Output("natural_frequency", "Natural frequency in bending.", "Hz", "f_1"),
            Output("shaft_stiffness", "Stiffness at the disk, bearings included.", "kN/mm", "k"),
            Output("static_deflection", "Deflection at the disk under its own weight.", "mm", "δ"),
        ),
        formulas=(
            "b = L − a, I = π·(d⁴ − d_i⁴)/64",
            "1/k = a²·b²/(3·E·I·L) (between hinged bearings)",
            "1/k = a³·b³/(3·E·I·L³) (between clamped bearings)",
            "1/k = a²·(L + a)/(3·E·I) (overhung)",
            "1/k = a³/(3·E·I) (cantilever)",
            "ω = √(k/m), n_c = 60·ω/(2π)",
            "δ = m·g/k",
        ),
        assumptions=(
            "Uniform shaft of negligible mass; the disk is a point mass.",
            "The two bearings have the same stiffness in all directions; damping is ignored.",
        ),
        limitations=(
            "The mass of the shaft lowers the critical speed; combine with mechanical/M-2107 by mechanical/M-2106.",
            "The gyroscopic effect of a tilting disk is ignored; it matters for large overhung disks.",
            "Real bearings lie between hinged and clamped: calculate both to bracket the result.",
        ),
        checks=(BORE_CHECK,),
        sources=(
            BEAM,
            nasa_rp1123(
                "Shaft vibration, eq. (33)",
                "Critical speed from the static deflection; self-aligning bearings as simple supports, cylindrical "
                "and tapered roller bearings as fixed; bearing flexibility adds to the deflection; a detailed "
                "analysis is desirable within about 20 % of the critical speed.",
            ),
        ),
        related=("mechanical/M-2105", "mechanical/M-2106", "mechanical/M-2107"),
        formula=_formula,
    )
)
