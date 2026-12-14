"""Bounded-memory frequent-item summaries."""
import heapq


class MisraGries:
    def __init__(self, capacity=3):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.counters = {}

    def add(self, item, count=1):
        if count < 0:
            raise ValueError("updates must be nonnegative")
        for _ in range(count):
            if item in self.counters:
                self.counters[item] += 1
            elif len(self.counters) < self.capacity:
                self.counters[item] = 1
            else:
                for key in list(self.counters):
                    self.counters[key] -= 1
                    if self.counters[key] == 0:
                        del self.counters[key]

    def candidates(self):
        return dict(self.counters)


class SpaceSaving:
    def __init__(self, capacity=3):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.counters = {}

    def add(self, item, count=1):
        if count < 0:
            raise ValueError("updates must be nonnegative")
        for _ in range(count):
            if item in self.counters:
                self.counters[item] += 1
            elif len(self.counters) < self.capacity:
                self.counters[item] = 1
            else:
                victim = min(self.counters, key=self.counters.get)
                minimum = self.counters.pop(victim)
                self.counters[item] = minimum + 1

    def candidates(self):
        return dict(self.counters)


def exact_top_k(stream, k=5):
    counts = {}
    for item in stream:
        counts[item] = counts.get(item, 0) + 1
    return sorted(counts.items(), key=lambda pair: (-pair[1], str(pair[0])))[:k]
