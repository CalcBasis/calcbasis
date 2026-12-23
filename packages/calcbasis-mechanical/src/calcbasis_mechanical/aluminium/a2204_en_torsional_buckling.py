"""mechanical/A-2204 — torsional and torsional-flexural buckling of aluminium struts (EN 1999-1-1)."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import (
    EN_NOTE,
    EPS,
    GAMMA_1,
    PROOF,
    SHEAR,
    TORSIONAL,
    YOUNG,
    bad,
    choice,
    en1999,
    euler,
    load,
    passes,
    positive,
    reduction,
)

CALC_ID = "mechanical/A-2204"


def lowest_root(in_y, in_z, twist, share_y, share_z):
    """Smallest root of (I.13), divided by is**2; share = alpha*ys**2/is**2 and alpha*zs**2/is**2."""

    def left(n):
        return (in_y - n) * (in_z - n) * (twist - n) - share_z * n * n * (in_y - n) - share_y * n * n * (in_z - n)

    low, high = 0.0, min(in_y, in_z, twist)
    for _ in range(200):
        middle = 0.5 * (low + high)
        if left(middle) > 0.0:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def _formula(v, ctx):
    area, counted = v["area"], v["effective_area"] or v["area"]
    if counted > area * (1.0 + EPS):
        raise bad("The effective area is above the gross area.", "Check the two areas.")
    ys, zs = v["shear_centre_y"], v["shear_centre_z"]
    polar = (v["inertia_y"] + v["inertia_z"]) / area + ys**2 + zs**2
    in_y, in_z = euler(v["inertia_y"], v["length_y"]), euler(v["inertia_z"], v["length_z"])
    twist = (SHEAR * v["torsion_constant"] + pi**2 * YOUNG * v["warping_constant"] / v["length_twist"] ** 2) / polar
    twist /= 1.0e3
    critical = lowest_root(
        in_y, in_z, twist, v["boundary_factor_y"] * ys**2 / polar, v["boundary_factor_z"] * zs**2 / polar
    )
    relative = sqrt(counted * v["proof_strength"] / (critical * 1.0e3))
    chi = reduction(relative, *TORSIONAL[v["section"]])
    resistance = chi * counted * v["proof_strength"] / v["gamma_m1"] / 1.0e3
    use = v["force"] / resistance
    passes(ctx, use, "The strut")
    return {
        "utilization": use,
        "resistance": resistance,
        "critical_force": critical,
        "relative_slenderness": relative,
        "reduction_factor": chi,
        "critical_force_twist": twist,
        "critical_force_y": in_y,
        "critical_force_z": in_z,
        "polar_radius": sqrt(polar),
    }


def _centre(name, axis, symbol):
    return Param(
        name,
        f"Distance from the centroid to the shear centre along the {axis} axis; 0 if the section is symmetrical about "
        "the other axis.",
        unit="mm",
        symbol=symbol,
        default=0.0,
        default_reason="Shear centre and centroid at the same height, as in a doubly symmetrical section.",
    )


def _boundary(name, axis, symbol):
    return positive(
        name,
        f"Factor of table I.6 for bending about the {axis} axis with twisting: 1 if both have the same end conditions.",
        "1",
        symbol,
        hard_max=1.0,
        default=1.0,
        default_reason="On the safe side.",
    )


register(
    Calculation(
        id=CALC_ID,
        name="Torsional buckling of aluminium struts (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Critical force, slenderness and resistance of an aluminium strut that twists as it buckles, by Eurocode 9 "
            "annex I, for channels, angles, tees and any other open section."
        ),
        keywords=(
            "torsional flexural buckling aluminium Eurocode 9",
            "aluminum channel angle tee column twisting",
            "annex I critical axial force aluminium",
            "欧标铝合金 弯扭屈曲",
            "EN 1999 扭转屈曲 开口截面 铝",
        ),
        inputs=(
            load("force", "Design compression force.", "kN", "N_Ed"),
            choice(
                "section",
                "radiating for angles, tees and crosses made only of plain outstands, otherwise general.",
                "general",
                "radiating",
            ),
            positive("area", "Gross area.", "mm**2", "A"),
            positive(
                "effective_area",
                "Effective area with local buckling and soft zones; for radiating sections with soft zones only.",
                "mm**2",
                "A_eff",
                required=False,
            ),
            positive("inertia_y", "Second moment of area about the y axis.", "mm**4", "I_y"),
            positive("inertia_z", "Second moment of area about the z axis.", "mm**4", "I_z"),
            positive("torsion_constant", "Torsion constant.", "mm**4", "I_t"),
            load("warping_constant", "Warping constant.", "mm**6", "I_w"),
            _centre("shear_centre_y", "y", "y_s"),
            _centre("shear_centre_z", "z", "z_s"),
            positive("length_y", "Buckling length for bending about the y axis.", "mm", "L_y"),
            positive("length_z", "Buckling length for bending about the z axis.", "mm", "L_z"),
            positive(
                "length_twist",
                "Buckling length for twisting: the length if the ends can warp, half of it if they cannot.",
                "mm",
                "L_T",
            ),
            _boundary("boundary_factor_y", "y", "α_yw"),
            _boundary("boundary_factor_z", "z", "α_zw"),
            PROOF,
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("resistance", "Buckling resistance.", "kN", "N_b,Rd"),
            Output("critical_force", "Lowest critical force of bending and twisting together.", "kN", "N_cr"),
            Output("relative_slenderness", "Relative slenderness.", "1", "λ_T"),
            Output("reduction_factor", "Reduction factor for buckling.", "1", "χ"),
            Output("critical_force_twist", "Critical force for twisting alone.", "kN", "N_T"),
            Output("critical_force_y", "Critical force for bending about y.", "kN", "N_y", intermediate=True),
            Output("critical_force_z", "Critical force for bending about z.", "kN", "N_z", intermediate=True),
            Output("polar_radius", "Polar radius of gyration about the shear centre.", "mm", "i_s", intermediate=True),
        ),
        formulas=(
            "N_y = π²·E·I_y/L_y², N_z = π²·E·I_z/L_z², i_s² = (I_y + I_z)/A + y_s² + z_s²",
            "N_T = (G·I_t + π²·E·I_w/L_T²)/i_s²",
            "a_y = α_yw·y_s²/i_s², a_z = α_zw·z_s²/i_s²",
            "(N_y − N)·(N_z − N)·(N_T − N) = N²·(a_z·(N_y − N) + a_y·(N_z − N)), N_cr = lowest N",
            "λ_T = √(A_eff·f_o/N_cr), χ as in A-2202 with α, λ_0 = 0.35, 0.4 or 0.20, 0.6 (radiating)",
            "N_b,Rd = χ·A_eff·f_o/γ_M1",
        ),
        assumptions=("E = 70000 MPa, G = 27000 MPa.", "The force acts at the centroid."),
        limitations=(
            EN_NOTE,
            "Not needed for closed sections, doubly symmetrical I-sections, and angles, tees and crosses of class 1 "
            "or 2.",
            "The lowest critical force can also be plain bending. Check that with A-2203, which uses another curve.",
        ),
        sources=(
            en1999("6.3.1.4, table 6.7 and annex I, I.3 and I.4", "Critical force and buckling curves for twisting."),
        ),
        related=("mechanical/A-2203", "mechanical/A-2202", "mechanical/G-2204"),
        formula=_formula,
    )
)
