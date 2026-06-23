#!/usr/bin/env python3
"""
results_metaplotter_part2.py — Grouped apparent-rate plotter

- Lets you select rows via compound indices across the library (e.g., 2.4,2.5,4.1,...)
- Groups bars by user-supplied index groups; each group gets a color from a user list
- Supports hatched indices
- Optional alternative tick labels with '(subscript ...)' markers
- Plots apparent catalytic rate **magnitudes** with error bars showing **both caps**
- Saves PNG/PDF into results_metaplotter/data/
"""

import json
import re
from pathlib import Path
from datetime import datetime

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import is_color_like

# ----------------------------- Library paths ---------------------------------
LIBRARY_DIR = Path(__file__).resolve().parent / "data"
LIBRARY_DB = LIBRARY_DIR / "library_index.json"

REQUIRED_COLS = ["Title", "apparent_catalytic_rate", "apparent_catalytic_rate_std"]

# ----------------------------- Core helpers ----------------------------------
def ensure_library():
    LIBRARY_DIR.mkdir(parents=True, exist_ok=True)
    if not LIBRARY_DB.exists():
        with open(LIBRARY_DB, "w") as f:
            json.dump([], f)

def load_library_index():
    try:
        with open(LIBRARY_DB, "r") as f:
            data = json.load(f)
        if isinstance(data, list):
            return data
    except Exception:
        pass
    return []

def save_library_index(index_list):
    with open(LIBRARY_DB, "w") as f:
        json.dump(index_list, f, indent=2)

def discover_local_backeval_files():
    """
    Discover local back-eval CSVs as a fallback when library_index.json
    paths are stale (e.g., moved to a different machine/user path).
    """
    files = []
    for p in sorted(LIBRARY_DIR.glob("*_backeval_*.csv")):
        files.append(str(p.resolve()))
    return files

def list_library_basic():
    """
    Print (1-based) the full library in order, return list of paths (strings).
    No filtering; we allow selecting any file by compound indices.
    """
    ensure_library()
    index = load_library_index()
    if not index:
        print("[INFO] Library is empty.")
        return []
    print("\n[LIBRARY ENTRIES]")
    for i, p in enumerate(index, start=1):
        print(f"{i}. {Path(p).name}")
    return index

def _read_head_has_required(path: Path) -> bool:
    try:
        df = pd.read_csv(path, nrows=5)
        return all(c in df.columns for c in REQUIRED_COLS)
    except Exception:
        return False

def parse_compound_indices(s: str):
    """
    '2.4, 2.5, 4.1' -> [('2','4'), ('2','5'), ('4','1')]
    """
    out = []
    for tok in [t.strip() for t in s.split(",") if t.strip()]:
        if "." not in tok:
            print(f"[WARN] Skipping invalid compound index '{tok}' (expect like 2.4)")
            continue
        a, b = tok.split(".", 1)
        try:
            fi = int(a)
            ri = int(b)
            out.append((fi, ri))
        except ValueError:
            print(f"[WARN] Skipping invalid compound index '{tok}' (non-integer)")
    return out



