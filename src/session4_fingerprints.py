"""Session 4: randomised fingerprints with exact collision verification."""
import hashlib
from collections import defaultdict


def normalize_text(value):
    return " ".join(str(value).casefold().split())


def fingerprint(value, bits=8, salt=b"smart-marketplace-co1"):
    bits = max(1, min(256, int(bits)))
    digest = hashlib.blake2b(normalize_text(value).encode("utf-8"),
                             key=salt[:64], digest_size=32).digest()
    number = int.from_bytes(digest, "big")
    return number & ((1 << bits) - 1)


def fingerprint_candidates(records, bits=8):
    buckets = defaultdict(list)
    for record in records:
        buckets[fingerprint(record["title"], bits)].append(record)
    candidates = []
    collisions = []
    verified_duplicates = []
    for fp, group in buckets.items():
        if len(group) > 1:
            collisions.append({"Fingerprint": fp, "Records in Bucket": len(group),
                               "Product Names": ", ".join(p["title"] for p in group)})
            by_exact_text = defaultdict(list)
            for record in group:
                by_exact_text[normalize_text(record["title"])].append(record)
            for exact_group in by_exact_text.values():
                if len(exact_group) > 1:
                    verified_duplicates.append(exact_group)
            candidates.extend(group)
    return {"collision_buckets": collisions,
            "candidate_records": candidates,
            "verified_duplicate_groups": verified_duplicates,
            "bucket_count": len(buckets)}


def naive_pair_comparisons(records):
    return len(records) * (len(records) - 1) // 2


def collision_demo(bits=2):
    sample = [
        {"id": "D1", "title": "HP Pavilion"},
        {"id": "D2", "title": "HP   Pavilion"},
        {"id": "D3", "title": "Dell Inspiron"},
        {"id": "D4", "title": "Lenovo ThinkPad"},
        {"id": "D5", "title": "Samsung Galaxy"},
        {"id": "D6", "title": "Acer Aspire"},
    ]
    return sample, fingerprint_candidates(sample, bits)
