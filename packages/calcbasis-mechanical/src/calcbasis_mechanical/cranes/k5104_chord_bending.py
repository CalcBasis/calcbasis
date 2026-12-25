"""mechanical/K-5104 — bending of a jib chord under the trolley wheels."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import optional_zero, positive

CALC_ID = "mechanical/K-5104"
DECAY = math.sqrt(3.0) - 2.0
STEPS = 200


def _formula(v, ctx):
    panel, wheel, gap = v["panel_length"], v["wheel_load"], v["wheel_spacing"]
    places = [0.0] if gap == 0.0 else [0.0, gap]

    def ends(x: float) -> tuple[float, float]:
        """Moments at both ends of the loaded panel from a unit force at x, over the panel length."""
        near = x * (1.0 - x) * (2.0 - x)
        far = x * (1.0 - x) * (1.0 + x)
        side = 4.0 + DECAY
        det = side**2 - 1.0
        return -(side * near - far) / det, -(side * far - near) / det

    def moment(at: float, force: float) -> float:
        """Moment at a section from a unit force, both in panel lengths from a joint."""
        cell = math.floor(force)
        x = force - cell
        left, right = ends(x)
        s = at - cell
        if 0.0 <= s <= 1.0:
            free = s * (1.0 - x) if s <= x else x * (1.0 - s)
            return free + left * (1.0 - s) + right * s
        if s > 1.0:
            k = math.floor(s)
            base, part = right * DECAY ** (k - 1), s - k
            return base * (1.0 - part) + base * DECAY * part
        k = math.floor(-s)
        base, part = left * DECAY**k, -s - k
        return base * (1.0 - part) + base * DECAY * part

    if places[-1] > 1000.0 * panel:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wheels spread over more than 1000 panels.",
            hint="Check panel_length against the wheel spacings.",
        )
    span = support = 0.0
    for i in range(STEPS + 1):
        first = i / STEPS
        forces = [first + p / panel for p in places]
        span = max(span, *(sum(moment(f, g) for g in forces) for f in forces))
        joints = range(0, math.floor(forces[-1]) + 2)
        support = min(support, *(sum(moment(float(j), g) for g in forces) for j in joints))
    scale = wheel * panel
    axial = v["axial_force"] * 10.0 / v["chord_area"]
    bend = max(span, -support) * scale * 1e3 / v["chord_modulus"]
    one = moment(0.5, 0.5)
    return {
        "span_moment": span * scale,
        "joint_moment": support * scale,
        "bending_stress": bend,
        "axial_stress": axial,
        "total_stress": bend + axial,
        "single_wheel_moment": one * scale,
        "moment_factor": span,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Jib chord under trolley wheels: local bending",
        version="1.0.1",
        summary="Bending of the lower chord of a lattice jib between its joints under one or two trolley wheels, and the stress together with the chord force.",
        keywords=(
            "jib chord local bending",
            "trolley wheel on lattice chord",
            "tower crane lower chord bending",
            "continuous beam moving wheels",
            "起重臂 下弦杆 局部弯曲",
            "小车轮压 弦杆 弯矩",
            "塔吊 下弦 轮压 应力",
        ),
        inputs=(
            positive("panel_length", "Distance between the joints of the lower chord.", "m", "p"),
            positive("wheel_load", "Load of one wheel, with the dynamic factor.", "kN", "P"),
            optional_zero("wheel_spacing", "Distance between two wheels on the same chord.", "m", "c", "one wheel"),
            positive("chord_modulus", "Section modulus of the chord for vertical bending.", "cm**3", "W"),
            positive("chord_area", "Area of the chord.", "cm**2", "A"),
            optional_zero(
                "axial_force", "Force in the chord from the jib as a whole, without sign.", "kN", "N", "none"
            ),
        ),
        outputs=(
            Output("span_moment", "Largest moment between the joints.", "kN*m", "M_f"),
            Output("joint_moment", "Lowest moment at a joint. Negative: top in tension.", "kN*m", "M_s"),
            Output("bending_stress", "Largest stress from local bending.", "MPa", "σ_b"),
            Output("axial_stress", "Stress from the chord force.", "MPa", "σ_N"),
            Output("total_stress", "Both stresses together.", "MPa", "σ"),
            Output("single_wheel_moment", "Moment under one wheel in the middle of a panel.", "kN*m", "M_1"),
            Output("moment_factor", "Largest moment between the joints over P·p.", "1", "k_f"),
        ),
        formulas=(
            "β = √3 − 2, r = 4 + β",
            "m_l = −(r·ξ·(1 − ξ)·(2 − ξ) − ξ·(1 − ξ²))/(r² − 1), m_r = −(r·ξ·(1 − ξ²) − ξ·(1 − ξ)·(2 − ξ))/(r² − 1)",
            "M(s) = P·p·(m_0(s) + m_l·(1 − s) + m_r·s), farther joints: β times the moment of the joint before",
            "M_f = max M under a wheel = k_f·P·p, M_s = min M at a joint",
            "σ_b = max(M_f, |M_s|)/W, σ_N = N/A, σ = σ_b + σ_N",
        ),
        assumptions=(
            "The chord runs through many equal panels and its joints do not sink against each other.",
            "The wheels are moved in steps of 1/200 of a panel, and the worst place counts.",
        ),
        limitations=(
            "Next to the end of the jib or at a pinned joint of two jib sections the moment is larger, up to P·p/4.",
            "The compression of a slender chord adds to its bending. Check the buckling of the chord too.",
            "Local bending of the chord wall or flange right under the wheel is a separate check.",
        ),
        sources=(
            Source(
                title="Continuous beam with many equal spans",
                license_status="own_derivation",
                note="Three moment equation, where the moments of unloaded spans fall by √3 − 2 from joint to joint. Derived for this page and compared with a frame model.",
            ),
        ),
        related=("mechanical/K-5103", "mechanical/K-5101", "mechanical/K-3308"),
        formula=_formula,
    )
)
