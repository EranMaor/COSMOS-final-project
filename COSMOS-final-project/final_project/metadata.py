"""
Layer 1: the metadata (first) packet.

Fields:
    - 30 bits : number of bytes in the file          (0 .. 1,073,741,823)
    - 12  bits : n, total number of RS-encoded packets (0 .. 4,095)
This 42-bit payload is then repeated 500x (raw repetition, no other
FEC) since it has to be decodable before anything else -- the receiver
needs n and the file size before it can even know how many LDPC
packets to expect.
"""
import numpy as np
from bitutils import int_to_bits, bits_to_int, repeat_bits, repetition_majority_vote

FILE_SIZE_BITS = 30
NUM_PACKETS_BITS = 12
METADATA_PAYLOAD_BITS = FILE_SIZE_BITS + NUM_PACKETS_BITS  # 42
METADATA_REPEATS = 30


def create_metadata_packet(file_num_bytes: int, n_packets: int) -> np.ndarray:
    if file_num_bytes >= (1 << FILE_SIZE_BITS):
        raise ValueError(
            f"File is {file_num_bytes} bytes; max representable in "
            f"{FILE_SIZE_BITS} bits is {(1 << FILE_SIZE_BITS) - 1} bytes."
        )
    if n_packets >= (1 << NUM_PACKETS_BITS):
        raise ValueError(
            f"n_packets={n_packets} does not fit in {NUM_PACKETS_BITS} bits "
            f"(max {(1 << NUM_PACKETS_BITS) - 1})."
        )
    size_bits = int_to_bits(file_num_bytes, FILE_SIZE_BITS)
    n_bits = int_to_bits(n_packets, NUM_PACKETS_BITS)
    payload = np.concatenate((size_bits, n_bits))
    assert len(payload) == METADATA_PAYLOAD_BITS
    return repeat_bits(payload, METADATA_REPEATS)


def parse_metadata_packet(rx_bits: np.ndarray):
    """Receiver-side inverse, used here purely to prove round-trip correctness."""
    expected_len = METADATA_PAYLOAD_BITS * METADATA_REPEATS
    if len(rx_bits) != expected_len:
        raise ValueError(f"expected {expected_len} bits, got {len(rx_bits)}")
    payload = repetition_majority_vote(rx_bits, METADATA_REPEATS)
    file_num_bytes = bits_to_int(payload[:FILE_SIZE_BITS])
    n_packets = bits_to_int(payload[FILE_SIZE_BITS:])
    return file_num_bytes, n_packets

