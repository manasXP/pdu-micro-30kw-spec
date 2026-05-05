#!/usr/bin/env python3
"""Generate Excalidraw topology diagrams for the 30 kW PDU.

Outputs compressed .md files compatible with the Obsidian Excalidraw plugin.
"""
import json
import random
import time
import textwrap
import os

import lzstring

# --- Helpers ---
_id_counter = 0

def uid():
    global _id_counter
    _id_counter += 1
    return f"elem_{_id_counter:04d}"

def seed():
    return random.randint(100000, 999999999)

# Monospace char width ≈ 0.6 × fontSize in Excalidraw, but rendered wider.
# Use 10px per char at size 16 as a safe baseline.
CHAR_W = 0.62  # multiplier: width_per_char = fontSize * CHAR_W
LINE_H = 1.35  # multiplier: line_height = fontSize * LINE_H

def _text_size(txt, size):
    """Estimate rendered width and height for a text block."""
    lines = txt.split("\n")
    w = max(len(line) for line in lines) * size * CHAR_W + 12
    h = len(lines) * size * LINE_H + 4
    return w, h

def rect(x, y, w, h, fill="transparent", stroke="#1e1e1e", sw=2, rounded=True, group=None):
    return {
        "id": uid(), "type": "rectangle",
        "x": x, "y": y, "width": w, "height": h, "angle": 0,
        "strokeColor": stroke, "backgroundColor": fill,
        "fillStyle": "solid", "strokeWidth": sw, "strokeStyle": "solid",
        "roughness": 0, "opacity": 100,
        "groupIds": [group] if group else [], "frameId": None,
        "roundness": {"type": 3} if rounded else None,
        "seed": seed(), "version": 1, "versionNonce": seed(),
        "isDeleted": False, "boundElements": None,
        "updated": int(time.time() * 1000), "link": None, "locked": False,
    }

def text(x, y, txt, size=16, align="left", color="#1e1e1e", group=None, width=None):
    w, h = _text_size(txt, size)
    if width:
        w = width
    return {
        "id": uid(), "type": "text",
        "x": x, "y": y, "width": w, "height": h, "angle": 0,
        "strokeColor": color, "backgroundColor": "transparent",
        "fillStyle": "solid", "strokeWidth": 1, "strokeStyle": "solid",
        "roughness": 0, "opacity": 100,
        "groupIds": [group] if group else [], "frameId": None,
        "roundness": None,
        "seed": seed(), "version": 1, "versionNonce": seed(),
        "isDeleted": False, "boundElements": None,
        "updated": int(time.time() * 1000), "link": None, "locked": False,
        "text": txt, "fontSize": size,
        "fontFamily": 3,  # monospace
        "textAlign": align, "verticalAlign": "top",
        "containerId": None, "originalText": txt,
        "autoResize": True, "lineHeight": 1.2,
    }

def arrow(x, y, dx, dy, stroke="#1e1e1e", sw=2, head="arrow", group=None):
    return {
        "id": uid(), "type": "arrow",
        "x": x, "y": y, "width": abs(dx), "height": abs(dy), "angle": 0,
        "strokeColor": stroke, "backgroundColor": "transparent",
        "fillStyle": "solid", "strokeWidth": sw, "strokeStyle": "solid",
        "roughness": 0, "opacity": 100,
        "groupIds": [group] if group else [], "frameId": None,
        "roundness": {"type": 2},
        "seed": seed(), "version": 1, "versionNonce": seed(),
        "isDeleted": False, "boundElements": None,
        "updated": int(time.time() * 1000), "link": None, "locked": False,
        "points": [[0, 0], [dx, dy]],
        "startBinding": None, "endBinding": None,
        "lastCommittedPoint": None,
        "startArrowhead": None, "endArrowhead": head,
    }

def line(x, y, points, stroke="#1e1e1e", sw=2, style="solid", group=None):
    return {
        "id": uid(), "type": "line",
        "x": x, "y": y,
        "width": max(abs(p[0]) for p in points) if points else 0,
        "height": max(abs(p[1]) for p in points) if points else 0,
        "angle": 0,
        "strokeColor": stroke, "backgroundColor": "transparent",
        "fillStyle": "solid", "strokeWidth": sw, "strokeStyle": style,
        "roughness": 0, "opacity": 100,
        "groupIds": [group] if group else [], "frameId": None,
        "roundness": {"type": 2},
        "seed": seed(), "version": 1, "versionNonce": seed(),
        "isDeleted": False, "boundElements": None,
        "updated": int(time.time() * 1000), "link": None, "locked": False,
        "points": points,
        "startBinding": None, "endBinding": None,
        "lastCommittedPoint": None,
        "startArrowhead": None, "endArrowhead": None,
    }

def make_doc(elements):
    return {
        "type": "excalidraw",
        "version": 2,
        "source": "https://excalidraw.com",
        "elements": elements,
        "appState": {
            "gridSize": 20,
            "viewBackgroundColor": "#ffffff",
        },
        "files": {},
    }

def write_obsidian_md(doc, path):
    """Write an Excalidraw doc as Obsidian-compatible compressed .md."""
    lz = lzstring.LZString()
    json_str = json.dumps(doc, indent="\t")
    compressed = lz.compressToBase64(json_str)
    wrapped = "\n".join(textwrap.wrap(compressed, 80))

    # Collect text elements for the index section
    text_lines = []
    for el in doc["elements"]:
        if el["type"] == "text":
            text_lines.append(f'{el["text"]} ^{el["id"]}')

    md = f"""---

excalidraw-plugin: parsed
tags: [excalidraw, PDU, topology]

---
==⚠  Switch to EXCALIDRAW VIEW in the MORE OPTIONS menu of this document. ⚠== You can decompress Drawing data with the command palette: 'Decompress current Excalidraw file'. For more info check in plugin settings under 'Saving'


# Excalidraw Data

## Text Elements
{"".join(t + chr(10) for t in text_lines)}
%%
## Drawing
```compressed-json
{wrapped}
```
%%"""
    with open(path, "w") as f:
        f.write(md)
    print(f"  Written: {os.path.basename(path)} ({len(doc['elements'])} elements, {len(compressed)} chars compressed)")