def load_by_compound_indices(compound_indices):
    """
    Load selected rows across library files. Indices are 1-based file, 1-based row.
    Filters to files that contain REQUIRED_COLS.
    Returns a concatenated DataFrame in the order provided, numeric-coerced, with
    non-finite apparent rate rows dropped.
    """
    index = load_library_index()
    rows = []
    for (file_idx, row_idx) in compound_indices:
        fi = file_idx - 1
        ri = row_idx - 1
        if not (0 <= fi < len(index)):
            print(f"[WARN] File index {file_idx} out of range (1..{len(index)})")
            continue
        csv_path = Path(index[fi])
        if not _read_head_has_required(csv_path):
            print(f"[WARN] File lacks required columns; skipping: {csv_path.name}")
            continue
        try:
            df = pd.read_csv(csv_path)
        except Exception as e:
            print(f"[WARN] Failed to read {csv_path.name}: {e}")
            continue
        if not (0 <= ri < len(df)):
            print(f"[WARN] Row {row_idx} out of bounds for file {csv_path.name} (max {len(df)})")
            continue
        rows.append(df.iloc[ri])

    if not rows:
        return pd.DataFrame(columns=REQUIRED_COLS)

    out = pd.DataFrame(rows).reset_index(drop=True)

    # Coerce numerics (std NaNs -> 0 later)
    out["apparent_catalytic_rate"] = pd.to_numeric(out["apparent_catalytic_rate"], errors="coerce")
    if "apparent_catalytic_rate_std" in out.columns:
        out["apparent_catalytic_rate_std"] = pd.to_numeric(out["apparent_catalytic_rate_std"], errors="coerce")
    else:
        out["apparent_catalytic_rate_std"] = 0.0

    # Drop rows with non-finite rate (keep std even if NaN -> will be 0)
    mask = np.isfinite(out["apparent_catalytic_rate"].to_numpy())
    dropped = (~mask).sum()
    if dropped:
        print(f"[INFO] Dropping {dropped} row(s) with non-finite apparent_catalytic_rate.")
    out = out.loc[mask].reset_index(drop=True)

    # Replace non-finite std with 0
    std = out["apparent_catalytic_rate_std"].to_numpy()
    std = np.nan_to_num(std, nan=0.0, posinf=0.0, neginf=0.0)
    out["apparent_catalytic_rate_std"] = std

    return out





# ----------------------------- Parsing utils ---------------------------------
def parse_group_input(input_str):
    """
    "[[0,1],[2,3],[4,5,6]]" -> list of lists
    """
    import ast
    try:
        grp = ast.literal_eval(input_str.strip())
        if not isinstance(grp, (list, tuple)):
            raise ValueError
        # Flatten check
        for g in grp:
            if not isinstance(g, (list, tuple)):
                raise ValueError
            for n in g:
                if not isinstance(n, int):
                    raise ValueError
        return [list(g) for g in grp]
    except Exception:
        print("[ERROR] Invalid group format. Use [[0,1],[2,3],[4,5,6]]")
        return None

def parse_index_list(input_str):
    """
    "[1,3,5]" -> [1,3,5]
    """
    import ast
    try:
        v = ast.literal_eval(input_str.strip())
        if not isinstance(v, (list, tuple)):
            raise ValueError
        out = [int(x) for x in v]
        return out
    except Exception:
        print("[ERROR] Invalid list format. Use like [1,3,5]")
        return None

def parse_color_series(s: str):
    """
    Accepts "['gray','blue']" or "gray, blue" or "gray blue"
    """
    if not s or not s.strip():
        return None
    raw = s.strip()
    if raw.startswith("[") and raw.endswith("]"):
        raw = raw[1:-1]
    parts = [p.strip().strip("'\"") for p in (raw.split(",") if "," in raw else raw.split())]
    parts = [p for p in parts if p]
    # Validate
    for c in parts:
        if not is_color_like(c):
            raise ValueError(f"Invalid color '{c}'")
    return parts

# ---- Single-file listing & loading ------------------------------------------
def list_eligible_files():
    """
    Print a contiguous 1..N list of files in the library that contain the required columns.
    Returns the list of path strings in printed order.
    """
    ensure_library()
    index = load_library_index()
    if not index:
        discovered = discover_local_backeval_files()
        if discovered:
            save_library_index(discovered)
            index = discovered

    # Filter dead paths from stale absolute entries, then persist the repair.
    living = [str(Path(p).resolve()) for p in index if Path(p).exists()]
    if living != index:
        save_library_index(living)
    index = living
    if not index:
        discovered = discover_local_backeval_files()
        if discovered:
            save_library_index(discovered)
            index = discovered
    eligible = []
    for p in index:
        path = Path(p)
        try:
            head = pd.read_csv(path, nrows=5)
            ok = all(c in head.columns for c in REQUIRED_COLS)
        except Exception:
            ok = False
        if ok:
            eligible.append(str(path))

    if not eligible:
        print("[INFO] No eligible files found (need columns: " + ", ".join(REQUIRED_COLS) + ").")
        return []

    print("\n[ELIGIBLE BACK-EVAL FILES]")
    for i, p in enumerate(eligible, start=1):
        print(f"{i}. {Path(p).name}")
    return eligible

