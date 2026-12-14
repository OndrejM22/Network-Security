chunks = {}

with open("notifications.txt", "r") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        raw = bytes.fromhex(line)
        seq = int.from_bytes(raw[:2], byteorder="little")
        text = raw[2:].decode("utf-8", errors="replace")
        chunks[seq] = text

full_log = "".join(chunks[seq] for seq in sorted(chunks))
print(full_log)