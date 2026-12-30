import numpy as np
from compression import *
from bytes_and_bits import *


# Counter header (NO signature)
def header(num_packets, header_length):
    counters = np.arange(num_packets, dtype=np.uint32)

    bits = ((counters[:, None] >>
            np.arange(header_length-1, -1, -1))
            & 1)

    return bits.astype(np.int8)


# Vectorized header detection for ALL packets
def detect_header(headers, repeats, header_length):
    """
    headers shape:
        (num_packets, repeats*header_length)

    returns:
        recovered indices shape:
        (num_packets,)
    """

    num_packets = headers.shape[0]

    # Split repetitions
    reshaped = headers.reshape(num_packets, repeats, header_length)

    # Majority vote across repetitions
    recovered_bits = (np.mean(reshaped, axis=1) >= 0.5).astype(np.uint8)

    # Convert bits -> integers
    powers = 2 ** np.arange(header_length-1, -1, -1)

    recovered_indices = recovered_bits @ powers

    return recovered_indices.astype(int)



def packetize(file_path, k_bits, repeats, header_length, signature=np.array([])):

    signature_length = len(signature)

    byte_data = text_file_to_bytes(file_path)
    file_length = len(byte_data)

    bit_data = bytes_to_bits(byte_data)

    np.savetxt("sentbits.csv", bit_data, delimiter=",")

    # Padding
    padding = np.zeros((-len(bit_data)) % k_bits, dtype=np.int8)

    bit_data = np.concatenate((bit_data, padding))

    payloads = bit_data.reshape(-1, k_bits)

    num_packets = payloads.shape[0]


    # Generate all headers at once
    counters = header(num_packets, header_length)

    # Repeat headers
    repeated_headers = np.repeat(
        counters,
        repeats,
        axis=1
    )

    # Allocate packets
    packetized_bits = np.zeros(
        (
            num_packets,
            signature_length +
            repeats*header_length +
            k_bits
        ),
        dtype=np.int8
    )


    # Insert signature
    if signature_length:
        packetized_bits[:, :signature_length] = signature


    # Insert headers
    packetized_bits[
        :,
        signature_length:
        signature_length + repeats*header_length
    ] = repeated_headers


    # Insert payload
    packetized_bits[
        :,
        signature_length + repeats*header_length:
    ] = payloads


    return packetized_bits, file_length



def depacketize(received_packets,
                num_packets,
                k_bits,
                repeats,
                header_length,
                signature_length=0):

    if len(received_packets) < num_packets:
        return None


    # Extract headers
    header_start = signature_length
    header_end = signature_length + repeats*header_length


    headers = received_packets[
        :num_packets,
        header_start:header_end
    ]


    # Decode ALL counters
    packet_indices = detect_header(
        headers,
        repeats,
        header_length
    )


    # Extract payloads
    payloads = received_packets[
        :num_packets,
        header_end:
    ]


    # Put packets back in order
    ordered_payloads = payloads[
        np.argsort(packet_indices)
    ]


    recovered_bits = ordered_payloads.reshape(-1)


    recovered_bytes = bits_to_bytes(
        recovered_bits[:-(len(recovered_bits)%8)]
    )


    return packet_indices, recovered_bytes
