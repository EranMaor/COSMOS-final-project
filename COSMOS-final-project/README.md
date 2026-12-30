# File Transfer Between Two Software-Defined Radios

Our final project for Cluster 8 at UCLA COSMOS (summer 2026). It sends a text
file wirelessly between two ADALM-Pluto radios. The receiver confirms each
packet, and the decoded text appears on screen as it arrives.

## How it works
1. Split the file into numbered packets.
2. Encode each packet with LDPC error correction (20 blocks per packet).
3. Send a metadata packet with the file size and number of packets.
4. Send each packet: a 2-PAM header (12-bit signature and 12-bit counter),
   then a 16-QAM payload.
5. The receiver checks the header, decodes the text, and replies with an ACK.
6. The sender repeats a packet until its ACK arrives, then sends the next one.

Data and ACKs use separate frequency channels.

## Running it
Needs two ADALM-Pluto radios and, ideally, two computers.

    pip install numpy scipy matplotlib pillow pyadi-iio pyldpc ldpc

From this folder, start the receiver first, then the sender:

    python final_project/main_destination2.py
    python final_project/main_sender2.py

Change the `usb:` address in each file to match your radio.
