"""Catalog entries for calculations that this open-source pack does not implement.

The public catalog lists every calculation, including the closed-tier ones (PRD section 11.5).
These entries say what each one does; no implementation is included here. They feed CATALOG.md and
catalog.json only. On the hosted service the closed-tier pack registers the real calculations
under the same ids, and search, describe and run then serve those.
"""

from calcbasis import PlannedCalculation, register_planned

_PLANNED = (
    PlannedCalculation(
        id="mechanical/B-04",
        name="Bolt and clamped-part stiffness, load factor",
        tier="cloud",
        availability="hosted",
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
        availability="hosted",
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
        availability="hosted",
        summary=(
            "Alternating stress amplitude in the bolt thread under a varying external load, compared with a "
            "permissible amplitude."
        ),
        methods=("Stress-amplitude method for preloaded bolts.",),
        keywords=("fatigue", "alternating stress", "stress amplitude", "疲劳", "应力幅"),
        related=("mechanical/B-05",),
    ),
    PlannedCalculation(
        id="mechanical/B-09",
        name="Bolt group load distribution",
        tier="cloud",
        availability="hosted",
        summary=(
            "Forces on the individual bolts of a bolt pattern under an eccentric load: direct shear, shear from the "
            "in-plane moment, and tension from the out-of-plane moment."
        ),
        methods=("Elastic bolt-group analysis, standard machine-design theory.",),
        keywords=("bolt group", "bolt pattern", "eccentric load", "螺栓组", "偏心载荷"),
        related=("mechanical/W-03",),
    ),
    PlannedCalculation(
        id="mechanical/B-13",
        name="Preload change in service (embedding and temperature)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Loss of preload from embedding of the contact surfaces and change of preload from a temperature "
            "difference between the bolt and the clamped parts, from the stiffness of both."
        ),
        methods=("Resilience model of the preloaded joint, standard machine-design theory.",),
        keywords=("preload loss", "embedding", "relaxation", "thermal", "预紧力损失", "嵌入"),
        related=("mechanical/B-04", "mechanical/B-03"),
    ),
    PlannedCalculation(
        id="mechanical/B-14",
        name="Complete bolted joint check",
        tier="cloud",
        availability="hosted",
        summary=(
            "One call that runs the steps of a systematic bolted-joint calculation in sequence: thread geometry, "
            "tightening torque and preload scatter, stiffness and load factor, preload change in service, bolt "
            "stress, bearing pressure, joint separation, slip and fatigue."
        ),
        methods=("Chains mechanical/B-01, B-02-long, B-04, B-05, B-06, B-08 and B-13.",),
        keywords=("bolted joint", "systematic calculation", "joint check", "螺栓连接校核"),
        related=("mechanical/B-04", "mechanical/B-05", "mechanical/B-06", "mechanical/B-08", "mechanical/B-13"),
    ),
    PlannedCalculation(
        id="mechanical/B-11",
        name="Standard metric hexagon fastener dimensions",
        tier="cloud",
        availability="hosted",
        summary=(
            "Dimensions of standard metric hexagon head bolts, regular nuts, plain washers and clearance holes "
            "for the first-choice sizes M3 to M36: pitch, width across flats, head and nut height, bearing "
            "diameter under the head, clearance hole and washer dimensions. These are the geometric inputs of "
            "the joint calculations."
        ),
        methods=("Nominal dimensions of the ISO product standards for hexagon fasteners, entered as data.",),
        keywords=("hex bolt dimensions", "width across flats", "clearance hole", "washer", "六角螺栓尺寸", "通孔"),
        related=("mechanical/B-01", "mechanical/B-17"),
    ),
    PlannedCalculation(
        id="mechanical/B-30",
        name="Prying action in a bolted T-stub or angle flange",
        tier="cloud",
        availability="hosted",
        summary=(
            "Prying force on bolts loaded in tension through a flexible flange (T-stub, hanger, angle): the "
            "tension available per bolt for the flange thickness, the prying force, and the flange thickness "
            "that works with prying or avoids it. LRFD or ASD."
        ),
        methods=("Prying action procedure of the AISC Steel Construction Manual.",),
        keywords=("prying action", "T-stub", "hanger", "flange thickness", "撬力", "T 形件"),
        related=("mechanical/B-22", "mechanical/B-19"),
    ),
    PlannedCalculation(
        id="mechanical/B-31",
        name="Bolt group in eccentric shear, instantaneous-centre method",
        tier="cloud",
        availability="hosted",
        summary=(
            "Ultimate strength of a bolt group loaded in its plane by an eccentric force: the coefficient C such "
            "that the group strength is C times the strength of one bolt, using the non-linear load-deformation "
            "behaviour of the bolts. Higher than the elastic method of mechanical/B-09."
        ),
        methods=("Instantaneous centre of rotation method of the AISC Steel Construction Manual.",),
        keywords=("instantaneous center of rotation", "eccentric shear", "bolt group coefficient C", "瞬时转动中心", "螺栓群"),
        related=("mechanical/B-09", "mechanical/B-22"),
    ),
    PlannedCalculation(
        id="mechanical/W-08",
        name="Weld fatigue check (FAT class method)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Fatigue assessment of a welded detail from its nominal stress range and its fatigue class, giving the "
            "permissible stress range or the number of cycles."
        ),
        methods=("Nominal-stress FAT class method of the IIW fatigue recommendations.",),
        keywords=("weld fatigue", "FAT class", "stress range", "S-N curve", "焊缝疲劳", "应力幅"),
        related=("mechanical/W-03", "mechanical/W-05"),
    ),
    PlannedCalculation(
        id="mechanical/W-09",
        name="Weld fatigue under a variable-amplitude load spectrum",
        tier="cloud",
        availability="hosted",
        summary=(
            "Cumulative fatigue damage of a welded detail under a spectrum of stress ranges and cycle counts, "
            "with the equivalent constant-amplitude stress range."
        ),
        methods=("Linear damage accumulation (Palmgren-Miner) with the S-N curves of the IIW fatigue "
                 "recommendations.",),
        keywords=("weld fatigue", "load spectrum", "Miner", "cumulative damage", "累积损伤", "载荷谱"),
        related=("mechanical/W-08",),
    ),
    PlannedCalculation(
        id="mechanical/W-30",
        name="Fillet weld group in eccentric shear, instantaneous-centre method",
        tier="cloud",
        availability="hosted",
        summary=(
            "Strength of a fillet weld group loaded in its plane by an eccentric force by the instantaneous "
            "centre of rotation method: nominal and available strength (LRFD or ASD) for any layout of straight "
            "weld segments of one size, with the elastic result for comparison."
        ),
        methods=("Instantaneous centre of rotation method of AISC 360 for fillet weld groups.",),
        keywords=("instantaneous center of rotation", "weld group", "eccentric shear", "瞬时转动中心", "焊缝群"),
        related=("mechanical/W-03", "mechanical/W-11"),
    ),
    PlannedCalculation(
        id="mechanical/W-31",
        name="Weld toe fatigue check (structural hot-spot stress method)",
        tier="cloud",
        availability="hosted",
        summary=(
            "Fatigue assessment of a weld toe from finite element or strain gauge results: extrapolates the "
            "surface stress to the weld toe and checks it against the hot-spot S-N curve, giving allowable "
            "cycles, permissible stress range, utilization and damage."
        ),
        methods=("Structural hot-spot stress method of the IIW fatigue recommendations.",),
        keywords=("hot spot stress", "weld toe fatigue", "finite element", "热点应力", "焊趾疲劳"),
        related=("mechanical/W-08", "mechanical/W-09"),
    ),
)  # fmt: skip

for _entry in _PLANNED:
    register_planned(_entry)
