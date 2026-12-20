#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gerador do projeto KiCad 10 das adaptadoras MMU e IOU: TK3000 //e -> chips do Apple IIe.
Gera: lib (simbolos + footprints), e para cada placa .kicad_pro/.kicad_sch/.kicad_pcb (sem rotear).
Uso: gerar.py <pasta_destino>
Tabajara Labs - v1.01
"""
import os, sys, uuid

OUT = sys.argv[1] if len(sys.argv) > 1 else "saida"
LIB = "TK3000_adapt"
VER = "v1.01"
DATA = "2026-12-20"
NS = uuid.UUID("12345678-1234-5678-1234-567812345678")


def U(*a):
    return str(uuid.uuid5(NS, "/".join(str(x) for x in a)))


FONT = "(effects (font (size 1.27 1.27)))"

# ----------------------------------------------------------------- dados
# TK3000 pino -> (sinal, [pinos Apple])   (GND=20 e +5V=40 tratados a parte)
MMU_TK = {
    1: ("CXXX", [24]), 2: ("RW245", [22]), 3: ("ROMEN", [19, 20]), 4: ("EN80", [17]),
    5: ("PHI0", [3]), 6: ("PRAS", [5]), 7: ("Q3", [4]), 8: ("RA7", [13]), 9: ("RA6", [12]),
    10: ("RA5", [11]), 11: ("RA0", [6]), 12: ("RA4", [10]), 13: ("RA3", [9]), 14: ("RA2", [8]),
    15: ("RA1", [7]), 16: ("A2", [39]), 17: ("A1", [40]), 18: ("A0", [2]), 19: ("MD7", [21]),
    21: ("A3", [38]), 22: ("A4", [37]), 23: ("A5", [36]), 24: ("A6", [35]), 25: ("A7", [34]),
    26: ("A8", [33]), 27: ("A9", [32]), 28: ("A10", [31]), 29: ("A11", [30]), 30: ("CASEN", [23]),
    31: ("A12", [29]), 32: ("A13", [28]), 33: ("A14", [27]), 34: ("A15", [26]), 35: ("KBD", [18]),
    36: ("DMA", [16]), 37: ("PWRON_NC", []), 38: ("RW", [14]), 39: ("INH", [15]),
}
IOU_TK = {
    1: ("VC", [5]), 2: ("EXTRA_NC", []), 3: ("WNDW", [38]), 4: ("SYNC", [39]), 5: ("CLRGAT", [37]),
    6: ("H0", [40]), 7: ("RA0", [17]), 8: ("RA1", [18]), 9: ("RA2", [19]), 10: ("RA3", [20]),
    11: ("RA7", [24]), 12: ("RA4", [21]), 13: ("RA5", [22]), 14: ("RA6", [23]), 15: ("C0XX", [30]),
    16: ("PHI0", [26]), 17: ("Q3", [27]), 18: ("PRAS", [25]), 19: ("A6", [29]), 21: ("SPKR", [8]),
    22: ("CASSO", [7]), 23: ("RW", [14]), 24: ("MD7", [9]), 25: ("RESET", [15]), 26: ("AN3", [13]),
    27: ("AN2", [12]), 28: ("AN1", [11]), 29: ("AN0", [10]), 30: ("80VID", [6]), 31: ("SEGB", [4]),
    32: ("KSTRB", [32]), 33: ("RA10", [36]), 34: ("RA9", [35]), 35: ("AKD", [31]), 36: ("VID7", [33]),
    37: ("VID6", [34]), 38: ("GR", [2]), 39: ("SEGA", [3]),
}
BOARDS = {
    "MMU": dict(nome="Adaptador_MMU_TK3000_" + VER, tk=MMU_TK, vcc_apple=25, nc_apple=[],
                titulo="Adaptador MMU: TK3000 //e -> MMU do Apple IIe", hc08=True),
    "IOU": dict(nome="Adaptador_IOU_TK3000_" + VER, tk=IOU_TK, vcc_apple=28, nc_apple=[16],
                titulo="Adaptador IOU: TK3000 //e -> IOU do Apple IIe", hc08=False),
}


def nets_plug_socket(b):
    """devolve (plug{pino:net|None}, sock{pino:net|None}, nomes_plug{pino:nome}, nomes_sock{pino:nome})"""
    plug, sock, np_, ns_ = {}, {}, {}, {}
    for p in range(1, 41):
        plug[p], np_[p] = None, "NC"
    for p in range(1, 41):
        sock[p], ns_[p] = None, "NC"
    plug[20], np_[20] = "GND", "GND"
    plug[40], np_[40] = "+5V", "+5V"
    sock[1], ns_[1] = "GND", "GND"
    sock[b["vcc_apple"]], ns_[b["vcc_apple"]] = "+5V", "+5V"
    for tk, (sig, ap) in b["tk"].items():
        np_[tk] = sig
        if sig.endswith("_NC"):
            plug[tk] = None
            continue
        plug[tk] = "/" + sig
        if len(ap) == 1:
            sock[ap[0]], ns_[ap[0]] = "/" + sig, sig
        else:  # ROMEN: duas saidas da Apple -> AND
            for a in ap:
                sock[a], ns_[a] = "/%s_P%d" % (sig, a), "%s_P%d" % (sig, a)
    for a in b["nc_apple"]:
        sock[a], ns_[a] = None, "NC"
    if b["hc08"]:
        np_[3] = "ROMEN"
    if b["nome"].startswith("Adaptador_IOU"):
        ns_[2] = "LGR_TXT(GR)"
    return plug, sock, np_, ns_


# ------------------------------------------------------------ simbolos
def pin(tipo, x, y, ang, nome, num, comp=5.08):
    return ("\t\t\t(pin %s line (at %g %g %d) (length %g)\n"
            "\t\t\t\t(name \"%s\" %s)\n\t\t\t\t(number \"%s\" %s)\n\t\t\t)\n"
            % (tipo, x, y, ang, comp, nome, FONT, num, FONT))


def prop(nome, val, x, y, hide=False):
    return "\t\t(property \"%s\" \"%s\"\n\t\t\t(at %g %g 0)\n%s\t\t\t%s\n\t\t)\n" % (
        nome, val, x, y, "\t\t\t(hide yes)\n" if hide else "", FONT)


def sym_dip40(nome, ref, nomes_pinos, fp, descr, prefix=""):
    s = "\t(symbol \"%s%s\"\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n" % (prefix, nome)
    s += prop("Reference", ref, 0, 30.48) + prop("Value", nome, 0, -30.48)
    s += prop("Footprint", fp, 0, 0, True) + prop("Datasheet", "", 0, 0, True) + prop("Description", descr, 0, 0, True)
    s += ("\t\t(symbol \"%s_0_1\"\n\t\t\t(rectangle (start -10.16 27.94) (end 10.16 -27.94)\n"
          "\t\t\t\t(stroke (width 0.254) (type default)) (fill (type background)))\n\t\t)\n" % nome)
    s += "\t\t(symbol \"%s_1_1\"\n" % nome
    for k in range(1, 21):
        s += pin("passive", -15.24, 25.4 - (k - 1) * 2.54, 0, nomes_pinos[k], k)
    for n in range(21, 41):
        s += pin("passive", 15.24, -22.86 + (n - 21) * 2.54, 180, nomes_pinos[n], n)
    s += "\t\t)\n\t)\n"
    return s


def sym_hc08(prefix=""):
    n = "74HC08"
    s = "\t(symbol \"%s%s\"\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n" % (prefix, n)
    s += prop("Reference", "U", 0, 20.32) + prop("Value", n, 0, -20.32)
    s += prop("Footprint", LIB + ":DIP-14_W7.62mm", 0, 0, True) + prop("Datasheet", "", 0, 0, True)
    s += prop("Description", "Quad AND 2 entradas (DIP-14)", 0, 0, True)
    s += ("\t\t(symbol \"%s_0_1\"\n\t\t\t(rectangle (start -7.62 12.7) (end 7.62 -12.7)\n"
          "\t\t\t\t(stroke (width 0.254) (type default)) (fill (type background)))\n\t\t)\n" % n)
    s += "\t\t(symbol \"%s_1_1\"\n" % n
    for num, y, nm in [(1, 7.62, "1A"), (2, 5.08, "1B"), (4, 2.54, "2A"), (5, 0, "2B"),
                       (9, -2.54, "3A"), (10, -5.08, "3B"), (12, -7.62, "4A"), (13, -10.16, "4B")]:
        s += pin("input", -12.7, y, 0, nm, num)
    for num, y, nm in [(3, 7.62, "1Y"), (6, 2.54, "2Y"), (8, -2.54, "3Y"), (11, -7.62, "4Y")]:
        s += pin("output", 12.7, y, 180, nm, num)
    s += pin("power_in", 0, 17.78, 270, "VCC", 14)
    s += pin("power_in", 0, -17.78, 90, "GND", 7)
    s += "\t\t)\n\t)\n"
    return s


def sym_c(prefix=""):
    n = "C_100nF"
    s = "\t(symbol \"%s%s\"\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n" % (prefix, n)
    s += prop("Reference", "C", 3.81, 1.27) + prop("Value", n, 3.81, -1.27)
    s += prop("Footprint", LIB + ":C_Disc_P5.08mm", 0, 0, True) + prop("Datasheet", "", 0, 0, True)
    s += prop("Description", "Capacitor de desacoplamento 100 nF", 0, 0, True)
    s += ("\t\t(symbol \"%s_0_1\"\n"
          "\t\t\t(polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.508) (type default)) (fill (type none)))\n"
          "\t\t\t(polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.508) (type default)) (fill (type none)))\n"
          "\t\t)\n" % n)
    s += "\t\t(symbol \"%s_1_1\"\n" % n
    s += pin("passive", 0, 3.81, 270, "1", 1, 3.048) + pin("passive", 0, -3.81, 90, "2", 2, 3.048)
    s += "\t\t)\n\t)\n"
    return s


def sym_power(nome, tipo):
    s = "\t\t(symbol \"power:%s\"\n\t\t\t(power global)\n\t\t\t(pin_numbers (hide yes))\n\t\t\t(pin_names (offset 0) (hide yes))\n" % nome
    s += "\t\t\t(exclude_from_sim no)\n\t\t\t(in_bom yes)\n\t\t\t(on_board yes)\n"
    ref = "#FLG" if nome == "PWR_FLAG" else "#PWR"
    y = 1.905 if nome != "GND" else -3.81
    s += "\t\t\t(property \"Reference\" \"%s\" (at 0 %g 0) (hide yes) %s)\n" % (ref, 0, FONT)
    s += "\t\t\t(property \"Value\" \"%s\" (at 0 %g 0) %s)\n" % (nome, 3.81 if nome != "GND" else -3.81, FONT)
    s += "\t\t\t(property \"Footprint\" \"\" (at 0 0 0) (hide yes) %s)\n" % FONT
    s += "\t\t\t(property \"Datasheet\" \"\" (at 0 0 0) (hide yes) %s)\n" % FONT
    if nome == "GND":
        g = "(polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27)) (stroke (width 0) (type default)) (fill (type none)))"
        ang = 270
    elif nome == "+5V":
        g = "(polyline (pts (xy -0.762 1.27) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))\n\t\t\t\t(polyline (pts (xy 0 0) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))\n\t\t\t\t(polyline (pts (xy 0 2.54) (xy 0.762 1.27)) (stroke (width 0) (type default)) (fill (type none)))"
        ang = 90
    else:
        g = "(polyline (pts (xy 0 0) (xy 0 1.27) (xy -1.016 1.905) (xy 0 2.54) (xy 1.016 1.905) (xy 0 1.27)) (stroke (width 0) (type default)) (fill (type none)))"
        ang = 90
    s += "\t\t\t(symbol \"%s_0_1\"\n\t\t\t\t%s\n\t\t\t)\n" % (nome, g)
    s += "\t\t\t(symbol \"%s_1_1\"\n\t\t\t\t(pin %s line (at 0 0 %d) (length 0)\n\t\t\t\t\t(name \"\" %s)\n\t\t\t\t\t(number \"1\" %s)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n" % (
        nome, tipo, ang, FONT, FONT)
    return s


# ------------------------------------------------------------ footprints
def fp_pads_dip(n, linhas_mm, drill, size, rect1=True):
    """lista de pads (num, x, y) para DIP de n pinos."""
    meio = n // 2
    L = []
    for k in range(1, meio + 1):
        L.append((k, 0.0, (k - 1) * 2.54))
    for k in range(meio + 1, n + 1):
        L.append((k, linhas_mm, (n - k) * 2.54))
    return L


FPS = {
    "DIP40_Plug": dict(n=40, row=15.24, drill=0.9, size=1.5,
                       descr="Plugue DIP-40 (600 mil): duas fileiras de pinos torneados, soldados por cima, pontas para baixo"),
    "DIP40_Socket": dict(n=40, row=15.24, drill=1.0, size=1.7,
                         descr="Soquete DIP-40 (600 mil) para o chip da Apple"),
    "DIP-14_W7.62mm": dict(n=14, row=7.62, drill=0.9, size=1.6, descr="DIP-14 largura 7,62 mm"),
}


def fp_graphics(nome, f, layer_prefix=True):
    n, row = f["n"], f["row"]
    alt = (n // 2 - 1) * 2.54
    g = []
    # contorno de serigrafia e patio
    x0, x1, y0, y1 = -1.9, row + 1.9, -1.9, alt + 1.9
    g.append(("rect", x0, y0, x1, y1, "F.SilkS", 0.12))
    g.append(("rect", x0 - 0.3, y0 - 0.3, x1 + 0.3, y1 + 0.3, "F.CrtYd", 0.05))
    # marca do pino 1 (entalhe)
    g.append(("line", row / 2 - 1.5, y0, row / 2 - 1.5, y0 + 1.0, "F.SilkS", 0.12))
    g.append(("line", row / 2 + 1.5, y0, row / 2 + 1.5, y0 + 1.0, "F.SilkS", 0.12))
    g.append(("line", row / 2 - 1.5, y0 + 1.0, row / 2 + 1.5, y0 + 1.0, "F.SilkS", 0.12))
    g.append(("dot1", -2.6, 0, "F.SilkS"))
    return g


def gtxt(g, sub=""):
    s = ""
    for it in g:
        if it[0] == "rect":
            s += ("\t\t(fp_rect (start %g %g) (end %g %g) (stroke (width %g) (type solid)) (fill no) (layer \"%s\")%s)\n"
                  % (it[1], it[2], it[3], it[4], it[6], it[5], sub and (" (uuid \"%s\")" % U(sub, it))))
        elif it[0] == "line":
            s += ("\t\t(fp_line (start %g %g) (end %g %g) (stroke (width %g) (type solid)) (layer \"%s\")%s)\n"
                  % (it[1], it[2], it[3], it[4], it[6], it[5], sub and (" (uuid \"%s\")" % U(sub, it))))
        elif it[0] == "dot1":
            s += ("\t\t(fp_circle (center %g %g) (end %g %g) (stroke (width 0.3) (type solid)) (fill no) (layer \"%s\")%s)\n"
                  % (it[1], it[2], it[1] + 0.3, it[2], it[3], sub and (" (uuid \"%s\")" % U(sub, it))))
    return s


def pads_do(nome, f):
    if nome == "C_Disc_P5.08mm":
        return [(1, 0.0, 0.0), (2, 5.08, 0.0)]
    return fp_pads_dip(f["n"], f["row"], f["drill"], f["size"])


def mod_file(nome):
    """conteudo do .kicad_mod"""
    if nome == "C_Disc_P5.08mm":
        f = dict(n=2, drill=0.8, size=1.6, descr="Capacitor ceramico, passo 5,08 mm")
        pads = [(1, 0.0, 0.0), (2, 5.08, 0.0)]
        g = [("rect", -1.0, -1.8, 6.08, 1.8, "F.SilkS", 0.12), ("rect", -1.3, -2.1, 6.38, 2.1, "F.CrtYd", 0.05)]
    else:
        f = FPS[nome]
        pads = pads_do(nome, f)
        g = fp_graphics(nome, f)
    s = "(footprint \"%s\"\n\t(version 20260206)\n\t(generator \"tabalabs_gen\")\n\t(generator_version \"10.0\")\n" % nome
    s += "\t(layer \"F.Cu\")\n\t(descr \"%s\")\n\t(attr through_hole)\n" % f["descr"]
    s += "\t(property \"Reference\" \"REF**\" (at 0 -3.2 0) (layer \"F.SilkS\") %s)\n" % FONT.replace("(effects", "(effects")
    s += "\t(property \"Value\" \"%s\" (at 0 -5 0) (layer \"F.Fab\") %s)\n" % (nome, FONT)
    s += gtxt([("rect",) + it[1:] if it[0] == "rect" else it for it in g]).replace("\t\t", "\t")
    for num, x, y in pads:
        forma = "rect" if num == 1 else "circle"
        s += ("\t(pad \"%d\" thru_hole %s (at %g %g) (size %g %g) (drill %g) (layers \"*.Cu\" \"*.Mask\") (remove_unused_layers no))\n"
              % (num, forma, x, y, f["size"], f["size"], f["drill"]))
    s += ")\n"
    return s


def pcb_fp(libfp, ref, valor, at, pads_nets, nets_id, rot=0):
    """footprint embutido no .kicad_pcb"""
    if libfp == "C_Disc_P5.08mm":
        f = dict(n=2, drill=0.8, size=1.6, descr="Capacitor ceramico, passo 5,08 mm")
        pads = [(1, 0.0, 0.0), (2, 5.08, 0.0)]
        g = [("rect", -1.0, -1.8, 6.08, 1.8, "F.SilkS", 0.12), ("rect", -1.3, -2.1, 6.38, 2.1, "F.CrtYd", 0.05)]
    else:
        f = FPS[libfp]
        pads = pads_do(libfp, f)
        g = fp_graphics(libfp, f)
    x, y = at
    s = "\t(footprint \"%s:%s\"\n\t\t(layer \"F.Cu\")\n\t\t(uuid \"%s\")\n\t\t(at %g %g %g)\n" % (LIB, libfp, U("fp", ref), x, y, rot)
    s += "\t\t(descr \"%s\")\n" % f["descr"]
    s += "\t\t(property \"Reference\" \"%s\"\n\t\t\t(at %g -3.2 0)\n\t\t\t(layer \"F.SilkS\")\n\t\t\t(uuid \"%s\")\n\t\t\t(effects (font (size 1 1) (thickness 0.15)))\n\t\t)\n" % (ref, 0 if libfp != "C_Disc_P5.08mm" else 2.5, U("ref", ref))
    s += "\t\t(property \"Value\" \"%s\"\n\t\t\t(at %g 0 0)\n\t\t\t(layer \"F.Fab\")\n\t\t\t(uuid \"%s\")\n\t\t\t(effects (font (size 1 1) (thickness 0.15)))\n\t\t)\n" % (valor, 0, U("val", ref))
    for nm in ("Datasheet", "Description"):
        s += "\t\t(property \"%s\" \"\"\n\t\t\t(at 0 0 0)\n\t\t\t(unlocked yes)\n\t\t\t(layer \"F.Fab\")\n\t\t\t(hide yes)\n\t\t\t(uuid \"%s\")\n\t\t\t(effects (font (size 1.27 1.27) (thickness 0.15)))\n\t\t)\n" % (nm, U(nm, ref))
    s += "\t\t(attr through_hole)\n\t\t(duplicate_pad_numbers_are_jumpers no)\n"
    s += gtxt(g, ref)
    for num, px, py in pads:
        forma = "rect" if num == 1 else "circle"
        nt = pads_nets.get(num)
        ntxt = "\t\t\t(net %d \"%s\")\n" % (nets_id[nt], nt) if nt else ""
        s += ("\t\t(pad \"%d\" thru_hole %s\n\t\t\t(at %g %g 0)\n\t\t\t(size %g %g)\n\t\t\t(drill %g)\n"
              "\t\t\t(layers \"*.Cu\" \"*.Mask\")\n\t\t\t(remove_unused_layers no)\n%s\t\t\t(uuid \"%s\")\n\t\t)\n"
              % (num, forma, px, py, f["size"], f["size"], f["drill"], ntxt, U("pad", ref, num)))
    s += "\t)\n"
    return s


# ------------------------------------------------------------ esquema
class Sch:
    def __init__(self, b, plug, sock, np_, ns_):
        self.b, self.plug, self.sock, self.np, self.ns = b, plug, sock, np_, ns_
        self.root = U("root", b["nome"])
        self.body = ""
        self.pwr = 0

    def inst(self, ref, libid, at, valor, fp, pinos, ang=0):
        x, y = at
        s = "\t(symbol\n\t\t(lib_id \"%s\")\n\t\t(at %g %g %d)\n\t\t(unit 1)\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(dnp no)\n\t\t(uuid \"%s\")\n" % (libid, x, y, ang, U("sym", ref))
        s += "\t\t(property \"Reference\" \"%s\"\n\t\t\t(at %g %g 0)\n\t\t\t%s\n\t\t)\n" % (ref, x, y - 33, FONT)
        s += "\t\t(property \"Value\" \"%s\"\n\t\t\t(at %g %g 0)\n\t\t\t%s\n\t\t)\n" % (valor, x, y + 33, FONT)
        s += "\t\t(property \"Footprint\" \"%s\"\n\t\t\t(at %g %g 0)\n\t\t\t(hide yes)\n\t\t\t%s\n\t\t)\n" % (fp, x, y, FONT)
        s += "\t\t(property \"Datasheet\" \"\"\n\t\t\t(at %g %g 0)\n\t\t\t(hide yes)\n\t\t\t%s\n\t\t)\n" % (x, y, FONT)
        for p in pinos:
            s += "\t\t(pin \"%s\"\n\t\t\t(uuid \"%s\")\n\t\t)\n" % (p, U("pin", ref, p))
        s += "\t\t(instances\n\t\t\t(project \"%s\"\n\t\t\t\t(path \"/%s\"\n\t\t\t\t\t(reference \"%s\")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n" % (self.b["nome"], self.root, ref)
        self.body += s

    def label(self, nome, x, y, ang):
        j = "right bottom" if ang == 180 else "left bottom"
        self.body += "\t(label \"%s\"\n\t\t(at %g %g %d)\n\t\t(effects (font (size 1.27 1.27)) (justify %s))\n\t\t(uuid \"%s\")\n\t)\n" % (
            nome, x, y, ang, j, U("lbl", nome, x, y))

    def nc(self, x, y):
        self.body += "\t(no_connect\n\t\t(at %g %g)\n\t\t(uuid \"%s\")\n\t)\n" % (x, y, U("nc", x, y))

    def power(self, nome, x, y, ang=0, flag=False):
        self.pwr += 1
        ref = "#FLG%03d" % self.pwr if flag else "#PWR%03d" % self.pwr
        lid = "power:PWR_FLAG" if flag else "power:" + nome
        val = "PWR_FLAG" if flag else nome
        self.body += ("\t(symbol\n\t\t(lib_id \"%s\")\n\t\t(at %g %g %d)\n\t\t(unit 1)\n\t\t(exclude_from_sim no)\n\t\t(in_bom no)\n\t\t(on_board no)\n\t\t(dnp no)\n\t\t(uuid \"%s\")\n"
                      "\t\t(property \"Reference\" \"%s\"\n\t\t\t(at %g %g 0)\n\t\t\t(hide yes)\n\t\t\t%s\n\t\t)\n"
                      "\t\t(property \"Value\" \"%s\"\n\t\t\t(at %g %g 0)\n\t\t\t%s\n\t\t)\n"
                      "\t\t(property \"Footprint\" \"\"\n\t\t\t(at %g %g 0)\n\t\t\t(hide yes)\n\t\t\t%s\n\t\t)\n"
                      "\t\t(property \"Datasheet\" \"\"\n\t\t\t(at %g %g 0)\n\t\t\t(hide yes)\n\t\t\t%s\n\t\t)\n"
                      "\t\t(pin \"1\"\n\t\t\t(uuid \"%s\")\n\t\t)\n"
                      "\t\t(instances\n\t\t\t(project \"%s\"\n\t\t\t\t(path \"/%s\"\n\t\t\t\t\t(reference \"%s\")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n"
                      % (lid, x, y, ang, U("pw", ref), ref, x, y - 2, FONT, val, x + 3, y - 2.5, FONT,
                         x, y, FONT, x, y, FONT, U("pwp", ref), self.b["nome"], self.root, ref))

    def nota(self, txt, x, y, tam=1.8):
        self.body += "\t(text \"%s\"\n\t\t(exclude_from_sim no)\n\t\t(at %g %g 0)\n\t\t(effects (font (size %g %g)) (justify left bottom))\n\t\t(uuid \"%s\")\n\t)\n" % (
            txt.replace("\n", "\\n"), x, y, tam, tam, U("txt", x, y))

    def liga_pinos_dip40(self, cx, cy, nets, lado_ref):
        # pinos esquerda 1..20 em y=25.4-(k-1)*2.54 ; direita 21..40 em y=-22.86+(n-21)*2.54
        for k in range(1, 41):
            if k <= 20:
                px, py, ang = cx - 15.24, cy - (25.4 - (k - 1) * 2.54), 180
            else:
                px, py, ang = cx + 15.24, cy - (-22.86 + (k - 21) * 2.54), 0
            n = nets[k]
            if n is None:
                self.nc(px, py)
            elif n == "GND":
                self.power("GND", px, py, 0)
            elif n == "+5V":
                self.power("+5V", px, py, 0)
            else:
                self.label(n[1:], px, py, ang)

    def gera(self, lib_syms):
        b = self.b
        s = "(kicad_sch\n\t(version 20260306)\n\t(generator \"eeschema\")\n\t(generator_version \"10.0\")\n\t(uuid \"%s\")\n\t(paper \"A3\")\n" % self.root
        s += "\t(title_block\n\t\t(title \"%s\")\n\t\t(date \"%s\")\n\t\t(rev \"%s\")\n\t\t(company \"Tabajara Labs\")\n\t\t(comment 1 \"Esquema derivado da netlist do TK3000 (KiCad redesenhado) e das tabelas de pinos da MMU/IOU do Apple IIe\")\n\t\t(comment 2 \"NAO TESTADO em placa. Veja o LEIA-ME para as ressalvas.\")\n\t)\n" % (b["titulo"], DATA, VER)
        s += "\t(lib_symbols\n" + lib_syms + "\t)\n"
        s += self.body
        s += "\t(sheet_instances\n\t\t(path \"/\"\n\t\t\t(page \"1\")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n"
        return s


def montar_placa(chave, destino):
    b = BOARDS[chave]
    plug, sock, np_, ns_ = nets_plug_socket(b)
    nome = b["nome"]
    ptag = chave
    # nomes dos simbolos
    s_plug = "TK_%s_PLUG" % chave
    s_sock = "APPLE_%s_SOCKET" % chave
    # --- biblioteca de simbolos usada no esquema
    pref = LIB + ":"
    plug_names = {k: np_[k] for k in range(1, 41)}
    sock_names = {k: ns_[k] for k in range(1, 41)}
    libs = sym_dip40(s_plug, "J", plug_names, LIB + ":DIP40_Plug",
                     "Plugue no soquete do %s do TK3000 (pinagem TK3000)" % chave, pref)
    libs += sym_dip40(s_sock, "J", sock_names, LIB + ":DIP40_Socket",
                      "Soquete para o %s do Apple IIe (pinagem Apple)" % chave, pref)
    if b["hc08"]:
        libs += sym_hc08(pref)
    libs += sym_c(pref)
    libs += sym_power("GND", "power_in") + sym_power("+5V", "power_in") + sym_power("PWR_FLAG", "power_out")

    sc = Sch(b, plug, sock, np_, ns_)
    J1, J2 = (88.9, 101.6), (254.0, 101.6)
    sc.inst("J1", pref + s_plug, J1, "TK3000_%s_PLUG" % chave, LIB + ":DIP40_Plug", range(1, 41))
    sc.inst("J2", pref + s_sock, J2, "APPLE_%s_SOCKET" % chave, LIB + ":DIP40_Socket", range(1, 41))
    sc.liga_pinos_dip40(*J1, plug, "J1")
    sc.liga_pinos_dip40(*J2, sock, "J2")
    # componentes extras
    nets_u1 = {}
    if b["hc08"]:
        U1 = (171.45, 215.9)
        sc.inst("U1", pref + "74HC08", U1, "74HC08", LIB + ":DIP-14_W7.62mm", [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14])
        ux, uy = U1
        def L(pn, y, net, esq=True):
            if esq:
                sc.label(net, ux - 12.7, uy - y, 180)
            else:
                sc.label(net, ux + 12.7, uy - y, 0)
        L(1, 7.62, "ROMEN_P19"); L(2, 5.08, "ROMEN_P20"); L(3, 7.62, "ROMEN", False)
        for y in (2.54, 0, -2.54, -5.08, -7.62, -10.16):
            sc.power("GND", ux - 12.7, uy - y, 0)
        for y in (2.54, -2.54, -7.62):
            sc.nc(ux + 12.7, uy - y)
        sc.power("+5V", ux, uy - 17.78, 0)
        sc.power("GND", ux, uy + 17.78, 0)
        nets_u1 = {1: "/ROMEN_P19", 2: "/ROMEN_P20", 3: "/ROMEN", 4: "GND", 5: "GND", 7: "GND", 9: "GND",
                   10: "GND", 12: "GND", 13: "GND", 14: "+5V"}
        sc.nota("U1 junta (AND) as duas saidas ROMEN da MMU da Apple (pinos 19 e 20) no pino 3 do TK3000.\nA logica da placa do TK3000 (UE10/UF9) separa CD e EF pelo A13.", 120, 262, 1.8)
    # decoupling
    C1 = (330.0, 215.9)
    sc.inst("C1", pref + "C_100nF", C1, "100nF", LIB + ":C_Disc_P5.08mm", [1, 2])
    sc.power("+5V", C1[0], C1[1] - 3.81, 0)
    sc.power("GND", C1[0], C1[1] + 3.81, 0)
    # alimentacao com flags
    fx = 330.0
    sc.power("+5V", fx, 160, 0); sc.power("+5V", fx, 160, 0, flag=True)
    sc.power("GND", fx, 175, 0); sc.power("GND", fx, 175, 0, flag=True)
    sc.nota("Pinos do plugue (esquerda/direita) = pinagem do TK3000 (UH%s). Soquete = pinagem do chip Apple IIe." % ("4" if chave == "MMU" else "6"), 30, 45, 2.2)
    sc.nota("Cada sinal liga o pino do plugue ao pino do soquete pelo MESMO nome de rotulo; GND e +5V pelos simbolos de alimentacao.", 30, 52, 1.8)
    if chave == "IOU":
        sc.nota("IOU: pino 2 do TK3000 e entrada extra (reset de power-on): sem ligacao. Pino 2 da Apple (LGR/TXT) vai ao pino 38 (GR) do TK3000; pino 16 da Apple sem ligacao.", 30, 59, 1.8)
    else:
        sc.nota("MMU: pino 37 do TK3000 (pulso de power-on) sem ligacao: a MMU da Apple faz isso internamente.", 30, 59, 1.8)
    sch = sc.gera(libs)

    # ---- PCB
    todos = {}
    def reg(n):
        if n and n not in todos:
            todos[n] = None
    for d in (plug, sock, nets_u1):
        for v in d.values():
            reg(v)
    reg("GND"); reg("+5V")
    nomes = sorted(todos)
    nets_id = {n: i + 1 for i, n in enumerate(nomes)}
    pcb = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pcb_head.txt")).read()
    pcb += "\t(net 0 \"\")\n" + "".join("\t(net %d \"%s\")\n" % (nets_id[n], n) for n in nomes)
    pcb += pcb_fp("DIP40_Plug", "J1", "TK3000_%s_PLUG" % chave, (25, 25), plug, nets_id)
    pcb += pcb_fp("DIP40_Socket", "J2", "APPLE_%s_SOCKET" % chave, (70, 25), sock, nets_id)
    if b["hc08"]:
        pcb += pcb_fp("DIP-14_W7.62mm", "U1", "74HC08", (51.6, 32), nets_u1, nets_id)
        pcb += pcb_fp("C_Disc_P5.08mm", "C1", "100nF", (49.5, 56), {1: "+5V", 2: "GND"}, nets_id)
    else:
        pcb += pcb_fp("C_Disc_P5.08mm", "C1", "100nF", (49.5, 56), {1: "+5V", 2: "GND"}, nets_id)
    ex0, ey0, ex1, ey1 = 15, 15, 95, 80
    pcb += ("\t(gr_rect\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(stroke (width 0.1) (type solid))\n\t\t(fill no)\n\t\t(layer \"Edge.Cuts\")\n\t\t(uuid \"%s\")\n\t)\n"
            % (ex0, ey0, ex1, ey1, U("edge", chave)))
    def gt(txt, x, y, lay="F.SilkS", tam=1.0, mir=False):
        return ("\t(gr_text \"%s\"\n\t\t(at %g %g 0)\n\t\t(layer \"%s\")\n\t\t(uuid \"%s\")\n\t\t(effects (font (size %g %g) (thickness 0.15))%s)\n\t)\n"
                % (txt, x, y, lay, U("gt", txt, x, y), tam, tam, " (justify mirror)" if mir else ""))
    pcb += gt("%s TK3000 -> Apple IIe %s" % (chave, VER), 55, 17.5)
    pcb += gt("PLUGUE TK3000 (pino 1 em cima)", 33, 77, tam=0.9)
    pcb += gt("SOQUETE APPLE IIe", 78, 77, tam=0.9)
    pcb += gt("Tabajara Labs - NAO TESTADO", 55, 78.5, "B.SilkS", 0.8, True)
    pcb += ")\n"

    # ---- arquivos
    d = os.path.join(destino, nome)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, nome + ".kicad_sch"), "w", encoding="utf-8").write(sch)
    open(os.path.join(d, nome + ".kicad_pcb"), "w", encoding="utf-8").write(pcb)
    pro = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "modelo.kicad_pro")).read().replace("@NOME@", nome)
    open(os.path.join(d, nome + ".kicad_pro"), "w", encoding="utf-8").write(pro)
    open(os.path.join(d, "fp-lib-table"), "w", encoding="utf-8").write(
        "(fp_lib_table\n\t(version 7)\n\t(lib (name \"%s\")(type \"KiCad\")(uri \"${KIPRJMOD}/../lib/%s.pretty\")(options \"\")(descr \"Adaptadoras TK3000\"))\n)\n" % (LIB, LIB))
    open(os.path.join(d, "sym-lib-table"), "w", encoding="utf-8").write(
        "(sym_lib_table\n\t(version 7)\n\t(lib (name \"%s\")(type \"KiCad\")(uri \"${KIPRJMOD}/../lib/%s.kicad_sym\")(options \"\")(descr \"Adaptadoras TK3000\"))\n)\n" % (LIB, LIB))
    return (s_plug, plug_names, s_sock, sock_names, b)


def main():
    lib = os.path.join(OUT, "lib")
    os.makedirs(os.path.join(lib, LIB + ".pretty"), exist_ok=True)
    for nm in ("DIP40_Plug", "DIP40_Socket", "DIP-14_W7.62mm", "C_Disc_P5.08mm"):
        open(os.path.join(lib, LIB + ".pretty", nm + ".kicad_mod"), "w", encoding="utf-8").write(mod_file(nm))
    sym = "(kicad_symbol_lib\n\t(version 20251024)\n\t(generator \"tabalabs_gen\")\n\t(generator_version \"10.0\")\n"
    for ch in BOARDS:
        info = montar_placa(ch, OUT)
        sym += sym_dip40(info[0], "J", info[1], LIB + ":DIP40_Plug", "Plugue no soquete do %s do TK3000" % ch)
        sym += sym_dip40(info[2], "J", info[3], LIB + ":DIP40_Socket", "Soquete para o %s do Apple IIe" % ch)
    sym += sym_hc08() + sym_c() + ")\n"
    open(os.path.join(lib, LIB + ".kicad_sym"), "w", encoding="utf-8").write(sym)
    print("ok")


main()
