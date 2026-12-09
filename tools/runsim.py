#!/usr/bin/env python3
"""Run a KiCad schematic through ngspice (libngspice via ctypes), no ngspice program needed.

  python3 tools/runsim.py file.kicad_sch [--analysis ".tran 10u 10m"] [--vec "v(out)" "i(v1)" "@r1[p]"]
                          [--csv out.csv] [--png out.png --title "..."] [--print]
"""
import argparse
import ctypes as C
import os
import re
import subprocess
import sys
import tempfile

LIB = "/lib/x86_64-linux-gnu/libngspice.so.0"


class NgComplex(C.Structure):
    _fields_ = [("re", C.c_double), ("im", C.c_double)]


class VecInfo(C.Structure):
    _fields_ = [("name", C.c_char_p), ("type", C.c_int), ("flags", C.c_short),
                ("real", C.POINTER(C.c_double)), ("comp", C.POINTER(NgComplex)), ("length", C.c_int)]


def make_netlist(sch, analysis):
    cir = tempfile.mktemp(suffix=".cir")
    r = subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "spice", "-o", cir, sch],
                       capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(cir):
        sys.exit("kicad-cli netlist export failed:\n" + r.stdout + r.stderr)
    lines = [l.rstrip("\n") for l in open(cir)]
    os.unlink(cir)
    lines = [l for l in lines if l.strip().lower() != ".end"]
    ana = re.compile(r"^\s*\.(op|tran|ac|dc|noise|tf|sens|pz|disto)\b", re.I)
    if analysis:
        lines = [l for l in lines if not ana.match(l)] + [analysis]
    elif not any(ana.match(l) for l in lines):
        lines.append(".op")
    return lines + [".end"]


class Ng:
    def __init__(self):
        self.lib = C.CDLL(LIB)
        self.out = []
        P = C.CFUNCTYPE
        self._cbs = (
            P(C.c_int, C.c_char_p, C.c_int, C.c_void_p)(self._send_char),
            P(C.c_int, C.c_char_p, C.c_int, C.c_void_p)(lambda s, i, u: 0),
            P(C.c_int, C.c_int, C.c_bool, C.c_bool, C.c_int, C.c_void_p)(lambda a, b, c, d, e: 0),
            P(C.c_int, C.c_void_p, C.c_int, C.c_int, C.c_void_p)(lambda a, b, c, d: 0),
            P(C.c_int, C.c_void_p, C.c_int, C.c_void_p)(lambda a, b, c: 0),
            P(C.c_int, C.c_bool, C.c_int, C.c_void_p)(lambda a, b, c: 0),
        )
        self.lib.ngSpice_Init(*self._cbs, None)
        self.lib.ngSpice_CurPlot.restype = C.c_char_p
        self.lib.ngSpice_AllVecs.restype = C.POINTER(C.c_char_p)
        self.lib.ngSpice_AllVecs.argtypes = [C.c_char_p]
        self.lib.ngGet_Vec_Info.restype = C.POINTER(VecInfo)
        self.lib.ngGet_Vec_Info.argtypes = [C.c_char_p]

    def _send_char(self, s, _id, _u):
        self.out.append(s.decode(errors="replace"))
        return 0

    def cmd(self, c):
        return self.lib.ngSpice_Command(c.encode())

    def load(self, lines):
        arr = (C.c_char_p * (len(lines) + 1))(*[l.encode() for l in lines], None)
        return self.lib.ngSpice_Circ(arr)

    def errors(self):
        return [l for l in self.out if re.search(r"error|fatal|can't|cannot|unknown|no such", l, re.I)
                and not l.startswith("stdout Note")]

    def vec(self, name):
        p = self.lib.ngGet_Vec_Info(name.encode())
        if not p:
            return None
        v = p.contents
        n = v.length
        if v.real:
            return [v.real[i] for i in range(n)]
        return [complex(v.comp[i].re, v.comp[i].im) for i in range(n)]

    def allvecs(self):
        plot = self.lib.ngSpice_CurPlot()
        p = self.lib.ngSpice_AllVecs(plot)
        names, i = [], 0
        while p and p[i]:
            names.append(p[i].decode())
            i += 1
        return plot.decode(), names


