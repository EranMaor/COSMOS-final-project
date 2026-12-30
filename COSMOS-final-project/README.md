# File Transfer Between Two Software-Defined Radios

Our final project for Cluster 8 at UCLA COSMOS (summer 2026). It sends a text
file wirelessly between two ADALM-Pluto radios. The receiver confirms each
packet, and the decoded text appears on screen as it arrives.

At our showcase, it sent the opening of *The Odyssey* (about 98 KB) at roughly
0.6 KB/s.

## How it works
1. Split the file into numbered packets.
2. Encode each packet with LDPC error correction (20 blocks per packet).
3. Send a metadata packet with the file size and number of packets.
4. Send each packet: a 2-PAM header (12-bit signature and 12-bit counter),
   then a 16-QAM payload.
5. The receiver checks the header, decodes the text, and replies with an ACK.
6. The sender repeats a packet until its ACK arrives, then sends the next one.

Data and ACKs use separate frequency channels.

## Files
| File | Purpose |
|---|---|
| `main_sender2.py` | Sender: packets, transmission, waiting for ACKs |
| `main_destination2.py` | Receiver: decoding, ACKs, live text window |
| `packetizing.py` | Splits the file and adds headers |
| `metadata.py`, `bitutils.py` | First packet with file size and packet count |
| `ldpc_shell.py` | LDPC encoding and decoding |
| `digicomm.py` | Signal processing; includes our `qam_modulate` and `qam_detect` |
| `bits_and_pam.py`, `detection.py`, `bytes_and_bits.py` | Bit and symbol conversion |
| `compression.py` | LZMA compression (not used in the final demo) |
| `cosmos.py`, `helpers.py` | Radio transmit and receive |

## Running it
Needs two ADALM-Pluto radios and, ideally, two computers.

    pip install numpy scipy matplotlib pillow pyadi-iio pyldpc ldpc

From this folder, start the receiver first, then the sender:

    python final_project/main_destination2.py
    python final_project/main_sender2.py

Change the `usb:` address in each file to match your radio.

## Limitations
- An ACK confirms the packet's header, not its contents, so some text errors
  can get through.
- Works with text files only.

## Who did what
- **Eran Maor:** 16-QAM sending and receiving code; focused on the sender
- **Kiana Avestimehr:** focused on the receiver
- **Anshul Dandekar:** metadata packet; suggested using LDPC with ACKs

## Credits
`cosmos.py`, `digicomm.py` and `helpers.py` are based on starter code from
COSMOS staff (Dominic Olson). Thanks to Professor Ian Roberts, Professor Lara
Dolecek, Lev Tauz, Dominic Olson and Minkyoung Choi.

Test text: *The Odyssey*, English translation.

AI tools: [fill in, or "none"]
