"""mechanical/A-9506 — conical pin coupling between the segments of an aluminium stage truss."""

from __future__ import annotations

from math import pi

from calcbasis import Calculation, Output, Param, Source, register

from ._en1999 import EPS, GAMMA_1, GAMMA_2, bad, en1999, load, need, passes, positive

CALC_ID = "mechanical/A-9506"


def _formula(v, ctx):
    chords, pulled = v["chords"], v["tension_chords"]
    if pulled >= chords:
        raise bad("Not all chords can be in tension from bending.", "Check chords and tension_chords.")
    moment, axial = v["moment"], v["axial_force"]
    couple = moment * 1.0e3 / v["truss_depth"]  # kN
    pull = couple / pulled + axial / chords
    push = couple / (chords - pulled) - axial / chords
    force = max(pull, push, 0.0)
    size, spigot, wall = v["pin_diameter"], v["spigot_diameter"], v["receiver_wall"]
    outer = v["receiver_diameter"]
    if size >= spigot:
        raise bad("The pin is as wide as the spigot.", "Check the two diameters.")
    if outer < spigot + 2.0 * wall * (1.0 - EPS):
        raise bad("The spigot does not fit into the receiver.", "Check diameters and wall.")
    shear = 2.0 * 0.6 * pi * size**2 / 4.0 * v["pin_strength"] / v["gamma_mp"] / 1.0e3
    pin = v["pin_proof_strength"]
    press_spigot = 1.5 * spigot * size * min(v["spigot_proof_strength"], pin) / v["gamma_m1"] / 1.0e3
    press_receiver = 1.5 * 2.0 * wall * size * min(v["receiver_proof_strength"], pin) / v["gamma_m1"] / 1.0e3
    bore = outer - 2.0 * wall
    net_spigot = pi * spigot**2 / 4.0 - size * spigot
    net_receiver = pi * (outer**2 - bore**2) / 4.0 - 2.0 * size * wall
    if net_spigot <= 0.0 or net_receiver <= 0.0:
        raise bad(
            "The hole for the pin leaves no net section.", "Check pin_diameter against the spigot and the receiver."
        )
    tear_spigot = 0.9 * net_spigot * v["spigot_strength"] / v["gamma_m2"] / 1.0e3
    tear_receiver = 0.9 * net_receiver * v["receiver_strength"] / v["gamma_m2"] / 1.0e3
    modes = [shear, press_spigot, press_receiver]
    pulling = [*modes, tear_spigot, tear_receiver]
    out = {}
    if v["chord_area"] is not None:
        weld = v["chord_area"] * need(v, "chord_haz_strength", "The welded chord") / v["gamma_m1"] / 1.0e3
        out["chord_resistance"] = weld
        modes.append(weld)
        pulling.append(weld)
    use = max(pull / min(pulling), push / min(modes), 0.0)
    out |= {
        "tension_force": pull,
        "compression_force": push,
        "coupling_resistance": min(pulling),
        "utilization": use,
        "pin_shear": shear,
        "spigot_bearing": press_spigot,
        "receiver_bearing": press_receiver,
        "spigot_tension": tear_spigot,
        "receiver_tension": tear_receiver,
        "moment_resistance": min(pulling) * pulled * v["truss_depth"] / 1.0e3,
    }
    if v["elastic_limit"] is not None and v["service_moment"] is not None:
        out["service_utilization"] = v["service_moment"] * 1.0e3 / v["truss_depth"] / pulled / v["elastic_limit"]
        passes(ctx, out["service_utilization"], "The service check against play in the pins")
    elif force > 0.0:
        ctx.warn(
            "play_not_checked",
            "Pins start to deform long before they fail. Enter the elastic limit from tests for a truss that is used again.",
        )
    passes(ctx, use, "The coupling")
    return out


def _metal(name, what, proof_symbol, strength_symbol):
    return (
        positive(f"{name}_proof_strength", f"0.2 % proof or yield strength of the {what}.", "MPa", proof_symbol),
        positive(f"{name}_strength", f"Tensile strength of the {what}.", "MPa", strength_symbol),
    )


