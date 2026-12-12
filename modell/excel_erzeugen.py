# StartSlot – Warteschlangenmodell v3 (21.11.2026)
# Neu gegenüber v2: Umsteiger je Zug (nur 09:10 und 09:40, je einen Zug später), Fenster nach 10:00 nur 10:15–11:00,
# Fensterbilanz (wie viel später Fensterhalter anreisen müssen) und Sensitivität. Gleiche Rechenlogik wie warteschlange.py.
import os, sys
from datetime import time
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, Reference
from openpyxl.chart.series import SeriesLabel
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl

OUT = sys.argv[1]
assert not os.path.exists(OUT), "Zieldatei existiert schon"

F = "Arial"
BLUE = Font(name=F, color="0000FF")
BLACK = Font(name=F, color="000000")
GREEN = Font(name=F, color="008000")
BOLD = Font(name=F, bold=True)
TITLE = Font(name=F, bold=True, size=14)
NOTE = Font(name=F, italic=True, color="555555", size=9)
YELLOW = PatternFill("solid", start_color="FFFF00")
HEAD = PatternFill("solid", start_color="D9E4E0")

wb = Workbook()
inp = wb.active
inp.title = "Inputs"


def put(ws, ref, value, font=BLACK, fmt=None, fill=None, bold=False):
    c = ws[ref]
    c.value = value
    c.font = Font(name=F, color=font.color, bold=bold or font.bold, italic=font.italic, size=font.size)
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    return c


def heads(ws, row, cols, labels):
    for col, h in zip(cols, labels):
        put(ws, f"{col}{row}", h, BOLD, fill=HEAD)


# ---------------- Inputs ----------------
put(inp, "A1", "StartSlot – queue model at the Steinbach valley station (peak Saturday), version 3", TITLE)
put(inp, "A2", "Blue = input you can change · yellow fill = key assumption to verify · black = formula · green = link to another sheet. Model and Results update automatically.", NOTE)
heads(inp, 4, "ABCD", ["Parameter", "Value", "Unit", "Source / status"])
rows = [
    (5, "Gondola capacity", 1800, "guests per hour", "Board feedback on the idea pitch (19 Nov 2026)", "#,##0", False),
    (6, "Peak window start", time(8, 0), "time", "Company sheet Thursday_Group_03, section 5.5", "hh:mm", False),
    (7, "Peak window end", time(10, 0), "time", "Company sheet, section 5.5", "hh:mm", False),
    (8, "Arrivals in peak window", 5500, "guests", "Company sheet, section 5.5", "#,##0", False),
    (9, "Of which on peak trains", 3900, "guests", "Company sheet, section 5.5", "#,##0", False),
    (10, "Number of peak trains", 4, "trains", "Company sheet, section 5.5", "0", False),
    (11, "Seats per train", 720, "seats", "Company sheet, section 5.5", "#,##0", False),
    (14, "Other arrivals after peak window", 400, "guests per hour", "ASSUMPTION A2 (car, bus, hotel guests) – to verify", "#,##0", True),
    (15, "Other arrivals continue until", time(13, 0), "time", "ASSUMPTION A2", "hh:mm", True),
    (16, "Load of later trains today", 300, "guests per train", "ASSUMPTION A3, THE LARGEST ONE: replace with Aaretal counter data (backtest H2). If later trains are full, there is no seat to move to", "#,##0", True),
    (17, "Queue at peak window start", 0, "guests", "ASSUMPTION A4 (optimistic: nobody waiting at 08:00)", "#,##0", True),
]
for r, label, val, unit, src, fmt, key in rows:
    put(inp, f"A{r}", label)
    put(inp, f"B{r}", val, BLUE, fmt, YELLOW if key else None)
    put(inp, f"C{r}", unit)
    put(inp, f"D{r}", src, NOTE if not key else Font(name=F, color="000000"))
put(inp, "A12", "Load per peak train"); put(inp, "B12", "=B9/B10", BLACK, "#,##0"); put(inp, "C12", "guests per train")
put(inp, "D12", "Formula. ASSUMPTION A1: equal split over the four trains – check with counter data")
put(inp, "A13", "Other arrivals in peak window"); put(inp, "B13", "=B8-B9", BLACK, "#,##0"); put(inp, "C13", "guests")
put(inp, "D13", "Formula. ASSUMPTION A2: spread evenly over the peak window")

