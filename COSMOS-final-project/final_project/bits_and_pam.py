import numpy as np
import matplotlib.pyplot as plt
import math

def get_pam_constellation(M, Es=1):
    """ Generate an M-PAM constellation. """
    const = np.arange(-M+1,M,2)
    avg = np.mean(const ** 2)
    const = np.sqrt(Es/avg)*const
    return const

def bits_to_pam_symbols(bits, M):
    """Convert a bit sequence to a sequence of M-PAM symbols."""
    mpam = get_pam_constellation(M)
    k = int(math.log2(M))

    bits = np.asarray(bits, dtype=np.int64)
    if bits.size % k != 0:
        raise ValueError(f"Number of bits must be a multiple of log2(M) = {k}")

    weights = 1 << np.arange(k - 1, -1, -1)
    binvals = bits.reshape(-1, k) @ weights

    gray_idxs = binvals ^ (binvals >> 1)
    return mpam[gray_idxs]


def pam_symbols_to_bits(symbols, M):
    """Convert a sequence of M-PAM symbols back to a bit sequence."""
    mpam = get_pam_constellation(M)
    k = int(math.log2(M))

    symbols = np.asarray(symbols)

    boundaries = (mpam[:-1] + mpam[1:]) / 2
    gray_idxs = np.searchsorted(boundaries, symbols)

    vals = np.arange(M, dtype=np.int64)
    inverse_gray = np.empty(M, dtype=np.int64)
    inverse_gray[vals ^ (vals >> 1)] = vals

    binvals = inverse_gray[gray_idxs]

    bits = (binvals[:, None] >> np.arange(k - 1, -1, -1)) & 1
    return bits.reshape(-1)


# Here are some basic tests for your functions, feel free to add your own
# for debugging as you see fit.
def main():
    # Plot the constellation for M = 2.
    M = 2
    constellation = get_pam_constellation(M)
    plt.scatter(constellation, np.zeros_like(constellation))
    plt.show()

    # Test the conversion functions for M = 2.
    test_bits = [0, 0, 0, 1, 1, 0, 1, 0, 0, 1, 1, 1]
    symbols = bits_to_pam_symbols(test_bits, M)
    recovered_bits = pam_symbols_to_bits(symbols, M)
    print(test_bits)
    print(recovered_bits)
    assert(np.allclose(recovered_bits, test_bits))
    print(f"Success for M = {M}.")

    # Plot the constellation for M = 4.
    M = 4
    constellation = get_pam_constellation(M)
    plt.scatter(constellation, np.zeros_like(constellation))
    plt.show()

    # Test the conversion functions for M = 4.
    test_bits = [0, 0, 0, 1, 1, 0, 1, 0, 0, 1, 1, 1]
    symbols = bits_to_pam_symbols(test_bits, M)
    recovered_bits = pam_symbols_to_bits(symbols, M)
    print(test_bits)
    print(recovered_bits)
    assert(np.allclose(recovered_bits, test_bits))
    print(f"Success for M = {M}.")

    M = 8
    constellation = get_pam_constellation(M)
    plt.scatter(constellation, np.zeros_like(constellation))
    plt.show()

    # Test the conversion functions for M = 8.
    test_bits = [0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1]
    symbols = bits_to_pam_symbols(test_bits, M)
    recovered_bits = pam_symbols_to_bits(symbols, M)
    print(test_bits)
    print(recovered_bits)
    assert(np.allclose(recovered_bits, test_bits))
    print(f"Success for M = {M}.")

if __name__ == "__main__":
    main()
