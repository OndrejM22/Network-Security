form = open("expense-form.txt", "rb").read()
packets = {}

for packet in open("packets.txt"):
    ta, pn, data = packet.strip().split("|")
    if not data:
        continue
    raw = bytes.fromhex(data)
    key = (ta, pn)

    if key in packets:
        c1 = packets[key]
        xored = bytes(a ^ b for a, b in zip(c1[48:], raw[48:]))
        res = bytes(a ^ b for a, b in zip(xored, form))
        if b"netsec{" in res:
            print(res.decode(errors="ignore"))
    else:
        packets[key] = raw