# Peak trains: who leaves which train (per scenario)
put(inp, "A19", "Peak trains – how many guests leave each train in each scenario (ASSUMPTION A11: only the 09:10 and 09:40 trains, where a window after 10:00 is worth it)", BOLD)
heads(inp, 20, "ABCDEFG", ["Peak train", "Arrival", "Minutes after midnight", "Load today", "Leave S0", "Leave S1", "Leave S2"])
peak_leave = {0: (0, 0, 0), 1: (0, 0, 0), 2: (0, 270, 135), 3: (0, 270, 135)}
for i, hh in enumerate([(8, 10), (8, 40), (9, 10), (9, 40)]):
    r = 21 + i
    put(inp, f"A{r}", f"Peak train {i+1}")
    put(inp, f"B{r}", time(*hh), BLUE, "hh:mm", YELLOW)
    put(inp, f"C{r}", f"=ROUND(B{r}*1440,0)", BLACK, "0")
    put(inp, f"D{r}", "=$B$12", BLACK, "#,##0")
    for col, v in zip("EFG", peak_leave[i]):
        put(inp, f"{col}{r}", v, BLUE, "#,##0", YELLOW if v else None)

# Later trains: who joins which train
heads(inp, 26, "ABCDEFG", ["Later train", "Arrival", "Minutes after midnight", "Spare seats today", "Join S0", "Join S1", "Join S2"])
later_join = {0: (0, 270, 135), 1: (0, 270, 135), 2: (0, 0, 0), 3: (0, 0, 0), 4: (0, 0, 0)}
for i, hh in enumerate([(10, 10), (10, 40), (11, 10), (11, 40), (12, 10)]):
    r = 27 + i
    put(inp, f"A{r}", f"Later train {i+1}")
    put(inp, f"B{r}", time(*hh), BLUE, "hh:mm", YELLOW)
    put(inp, f"C{r}", f"=ROUND(B{r}*1440,0)", BLACK, "0")
    put(inp, f"D{r}", "=MAX(0,$B$11-$B$16)", BLACK, "#,##0")
    for col, v in zip("EFG", later_join[i]):
        put(inp, f"{col}{r}", v, BLUE, "#,##0", YELLOW if v else None)
put(inp, "A32", "S1: 270 guests of the 09:10 train take the 10:10 train, 270 of the 09:40 train take the 10:40 train – one train (60 minutes) later each. S2: only half as many move; the other half of the windows goes to guests who come late anyway (A10).", NOTE)

heads(inp, 34, "ABCD", ["Scenario", "Guests shifted", "Check", "Meaning"])
scen = [
    (35, "S0 – same trains as today", "E", "Windows without any shift in arrivals: they only move where people wait."),
    (36, "S1 – target: the 09:10 and 09:40 trains seated", "F", "Just enough guests leave the 09:10 and 09:40 trains for everyone on them to sit (975 − 720 = 255; 270 fill two window quarter-hours)."),
    (37, "S2 – stress: half the windows to late-comers", "G", "Only 270 guests move; the other window holders would have come after 10:00 anyway (A10)."),
]
for r, name, col, meaning in scen:
    put(inp, f"A{r}", name)
    put(inp, f"B{r}", f"=SUM({col}21:{col}24)", BLACK, "#,##0")
    put(inp, f"C{r}", f'=IF(AND(SUM({col}21:{col}24)=SUM({col}27:{col}31),SUMPRODUCT(({col}27:{col}31>$D$27:$D$31)*1)=0),"OK","Check leavers, joiners and spare seats")', BLACK)
    put(inp, f"D{r}", meaning)

put(inp, "A39", "Window rules (Steinbach decides, Aaretal plans within them)", BOLD)
heads(inp, 40, "ABCD", ["Parameter", "Value", "Unit", "Source / status"])
wr = [
    (41, "Ski-school windows before 10:00", 200, "windows", "ASSUMPTION A9: families with children in ski school; the only windows before 10:00", "#,##0"),
    (42, "Share of gondola capacity for windows after 10:00", 0.3, "of capacity", "DESIGN RULE proposed to Steinbach (cap per quarter-hour)", "0%"),
    (43, "First window after 10:00", time(10, 15), "time", "DESIGN RULE: right after the 10:10 train", "hh:mm"),
    (44, "Last window after 10:00", time(11, 0), "time", "DESIGN RULE: two quarter-hours after the 10:40 train", "hh:mm"),
]
for r, label, val, unit, src, fmt in wr:
    put(inp, f"A{r}", label)
    put(inp, f"B{r}", val, BLUE, fmt, YELLOW)
    put(inp, f"C{r}", unit)
    put(inp, f"D{r}", src, Font(name=F, color="000000"))
