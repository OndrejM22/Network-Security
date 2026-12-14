syns = {}
for line in open("syns.txt"):
    stream, t, tsval, ttl, win, mss, wscale = line.strip().split("|")
    syns[stream] = (float(t), int(tsval) if tsval else None, (ttl, win, mss, wscale))

traces = {}
admin_stream = None

for line in open("http.txt"):
    stream, uri, headers = line.strip().split("|", 2)
    if "/admin/login" in uri:
        admin_stream = stream
    for h in headers.split(","):
        if "X-Trace:" in h:
            n, val = h.split("X-Trace:")[1].replace("\\r\\n", "").strip().split("-")
            traces[stream] = (int(n), val)

t0, ts0, admin_sig = syns[admin_stream]

rates = [
    round((ts - ts0) / (t - t0))
    for s, (t, ts, sig) in syns.items()
    if s != admin_stream and sig == admin_sig and ts is not None and abs(t - t0) > 1
]
hz = max(set(rates), key=rates.count)

pieces = set()
for s, (t, ts, sig) in syns.items():
    if sig != admin_sig or s not in traces or ts is None:
        continue
    if abs((ts - ts0) - hz * (t - t0)) < 5000:
        pieces.add(traces[s])

print(f"Detected Hz: {hz}")
print(f"Pieces ({len(pieces)}): {sorted(pieces)}")
print(f"netsec{{{''.join(val for n, val in sorted(pieces))}}}")