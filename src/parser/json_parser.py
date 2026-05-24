
import json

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

def parse_json_string(json_string):
    return json.loads(json_string)


def save_json_file(data, file_path: str):
    try:
        with open(file_path, 'w', encoding='utf-8') as file:
            json.dump(data, file, indent=4)
        print(f"Successfully saved JSON file: {file_path}")
    except Exception as e:
        print(f"Error occurred while saving JSON file: {file_path}")
        print(f"Error: {e}")