"""mechanical/F-9512 — compressed air and vacuum at altitude."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-9512"

# US Standard Atmosphere 1976, tables 2 and 4
T_SEA, LAPSE, P_SEA = 288.15, 6.5e-3, 1.01325  # K, K/m, bar
EXPONENT = 9.80665 * 28.9644 / (8.31432e3 * LAPSE)

ATMOSPHERE_1976 = Source(
    title="U.S. Standard Atmosphere, 1976 (NOAA-S/T 76-1562)",
    publisher="NOAA, NASA and USAF",
    license_status="public_domain",
    year=1976,
    section="Tables 2 and 4, equation 33a and table I",
    url="https://ntrs.nasa.gov/citations/19770009539",
    note="Read for the constants (288.15 K, 1013.25 hPa, 6.5 K per km up to 11 km, 28.9644 kg/kmol, 8314.32 J/(kmol·K)), the "
    "pressure equation, and the rows of 1000, 2000 and 2500 m used as verification cases.",
)


def _formula(v, ctx):
    altitude = v["altitude"]
    ratio = (1.0 - LAPSE * altitude / T_SEA) ** EXPONENT
    ambient = P_SEA * ratio
    warm = v["ambient_temperature"]
    out = {
        "atmospheric_pressure": ambient,
        "pressure_ratio": ratio,
        "standard_temperature": T_SEA - 273.15 - LAPSE * altitude,
        "suction_force_factor": ratio,
    }
    if v["intake_flow"] is not None:
        kelvin = (T_SEA - LAPSE * altitude) if warm is None else warm + 273.15
        # free air in the reference state of ISO 6358: 1 bar and 20 °C
        out["reference_flow"] = v["intake_flow"] * ambient * 293.15 / kelvin
    if v["sea_level_vacuum"] is not None:
        out["vacuum_at_altitude"] = v["sea_level_vacuum"] * ratio
    if v["gauge_pressure"] is not None:
        gauge = v["gauge_pressure"]
        out["compression_ratio"] = (gauge + ambient) / ambient
        out["compression_ratio_sea_level"] = (gauge + P_SEA) / P_SEA
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressors and suction cups at altitude",
        version="1.0.0",
        summary=(
            "Atmospheric pressure at an altitude, and what it means for a pneumatic system: less air from the "
            "same compressor, a higher compression ratio, and less holding force of suction cups."
        ),
        keywords=(
            "altitude compressor",
            "compressor at high altitude",
            "suction cup at altitude",
            "atmospheric pressure altitude",
            "vacuum at altitude",
            "海拔 空压机",
            "高原 空压机排气量",
            "海拔 吸盘吸力",
            "大气压 海拔",
            "高原气动",
        ),
        inputs=(
            Param(
                "altitude",
                "Altitude above sea level.",
                unit="m",
                symbol="h",
                hard_min=-500.0,
                hard_max=11000.0,
                soft_max=6000.0,
                range_reason="few plants lie higher; check the unit",
            ),
            positive(
                "intake_flow",
                "Volume the compressor draws in, measured at its intake.",
                "m**3/min",
                "Q_1",
                required=False,
            ),
            Param(
                "ambient_temperature",
                "Real temperature at the intake; without it the standard temperature of the altitude is used.",
                unit="degC",
                symbol="T_a",
                required=False,
                hard_min=-90.0,
                hard_max=70.0,
            ),
            positive("gauge_pressure", "Gauge pressure of the compressed air.", "bar", "p", required=False),
            positive(
                "sea_level_vacuum",
                "Vacuum the generator reaches at sea level, in bar below the atmosphere.",
                "bar",
                "p_V0",
                required=False,
                hard_max=P_SEA,
            ),
        ),
        outputs=(
            Output("atmospheric_pressure", "Atmospheric pressure in the standard atmosphere.", "bar", "p_a"),
            Output("pressure_ratio", "That pressure over the one at sea level.", "1", "δ"),
            Output("standard_temperature", "Standard temperature at the altitude.", "degC", "T_h"),
            Output("reference_flow", "Air delivered, as free air of 1 bar and 20 °C.", "m**3/min", "Q_n"),
            Output("vacuum_at_altitude", "Vacuum the same generator reaches there.", "bar", "p_V"),
            Output("suction_force_factor", "Holding force of a suction cup over that at sea level.", "1", "f_S"),
            Output("compression_ratio", "Compression ratio at the altitude.", "1", "r_h"),
            Output("compression_ratio_sea_level", "Compression ratio at sea level.", "1", "r_0"),
        ),
        formulas=(
            "δ = (1 − 0.0065·h/288.15)^5.25588, p_a = 1.01325 bar·δ",
            "T_h = 15 °C − 0.0065·h",
            "Q_n = Q_1·p_a/(1 bar)·293.15/(T + 273.15) with T = T_a, or T_h",
            "f_S = δ, p_V = p_V0·δ",
            "r_h = (p + p_a)/p_a, r_0 = (p + 1.01325)/1.01325",
        ),
        assumptions=(
            ("Standard atmosphere: weather moves the real pressure by a few percent."),
            ("A vacuum generator reaches the same percentage of the local atmosphere at every altitude."),
        ),
        limitations=(
            ("Motors get less cooling air at altitude and may have to be derated: ask the maker."),
            (
                "The displacement of the compressor stays the same; a higher compression ratio also lowers its "
                "volumetric efficiency a little, which is left out."
            ),
        ),
        sources=(ATMOSPHERE_1976,),
        related=(
            "mechanical/F-9001",
            "mechanical/F-9304",
            "mechanical/F-9501",
            "mechanical/F-9502",
        ),
        formula=_formula,
    )
)
