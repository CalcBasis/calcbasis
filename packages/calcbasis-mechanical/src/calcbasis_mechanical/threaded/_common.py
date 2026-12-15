"""Shared pieces for the threaded-fastener calculations."""

from __future__ import annotations

import math

from calcbasis import CalcError, Source
from calcbasis.model import Context

# ISO 261 coarse-pitch series: nominal diameter (mm) -> pitch (mm).
# Thread designations are facts; the values are restated here, not copied as a table layout.
ISO_COARSE_PITCH_MM: dict[float, float] = {
    1.0: 0.25, 1.2: 0.25, 1.4: 0.3, 1.6: 0.35, 1.8: 0.35, 2.0: 0.4, 2.5: 0.45,
    3.0: 0.5, 3.5: 0.6, 4.0: 0.7, 5.0: 0.8, 6.0: 1.0, 7.0: 1.0, 8.0: 1.25,
    10.0: 1.5, 12.0: 1.75, 14.0: 2.0, 16.0: 2.0, 18.0: 2.5, 20.0: 2.5, 22.0: 2.5,
    24.0: 3.0, 27.0: 3.0, 30.0: 3.5, 33.0: 3.5, 36.0: 4.0, 39.0: 4.0, 42.0: 4.5,
    45.0: 4.5, 48.0: 5.0, 52.0: 5.0, 56.0: 5.5, 60.0: 5.5, 64.0: 6.0,
}  # fmt: skip

# Height of the fundamental triangle of the 60° ISO profile, as a multiple of the pitch.
H_OVER_P = math.sqrt(3.0) / 2.0

ISO_68_1 = Source(
    title="ISO 68-1, ISO general purpose screw threads — Basic profile — Part 1: Metric screw threads",
    publisher="ISO",
    license_status="method_cited",
    note="Basic profile relations for the 60° metric thread. Method cited; standard text not reproduced.",
)
ISO_261 = Source(
    title="ISO 261, ISO general purpose metric screw threads — General plan",
    publisher="ISO",
    license_status="method_cited",
    note="Source of the coarse-pitch diameter/pitch combinations used as the default pitch.",
)
ISO_898_1 = Source(
    title="ISO 898-1, Mechanical properties of fasteners made of carbon steel and alloy steel — Part 1",
    publisher="ISO",
    license_status="method_cited",
    note="Definition of the nominal stress area from the pitch and root diameters. Formula cited; tables not reproduced.",
)
NASA_RP_1228 = Source(
    title="NASA Reference Publication 1228, Fastener Design Manual (R. T. Barrett)",
    publisher="NASA Lewis Research Center",
    year=1990,
    license_status="public_domain",
    url="https://ntrs.nasa.gov/citations/19900009424",
)
NASA_STD_5020 = Source(
    title="NASA-STD-5020B, Requirements for Threaded Fastening Systems in Spaceflight Hardware",
    publisher="NASA",
    year=2021,
    license_status="public_domain",
    url="https://standards.nasa.gov/standard/NASA/NASA-STD-5020",
    note="Equations restated in our own words; the tables of preload variation and factors of safety are not "
    "reproduced.",
)
MACHINE_DESIGN_TEXTS = Source(
    title="Standard machine-design theory of preloaded bolted joints "
    "(for example Shigley's Mechanical Engineering Design, chapter on screws and fasteners)",
    license_status="method_cited",
    note="Textbook method, restated in our own words.",
)
VDI_2230 = Source(
    title="VDI 2230 Part 1, Systematic calculation of highly stressed bolted joints",
    publisher="VDI",
    license_status="method_cited",
    note="Method cited only; no text, tables or friction-class data are reproduced.",
)


def standard_coarse_pitch(d_mm: float) -> float | None:
    for size, pitch in ISO_COARSE_PITCH_MM.items():
        if math.isclose(d_mm, size, rel_tol=0.0, abs_tol=1e-9):
            return pitch
    return None


def resolve_pitch(d_mm: float, pitch_mm: float | None, ctx: Context) -> float:
    """Return the pitch to use; default to the ISO coarse pitch and say so."""
    coarse = standard_coarse_pitch(d_mm)
    if pitch_mm is None:
        if coarse is None:
            raise CalcError(
                "missing_input",
                f"No pitch was given and {d_mm:g} mm is not a standard ISO coarse-thread size, "
                "so there is no default pitch.",
                hint='Add the pitch explicitly, for example "pitch": {"value": 1.5, "unit": "mm"}.',
                details={"missing": ["pitch"]},
            )
        ctx.default_used(
            "pitch",
            coarse,
            "mm",
            f"ISO 261 coarse pitch for M{d_mm:g}; used because no pitch was given. "
            "Pass the pitch explicitly for fine threads.",
        )
        return coarse
    if coarse is None:
        ctx.warn(
            "non_standard_size",
            f"{d_mm:g} mm is not a standard ISO coarse-thread nominal diameter. "
            "The basic-profile relations are applied as given; confirm the thread exists.",
        )
    elif not math.isclose(pitch_mm, coarse, rel_tol=0.0, abs_tol=1e-9):
        ctx.warn(
            "non_coarse_pitch",
            f"Pitch {pitch_mm:g} mm is not the ISO coarse pitch for M{d_mm:g} ({coarse:g} mm). "
            "It is used as given and is not checked against the standard fine-pitch series.",
        )
    return pitch_mm


def pitch_diameter(d_mm: float, pitch_mm: float) -> float:
    """Basic pitch diameter d2 = d - 0.75·H."""
    return d_mm - 0.75 * H_OVER_P * pitch_mm


HALF_FLANK_ANGLE = math.radians(30.0)  # ISO metric thread: 60° included angle


def torque_lever_arms(
    d2_mm: float, pitch_mm: float, thread_friction: float, bearing_friction: float, d_km_mm: float
) -> tuple[float, float, float]:
    """Torque per unit preload (mm) for pitch, thread friction and bearing friction.

    T = F · (arm_pitch + arm_thread + arm_bearing), the three-term (Motosh) torque equation.
    """
    arm_pitch = pitch_mm / (2.0 * math.pi)
    arm_thread = thread_friction * d2_mm / (2.0 * math.cos(HALF_FLANK_ANGLE))
    arm_bearing = bearing_friction * d_km_mm / 2.0
    return arm_pitch, arm_thread, arm_bearing


def pitch_plausible(values) -> bool:
    pitch = values.get("pitch")
    return pitch is None or pitch <= 0.3 * values["nominal_diameter"]
