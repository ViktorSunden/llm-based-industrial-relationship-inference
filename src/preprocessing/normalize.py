from src.types.preprocessing import FlatItemList
from datetime import datetime

def is_date(value):
    if not isinstance(value, str):
        return False

    try:
        datetime.fromisoformat(value)
        return True
    except ValueError:
        return False
    
def get_value_type(value):
    if isinstance(value, bool):
        return "bool"
    elif isinstance(value, int):
        return "int"
    elif isinstance(value, float):
        return "float"
    elif is_date(value):
        return "date"
    elif isinstance(value, str):
        return "string"
    elif isinstance(value, list):
        return "list"
    elif isinstance(value, dict):
        return "object"
    else:
        return "unknown"

def normalize_keys(text: FlatItemList) -> FlatItemList:
    normalized = []
    for key, value in text:
        value_type = get_value_type(value)
        normalized.append((key, value_type))
    return normalized