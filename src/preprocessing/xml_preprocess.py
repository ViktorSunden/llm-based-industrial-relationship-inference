from collections import defaultdict

def flatten_xml(element, path=""):
    items = []

    # ---- correct path handling (NO re-adding tag) ----
    current = path if path else element.tag

    # ---- attributes ----
    for k, v in element.attrib.items():
        items.append((f"{current}.@{k}", v))

    children = list(element)

    # ---- leaf ----
    if not children:
        if element.text and element.text.strip():
            items.append((current, element.text.strip()))
        return items

    # ---- sibling indexing ----
    tag_total = defaultdict(int)
    tag_count = defaultdict(int)

    for c in children:
        tag_total[c.tag] += 1

    for child in children:
        tag = child.tag
        idx = tag_count[tag]
        tag_count[tag] += 1

        if tag_total[tag] > 1:
            child_path = f"{current}.{tag}[{idx}]"
        else:
            child_path = f"{current}.{tag}"

        items.extend(flatten_xml(child, child_path))

    return items

def xml_preprocess_text(xml_data, input_file):

    provenance_lines = flatten_xml(xml_data)

    for line in provenance_lines:
        print(line)
    
    return provenance_lines