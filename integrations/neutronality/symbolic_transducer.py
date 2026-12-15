#!/usr/bin/env python3
"""N16-12 symbolic stream transducer. Reversible serialization, NOT cryptography."""
from __future__ import annotations
import binascii
from typing import Iterable

# 16 visible Burmese/Myanmar glyphs represent hexadecimal nibbles.
ALPHABET = "၀၁၂၃၄၅၆၇၈၉ကခဂဃငစ"
PREFIX = "N16-12|v1"
SEPARATOR = "·"
INDEX = {ch: i for i, ch in enumerate(ALPHABET)}

def encode_bytes(data: bytes) -> str:
    symbols = []
    for byte in data:
        symbols.append(ALPHABET[byte >> 4] + ALPHABET[byte & 15])
    body = SEPARATOR.join(symbols)
    crc = binascii.crc32(data) & 0xffffffff
    return f"{PREFIX}|{len(data)}|{body}|{crc:08x}"

def decode_bytes(stream: str) -> bytes:
    parts = stream.split("|", 4)
    if len(parts) != 5 or "|".join(parts[:2]) != PREFIX:
        raise ValueError("unsupported N16-12 stream header")
    try:
        expected_len = int(parts[2])
        expected_crc = int(parts[4], 16)
    except ValueError as exc:
        raise ValueError("invalid N16-12 length/checksum") from exc
    if expected_len < 0 or expected_len > 16_777_216:
        raise ValueError("N16-12 length outside bounds")
    if expected_len == 0:
        if parts[3] != "":
            raise ValueError("unexpected symbols for empty stream")
        data = b""
    else:
        pairs = parts[3].split(SEPARATOR)
        if len(pairs) != expected_len:
            raise ValueError("symbol count does not match declared length")
        out = bytearray()
        for pair in pairs:
            if len(pair) != 2 or pair[0] not in INDEX or pair[1] not in INDEX:
                raise ValueError("invalid N16-12 symbol pair")
            out.append((INDEX[pair[0]] << 4) | INDEX[pair[1]])
        data = bytes(out)
    if (binascii.crc32(data) & 0xffffffff) != expected_crc:
        raise ValueError("N16-12 checksum mismatch")
    return data

def encode_text(text: str) -> str:
    return encode_bytes(text.encode("utf-8"))

def decode_text(stream: str) -> str:
    return decode_bytes(stream).decode("utf-8")

def visual_tokens(stream: str) -> list[dict[str, object]]:
    """Presentation metadata only; hue is not a key and provides no secrecy."""
    decoded = decode_bytes(stream)
    tokens = []
    for index, byte in enumerate(decoded):
        tokens.append({
            "index": index,
            "high_nibble": byte >> 4,
            "low_nibble": byte & 15,
            "high_symbol": ALPHABET[byte >> 4],
            "low_symbol": ALPHABET[byte & 15],
            "hue_degrees": round(((byte / 255.0) * 300.0) % 360.0, 3),
        })
    return tokens

def entropy_bits_per_byte(data: bytes) -> float:
    """Shannon entropy estimate; it measures, but does not compress, the input."""
    if not data:
        return 0.0
    from math import log2
    counts = [0] * 256
    for value in data:
        counts[value] += 1
    total = len(data)
    return -sum((n / total) * log2(n / total) for n in counts if n)