def pick_file(paths):
    """Prompt user to pick 1..N; return path or None."""
    try:
        i = int(input("\nPick file number: ").strip())
        if 1 <= i <= len(paths):
            return paths[i-1]
        print("[ERROR] Invalid selection.")
    except ValueError:
        print("[ERROR] Please enter an integer.")
    return None

def load_csv_numeric(path_str: str) -> pd.DataFrame:
    """Load one CSV and coerce numerics; sanitize std."""
    df = pd.read_csv(path_str)
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Selected file missing required columns: {missing}")
    df["apparent_catalytic_rate"] = pd.to_numeric(df["apparent_catalytic_rate"], errors="coerce")
    if "apparent_catalytic_rate_std" in df.columns:
        df["apparent_catalytic_rate_std"] = pd.to_numeric(df["apparent_catalytic_rate_std"], errors="coerce")
    else:
        df["apparent_catalytic_rate_std"] = 0.0
    # Drop rows with non-finite rates; set bad std to 0
    mask = np.isfinite(df["apparent_catalytic_rate"].to_numpy())
    dropped = (~mask).sum()
    if dropped:
        print(f"[INFO] Dropping {dropped} row(s) with non-finite apparent_catalytic_rate.")
    df = df.loc[mask].reset_index(drop=True)
    df["apparent_catalytic_rate_std"] = np.nan_to_num(
        df["apparent_catalytic_rate_std"].to_numpy(), nan=0.0, posinf=0.0, neginf=0.0
    )
    return df

def pick_rows_in_file(df: pd.DataFrame) -> pd.DataFrame:
    """
    Show 0-based row list; let user type 'all' or '0,2,5' etc.
    Returns the selected slice of df (order preserved).
    """
    if df.empty:
        print("[ERROR] File has no usable rows after cleaning.")
        return df

    print("\n[ROWS IN FILE] (0-based indices)")
    for i, t in enumerate(df["Title"].fillna("Untitled").astype(str).tolist()):
        print(f"{i}: {t}")

    s = input("\nSelect rows to plot ('all' or comma list like 0,2,5): ").strip().lower()
    if s in ("all", ""):
        return df

    try:
        idxs = [int(x.strip()) for x in s.split(",") if x.strip() != ""]
        bad = [i for i in idxs if i < 0 or i >= len(df)]
        if bad:
            print(f"[WARN] Dropping out-of-range indices: {bad}")
        idxs = [i for i in idxs if 0 <= i < len(df)]
        if not idxs:
            print("[ERROR] No valid indices; aborting.")
            return pd.DataFrame(columns=df.columns)
        return df.iloc[idxs].reset_index(drop=True)
    except Exception as e:
        print(f"[ERROR] Bad input ({e}); aborting.")
        return pd.DataFrame(columns=df.columns)

