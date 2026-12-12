# StartSlot – Warteschlangenmodell v3 (21.11.2026)
# Änderung zu v2: Umsteiger kommen nur aus den Zügen 09:10 und 09:40 (nur dort lohnt sich ein Fenster),
# und Fenster nach 10:00 gibt es nur 10:15–11:00, passend zu den Zügen 10:10 und 10:40 (135 pro Viertelstunde).
# Fairness als "Fensterbilanz": Gäste ohne Fenster warten nicht länger als heute, wenn die Fensterhalter
# im Schnitt mindestens so viel später anreisen, wie das Fenster die anderen kostet.
import json, sys

CAP_H = 1800
C5 = CAP_H / 12
PEAK = {490: 975, 520: 975, 550: 975, 580: 975}          # 08:10 08:40 09:10 09:40
LATER = [610, 640, 670, 700, 730]                       # 10:10 ... 12:10
SEATS, LATER_BASE = 720, 300                            # A3: spätere Züge heute mit 300 Gästen
OTHER_PEAK_H, OTHER_LATE_H = 800, 400                   # A2
START, END = 480, 13 * 60 + 30
SKI_WINDOWS = 200                                       # A9
WIN_AFTER10 = 4 * 135                                   # 10:15, 10:30, 10:45, 11:00 à 30 % von 450

SCEN = {
    "S0": {"leave": {}, "join": {}},
    # Ziel: je 270 aus 09:10 und 09:40, je einen Zug (60 min) später
    "S1": {"leave": {550: 270, 580: 270}, "join": {610: 270, 640: 270}},
    # Stress: die Hälfte der Fenster geht an Gäste, die ohnehin spät kommen (A10)
    "S2": {"leave": {550: 135, 580: 135}, "join": {610: 135, 640: 135}},
}

def hhmm(m): return f"{m // 60:02d}:{m % 60:02d}"

def run(sc):
    leave, join = sc["leave"], sc["join"]
    assert abs(sum(leave.values()) - sum(join.values())) < 1e-9
    assert all(join.get(t, 0) <= SEATS - LATER_BASE for t in LATER), "not enough seats (A3)"
    arr = {t: (OTHER_PEAK_H if t < 600 else OTHER_LATE_H if t < 780 else 0) / 12 for t in range(START, END, 5)}
    for t, l in PEAK.items(): arr[t] += l - leave.get(t, 0)
    for t in LATER: arr[t] += LATER_BASE + join.get(t, 0)
    q, rows = 0.0, []
    for t in sorted(arr):
        q = max(0.0, q + arr[t] - C5)
        rows.append((t, q, q / C5 * 5))
    guests = sum(arr.values())
    ph = sum(r[1] for r in rows) * 5 / 60
    qmax = max(rows, key=lambda r: r[1])
    clear = next(t for t, qq, _ in rows if t > qmax[0] and qq == 0)
    shifted = sum(leave.values())
    delay_min = sum(n * t for t, n in join.items()) - sum(n * t for t, n in leave.items())
    standing = sum(max(0, l - leave.get(t, 0) - SEATS) for t, l in PEAK.items())
    return dict(guests=guests, ph=ph, avg=ph * 60 / guests, qmax=qmax[1], t_qmax=hhmm(qmax[0]), wmax=qmax[2],
                clear=hhmm(clear), shifted=shifted, delay_h=delay_min / 60, standing=standing,
                waits=[round(w, 1) for _, _, w in rows], labels=[hhmm(t) for t, _, _ in rows])

R = {k: run(v) for k, v in SCEN.items()}
ph0, n = R["S0"]["ph"], R["S0"]["guests"]
avg0 = ph0 * 60 / n
W = SKI_WINDOWS + WIN_AFTER10
for k, r in R.items():
    nw = r["ph"] * 60 / (n - W)
    print(f"{k}: shifted={r['shifted']} PH={r['ph']:.0f} ({(r['ph']/ph0-1)*100:+.1f}%) avg={r['avg']:.1f} "
          f"qmax={r['qmax']:.0f}@{r['t_qmax']} wmax={r['wmax']:.0f} clear={r['clear']} standing={r['standing']:.0f} "
          f"sum_delay_h={r['delay_h']:.0f} identity_ok={abs((ph0 - r['ph']) - r['delay_h']) < 0.5} "
          f"no_window_avg={nw:.1f} (today {avg0:.1f})")
breakeven = W * avg0 / WIN_AFTER10
print(f"windows={W} (ski {SKI_WINDOWS} + after 10:00 {WIN_AFTER10}); break-even average later arrival per window holder after 10:00 = {breakeven:.1f} min")
print("sensitivity: avg later arrival of window holders after 10:00 -> no-window avg wait")
for x in [0, 30, 45, breakeven, 60, 90]:
    print(f"  {x:5.1f} min -> {(ph0 - WIN_AFTER10 * x / 60) * 60 / (n - W):.1f} min")
# Pilot: 100 ski-school windows + 270 after 10:00 (half the cap) -> same ratio, same break-even
print(f"pilot break-even = {(100 + 270) * avg0 / 270:.1f} min")
if len(sys.argv) > 1:
    json.dump({"labels": R["S0"]["labels"], "s0": R["S0"]["waits"], "s1": R["S1"]["waits"], "s2": R["S2"]["waits"]},
              open(sys.argv[1], "w"))
