import ldpc
import pyldpc
import numpy as np
import time
import matplotlib.pyplot as plt
class LDPC:

    def __init__(self,channel_error,codeword_size,ratio_in,ratio_out):
        self.channel_error=channel_error
        self.H, self.G = pyldpc.make_ldpc(
            codeword_size,
            ratio_in,
            ratio_out,
            systematic=True,
            sparse=True
        )

        self.n = self.G.shape[0]
        self.k = self.G.shape[1]


    def encode(self, message):

        return (
            (self.G.astype(np.uint8) @ message.transpose()) % 2
        ).astype(np.uint8)

    def extract_message(self, codeword):

        return (
            (self.T @ codeword) % 2
        ).astype(np.uint8)
    def decoding_corrupted(self,corrupted_codeword):
        self.decoder = ldpc.BpDecoder(self.H,error_rate=self.channel_error,input_vector_type="received_vector")
        decorrupted=self.decoder.decode(corrupted_codeword)
        return(decorrupted[:self.k])