# ---- Main -------------------------------------------------------------------
def main():
    ensure_library()
    print("\n[RESULTS META-PLOTTER • PART 2 — SINGLE FILE GROUPED]")

    # 1) Pick one back-eval file
    paths = list_eligible_files()
    if not paths:
        return
    sel = pick_file(paths)
    if not sel:
        return

    # 2) Load it; preview
    try:
        df = load_csv_numeric(sel)
    except Exception as e:
        print(f"[ERROR] Failed to load file: {e}")
        return

    print("\n[PREVIEW]")
    with pd.option_context("display.max_rows", None, "display.width", 120):
        print(df[["Title", "apparent_catalytic_rate", "apparent_catalytic_rate_std"]].to_string(index=True))

    # 3) Choose rows within this file
    df_sel = pick_rows_in_file(df)
    if df_sel.empty:
        return

    # 4) Groups/colors/hatches/labels
    print("\nDefine color groups over the SELECTED rows (0-based). Example: [[0,1],[2,3],[4,5]]")
    groups = parse_group_input(input("Color groups: ").strip())
    if groups is None:
        return

    print("\nOptional color series (comma/space). Leave blank for defaults. Example: gray, blue, cyan, red")
    try:
        colors = parse_color_series(input("Colors: ").strip())
    except ValueError as e:
        print(f"[ERROR] {e}")
        return

    print("\nOptional hatched indices (e.g. [1,3,5]). Leave blank for none.")
    hatch = input("Hatched indices: ").strip()
    hatched = parse_index_list(hatch) if hatch else []

    alt = maybe_get_alt_labels(df_sel)

    # 5) Plot
    plot_grouped_apparent(
        df=df_sel,
        color_groups=groups,
        hatched_indices=hatched,
        color_series=colors,
        alt_labels=alt,
    )




# --------------- Label helpers (subscripts via '(subscript ...)') ------------
def _to_math_subscripts(label: str, paren_mode: str = "known") -> str:
    r"""
    Convert '(subscript TEXT)' -> '$_{TEXT}$', with \mathrm{TEXT} for letters.
    Optionally convert bare parenthetical tokens into subscripts.
    """
    import re as _re

    # Handle explicit subscript directive
    def repl(m):
        raw = m.group(1).strip()
        if _re.search(r"[A-Za-z]", raw):
            safe = raw.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
            return r"$_{\mathrm{" + safe + r"}}$"
        else:
            return r"$_{" + raw + r"}$"

    label = _re.sub(r"\(subscript\s+([^)]+)\)", repl, label)

    if paren_mode == "all":
        # Convert any remaining parenthetical token like '(B)' or '(SiR)'.
        label = _re.sub(r"\(([^)]+)\)", repl, label)
    else:
        # Convert only known construct markers to subscripts.
        label = _re.sub(r"\((HCO|SiR|B)\)", r"$_{\1}$", label, flags=_re.IGNORECASE)
    return label

def build_labels(titles, alt):
    base = [str(t).replace("_", " ") for t in titles]
    paren_mode = "known"
    alt_values = alt
    if isinstance(alt, tuple) and len(alt) == 2:
        alt_values, paren_mode = alt

    if alt is None:
        return [_to_math_subscripts(x, paren_mode=paren_mode) for x in base]

    if isinstance(alt_values, list):
        if len(alt_values) != len(base):
            raise ValueError(f"alt_labels length {len(alt_values)} != n ({len(base)})")
        return [_to_math_subscripts(str(alt_values[i]) if alt_values[i] not in (None, "") else base[i], paren_mode=paren_mode) for i in range(len(base))]

    if isinstance(alt_values, dict):
        out = []
        for i, t in enumerate(titles):
            if i in alt_values:
                candidate = str(alt_values[i])
            elif t in alt_values:
                candidate = str(alt_values[t])
            else:
                candidate = base[i]
            out.append(_to_math_subscripts(candidate, paren_mode=paren_mode))
        return out

    raise TypeError("alt_labels must be None, list/tuple, or dict")

