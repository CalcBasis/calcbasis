"""Cold-formed steel shear panels with diagonal straps: source and strap data of TI 809-07 (UFC 3-310-07A)."""

from __future__ import annotations

from math import hypot

from calcbasis import Source

KSI = 6.894757293168361  # MPa
E_STEEL = 29000.0 * KSI
GRADES = ("grade_33", "grade_50")
# ASTM A653 strap: yield and ultimate strength in ksi, factors to the greatest expected yield and ultimate stress
_GRADES = {"grade_33": (33.0, 45.0, 2.0, 1.5), "grade_50": (50.0, 65.0, 1.5, 1.25)}


def strap_manual(section: str, note: str = "") -> Source:
    return Source(
        title="UFC 3-310-07A (19 June 2006) with TI 809-07, Cold-Formed Load Bearing Steel Systems and Masonry Veneer/Steel Stud Walls (30 November 1998)",
        publisher="US Department of Defense, US Army Corps of Engineers",
        url="https://www.wbdg.org/FFC/DOD/UFC/ARCHIVES/ufc_3_310_07a_2006.pdf",
        license_status="public_domain",
        section=section,
        note=(
            "Approved for public release; distribution unlimited. The document is marked as cancelled. Read on 2026-12-23. "
            + note
        ).strip(),
    )


def strap_stress(grade: str) -> tuple[float, float, float, float]:
    """Yield, ultimate, greatest expected yield and greatest expected ultimate stress of the straps in MPa."""
    fy, fu, over_y, over_u = _GRADES[grade]
    return fy * KSI, fu * KSI, over_y * fy * KSI, over_u * fu * KSI


def strap_panel(v: dict) -> tuple[float, float, float]:
    """Strap area in mm^2, cosine and sine of the strap angle to the floor."""
    diagonal = hypot(v["panel_width"], v["panel_height"])
    area = v["strap_width"] * v["strap_thickness"] * float(v["strap_faces"])
    return area, v["panel_width"] / diagonal, v["panel_height"] / diagonal
