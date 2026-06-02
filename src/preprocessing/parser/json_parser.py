
import json

# ------------------------------------------------
# JSON file loading function with error handling, returning the parsed data as a dict or list
# ------------------------------------------------

def load_json_file(file_path: str) -> dict | list | None:
    try:

        with open(file_path, 'r') as file:
            json_data = json.load(file)
            print (f"\nSuccessfully loaded JSON file: {file_path}")
        return json_data
    except FileNotFoundError:
        print(f"File not found: {file_path}")
        return None
    except json.JSONDecodeError:
        print(f"Invalid JSON in file: {file_path}")
        return None