"""Shared sources, inputs and geometry of the bevel and worm gear calculations (M-45xx and M-46xx)."""

from __future__ import annotations

import math
from typing import NamedTuple

from calcbasis import CalcError, Param, Source

from ._drive import positive, whole

CONES = Source(
    title="Pitch cones of a bevel gear pair",
    license_status="own_derivation",
    note="Two cones with a common apex and the shaft angle Σ roll on each other when sin δ_2/sin δ_1 = z_2/z_1, which gives "
    "tan δ_1 = sin Σ/(z_2/z_1 + cos Σ).",
)
IS_3734 = Source(
    title="IS 3734:1983, Dimensions for worm gearing (first revision)",
    publisher="Bureau of Indian Standards, 1984",
    license_status="cite_only",
    section="Tables 1 and 2",
    url="https://law.resource.org/pub/in/bis/S01/is.3734.1983.pdf",
    note="Involute helicoid worms with 20° pressure angle after the British and European practice. Read for the designation "
    "z_1/z_2/q/m, for single rows of the worm table and for the numbers of teeth and centre distances of single gear "
    "pairs. The tables are not reproduced.",
)


class Bevel(NamedTuple):
    z1: int
    z2: int
    delta_1: float
    delta_2: float
    d1: float  # outer pitch diameters
    d2: float
    cone: float  # outer cone distance
    width: float

    @property
    def mean(self) -> float:
        """Size at the middle of the face width over the size at the outer end."""
        return 1.0 - self.width / (2.0 * self.cone)


BEVEL = (
    positive("module", "Outer transverse module, at the large end of the teeth.", "mm", "m_e"),
    positive("teeth_1", "Number of teeth of the pinion.", None, "z_1"),
    positive("teeth_2", "Number of teeth of the gear.", None, "z_2"),
    positive("face_width", "Face width, along the pitch cone.", "mm", "b"),
    Param(
        "shaft_angle",
        "Angle between the shafts.",
        unit="deg",
        symbol="Σ",
        default=90.0,
        default_reason="shafts at right angles",
        hard_min=10.0,
        hard_max=170.0,
    ),
)


def bevel(calc_id: str, v: dict, ctx) -> Bevel:
    z1 = whole(calc_id, v["teeth_1"], "the number of teeth of the pinion", 1)
    z2 = whole(calc_id, v["teeth_2"], "the number of teeth of the gear", 1)
    sigma, m, b = math.radians(v["shaft_angle"]), v["module"], v["face_width"]
    delta_1 = math.atan2(math.sin(sigma), z2 / z1 + math.cos(sigma))
    delta_2 = sigma - delta_1
    if max(delta_1, delta_2) >= math.pi / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: with this ratio and shaft angle one pitch cone opens to 90° or more (crown or internal bevel gear).",
            hint="Use a smaller shaft angle or another ratio.",
        )
    cone = m * z1 / (2.0 * math.sin(delta_1))
    if b >= cone:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the face width of {b:g} mm reaches the apex of the cone; the cone distance is {cone:.4g} mm.",
            hint="Take a face width of at most one third of the cone distance.",
        )
    if b > cone / 3.0 * (1.0 + 1e-9):
        ctx.warn(
            "face_too_wide",
            f"The face width is {b / cone:.2f} of the cone distance ({cone:.4g} mm); it is usually kept to one third, because the "
            "teeth get too small towards the apex.",
        )
    return Bevel(z1, z2, delta_1, delta_2, m * z1, m * z2, cone, b)


WORM_STARTS = positive("starts", "Number of starts (threads) of the worm.", None, "z_1", hard_max=20.0)
WHEEL_TEETH = positive("wheel_teeth", "Number of teeth of the worm wheel.", None, "z_2")
AXIAL_MODULE = positive("module", "Axial module of the worm, which is the transverse module of the wheel.", "mm", "m")
WORM_PRESSURE = Param(
    "pressure_angle",
    "Normal pressure angle.",
    unit="deg",
    symbol="α_n",
    default=20.0,
    default_reason="IS 3734",
    hard_min=5.0,
    hard_max=35.0,
)
