"""mechanical/V-9404 — air-side pressure drop of a bank of high-fin tubes (ESDU method)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .v9403_air_side_coefficient import GEOMETRY_INPUTS, bank_geometry

CALC_ID = "mechanical/V-9404"

ESDU = Source(
    title="ESDU 86022, High-fin staggered tube banks: heat transfer and pressure drop for turbulent single "
    "phase gas flow (1986), as described in Hewitt, Shires and Bott, Process Heat Transfer, CRC Press, 1994",
    license_status="method_cited",
    note="Δp = (K_a + N_r·K_f)·ρ·V_max²/2, with the loss per row "
    "K_f = 4.567·Re^(−0.242)·(A/A_o)^0.504·(P_t/d_r)^(−0.376)·(P_l/d_r)^(−0.546) and the entry and exit loss "
    "K_a = 1 + σ², σ being the smallest flow area over the face area. Neither document was read; the "
    "equation is as coded in the open-source ht library (C. Bell, dP_ESDU_high_fin), which gives the data "
    "range as Reynolds numbers of 5000 to 50 000, 4 to 11 fins per inch and tubes of 3/8 to 2 inches. For "
    "ht's documented example (485.63 Pa) this calculation gives a value within 0.6 %: ht's face area "
    "includes half a pitch of side clearance, which changes σ slightly. The Robinson-Briggs equation named "
    "in older texts is not used because no readable source for its constants was found.",
)


def _formula(v, ctx):
    geo = bank_geometry(v, CALC_ID)
    d = v["root_diameter"]
    rows = v["tube_rows"]
    k_f = 4.567 * geo["reynolds"] ** -0.242 * geo["area_ratio"] ** 0.504
    k_f *= (v["transverse_pitch"] / d) ** -0.376 * (v["longitudinal_pitch"] / d) ** -0.546
    k_a = 1.0 + geo["contraction"] ** 2
    head = v["air_density"] * geo["v_max"] ** 2 / 2.0
    if not 5000.0 <= geo["reynolds"] <= 50000.0:
        ctx.warn(
            "outside_correlation_range",
            f"Re = {geo['reynolds']:.4g} is outside 5000 to 50 000, the range of the data.",
        )
    return {
        "pressure_drop": (k_a + rows * k_f) * head,
        "row_loss_coefficient": k_f,
        "entry_exit_coefficient": k_a,
        "maximum_velocity": geo["v_max"],
        "reynolds_number": geo["reynolds"],
        "area_ratio": geo["area_ratio"],
        "contraction_ratio": geo["contraction"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Air-side pressure drop of high-fin tube banks (ESDU)",
        version="1.0.0",
        summary=(
            "Static pressure drop of air across a staggered bank of high-fin tubes, as in air-cooled heat "
            "exchangers, by the ESDU method: a loss per tube row plus the entry and exit loss, on the "
            "velocity in the smallest flow area."
        ),
        keywords=(
            "air cooler pressure drop",
            "air side pressure drop",
            "finned tube bank pressure drop",
            "fan static pressure",
            "high fin tubes",
            "ESDU 86022",
            "空冷器压降",
            "空气侧压降",
            "翅片管束阻力",
            "风机静压",
            "空冷器风阻",
        ),
        inputs=(
            *GEOMETRY_INPUTS,
            Param(
                "tube_rows",
                "Number of tube rows the air crosses.",
                unit="1",
                symbol="N_r",
                whole=True,
                hard_min=1.0,
                hard_max=30.0,
            ),
        ),
        outputs=(
            Output("pressure_drop", "Static pressure drop of the air across the bundle.", "Pa", "Δp"),
            Output("maximum_velocity", "Air velocity in the smallest flow area.", "m/s", "V_max"),
            Output("reynolds_number", "Reynolds number ρ·V_max·d_r/μ.", "", "Re"),
            Output("row_loss_coefficient", "Loss coefficient per row.", "", "K_f", intermediate=True),
            Output("entry_exit_coefficient", "Entry and exit loss coefficient.", "", "K_a", intermediate=True),
            Output("area_ratio", "Finned surface over bare tube surface.", "", "A/A_o", intermediate=True),
            Output("contraction_ratio", "Smallest flow area over face area.", "", "σ", intermediate=True),
        ),
        formulas=(
            "K_f = 4.567·Re^(−0.242)·(A/A_o)^0.504·(P_t/d_r)^(−0.376)·(P_l/d_r)^(−0.546)",
            "K_a = 1 + σ²",
            "Δp = (K_a + N_r·K_f)·ρ·V_max²/2",
        ),
        assumptions=(
            "Staggered bank of round tubes with plain circular fins; air density constant across the bundle.",
            "Uniform approach velocity over the face.",
        ),
        limitations=(
            "The bundle only: fan ring, plenum, louvres, steam coils and screens add to the fan static pressure.",
            "Not for in-line banks or low-fin tubes.",
        ),
        sources=(ESDU,),
        related=("mechanical/V-9403", "mechanical/V-9203", "mechanical/V-8504"),
        formula=_formula,
    )
)
