#!/usr/bin/env python3
# hashcrack-pro: Intermediate educational hash cracking CLI tool

import argparse
import hashlib
import itertools
import json
import os
import sys
import time
import string
from dataclasses import dataclass
from typing import Iterable, List, Optional, Tuple
from concurrent.futures import ProcessPoolExecutor, as_completed

SUPPORTED = {"md5", "sha1", "sha256", "sha512", "pbkdf2-sha256"}

def _hex(h: bytes) -> str:
    return h.hex()

def _hash_bytes(alg: str, data: bytes, salt: Optional[bytes] = None, iterations: int = 100_000) -> str:
    alg = alg.lower()
    if alg not in SUPPORTED:
        raise ValueError(f"Unsupported algorithm: {alg}")
    if alg.startswith("pbkdf2-"):
        h = hashlib.pbkdf2_hmac("sha256", data, salt or b"", iterations)
        return _hex(h)
    else:
        h = getattr(hashlib, alg)()
        if salt:
            h.update(salt)
        h.update(data)
        return _hex(h.digest())

@dataclass
class TargetHash:
    algorithm: str
    hash_hex: str
    salt: Optional[bytes] = None
    iterations: int = 100_000
    label: Optional[str] = None

    def __post_init__(self):
        self.algorithm = self.algorithm.lower()
        if self.algorithm not in SUPPORTED:
            raise ValueError(f"Algorithm {self.algorithm} not in {SUPPORTED}")

def parse_hash_line(line: str) -> TargetHash:
    line = line.strip()
    if not line or line.startswith("#"):
        raise ValueError("skip")
    label = None
    if "|" in line:
        label, rest = line.split("|", 1)
    else:
        rest = line
    parts = rest.split(":")
    if len(parts) == 2:
        alg, hhex = parts
        salt = None
        iters = 100_000
    elif len(parts) == 3:
        alg, salt, hhex = parts
        salt = salt.encode()
        iters = 100_000
    elif len(parts) == 4:
        alg, salt, iters, hhex = parts
        salt = salt.encode()
        iters = int(iters)
    else:
        raise ValueError(f"Unrecognized hash format: {line}")
    return TargetHash(alg, hhex.lower(), salt, iters, label)

LEET_TABLE = str.maketrans({
    "a": "4", "e": "3", "i": "1", "o": "0", "s": "5", "t": "7"
})

def rule_mutations(word: str, numeric_suffix_max: int = 0) -> Iterable[str]:
    yield word
    yield word.capitalize()
    yield word.upper()
    yield word.lower()
    yield word.translate(LEET_TABLE)
    for suf in ["!", "?", "#", "2024", "2025", "@", "123", "!"]:
        yield word + suf
    for n in range(numeric_suffix_max + 1):
        if n == 0:
            continue
        yield f"{word}{n}"

def iter_dictionary(words: Iterable[str], numeric_suffix_max: int) -> Iterable[str]:
    for w in words:
        w = w.strip()
        if not w:
            continue
        for cand in rule_mutations(w, numeric_suffix_max):
            yield cand

CHARSETS = {
    "lower": string.ascii_lowercase,
    "upper": string.ascii_uppercase,
    "digits": string.digits,
    "alnum": string.ascii_letters + string.digits,
    "printable": string.ascii_letters + string.digits + string.punctuation,
}

def iter_bruteforce(charset: str, min_len: int, max_len: int) -> Iterable[str]:
    cs = CHARSETS.get(charset, charset)
    if not cs:
        raise ValueError("Empty charset")
    for L in range(min_len, max_len + 1):
        for tup in itertools.product(cs, repeat=L):
            yield "".join(tup)

def try_candidates(task: Tuple[TargetHash, List[str]]) -> Optional[Tuple[str, str]]:
    target, batch = task
    for cand in batch:
        h = _hash_bytes(target.algorithm, cand.encode(), target.salt, target.iterations)
        if h == target.hash_hex:
            return cand, h
    return None