put(inp, "A45", "Windows after 10:00"); put(inp, "B45", "=B42*B5/4*(ROUND((B44-B43)*96,0)+1)", BLACK, "#,##0"); put(inp, "C45", "windows")
put(inp, "D45", "Formula: share × capacity per quarter-hour × number of window quarter-hours (10:15, 10:30, 10:45, 11:00)")
put(inp, "A46", "Windows per peak Saturday"); put(inp, "B46", "=B41+B45", BLACK, "#,##0"); put(inp, "C46", "windows")
put(inp, "D46", "Formula")

inp.column_dimensions["A"].width = 44
inp.column_dimensions["B"].width = 14
inp.column_dimensions["C"].width = 22
inp.column_dimensions["D"].width = 26
for col in "EFG":
    inp.column_dimensions[col].width = 12

# ---------------- Model ----------------
m = wb.create_sheet("Model")
put(m, "A1", "Queue at the gondola in 5-minute steps (first come, first served)", TITLE)
put(m, "A2", "Wait = queue ÷ gondola capacity per 5 minutes: roughly how long a guest arriving in that step waits.", NOTE)
heads(m, 3, "ABC", ["Minutes", "Time", "Other arrivals"])
blocks = [("S0 – same trains as today", "D", "E"), ("S1 – target", "H", "F"), ("S2 – stress", "L", "G")]
for name, start, sc in blocks:
    s = ci(start)
    put(m, f"{gl(s)}2", name, BOLD)
    for k, h in enumerate(["Train arrivals", "All arrivals", "Queue", "Wait (min)"]):
        put(m, f"{gl(s+k)}3", h, BOLD, fill=HEAD)
FIRST, N = 4, 66
LAST = FIRST + N - 1
CAP5 = "(Inputs!$B$5/12)"
for i in range(N):
    r = FIRST + i
    put(m, f"A{r}", "=ROUND(Inputs!$B$6*1440,0)" if i == 0 else f"=A{r-1}+5", BLACK, "0")
    put(m, f"B{r}", f"=A{r}/1440", BLACK, "hh:mm")
    put(m, f"C{r}", (f"=IF(A{r}<ROUND(Inputs!$B$7*1440,0),Inputs!$B$13/((Inputs!$B$7-Inputs!$B$6)*1440/5),"
                     f"IF(A{r}<ROUND(Inputs!$B$15*1440,0),Inputs!$B$14/12,0))"), GREEN, "0.0")
    for name, start, sc in blocks:
        s = ci(start)
        tr, al, q, w = gl(s), gl(s+1), gl(s+2), gl(s+3)
        put(m, f"{tr}{r}", (f"=SUMPRODUCT((Inputs!$C$21:$C$24=$A{r})*(Inputs!$D$21:$D$24-Inputs!${sc}$21:${sc}$24))"
                            f"+SUMPRODUCT((Inputs!$C$27:$C$31=$A{r})*(Inputs!$B$16+Inputs!${sc}$27:${sc}$31))"), GREEN, "#,##0")
        put(m, f"{al}{r}", f"=$C{r}+{tr}{r}", BLACK, "#,##0")
        prev = "Inputs!$B$17" if i == 0 else f"{q}{r-1}"
        put(m, f"{q}{r}", f"=MAX(0,{prev}+{al}{r}-{CAP5})", BLACK, "#,##0")
        put(m, f"{w}{r}", f"={q}{r}/{CAP5}*5", BLACK, "0")
m.column_dimensions["A"].width = 9
m.column_dimensions["B"].width = 8
m.column_dimensions["C"].width = 13
for k in range(4, 16):
    m.column_dimensions[gl(k)].width = 12
m.freeze_panes = "C4"

