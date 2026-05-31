

from typing import List, Tuple

FlatItem = Tuple[str, str] # (key, value) pairs for flattened JSON items

FlatItemList = List[FlatItem]

ChunkedItemList = List[Tuple[int, FlatItemList]]

