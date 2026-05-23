from src.types.preprocessing import FlatItemList

def flatten_json(data, parent_key="") -> FlatItemList:
    items = []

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

def json_preprocess_text(json_data, input_file):

    flat_items = flatten_json(json_data)

    return flat_items