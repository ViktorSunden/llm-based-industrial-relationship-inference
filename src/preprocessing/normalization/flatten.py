
from src.types.preprocessing import FlatItemList

from collections import defaultdict
from lxml import etree

# -----------------------------------------------------
# Flattening functions for JSON and XML data structures
# -----------------------------------------------------

# Flattening json data into a list of (path, value) pairs, including sibling/array indexing
def flatten_json(data: dict | list, parent_key="") -> FlatItemList:
    items: FlatItemList = []

    if isinstance(data, dict):
        for k, v in data.items():
            new_key = f"{parent_key}.{k}" if parent_key else k
            items.extend(flatten_json(v, new_key))

    elif isinstance(data, list):
        for i, v in enumerate(data):
            new_key = f"{parent_key}[{i}]"
            items.extend(flatten_json(v, new_key))

    else:
        items.append((parent_key, data))

    return items

# Flattening XML data into a list of (path, value) pairs, including sibling indexing
def flatten_xml(element: etree._Element, path="") -> FlatItemList:
    items: FlatItemList = []

    current = path if path else element.tag

    # ---- attributes ----
    for k, v in element.attrib.items():
        items.append((f"{current}.@{k}", v))

    children = list(element)

    # ---- leaf ----
    if not children:
        if element.text and element.text.strip():
            items.append((current, element.text.strip()))
        return items

    # ---- sibling indexing ----
    tag_total = defaultdict(int)
    tag_count = defaultdict(int)

    for c in children:
        tag_total[c.tag] += 1

    for child in children:
        tag = child.tag
        idx = tag_count[tag]
        tag_count[tag] += 1

        if tag_total[tag] > 1:
            child_path = f"{current}.{tag}[{idx}]"
        else:
            child_path = f"{current}.{tag}"

        items.extend(flatten_xml(child, child_path))

    return items