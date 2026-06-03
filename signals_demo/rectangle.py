"""

Custom Classes in Python — Rectangle

Requirements:
  1. Initialised with length: int  and  width: int
  2. Iterable
  3. Iteration yields {'length': <value>} first, then {'width': <value>}

"""


class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        # Yield length dict first, then width dict
        yield {'length': self.length}
        yield {'width': self.width}


# Quick smoke-test (runs when this module is imported directly)
if __name__ == '__main__':
    rect = Rectangle(10, 5)
    for item in rect:
        print(item)
    # Expected output:
    # {'length': 10}
    # {'width': 5}