def crack(targets: List[TargetHash], candidates: Iterable[str], workers: int = os.cpu_count() or 2, batch_size: int = 1024, progress: bool = True):
    found = {}
    start = time.time()
    remaining = {i: t for i, t in enumerate(targets)}
    total_tested = 0

    def batched(iterable, n):
        batch = []
        for item in iterable:
            batch.append(item)
            if len(batch) >= n:
                yield batch
                batch = []
        if batch:
            yield batch

    with ProcessPoolExecutor(max_workers=workers) as pool:
        for batch in batched(candidates, batch_size):
            futures = [pool.submit(try_candidates, (tgt, batch)) for tgt in remaining.values()]
            for fut in as_completed(futures):
                total_tested += batch_size
                res = fut.result()
                if res is None:
                    continue
                pwd, hhex = res
                matched_idx = None
                for i, t in remaining.items():
                    if t.hash_hex == hhex:
                        matched_idx = i
                        break
                if matched_idx is not None:
                    found_t = remaining.pop(matched_idx)
                    key = found_t.label or found_t.hash_hex[:10]
                    found[key] = {
                        "password": pwd,
                        "algorithm": found_t.algorithm,
                        "salt": (found_t.salt.decode() if found_t.salt else None),
                        "iterations": found_t.iterations,
                        "hash": found_t.hash_hex,
                    }
            if progress:
                elapsed = max(time.time() - start, 1e-6)
                rate = int(total_tested / elapsed)
                sys.stderr.write(f"\r[+] tested≈{total_tested}, {rate}/s, cracked {len(found)}/{len(targets)}")
                sys.stderr.flush()
            if not remaining:
                break
    if progress:
        sys.stderr.write("\n")
    return found

def load_targets(args) -> List[TargetHash]:
    targets = []
    if args.hash:
        if not args.algorithm:
            raise SystemExit("--algorithm is required when using --hash")
        targets.append(TargetHash(args.algorithm, args.hash.lower(), args.salt.encode() if args.salt else None, args.iterations, args.label))
    if args.hash_file:
        with open(args.hash_file, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                try:
                    targets.append(parse_hash_line(line))
                except ValueError:
                    continue
    if not targets:
        raise SystemExit("No targets provided")
    return targets

def load_dictionary(path: str) -> Iterable[str]:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            yield line.strip()

def main():
    ap = argparse.ArgumentParser(description="hashcrack-pro: educational hash cracking CLI")
    t = ap.add_argument_group("target")
    t.add_argument("--hash")
    t.add_argument("--algorithm", choices=sorted(SUPPORTED))
    t.add_argument("--salt")
    t.add_argument("--iterations", type=int, default=100_000)
    t.add_argument("--label")
    t.add_argument("--hash-file")

    m = ap.add_argument_group("modes")
    m.add_argument("--dict")
    m.add_argument("--rules-numeric-max", type=int, default=1000)
    m.add_argument("--bruteforce", action="store_true")
    m.add_argument("--charset", default="lower")
    m.add_argument("--min-len", type=int, default=1)
    m.add_argument("--max-len", type=int, default=6)

    p = ap.add_argument_group("perf/output")
    p.add_argument("--workers", type=int, default=max(2, (os.cpu_count() or 2) - 1))
    p.add_argument("--batch-size", type=int, default=2048)
    p.add_argument("--no-progress", action="store_true")
    p.add_argument("--json", action="store_true")

    args = ap.parse_args()

    targets = load_targets(args)
    streams = []
    if args.dict:
        streams.append(iter_dictionary(load_dictionary(args.dict), args.rules_numeric_max))
    if args.bruteforce:
        streams.append(iter_bruteforce(args.charset, args.min_len, args.max_len))
    if not streams:
        raise SystemExit("Select --dict or --bruteforce")

    def chained():
        for s in streams:
            yield from s

    found = crack(targets, chained(), workers=args.workers, batch_size=args.batch_size, progress=(not args.no_progress))
    if args.json:
        print(json.dumps(found, indent=2))
    else:
        if not found:
            print("No passwords cracked.")
        else:
            for label, info in found.items():
                print(f"[+] {label}: {info['password']} (alg={info['algorithm']} salt={info['salt']} iter={info['iterations']})")

if __name__ == "__main__":
    main()
