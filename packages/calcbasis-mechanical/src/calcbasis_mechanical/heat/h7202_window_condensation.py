"""mechanical/H-7202 — check of windows against condensation to GB 50176."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import coefficient, dew_point, fraction, gb50176, saturation_pressure, scope_error, temperature

CALC_ID = "mechanical/H-7202"


GB_DEW = gb50176(
    "Section C.6, clause 3.2.2",
    "Read for the check of the inner surface of frame, glass and glass edge against the dew point.",
)


def _formula(v, ctx):
    room, outdoors = v["indoor_temperature"], v["outdoor_temperature"]
    if outdoors >= room:
        raise scope_error(CALC_ID, "it is not colder outdoors than in the room.", "Check the temperatures.")
    if v["humidity"] <= 0.0:
        raise scope_error(CALC_ID, "dry air has no dew point.", "Check the humidity.")
    wet = saturation_pressure(CALC_ID, room)
    dew, surfaces = dew_point(CALC_ID, v["humidity"] * wet), []
    for n, row in enumerate(v["parts"], 1):
        if row["transmittance"] >= row["inner_coefficient"]:
            raise scope_error(
                CALC_ID,
                f"part {n} passes more heat than its inner surface can take up.",
                "transmittance includes both films, so it is below inner_coefficient.",
            )
        surfaces.append(room - (room - outdoors) * row["transmittance"] / row["inner_coefficient"])
    coldest = min(surfaces)
    n = surfaces.index(coldest)
    below = sum(1 for t in surfaces if t < dew - 1e-9)
    if below:
        ctx.warn("condensation", "Water condenses on the inside of the window.")
    return {
        "dew_point": dew,
        "coldest_surface": coldest,
        "coldest_part": float(n + 1),
        "margin": coldest - dew,
        "largest_humidity": saturation_pressure(CALC_ID, coldest) / wet,
        "largest_transmittance": v["parts"][n]["inner_coefficient"] * (room - dew) / (room - outdoors),
        "condensing_parts": float(below),
        "acceptable": float(below == 0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Window or curtain wall: check against condensation on the inside (GB 50176)",
        version="1.0.0",
        summary=(
            "Inner surface temperature of glass, glass edge and frame against the dew point of the room, the "
            "largest indoor humidity without condensation and the heat transfer coefficient each part may have."
        ),
        keywords=(
            "window condensation",
            "condensation on glass",
            "frame condensation check",
            "dew point window",
            "inner surface temperature of glass",
            "window sweating",
            "门窗结露",
            "抗结露验算",
            "玻璃内表面温度",
            "窗框结露",
            "露点温度",
            "幕墙结露",
        ),
        inputs=(
            Param(
                "parts",
                "Parts of the window: middle of the glass, edge of the glass, frame and others.",
                kind="table",
                fields=(
                    coefficient(
                        "transmittance", "Heat transfer coefficient of the part, inner and outer films included.", "K_i"
                    ),
                    coefficient(
                        "inner_coefficient",
                        "Surface coefficient on the inside of the part, computed by JGJ/T 151.",
                        "α_i",
                    ),
                ),
                min_rows=1,
                max_rows=10,
            ),
            temperature("indoor_temperature", "Indoor design temperature.", "t_i"),
            temperature("outdoor_temperature", "Outdoor design temperature, clause 3.2.2.", "t_e"),
            fraction("humidity", "Relative humidity of the room.", "φ_i"),
        ),
        outputs=(
            Output("dew_point", "Dew point of the room.", "degC", "t_d"),
            Output("coldest_surface", "Lowest temperature of an inner surface.", "degC", "θ_min"),
            Output("coldest_part", "Number of the coldest part.", "1", "n"),
            Output("margin", "Lowest surface temperature less the dew point.", "K", "Δt"),
            Output("largest_humidity", "Largest relative humidity without condensation.", "1", "φ_max"),
            Output("largest_transmittance", "Largest K the coldest part may have.", "W/(m**2*K)", "K_max"),
            Output("condensing_parts", "Number of parts below the dew point.", "1", "N_c"),
            Output("acceptable", "1 = no part condenses, 0 = one or more do.", "1", "k"),
        ),
        formulas=(
            "θ = t_i − (t_i − t_e)·K_i/α_i, with R = 1/K_i (C.6.3)",
            "θ_min ≥ t_d(t_i, φ_i)",
            "φ_max = p_s(θ_min)/p_s(t_i)",
            "K_max = α_i·(t_i − t_d)/(t_i − t_e)",
        ),
        assumptions=(
            (
                "R in the code is the resistance from air to air, so that its inverse is the heat transfer "
                "coefficient of the part."
            ),
            "The room is warmer than the outdoors, and the air of the room reaches the window.",
        ),
        limitations=(
            "The code asks for this over 90 % of the area of each part: corners and hardware may be wet.",
            "Curtains, deep reveals and furniture cool the inner surface.",
            "Surface coefficients have to be computed by JGJ/T 151; a lower one inside makes the surface colder.",
        ),
        sources=(GB_DEW,),
        related=(
            "mechanical/H-7003",
            "mechanical/H-7201",
            "mechanical/H-5201",
            "mechanical/H-3209",
        ),
        formula=_formula,
    )
)