register(
    Calculation(
        id=CALC_ID,
        name="Conical pin coupling of an aluminium stage truss",
        version="1.0.1",
        summary=(
            "Force in the chords of a stage or exhibition truss at a joint between two segments, and the strength of the spigot, "
            "the receivers and the pins that join each chord."
        ),
        keywords=(
            "stage truss conical coupler spigot pin check",
            "aluminium event truss connection chord force",
            "entertainment truss coupling pin double shear bearing",
            "舞台桁架 铝合金 插销 连接",
            "铝桁架 锥形销 套筒 接头",
            "EN 17115 truss connection",
        ),
        inputs=(
            load("moment", "Design moment in the truss at the joint.", "kN*m", "M"),
            Param(
                "axial_force",
                "Design axial force in the truss; tension positive.",
                unit="kN",
                symbol="N",
                default=0.0,
                default_reason="A beam without axial force.",
            ),
            positive("truss_depth", "Distance between the axes of the upper and lower chords.", "mm", "h"),
            positive("chords", "Number of chords.", "1", "n", whole=True, hard_max=4.0),
            positive("tension_chords", "Chords on the side that bending pulls.", "1", "n_t", whole=True),
            positive(
                "pin_diameter",
                "Pin diameter in the shear planes. For a conical pin enter the smaller of the two.",
                "mm",
                "d",
            ),
            positive("spigot_diameter", "Diameter of the solid spigot at the pin.", "mm", "D_s"),
            positive("receiver_diameter", "Outer diameter of the receiver.", "mm", "D_r"),
            positive("receiver_wall", "Wall of the receiver at the pin, on each side.", "mm", "t"),
            *_metal("pin", "pin", "f_yp", "f_up"),
            *_metal("spigot", "spigot", "f_os", "f_us"),
            *_metal("receiver", "receiver", "f_or", "f_ur"),
            positive("chord_area", "Cross-section of one chord tube.", "mm**2", "A_c", required=False),
            positive(
                "chord_haz_strength",
                "Proof strength of the chord beside the weld to the receiver.",
                "MPa",
                "f_haz",
                required=False,
            ),
            load("service_moment", "Moment under service loads.", "kN*m", "M_ser", required=False),
            positive(
                "elastic_limit",
                "Force on one coupler where lasting deformation starts, from tests of this coupler.",
                "kN",
                "F_el",
                required=False,
            ),
            GAMMA_1,
            GAMMA_2,
            positive(
                "gamma_mp",
                "Partial factor for shear of the pin.",
                "1",
                "γ_Mp",
                hard_min=1.0,
                hard_min_exclusive=False,
                hard_max=2.0,
                default=1.25,
                default_reason="Recommended value; a national annex may set another.",
            ),
        ),
        outputs=(
            Output("utilization", "Chord force over resistance.", "1", "U"),
            Output("coupling_resistance", "Tension resistance of one coupler.", "kN", "F_Rd"),
            Output("moment_resistance", "Moment that the couplers carry without axial force.", "kN*m", "M_Rd"),
            Output("tension_force", "Largest tension in a chord; negative for compression.", "kN", "F_t"),
            Output("compression_force", "Largest compression in a chord; negative for tension.", "kN", "F_c"),
            Output("pin_shear", "Resistance of the pin in double shear.", "kN", "F_1"),
            Output("spigot_bearing", "Bearing resistance in the spigot.", "kN", "F_2"),
            Output("receiver_bearing", "Bearing resistance in the receiver.", "kN", "F_3"),
            Output("spigot_tension", "Resistance of the net section of the spigot.", "kN", "F_4", intermediate=True),
            Output(
                "receiver_tension", "Resistance of the net section of the receiver.", "kN", "F_5", intermediate=True
            ),
            Output("chord_resistance", "Resistance of the chord beside the weld.", "kN", "F_6"),
            Output("service_utilization", "Service force over elastic limit.", "1", "U_ser"),
        ),
        formulas=(
            "F_t = M/(h·n_t) + N/n, F_c = M/(h·(n − n_t)) − N/n",
            "F_1 = 2·0.6·(π·d²/4)·f_up/γ_Mp",
            "F_2 = 1.5·D_s·d·min(f_os, f_yp)/γ_M1, F_3 = 1.5·2·t·d·min(f_or, f_yp)/γ_M1",
            "F_4 = 0.9·(π·D_s²/4 − d·D_s)·f_us/γ_M2",
            "F_5 = 0.9·(π·(D_r² − (D_r − 2·t)²)/4 − 2·d·t)·f_ur/γ_M2",
            "F_6 = A_c·f_haz/γ_M1",
            "F_Rd = min(F_1, …, F_6), M_Rd = F_Rd·n_t·h",
            "U = max(F_t/F_Rd, F_c/min(F_1, F_2, F_3, F_6))",
            "U_ser = M_ser/(h·n_t·F_el)",
        ),
        assumptions=(
            "Each chord has one spigot with one pin in each segment. The pin passes through the whole coupler, in double shear.",
            "The chords share the axial force evenly. The braces, not the couplers, carry the shear of the truss.",
            "A conical pin that is driven home has no play, so bending of the pin is not checked. A loose pin needs A-6108.",
        ),
        limitations=(
            "Couplers in published tests had lasting deformation from 40 to 51 kN and failed at 136 kN. So the service check often "
            "decides, and only tests of your coupler give its limit.",
            "The text of EN 17115 for temporary stage structures was not available. Its load and wear factors are not included.",
            "Check chords, braces and their welds, and couplers that also bend because loads hang beside them.",
            "Worn, bent or mixed couplers have less strength. The maker's load tables come first.",
        ),
        sources=(
            en1999("6.2.3, 8.5.14 and table 8.7", "Net section, shear and bearing of pins."),
            Source(
                title="Experimental research on pinned connections in aluminium truss girders (B. W. E. M. van Hove, F. Soetens)",
                publisher="HERON 55 (2010), pages 269 to 284",
                url="https://heronjournal.nl/55-34/7.pdf",
                license_status="method_cited",
                section="Sections 2, 5 and 6",
                note="How the coupler carries load, and tests. Method cited; text not reproduced. Read online on 2026-12-25.",
            ),
        ),
        related=("mechanical/A-6108", "mechanical/A-2002", "mechanical/A-6106"),
        formula=_formula,
    )
)
