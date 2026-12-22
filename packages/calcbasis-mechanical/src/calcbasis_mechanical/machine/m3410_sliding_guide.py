"""mechanical/M-3410 — sliding guide with an off-centre drive: pressure, friction and jamming."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import bisect, optional

CALC_ID = "mechanical/M-3410"
SLIDE = Source(
    title="Slide in a guide under a load and a tilting moment",
    license_status="own_derivation",
    note="The pressure changes linearly along the guide, p = W/(b·L) + 12·M·x/(b·L³), and acts on the opposite face where it turns negative. "
    "Friction works on both faces. A drive beside the guide makes the moment grow with its own force, so that the slide jams when "
    "L ≤ 3·μ·e. If only the ends of the guide touch, this limit falls to 2·μ·e.",
)


def _signed(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, default=0.0, default_reason="none")


def _pressed(load: float, moment: float, length: float) -> float:
    """Sum of the forces on both faces for a linear pressure."""
    load, moment = abs(load), abs(moment)
    if moment <= load * length / 6.0:
        return load
    zero = load * length**2 / (12.0 * moment)  # distance from the middle to the change of face
    steep = 6.0 * moment / length**3
    return steep * ((length / 2.0 + zero) ** 2 + (length / 2.0 - zero) ** 2)


def _formula(v, ctx):
    length, width, mu, arm = v["guide_length"], v["guide_width"], v["friction"], v["drive_offset"]
    load, base = v["normal_load"], v["process_force"]
    still = v["tilting_moment"] * 1e3 + load * v["load_offset"]
    limit = 3.0 * mu * arm
    out = {}
    if arm > 0.0:
        out["jam_safety"] = length / limit
        if length <= limit * (1.0 + 1e-12):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the slide jams; no drive force moves it.",
                hint=f"Make the guide longer than {limit:.4g} mm, or bring the drive closer to the guide.",
            )

    def lack(force: float) -> float:
        return force - base - mu * _pressed(load, still + force * arm, length)

    top = base + mu * (abs(load) + 3.0 * abs(still) / length) + 1.0
    while lack(top) <= 0.0:
        top *= 2.0
    drive = bisect(lack, 0.0, top) if base > 0.0 or abs(load) + abs(still) > 0.0 else 0.0
    moment = still + drive * arm
    area = length * width
    mean = abs(load) / area
    bend = 6.0 * abs(moment) / (width * length**2)
    out.update(
        drive_force=drive,
        friction_force=drive - base,
        moment=moment / 1e3,
        mean_pressure=mean,
        peak_pressure=mean + bend,
        opposite_pressure=max(bend - mean, 0.0),
    )
    if bend > mean * (1.0 + 1e-12):
        ctx.warn("both_faces", "The slide tilts and presses on the opposite face too. An open guide would lift off.")
    if v["speed"] is not None:
        out["peak_pv"] = out["peak_pressure"] * v["speed"]
        out["friction_power"] = out["friction_force"] * v["speed"]
        if v["allowable_pv"] is not None and out["peak_pv"] > v["allowable_pv"]:
            ctx.warn("pv_too_high", "The product of pressure and speed is too high. The guide wears or gets hot.")
    if v["allowable_pressure"] is not None:
        out["utilization"] = 100.0 * out["peak_pressure"] / v["allowable_pressure"]
        if out["utilization"] > 100.0:
            ctx.warn("pressure_too_high", "The pressure at the end of the guide is too high.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sliding guide: pressure, drive force and jamming",
        version="1.0.0",
        summary="Pressure along a sliding guide under a load and a tilting moment, the drive force with its friction when the drive sits beside the "
        "guide, and whether the slide jams like a drawer.",
        keywords=(
            "sliding guide",
            "drawer effect",
            "guide jamming",
            "slideway pressure",
            "guide length to offset ratio",
            "stick guide friction",
            "2:1 rule",
            "滑动导轨",
            "导轨比压",
            "抽屉效应",
            "导向长度",
            "滑块卡死",
            "偏心驱动自锁",
        ),
        inputs=(
            positive("guide_length", "Length of the slide in the guide.", "mm", "L"),
            positive(
                "guide_width",
                "Width of a guide face; add up faces side by side. For a round column its diameter.",
                "mm",
                "b",
            ),
            Param(
                "friction",
                "Friction coefficient of the guide.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "drive_offset",
                "Distance of the drive from the middle of the guide, at right angles to the travel.",
                unit="mm",
                symbol="e",
                default=0.0,
                default_reason="drive in line with the guide",
                hard_min=0.0,
            ),
            Param(
                "process_force",
                "Force along the travel that the drive has to overcome besides friction, in line with the guide.",
                unit="N",
                symbol="F_p",
                default=0.0,
                default_reason="friction only",
                hard_min=0.0,
            ),
            _signed("normal_load", "Load at right angles to the guide.", "N", "W"),
            _signed(
                "load_offset",
                "Distance of this load from the middle of the slide, along the travel; plus if it tilts like the drive.",
                "mm",
                "x_W",
            ),
            _signed(
                "tilting_moment", "Other moment that tilts the slide; plus if it tilts like the drive.", "N*m", "M_0"
            ),
            optional("speed", "Sliding speed.", "m/s", "v"),
            optional("allowable_pressure", "Allowable pressure of the guide material.", "MPa", "p_zul"),
            optional("allowable_pv", "Allowable product of pressure and speed.", "MPa*m/s", "pv_zul"),
        ),
        outputs=(
            Output("drive_force", "Force of the drive.", "N", "Q"),
            Output("friction_force", "Friction in the guide.", "N", "R"),
            Output("jam_safety", "Length of the guide over the length at which it jams.", "1", "S_j"),
            Output("peak_pressure", "Largest pressure, at one end.", "MPa", "p_max"),
            Output("mean_pressure", "Pressure of the load alone.", "MPa", "p_m"),
            Output("opposite_pressure", "Largest pressure on the opposite face.", "MPa", "p_g"),
            Output("moment", "Tilting moment while driving.", "N*m", "M"),
            Output("peak_pv", "Largest pressure times speed.", "MPa*m/s", "pv"),
            Output("friction_power", "Heat from friction.", "W", "P_R"),
            Output("utilization", "Largest pressure over the allowable one.", "percent", "U"),
        ),
        formulas=(
            "Q = F_p + R, M = M_0 + W·x_W + Q·e",
            "|M| ≤ |W|·L/6: R = μ·|W|",
            "else: R = μ·(6·|M|/L³)·[(L/2 + x_0)² + (L/2 − x_0)²], x_0 = |W|·L²/(12·|M|)",
            "S_j = L/(3·μ·e)",
            "p_m = |W|/(L·b), p_max = p_m + 6·|M|/(b·L²), p_g = 6·|M|/(b·L²) − p_m ≥ 0",
            "pv = p_max·v, P_R = R·v, U = p_max/p_zul",
        ),
        assumptions=(
            "Guide and slide are stiff and fit closely, and the friction coefficient does not change with pressure.",
            "Both faces of the guide lie close together, so that their friction forces make no moment.",
        ),
        limitations=(
            "With much play only the ends touch. The pressure there is far higher; keep L well above 2·μ·e in any case.",
            "Standstill friction decides whether the slide starts.",
        ),
        sources=(SLIDE,),
        related=("mechanical/M-3404", "mechanical/M-3503"),
        formula=_formula,
    )
)
