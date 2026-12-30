import numpy as np
import matplotlib.pyplot as plt
import scipy.signal as signal
import time 
import sys

import tkinter as tk

from cosmos import *
from digicomm import *
from detection import *
import adi
from bits_and_pam import *
from bytes_and_bits import *
from ldpc_shell import *
from metadata import *
# Directory for saving plots
dir_plots = 'plots/'

# ---------------------------------------------------------------
# Setup.
# ---------------------------------------------------------------
sdr = adi.Pluto("usb:1.1.5")

rx = PlutoReceiver()
rx.set_sdr(sdr)
rx.set_buffer_size(2e5)
rx.set_channel(4)
rx.set_gain_level(80)
rx.desired_transmit_symbols_real = False


tx = PlutoTransmitter()
tx.set_sdr(sdr)
tx.set_channel(2)
tx.set_power_level(75)
tx.sdr.tx_destroy_buffer()

#a bunch of symbols are received
M_header = 2
M_payload = 16
ack_signature = [1,1,1,1,1,1,1,1,1,1,1,1]

# ---------------------------------------------------------------
# Visual.
# ---------------------------------------------------------------
root = tk.Tk()
root.title("SDR Live Packet Receiver")
root.geometry("600x400")
text = tk.Text(root, height=10, width=50)
text.pack(expand=True, fill=tk.BOTH)
counter=0

root.update()

def append_to_gui(bits):
    """Converts newly received packet bits to readable text and updates Tkinter live."""
    raw_bytes = bytes(bits_to_bytes(bits))
    text_data = raw_bytes.decode('utf-8', errors='replace')
    text.insert(tk.END, text_data)
    text.see(tk.END)       # Auto-scrolls text box to the newest entry
    root.update()
    
# ---------------------------------------------------------------
# Metadata.
# ---------------------------------------------------------------
metadata_signature = [0,1,1,0,0,1,1,0,0,1,1,0]
metadata_header_length = len(metadata_signature)
rx.num_transmit_symbols = int(len(metadata_signature)/np.log2(M_header) + int((METADATA_REPEATS*METADATA_PAYLOAD_BITS)/np.log2(M_payload)))
cont = True
while cont:
    # fetch some RX symbols
    rx_symbols = rx.receive()
    if rx_symbols is None:
        continue

    #parse the metadata into header and payload
    
    received_metadata_symbols = rx_symbols[:metadata_header_length]
    received_metadata_decisions = pam_detect(np.real(received_metadata_symbols), M_header)
    received_metadata_signature = pam_symbols_to_bits(received_metadata_decisions, M_header)
   
    result = np.array_equal(metadata_signature,received_metadata_signature)
    if result:
        print('Expected metadata received!')
        
    else:
        #print('Wrong metadata received. Received:', received_metadata_signature)
        continue
    
    ack_bits = np.concatenate((ack_signature, metadata_signature))
    ack_symbols = bits_to_pam_symbols(ack_bits, M_header)
    
    if result:
        payload_symbols = rx_symbols[metadata_header_length:]
        #payload_decisions = pam_detect(np.real(payload_symbols), M_payload)
        #payload_bits = pam_symbols_to_bits(np.real(payload_decisions), M_payload)
        payload_bits = qam_detect((payload_symbols), M_payload)
        np.savetxt("receivepacket.csv", payload_bits, delimiter=",")

        file_num_bytes, n_packets = parse_metadata_packet(payload_bits)
        
    # respond to the sender with an ACK
        #print("Sending ACK!")

        tx.sdr.tx_destroy_buffer()
        tx.transmit(ack_symbols)
        #print('Received successfully!')
        cont = False
# ---------------------------------------------------------------
# Header.
# ---------------------------------------------------------------
packets_comb = 20
num_bits_counter = 12
known_signature = [1,0,1,0,1,0,1,0,1,0,1,0]
num_bits_signature = len(known_signature)

