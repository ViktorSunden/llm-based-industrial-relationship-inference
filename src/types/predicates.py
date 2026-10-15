

from dataclasses import dataclass
from typing import Dict

@dataclass(frozen=True)
class PredicateSpec:
    symmetric: bool

PredicateSet = Dict[str, PredicateSpec]


