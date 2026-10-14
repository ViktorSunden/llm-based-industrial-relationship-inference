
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

    #Ensure no terminal values in the root of the document
    validate_terminal_value_paths(flat_items, file_data.document_id)

    file_data.set_normalized_data(flat_items)


#------------------------------------
# Ensures no terminal values in the root of the document,
# Not allowed in my experiment documents and implementation
# JSON example:
# {
#   value: 1
#   something: {
#       other values
#   }
# }
#------------------------------------
def validate_terminal_value_paths(
    normalized_data: FlatItemList,
    document_id: str,
) -> None:
    root_values = [
        path
        for path, _ in normalized_data
        if "." not in path
    ]

    if root_values:
        raise ValueError(
            f"Root-level terminal values found in {document_id}:"
            f"{root_values}"
        )