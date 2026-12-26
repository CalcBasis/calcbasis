"""mechanical/Z-7010 — electromagnetic vibrating feeder: springs, air gap and magnet force."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MAGNET, TWO_MASS, G

CALC_ID = "mechanical/Z-7010"


def _formula(v, ctx):
    trough, body, ratio = v["trough_mass"], v["counter_mass"], v["wanted_ratio"]
    pulls = v["mains_frequency"] * (2.0 if v["supply"] == "alternating_current" else 1.0)
    omega = 2.0 * math.pi * pulls
    spring = trough * body / (trough + body) * (omega / ratio) ** 2 / 1000.0  # N/mm
    apart = v["trough_amplitude"] * (1.0 + trough / body)
    force = spring * apart * math.hypot(1.0 - ratio**2, 2.0 * v["damping"] * ratio)
    shift = force / spring
    out = {
        "exciting_frequency": pulls,
        "stiffness": spring,
        "gap_amplitude": apart,
        "force_amplitude": force,
        "peak_force": 2.0 * force,
        "static_offset": shift,
        "least_gap": apart + shift + v["clearance"],
        "machine_number": v["trough_amplitude"] / 1000.0 * omega**2 / G,
    }
    if v["flux_density"] is not None:
        out["pole_area"] = 1e4 * 2.0 * 4e-7 * math.pi * 2.0 * force / v["flux_density"] ** 2
    if ratio >= 1.0:
        ctx.warn(
            "above_resonance",
            "Above resonance the stroke falls when material loads the trough. Most feeders run below it.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Electromagnetic vibrating feeder: springs, air gap and magnet force",
        version="1.0.0",
        summary="Exciting frequency of an electromagnetic feeder from the mains, the spring stiffness for its tuning, the stroke between armature and core, the least air gap, and the magnet force and pole area for a flux density.",
        keywords=(
            "electromagnetic feeder",
            "magnetic vibrator",
            "air gap",
            "pole area",
            "tuning",
            "电磁振动给料机",
            "电磁铁",
            "气隙",
            "极面积",
            "调谐",
            "半波整流",
        ),
        inputs=(
            Param(
                "trough_mass",
                "Mass of the trough with the armature.",
                unit="kg",
                symbol="m_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "counter_mass",
                "Mass of the counter body with the magnet.",
                unit="kg",
                symbol="m_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mains_frequency",
                "Frequency of the mains or converter.",
                unit="Hz",
                symbol="f_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "supply",
                "Alternating current pulls twice in each period, half waves pull once.",
                kind="choice",
                choices=("alternating_current", "half_wave"),
            ),
            Param(
                "trough_amplitude",
                "Amplitude of the trough wanted.",
                unit="mm",
                symbol="a_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_ratio",
                "Exciting over natural frequency.",
                symbol="r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
            Param("damping", "Damping ratio.", symbol="ζ", hard_min=0.0, hard_min_exclusive=True, hard_max=1.0),
            Param("clearance", "Clearance left at the end of the stroke.", unit="mm", symbol="s", hard_min=0.0),
            Param(
                "flux_density",
                "Peak flux density in the gap.",
                unit="T",
                symbol="B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("exciting_frequency", "Frequency of the pull.", "Hz", "f"),
            Output("stiffness", "Stiffness of the springs.", "N/mm", "k"),
            Output("gap_amplitude", "Amplitude between armature and core.", "mm", "a_r"),
            Output("force_amplitude", "Amplitude of the alternating part of the pull.", "N", "F_1"),
            Output("peak_force", "Peak pull; its mean is half of it.", "N", "F_p"),
            Output("static_offset", "Shift of the middle position by the mean pull.", "mm", "y_0"),
            Output("least_gap", "Least air gap at rest.", "mm", "δ"),
            Output("pole_area", "Total area of the poles.", "cm**2", "A"),
            Output("machine_number", "Peak acceleration of the trough over gravity.", "1", "K"),
        ),
        formulas=(
            "f = 2·f_N or f_N, k = m_r·(2·π·f/r)²/1000",
            "m_r = m_1·m_2/(m_1 + m_2), a_r = a_1·(1 + m_1/m_2)",
            "F_1 = k·a_r·√((1 − r²)² + (2·ζ·r)²), F_p = 2·F_1",
            "y_0 = F_1/k, δ = a_r + y_0 + s, A = 2·10⁴·μ_0·F_p/B²",
        ),
        assumptions=(
            "The flux is a sine, so the pull swings between zero and its peak.",
            "Trough and counter body hang on soft springs that carry no dynamic force.",
        ),
        limitations=(
            "With half waves the pull has more harmonics than one sine: the peak is then higher.",
            "The gap changes the current: a coil needs its own design for voltage and heat. This gives force and area only.",
        ),
        sources=(
            MAGNET,
            TWO_MASS,
        ),
        related=(
            "mechanical/Z-7001",
            "mechanical/Z-7002",
            "mechanical/Z-7009",
        ),
        formula=_formula,
    )
)
