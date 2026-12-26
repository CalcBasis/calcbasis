"""mechanical/L-8308 — instrumental seismic intensity from PGA and PGV, JJG (Earthquake) 003-2024 and GB/T 17742-2020."""

from __future__ import annotations

from math import floor, log10

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-8308"


def _formula(v, ctx):
    by_pga = 3.17 * log10(v["pga"]) + 6.59
    out = {"intensity_pga": by_pga}
    if v["pgv"] is None:
        ctx.warn(
            "pga_only", "Without the peak velocity the result is the intensity by acceleration alone, an estimate."
        )
        value = by_pga
    else:
        by_pgv = 3.00 * log10(v["pgv"]) + 9.77
        out["intensity_pgv"] = by_pgv
        value = by_pgv if by_pga >= 6.0 and by_pgv >= 6.0 else (by_pga + by_pgv) / 2.0
    value = min(max(value, 1.0), 12.0)
    degree = floor(value + 0.5)
    return out | {
        "instrumental_intensity": value,
        "intensity_degree": degree,
        "pga_at_degree": 10.0 ** ((degree - 6.59) / 3.17),
        "pgv_at_degree": 10.0 ** ((degree - 9.77) / 3.00),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic intensity from peak ground acceleration and velocity",
        version="1.0.0",
        summary="Instrumental intensity of the Chinese intensity scale from the peak ground acceleration and velocity of a record, with the degree and the typical ground motion of that degree.",
        keywords=(
            "instrumental seismic intensity",
            "PGA to intensity",
            "PGV to intensity",
            "GB/T 17742 intensity scale",
            "Chinese seismic intensity scale",
            "earthquake intensity from acceleration",
            "仪器地震烈度",
            "地震烈度 PGA PGV",
            "GB/T 17742 烈度表",
            "加速度 换算 烈度",
            "地震烈度仪",
        ),
        inputs=(
            Param(
                "pga",
                "Peak ground acceleration: largest vector sum of the three components after a 0.1 to 10 Hz filter.",
                unit="m/s^2",
                symbol="PGA",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pgv",
                "Peak ground velocity, found in the same way.",
                unit="m/s",
                symbol="PGV",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("instrumental_intensity", "Instrumental intensity, from 1.0 to 12.0.", "1", "I_I"),
            Output("intensity_degree", "Nearest whole degree.", "1", "I"),
            Output("intensity_pga", "Intensity by acceleration.", "1", "I_A"),
            Output("intensity_pgv", "Intensity by velocity.", "1", "I_V"),
            Output("pga_at_degree", "Peak acceleration in the middle of that degree.", "m/s^2", "PGA_I", True),
            Output("pgv_at_degree", "Peak velocity in the middle of that degree.", "m/s", "PGV_I", True),
        ),
        formulas=(
            "I_A = 3.17 lg PGA + 6.59, PGA in m/s²",
            "I_V = 3.00 lg PGV + 9.77, PGV in m/s",
            "I_I = I_V if I_A ≥ 6.0 and I_V ≥ 6.0, else (I_A + I_V)/2; 1.0 ≤ I_I ≤ 12.0",
        ),
        assumptions=("The record is corrected for its baseline and filtered as the method asks.",),
        limitations=(
            "Intensity seen from damage can differ from the instrumental value.",
            "The magnitude of the earthquake does not follow from the intensity at one place.",
            "The design intensity of a place comes from the zonation map: see mechanical/L-8007.",
        ),
        sources=(
            Source(
                title="JJG (Earthquake) 003-2024, Verification regulation of seismic intensity instruments",
                publisher="China Earthquake Administration",
                license_status="method_cited",
                year=2024,
                section="Appendix B.3.4 to B.3.6, equations (B.1) to (B.7)",
                note="Both formulas, the rule for combining them and the limits. Read from the copy of the earthquake bureau of Baoji. GB/T 17742-2020, the intensity scale itself, was not read.",
            ),
        ),
        related=("mechanical/L-8007", "mechanical/L-8003"),
        formula=_formula,
    )
)
