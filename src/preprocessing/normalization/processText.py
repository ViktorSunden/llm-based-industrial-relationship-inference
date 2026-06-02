
from src.preprocessing.normalization import flatten_json, flatten_xml
from src.types.preprocessing import FlatItemList, FileData

from lxml.etree import Element



# -----------------------------------------------
# Main preprocessing function to normalize text data from JSON and XML files to flattened (path, value) pairs
# -----------------------------------------------


def preprocess_text(file_data: FileData):

    data = file_data.get_data()

    if isinstance(data, Element):
        flat_items: FlatItemList = flatten_xml(data)
    else:
        flat_items: FlatItemList = flatten_json(data)

    file_data.set_normalized_data(flat_items)


