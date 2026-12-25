"""mechanical/H-7206 — heat transfer coefficient of multiple glazing."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import coefficient, own, positive, saturation_pressure, scope_error
from ._gaslayer import LBL_GLAZING, filling, rayleigh, upright
from ._radiation import ZERO, emissive_power, emissivity

CALC_ID = "mechanical/H-7206"


FILM = own("Balance of panes in series", "Derived from the balance of energy at each face, solved by repetition.")


def _radiation(a: float, b: float) -> float:
    a, b = a + ZERO, b + ZERO
    return emissive_power(0.0) / ZERO**4 * (a * a + b * b) * (a + b)


def _formula(v, ctx):
    rows, ti, te = v["panes"], v["indoor_temperature"], v["outdoor_temperature"]
    if ti == te:
        raise scope_error(CALC_ID, "both temperatures are the same.", "Give a difference, such as 20 K.")
    for n, row in enumerate(rows, 1):
        if (row["gap"] > 0.0) != (n < len(rows)):
            raise CalcError(
                "missing_input", f"{CALC_ID}: every pane but the last needs a gap.", hint="The last pane has gap = 0."
            )
    wind = v["outside_convection"]
    if wind is None:
        wind = 8.07 * v["wind"] ** 0.605 if v["wind"] >= 2.0 else 12.27
    n = len(rows)
    # faces from the outside inwards: 2·j outer and 2·j + 1 inner face of pane j
    faces = [te + (ti - te) * (i + 1) / (2 * n + 1) for i in range(2 * n)]
    for _ in range(400):
        outside = wind + rows[0]["outer_emissivity"] * _radiation(faces[0], te)
        still = v["inside_convection"]
        if still is None:
            still = 1.77 * max(abs(ti - faces[-1]), 1e-6) ** 0.25
        inside = still + rows[-1]["inner_emissivity"] * _radiation(ti, faces[-1])
        chain, gaps = [1.0 / outside], []
        for j, row in enumerate(rows):
            chain.append(row["thickness"] / 1000.0 / row["conductivity"])
            if j < n - 1:
                a, b, gap = faces[2 * j + 1], faces[2 * j + 2], row["gap"] / 1000.0
                mean = (a + b) / 2.0
                gas = filling(v["gas"], v["filling"], mean)
                ra = rayleigh(gas, mean + ZERO, a - b, gap)
                nu = upright(ra)
                shine = _radiation(a, b) / (1.0 / row["inner_emissivity"] + 1.0 / rows[j + 1]["outer_emissivity"] - 1.0)
                gaps.append((nu * gas[1] / gap + shine, shine, nu, ra))
                chain.append(1.0 / gaps[-1][0])
        whole = sum(chain) + 1.0 / inside
        flux, t, change = (ti - te) / whole, te, 0.0
        for i, r in enumerate(chain):
            t += flux * r
            step = t - faces[i]
            faces[i] += 0.7 * step
            change = max(change, abs(step))
        if change < 1e-10:
            break
    out = {
        "transmittance": 1.0 / whole,
        "heat_flux": flux,
        "inner_face": faces[-1],
        "outer_face": faces[0],
        "glass_resistance": sum(chain[1:]),
        "inside_coefficient": inside,
        "outside_coefficient": outside,
    }
    if faces[-1] < ti:
        out["fog_humidity"] = saturation_pressure(CALC_ID, faces[-1]) / saturation_pressure(CALC_ID, ti)
    if gaps:
        h, shine, nu, _ = gaps[0]
        out.update(gap_coefficient=h, gap_radiation=shine / h, gap_nusselt=nu)
        if max(g[3] for g in gaps) > 2e5:
            ctx.warn("rayleigh_range", "The Rayleigh number in a gap is above 2e5, the end of the equation.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Double and multiple glazing: heat transfer coefficient in the middle of the pane",
        version="1.0.0",
        summary=(
            "Heat transfer coefficient of one to five panes with gaps of air, argon or krypton and low-emissivity "
            "coatings, with the temperature of the inner face and the humidity at which it fogs."
        ),
        keywords=(
            "glazing U-value",
            "double glazing heat transfer coefficient",
            "center of glass U-value",
            "insulating glass argon low-e",
            "triple glazing U-value",
            "low emissivity coating glass",
            "中空玻璃传热系数",
            "双层玻璃 K值",
            "三玻两腔传热系数",
            "低辐射玻璃",
            "充氩气中空玻璃",
            "玻璃中部传热系数",
            "Low-E 玻璃",
        ),
        inputs=(
            Param(
                "panes",
                "Panes from the outside to the inside.",
                kind="table",
                fields=(
                    positive("thickness", "Thickness of the pane.", "mm", "d_i"),
                    Param(
                        "gap",
                        "Gap between this pane and the next one inwards; 0 for the last pane.",
                        unit="mm",
                        symbol="s_i",
                        hard_min=0.0,
                        default=0.0,
                        default_reason="last pane",
                    ),
                    emissivity(
                        "outer_emissivity",
                        "Emissivity of the face towards the outside.",
                        "ε_o",
                        default=0.84,
                        default_reason="plain glass",
                    ),
                    emissivity(
                        "inner_emissivity",
                        "Emissivity of the face towards the room.",
                        "ε_i",
                        default=0.84,
                        default_reason="plain glass",
                    ),
                    positive(
                        "conductivity",
                        "Thermal conductivity of the pane.",
                        "W/(m*K)",
                        "k_i",
                        default=0.9,
                        default_reason="glass",
                    ),
                ),
                min_rows=1,
                max_rows=5,
            ),
            Param(
                "gas",
                "Gas in the gaps.",
                kind="choice",
                choices=("air", "argon", "krypton"),
                default="air",
                default_reason="plain insulating glass",
            ),
            Param(
                "filling",
                "Share of the gas in the gaps by volume; the rest is air.",
                unit="1",
                symbol="x_g",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="full",
            ),
            Param(
                "indoor_temperature",
                "Temperature of the room.",
                unit="degC",
                symbol="t_i",
                hard_min=-30.0,
                hard_max=60.0,
                default=21.1,
                default_reason="winter condition in the source",
            ),
            Param(
                "outdoor_temperature",
                "Temperature outdoors.",
                unit="degC",
                symbol="t_e",
                hard_min=-60.0,
                hard_max=60.0,
                default=-17.8,
                default_reason="winter condition in the source",
            ),
            Param(
                "wind",
                "Velocity of the wind.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_max=60.0,
                default=6.7,
                default_reason="winter condition in the source",
            ),
            coefficient(
                "outside_convection", "Convection coefficient outside, in place of the wind.", "h_ce", required=False
            ),
            coefficient(
                "inside_convection",
                "Convection coefficient inside; left out, natural convection.",
                "h_ci",
                required=False,
            ),
        ),
        outputs=(
            Output("transmittance", "Heat transfer coefficient in the middle of the pane.", "W/(m**2*K)", "K"),
            Output("heat_flux", "Heat flux from the room to the outside.", "W/m**2", "q"),
            Output("inner_face", "Temperature of the face towards the room.", "degC", "t_s"),
            Output("outer_face", "Temperature of the face towards the outside.", "degC", "t_so"),
            Output("fog_humidity", "Relative humidity of the room at which the inner face fogs.", "1", "RH"),
            Output("glass_resistance", "Resistance from face to face, panes and gaps.", "m**2*K/W", "R_g"),
            Output("inside_coefficient", "Coefficient inside, convection and radiation.", "W/(m**2*K)", "h_i"),
            Output("outside_coefficient", "Coefficient outside, convection and radiation.", "W/(m**2*K)", "h_e"),
            Output("gap_coefficient", "Coefficient of the first gap from the outside.", "W/(m**2*K)", "h_1"),
            Output("gap_radiation", "Share of the radiation in it.", "1", "x_r"),
            Output("gap_nusselt", "Nusselt number in it.", "1", "Nu"),
        ),
        formulas=(
            "K = q/(t_i − t_e), 1/K = 1/h_e + R_g + 1/h_i",
            "R_g = Σ d_i/k_i + Σ 1/h_g",
            "h_g = Nu·k_g/s_i + σ·(T_a⁴ − T_b⁴)/[(1/ε_i + 1/ε_o − 1)·(T_a − T_b)]",
            "Nu = [1 + (0.0303·Ra^0.402)^11]^(1/11), Ra = g·ρ²·|T_a − T_b|·s_i³·Pr/(T_m·μ²)",
            "h_i = 1.77·|t_i − t_s|^(1/4) + σ·ε_i·(T_i⁴ − T_s⁴)/(T_i − T_s)",
            "h_e = 8.07·v^0.605 (12.27 for v < 2 m/s) + σ·ε_o·(T_so⁴ − T_e⁴)/(T_so − T_e)",
            "RH = p_s(t_s)/p_s(t_i)",
        ),
        assumptions=(
            "Upright glass without sunshine, in the middle of the pane, away from the edges and the frame.",
            (
                "Room and surroundings outside have the temperature of their air and shine like black bodies: a "
                "cloudy sky."
            ),
            "Coatings change only the emissivity. Glass lets no heat radiation through.",
            "Gases at the pressure of the atmosphere, with properties that change linearly with temperature.",
        ),
        limitations=(
            (
                "The conditions are those of winter in the source, not those of ISO 10292, EN 673 or JGJ/T 151; the "
                "values of those standards differ by some percent. Put in the coefficients of the standard to come "
                "close to them."
            ),
            "The edge and the frame lose more: combine the result with them in mechanical/H-7201.",
            "The Nusselt number holds for Ra up to 2·10⁵ and heights of at least 40 gaps.",
            "Glass on a roof loses more, because the gas moves more: see mechanical/H-3204.",
            "The filling leaks out over the years. Count on some 10 % of air from the start.",
        ),
        sources=(
            LBL_GLAZING,
            FILM,
        ),
        related=(
            "mechanical/H-3204",
            "mechanical/H-7201",
            "mechanical/H-7202",
            "mechanical/H-7203",
        ),
        formula=_formula,
    )
)
