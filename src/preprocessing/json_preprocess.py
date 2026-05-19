from src.types.preprocessing import FlatItem
from typing import List

def flatten_json(data, parent_key="") -> List[FlatItem]:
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

def format_provenance_block(flat_items, source_name="JSON (unknown)", entity_name=None):
    lines = []

    if entity_name:
        lines.append(f"Entity: {entity_name}")
    else:
        # fallback to using the first key as entity name if available
        entity_name = flat_items[0][0].split(".")[0]
        lines.append(f"Entity: {entity_name}")

    lines.append(f"Source: {source_name}")
    lines.append("")  # blank line
    lines.append("Attributes:")

    for path, value in flat_items:
        # remove entity prefix if present
        clean_path = path.split(".", 1)[1] if "." in path else path

        lines.append(f"- {clean_path} = {value}")

    return "\n".join(lines)

def json_preprocess_text(json_data, input_file):

    flat_items = flatten_json(json_data)

    for item in flat_items:
        print(item)

    return flat_items