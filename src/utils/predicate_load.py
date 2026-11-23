
import json
from pathlib import Path
from src.types.predicates import PredicateSet, PredicateSpec


#----------------------------------------------------------
# Function to load a predicate set from a JSON file
#----------------------------------------------------------
def load_predicate_set(path: str | Path) -> PredicateSet:
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data.get("predicates"), list):
        raise ValueError("Predicate config must contain a 'predicates' list")

    predicate_set: PredicateSet = {}

    for item in data["predicates"]:
        name = item.get("name")
        symmetric = item.get("symmetric")

        if not isinstance(name, str) or not name:
            raise ValueError(f"Invalid predicate name: {name!r}")

        if not isinstance(symmetric, bool):
            raise ValueError(
                f"Predicate '{name}' must define 'symmetric' as a boolean"
            )

        if name in predicate_set:
            raise ValueError(f"Duplicate predicate: {name}")

        predicate_set[name] = PredicateSpec(symmetric=symmetric)

    return predicate_set
