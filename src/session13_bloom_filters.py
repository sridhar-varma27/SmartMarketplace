"""Approximate membership structures for marketplace catalogue ingestion."""
import hashlib
import math
import random


def _hash64(value, seed=0):
    raw = f"{seed}:{value}".encode("utf-8")
    return int.from_bytes(hashlib.blake2b(raw, digest_size=8).digest(), "big")


class BloomFilter:
    def __init__(self, capacity, false_positive_rate=0.01):
        if capacity <= 0 or not 0 < false_positive_rate < 1:
            raise ValueError("capacity must be positive and false_positive_rate must be in (0, 1)")
        self.capacity = int(capacity)
        self.error_rate = float(false_positive_rate)
        self.bit_count = max(1, math.ceil(-capacity * math.log(false_positive_rate) / math.log(2) ** 2))
        self.hash_count = max(1, round(self.bit_count / capacity * math.log(2)))
        self.bits = bytearray((self.bit_count + 7) // 8)
        self.inserted = 0

    def _indexes(self, item):
        first = _hash64(item, 1)
        second = _hash64(item, 2) | 1
        for i in range(self.hash_count):
            yield (first + i * second) % self.bit_count

    def add(self, item):
        for index in self._indexes(item):
            self.bits[index // 8] |= 1 << (index % 8)
        self.inserted += 1

    def might_contain(self, item):
        return all(self.bits[i // 8] & (1 << (i % 8)) for i in self._indexes(item))

    @property
    def memory_bytes(self):
        return len(self.bits)


class CountingBloomFilter:
    def __init__(self, capacity, false_positive_rate=0.01, counter_bits=4):
        self.base = BloomFilter(capacity, false_positive_rate)
        self.max_counter = (1 << counter_bits) - 1
        self.counters = [0] * self.base.bit_count

    def add(self, item):
        for index in self.base._indexes(item):
            self.counters[index] = min(self.max_counter, self.counters[index] + 1)

    def might_contain(self, item):
        return all(self.counters[i] > 0 for i in self.base._indexes(item))

    def remove(self, item):
        indexes = list(self.base._indexes(item))
        if not self.might_contain(item):
            return False
        if any(self.counters[i] == self.max_counter for i in indexes):
            return False
        for index in indexes:
            self.counters[index] -= 1
        return True


class ScalableBloomFilter:
    def __init__(self, initial_capacity=100, false_positive_rate=0.01, growth=2):
        if initial_capacity <= 0 or growth < 2:
            raise ValueError("initial_capacity must be positive and growth must be at least 2")
        self.initial_capacity = initial_capacity
        self.error_rate = false_positive_rate
        self.growth = growth
        self.filters = [BloomFilter(initial_capacity, false_positive_rate / 2)]

    def add(self, item):
        current = self.filters[-1]
        if current.inserted >= current.capacity:
            next_capacity = current.capacity * self.growth
            next_error = self.error_rate / (2 ** (len(self.filters) + 1))
            self.filters.append(BloomFilter(next_capacity, next_error))
        self.filters[-1].add(item)

    def might_contain(self, item):
        return any(layer.might_contain(item) for layer in self.filters)

    @property
    def memory_bytes(self):
        return sum(layer.memory_bytes for layer in self.filters)


class CuckooFilter:
    """Bucketed fingerprint filter with bounded relocation and deletion."""
    def __init__(self, capacity=256, bucket_size=4, max_kicks=100, fingerprint_bits=12, seed=7):
        required_buckets = max(2, math.ceil(capacity / bucket_size))
        self.bucket_count = 1 << (required_buckets - 1).bit_length()
        self.bucket_size = bucket_size
        self.max_kicks = max_kicks
        self.fingerprint_bits = fingerprint_bits
        self.mask = (1 << fingerprint_bits) - 1
        self.buckets = [[] for _ in range(self.bucket_count)]
        self.rng = random.Random(seed)
        self.count = 0
        self.relocation_swaps = 0
        self.failed_insertions = 0

    def _fingerprint(self, item):
        return (_hash64(item, 13) & self.mask) or 1

    def _index(self, item):
        return _hash64(item, 17) % self.bucket_count

    def _alternate(self, index, fingerprint):
        return index ^ (_hash64(fingerprint, 19) & (self.bucket_count - 1))

    def add(self, item):
        fingerprint = self._fingerprint(item)
        first = self._index(item)
        second = self._alternate(first, fingerprint)
        for index in (first, second):
            if len(self.buckets[index]) < self.bucket_size:
                self.buckets[index].append(fingerprint)
                self.count += 1
                return True
        original_buckets = [bucket[:] for bucket in self.buckets]
        index = self.rng.choice((first, second))
        current = fingerprint
        swaps = 0
        for _ in range(self.max_kicks):
            slot = self.rng.randrange(self.bucket_size)
            self.buckets[index][slot], current = current, self.buckets[index][slot]
            swaps += 1
            index = self._alternate(index, current)
            if len(self.buckets[index]) < self.bucket_size:
                self.buckets[index].append(current)
                self.count += 1
                self.relocation_swaps += swaps
                return True
        self.buckets = original_buckets
        self.failed_insertions += 1
        return False

    def might_contain(self, item):
        fingerprint = self._fingerprint(item)
        first = self._index(item)
        second = self._alternate(first, fingerprint)
        return fingerprint in self.buckets[first] or fingerprint in self.buckets[second]

    def remove(self, item):
        fingerprint = self._fingerprint(item)
        first = self._index(item)
        second = self._alternate(first, fingerprint)
        for index in (first, second):
            if fingerprint in self.buckets[index]:
                self.buckets[index].remove(fingerprint)
                self.count -= 1
                return True
        return False
