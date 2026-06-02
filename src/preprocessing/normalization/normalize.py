
from src.types.preprocessing import FlatItemList

import re


# ------ Normalize order of flattened items -------#
def normalize_order(text: FlatItemList) -> FlatItemList:
    return sorted(text, key=structural_sort_key)


def structural_sort_key(item):
    path = item[0]

    entity_root = get_entity_root(path)
    depth = path.count(".")
    indices = re.findall(r"\[(\d+)\]", path)
    last_index = int(indices[-1]) if indices else -1

    return (entity_root, depth, last_index, path)

def get_entity_root(path):
    match = re.match(r"(.+?\[\d+\])", path)
    return match.group(1) if match else path.split(".")[0]