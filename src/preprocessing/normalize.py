from src.types.preprocessing import FlatItemList
from datetime import datetime

def normalize_value(value):
    if not isinstance(value, str):
        return value

    v = value.strip()

    # bool
    if v.lower() in {"true", "false"}:
        return v.lower() == "true"

    # int
    try:
        if v.isdigit() or (v.startswith("-") and v[1:].isdigit()):
            return int(v)
    except:
        pass

    # float
    try:
        if "." in v:
            return float(v)
    except:
        pass

    return v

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

def get_key_types(text: FlatItemList) -> FlatItemList:
    normalized: FlatItemList = []
    for key, value in text:
        normal_value = normalize_value(value)
        value_type = get_value_type(normal_value)
        normalized.append((key, value, value_type))
    return normalized