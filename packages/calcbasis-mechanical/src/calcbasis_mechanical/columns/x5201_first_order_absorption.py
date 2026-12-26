"""mechanical/X-5201 — absorption with a first-order reaction in film and bulk."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._common import inner_fraction, own, positive, scope_error

CALC_ID = "mechanical/X-5201"


FILM_REACTION = own(
    "Film model with a first-order reaction",
    "Diffusion and reaction in the film solved in closed form; what leaves the film reacts in the bulk behind it.",
)
NOTES = Source(
    title="Absorption with chemical reaction, equations 4.49 to 4.54",
    publisher="NPTEL, Indian Institute of Technology Guwahati, Mass Transfer Operation I",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103035/module4/lec6.pdf",
    note="Open lecture notes.",
)


def _formula(v, ctx):
    d, kl, area, holdup = v["diffusivity"], v["film_coefficient"], v["interfacial_area"], v["liquid_holdup"]
    hatta, ratio = math.sqrt(v["rate_constant"] * d) / kl, holdup * kl / (area * d)
    if ratio < 1.0:
        raise scope_error(
            CALC_ID, "the film would take more room than there is liquid.", "Check area, hold-up and film coefficient."
        )
    if hatta < 1e-6:
        raise scope_error(CALC_ID, "there is practically no reaction.", "Use a calculation for physical absorption.")
    if hatta > 300.0:
        bulk = 0.0
    else:
        bulk = 1.0 / (math.cosh(hatta) + (ratio - 1.0) * hatta * math.sinh(hatta))
    fast = hatta / math.tanh(hatta)
    if hatta < 0.1:
        # flux = reaction in the bulk + reaction in the film, by the series of the profile for a thin film
        behind = (ratio - 1.0) * hatta**2 * bulk
        inside = hatta * (math.tanh(0.5 * hatta)) * (1.0 + bulk)
        factor = behind + inside
    else:
        factor = fast - (hatta * bulk / math.sinh(hatta) if bulk else 0.0)
    out = {
        "hatta": hatta,
        "volume_ratio": ratio,
        "enhancement": factor,
        "fast_enhancement": fast,
        "bulk_ratio": bulk,
        "film_share": max(0.0, 1.0 - (ratio - 1.0) * hatta**2 * bulk / factor),
        "utilization": factor / (ratio * hatta**2),
    }
    if v["interface_concentration"] is not None:
        flux = factor * kl * v["interface_concentration"]
        out.update(flux=flux, volumetric_rate=flux * area)
    if hatta > 3.0:
        ctx.warn("fast", "Ha above 3: all reacts in the film. Interface counts, as in packed columns and sprays.")
    elif hatta < 0.3 and bulk > 0.9:
        ctx.warn("kinetic", "The liquid is nearly saturated: its volume counts, as in bubble columns and tanks.")
    elif hatta < 0.3:
        ctx.warn("slow", "The reaction runs in the bulk and the transfer to it limits: k_L·a counts.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Absorption with a first-order reaction in film and bulk: regime, enhancement and use of the liquid",
        version="1.0.0",
        summary=(
            "Absorption of a gas that reacts by a reaction of first order in the liquid, with the share that "
            "reacts in the film and in the bulk, the enhancement of the transfer, the use of the liquid volume "
            "and the kind of contactor that fits."
        ),
        keywords=(
            "absorption with first order reaction",
            "Hatta number first order",
            "film and bulk reaction",
            "slow reaction absorption",
            "liquid utilization",
            "Hinterland ratio",
            "bubble column or packed column",
            "一级反应吸收",
            "慢反应吸收",
            "液膜反应",
            "液相利用率",
            "鼓泡塔还是填料塔",
            "哈塔数 一级反应",
        ),
        inputs=(
            positive(
                "rate_constant",
                "Rate constant of first order; for a reactant in excess the constant of second order times its concentration.",
                "1/s",
                "k_1",
            ),
            positive("diffusivity", "Diffusion coefficient of the dissolved gas.", "m**2/s", "D"),
            positive(
                "film_coefficient", "Mass transfer coefficient of the liquid film without reaction.", "m/s", "k_L"
            ),
            positive("interfacial_area", "Interface per volume of the contactor.", "1/m", "a"),
            inner_fraction("liquid_holdup", "Share of the liquid in the volume of the contactor.", "ε_L"),
            positive(
                "interface_concentration",
                "Concentration of the dissolved gas at the interface.",
                "mol/m**3",
                "c_i",
                required=False,
            ),
        ),
        outputs=(
            Output("hatta", "Hatta number.", "1", "Ha"),
            Output("volume_ratio", "Volume of the liquid over that of the film.", "1", "β"),
            Output("enhancement", "Flux at the interface over k_L·c_i.", "1", "E"),
            Output("fast_enhancement", "The same if no gas reached the bulk.", "1", "E_f"),
            Output("bulk_ratio", "Dissolved gas in the bulk over that at the interface.", "1", "c_r"),
            Output("film_share", "Share of the gas that reacts in the film.", "1", "s_F"),
            Output("utilization", "Rate over that with the whole liquid saturated.", "1", "η_L"),
            Output("flux", "Flux at the interface.", "mol/(m**2*s)", "N_A"),
            Output("volumetric_rate", "Absorption per volume of the contactor.", "mol/(m**3*s)", "r_V"),
        ),
        formulas=(
            "Ha = (k_1·D)^(1/2)/k_L",
            "δ = D/k_L, β = ε_L/(a·δ)",
            "c_r = 1/[cosh Ha + (β − 1)·Ha·sinh Ha]",
            "E = Ha·(cosh Ha − c_r)/sinh Ha",
            "E_f = Ha/tanh Ha",
            "s_F = 1 − (β − 1)·Ha^2·c_r/E",
            "η_L = E/(β·Ha^2)",
            "N_A = E·k_L·c_i, r_V = N_A·a",
        ),
        assumptions=(
            "Film model, steady state, liquid mixed behind the film, no dissolved gas in the liquid that enters.",
            ("Irreversible reaction of first order in the dissolved gas; the resistance of the gas film is left out."),
        ),
        limitations=(
            "When the reactant runs short in the film the rate is lower: check with mechanical/X-5203.",
            "Data for k_L and a from tests without reaction hold for the same flow and the same liquid only.",
        ),
        sources=(
            FILM_REACTION,
            NOTES,
        ),
        related=(
            "mechanical/X-5203",
            "mechanical/X-5101",
            "mechanical/X-1107",
        ),
        formula=_formula,
    )
)
