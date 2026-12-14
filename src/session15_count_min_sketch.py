"""Count-Min Sketch for nonnegative frequency streams."""
import hashlib
import math


class CountMinSketch:
    def __init__(self, epsilon=0.01, delta=0.01):
        if not 0 < epsilon < 1 or not 0 < delta < 1:
            raise ValueError("epsilon and delta must be in (0, 1)")
        self.epsilon = epsilon
        self.delta = delta
        self.width = math.ceil(math.e / epsilon)
        self.depth = math.ceil(math.log(1 / delta))
        self.table = [[0] * self.width for _ in range(self.depth)]
        self.total = 0

    @staticmethod
    def _hash(item, seed):
        raw = f"{seed}:{item}".encode("utf-8")
        return int.from_bytes(hashlib.blake2b(raw, digest_size=8).digest(), "big")

    def _indexes(self, item):
        for row in range(self.depth):
            yield self._hash(item, row) % self.width

    def add(self, item, count=1):
        if count < 0:
            raise ValueError("Count-Min Sketch supports nonnegative updates only")
        for row, column in enumerate(self._indexes(item)):
            self.table[row][column] += count
        self.total += count

    def estimate(self, item):
        return min(self.table[row][column]
                   for row, column in enumerate(self._indexes(item)))

    @property
    def memory_counters(self):
        return self.width * self.depth
