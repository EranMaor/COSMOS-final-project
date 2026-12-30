"""
Layer 0 helpers: turning integers into fixed-width bit arrays and back,
plus a simple repetition encoder used for the metadata packet and the
per-LDPC-packet header (both need to survive channel noise *before*
any other coding scheme is decodable, so they get raw repetition
instead of anything fancier).
"""
import numpy as np


def int_to_bits(value: int, num_bits: int) -> np.ndarray:
    """MSB-first bit array of fixed width. Raises if value doesn't fit."""
    if value < 0 or value >= (1 << num_bits):
        raise ValueError(f"{value} does not fit in {num_bits} bits")
    bits = np.array([(value >> i) & 1 for i in range(num_bits - 1, -1, -1)], dtype=np.uint8)
    return bits


def bits_to_int(bits: np.ndarray) -> int:
    value = 0
    for b in bits:
        value = (value << 1) | int(b)
    return value


def repeat_bits(bits: np.ndarray, num_repeats: int) -> np.ndarray:
    """Simple repetition code: tile the whole bit sequence back to back."""
    return np.tile(bits, num_repeats)


def repetition_majority_vote(bits: np.ndarray, num_repeats: int) -> np.ndarray:
    """
    Inverse of repeat_bits: given num_repeats noisy copies concatenated
    back to back, recover the original sequence via bitwise majority vote.
    (Receiver-side helper -- included now so the encoder's framing choices
    are provably reversible, not just asserted.)
    """
    if len(bits) % num_repeats != 0:
        raise ValueError("bit length not divisible by num_repeats")
    n = len(bits) // num_repeats
    reshaped = bits.reshape(num_repeats, n)
    votes = reshaped.sum(axis=0)
    return (votes > (num_repeats / 2)).astype(np.uint8)