def resolve(ng, want, avail):
    """Map a user vector name (v(out), i(v1), @r1[p]) to the name ngspice stored."""
    w = want.strip().lower()
    cands = [w]
    m = re.fullmatch(r"v\((.+)\)", w)
    if m:
        n = m.group(1)
        cands += [n, "/" + n, "v(/" + n + ")"] if not n.startswith("/") else [n]
    m = re.fullmatch(r"i\((.+)\)", w)
    if m:
        cands += [m.group(1) + "#branch"]
    for c in cands:
        if c in avail:
            return c
    for c in cands:
        if ng.vec(c) is not None:
            return c
    return None


def fmt(x):
    if isinstance(x, complex):
        return "%.6g%+.6gj" % (x.real, x.imag)
    return "%.6g" % x


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sch")
    ap.add_argument("--analysis")
    ap.add_argument("--vec", nargs="*", default=[])
    ap.add_argument("--csv")
    ap.add_argument("--png")
    ap.add_argument("--title", default="")
    ap.add_argument("--print", action="store_true", dest="do_print")
    a = ap.parse_args()

    lines = make_netlist(a.sch, a.analysis)
    ng = Ng()
    if ng.load(lines) != 0:
        sys.exit("ngspice could not load the netlist:\n" + "".join(ng.out) + "\nnetlist was:\n" + "\n".join(lines))
    extra = [v.lower() for v in a.vec if v.strip().startswith("@")]
    ng.cmd("save all " + " ".join(extra) if extra else "save all")
    ng.out.clear()
    ng.cmd("run")
    plot, names = ng.allvecs()
    errs = ng.errors()
    if errs or not names or plot.endswith("const"):
        sys.exit("ngspice failed:\n" + "".join(ng.out))
    avail = set(names) | set(extra)

    scale = next((n for n in ("time", "frequency", "v-sweep", "i-sweep") if n in names), None)
    want = a.vec if a.vec else [n for n in names if n != scale]
    chosen = []
    for w in want:
        r = resolve(ng, w, avail)
        if r is None:
            sys.exit("vector %r not found. Available: %s" % (w, ", ".join(sorted(names))))
        chosen.append((w, r))
    data = {w: ng.vec(r) for w, r in chosen}

    if a.do_print or not (a.csv or a.png):
        print("plot %s, %d point(s)" % (plot, len(next(iter(data.values()), []))))
        for w, r in chosen:
            d = data[w]
            print("%-16s = %s%s" % (r, fmt(d[-1]), "" if r == w.lower() else "   (asked for %s)" % w))
    if a.csv:
        import csv
        cols = ([scale] if scale else []) + [w for w, _ in chosen]
        series = ([ng.vec(scale)] if scale else []) + [data[w] for w, _ in chosen]
        with open(a.csv, "w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(cols)
            for row in zip(*series):
                wr.writerow([fmt(x) for x in row])
        print("wrote", a.csv)
    if a.png:
        if not scale:
            print("PNG skipped: an .op analysis has no x axis (use --analysis '.tran ...')")
        else:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            plt.rcParams.update({"font.size": 13})
            x = ng.vec(scale)
            fig, ax = plt.subplots(figsize=(10, 5.5), dpi=130, facecolor="white")
            ax.set_facecolor("white")
            units = {"time": ("Time", "s"), "frequency": ("Frequency", "Hz")}
            for w, r in chosen:
                y = data[w]
                lab = r
                if isinstance(y[0], complex):
                    y = [abs(v) for v in y]
                    lab += " (magnitude)"
                ax.plot(x if not isinstance(x[0], complex) else [v.real for v in x], y, lw=2, label=lab)
            xl, xu = units.get(scale, (scale, "V"))
            ax.set_xlabel("%s (%s)" % (xl, xu))
            ax.set_ylabel("Voltage (V) / current (A) / power (W)")
            if scale == "frequency":
                ax.set_xscale("log")
            ax.grid(True, alpha=0.4)
            ax.legend()
            ax.set_title(a.title or os.path.basename(a.sch))
            fig.tight_layout()
            fig.savefig(a.png, facecolor="white")
            print("wrote", a.png)


if __name__ == "__main__":
    main()
