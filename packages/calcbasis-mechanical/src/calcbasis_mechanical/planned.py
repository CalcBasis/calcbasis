"""Catalog entries for calculations that are planned but not available from this open-source pack.

The public catalog lists every calculation, including the closed-tier ones (PRD section 11.5).
These entries describe what each one will do; no implementation is included here. They feed
CATALOG.md and catalog.json only: search, describe and run do not reveal them until they can be run.
"""

from calcbasis import PlannedCalculation, register_planned

_PLANNED = (
    PlannedCalculation(
        id="mechanical/B-04",
        name="Bolt and clamped-part stiffness, load factor",
        tier="cloud",
        summary=(
            "Axial stiffness of the bolt and of the clamped parts, and the load factor Φ: the share of an external "
            "axial load that the bolt carries. Φ is the input bolt_load_fraction of mechanical/B-05."
        ),
        methods=("Pressure-cone (frustum) model of the clamped parts, standard machine-design theory.",),
        keywords=("stiffness", "load factor", "joint stiffness", "pressure cone", "刚度", "载荷系数"),
        related=("mechanical/B-05",),
    ),
    PlannedCalculation(
        id="mechanical/B-06",
        name="Joint separation and transverse slip checks",
        tier="cloud",
        summary=(
            "Checks that a preloaded joint does not open under the external axial load and does not slip under "
            "the transverse load, using the minimum preload and the friction in the joint faces."
        ),
        methods=("Standard machine-design theory of preloaded joints.",),
        keywords=("joint separation", "slip", "clamp load", "分离", "滑移"),
        related=("mechanical/B-03", "mechanical/B-05"),
    ),
    PlannedCalculation(
        id="mechanical/B-08",
        name="Bolt fatigue check",
        tier="cloud",
        summary=(
            "Alternating stress amplitude in the bolt thread under a varying external load, compared with a "
            "permissible amplitude."
        ),
        methods=("Stress-amplitude method for preloaded bolts; the source of permissible values is under review.",),
        keywords=("fatigue", "alternating stress", "stress amplitude", "疲劳", "应力幅"),
        related=("mechanical/B-05",),
    ),
    PlannedCalculation(
        id="mechanical/B-09",
        name="Bolt group load distribution",
        tier="cloud",
        summary=(
            "Forces on the individual bolts of a bolt pattern under an eccentric load: direct shear, shear from the "
            "in-plane moment, and tension from the out-of-plane moment."
        ),
        methods=("Elastic bolt-group analysis, standard machine-design theory.",),
        keywords=("bolt group", "bolt pattern", "eccentric load", "螺栓组", "偏心载荷"),
        related=("mechanical/W-03",),
    ),
    PlannedCalculation(
        id="mechanical/W-08",
        name="Weld fatigue check (FAT class method)",
        tier="cloud",
        summary=(
            "Fatigue assessment of a welded detail from its nominal stress range and its fatigue class, giving the "
            "permissible stress range or the number of cycles."
        ),
        methods=("Nominal-stress FAT class method of the IIW fatigue recommendations; licensing of the "
                 "detail-category tables is under review.",),
        keywords=("weld fatigue", "FAT class", "stress range", "S-N curve", "焊缝疲劳", "应力幅"),
        related=("mechanical/W-03", "mechanical/W-05"),
    ),
)  # fmt: skip

for _entry in _PLANNED:
    register_planned(_entry)