def maybe_get_alt_labels(df):
    resp = input("\nUse alternative plot labels with subscripts? [y/N]: ").strip().lower()
    if resp != "y":
        return None
    print("Subscript mode:")
    print("  1. Explicit only: use '(subscript X)'")
    print("  2. Known markers: also convert '(B)', '(HCO)', '(SiR)'")
    print("  3. Any '(X)': treat any parenthetical token as a subscript")
    sub_mode = input("Choose subscript mode [2]: ").strip().lower()
    paren_mode = "all" if sub_mode == "3" else "known"
    if "AltTitle" in df.columns:
        use_col = input("Detected column 'AltTitle'. Use it? [Y/n]: ").strip().lower()
        if use_col in ("", "y"):
            vals = []
            for v in df["AltTitle"].tolist():
                if v is None or (isinstance(v, float) and np.isnan(v)) or str(v).strip()=="":
                    vals.append(None)
                else:
                    vals.append(str(v))
            return (vals, paren_mode)
    mode = input("Provide labels as (l)ist in order, or (d)ict by Title/index? [l/d]: ").strip().lower()
    if mode == "l":
        print("Enter one label per row. Use '(subscript X)' where needed. Leave blank to keep default.")
        labels = []
        titles = df["Title"].tolist()
        for i, t in enumerate(titles):
            s = input(f"Label for row {i} ({t}): ").strip()
            labels.append(s if s else None)
        return (labels, paren_mode)
    # dict mode
    print("Enter Title/index -> label pairs. Press Enter on Title/index to finish.")
    mapping = {}
    while True:
        key = input("Title or #index: ").strip()
        if not key:
            break
        val = input("Label: ").strip()
        if not val:
            continue
        if key.startswith("#"):
            try:
                idx = int(key[1:])
                mapping[idx] = val
            except ValueError:
                print("[WARN] Invalid index; expected like '#3'. Skipped.")
        else:
            mapping[key] = val
    return (mapping, paren_mode) if mapping else None





def plot_grouped_apparent(df,
                          color_groups,
                          hatched_indices=None,
                          color_series=None,
                          alt_labels=None,
                          fig_height=5.0,
                          font="DejaVu Sans"):
    """
    Plot |apparent_catalytic_rate| with grouping, custom colors, and hatched indices.
    Error bars show both caps via ax.errorbar(..., capsize=...).
    Any non-finite rows are already dropped upstream.
    """
    n = len(df)
    if n == 0:
        print("[INFO] No rows to plot.")
        return None

    titles = df["Title"].fillna("Untitled").astype(str).tolist()
    apar = df["apparent_catalytic_rate"].to_numpy()
    apar_std = df["apparent_catalytic_rate_std"].to_numpy()

    # Magnitudes up: rate is negative for O2 consumption, so -rate is positive
    y = -apar
    # std already sanitized to >=0
    yerr = apar_std

    # Extra guard: if still no finite y, bail
    if not np.isfinite(y).any():
        print("[ERROR] All selected rows have non-finite apparent rates after cleaning.")
        return None

    # Colors
    default_colors = ['gray', 'blue', 'red', 'gold', 'black', 'green', 'purple', 'brown', 'pink', 'olive']
    colors = color_series if color_series else default_colors

    # Validate/clip group indices to current n
    color_map = {}
    for gi, idxs in enumerate(color_groups):
        c = colors[gi % len(colors)]
        for idx in idxs:
            if 0 <= idx < n:
                color_map[idx] = c
            else:
                print(f"[WARN] Group index {idx} out of range 0..{n-1}, skipping.")

    for i in range(n):
        if i not in color_map:
            color_map[i] = 'lightgray'

    hatched_indices = [i for i in (hatched_indices or []) if 0 <= i < n]

    xtick_labels = build_labels(titles, alt_labels)

    # Figure + bars
    bar_width = 0.5
    fig_width = max(n * 0.6, 3.0)
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    x = np.arange(n)

    for i in range(n):
        hatch = '///' if i in hatched_indices else None
        ax.bar(x[i], y[i], width=bar_width, edgecolor="black",
               color=color_map[i], hatch=hatch, alpha=0.9)

    # Error bars: single-sided (upper) with candlestick caps
    upper_yerr = np.nan_to_num(yerr, nan=0.0, posinf=0.0, neginf=0.0)
    ax.errorbar(
        x,
        y,
        yerr=[np.zeros_like(upper_yerr), upper_yerr],
        fmt='none',
        ecolor='black',
        elinewidth=1.2,
        capsize=4,
        capthick=1.2,
    )

    # Y limits (robust)
    y_plus = y + upper_yerr
    y_plus = np.nan_to_num(y_plus, nan=0.0, posinf=0.0, neginf=0.0)
    ymax = float(np.max(y_plus)) if y_plus.size else 0.0
    if not np.isfinite(ymax) or ymax <= 0:
        ymax = 1.0  # safe default
    ax.set_ylim(0.0, np.ceil(ymax + 0.25))

    ax.set_ylabel(r'O$_2$ reduction rate (min$^{-1}$)',
                  fontsize=9, fontname=font)
    ax.set_title("O$_2$ Reduction Rates",
                 fontsize=10, fontname=font)
    ax.set_xticks(x)
    ax.set_xticklabels(xtick_labels, rotation=45, ha="right", fontsize=8, fontname=font)
    ax.tick_params(axis='y', labelsize=8)

    fig.tight_layout()

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    png_path = LIBRARY_DIR / f"apparent_rate_grouped_{stamp}.png"
    pdf_path = LIBRARY_DIR / f"apparent_rate_grouped_{stamp}.pdf"
    fig.savefig(png_path, dpi=600, bbox_inches="tight")
    fig.savefig(pdf_path, format="pdf", bbox_inches="tight")
    plt.show()
    plt.close()

    print(f"[GROUPED PLOT SAVED] {png_path}")
    return png_path