# ---------------- Results ----------------
res = wb.create_sheet("Results", 0)
put(res, "A1", "StartSlot – what changes at the gondola? (peak Saturday, model v3)", TITLE)
put(res, "A2", "Version 3, 21 Nov 2026. Shifted guests come only from the 09:10 and 09:40 trains; windows after 10:00 only 10:15–11:00. Yellow inputs on the Inputs sheet are assumptions.", NOTE)
heads(res, 4, "ABCD", ["Metric", "S0 – same trains as today", "S1 – target", "S2 – stress"])
cols = {"B": ("D", "E", "F", "G", "E", 35), "C": ("H", "I", "J", "K", "F", 36), "D": ("L", "M", "N", "O", "G", 37)}
L = LAST
metrics = [
    (5, "Guests shifted to a later train", lambda c: f"=Inputs!B{cols[c][5]}", "#,##0"),
    (6, "Total later arrival of shifted guests (hours)", lambda c: f"=(SUMPRODUCT(Inputs!$C$27:$C$31,Inputs!{cols[c][4]}$27:{cols[c][4]}$31)-SUMPRODUCT(Inputs!$C$21:$C$24,Inputs!{cols[c][4]}$21:{cols[c][4]}$24))/60", "#,##0"),
    (7, "Standing passengers on the four peak trains", lambda c: f"=SUMPRODUCT(((Inputs!$D$21:$D$24-Inputs!{cols[c][4]}$21:{cols[c][4]}$24)>Inputs!$B$11)*(Inputs!$D$21:$D$24-Inputs!{cols[c][4]}$21:{cols[c][4]}$24-Inputs!$B$11))", "#,##0"),
    (8, "Longest queue (guests)", lambda c: f"=MAX(Model!{cols[c][2]}$4:{cols[c][2]}${L})", "#,##0"),
    (9, "… reached at", lambda c: f"=INDEX(Model!$B$4:$B${L},MATCH({c}8,Model!{cols[c][2]}$4:{cols[c][2]}${L},0))", "hh:mm"),
    (10, "Longest wait if all guests share one queue (minutes)", lambda c: f"=MAX(Model!{cols[c][3]}$4:{cols[c][3]}${L})", "0"),
    (11, "Guests arriving 08:00–13:30", lambda c: f"=SUM(Model!{cols[c][1]}$4:{cols[c][1]}${L})", "#,##0"),
    (12, "Time spent in the queue, all guests (person-hours)", lambda c: f"=SUM(Model!{cols[c][2]}$4:{cols[c][2]}${L})*5/60", "#,##0"),
    (13, "Change in queue time vs S0", lambda c: f"=IF($B12=0,0,{c}12/$B12-1)", "0%;-0%;-"),
    (14, "Queue time saved vs S0 (hours)", lambda c: f"=$B12-{c}12", "#,##0"),
    (15, "Average wait per guest, one queue for all (minutes)", lambda c: f"={c}12*60/{c}11", "0.0"),
    (16, "Queue finally cleared at", lambda c: (f'=IF(INDEX(Model!{cols[c][2]}$4:{cols[c][2]}${L},{N})>0,"after model end",'
                                                 f'(SUMPRODUCT(MAX((Model!{cols[c][2]}$4:{cols[c][2]}${L}>0)*Model!$A$4:$A${L}))+5)/1440)'), "hh:mm"),
]
for r, label, fn, fmt in metrics:
    put(res, f"A{r}", label)
    for c in "BCD":
        put(res, f"{c}{r}", fn(c), GREEN if r == 5 else BLACK, fmt)
put(res, "A17", "Rows 6 and 14 are equal while the gondola runs full: the gondola takes the same guests at the same times in every scenario, so each hour a guest arrives later is one hour less in the queue. Nobody gets up the mountain faster.", NOTE)
res.merge_cells("A17:D17"); res["A17"].alignment = Alignment(wrap_text=True, vertical="top"); res.row_dimensions[17].height = 30

put(res, "A19", "Fairness check: guests without a window (the window lane boards first)", BOLD, fill=HEAD)
for c in "BCD":
    put(res, f"{c}19", None, BOLD, fill=HEAD)
fair = [
    (20, "Windows per peak Saturday (ski school + after 10:00)", lambda c: "=Inputs!$B$46", "#,##0"),
    (21, "Guests without a window", lambda c: f"={c}11-{c}20", "#,##0"),
    (22, "Average wait without a window (minutes)", lambda c: f"={c}12*60/{c}21", "0.0"),
    (23, "Average wait today (S0, no windows, minutes)", lambda c: "=$B$12*60/$B$11", "0.0"),
    (24, "Guests without a window wait no longer than today?", lambda c: f'=IF({c}22<={c}23,"yes","no")', "@"),
    (25, "Average later arrival per window holder after 10:00 (minutes)", lambda c: f"={c}6*60/Inputs!$B$45", "0"),
    (26, "Needed so that guests without a window wait no longer than today (minutes)", lambda c: "=Inputs!$B$46*$B$23/Inputs!$B$45", "0"),
    (27, "Most windows that keep guests without a window at today's average", lambda c: f"=MAX(0,{c}11*(1-{c}12/$B$12))", "#,##0"),
]
for r, label, fn, fmt in fair:
    put(res, f"A{r}", label)
    for c in "BCD":
        put(res, f"{c}{r}", fn(c), BLACK, fmt)
