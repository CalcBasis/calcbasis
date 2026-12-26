"""CalcBasis mechanical domain pack. Importing this module registers its calculations."""

from calcbasis.registry import default_registry as _registry

from . import (  # noqa: F401  (import registers the calculations)
    aluminium,
    columns,
    concrete,
    conveying,
    cranes,
    fluidpower,
    foundations,
    heat,
    hvac,
    loads,
    machine,
    manufacturing,
    masonry,
    piping,
    planned,
    process,
    reactors,
    rotating,
    steel,
    tanks,
    threaded,
    timber,
    unitops,
    vessels,
    welds,
)
from .changes import CATALOG_CHANGES  # noqa: F401  (read by calcbasis.catalog)
from .names_zh import NAMES_ZH
from .pinyin import PINYIN
from .presentation import CATALOG_PRESENTATION  # noqa: F401  (read by calcbasis.catalog)
from .search_terms import EXTRA_KEYWORDS, QUERY_HINTS, SYNONYMS

_registry.add_search_terms(
    groups=CATALOG_PRESENTATION["groups"],
    calc_groups={calc_id: entry["group"] for calc_id, entry in CATALOG_PRESENTATION["calculations"].items()},
    keywords=EXTRA_KEYWORDS,
    synonyms=SYNONYMS,
    names_zh=NAMES_ZH,
    query_hints=QUERY_HINTS,
    pinyin=PINYIN,
)

__version__ = "0.1.0.dev0"
