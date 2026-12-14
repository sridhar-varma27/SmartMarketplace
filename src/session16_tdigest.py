"""Compact empirical quantile summary inspired by t-digest centroid merging."""
from dataclasses import dataclass


@dataclass
class Centroid:
    mean: float
    weight: int


class TDigest:
    def __init__(self, compression=100):
        if compression < 10:
            raise ValueError("compression must be at least 10")
        self.compression = compression
        self.centroids = []
        self.count = 0

    def add(self, value, weight=1):
        if weight <= 0:
            raise ValueError("weight must be positive")
        self.centroids.append(Centroid(float(value), int(weight)))
        self.count += int(weight)
        if len(self.centroids) > self.compression * 8:
            self.compress()

    def update(self, values):
        for value in values:
            self.add(value)
        self.compress()

    def compress(self):
        if len(self.centroids) <= 1:
            return
        ordered = sorted(self.centroids, key=lambda c: c.mean)
        merged = []
        cumulative = 0
        current = ordered[0]
        for candidate in ordered[1:]:
            q = (cumulative + current.weight / 2) / max(1, self.count)
            limit = max(1.0, 4 * self.count * q * (1 - q) / self.compression)
            if current.weight + candidate.weight <= limit:
                total = current.weight + candidate.weight
                current = Centroid((current.mean * current.weight +
                                    candidate.mean * candidate.weight) / total, total)
            else:
                merged.append(current)
                cumulative += current.weight
                current = candidate
        merged.append(current)
        self.centroids = merged

    def quantile(self, q):
        if not 0 <= q <= 1:
            raise ValueError("q must be between 0 and 1")
        if not self.count:
            return None
        self.compress()
        target = q * (self.count - 1)
        cumulative = 0
        for centroid in self.centroids:
            if target < cumulative + centroid.weight:
                return centroid.mean
            cumulative += centroid.weight
        return self.centroids[-1].mean

    @property
    def centroid_count(self):
        return len(self.centroids)

    @property
    def memory_bytes_estimate(self):
        return len(self.centroids) * 16
