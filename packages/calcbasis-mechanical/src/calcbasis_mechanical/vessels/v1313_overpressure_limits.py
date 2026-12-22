"""mechanical/V-1313 — overpressure limits and relief device set pressures relative to the MAWP."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1313"
CASES = ("single_device", "multiple_devices", "fire")
PSI = 6.894757e-3  # MPa

UG125 = Source(
    title="ASME Boiler and Pressure Vessel Code, Section VIII Division 1, UG-125 and UG-134 (2019 and earlier; "
    "since 2021 in Section XIII, Rules for Overpressure Protection); API 520 Part I, table of pressure limits",
    license_status="method_cited",
    note="Pressure may rise above the MAWP during relief by 10 % or 3 psi, whichever is greater, with a single "
    "device; by 16 % or 4 psi with multiple devices; and by 21 % when the excess pressure comes from fire or "
    "another unexpected external heat source. A single device is set no higher than the MAWP; with multiple "
    "devices only one needs to be set at or below the MAWP and the others may be set up to 105 % of it; a "
    "supplemental device for fire may be set up to 110 %. First restated from memory; checked on 2026-12-22 "
    "against UG-125(c), (c)(1), (c)(2) and UG-134(a), (b) in the text of ASME VIII-1, 2010 edition, as incorporated by reference and reproduced in Appendix C of the Wisconsin Administrative Code, chapter SPS 341 (docs.legis.wisconsin.gov), which give the same values.",
)

LIMITS = {
    # case: (accumulation fraction, minimum accumulation in psi, first set factor, additional set factor)
    "single_device": (0.10, 3.0, 1.0, 1.0),
    "multiple_devices": (0.16, 4.0, 1.0, 1.05),
    "fire": (0.21, 0.0, 1.0, 1.10),
}


def _formula(v, ctx):
    mawp = v["mawp"]
    fraction, floor_psi, first, additional = LIMITS[v["case"]]
    accumulation = max(fraction * mawp, floor_psi * PSI)
    if accumulation > fraction * mawp:
        ctx.warn(
            "minimum_accumulation_governs",
            f"At this low MAWP the fixed allowance of {floor_psi:g} psi ({floor_psi * PSI * 1e3:.1f} kPa) is larger "
            f"than {fraction * 100:g} %.",
        )
    out = {
        "maximum_relieving_pressure": mawp + accumulation,
        "allowable_accumulation": accumulation,
        "first_device_set_limit": first * mawp,
        "additional_device_set_limit": additional * mawp,
    }
    if v["set_pressure"] is not None:
        out["allowable_overpressure"] = (mawp + accumulation) / v["set_pressure"] - 1.0
        if v["set_pressure"] > additional * mawp:
            ctx.warn(
                "set_pressure_above_limit",
                f"The set pressure ({v['set_pressure']:g} MPa) is above the highest set pressure allowed for "
                f"this case ({additional * mawp:.4g} MPa).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Overpressure limits and relief device set pressures",
        version="1.0.0",
        summary=(
            "Highest pressure a vessel may reach while its relief devices discharge, and the highest set "
            "pressures of the devices, relative to the MAWP for a single device, multiple devices and the fire "
            "case, with the overpressure available to a device at a given set pressure."
        ),
        keywords=(
            "overpressure limit",
            "accumulation",
            "set pressure",
            "relief valve setting",
            "UG-125",
            "fire case accumulation",
            "超压限值",
            "安全阀定压",
            "积聚压力",
            "整定压力",
            "火灾工况超压",
        ),
        inputs=(
            Param(
                "mawp",
                "Maximum allowable working pressure of the vessel (gauge).",
                unit="MPa",
                symbol="MAWP",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "case",
                "single_device, multiple_devices (operating cases), or fire (fire or other external heat).",
                kind="choice",
                choices=CASES,
            ),
            Param(
                "set_pressure",
                "Set pressure of the device being sized (optional; gives the overpressure available to it).",
                unit="MPa",
                symbol="P_set",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("maximum_relieving_pressure", "Highest gauge pressure allowed during relief.", "MPa", "P_max"),
            Output("allowable_accumulation", "Rise above the MAWP allowed.", "MPa", "ΔP_acc"),
            Output("first_device_set_limit", "Highest set pressure of the first (or only) device.", "MPa", "P_s1"),
            Output(
                "additional_device_set_limit",
                "Highest set pressure of additional or supplemental devices.",
                "MPa",
                "P_s2",
            ),
            Output(
                "allowable_overpressure",
                "Overpressure available at the set pressure given, as a fraction of it.",
                "1",
                "P_max/P_set − 1",
            ),
        ),
        formulas=(
            "P_max = MAWP + max(a·MAWP, ΔP_min);  a = 0.10 (single), 0.16 (multiple), 0.21 (fire)",
            "ΔP_min = 3 psi (single), 4 psi (multiple)",
            "P_s1 = MAWP;  P_s2 = 1.05·MAWP (multiple), 1.10·MAWP (fire)",
        ),
        assumptions=("Gauge pressures; vessels under ASME Section VIII Division 1.",),
        limitations=(
            "Other codes use other limits (10 % accumulation under the European and Chinese rules, with their "
            "own set pressure rules); liquid thermal relief, rupture disc tolerances and system design follow "
            "the applicable code.",
            "Relieving flow and orifice size are in mechanical/P-901 to P-911.",
        ),
        sources=(UG125,),
        related=("mechanical/P-901", "mechanical/P-909", "mechanical/V-1311", "mechanical/V-1309"),
        formula=_formula,
    )
)