put(res, "A28", "Window balance: a window holder boards first, so the time he would have queued falls on the others. The windows are fair only if the holders after 10:00 arrive on average at least row 26 minutes later than they otherwise would – enough to pay for their own windows and for the ski-school windows, whose holders arrive as today. This is key result KR1.", NOTE)
res.merge_cells("A28:D28"); res["A28"].alignment = Alignment(wrap_text=True, vertical="top"); res.row_dimensions[28].height = 42

put(res, "A30", "Sensitivity: how much later do the window holders after 10:00 arrive?", BOLD, fill=HEAD)
for c in "BCD":
    put(res, f"{c}30", None, BOLD, fill=HEAD)
heads(res, 31, "ABCD", ["Average later arrival per window holder after 10:00 (minutes)", "Time in the queue (person-hours)", "Average wait without a window (minutes)", "No longer than today?"])
for k, x in enumerate([0, 30, 45, 60, 90]):
    r = 32 + k
    put(res, f"A{r}", x, BLUE, "0")
    put(res, f"B{r}", f"=$B$12-Inputs!$B$45*A{r}/60", BLACK, "#,##0")
    put(res, f"C{r}", f"=B{r}*60/($B$11-Inputs!$B$46)", BLACK, "0.0")
    put(res, f"D{r}", f'=IF(C{r}<=$B$23,"yes","no")', BLACK, "@")
put(res, "A37", "0 = window holders come as today (or would have come late anyway); 30 = half a train later (09:40 → 10:10); 60 = one train later (S1). Valid while the gondola runs full until about 12:30.", NOTE)
res.merge_cells("A37:D37"); res["A37"].alignment = Alignment(wrap_text=True, vertical="top"); res.row_dimensions[37].height = 30

res.column_dimensions["A"].width = 58
for c in "BCD":
    res.column_dimensions[c].width = 22

notes = [
    "How to read this",
    "1. S0 is StartSlot without any change in arrivals. The gondola is the bottleneck (1,800 guests per hour), so total waiting stays the same; a window lane only moves the waiting onto guests without a window.",
    "2. StartSlot creates value only if guests arrive later. A guest of the 09:40 train who sleeps an hour longer, takes the 10:40 train with a seat and walks on at 10:45 is up at about the same time as today – without standing and queueing.",
    "3. The early trains (08:10, 08:40) keep their standing passengers: their guests are up before 09:30 today and gain nothing from a window after 10:00.",
    "4. Whether guests really move, and how far, is hypothesis H1 (KR1 = row 26). It is tested in the pilot with a stop rule.",
]
for k, t in enumerate(notes):
    put(res, f"A{39+k}", t, BOLD if k == 0 else Font(name=F))
    if k:
        res.merge_cells(f"A{39+k}:D{39+k}")
        res[f"A{39+k}"].alignment = Alignment(wrap_text=True, vertical="top")
        res.row_dimensions[39 + k].height = 32

ch = LineChart()
ch.title = "Wait at the gondola by arrival time (minutes, one queue)"
ch.y_axis.title = "Minutes"
ch.x_axis.title = "Arrival time at the valley station"
ch.height, ch.width = 9, 22
for name, start, sc in blocks:
    data = Reference(m, min_col=ci(start) + 3, min_row=3, max_row=LAST)
    ch.add_data(data, titles_from_data=True)
ch.set_categories(Reference(m, min_col=2, min_row=4, max_row=LAST))
for sr, (name, *_), color in zip(ch.series, blocks, ("8A1C2B", "2E7D4F", "5E7A72")):
    sr.tx = SeriesLabel(v=name)
    sr.graphicalProperties.line.solidFill = color
    sr.graphicalProperties.line.width = 22000
    sr.smooth = False
ch.x_axis.number_format = "hh:mm"
ch.x_axis.tickLblSkip = 6
ch.legend.position = "b"
ch.x_axis.delete = False
ch.y_axis.delete = False
res.add_chart(ch, "F4")

wb.save(OUT)
print("saved", OUT)
