class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}


# quick test
if __name__ == "__main__":
    r = Rectangle(10, 5)
    for val in r:
        print(val)
