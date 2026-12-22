"""mechanical/L-9202 — lateral pressure of fresh concrete on formwork, GB 50666-2011 A.0.4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-9202"


def _formula(v, ctx):
    unit, height, rate, slump = v["concrete_unit_weight"], v["concrete_height"], v["placing_rate"], v["slump"]
    if v["setting_time"] is not None and v["concrete_temperature"] is not None:
        raise CalcError("conflicting_inputs", f"{CALC_ID}: give setting_time or concrete_temperature, not both.", hint="A tested setting time comes first.")  # fmt: skip
    hydrostatic = unit * height
    out = {"hydrostatic_pressure": hydrostatic}
    pressure = hydrostatic
    if rate > 10.0 or slump > 180.0:
        ctx.warn("full_head", "Above 10 m/h or a slump of 180 mm the full hydrostatic pressure counts.")
    else:
        time = v["setting_time"]
        if time is None:
            if v["concrete_temperature"] is None:
                raise CalcError("missing_input", f"{CALC_ID}: give setting_time or concrete_temperature.", hint="Without tests t_0 = 200/(T + 15) h.")  # fmt: skip
            time = 200.0 / (v["concrete_temperature"] + 15.0)
        beta = 0.85 if slump <= 90.0 else 0.9 if slump <= 130.0 else 1.0
        out["rate_pressure"] = 0.28 * unit * time * beta * math.sqrt(rate)
        out["setting_time"] = time
        out["slump_factor"] = beta
        pressure = min(hydrostatic, out["rate_pressure"])
    head = pressure / unit
    out["pressure"] = pressure
    out["effective_head"] = head
    out["force_per_width"] = pressure * (height - head / 2.0) + v["discharge_load"] * head
    out["combined_pressure"] = pressure + v["discharge_load"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lateral pressure of fresh concrete on formwork (GB 50666)",
        version="1.0.0",
        summary="Greatest lateral pressure of fresh concrete on wall and column formwork to GB 50666-2011, with the effective head, the horizontal load from placing and the force per width.",
        keywords=(
            "GB 50666",
            "formwork pressure",
            "fresh concrete lateral pressure",
            "placing rate",
            "slump",
            "shuttering",
            "effective head",
            "模板侧压力",
            "新浇混凝土侧压力",
            "浇筑速度",
            "坍落度",
            "有效压头",
        ),
        inputs=(
            Param(
                "concrete_height",
                "Height of fresh concrete above the lowest point of the form.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "placing_rate",
                "Placing rate: height placed over the time needed.",
                unit="m/h",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "slump",
                "Slump of the concrete.",
                unit="mm",
                symbol="s",
                hard_min=50.0,
                hard_min_exclusive=True,
                hard_max=300.0,
            ),
            Param(
                "setting_time",
                "Initial setting time from tests.",
                unit="h",
                symbol="t_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=72.0,
            ),
            Param(
                "concrete_temperature",
                "Concrete temperature, used when the setting time is not tested.",
                unit="degC",
                symbol="T",
                required=False,
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "concrete_unit_weight",
                "Unit weight of the fresh concrete.",
                unit="kN/m^3",
                symbol="γ_c",
                default=24.0,
                default_reason="Ordinary concrete, A.0.2.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "discharge_load",
                "Horizontal load from placing the concrete, from Table A.0.6; it acts within the effective head.",
                unit="kN/m^2",
                symbol="q_2",
                default=0.0,
                default_reason="Not included.",
                hard_min=0.0,
                hard_max=20.0,
            ),
        ),
        outputs=(
            Output("pressure", "Greatest characteristic lateral pressure.", "kN/m^2", "F"),
            Output("effective_head", "Depth over which the pressure grows.", "m", "h"),
            Output("force_per_width", "Total force per width of form, with the load from placing.", "kN/m", "P"),
            Output("combined_pressure", "Lateral pressure plus the load from placing.", "kN/m^2", "F + q_2"),
            Output("hydrostatic_pressure", "Hydrostatic pressure.", "kN/m^2", "F_2"),
            Output("rate_pressure", "Pressure from the placing rate.", "kN/m^2", "F_1"),
            Output("setting_time", "Initial setting time used.", "h", "t_0"),
            Output("slump_factor", "Slump factor.", "1", "β"),
        ),
        formulas=(
            "F_1 = 0.28 γ_c t_0 β V^(1/2), F_2 = γ_c H",
            "F = min(F_1, F_2); F = F_2 for V > 10 m/h or a slump above 180 mm",
            "t_0 = 200/(T + 15) without tests; β = 0.85, 0.9, 1.0 for slumps up to 90, 130, 180 mm",
            "h = F/γ_c, P = F (H − h/2) + q_2 h",
        ),
        assumptions=(
            "The concrete is compacted with internal vibrators.",
            "The pressure grows linearly over the effective head and then stays the same.",
        ),
        limitations=(
            "Characteristic values without partial factors.",
            "The code gives no slump factor for slumps of 50 mm and less.",
            "External vibrators, concrete pumped in from below and self-compacting concrete need the full head or more.",
            "ACI 347 and EN 12812 use other formulas.",
        ),
        sources=(
            Source(
                title="GB 50666-2011, Code for construction of concrete structures",
                publisher="Ministry of Housing and Urban-Rural Development of the PRC",
                license_status="method_cited",
                section="Appendix A, A.0.2, A.0.4, A.0.6, Eq. A.0.4-1, A.0.4-2, Figure A.0.4",
                note="Lateral pressure formulas, slump factor, setting time and pressure diagram. Read from the text and formula images of a public full-text copy with commentary (yuanlin8.com).",
            ),
        ),
        related=(
            "mechanical/L-9201",
            "mechanical/L-1301",
        ),
        formula=_formula,
    )
)
