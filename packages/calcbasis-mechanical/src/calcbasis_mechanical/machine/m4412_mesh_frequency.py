"""mechanical/M-4412 — mesh frequency, sidebands and hunting tooth frequency of a gear pair."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._drive import positive, whole

CALC_ID = "mechanical/M-4412"

KINEMATICS = Source(
    title="Frequencies of a gear pair",
    license_status="own_derivation",
    note="The mesh repeats once per tooth. A fault on one gear repeats once per turn of that gear and modulates the mesh, which "
    "gives lines at the mesh frequency plus and minus the speed of that gear. The same two teeth meet again after "
    "lcm(z_1, z_2) meshes.",
)


def _formula(v, ctx):
    z1 = whole(CALC_ID, v["teeth_1"], "the number of teeth of gear 1", 1)
    z2 = whole(CALC_ID, v["teeth_2"], "the number of teeth of gear 2", 1)
    order = whole(CALC_ID, v["harmonic"], "the harmonic", 1)
    band = whole(CALC_ID, v["sideband"], "the order of the sideband", 1)
    f1 = v["speed"] / 60.0
    mesh = f1 * z1
    f2 = mesh / z2
    common = math.gcd(z1, z2)
    cycle = z1 * z2 // common
    line = order * mesh
    if common > 1:
        ctx.warn(
            "common_divisor",
            f"The numbers of teeth share the divisor {common}: each tooth only meets {z2 // common} of the {z2} teeth of gear 2, "
            "so a damaged tooth always hits the same ones. One tooth more or less spreads the wear.",
        )
    return {
        "mesh_frequency": mesh,
        "shaft_frequency_1": f1,
        "shaft_frequency_2": f2,
        "speed_2": 60.0 * f2,
        "harmonic_frequency": line,
        "sideband_1_low": line - band * f1,
        "sideband_1_high": line + band * f1,
        "sideband_2_low": line - band * f2,
        "sideband_2_high": line + band * f2,
        "hunting_frequency": mesh / cycle,
        "hunting_turns": cycle // z1,
        "common_divisor": common,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gear mesh frequency and sidebands",
        version="1.0.0",
        summary=(
            "Mesh frequency of a gear pair, its harmonics, the sidebands of both shafts and the frequency at which the same two "
            "teeth meet again, for vibration measurements and for choosing numbers of teeth."
        ),
        keywords=(
            "gear mesh frequency",
            "tooth mesh frequency",
            "GMF",
            "sidebands",
            "hunting tooth frequency",
            "gearbox vibration analysis",
            "啮合频率",
            "边频",
            "齿轮箱振动",
            "齿轮故障频率",
            "追逐齿",
        ),
        inputs=(
            positive("teeth_1", "Number of teeth of gear 1.", None, "z_1"),
            positive("teeth_2", "Number of teeth of gear 2.", None, "z_2"),
            positive("speed", "Speed of gear 1.", "rpm", "n_1"),
            positive(
                "harmonic",
                "Multiple of the mesh frequency around which the sidebands are given.",
                None,
                "k",
                required=False,
                default=1.0,
                default_reason="mesh frequency itself",
            ),
            positive(
                "sideband",
                "Order of the sidebands.",
                None,
                "j",
                required=False,
                default=1.0,
                default_reason="first pair of sidebands",
            ),
        ),
        outputs=(
            Output("mesh_frequency", "Mesh frequency.", "Hz", "f_z"),
            Output("shaft_frequency_1", "Turns of gear 1 per second.", "Hz", "f_1"),
            Output("shaft_frequency_2", "Turns of gear 2 per second.", "Hz", "f_2"),
            Output("speed_2", "Speed of gear 2.", "rpm", "n_2"),
            Output("harmonic_frequency", "Chosen harmonic of the mesh frequency.", "Hz", "f_k"),
            Output("sideband_1_low", "Lower sideband from gear 1.", "Hz", "f_1−"),
            Output("sideband_1_high", "Upper sideband from gear 1.", "Hz", "f_1+"),
            Output("sideband_2_low", "Lower sideband from gear 2.", "Hz", "f_2−"),
            Output("sideband_2_high", "Upper sideband from gear 2.", "Hz", "f_2+"),
            Output("hunting_frequency", "How often the same two teeth meet.", "Hz", "f_h"),
            Output("hunting_turns", "Turns of gear 1 until the same two teeth meet again.", "1", "N_h"),
            Output("common_divisor", "Largest common divisor of the numbers of teeth.", "1", "g"),
        ),
        formulas=(
            "f_1 = n_1/60, f_z = z_1·f_1 = z_2·f_2",
            "f_k = k·f_z, sidebands f_k ± j·f_1 and f_k ± j·f_2",
            "f_h = f_z·g/(z_1·z_2), N_h = z_2/g, g = gcd(z_1, z_2)",
        ),
        assumptions=("Both gears turn about fixed axes at constant speed.",),
        limitations=(
            "Planetary sets have the mesh frequency relative to the carrier; use mechanical/M-4701.",
            "Bearing and motor frequencies are not included, and amplitudes cannot be predicted.",
        ),
        sources=(KINEMATICS,),
        related=("mechanical/M-4701", "mechanical/M-4019", "mechanical/M-2109"),
        formula=_formula,
    )
)
