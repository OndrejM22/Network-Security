import socket
import struct
import zlib

HOST = "0.0.0.0"
PORT = 9101

# Values from analysis:
KEY = bytes.fromhex("9912e6872070997ecadd25")
UNLOCK_OPCODE = 0x01
CMD_HANDLE = "0x002d"
counter = 1000


def create_frame(cnt, challenge):
    payload = struct.pack("<BH", UNLOCK_OPCODE, cnt) + challenge
    crc = zlib.crc32(payload) & 0xFFFFFFFF
    plain = payload + struct.pack("<I", crc)
    return bytes(a ^ b for a, b in zip(plain, KEY))


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(5)
    print(f"Server running on port: {PORT}")

    while True:
        conn, _ = s.accept()
        with conn:
            stream = conn.makefile("rw", encoding="utf-8", newline="\n")
            line = stream.readline().strip()
            if not line:
                continue

            parts = line.split()
            if len(parts) == 3 and parts[0] == "NOTIFY":
                challenge = bytes.fromhex(parts[2])
                counter += 1
                encrypted_frame = create_frame(counter, challenge)
                stream.write(f"WRITE {CMD_HANDLE} {encrypted_frame.hex()}\n")
                stream.flush()
                print("Response:", stream.readline().strip())