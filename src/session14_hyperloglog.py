"""HyperLogLog cardinality estimator with merge support."""
import hashlib
import math


class HyperLogLog:
    def __init__(self, precision=10):
        if not 4 <= precision <= 16:
            raise ValueError("precision must be between 4 and 16")
        self.precision = precision
        self.register_count = 1 << precision
        self.registers = [0] * self.register_count

    @staticmethod
    def _hash(value):
        raw = hashlib.blake2b(str(value).encode("utf-8"), digest_size=8).digest()
        return int.from_bytes(raw, "big")

    def add(self, value):
        hashed = self._hash(value)
        index = hashed >> (64 - self.precision)
        remainder = hashed & ((1 << (64 - self.precision)) - 1)
        rank = (64 - self.precision) - remainder.bit_length() + 1
        self.registers[index] = max(self.registers[index], rank)

    def update(self, values):
        for value in values:
            self.add(value)

    def estimate(self):
        m = self.register_count
        if m == 16:
            alpha = 0.673
        elif m == 32:
            alpha = 0.697
        elif m == 64:
            alpha = 0.709
        else:
            alpha = 0.7213 / (1 + 1.079 / m)
        harmonic = sum(2.0 ** (-value) for value in self.registers)
        estimate = alpha * m * m / harmonic
        zeros = self.registers.count(0)
        if estimate <= 2.5 * m and zeros:
            estimate = m * math.log(m / zeros)
        return round(estimate)

    def merge(self, other):
        if self.precision != other.precision:
            raise ValueError("HyperLogLog precision must match for merge")
        self.registers = [max(a, b) for a, b in zip(self.registers, other.registers)]
        return self