num_symbols_header = int((num_bits_counter + num_bits_signature)//np.log2(M_header))
#print('Num symbols header: ', num_symbols_header)

rx.num_transmit_symbols = int(num_symbols_header + (1024*packets_comb//np.log2(M_payload)))

counter = counter_to_bits(0, num_bits_counter)
header = np.concatenate((known_signature,counter))
num_bits_header = len(header)


# ---------------------------------------------------------------
# Receive.
# ---------------------------------------------------------------
# bits = [1,1,1,0]
# rx_symbols = bits_to_pam_symbols(bits,M)
# bits_rx = pam_symbols_to_bits(decisions, M)
# print(bits_rx)
# print(isequal(bits,bits_rx))

decodingshell=LDPC(0.1,1024,3,8)
verybegin=time.time()
ldpctime=0
#print("Number of packets:", n_packets, "File byte number:", file_num_bytes)
big_message=np.array([0,0,1,1,0,0,0,1])
for packet_index in range(n_packets):
    packet_start_time=time.time()
    expected_counter_bits = counter_to_bits(packet_index, num_bits_counter)
    #print('Looking for packet #: ', packet_index)
    cont = True
    while cont:
        # fetch some RX symbols
        rx_symbols = rx.receive()
        if rx_symbols is None:
            continue
    
        #parse the symbols into header and payload

        header_symbols = rx_symbols[:num_symbols_header]
        header_decisions = pam_detect(np.real(header_symbols), M_header)
        header_bits = pam_symbols_to_bits(header_decisions, M_header)
 
        signature = header_bits[:num_bits_signature]
        received_counter_bits = header_bits[num_bits_signature:]
        
        result = np.array_equal(expected_counter_bits,received_counter_bits)
        if result:
            #print('Expected counter received!')
            pass
        else:
            #print('Wrong counter received. Received:', received_counter_bits)
            continue
    
        # check if valid signature found
        result = np.array_equal(signature,known_signature)

        ack_counter = received_counter_bits
        ack_bits = np.concatenate((ack_signature, ack_counter))
        ack_symbols = bits_to_pam_symbols(ack_bits, M_header)
        
        if result:
            payload_symbols = rx_symbols[num_symbols_header:]
            #payload_decisions = pam_detect(payload_symbols, M_payload)
            #payload_bits = pam_symbols_to_bits(payload_decisions, M_payload)
            payload_bits = qam_detect(payload_symbols, M_payload)
            # print(bits_to_bytes(payload_bits))
            payload_bits_separated = payload_bits.reshape(-1, 1024)
            decoded_bits = np.array([], dtype=np.int8)
            ldpctime=ldpctime-time.time()
            for payload in payload_bits_separated:
                decoded_bits=np.concatenate((decoded_bits,decodingshell.decoding_corrupted(payload)))
            big_message=np.concatenate((big_message,decoded_bits))
            append_to_gui(decoded_bits)
            ldpctime=ldpctime+time.time()
            
            # respond to the sender with an ACK
            # print("Sending ACK!")
            # print(ack_bits)
            # print(ack_symbols)

            tx.sdr.tx_destroy_buffer()
            tx.transmit(ack_symbols)
            #print('Received successfully!')
            
            packet_end_time=time.time()
            print("Currently transmitting at ", (78*packets_comb*0.001)/(packet_end_time-packet_start_time)," kilobytes per second")
            cont = False
        else:
            # do nothing?
            pass    

#bits = [1,0,1,0,1,0,1,0,1,0,1,0]
#bits = np.array(bits)
# sys.exit()

M = 4

bits_ack = [1,1,1,1,1,1,1,1,1,1,1,1]
symbols_ack = bits_to_pam_symbols(ack_bits,M)

#print(bits_to_bytes(big_message[:8*file_num_bytes+1]))
#we had cont here before
print('Done!')
print(ldpctime)
print(time.time()-verybegin)
time.sleep(3)
# if decisions = [-1,1,-1,1]

if False:
    plt.figure(figsize=(6, 6))
    plt.scatter(np.real(rx_symbols),np.imag(rx_symbols), color='red', label='Received PAM Symbols')
    plt.title('Data Symbols After Equalization')
    plt.xlabel('Real Component')
    plt.ylabel('Imaginary Component')
    plt.grid(True)
    plt.legend()
    filename = dir_plots + 'main_tx_rx_02' + '.pdf'
    #plt.savefig(filename)
    filename = dir_plots + 'main_tx_rx_02' + '.svg'
    #plt.savefig(filename)
    plt.show()