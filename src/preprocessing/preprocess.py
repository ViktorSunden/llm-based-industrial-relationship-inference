

from src.types.preprocessing import FlatItemList
from .flatten import flatten_json, flatten_xml
from .normalize import get_key_types
from lxml.etree import Element


def preprocess_text(input) -> FlatItemList:

    if isinstance(input, Element):
        flat_items = flatten_xml(input)
    else:
        flat_items = flatten_json(input)

    normalized_items = get_key_types(flat_items)

    return normalized_items

