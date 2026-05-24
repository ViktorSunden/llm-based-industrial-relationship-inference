

from typing import List, Tuple


FlatItem = Tuple[str, str] | Tuple[str, str, str]  # (key, value, value_type) triples for flattened JSON items

FlatItemList = List[FlatItem]

ChunkedItemList = List[Tuple[int, FlatItemList]]
