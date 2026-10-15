

from lxml import etree

# ------------------------------------------------
# XML file loading function, returning the tree root element
# ------------------------------------------------

def load_xml_file(file_path: str) -> etree._Element | None:
    try:
        data = etree.parse(file_path)
        root: etree._Element = data.getroot()
        print(f"\nSuccessfully loaded XML file: {file_path}")
        return root
    except FileNotFoundError:
        print(f"File not found: {file_path}")
        return None
    except Exception as e:
        print(f"Error occurred while loading XML file: {file_path}")
        print(f"Error: {e}")
        return None