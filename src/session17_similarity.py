"""MinHash/LSH and SimHash candidate generation for product descriptions."""
import hashlib
import re


def shingles(text, width=3):
    tokens = re.findall(r"[a-z0-9]+", str(text).lower())
    if not tokens:
        return set()
    if len(tokens) < width:
        return {" ".join(tokens)}
    return {" ".join(tokens[i:i + width]) for i in range(len(tokens) - width + 1)}


def jaccard_similarity(first, second):
    a, b = set(first), set(second)
    if not a and not b:
        return 1.0
    return len(a & b) / len(a | b)


def _stable_hash(value, seed=0):
    raw = f"{seed}:{value}".encode("utf-8")
    return int.from_bytes(hashlib.blake2b(raw, digest_size=8).digest(), "big")


def minhash_signature(tokens, num_hashes=64):
    tokens = set(tokens)
    if not tokens:
        return tuple([2 ** 64 - 1] * num_hashes)
    return tuple(min(_stable_hash(token, seed) for token in tokens)
                 for seed in range(num_hashes))


def lsh_candidate_pairs(documents, num_hashes=64, bands=8):
    if num_hashes % bands:
        raise ValueError("num_hashes must be divisible by bands")
    rows = num_hashes // bands
    signatures = {key: minhash_signature(value, num_hashes)
                  for key, value in documents.items()}
    buckets = {}
    for key, signature in signatures.items():
        for band in range(bands):
            part = signature[band * rows:(band + 1) * rows]
            buckets.setdefault((band, part), []).append(key)
    candidates = set()
    for members in buckets.values():
        for i, first in enumerate(members):
            for second in members[i + 1:]:
                candidates.add(tuple(sorted((first, second))))
    return sorted(candidates), signatures


def simhash(text, bits=64):
    tokens = re.findall(r"[a-z0-9]+", str(text).lower())
    if not tokens:
        return 0
    vector = [0] * bits
    for token in tokens:
        hashed = _stable_hash(token)
        for bit in range(bits):
            vector[bit] += 1 if (hashed >> bit) & 1 else -1
    result = 0
    for bit, value in enumerate(vector):
        if value >= 0:
            result |= 1 << bit
    return result


def hamming_distance(first, second):
    return (int(first) ^ int(second)).bit_count()


def simhash_candidate_pairs(documents, max_distance=3, bits=64):
    fingerprints = {key: simhash(value, bits) for key, value in documents.items()}
    keys = list(documents)
    pairs = []
    for i, first in enumerate(keys):
        for second in keys[i + 1:]:
            distance = hamming_distance(fingerprints[first], fingerprints[second])
            if distance <= max_distance:
                pairs.append((first, second, distance))
    return pairs, fingerprints
