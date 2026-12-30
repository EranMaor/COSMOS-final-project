import numpy as np
import matplotlib.pyplot as plt
import scipy.signal as signal
import time 
import sys

from cosmos import *
from digicomm import *
from bits_and_pam import *
from detection import *
from compression import *
from packetizing import *
from ldpc_shell import *
from metadata import *
import adi

# Directory for saving plots
dir_plots = 'plots/'

# ---------------------------------------------------------------
# Setup.
# ---------------------------------------------------------------
sdr = adi.Pluto("usb:1.1.5")

tx = PlutoTransmitter()
tx.set_sdr(sdr)
tx.set_channel(4)
tx.set_power_level(75)

rx = PlutoReceiver()
rx.set_sdr(sdr)
rx.set_buffer_size(1e5)
rx.set_channel(2)
rx.set_gain_level(80)
rx.desired_transmit_symbols_real = True
rx.num_transmit_symbols = 24

repeats = 1 #Keep at 1 for now

# ---------------------------------------------------------------
# Header.
# ---------------------------------------------------------------
bits_signature = [1,0,1,0,1,0,1,0,1,0,1,0]
num_bits_signature = len(bits_signature)
num_bits_counter = 12
M_header = 2
M_payload = 16 # modulation order of payload transmission
num_bits_header = num_bits_signature + (num_bits_counter*repeats)


# ---------------------------------------------------------------
# Packetizing
# ---------------------------------------------------------------

file_name = 'final_project/odyssey.txt'

#non_compressed_file = 'final_project/gutenberg_100mb.txt'
#compressed_bits = text_compression(non_compressed_file)

packets_comb = 20
k_bits = 642 * packets_comb
packets, file_numofbytes = packetize(file_name, k_bits, repeats, num_bits_counter, bits_signature)
encoding = LDPC(0.01,1024,3,8)
payload_bits=(packets[:,num_bits_header:]).reshape(-1, 642)

encoded_payload_bits = encoding.encode(payload_bits).T.reshape(-1, packets_comb*1024)
packets = np.concatenate((packets[:,:num_bits_header].transpose(),encoded_payload_bits.transpose())).transpose()
# ---------------------------------------------------------------
# ACK.
# ---------------------------------------------------------------
ack_signature = [1,1,1,1,1,1,1,1,1,1,1,1]
num_ack_bits = 24
M_ack = 2
num_ack_symbols = int(num_ack_bits//np.log2(M_ack))

# ---------------------------------------------------------------
# Transmit.
# ---------------------------------------------------------------
num_packets = len(packets) # num packets to transmit

metadata_signature = [0,1,1,0,0,1,1,0,0,1,1,0]
metadata_payload = create_metadata_packet(file_numofbytes, num_packets)
metadata_packet = np.concatenate((metadata_signature, metadata_payload))

header_symbols = bits_to_pam_symbols(metadata_packet[:num_bits_signature],M_header)
payload_symbols = qam_modulate(metadata_packet[num_bits_signature:],M_payload)

# packet symbols
metadata_symbols = np.concatenate((header_symbols,payload_symbols))

# 1. transmit packet
print("Transmitting metadata")
tx.transmit(metadata_symbols)

received_ack = False
ack_bits = np.concatenate((ack_signature, metadata_signature))
while not received_ack:
    # 3. listen for ACK
    rx.num_transmit_symbols = num_ack_symbols
    ack_symbols = rx.receive()
    if ack_symbols is None:
        continue
    ack_decisions = pam_detect(ack_symbols, M_ack)
    
    # 4. decode ACK
    received_ack_bits = pam_symbols_to_bits(ack_symbols, M_ack)
    
    received_ack_bits_signature = received_ack_bits[:num_bits_signature]
    received_ack_bits_metadata_signature = received_ack_bits[num_bits_signature:]
    received_ack_metadata_signature = int("".join(map(str, received_ack_bits_metadata_signature)), 2)

    check_ack_signature = np.array_equal(ack_signature,received_ack_bits_signature)
    check_ack_metadata_signature = np.array_equal(metadata_signature,received_ack_bits_metadata_signature)

        
    if check_ack_signature and check_ack_metadata_signature:
        #print("Ack correct!")
        received_ack = True
        tx.stop_transmission()
    # elif check_ack_signature and not check_ack_metadata_signature:
    #     print("Ack signature correct but not the message signature. Message signature received:",received_ack_metadata_signature)
    #     print(metadata_signature)
    # elif not check_ack_signature and check_ack_metadata_signature:
    #     print("Message signature correct but ack signature incorrect. Ack signature received:",received_ack_bits_signature)
    # else:
    #     print("Wrong ack")
    #     pass

for packet_index in range(num_packets):
    packet = packets[packet_index]
    # construct header
    counter = counter_to_bits(packet_index, num_bits_counter)
    
    header_symbols = bits_to_pam_symbols(packet[:num_bits_header],M_header)
    payload_symbols = qam_modulate(packet[num_bits_header:],M_payload)
    
    # packet symbols
    packet_symbols = np.concatenate((header_symbols,payload_symbols))

    # 1. transmit packet
    print("Transmitting packet symbols!")
    tx.transmit(packet_symbols)
        
    # time.sleep(3)
    # 2. stop transmitting
    # tx.stop_transmission()
    
    received_ack = False
    
    ack_counter = counter
    ack_bits = np.concatenate((ack_signature, ack_counter))
    while not received_ack:
        # 3. listen for ACK
        rx.num_transmit_symbols = num_ack_symbols
        ack_symbols = rx.receive()  #this will not work if there is nothing to receive (has not been acknowledged)
        if ack_symbols is None:
            continue
        ack_decisions = pam_detect(ack_symbols, M_ack)
        
        # 4. decode ACK
        received_ack_bits = pam_symbols_to_bits(ack_symbols, M_ack)
        
        received_ack_bits_signature = received_ack_bits[:num_bits_signature]
        received_ack_bits_counter = received_ack_bits[num_bits_signature:]
        received_ack_counter = int("".join(map(str, received_ack_bits_counter)), 2)

        check_ack_signature = np.array_equal(ack_signature,received_ack_bits_signature)
        check_ack_counter = np.array_equal(counter,received_ack_bits_counter)

            
        if check_ack_signature and check_ack_counter:
            #print("Ack correct")
            received_ack = True
            tx.stop_transmission()
        # elif check_ack_signature and not check_ack_counter:
        #     print("Ack signature correct but not the ack counter. Counter received:",received_ack_counter)
        #     print(packet_index)
        # elif not check_ack_signature and check_ack_counter:
        #     print("Ack counter correct but ack signature incorrect. Signature received:",received_ack_bits_signature)
        # else:
        #     print("Wrong ack")
        #     pass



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