# ============================================================
# DIAGRAM 1: Full System Overview
# ============================================================
def build_system_diagram():
    els = []

    # Colors
    C_AC   = "#d5f5e3"  # green - AC input
    C_EMI  = "#fdebd0"  # orange - EMI filter
    C_PFC  = "#d4e6f1"  # blue - PFC
    C_BUS  = "#fadbd8"  # pink - DC bus
    C_DAB  = "#e8daef"  # purple - DAB
    C_OUT  = "#d5f5e3"  # green - output
    C_CTRL = "#fcf3cf"  # yellow - controller
    W_AC   = "#1e8449"  # green wire
    W_DC   = "#c0392b"  # red wire
    W_OUT  = "#2471a3"  # blue wire
    GREY   = "#616161"

    # --- Title ---
    els.append(text(350, 20, "30 kW PDU — Power Stage Topology", 32, "center", "#1a237e"))
    els.append(text(350, 65, "Vienna PFC  +  3-Phase Interleaved DAB", 20, "center", "#546e7a"))

    # ---- Column positions (generous spacing) ----
    Y0 = 130  # top of main row
    COL = [60, 250, 500, 800, 1050, 1500]
    #      AC   EMI   PFC   BUS   DAB     OUT

    # --- AC Input ---
    bx = COL[0]
    els.append(rect(bx, Y0, 140, 180, C_AC, "#1e8449", 2))
    els.append(text(bx+15, Y0+15, "3-Phase\nAC Input", 20, "left", "#1e8449"))
    els.append(text(bx+15, Y0+75, "260–530 VAC\n45–65 Hz\n≤ 60 A", 16, "left", GREY))

    # Phase arrows to EMI
    for i, ph in enumerate(["A", "B", "C"]):
        yy = Y0 + 40 + i * 50
        els.append(arrow(bx + 140, yy, 60, 0, W_AC, 3))
        els.append(text(bx + 150, yy - 18, ph, 16, "left", W_AC))

    # --- EMI Filter ---
    bx = COL[1]
    els.append(rect(bx, Y0, 180, 180, C_EMI, "#e67e22", 2))
    els.append(text(bx+20, Y0+15, "EMI Filter", 22, "left", "#e67e22"))
    els.append(text(bx+20, Y0+55, "2-Stage LC\nCM + DM chokes\nEN 55032 Class B\nSurge protection", 15, "left", GREY))

    # Arrows EMI → PFC
    for i in range(3):
        yy = Y0 + 40 + i * 50
        els.append(arrow(bx + 180, yy, 70, 0, W_AC, 3))

    # --- Vienna PFC ---
    bx = COL[2]
    BW_PFC = 250
    els.append(rect(bx, Y0 - 20, BW_PFC, 260, C_PFC, "#2471a3", 3))
    els.append(text(bx+15, Y0 - 12, "Vienna Rectifier PFC", 22, "left", "#1a5276"))
    els.append(text(bx+15, Y0 + 22, "MSCSM120VR1M16CTPAG", 14, "left", "#2471a3"))
    els.append(text(bx+15, Y0 + 42, "1200V / 171A SiC module", 14, "left", "#2471a3"))

    # 3 phase legs inside
    for i, ph in enumerate(["A", "B", "C"]):
        lx = bx + 20 + i * 78
        ly = Y0 + 72
        g = f"v_ph_{ph}"
        els.append(rect(lx, ly, 68, 100, "#aed6f1", "#2471a3", 1, group=g))
        els.append(text(lx+8, ly+8, f"Phase {ph}", 14, "left", "#1a5276", group=g))
        els.append(text(lx+8, ly+32, "2 SiC\nMOSFETs\n4 SiC\nDiodes", 11, "left", GREY, group=g))

    # PFC specs below legs
    els.append(text(bx+15, Y0+185, "η > 98.5%  |  PF ≥ 0.99", 14, "left", GREY))
    els.append(text(bx+15, Y0+208, "fs = 140 kHz  |  3-level", 14, "left", GREY))

    # Arrow PFC → DC Bus
    els.append(arrow(bx + BW_PFC, Y0 + 100, 50, 0, W_DC, 4))

    # --- DC Bus ---
    bx = COL[3]
    els.append(rect(bx, Y0 - 20, 140, 260, C_BUS, "#c0392b", 2))
    els.append(text(bx+15, Y0 - 12, "DC Bus", 22, "left", "#c0392b"))

    # Capacitor symbols
    els.append(rect(bx+20, Y0+35, 100, 50, "#f5b7b1", "#c0392b", 1))
    els.append(text(bx+30, Y0+42, "C+\n(bus upper)", 13, "left", "#c0392b"))

    els.append(text(bx+30, Y0+95, "Midpoint", 13, "left", GREY))

    els.append(rect(bx+20, Y0+120, 100, 50, "#f5b7b1", "#c0392b", 1))
    els.append(text(bx+30, Y0+127, "C−\n(bus lower)", 13, "left", "#c0392b"))

    els.append(text(bx+15, Y0+185, "700 – 920 VDC\n±350 – 460 V\nRegulated", 14, "left", GREY))

    # Arrow DC Bus → DAB
    els.append(arrow(bx + 140, Y0 + 100, 60, 0, W_DC, 4))

    # --- DAB DC-DC ---
    bx = COL[4]
    BW_DAB = 380
    els.append(rect(bx, Y0 - 40, BW_DAB, 340, C_DAB, "#7d3c98", 3))
    els.append(text(bx+15, Y0 - 32, "3-Phase Interleaved DAB DC-DC", 22, "left", "#6c3483"))

    # 3 DAB phases with generous vertical spacing
    PHASE_H = 80
    PHASE_GAP = 15
    for i, (ph, off) in enumerate([("A", "0°"), ("B", "120°"), ("C", "240°")]):
        py = Y0 + 15 + i * (PHASE_H + PHASE_GAP)
        g = f"dab_{ph}"

        # Primary H-bridge
        els.append(rect(bx+15, py, 90, PHASE_H, "#d2b4de", "#7d3c98", 1, group=g))
        els.append(text(bx+22, py+8, "Primary\nH-Bridge", 14, "left", "#6c3483", group=g))
        els.append(text(bx+22, py+48, "4× SiC FET", 12, "left", "#7d3c98", group=g))

        # Arrow → Ls
        els.append(arrow(bx+105, py + PHASE_H//2, 15, 0, "#7d3c98", 2, None, group=g))

        # Ls block
        els.append(rect(bx+120, py+15, 50, PHASE_H-30, "#d7bde2", "#7d3c98", 1, group=g))
        els.append(text(bx+125, py+20, "Ls\n47 µH", 13, "left", "#6c3483", group=g))

        # Arrow → Xfmr
        els.append(arrow(bx+170, py + PHASE_H//2, 15, 0, "#7d3c98", 2, None, group=g))

        # Transformer
        els.append(rect(bx+185, py+8, 60, PHASE_H-16, "#bb8fce", "#4a235a", 1, group=g))
        els.append(text(bx+192, py+14, "Xfmr\nn=1.0", 14, "left", "#ffffff", group=g))
        els.append(text(bx+192, py+45, "Cd", 11, "left", "#e8daef", group=g))

        # Arrow → Secondary
        els.append(arrow(bx+245, py + PHASE_H//2, 15, 0, "#2471a3", 2, None, group=g))

        # Secondary H-bridge
        els.append(rect(bx+260, py, 90, PHASE_H, "#aed6f1", "#2471a3", 1, group=g))
        els.append(text(bx+267, py+8, "Secondary\nH-Bridge", 14, "left", "#1a5276", group=g))
        els.append(text(bx+267, py+48, "4× SiC FET", 12, "left", "#2471a3", group=g))

        # Phase label to the right
        els.append(text(bx+355, py+20, f"Ph {ph}\n{off}", 13, "left", "#6c3483", group=g))

    # DAB specs
    els.append(text(bx+15, Y0+267, "24× MSC080SMA120B  (1200V, 80mΩ)", 13, "left", GREY))
    els.append(text(bx+15, Y0+287, "fs = 100 kHz fixed  |  SPS modulation", 13, "left", GREY))

    # Arrow DAB → Output
    els.append(arrow(bx + BW_DAB, Y0 + 100, 60, 0, W_OUT, 4))

    # --- DC Output ---
    bx = COL[5]
    els.append(rect(bx, Y0, 160, 180, C_OUT, "#1e8449", 2))
    els.append(text(bx+15, Y0+15, "DC Output\nto EV Battery", 20, "left", "#1e8449"))
    els.append(text(bx+15, Y0+75, "150 – 1000 VDC\n0 – 100 A\n30 kW\nCC / CV mode", 16, "left", GREY))

    # --- Controller ---
    cx = 350
    cy = Y0 + 310
    CW = 1000
    els.append(rect(cx, cy, CW, 100, C_CTRL, "#f39c12", 2))
    els.append(text(cx+20, cy+10, "dsPIC33CH512MP506 — Dual-Core Controller", 20, "left", "#b7950b"))
    els.append(text(cx+20, cy+42, "Slave core:  PFC dq-frame control  (PG1–PG3, slave ADC)", 15, "left", GREY))
    els.append(text(cx+20, cy+65, "Master core: DAB phase-shift ctrl  (PG4–PG8, master ADC, CAN-FD)", 15, "left", GREY))

    # Dashed lines up to PFC and DAB
    els.append(line(cx+150, cy, [[0, 0], [0, -80]], "#f39c12", 2, "dashed"))
    els.append(line(cx+700, cy, [[0, 0], [0, -80]], "#f39c12", 2, "dashed"))

    # Labels on dashed lines
    els.append(text(cx+160, cy-50, "Vbus cmd", 12, "left", "#f39c12"))
    els.append(text(cx+710, cy-50, "φ cmd", 12, "left", "#f39c12"))

    # --- Efficiency bar ---
    by2 = cy + 130
    els.append(rect(cx, by2, CW, 45, "#eaf2f8", "#2e86c1", 1))
    els.append(text(cx+20, by2+10, "PFC η > 98.5%   ×   DAB η > 98%   =   System η > 96.5%", 17, "left", "#1a5276"))

    # --- CAN stacking note ---
    els.append(rect(cx, by2+65, CW, 40, "#fef9e7", "#b7950b", 1))
    els.append(text(cx+20, by2+75, "5 modules stacked via CAN-FD  →  150 kW total  |  OCPP 1.6  |  ISO 15118", 16, "left", "#7d6608"))

    return els


# ============================================================
# DIAGRAM 2: DAB Single Phase Detail
# ============================================================
def build_dab_detail():
    els = []

    C_MOS_H = "#f5b7b1"   # high-side MOSFET fill
    C_MOS_L = "#aed6f1"   # low-side MOSFET fill
    C_XFMR  = "#d2b4de"
    C_IND   = "#e8daef"
    RED     = "#c0392b"
    BLUE    = "#2471a3"
    PURPLE  = "#6c3483"
    GREY    = "#616161"

    els.append(text(250, 20, "DAB Single Phase — H-Bridge Detail", 28, "center", "#1a237e"))
    els.append(text(250, 60, "Repeated 3× with 120° phase offset (10 kW each, 30 kW total)", 16, "center", "#546e7a"))

    # ---- Primary side ----
    RAIL_Y_TOP = 120
    RAIL_Y_BOT = 520
    PRI_X_L = 60
    PRI_X_R = 340

    # Rails
    els.append(line(PRI_X_L, RAIL_Y_TOP, [[0, 0], [PRI_X_R - PRI_X_L, 0]], RED, 3))
    els.append(text(PRI_X_L, RAIL_Y_TOP - 28, "DC Bus +  (Vbus / 2)", 16, "left", RED))
    els.append(line(PRI_X_L, RAIL_Y_BOT, [[0, 0], [PRI_X_R - PRI_X_L, 0]], BLUE, 3))
    els.append(text(PRI_X_L, RAIL_Y_BOT + 10, "DC Bus −  (−Vbus / 2)", 16, "left", BLUE))

    els.append(text(100, RAIL_Y_TOP + 25, "PRIMARY H-BRIDGE", 18, "left", PURPLE))

    # Left leg: Q1 (high), Q3 (low)
    LEG1_X = 100
    LEG2_X = 260

    # Q1
    q1y = 185
    els.append(rect(LEG1_X, q1y, 80, 55, C_MOS_H, RED, 2))
    els.append(text(LEG1_X+10, q1y+8, "Q1", 20, "left", RED))
    els.append(text(LEG1_X+10, q1y+32, "High-side", 13, "left", GREY))
    els.append(line(LEG1_X+40, RAIL_Y_TOP, [[0, 0], [0, q1y - RAIL_Y_TOP]], RED, 2))

    # Q3
    q3y = 385
    els.append(rect(LEG1_X, q3y, 80, 55, C_MOS_L, BLUE, 2))
    els.append(text(LEG1_X+10, q3y+8, "Q3", 20, "left", BLUE))
    els.append(text(LEG1_X+10, q3y+32, "Low-side", 13, "left", GREY))
    els.append(line(LEG1_X+40, q3y+55, [[0, 0], [0, RAIL_Y_BOT - q3y - 55]], BLUE, 2))

    # Left leg mid-connection
    mid_y = (q1y + 55 + q3y) // 2
    els.append(line(LEG1_X+40, q1y+55, [[0, 0], [0, q3y - q1y - 55]], "#424242", 2))
    els.append(text(LEG1_X - 25, mid_y - 10, "A", 18, "left", PURPLE))

    # Q2
    els.append(rect(LEG2_X, q1y, 80, 55, C_MOS_H, RED, 2))
    els.append(text(LEG2_X+10, q1y+8, "Q2", 20, "left", RED))
    els.append(text(LEG2_X+10, q1y+32, "High-side", 13, "left", GREY))
    els.append(line(LEG2_X+40, RAIL_Y_TOP, [[0, 0], [0, q1y - RAIL_Y_TOP]], RED, 2))

    # Q4
    els.append(rect(LEG2_X, q3y, 80, 55, C_MOS_L, BLUE, 2))
    els.append(text(LEG2_X+10, q3y+8, "Q4", 20, "left", BLUE))
    els.append(text(LEG2_X+10, q3y+32, "Low-side", 13, "left", GREY))
    els.append(line(LEG2_X+40, q3y+55, [[0, 0], [0, RAIL_Y_BOT - q3y - 55]], BLUE, 2))

    # Right leg mid-connection
    els.append(line(LEG2_X+40, q1y+55, [[0, 0], [0, q3y - q1y - 55]], "#424242", 2))
    els.append(text(LEG2_X + 85, mid_y - 10, "B", 18, "left", PURPLE))

    # ---- Series elements (center) ----
    CENTER_Y = mid_y

    # Arrow from A node
    els.append(arrow(LEG1_X + 50, CENTER_Y, 310, 0, PURPLE, 2, None))

    # Series Inductor
    ls_x = 400
    els.append(rect(ls_x, CENTER_Y - 40, 100, 80, C_IND, PURPLE, 2))
    els.append(text(ls_x+15, CENTER_Y - 30, "Ls", 22, "left", PURPLE))
    els.append(text(ls_x+15, CENTER_Y, "47 µH", 18, "left", PURPLE))
    els.append(text(ls_x+15, CENTER_Y+25, "Series ind.", 13, "left", GREY))

    # Arrow Ls → Cd
    els.append(arrow(ls_x + 100, CENTER_Y, 30, 0, PURPLE, 2, None))

    # DC blocking cap
    cd_x = 540
    els.append(rect(cd_x, CENTER_Y - 30, 80, 60, "#fef9e7", "#b7950b", 2))
    els.append(text(cd_x+12, CENTER_Y - 22, "Cd", 20, "left", "#b7950b"))
    els.append(text(cd_x+12, CENTER_Y+5, "1–10 µF\nDC block", 13, "left", GREY))

    # Arrow Cd → Transformer
    els.append(arrow(cd_x + 80, CENTER_Y, 30, 0, PURPLE, 2, None))

    # Transformer
    xfmr_x = 660
    els.append(rect(xfmr_x, CENTER_Y - 55, 120, 110, C_XFMR, "#4a235a", 2))
    els.append(text(xfmr_x+15, CENTER_Y - 45, "Transformer", 18, "left", "#4a235a"))
    els.append(text(xfmr_x+15, CENTER_Y - 18, "n = 1.0", 22, "left", "#4a235a"))
    els.append(text(xfmr_x+15, CENTER_Y + 15, "100 kHz\nSquare-wave", 14, "left", GREY))

    # Arrow Xfmr → Secondary
    els.append(arrow(xfmr_x + 120, CENTER_Y, 40, 0, BLUE, 2, None))

    # ---- Secondary side ----
    SEC_X_L = 840
    SEC_X_R = 1120
    LEG3_X = 880
    LEG4_X = 1040

    # Rails
    els.append(line(SEC_X_L, RAIL_Y_TOP, [[0, 0], [SEC_X_R - SEC_X_L, 0]], RED, 3))
    els.append(text(SEC_X_L, RAIL_Y_TOP - 28, "DC Output +  (Vout)", 16, "left", RED))
    els.append(line(SEC_X_L, RAIL_Y_BOT, [[0, 0], [SEC_X_R - SEC_X_L, 0]], BLUE, 3))
    els.append(text(SEC_X_L, RAIL_Y_BOT + 10, "DC Output −  (GND)", 16, "left", BLUE))

    els.append(text(880, RAIL_Y_TOP + 25, "SECONDARY H-BRIDGE", 18, "left", "#1a5276"))

    # Q5
    els.append(rect(LEG3_X, q1y, 80, 55, C_MOS_H, RED, 2))
    els.append(text(LEG3_X+10, q1y+8, "Q5", 20, "left", RED))
    els.append(text(LEG3_X+10, q1y+32, "High-side", 13, "left", GREY))
    els.append(line(LEG3_X+40, RAIL_Y_TOP, [[0, 0], [0, q1y - RAIL_Y_TOP]], RED, 2))

    # Q7
    els.append(rect(LEG3_X, q3y, 80, 55, C_MOS_L, BLUE, 2))
    els.append(text(LEG3_X+10, q3y+8, "Q7", 20, "left", BLUE))
    els.append(text(LEG3_X+10, q3y+32, "Low-side", 13, "left", GREY))
    els.append(line(LEG3_X+40, q3y+55, [[0, 0], [0, RAIL_Y_BOT - q3y - 55]], BLUE, 2))

    # Left leg mid
    els.append(line(LEG3_X+40, q1y+55, [[0, 0], [0, q3y - q1y - 55]], "#424242", 2))
    els.append(text(LEG3_X - 25, mid_y - 10, "C", 18, "left", "#1a5276"))

    # Q6
    els.append(rect(LEG4_X, q1y, 80, 55, C_MOS_H, RED, 2))
    els.append(text(LEG4_X+10, q1y+8, "Q6", 20, "left", RED))
    els.append(text(LEG4_X+10, q1y+32, "High-side", 13, "left", GREY))
    els.append(line(LEG4_X+40, RAIL_Y_TOP, [[0, 0], [0, q1y - RAIL_Y_TOP]], RED, 2))

    # Q8
    els.append(rect(LEG4_X, q3y, 80, 55, C_MOS_L, BLUE, 2))
    els.append(text(LEG4_X+10, q3y+8, "Q8", 20, "left", BLUE))
    els.append(text(LEG4_X+10, q3y+32, "Low-side", 13, "left", GREY))
    els.append(line(LEG4_X+40, q3y+55, [[0, 0], [0, RAIL_Y_BOT - q3y - 55]], BLUE, 2))

    # Right leg mid
    els.append(line(LEG4_X+40, q1y+55, [[0, 0], [0, q3y - q1y - 55]], "#424242", 2))
    els.append(text(LEG4_X + 85, mid_y - 10, "D", 18, "left", "#1a5276"))

    # Output cap
    cap_x = 1160
    els.append(rect(cap_x, CENTER_Y - 50, 80, 100, "#d5f5e3", "#1e8449", 2))
    els.append(text(cap_x+12, CENTER_Y - 40, "Cout", 20, "left", "#1e8449"))
    els.append(text(cap_x+12, CENTER_Y - 10, "Output\nFilter\nCap", 14, "left", GREY))
    els.append(line(SEC_X_R, RAIL_Y_TOP, [[0, 0], [cap_x + 40 - SEC_X_R, 0], [cap_x + 40 - SEC_X_R, CENTER_Y - 50 - RAIL_Y_TOP]], RED, 2))
    els.append(line(SEC_X_R, RAIL_Y_BOT, [[0, 0], [cap_x + 40 - SEC_X_R, 0], [cap_x + 40 - SEC_X_R, CENTER_Y + 50 - RAIL_Y_BOT]], BLUE, 2))

    # Output arrow
    els.append(arrow(cap_x + 80, CENTER_Y, 60, 0, "#1e8449", 3))
    els.append(text(cap_x + 100, CENTER_Y - 35, "150–1000 V\n0–100 A", 16, "left", "#1e8449"))

    # ---- Waveform section below ----
    wy = RAIL_Y_BOT + 80
    els.append(text(100, wy, "Phase-Shift Modulation Waveforms", 22, "left", "#1a237e"))

    # Primary waveform
    els.append(text(80, wy + 50, "V_pri :", 16, "left", PURPLE))
    pw_x = 220
    pw_y = wy + 80
    els.append(line(pw_x, pw_y, [
        [0, 0], [0, -50], [120, 0], [0, 50], [0, 50], [120, 0], [0, -50], [0, -50], [120, 0], [0, 50]
    ], PURPLE, 2))
    els.append(text(pw_x + 30, pw_y - 65, "+V1", 16, "left", PURPLE))
    els.append(text(pw_x + 160, pw_y + 15, "−V1", 16, "left", PURPLE))

    # Secondary waveform (phase-shifted)
    els.append(text(80, wy + 150, "V_sec :", 16, "left", BLUE))
    sw_x = 260  # shifted right by 40px = φ
    sw_y = wy + 180
    els.append(line(sw_x, sw_y, [
        [0, 0], [0, -50], [120, 0], [0, 50], [0, 50], [120, 0], [0, -50], [0, -50], [120, 0], [0, 50]
    ], BLUE, 2))
    els.append(text(sw_x + 30, sw_y - 65, "+V2", 16, "left", BLUE))
    els.append(text(sw_x + 160, sw_y + 15, "−V2", 16, "left", BLUE))

    # Phase shift annotation
    els.append(arrow(pw_x, wy + 100, 40, 0, "#e67e22", 3, "arrow"))
    els.append(text(pw_x + 8, wy + 105, "φ", 22, "left", "#e67e22"))

    # Equation box
    eq_x = 680
    eq_y = wy + 30
    els.append(rect(eq_x, eq_y, 520, 180, "#fef9e7", "#b7950b", 1))
    els.append(text(eq_x+20, eq_y+15, "Power Transfer Equation:", 18, "left", "#7d6608"))
    els.append(text(eq_x+20, eq_y+50, "P = n·V1·V2·φ·(π−|φ|) / (2π²·fs·Ls)", 18, "left", "#1a237e"))
    els.append(text(eq_x+20, eq_y+85, "φ = 0°     →  P = 0 kW    (no transfer)", 15, "left", GREY))
    els.append(text(eq_x+20, eq_y+110, "φ = 18.4°  →  P = 10 kW   (rated)", 15, "left", GREY))
    els.append(text(eq_x+20, eq_y+135, "φ = 90°    →  P = 17 kW   (maximum)", 15, "left", GREY))

    # Component callout
    els.append(rect(eq_x, eq_y + 200, 520, 45, "#fadbd8", RED, 1))
    els.append(text(eq_x+20, eq_y + 210, "All MOSFETs: MSC080SMA120B  1200V, 80 mΩ, SiC, TO-247-4L", 16, "left", RED))

    return els


# ============================================================
# DIAGRAM 3: Vienna Rectifier Single Phase Detail
# ============================================================
def build_vienna_detail():
    els = []

    C_MOS   = "#fcd5ce"   # MOSFET fill (warm)
    C_DIODE = "#d5f5e3"   # SBD fill (green)
    C_IND   = "#d4e6f1"   # inductor (blue)
    C_CAP   = "#fadbd8"   # bus caps (pink)
    RED     = "#c0392b"
    BLUE    = "#2471a3"
    GREEN   = "#1e8449"
    ORANGE  = "#e67e22"
    PURPLE  = "#6c3483"
    GREY    = "#616161"
    BLACK   = "#1e1e1e"

    # Title
    els.append(text(260, 20, "Vienna Rectifier — Single Phase Detail", 28, "center", "#1a237e"))
    els.append(text(260, 60, "Repeated 3× for 3-phase 30 kW  |  Microchip MSCSICPFC/REF5 (DS50002952B)", 16, "center", "#546e7a"))

    # Rails
    RAIL_Y_TOP = 120
    RAIL_Y_MID = 320
    RAIL_Y_BOT = 520
    RAIL_X_L   = 60
    RAIL_X_R   = 1180

    els.append(line(RAIL_X_L, RAIL_Y_TOP, [[0, 0], [RAIL_X_R - RAIL_X_L, 0]], RED, 3))
    els.append(text(RAIL_X_L, RAIL_Y_TOP - 28, "DC Bus +   (+Vbus / 2  ≈  +350 V)", 16, "left", RED))

    els.append(line(RAIL_X_L, RAIL_Y_MID, [[0, 0], [RAIL_X_R - RAIL_X_L, 0]], BLACK, 2, "dashed"))
    els.append(text(RAIL_X_R - 190, RAIL_Y_MID - 26, "DC Bus Mid (Neutral Point, 0 V)", 14, "left", GREY))

    els.append(line(RAIL_X_L, RAIL_Y_BOT, [[0, 0], [RAIL_X_R - RAIL_X_L, 0]], BLUE, 3))
    els.append(text(RAIL_X_L, RAIL_Y_BOT + 10, "DC Bus −   (−Vbus / 2  ≈  −350 V)", 16, "left", BLUE))

    # ---- AC input side (left) ----
    els.append(text(80, RAIL_Y_MID - 120, "3-Phase AC Input", 16, "left", ORANGE))
    els.append(text(80, RAIL_Y_MID - 95, "Phase A  (380 / 400 VAC)", 13, "left", GREY))

    # AC source label
    els.append(rect(80, RAIL_Y_MID - 25, 70, 50, "#fdebd0", ORANGE, 2))
    els.append(text(96, RAIL_Y_MID - 18, "AC_A", 18, "left", ORANGE))
    els.append(text(96, RAIL_Y_MID + 4, "(50/60 Hz)", 11, "left", GREY))

    # Wire from AC to L_boost
    els.append(line(150, RAIL_Y_MID, [[0, 0], [40, 0]], GREY, 2))

    # Boost inductor
    L_X = 190
    els.append(rect(L_X, RAIL_Y_MID - 22, 90, 44, C_IND, BLUE, 2))
    els.append(text(L_X + 10, RAIL_Y_MID - 14, "L_boost", 16, "left", BLUE))
    els.append(text(L_X + 10, RAIL_Y_MID + 4, "≈ 200 µH", 12, "left", GREY))

    # Wire to phase node
    els.append(line(L_X + 90, RAIL_Y_MID, [[0, 0], [70, 0]], GREY, 2))

    # Phase node P_A
    PN_X = 360
    els.append(text(PN_X - 14, RAIL_Y_MID - 42, "P_A", 14, "left", PURPLE))
    # Small filled dot (a square) for the junction
    els.append(rect(PN_X - 5, RAIL_Y_MID - 5, 10, 10, BLACK, BLACK, 1))

    # Vertical spine at phase node going up and down
    els.append(line(PN_X, RAIL_Y_TOP, [[0, 0], [0, RAIL_Y_BOT - RAIL_Y_TOP]], GREY, 2))

    # ---- Upper diode pair D1a (phase → DC+) and D1b (phase-tap to mid via switch) ----
    # D1a: between phase node and DC+ rail (anode at phase, cathode at DC+)
    D1a_Y = RAIL_Y_TOP + 30
    els.append(rect(PN_X - 45, D1a_Y, 90, 60, C_DIODE, GREEN, 2))
    els.append(text(PN_X - 38, D1a_Y + 8, "D1a  ▼", 18, "left", GREEN))
    els.append(text(PN_X - 38, D1a_Y + 34, "1200 V mSiC", 11, "left", GREY))

    # D1b: between phase node and DC+ rail via mid tap (second upper diode — T-type)
    D1b_Y = RAIL_Y_MID - 90
    els.append(rect(PN_X - 45, D1b_Y, 90, 60, C_DIODE, GREEN, 2))
    els.append(text(PN_X - 38, D1b_Y + 8, "D1b  ▼", 18, "left", GREEN))
    els.append(text(PN_X - 38, D1b_Y + 34, "1200 V mSiC", 11, "left", GREY))

    # ---- Lower diode pair D1c (mid → phase) and D1d (DC− → phase) ----
    D1c_Y = RAIL_Y_MID + 30
    els.append(rect(PN_X - 45, D1c_Y, 90, 60, C_DIODE, GREEN, 2))
    els.append(text(PN_X - 38, D1c_Y + 8, "D1c  ▲", 18, "left", GREEN))
    els.append(text(PN_X - 38, D1c_Y + 34, "1200 V mSiC", 11, "left", GREY))

    D1d_Y = RAIL_Y_BOT - 90
    els.append(rect(PN_X - 45, D1d_Y, 90, 60, C_DIODE, GREEN, 2))
    els.append(text(PN_X - 38, D1d_Y + 8, "D1d  ▲", 18, "left", GREEN))
    els.append(text(PN_X - 38, D1d_Y + 34, "1200 V mSiC", 11, "left", GREY))

    # Annotation brace on left of diode column
    els.append(text(PN_X - 200, RAIL_Y_MID - 10, "4× SiC SBD\n(per phase)", 14, "left", GREEN))
    els.append(arrow(PN_X - 110, RAIL_Y_MID - 5, 40, -150, GREEN, 1, "arrow"))
    els.append(arrow(PN_X - 110, RAIL_Y_MID + 5, 40, 150, GREEN, 1, "arrow"))

    # ---- Bidirectional switch cell (right of diode column, connects tap points to DC mid) ----
    SW_X = PN_X + 120
    # Two back-to-back MOSFETs in a single cell box
    els.append(rect(SW_X, RAIL_Y_MID - 80, 220, 160, "#fef9e7", "#b7950b", 3))
    els.append(text(SW_X + 10, RAIL_Y_MID - 74, "Bidirectional Switch  S_A", 16, "left", "#b7950b"))
    els.append(text(SW_X + 10, RAIL_Y_MID - 52, "2× 700 V mSiC MOSFETs", 13, "left", GREY))
    els.append(text(SW_X + 10, RAIL_Y_MID - 34, "back-to-back, common-source", 11, "left", GREY))

    # S_A_hi MOSFET
    els.append(rect(SW_X + 20, RAIL_Y_MID - 10, 80, 40, C_MOS, RED, 2))
    els.append(text(SW_X + 28, RAIL_Y_MID - 3, "S_A_hi", 15, "left", RED))
    els.append(text(SW_X + 28, RAIL_Y_MID + 14, "700 V mSiC", 10, "left", GREY))

    # S_A_lo MOSFET
    els.append(rect(SW_X + 115, RAIL_Y_MID - 10, 80, 40, C_MOS, RED, 2))
    els.append(text(SW_X + 123, RAIL_Y_MID - 3, "S_A_lo", 15, "left", RED))
    els.append(text(SW_X + 123, RAIL_Y_MID + 14, "700 V mSiC", 10, "left", GREY))

    # Wire into switch from upper/lower tap points between diode pairs
    # Upper tap: between D1a and D1b
    up_tap_y = (D1a_Y + 60 + D1b_Y) // 2
    # Left side of switch cell connects upward then across to phase node spine
    els.append(line(PN_X + 45, up_tap_y, [[0, 0], [SW_X + 10 - (PN_X + 45), 0], [SW_X + 10 - (PN_X + 45), (RAIL_Y_MID - 10) - up_tap_y]], "#b7950b", 2))

    # Lower tap between D1c and D1d
    lo_tap_y = (D1c_Y + 60 + D1d_Y) // 2
    els.append(line(PN_X + 45, lo_tap_y, [[0, 0], [SW_X + 10 - (PN_X + 45), 0], [SW_X + 10 - (PN_X + 45), (RAIL_Y_MID + 30) - lo_tap_y]], "#b7950b", 2))

    # Right side of switch connects to DC mid rail
    els.append(line(SW_X + 220, RAIL_Y_MID, [[0, 0], [60, 0]], "#b7950b", 2))

    # ---- DC bus caps on right ----
    CAP_X = SW_X + 330
    els.append(rect(CAP_X, RAIL_Y_TOP + 30, 100, 150, C_CAP, RED, 2))
    els.append(text(CAP_X + 15, RAIL_Y_TOP + 40, "C_bus+", 20, "left", RED))
    els.append(text(CAP_X + 15, RAIL_Y_TOP + 72, "Upper\nelectrolytic\n+ film", 13, "left", GREY))
    els.append(text(CAP_X + 15, RAIL_Y_TOP + 148, "≈ 350 V", 12, "left", RED))

    # Wire CAP_X from DC+ rail
    els.append(line(CAP_X + 50, RAIL_Y_TOP, [[0, 0], [0, 30]], RED, 2))
    els.append(line(CAP_X + 50, RAIL_Y_TOP + 180, [[0, 0], [0, RAIL_Y_MID - (RAIL_Y_TOP + 180)]], RED, 2))
    els.append(rect(CAP_X + 46, RAIL_Y_MID - 4, 8, 8, BLACK, BLACK, 1))  # junction to mid

    els.append(rect(CAP_X, RAIL_Y_MID + 30, 100, 150, C_CAP, BLUE, 2))
    els.append(text(CAP_X + 15, RAIL_Y_MID + 40, "C_bus−", 20, "left", BLUE))
    els.append(text(CAP_X + 15, RAIL_Y_MID + 72, "Lower\nelectrolytic\n+ film", 13, "left", GREY))
    els.append(text(CAP_X + 15, RAIL_Y_MID + 148, "≈ 350 V", 12, "left", BLUE))

    els.append(line(CAP_X + 50, RAIL_Y_MID, [[0, 0], [0, 30]], BLUE, 2))
    els.append(line(CAP_X + 50, RAIL_Y_MID + 180, [[0, 0], [0, RAIL_Y_BOT - (RAIL_Y_MID + 180)]], BLUE, 2))

    # Output arrow to DC-DC stage
    els.append(arrow(CAP_X + 105, RAIL_Y_MID - 50, 60, 0, RED, 3))
    els.append(arrow(CAP_X + 105, RAIL_Y_MID + 50, 60, 0, BLUE, 3))
    els.append(text(CAP_X + 120, RAIL_Y_MID - 22, "to DC-DC\nasymmetric\nfull-bridge\n(700 VDC)", 14, "left", BLACK))

    # ---- Control panel (under the power stage) ----
    ctrl_y = RAIL_Y_BOT + 80
    els.append(text(80, ctrl_y, "Digital Control  —  dsPIC33AK DSC", 22, "left", "#1a237e"))
    els.append(text(80, ctrl_y + 35, "•  dq-frame current loops  @ 140 kHz  (DP-FP, I_d / I_q)", 15, "left", GREY))
    els.append(text(80, ctrl_y + 60, "•  Outer bus-voltage loop  →  I_d*  (regulates Vbus = 700 V)", 15, "left", GREY))
    els.append(text(80, ctrl_y + 85, "•  SRF-PLL  for grid synchronisation  (45–65 Hz)", 15, "left", GREY))
    els.append(text(80, ctrl_y + 110, "•  Neutral-point balance  (P-controller → SVM offset)", 15, "left", GREY))
    els.append(text(80, ctrl_y + 135, "•  PWM triggers for S_A  (3-level SVM, 200 ns dead-time)", 15, "left", GREY))

    # ---- Key specs panel ----
    spec_x = 680
    spec_y = ctrl_y - 20
    els.append(rect(spec_x, spec_y, 520, 195, "#eaf2f8", BLUE, 1))
    els.append(text(spec_x + 20, spec_y + 15, "Key Specifications  (MSCSICPFC/REF5, DS50002952B)", 18, "left", "#1a5276"))
    els.append(text(spec_x + 20, spec_y + 48, "Topology              3-phase Vienna (T-type, 3-level)", 14, "left", GREY))
    els.append(text(spec_x + 20, spec_y + 70, "Rated power           30 kW", 14, "left", GREY))
    els.append(text(spec_x + 20, spec_y + 92, "Vbus                  700 VDC  (split ±350 V)", 14, "left", GREY))
    els.append(text(spec_x + 20, spec_y + 114, "fs                    140 kHz  (280 kHz effective)", 14, "left", GREY))
    els.append(text(spec_x + 20, spec_y + 136, "Peak η                98.6 %  at 30 kW", 14, "left", GREY))
    els.append(text(spec_x + 20, spec_y + 158, "PF / THDi             > 0.99 / < 5 %", 14, "left", GREY))

    # ---- 3-level waveform ----
    wy = ctrl_y + 190
    els.append(text(80, wy, "3-Level Switching Waveform  (phase-to-mid voltage)", 20, "left", "#1a237e"))

    # Voltage axes
    wave_x = 120
    wave_y = wy + 80
    wave_w = 560
    # Axis lines
    els.append(line(wave_x, wave_y, [[0, 0], [wave_w, 0]], BLACK, 1, "dashed"))  # zero line
    els.append(line(wave_x, wave_y - 50, [[0, 0], [wave_w, 0]], "#cccccc", 1, "dotted"))  # +Vbus/2
    els.append(line(wave_x, wave_y + 50, [[0, 0], [wave_w, 0]], "#cccccc", 1, "dotted"))  # −Vbus/2
    els.append(text(wave_x - 90, wave_y - 55, "+Vbus/2", 12, "left", RED))
    els.append(text(wave_x - 60, wave_y - 5,  "0",       12, "left", BLACK))
    els.append(text(wave_x - 90, wave_y + 45, "−Vbus/2", 12, "left", BLUE))

    # 3-level stepped waveform (P/O/N states)
    step = wave_w / 12
    els.append(line(wave_x, wave_y, [
        [0, 0],
        [step, 0], [0, -50],            # O → P
        [step, 0], [0, 50],             # P → O
        [step, 0], [0, 50],             # O → N
        [step, 0], [0, -50],            # N → O
        [step, 0], [0, -50],            # O → P
        [step, 0], [0, 50],             # P → O
        [step, 0], [0, 50],             # O → N
        [step, 0], [0, -50],            # N → O
        [step, 0], [0, -50],            # O → P
        [step, 0], [0, 50],             # P → O
        [step, 0], [0, 50],             # O → N
        [step, 0], [0, -50],            # N → O
    ], PURPLE, 2))

    els.append(text(wave_x + 40, wave_y - 75, "P", 13, "left", RED))
    els.append(text(wave_x + 40, wave_y + 10, "O", 13, "left", BLACK))
    els.append(text(wave_x + 40, wave_y + 58, "N", 13, "left", BLUE))

    # ---- Component BOM callout ----
    bom_x = 680
    bom_y = wy + 30
    els.append(rect(bom_x, bom_y, 520, 90, "#d5f5e3", GREEN, 1))
    els.append(text(bom_x + 20, bom_y + 10, "Discrete SiC Power Stage  (per DS50002952B BOM)", 16, "left", GREEN))
    els.append(text(bom_x + 20, bom_y + 38, "6× 700 V mSiC MOSFETs   (2 per phase, back-to-back)", 14, "left", GREY))
    els.append(text(bom_x + 20, bom_y + 60, "12× 1200 V mSiC Schottky diodes   (4 per phase)", 14, "left", GREY))

    # Current path callouts on the diagram
    els.append(text(PN_X + 50, RAIL_Y_TOP + 55, "→ current path, V_A > 0\n     S_A off:  D1a conducts to DC+", 10, "left", RED))
    els.append(text(PN_X + 50, RAIL_Y_BOT - 45, "→ current path, V_A < 0\n     S_A off:  D1d conducts from DC−", 10, "left", BLUE))
    els.append(text(SW_X + 10, RAIL_Y_MID + 45, "→ S_A on:  phase clamped to DC mid (neutral)", 10, "left", "#b7950b"))

    return els


# ============================================================
# Main
# ============================================================
if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(os.path.dirname(base), "diagrams", "Excalidraw")
    os.makedirs(out_dir, exist_ok=True)

    print("Generating Excalidraw diagrams...")

    sys_els = build_system_diagram()
    sys_doc = make_doc(sys_els)
    write_obsidian_md(sys_doc, os.path.join(out_dir, "PDU Topology Overview.md"))

    # Reset counter for clean IDs
    _id_counter = 0

    dab_els = build_dab_detail()
    dab_doc = make_doc(dab_els)
    write_obsidian_md(dab_doc, os.path.join(out_dir, "DAB Single Phase Detail.md"))

    # Reset counter for clean IDs
    _id_counter = 0

    vienna_els = build_vienna_detail()
    vienna_doc = make_doc(vienna_els)
    write_obsidian_md(vienna_doc, os.path.join(out_dir, "Vienna Rectifier Single Phase Detail.md"))

    print("Done!")
