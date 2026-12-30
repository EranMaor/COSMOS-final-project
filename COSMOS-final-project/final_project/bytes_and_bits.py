import io
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image


# Converting between bits and bytes.
# You may find the following helpful:
# np.frombuffer()
# np.unpackbits()
# np.packbits()
# .tobytes()

def bytes_to_bits(byte_data):
    """
    Convert raw bytes into a bit sequence.
    """
    # Add your conversion code here.

    byte_array = np.frombuffer(byte_data, dtype=np.uint8)
    return np.unpackbits(byte_array)
    
    

def bits_to_bytes(bits):
    """
    Convert a bit sequence back into raw bytes.
    """
    # Add your conversion code here.
    
    new = np.packbits(bits)
    return new.tobytes()
    
    

# Here are some basic tests for your functions, feel free to add your own
# for debugging as you see fit.

def main():
    test_bytes = bytes.fromhex("123456")
    bits = bytes_to_bits(test_bytes)
    recovered_bytes = bits_to_bytes(bits)

    assert(recovered_bytes == test_bytes)
    print("Success.")
    

if __name__ == "__main__":
    main()
