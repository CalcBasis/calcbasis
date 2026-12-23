"""Steel frames that must bridge a lost column: source and connection limits of UFC 4-023-03."""

from __future__ import annotations

from calcbasis import CalcError, Source

INCH = 25.4  # mm
CONNECTIONS = (
    "improved_wuf_bolted_web",
    "reduced_beam_section",
    "wuf",
    "side_plate",
    "split_tee_bolt_shear",
    "split_tee_bolt_tension",
    "split_tee_tee_tension",
    "split_tee_tee_flexure",
    "double_angle_bolt_shear",
    "double_angle_bolt_tension",
    "double_angle_flexure",
    "shear_tab",
)
# Table 5-1, m-factor = first - second x depth in inches: primary part, secondary part
_FACTORS = (
    ((2.3, 0.021), (4.9, 0.048)),
    ((4.9, 0.025), (6.5, 0.025)),
    ((4.3, 0.083), (4.3, 0.048)),
    ((6.7, 0.039), (11.1, 0.062)),
    ((4.0, 0.0), (6.0, 0.0)),
    ((1.5, 0.0), (4.0, 0.0)),
    ((1.5, 0.0), (4.0, 0.0)),
    ((5.0, 0.0), (7.0, 0.0)),
    ((5.8, 0.107), (8.7, 0.161)),
    ((1.5, 0.0), (4.0, 0.0)),
    ((8.9, 0.193), (13.0, 0.290)),
    ((5.8, 0.107), (8.7, 0.161)),
)
# Table 5-2, plastic rotation in radians = first - second x depth in inches: primary part, secondary part
_ROTATIONS = (
    ((0.021, 0.0003), (0.050, 0.0006)),
    ((0.050, 0.0003), (0.070, 0.0003)),
    ((0.0284, 0.0004), (0.043, 0.0006)),
    ((0.089, 0.0005), (0.169, 0.0001)),
    ((0.030, 0.0), (0.040, 0.0)),
    ((0.013, 0.0), (0.020, 0.0)),
    ((0.010, 0.0), (0.015, 0.0)),
    ((0.035, 0.0), (0.070, 0.0)),
    ((0.0502, 0.0015), (0.0503, 0.0011)),
    ((0.0502, 0.0015), (0.0503, 0.0011)),
    ((0.1125, 0.0027), (0.150, 0.0036)),
    ((0.0502, 0.0015), (0.1125, 0.0027)),
)


def collapse_manual(section: str, note: str = "") -> Source:
    return Source(
        title="UFC 4-023-03, Design of Buildings to Resist Progressive Collapse (14 July 2009)",
        publisher="US Department of Defense",
        url="https://www.wbdg.org/FFC/DOD/UFC/ARCHIVES/ufc_4_023_03_2009.pdf",
        license_status="public_domain",
        section=section,
        note=("Approved for public release; distribution unlimited. Read on 2026-12-23. " + note).strip(),
    )


def _limit(calc_id: str, table: tuple, least: float, connection: str, part: str, depth: float) -> float:
    first, second = table[CONNECTIONS.index(connection)][part == "secondary"]
    value = first - second * depth / INCH
    if value < least:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: a depth of {depth:.0f} mm is too great for this connection in the table of the manual. No result is returned.",
            hint="Use another connection. For double angles and shear tabs, enter the depth of the bolt group, not of the beam.",
        )
    return value


def demand_factor(calc_id: str, connection: str, part: str, depth: float) -> float:
    """m-factor of a steel connection (Table 5-1)."""
    return _limit(calc_id, _FACTORS, 1.0, connection, part, depth)


def rotation_limit(calc_id: str, connection: str, part: str, depth: float) -> float:
    """Greatest plastic rotation of a steel connection in radians (Table 5-2)."""
    return _limit(calc_id, _ROTATIONS, 0.001, connection, part, depth)
