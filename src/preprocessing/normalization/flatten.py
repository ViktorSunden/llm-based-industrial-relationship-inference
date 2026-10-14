
from src.types.preprocessing import FlatItemList

from collections import defaultdict
from lxml import etree

# -----------------------------------------------------
# Flattening functions for JSON and XML data structures
# -----------------------------------------------------

# Flatten JSON data into a list of (path, value) pairs, preserving
# hierarchical keys and array indexes.
#
# For dictionaries, recursively traverses each key-value pair, extending
# the path with the key until a terminal value is reached.
#
# For lists/arrays, recursively traverses each element and appends its index to the path.
#
# Terminal values are stored as (path, value) pairs in the resulting list.
def flatten_json(data: dict | list, parent_key="") -> FlatItemList:
    items: FlatItemList = []

    if isinstance(data, dict):
        for k, v in data.items():
            new_key = f"{parent_key}.{k}" if parent_key else k
            items.extend(flatten_json(v, new_key))

    #if list/array -> index
    elif isinstance(data, list):
        for idx, v in enumerate(data):
            new_key = f"{parent_key}[{idx}]"
            items.extend(flatten_json(v, new_key))

    #leaf attribute
    else:
        items.append((parent_key, data))

    return items

# Flatten XML data into a list of (path, value) pairs, preserving
# hierarchical tags, attributes, and sibling indexes.
#
# Recursively traverses each etree element, extending the path with its tag.
#
# Attributes are stored using an ".@attribute" suffix, while repeated
# sibling tags are indexed to distinguish between them.
#
# Text values from terminal elements are stored as (path, value) pairs.
def flatten_xml(element: etree._Element, path="") -> FlatItemList:
    items: FlatItemList = []

    current = path if path else element.tag

    # ---- attributes ----
    for key, value in element.attrib.items():
        items.append((f"{current}.@{key}", value))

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

        #if tag has siblings -> index
        if tag_total[tag] > 1:
            child_path = f"{current}.{tag}[{idx}]"
        else:
            child_path = f"{current}.{tag}"

        items.extend(flatten_xml(child, child_path))

    return items