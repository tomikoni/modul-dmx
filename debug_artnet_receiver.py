# Art-Net Receiver for Debugging
# Author: Tomasz Gąsiorowski (agtom sp. z o.o.)

import socket
import struct

def artnet_receiver():
    UDP_IP = "0.0.0.0"
    UDP_PORT = 6454

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((UDP_IP, UDP_PORT))

    print(f"Listening for Art-Net on {UDP_IP}:{UDP_PORT}...")
    print("Press Ctrl+C to stop.")

    try:
        while True:
            data, addr = sock.recvfrom(1024)
            
            # Basic Header Validation (Art-Net header is 18 bytes + data)
            if len(data) < 18:
                continue

            header = data[0:8]
            if header != b'Art-Net\x00':
                continue

            # Unpack OpCode (bytes 8-9, Little Endian)
            opcode = struct.unpack('<H', data[8:10])[0]
            
            # OpOutput / OpDmx is 0x5000
            if opcode != 0x5000:
                print(f"Received Non-DMX Packet: OpCode 0x{opcode:04X} from {addr}")
                continue

            # Parse ArtDmx fields
            proto_ver = struct.unpack('>H', data[10:12])[0] # Big Endian 14
            sequence = data[12]
            physical = data[13]
            sub_uni = data[14]
            net = data[15]
            universe = (net << 8) | sub_uni
            length = struct.unpack('>H', data[16:18])[0]
            
            dmx_data = data[18:]
            
            print("-" * 40)
            print(f"Source: {addr}")
            print(f"Sequence: {sequence}")
            print(f"Universe: {universe}")
            print(f"Data Length: {length}")
            
            # Print first 16 channels as visual bar
            preview = ""
            for i in range(min(16, len(dmx_data))):
                val = dmx_data[i]
                preview += f"{val:03} "
            print(f"Ch 1-16: {preview}")

    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        sock.close()

if __name__ == "__main__":
    artnet_receiver()
