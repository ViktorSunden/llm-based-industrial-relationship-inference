

from src.types.preprocessing import FlatItemList
from src.preprocessing.normalization import flatten_json, flatten_xml, normalize_order
from lxml.etree import Element
from src.preprocessing.models import FileData


def preprocess_text(file_data: FileData):

    data = file_data.get_data()

    if isinstance(data, Element):
        flat_items: FlatItemList = flatten_xml(data)
    else:
        flat_items: FlatItemList = flatten_json(data)

    file_data.set_normalized_data(flat_items)


