#!/usr/bin/env python3
"""Export the thesis abstract and chapters as plain prose that matches the compiled PDF.

pandoc alone drops natbib citations, renders \\gls{} as the bare key and
cannot number \\Cref{}. This script resolves all three from the build
artifacts before calling pandoc, so the text reads exactly as in main.pdf:

  citations    <- main.bbl                  (natbib/plainnat labels, e.g. "Nauen et al. [2025a]")
  cross-refs   <- *.aux label maps          (cleveref numbering, e.g. "Figure 5.1", "Equation (4.3)")
  acronyms     <- frontmatter/acronyms.tex  (long-short on first use, short form afterwards)
  math macros  <- \\DeclareMathOperator in main.tex

Figure and table captions are kept as their own paragraphs ("Figure 5.1: ..."),
while the figure/table bodies, equations and listings are removed, so no axis
label or table cell leaks into the prose. --no-captions drops the captions too.
Each paragraph is written as ONE line (no hard wrapping).
The abstract (Abstract and Zusammenfassung) goes to abstract.txt, ahead of the
chapters in reading order.
The .tex sources are never modified.

Requires pandoc and a completed build (run `latexmk -pdf main.tex` first so
main.bbl and the .aux files exist).

usage: extract_prose.py [--no-captions] [--by-section] [--plan N] [--out DIR]

--plan N groups the per-section files into batches of at most N words, in
reading order, so a long chapter can be proofread in pieces.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

CREF_NAMES = {"chapter": ("Chapter", "Chapters"), "section": ("Section", "Sections"),
              "subsection": ("Section", "Sections"), "subsubsection": ("Section", "Sections"),
              "figure": ("Figure", "Figures"), "table": ("Table", "Tables"),
              "equation": ("Equation", "Equations"), "lstlisting": ("Listing", "Listings"),
              "appendix": ("Appendix", "Appendices")}
PREFIX_TYPES = {"chap": "chapter", "sec": "section", "subsec": "subsection", "fig": "figure",
                "tab": "table", "eq": "equation", "lst": "lstlisting"}
FLOAT_ENVS = ["table*", "table", "figure*", "figure", "equation*", "equation",
              "align*", "align", "lstlisting"]


# ----------------------------------------------------------------- inputs

def prose_files(root):
    main = (root / "main.tex").read_text()
    return [root / (m.group(1) + ".tex") for m in
            re.finditer(r'^\s*\\include\{(frontmatter/abstract|chapters/[^}]+?)(?:\.tex)?\}', main, re.M)]


def load_acronyms(root):
    acr = {}
    for m in re.finditer(r'\\newacronym(?:\[([^\]]*)\])?\{(\w+)\}\{([^}]*)\}\{([^}]*)\}',
                         (root / "frontmatter/acronyms.tex").read_text()):
        opts, key, short, long = m.groups()
        d = {"short": short, "long": long, "shortpl": short + "s", "longpl": long + "s"}
        for kv in (opts or "").split(","):
            if "=" in kv:
                k, v = (s.strip().strip("{}") for s in kv.split("=", 1))
                d.update({"plural": {"shortpl": v}, "shortplural": {"shortpl": v},
                          "longplural": {"longpl": v}}.get(k, {}))
        acr[key] = d
    return acr


def load_labels(root):
    nums, types = {}, {}
    for aux in list(root.glob("*.aux")) + list(root.glob("*/*.aux")):
        txt = aux.read_text(errors="ignore")
        for m in re.finditer(r'\\newlabel\{([^}@]+)\}\{\{([^}]*)\}\{[^}]*\}', txt):
            nums[m.group(1)] = m.group(2)
        for m in re.finditer(r'\\newlabel\{([^}]+)@cref\}\{\{\[([a-zA-Z]+)\]', txt):
            types[m.group(1)] = m.group(2)
    return nums, types


def load_bbl(root):
    cites = {}
    for m in re.finditer(r'\\bibitem\[(.*?)\((.*?)\).*?\]\{([^}]+)\}', (root / "main.bbl").read_text()):
        short, year, key = m.groups()
        year = re.sub(r'\{\\natexlab\{(\w)\}\}', r'\1', year)
        cites[key] = (short.replace("~", " ").strip(), year.strip())
    return cites


def load_math_ops(root):
    return dict(re.findall(r'\\DeclareMathOperator\*?\{\\(\w+)\}\{([^}]*)\}', (root / "main.tex").read_text()))


# ------------------------------------------------------------ resolution

def strip_comments(tex):
    tex = re.sub(r'\\begin\{comment\}.*?\\end\{comment\}', '', tex, flags=re.S)
    return re.sub(r'(?<!\\)%.*', '', tex)


def expand_math_ops(tex, ops):
    for name, text in ops.items():
        tex = re.sub(r'\\' + name + r'(?![A-Za-z])', text, tex)
    return tex


GLS_RE = re.compile(r'\\(Glspl|glspl|Gls|gls|glsentrylongpl|glsentrylong|glsentryshortpl|glsentryshort'
                    r'|glsentryfull|acrshortpl|acrshort|acrlongpl|acrlong|acrfull)\{(\w+)\}')


def resolve_gls(tex, acr, used):
    """glossaries long-short style: 'Long (SHORT)' on first use, 'SHORT' afterwards."""
    def rep(m):
        cmd, key = m.groups()
        a = acr.get(key)
        if a is None:
            return m.group(0)
        pl = cmd.endswith("pl")
        if cmd.lower() in ("gls", "glspl"):
            if key in used:
                out = a["shortpl" if pl else "short"]
            else:
                used.add(key)
                out = f'{a["longpl" if pl else "long"]} ({a["shortpl" if pl else "short"]})'
            return out[0].upper() + out[1:] if cmd[0] == "G" else out
        if cmd in ("glsentryfull", "acrfull"):
            return f'{a["long"]} ({a["short"]})'
        return a[("long" if "long" in cmd else "short") + ("pl" if pl else "")]
    return GLS_RE.sub(rep, tex)


CITE_RE = re.compile(r'\\cite(t|p|alp|alt|author|year|yearpar)?\*?(?:\[([^\]]*)\])?(?:\[([^\]]*)\])?\{([^}]+)\}')


def resolve_cites(tex, cites):
    """natbib plainnat: \\citet -> 'A et al. [2017]', \\citep -> '[A et al., 2017, B et al., 2018]'."""
    def rep(m):
        kind, pre, post, keys = m.groups()
        ents = [cites.get(k.strip(), (f"??{k.strip()}", "????")) for k in keys.split(",")]
        if pre is not None and post is None:
            pre, post = None, pre
        pre = (pre + " ") if pre else ""
        post = (", " + post) if post else ""
        if kind in ("t", "alt"):
            return ", ".join(f"{s} [{y}]" for s, y in ents)
        if kind == "author":
            return ", ".join(s for s, _ in ents)
        if kind == "year":
            return ", ".join(y for _, y in ents)
        if kind == "yearpar":
            return "[" + ", ".join(y for _, y in ents) + "]"
        body = pre + ", ".join(f"{s}, {y}" for s, y in ents) + post
        return body if kind == "alp" else "[" + body + "]"
    return CITE_RE.sub(rep, tex)


def _andlist(items):
    """cleveref default list style: 'A and B', 'A, B and C'."""
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def resolve_crefs(tex, nums, types):
    def rep(m):
        cmd, keys = m.group(1), [k.strip() for k in m.group(2).split(",")]
        if cmd == "ref":
            return ", ".join(nums.get(k, f"??{k}") for k in keys)
        groups, order = {}, []
        for k in keys:
            t = types.get(k) or PREFIX_TYPES.get(k.split(":")[0], "section")
            n = nums.get(k, f"??{k}")
            groups.setdefault(t, []) or order.append(t)
            groups[t].append(f"({n})" if t == "equation" else n)
        parts = [f'{CREF_NAMES.get(t, ("Section", "Sections"))[len(groups[t]) > 1]} {_andlist(groups[t])}'
                 for t in order]
        out = _andlist(parts)
        return out[0].lower() + out[1:] if cmd == "cref" else out
    return re.sub(r'\\(Cref|cref|ref)\{([^}]+)\}', rep, tex)


def _balanced(s, i):
    """s[i] == '{'; return (content, index after the matching '}')."""
    depth, j = 0, i
    while j < len(s):
        depth += {"{": 1, "}": -1}.get(s[j], 0)
        if depth == 0:
            return s[i + 1:j], j + 1
        j += 1
    return s[i + 1:], len(s)


def drop_floats(tex, nums, types, keep_captions):
    for env in FLOAT_ENVS:
        pat = re.compile(r'\\begin\{' + re.escape(env) + r'\}.*?\\end\{' + re.escape(env) + r'\}', re.S)

        def rep(m):
            if not keep_captions:
                return "\n\n"
            body = m.group(0)
            c, l = body.find(r"\caption{"), re.search(r'\\label\{([^}]+)\}', body)
            if c < 0:
                return "\n\n"
            cap, _ = _balanced(body, c + len(r"\caption"))
            if l:
                t = types.get(l.group(1)) or PREFIX_TYPES.get(l.group(1).split(":")[0], "figure")
                cap = f'{CREF_NAMES.get(t, ("Figure",))[0]} {nums.get(l.group(1), "?")}: ' + cap
            return "\n\n" + cap + "\n\n"
        tex = pat.sub(rep, tex)
    return tex


def to_plain(tex):
    """LaTeX -> plain text via pandoc; --wrap=none keeps every paragraph on one line."""
    r = subprocess.run(["pandoc", "-f", "latex", "-t", "plain", "--wrap=none"],
                       input=tex, text=True, capture_output=True)
    out = r.stdout.replace("\u00a0", " ")
    out = re.sub(r'[ \t]+\n', '\n', out)
    return re.sub(r'\n{3,}', '\n\n', out).strip() + "\n"


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip("-")[:40]


# ------------------------------------------------------------------ main

def main():
    root = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="proofreading", help="output directory, relative to the repo (default: proofreading)")
    ap.add_argument("--no-captions", dest="captions", action="store_false",
                    help="drop the figure/table captions (kept by default as 'Figure 5.1: ...' paragraphs)")
    ap.add_argument("--by-section", action="store_true", help="also write one file per \\section into <out>/sections/")
    ap.add_argument("--plan", type=int, metavar="N",
                    help="group the section files, in reading order, into batches of at most N words each - handy for proofreading a long chapter in pieces (implies --by-section)")
    a = ap.parse_args()
    if a.plan:
        a.by_section = True

    if shutil.which("pandoc") is None:
        sys.exit("pandoc not found on PATH")
    missing = [p for p in ("main.bbl", "main.aux", "frontmatter/acronyms.tex") if not (root / p).exists()]
    if missing:
        sys.exit(f"missing {', '.join(missing)} - run `latexmk -pdf main.tex` first (the script reads the build artifacts)")

    out = root / a.out
    out.mkdir(parents=True, exist_ok=True)
    sec_dir = out / "sections"
    if a.by_section:
        sec_dir.mkdir(exist_ok=True)

    acr, (nums, types), cites, ops = load_acronyms(root), load_labels(root), load_bbl(root), load_math_ops(root)
    used, report, plan = set(), [], []
    for f in prose_files(root):
        tex = expand_math_ops(strip_comments(f.read_text()), ops)
        tex = resolve_gls(tex, acr, used)        # before floats are cut: a first use may sit in a table
        tex = resolve_cites(tex, cites)
        tex = resolve_crefs(tex, nums, types)
        tex = drop_floats(tex, nums, types, a.captions)
        plain = to_plain(tex)
        (out / f"{f.stem}.txt").write_text(plain)
        leftovers = sorted(set(re.findall(r'\\[A-Za-z]+|\?\?[\w:-]+', plain)))
        report.append((f.stem, len(plain.split()), leftovers))
        if a.by_section:
            chunks = re.split(r'(?=\\section\*?\{)', tex)
            for i, ch in enumerate(chunks):
                m = re.match(r'\\section\*?\{([^}]*)\}', ch)
                title = m.group(1) if m else ("intro" if len(chunks) > 1 else "all")
                p = to_plain(ch)
                if len(p.split()) > 5:
                    name = f"{f.stem}__{i:02d}-{slug(title)}.txt"
                    (sec_dir / name).write_text(p)
                    plan.append((name, len(p.split())))

    print(f"{'file':32s} {'words':>6s}  unresolved")
    for stem, words, left in report:
        print(f"{stem:32s} {words:6d}  {' '.join(left) or '-'}")
    print(f"{'total':32s} {sum(w for _, w, _ in report):6d}")
    def rel(p):
        return p.relative_to(root) if p.is_relative_to(root) else p
    print(f"\nabstract and chapter files in {rel(out)}/" + (f", section files in {rel(sec_dir)}/" if a.by_section else ""))
    if a.plan:
        batches, cur, n = [], [], 0
        for name, w in plan:
            if cur and n + w > a.plan:
                batches.append((cur, n))
                cur, n = [], 0
            cur.append(f"{name} ({w})")
            n += w
        if cur:
            batches.append((cur, n))
        print(f"\nbatches of at most {a.plan} words ({len(batches)}):")
        for i, (files, n) in enumerate(batches, 1):
            print(f"  batch {i:2d} [{n:4d} w]  " + "  +  ".join(files))


if __name__ == "__main__":
    main()
