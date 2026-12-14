import struct
import zlib

counter = bytes.fromhex("4e03")
challenge = bytes.fromhex("32551b06")
status_c = bytes.fromhex("995ce5b5756b9f12b643ba")

status_body = b"\x00" + counter + challenge
crc = zlib.crc32(status_body) & 0xFFFFFFFF
status_p = status_body + struct.pack("<I", crc)

key = bytes(c ^ p for c, p in zip(status_c, status_p))
print(f"KEY: {key.hex()}")

# Commands for double-check
commands = [
    ("4e03", "32551b06", "985ce5b5756b9fa6bd341c"),
    ("4f03", "118e7a8e", "9b43e596ae0a17809c8273"),
    ("5003", "c9bfb054", "9842e54e9fc0cd674f6c18"),
    ("5103", "e2b0c67c", "9b41e56590b6e5dc3eaf9f"),
    ("5203", "9d94e4c4", "9840e51ab4945d8cd40b0b"),
]

for cnt_hex, chal_hex, cmd_hex in commands:
    cmd_cipher = bytes.fromhex(cmd_hex)
    cmd_plain = bytes(c ^ k for c, k in zip(cmd_cipher, key))
    
    opcode = cmd_plain[0]
    cnt_val = struct.unpack("<H", cmd_plain[1:3])[0]
    chal_dec = cmd_plain[3:7].hex()
    crc_ok = (zlib.crc32(cmd_plain[:7]) & 0xFFFFFFFF) == struct.unpack("<I", cmd_plain[7:])[0]
    
    print(f"Counter={cnt_val} (0x{cnt_hex}) | Opcode=0x{opcode:02x} | Challenge={chal_dec} | CRC OK={crc_ok}")