import lzma
import os
from PIL import Image
import numpy as np
import matplotlib.pyplot as plt
from bytes_and_bits import bytes_to_bits, bits_to_bytes

#LZMA compresses data by combining pattern recognition with probability modeling to squeeze bytes into as few bits as possible. First, it scans the input data using a sliding window dictionary (LZ77 algorithm) to find repeating sequences of bytes, replacing redundant phrases or color values with short "distance and length" pointers that reference previously seen data. Next, it uses Markov chain context modeling to predict the likelihood of the next coming bit based on the immediate history of the preceding data. Finally, a range encoder uses these predictions to assign fractional bit lengths to incoming bits—giving highly predictable bits tiny fractions of space and rarer bits slightly more—packing the entire original message into a continuous, highly efficient stream of binary data.

def text_compression(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        text_content = f.read()
        
    file_bytes = text_content.encode('utf-8')
    compressed_bytes = lzma.compress(file_bytes)

    original_size = len(file_bytes)
    compressed_size = len(compressed_bytes)
    print('original_size', original_size)
    print('compressed_size', compressed_size)

    compressed_bits = bytes_to_bits(compressed_bytes)
    
    return compressed_bits

def text_file_to_bytes(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        text_content = f.read()
    file_bytes = text_content.encode('utf-8')
    return file_bytes

def bytes_to_text_file(file_bytes, output_file_path):
    text = file_bytes.decode("utf-8")
    with open(output_file_path, "w", encoding="utf-8") as f:
        f.write(text)

def image_compression(file_path):
    with open(file_path, "rb") as f:
        file_bytes = f.read()
    compressed_bytes = lzma.compress(file_bytes)
    
    original_size = len(file_bytes)
    compressed_size = len(compressed_bytes)
    print('original_size', original_size)
    print('compressed_size', compressed_size)

    compressed_bits = bytes_to_bits(compressed_bytes)
    
    return compressed_bits

def compress_file(file_path, file_type='text'):
    if file_type=='text':
        return text_compression(file_path)
    elif file_type=='image':
        return image_compression(file_path)
    else:
        return None

def text_decompression(compressed_bits):
    compressed_bytes = bits_to_bytes(compressed_bits)
    decompressed_bytes = lzma.decompress(compressed_bytes)
    return decompressed_bytes.decode("utf-8")

def image_decompression(compressed_bits):
    compressed_bytes = bits_to_bytes(compressed_bits)
    decompressed_bytes = lzma.decompress(compressed_bytes)
    image = Image.open(io.BytesIO(decompressed_bytes))
    return image

def decompress_file(compressed_bits, file_type="text"):
    if file_type == "text":
        return text_decompression(compressed_bits)
    elif file_type == "image":
        return image_decompression(compressed_bits)
    else:
        return None