# # ----------------------------- CLI -------------------------------------------
# def main():
#     ensure_library()

#     print("\n[RESULTS META-PLOTTER • PART 2 — GROUPED]")
#     print("This tool expects files containing columns: Title, apparent_catalytic_rate, apparent_catalytic_rate_std.")
#     index = list_library_basic()

#     # ---- Selection (compound indices across library) ------------------------
#     print("\nEnter compound indices of experiments to plot (e.g. 2.4,2.5,4.1,3.2,4.2,3.1,4.4,3.5,6.5,6.1,6.2)")
#     selection = input("Selection: ").strip()
#     if not selection:
#         print("[CANCELLED] No selection made.")
#         return
#     compound_indices = parse_compound_indices(selection)
#     df = load_by_compound_indices(compound_indices)
#     if df.empty:
#         print("[ERROR] No valid rows loaded. Check indices and required columns.")
#         return

#     # ---- Group definitions ---------------------------------------------------
#     print("\nDefine color groups using 0-based indices over the SELECTED rows.")
#     print("Example: [[0,1],[2,3],[4,5],[6,7],[8,9,10]]")
#     grp_in = input("Color groups: ").strip()
#     color_groups = parse_group_input(grp_in)
#     if color_groups is None:
#         return

#     # ---- Color series --------------------------------------------------------
#     print("\nOptional color series (comma or space separated). Leave blank for defaults.")
#     print("Examples: gray, blue, cyan, red, orange")
#     try:
#         color_series = parse_color_series(input("Colors: ").strip())
#     except ValueError as e:
#         print(f"[ERROR] {e}")
#         return

#     # ---- Hatched indices -----------------------------------------------------
#     print("\nOptional hatched indices (e.g. [1,3,5,7,9]). Leave blank for none.")
#     hatched = input("Hatched indices: ").strip()
#     hatched_indices = parse_index_list(hatched) if hatched else []

#     # ---- Alt labels ----------------------------------------------------------
#     alt_labels = maybe_get_alt_labels(df)

#     # ---- Plot ----------------------------------------------------------------
#     plot_grouped_apparent(
#         df=df,
#         color_groups=color_groups,
#         hatched_indices=hatched_indices,
#         color_series=color_series,
#         alt_labels=alt_labels,
#     )

if __name__ == "__main__":
    main()
