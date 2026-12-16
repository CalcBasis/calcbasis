"""Website presentation of the pressure vessel and heat exchanger calculations (V-1xxx to V-9xxx).

Merged into CATALOG_PRESENTATION by presentation.py; same fields as the entries there.
"""

VESSEL_GROUPS = {
    "vessel-shells": {
        "name": "Pressure vessel shells and heads",
        "name_zh": "压力容器壳体与封头",
        "description": "Thickness of cylindrical, spherical and conical shells and of formed heads under "
        "internal pressure by the pressure vessel codes, the pressure an existing thickness allows, and the "
        "membrane theory behind the formulas.",
    },
}

_PMAX = r"t = t_n - c"

VESSELS = {
    "mechanical/V-2001": {
        "group": "vessel-shells",
        "slug": "v-2001-membrane-stress-shells",
        "guidance": (
            "Use this to see what stress a pressure produces in a thin shell, before or beside a code "
            "calculation: a cylinder, a sphere, a cone at a given section, or any point of a head from its two "
            "radii of curvature. It is theory, not a code check, and it does not hold near junctions, nozzles "
            "and supports."
        ),
        "formulas_latex": [
            r"\sigma_\varphi = \frac{P\,r_\theta}{2\,t}",
            r"\sigma_\theta = \frac{P\,r_\theta}{t}\left(1 - \frac{r_\theta}{2\,r_\varphi}\right)",
            r"\text{cylinder: } r_\theta = r,\ r_\varphi = \infty;\quad \text{sphere: } r_\theta = r_\varphi = r;"
            r"\quad \text{cone: } r_\theta = \frac{r}{\cos\alpha},\ r_\varphi = \infty",
            r"\sigma_e = \sqrt{\sigma_\theta^2 - \sigma_\theta\,\sigma_\varphi + \sigma_\varphi^2}",
        ],
    },
    "mechanical/V-2002": {
        "group": "vessel-shells",
        "slug": "v-2002-asme-cylinder-thickness",
        "guidance": (
            "Use this for a cylindrical shell course of a vessel designed to ASME VIII Division 1. Give the "
            "design pressure at that course, the diameter, the allowable stress at temperature and the joint "
            "efficiency of the long seams. Add the nominal thickness to get the pressure the course allows "
            "when corroded. Wind, weight and support loads need their own checks."
        ),
        "formulas_latex": [
            r"t_c = \frac{P\,R}{S\,E - 0.6\,P} \quad\text{or}\quad t_c = \frac{P\,R_o}{S\,E + 0.4\,P}",
            r"t_l = \frac{P\,R}{2\,S\,E_c + 0.4\,P} \quad\text{or}\quad t_l = \frac{P\,R_o}{2\,S\,E_c + 1.4\,P}",
            r"t = \max(t_c,\ t_l),\quad t_m = t + c",
            r"P_{\max} = \frac{S\,E\,t}{R + 0.6\,t},\quad " + _PMAX,
        ],
    },
    "mechanical/V-2003": {
        "group": "vessel-shells",
        "slug": "v-2003-asme-sphere-thickness",
        "guidance": (
            "Use this for a spherical vessel or a spherical shell section designed to ASME VIII Division 1. "
            "A sphere needs about half the thickness of a cylinder of the same diameter. For a storage sphere "
            "add the liquid head to the pressure for the lower zones."
        ),
        "formulas_latex": [
            r"t = \frac{P\,R}{2\,S\,E - 0.2\,P} \quad\text{or}\quad t = \frac{P\,R_o}{2\,S\,E + 0.8\,P}",
            r"t_m = t + c",
            r"P_{\max} = \frac{2\,S\,E\,t}{R + 0.2\,t},\quad " + _PMAX,
        ],
    },
    "mechanical/V-2004": {
        "group": "vessel-shells",
        "slug": "v-2004-asme-thick-shells",
        "guidance": (
            "Use this when the pressure is above the range of the ordinary shell formulas: above 0.385 S·E "
            "for a cylinder or 0.665 S·E for a sphere, where the wall is no longer thin. The formulas keep "
            "the elastic stress at the bore within S·E. Below those limits use the thin-shell calculations, "
            "which are the code formulas there."
        ),
        "formulas_latex": [
            r"Z = \frac{S\,E + P}{S\,E - P},\quad t = R\left(\sqrt{Z} - 1\right) = R_o\,\frac{\sqrt{Z} - 1}{\sqrt{Z}}",
            r"Z = \frac{P}{S\,E_c} + 1,\quad t_l = R\left(\sqrt{Z} - 1\right)",
            r"Y = \frac{2\,(S\,E + P)}{2\,S\,E - P},\quad t = R\left(Y^{1/3} - 1\right) = R_o\,\frac{Y^{1/3} - 1}{Y^{1/3}}",
            r"P_{\max} = S\,E\,\frac{Z - 1}{Z + 1},\ Z = \left(\frac{R_o}{R}\right)^2 \quad\text{or}\quad "
            r"P_{\max} = 2\,S\,E\,\frac{Y - 1}{Y + 2},\ Y = \left(\frac{R_o}{R}\right)^3",
            r"t_m = t + c",
        ],
    },
    "mechanical/V-2101": {
        "group": "vessel-shells",
        "slug": "v-2101-ellipsoidal-head-thickness",
        "guidance": (
            "Use this for an ellipsoidal head of a vessel designed to ASME VIII Division 1. Leave the depth "
            "out for the standard 2:1 head, which needs about the thickness of the shell it closes; give the "
            "depth for a deeper or shallower head. The thickness is the minimum after forming."
        ),
        "formulas_latex": [
            r"K = \frac{1}{6}\left[2 + \left(\frac{D}{2\,h}\right)^2\right]",
            r"t = \frac{P\,D\,K}{2\,S\,E - 0.2\,P} \quad\text{or}\quad t = \frac{P\,D_o\,K}{2\,S\,E + 2\,P\,(K - 0.1)}",
            r"t_m = t + c",
            r"P_{\max} = \frac{2\,S\,E\,t}{K\,D + 0.2\,t},\quad " + _PMAX,
        ],
    },
    "mechanical/V-2102": {
        "group": "vessel-shells",
        "slug": "v-2102-torispherical-head-thickness",
        "guidance": (
            "Use this for a torispherical (flanged and dished) head of a vessel designed to ASME VIII "
            "Division 1. Give the inside crown and knuckle radii; the standard head has a crown radius equal "
            "to the skirt diameter and a knuckle of 6 % of it, and needs about 1.77 times the thickness of "
            "the shell. A larger knuckle radius lowers the thickness."
        ),
        "formulas_latex": [
            r"M = \frac{1}{4}\left(3 + \sqrt{\frac{L}{r}}\right)",
            r"t = \frac{P\,L\,M}{2\,S\,E - 0.2\,P}",
            r"t_m = t + c",
            r"P_{\max} = \frac{2\,S\,E\,t}{L\,M + 0.2\,t},\quad " + _PMAX,
        ],
    },
    "mechanical/V-2103": {
        "group": "vessel-shells",
        "slug": "v-2103-hemispherical-head-thickness",
        "guidance": (
            "Use this for a hemispherical head of a vessel designed to ASME VIII Division 1. It needs about "
            "half the thickness of the shell, which is why it is used at high pressure and large diameter "
            "despite the cost of forming."
        ),
        "formulas_latex": [
            r"t = \frac{P\,R}{2\,S\,E - 0.2\,P} \quad\text{or}\quad t = \frac{P\,R_o}{2\,S\,E + 0.8\,P}",
            r"t_m = t + c",
            r"P_{\max} = \frac{2\,S\,E\,t}{R + 0.2\,t},\quad " + _PMAX,
        ],
    },
    "mechanical/V-2201": {
        "group": "vessel-shells",
        "slug": "v-2201-conical-shell-thickness",
        "guidance": (
            "Use this for a conical head, a conical bottom or a conical transition between two shell "
            "diameters in a vessel designed to ASME VIII Division 1, when half the apex angle is 30° or less. "
            "Give the diameter at the large end. The junctions with the cylinders need a separate "
            "reinforcement check."
        ),
        "formulas_latex": [
            r"t = \frac{P\,D}{2\cos\alpha\,(S\,E - 0.6\,P)} \quad\text{or}\quad "
            r"t = \frac{P\,D_o}{2\cos\alpha\,(S\,E + 0.4\,P)}",
            r"t_m = t + c",
            r"P_{\max} = \frac{2\,S\,E\,t\cos\alpha}{D + 1.2\,t\cos\alpha},\quad " + _PMAX,
        ],
    },
}
