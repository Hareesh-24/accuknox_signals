"""
Rectangle class
================
Requirements:
  1. Requires length: int and width: int to initialise.
  2. Instances are iterable.
  3. Iteration yields {'length': <value>} first, then {'width': <value>}.
"""


class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {"length": self.length}
        yield {"width": self.width}


# Quick manual check — not needed for the test suite but handy to run directly
if __name__ == "__main__":
    rect = Rectangle(10, 5)
    for item in rect:
        print(item)
    # Output:
    # {'length': 10}
    # {'width': 5}
