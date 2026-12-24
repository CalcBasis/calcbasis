"""mechanical/R-5307 — Shear shares in a building with flat slabs, columns and walls (JGJ 3)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import not_negative, positive
from ..loads._gb_seismic_sources import gb50011
from ._beam import (
    jgj3,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-5307"


def _formula(v, ctx):
    if v["quake_shear"] is None and v["wind_shear"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give quake_shear, wind_shear or both.",
            hint="Shear force of the whole storey in the direction that is checked.",
        )
    result = {}
    for name, share in (("quake", 1.0), ("wind", 0.8)):
        whole = v[f"{name}_shear"]
        walls = v[f"wall_{name}"]
        if whole is None:
            if walls is not None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: wall_{name} needs {name}_shear.",
                    hint="The shear force of the whole storey.",
                )
            continue
        target = share * whole
        if walls is None:
            result[f"wall_{name}_design"] = target
            continue
        if walls <= 0.0 or walls > whole * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: wall_{name} must lie between zero and the shear force of the storey.",
                hint="It is the part that the walls take in the analysis.",
            )
        frames = whole - walls
        result[f"wall_{name}_design"] = max(target, walls)
        result[f"wall_{name}_factor"] = max(target / walls, 1.0)
        if name == "quake":
            result["frame_design"] = max(0.2 * whole, frames)
            result["frame_share"] = 100.0 * frames / whole
            if frames > 0.0:
                result["frame_factor"] = max(0.2 * whole / frames, 1.0)
    if v["quake_shear"] is not None:
        result.setdefault("frame_design", 0.2 * v["quake_shear"])
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear shares in a building with flat slabs, columns and walls (JGJ 3)",
        version="1.0.0",
        summary="Shear force that the walls and the flat slab frames of a storey must each be able to carry under wind and in an earthquake, to JGJ 3, 8.1.10, and GB/T 50011, 6.6.3.",
        keywords=(
            "flat slab building",
            "slab-column shear wall structure",
            "storey shear",
            "second line of defence",
            "earthquake",
            "JGJ 3",
            "板柱剪力墙结构",
            "板柱",
            "地震剪力分担",
            "20%",
            "楼层剪力",
        ),
        inputs=(
            positive("quake_shear", "Seismic shear force of the whole storey.", "kN", "V_E", False),
            not_negative("wall_quake", "Part of it that the walls take in the analysis.", "kN", "V_Ew", False),
            positive("wind_shear", "Wind shear force of the whole storey.", "kN", "V_W", False),
            not_negative("wall_wind", "Part of it that the walls take in the analysis.", "kN", "V_Ww", False),
        ),
        outputs=(
            Output("wall_quake_design", "Seismic shear force for all walls together.", "kN", "V_Ew1"),
            Output("wall_quake_factor", "Factor on the seismic forces of the walls.", "1", "k_Ew"),
            Output("frame_design", "Seismic shear force for all columns with their slabs together.", "kN", "V_Ef1"),
            Output("frame_factor", "Factor on the seismic forces of the columns and slabs.", "1", "k_Ef"),
            Output("frame_share", "Part of the columns in the analysis.", "percent", "p_f"),
            Output("wall_wind_design", "Wind shear force for all walls together.", "kN", "V_Ww1"),
            Output("wall_wind_factor", "Factor on the wind forces of the walls.", "1", "k_Ww"),
        ),
        formulas=(
            "V_Ew1 = V_E, k_Ew = V_E/V_Ew",
            "V_Ef1 = max(0.2·V_E, V_E − V_Ew), k_Ef = V_Ef1/(V_E − V_Ew)",
            "p_f = (V_E − V_Ew)/V_E",
            "V_Ww1 = max(0.8·V_W, V_Ww), k_Ww = V_Ww1/V_Ww",
        ),
        assumptions=(
            "The two shares add up to more than the whole on purpose. The columns are a second line of defence.",
        ),
        limitations=(
            SCOPE_WALL,
            "GB/T 50011 is milder up to a height of 12 m: there the walls should, but need not, carry the whole seismic force.",
            "The joints between slab and column need a punching check with the moment of the earthquake, see R-6101.",
        ),
        sources=(
            jgj3("8.1.10", "Shares of walls and columns."),
            gb50011("6.6.3", "The same shares for earthquakes."),
        ),
        related=(
            "mechanical/R-5305",
            "mechanical/R-5306",
            "mechanical/R-6101",
        ),
        formula=_formula,
    )
)
