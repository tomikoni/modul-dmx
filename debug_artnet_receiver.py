# Art-Net Receiver for Debugging
# Author: Tomasz Gąsiorowski (agtom sp. z o.o.)

import socket
import struct
import time
import sys
import os

# ANSI Colors
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
WHITE = "\033[97m"

def get_bar(value):
    """Returns a block character representing the value (0-255)."""
    blocks = [" ", " ", "▂", "▃", "▄", "▅", "▆", "▇", "█"]
    index = int((value / 255) * 8)
    return blocks[index]

def artnet_receiver():
    # Listen on all interfaces
    UDP_IP = "0.0.0.0"
    UDP_PORT = 6454

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.bind((UDP_IP, UDP_PORT))
    except OSError as e:
        print(f"{RED}Error binding to port {UDP_PORT}: {e}{RESET}")
        return

    print(f"{BOLD}{GREEN}=== Art-Net Receiver Running ==={RESET}")
    print(f"Listening on {WHITE}{UDP_IP}:{UDP_PORT}{RESET}")
    print(f"Author: {CYAN}Tomasz Gąsiorowski (agtom sp. z o.o.){RESET}")
    print("Press Ctrl+C to stop.\n")

    last_time = time.time()
    packet_count = 0
    fps = 0

    try:
        while True:
            data, addr = sock.recvfrom(1024)
            current_time = time.time()
            packet_count += 1
            
            # Calculate FPS every second
            if current_time - last_time >= 1.0:
                fps = packet_count / (current_time - last_time)
                packet_count = 0
                last_time = current_time

            # Basic Header Validation
            if len(data) < 18:
                continue

            header = data[0:8]
            if header != b'Art-Net\x00':
                continue

            opcode = struct.unpack('<H', data[8:10])[0]
            
            if opcode != 0x5000:
                # print(f"Received OpCode 0x{opcode:04X} from {addr}")
                continue

            # Parse ArtDmx fields
            sequence = data[12]
            sub_uni = data[14]
            net = data[15]
            universe = (net << 8) | sub_uni
            length = struct.unpack('>H', data[16:18])[0]
            
            dmx_data = data[18:]
            
            # Move cursor up to overwrite previous frame (simulated dashboard)
            # For simplicity in scrolling terminals, we'll just print blocks
            
            print(f"{YELLOW}FPS: {fps:.1f}{RESET} | {CYAN}Uni: {universe}{RESET} | {WHITE}Seq: {sequence}{RESET} | {GREEN}Src: {addr[0]}{RESET}")
            
            # Visual Bar Graph for first 16 channels
            # Line 1: Numbers
            header_line = "Ch: "
            for i in range(16):
                header_line += f"{i+1:02} "
            print(header_line)
            
            # Line 2: Bars
            bar_line = "Lv: "
            for i in range(min(16, len(dmx_data))):
                val = dmx_data[i]
                bar = get_bar(val)
                # Colorize bar based on intensity
                color = GREEN if val < 128 else (YELLOW if val < 200 else RED)
                bar_line += f"{color}{bar}{bar} {RESET}"
            print(bar_line)
            
            # Line 3: Values
            val_line = "Va: "
            for i in range(min(16, len(dmx_data))):
                val = dmx_data[i]
                val_line += f"{val:02X} "
            print(val_line)
            print(f"{BOLD}{'-'*48}{RESET}")

    except KeyboardInterrupt:
        print(f"\n{RED}Stopped.{RESET}")
    finally:
        sock.close()

if __name__ == "__main__":
    # Enable ANSI support in Windows console
    if os.name == 'nt':
        os.system('color')
    artnet_receiver()
