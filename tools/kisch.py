"""kisch.py - write KiCad 7.0 schematics (.kicad_sch, version 20230121) from a short Python script.

    from kisch import Sch
    s = Sch("My circuit")
    s.place("Device:R", "R1", "1k", 63.5, 50.8, rot=90)
    s.connect("V1.1", "R1.1")
    s.save("out_dir", "name")          # writes name.kicad_sch + name.kicad_pro

Coordinates are millimetres, schematic frame (x right, y DOWN). Symbol origins go on the
2.54 mm grid. Pin numbers are the numbers in the symbol ("1", "2", ...).
"""
import json
import math
import os
import re
import uuid as _uuid

SYMDIR = "/usr/share/kicad/symbols"


# ---------------------------------------------------------------- s-expressions
class Q(str):
    """A quoted string in an s-expression."""


def _tokenize(text):
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c in " \t\r\n":
            i += 1
        elif c in "()":
            yield c
            i += 1
        elif c == '"':
            j = i + 1
            while text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            yield Q(text[i + 1:j])
            i = j + 1
        else:
            j = i
            while j < n and text[j] not in ' \t\r\n()"':
                j += 1
            yield text[i:j]
            i = j


def parse(text):
    stack, cur = [], []
    for t in _tokenize(text):
        if t == "(":
            stack.append(cur)
            cur = []
        elif t == ")":
            done, cur = cur, stack.pop()
            cur.append(done)
        else:
            cur.append(t)
    return cur[0]


def dump(node, ind=0):
    if isinstance(node, Q):
        return '"%s"' % node
    if isinstance(node, str):
        return node
    first_list = next((i for i, c in enumerate(node) if isinstance(c, list)), None)
    # a node with no sublists, or with a plain word after a sublist (e.g. (pin_names (offset 1) hide)),
    # goes on one line so the order is kept
    if first_list is None or any(not isinstance(c, list) for c in node[first_list:]):
        return "(" + " ".join(dump(c) for c in node) + ")"
    pad = "  " * (ind + 1)
    head = " ".join(dump(c) for c in node if not isinstance(c, list))
    body = "".join("\n" + pad + dump(c, ind + 1) for c in node if isinstance(c, list))
    # keep scalar items before sublists (true for all KiCad nodes we emit)
    return "(" + head + body + "\n" + "  " * ind + ")"


_cache = {}


def _load_lib(lib):
    if lib not in _cache:
        path = os.path.join(SYMDIR, lib + ".kicad_sym")
        with open(path, encoding="utf-8") as f:
            _cache[lib] = parse(f.read())
    return _cache[lib]


def _find_symbol(lib, name):
    for n in _load_lib(lib):
        if isinstance(n, list) and n and n[0] == "symbol" and n[1] == name:
            return n
    raise KeyError("symbol %s:%s not found in %s" % (lib, name, SYMDIR))


def _resolve(lib, name):
    """Return the symbol tree with `extends` flattened, named `name` (unprefixed)."""
    sym = _find_symbol(lib, name)
    ext = [c for c in sym if isinstance(c, list) and c and c[0] == "extends"]
    if not ext:
        return sym
    parent = _resolve(lib, ext[0][1])
    pname = parent[1]
    out = [parent[0], Q(name)]
    for c in parent[2:]:
        if isinstance(c, list) and c[0] == "symbol":
            c = [c[0], Q(name + str(c[1])[len(pname):])] + c[2:]
        out.append(c)
    # override properties from the child
    for c in sym[2:]:
        if isinstance(c, list) and c[0] == "property":
            for k, o in enumerate(out):
                if isinstance(o, list) and o[0] == "property" and o[1] == c[1]:
                    out[k] = c
                    break
            else:
                out.append(c)
    return out


