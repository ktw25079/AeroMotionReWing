"""Read named columns from this project's archived RecurDyn 2023 Plot layout."""
from math import isfinite
from struct import unpack_from


def samples(data, channels, *, rows, columns):
    # In this export a tree of UTF-16 labels precedes row-major float64 samples.
    if unpack_from("<5I", data) != (3, 0, 11516, 0, 2):
        raise ValueError("Unexpected Plot header")
    offset = 20
    names = []

    def integer():
        nonlocal offset
        number, = unpack_from("<I", data, offset)
        offset += 4
        return number

    def label():
        nonlocal offset
        if data[offset:offset+3] != b"\xff\xfe\xff" or data[offset+3] == 255:
            raise ValueError("Unexpected Plot label")
        size = data[offset+3] * 2
        offset += 4
        offset += size
        return data[offset-size:offset].decode("utf-16-le")

    def visit(path):
        key = path + [label()]
        children = integer()
        if children:
            for _ in range(children):
                visit(key)
        else:
            if integer() == 0xffffffff:
                label()  # additional unit name for some tire channels
            names.append("/".join(key[1:]))

    if [label() for _ in range(5)] != ["N", "kg", "mm", "s", "rad"]:
        raise ValueError("Unexpected Plot units")
    visit([])
    if len(names) != columns or offset + rows*columns*8 != len(data):
        raise ValueError("Plot dimensions do not match the archived run")
    if any(names.count(key) != 1 for key in channels):
        raise ValueError("Missing or ambiguous Plot channel")
    indices = [names.index(key) for key in channels]
    for i in range(rows):
        row = [unpack_from("<d", data, offset + 8*(columns*i+j))[0] for j in indices]
        if not all(map(isfinite, row)):
            raise ValueError(f"Nonfinite data at row {i}")
        yield row
