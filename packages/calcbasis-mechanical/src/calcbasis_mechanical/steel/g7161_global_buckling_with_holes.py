"""mechanical/G-7161 — elastic global buckling of cold-formed members with holes, AISI S100-16 appendix 2."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, G_STEEL, s100

CALC_ID = "mechanical/G-7161"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def smallest_root(sx: float, sy: float, st: float, bx: float, by: float) -> float:
    """Smallest root of the cubic for flexural-torsional buckling; it lies between 0 and the least of the stresses."""

    def cubic(f: float) -> float:
        return (f - sx) * (f - sy) * (f - st) - f * f * ((f - sy) * bx + (f - sx) * by)

    low, high = 0.0, min(sx, sy, st)
    for _ in range(200):
        middle = (low + high) / 2.0
        if cubic(middle) < 0.0:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def _formula(v, ctx):
    length, holes = v["length"] * 1e3, v["hole_length"]
    if holes > length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the holes are longer than the member. No result is returned.",
            hint="Enter the sum of the hole lengths within the unbraced length.",
        )
    for part in ("area", "inertia_x", "inertia_y", "torsion"):
        if v[f"net_{part}"] > v[f"gross_{part}"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: net_{part} is above gross_{part}. No result is returned.",
                hint="Net values are those of the section at the hole.",
            )
    share = holes / length

    def mean(name: str) -> float:
        return (1.0 - share) * v[f"gross_{name}"] + share * v[f"net_{name}"]

    area, ix, iy = mean("area"), mean("inertia_x") * 1e4, mean("inertia_y") * 1e4
    torsion, xo, yo = mean("torsion"), mean("offset_x"), mean("offset_y")
    polar = xo**2 + yo**2 + (ix + iy) / area
    lx, ly, lt = (v[key] * 1e3 if v[key] is not None else length for key in ("length_x", "length_y", "length_t"))
    gross = v["gross_area"]
    sx = pi**2 * E_STEEL * ix / (gross * lx**2)
    sy = pi**2 * E_STEEL * iy / (gross * ly**2)
    twist = G_STEEL * torsion + pi**2 * E_STEEL * v["net_warping"] * 1e6 / lt**2
    st = twist / (gross * polar)
    stress = smallest_root(sx, sy, st, xo**2 / polar, yo**2 / polar)
    shape = {"c_or_i": 1.0, "z": 0.5, "box": 1.0}[v["section"]]
    if v["section"] == "box":
        twist = G_STEEL * torsion
    moment = shape * v["moment_factor"] * pi / ly * sqrt(E_STEEL * iy * twist) / 1e6
    return {
        "axial_buckling_load": gross * stress / 1e3,
        "buckling_stress": stress,
        "lateral_buckling_moment": moment,
        "stress_x": sx,
        "stress_y": sy,
        "stress_t": st,
        "average_area": area,
        "average_inertia_x": ix / 1e4,
        "average_inertia_y": iy / 1e4,
        "average_torsion": torsion,
        "polar_radius": sqrt(polar),
    }


def _pair(key, text, unit, symbol):
    return (
        Param(f"gross_{key}", f"{text}, gross section.", unit=unit, symbol=f"{symbol}_g", **_POS),
        Param(f"net_{key}", f"{text}, section at the hole.", unit=unit, symbol=f"{symbol}_n", **_POS),
    )


def _offset(axis):
    return tuple(
        Param(
            f"{part}_offset_{axis}",
            f"Distance from centroid to shear centre along {axis}, {text}.",
            unit="mm",
            symbol=f"{axis}_o{part[0]}",
            default=0.0,
            default_reason="Symmetric section.",
        )
        for part, text in (("gross", "gross section"), ("net", "section at the hole"))
    )


def _length(axis, text):
    return Param(
        f"length_{axis}",
        f"Effective length {text}. Left out: the unbraced length.",
        unit="m",
        symbol=f"KL_{axis}",
        required=False,
        **_POS,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Elastic global buckling of cold-formed members with holes (AISI S100 appendix 2)",
        version="1.0.0",
        summary=(
            "Elastic buckling load of a column and lateral-torsional buckling moment of a beam with web holes, from averages of "
            "the gross and net section properties weighted with the length of the holes."
        ),
        keywords=(
            "elastic buckling member with holes",
            "weighted average section properties punched stud",
            "flexural-torsional buckling perforated cold-formed column",
            "lateral-torsional buckling moment web holes",
            "开孔 构件 弹性屈曲 冷弯型钢",
            "腹板开孔 弯扭屈曲 加权平均 截面特性 AISI S100",
            "冲孔 立柱 弹性 临界力 美标",
        ),
        inputs=(
            Param("length", "Unbraced length.", unit="m", symbol="L", **_POS),
            Param(
                "hole_length",
                "Sum of the hole lengths within the unbraced length.",
                unit="mm",
                symbol="L_net",
                hard_min=0.0,
            ),
            *_pair("area", "Area", "mm^2", "A"),
            *_pair("inertia_x", "Moment of inertia about x", "cm^4", "I_x"),
            *_pair("inertia_y", "Moment of inertia about y", "cm^4", "I_y"),
            *_pair("torsion", "Torsion constant", "mm^4", "J"),
            Param(
                "net_warping",
                "Warping constant with zero thickness at the hole.",
                unit="cm^6",
                symbol="C_wn",
                hard_min=0.0,
            ),
            *_offset("x"),
            *_offset("y"),
            _length("x", "for bending about x"),
            _length("y", "for bending about y"),
            _length("t", "for twisting"),
            Param(
                "section",
                "c_or_i: C- or I-section bent about its axis of symmetry. z: Z-section. box: closed section.",
                kind="choice",
                choices=("c_or_i", "z", "box"),
                default="c_or_i",
                default_reason="Only the moment depends on it.",
            ),
            Param(
                "moment_factor",
                "Factor for the shape of the moment diagram.",
                unit="1",
                symbol="C_b",
                default=1.0,
                default_reason="Constant moment, on the safe side.",
                hard_min=1.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("axial_buckling_load", "Elastic buckling load of the column.", "kN", "P_cre"),
            Output("lateral_buckling_moment", "Elastic lateral-torsional buckling moment.", "kN*m", "M_cre"),
            Output("buckling_stress", "Buckling stress on the gross area.", "MPa", "F_cre"),
            Output("stress_x", "Buckling stress for bending about x.", "MPa", "σ_ex", intermediate=True),
            Output("stress_y", "Buckling stress for bending about y.", "MPa", "σ_ey", intermediate=True),
            Output("stress_t", "Buckling stress for twisting.", "MPa", "σ_t", intermediate=True),
            Output("average_area", "Average area.", "mm^2", "A_avg", intermediate=True),
            Output("average_inertia_x", "Average moment of inertia about x.", "cm^4", "I_x,avg", intermediate=True),
            Output("average_inertia_y", "Average moment of inertia about y.", "cm^4", "I_y,avg", intermediate=True),
            Output("average_torsion", "Average torsion constant.", "mm^4", "J_avg", intermediate=True),
            Output("polar_radius", "Polar radius about the shear centre.", "mm", "r_o", intermediate=True),
        ),
        formulas=(
            "X_avg = X_g·(1 − L_net/L) + X_n·L_net/L, for A, I_x, I_y, J, x_o, y_o",
            "r_o² = x_o² + y_o² + (I_x,avg + I_y,avg)/A_avg",
            "σ_ex = π²·E·I_x,avg/(A_g·KL_x²), σ_ey = π²·E·I_y,avg/(A_g·KL_y²)",
            "σ_t = [G·J_avg + π²·E·C_wn/KL_t²]/(A_g·r_o²)",
            "D = (F − σ_ex)·(F − σ_ey)·(F − σ_t)",
            "D − F²·(F − σ_ey)·x_o²/r_o² − F²·(F − σ_ex)·y_o²/r_o² = 0",
            "P_cre = A_g·F_cre, F_cre = smallest root F",
            "M_cre = C_s·C_b·(π/KL_y)·√(E·I_y,avg·[G·J_avg + π²·E·C_wn/KL_t²])",
            "C_s = 1 for C-, I- and box sections, 0.5 for Z; C_wn = 0 for a box",
        ),
        assumptions=(
            "The holes lie symmetrically about the middle of the unbraced length.",
            "E = 203000 MPa and G = 78000 MPa. x and y are the principal axes.",
        ),
        limitations=(
            "Elastic buckling only, not a strength. Use the results in mechanical/G-7155 and mechanical/G-7156.",
            "Local and distortional buckling with holes need their own analysis.",
        ),
        sources=(s100("appendix 2, 2.3.1.1, 2.3.2.1, table 2.3.2-1, 2.3.4.1"),),
        related=("mechanical/G-7155", "mechanical/G-7156", "mechanical/G-7124"),
        formula=_formula,
    )
)