def _sub(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


def _uid():
    return str(_uuid.uuid4())


def _r(v):
    return round(v + 0.0, 4)


def _fmt(v):
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ---------------------------------------------------------------- schematic
class Sch:
    def __init__(self, title="", paper="A4"):
        self.title = title
        self.paper = paper
        self.root = _uid()
        self.libsyms = {}      # "Lib:Name" -> tree
        self.parts = {}        # ref -> dict
        self.order = []
        self.wires = []        # [(x1,y1,x2,y2)]
        self.labels = []
        self.texts = []
        self._pwr = 0

    # --- symbols
    def place(self, lib_id, ref, value, x, y, rot=0, mirror=None, fields=None, unit=1):
        lib, name = lib_id.split(":")
        full = lib + ":" + name
        if full not in self.libsyms:
            t = _resolve(lib, name)
            self.libsyms[full] = [t[0], Q(full)] + t[2:]
        tree = self.libsyms[full]
        if ref == "#PWR" or ref.endswith("?") and ref.startswith("#"):
            self._pwr += 1
            ref = "#PWR%02d" % self._pwr
        pins = {}
        for sub in _sub(tree, "symbol"):
            m = re.search(r"_(\d+)_(\d+)$", str(sub[1]))
            u, st = int(m.group(1)), int(m.group(2))
            if u in (0, unit) and st in (0, 1):
                for p in _sub(sub, "pin"):
                    at = _sub(p, "at")[0]
                    num = str(_sub(p, "number")[0][1])
                    pins[num] = (float(at[1]), float(at[2]))
        part = dict(lib_id=full, ref=ref, value=str(value), x=x, y=y, rot=rot % 360,
                    mirror=mirror, fields=dict(fields or {}), unit=unit, pins=pins, tree=tree)
        self.parts[ref] = part
        self.order.append(ref)
        return ref

    def _xf(self, part, lx, ly):
        a = math.radians(part["rot"])
        rx = lx * math.cos(a) - ly * math.sin(a)
        ry = lx * math.sin(a) + ly * math.cos(a)
        if part["mirror"] == "x":
            ry = -ry
        elif part["mirror"] == "y":
            rx = -rx
        return _r(part["x"] + rx), _r(part["y"] - ry)

    def pin_xy(self, ref, pin):
        p = self.parts[ref]
        lx, ly = p["pins"][str(pin)]
        return self._xf(p, lx, ly)

    def _pt(self, p):
        if isinstance(p, str):
            ref, pin = p.rsplit(".", 1)
            return self.pin_xy(ref, pin)
        return (_r(p[0]), _r(p[1]))

    # --- wires etc.
    def wire(self, pts):
        pts = [self._pt(p) for p in pts]
        for a, b in zip(pts, pts[1:]):
            if a != b:
                self.wires.append((a[0], a[1], b[0], b[1]))

    def connect(self, a, b, via="hv"):
        """Orthogonal route from a to b. via='hv' goes horizontal first, 'vh' vertical first.
        A point may be 'R1.2' or (x, y)."""
        (x1, y1), (x2, y2) = self._pt(a), self._pt(b)
        if x1 == x2 or y1 == y2:
            self.wire([(x1, y1), (x2, y2)])
        elif via == "hv":
            self.wire([(x1, y1), (x2, y1), (x2, y2)])
        else:
            self.wire([(x1, y1), (x1, y2), (x2, y2)])

    def label(self, name, x, y=None, rot=0):
        if y is None:
            x, y = self._pt(x)
        self.labels.append((name, x, y, rot))

    def text(self, s, x, y, size=1.27):
        self.texts.append((s, x, y, size))

    # --- output
    def _split_at_pins(self):
        """KiCad does not connect a pin that sits in the middle of a wire: split the wire there."""
        pins = {self.pin_xy(p["ref"], n) for p in self.parts.values() for n in p["pins"]}
        for w in self.wires:                    # a wire end that meets the middle of another wire also splits it
            pins.add((w[0], w[1])); pins.add((w[2], w[3]))
        out = []
        for x1, y1, x2, y2 in self.wires:
            cuts = [pt for pt in pins
                    if (x1 == x2 == pt[0] and min(y1, y2) < pt[1] < max(y1, y2))
                    or (y1 == y2 == pt[1] and min(x1, x2) < pt[0] < max(x1, x2))]
            cuts.sort(key=lambda pt: abs(pt[0] - x1) + abs(pt[1] - y1))
            seq = [(x1, y1)] + cuts + [(x2, y2)]
            out += [a + b for a, b in zip(seq, seq[1:])]
        self.wires = out

    def _junctions(self):
        cnt = {}
        for w in self.wires:
            for pt in ((w[0], w[1]), (w[2], w[3])):
                cnt[pt] = cnt.get(pt, 0) + 1
        for p in self.parts.values():
            for num in p["pins"]:
                pt = self.pin_xy(p["ref"], num)
                if not p["ref"].startswith("#") or True:
                    cnt[pt] = cnt.get(pt, 0) + 1
        out = set()
        for pt, c in cnt.items():
            if c >= 3:
                out.add(pt)
        for w in self.wires:               # endpoint or pin landing on the middle of a wire
            x1, y1, x2, y2 = w
            for pt in cnt:
                if pt in ((x1, y1), (x2, y2)):
                    continue
                if x1 == x2 == pt[0] and min(y1, y2) < pt[1] < max(y1, y2):
                    out.add(pt)
                if y1 == y2 == pt[1] and min(x1, x2) < pt[0] < max(x1, x2):
                    out.add(pt)
        return sorted(out)

    def _extent(self, part):
        """Half-sizes (hx, hy) of the drawn body in schematic orientation."""
        xs, ys = [], []

        def walk(n):
            if isinstance(n, list):
                if n and n[0] == "xy":
                    xs.append(float(n[1])); ys.append(float(n[2]))
                elif n and n[0] in ("rectangle",):
                    for k in ("start", "end"):
                        s = _sub(n, k)[0]; xs.append(float(s[1])); ys.append(float(s[2]))
                elif n and n[0] == "circle":
                    c = _sub(n, "center")[0]; r = float(_sub(n, "radius")[0][1])
                    xs.extend([float(c[1]) - r, float(c[1]) + r]); ys.extend([float(c[2]) - r, float(c[2]) + r])
                else:
                    for c in n:
                        walk(c)
        walk([s for s in part["tree"] if isinstance(s, list) and s[0] == "symbol"])
        for lx, ly in part["pins"].values():
            xs.append(lx); ys.append(ly)
        pts = [self._xf(dict(part, x=0, y=0), x, y) for x in (min(xs), max(xs)) for y in (min(ys), max(ys))]
        return max(abs(p[0]) for p in pts), max(abs(p[1]) for p in pts)

    def _part_text(self, p):
        lx = _sub(p["tree"], "property")
        libprops = {str(pr[1]): pr for pr in lx}
        x, y = p["x"], p["y"]
        out = []
        hx, hy = self._extent(p)
        horiz = hx > hy + 0.01
        # KiCad 7 stores property angles relative to the symbol: a 90/270 symbol needs 90 for upright text
        ta = 90 if p["rot"] in (90, 270) else 0
        power = p["ref"].startswith("#")
        props = []  # (name, value, at(x,y,ang), hidden, justify)
        # reference / value placement
        if power:
            vp = _sub(libprops["Value"], "at")[0]
            vx, vy = self._xf(p, float(vp[1]), float(vp[2]))
            props.append(("Reference", p["ref"], (x, y, 0), True, None))
            props.append(("Value", p["value"], (vx, vy, 0), p["lib_id"] == "Simulation_SPICE:0", None))
        elif horiz:
            props.append(("Reference", p["ref"], (x, y - hy - 1.27, ta), False, None))
            props.append(("Value", p["value"], (x, y + hy + 1.27, ta), False, None))
        else:
            props.append(("Reference", p["ref"], (x + hx + 1.27, y - 1.27, ta), False, "left"))
            props.append(("Value", p["value"], (x + hx + 1.27, y + 1.27, ta), False, "left"))
        done = {"Reference", "Value"}
        for name, pr in libprops.items():
            if name in done or name.startswith("ki_"):
                continue
            val = p["fields"].pop(name, str(pr[2]))
            hidden = "hide" in dump(pr)
            props.append((name, val, (x, y, 0), hidden or name in ("Footprint", "Datasheet") or name.startswith("Sim."), None))
            done.add(name)
        for name, val in p["fields"].items():
            props.append((name, str(val), (x, y, 0), True, None))
        for name, val, (px, py, ang), hidden, just in props:
            eff = "(effects (font (size 1.27 1.27))%s%s)" % (
                " (justify %s)" % just if just else "", " hide" if hidden else "")
            out.append('    (property "%s" "%s" (at %s %s %s) %s)' % (name, val, _fmt(px), _fmt(py), ang, eff))
        return out

    def save(self, directory, name):
        os.makedirs(directory, exist_ok=True)
        self._split_at_pins()
        L = []
        L.append('(kicad_sch (version 20230121) (generator eeschema)\n')
        L.append('  (uuid %s)\n' % self.root)
        L.append('  (paper "%s")\n' % self.paper)
        L.append('  (title_block (title "%s"))\n' % self.title)
        L.append('  (lib_symbols')
        for t in self.libsyms.values():
            L.append("    " + dump(t, 2))
        L.append('  )\n')
        for j in self._junctions():
            L.append('  (junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid %s))' % (_fmt(j[0]), _fmt(j[1]), _uid()))
        for w in self.wires:
            L.append('  (wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid %s))'
                     % (_fmt(w[0]), _fmt(w[1]), _fmt(w[2]), _fmt(w[3]), _uid()))
        for nm, x, y, rot in self.labels:
            L.append('  (label "%s" (at %s %s %s) (fields_autoplaced)\n    (effects (font (size 1.27 1.27)) (justify left bottom))\n    (uuid %s))'
                     % (nm, _fmt(x), _fmt(y), rot, _uid()))
        for s, x, y, size in self.texts:
            L.append('  (text "%s" (at %s %s 0)\n    (effects (font (size %s %s)) (justify left bottom))\n    (uuid %s))'
                     % (s.replace('"', "'"), _fmt(x), _fmt(y), _fmt(size), _fmt(size), _uid()))
        for ref in self.order:
            p = self.parts[ref]
            mir = " (mirror %s)" % p["mirror"] if p["mirror"] else ""
            L.append('  (symbol (lib_id "%s") (at %s %s %d)%s (unit %d)\n    (in_bom %s) (on_board %s) (dnp no)\n    (uuid %s)'
                     % (p["lib_id"], _fmt(p["x"]), _fmt(p["y"]), p["rot"], mir, p["unit"],
                        "no" if ref.startswith("#") else "yes", "no" if ref.startswith("#") else "yes", _uid()))
            L.extend(self._part_text(p))
            for num in p["pins"]:
                L.append('    (pin "%s" (uuid %s))' % (num, _uid()))
            L.append('    (instances (project "%s" (path "/%s" (reference "%s") (unit %d))))\n  )'
                     % (name, self.root, ref, p["unit"]))
        L.append('  (sheet_instances (path "/" (page "1")))')
        L.append(')\n')
        sch = os.path.join(directory, name + ".kicad_sch")
        with open(sch, "w", encoding="utf-8") as f:
            f.write("\n".join(L))
        pro = {"meta": {"filename": name + ".kicad_pro", "version": 1},
               "sheets": [[self.root, "Root"]], "text_variables": {}}
        with open(os.path.join(directory, name + ".kicad_pro"), "w") as f:
            json.dump(pro, f, indent=2)
        return sch
