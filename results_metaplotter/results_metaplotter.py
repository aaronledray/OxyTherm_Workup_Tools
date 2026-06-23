#!/usr/bin/env python3

import argparse
import pandas as pd
import os
import json
from pathlib import Path

# Location of the results library database
LIBRARY_DIR = Path(__file__).parent / "data"
LIBRARY_DB = LIBRARY_DIR / "library_index.json"




def ensure_library():
    LIBRARY_DIR.mkdir(parents=True, exist_ok=True)
    if not LIBRARY_DB.exists():
        with open(LIBRARY_DB, "w") as f:
            json.dump([], f)

def load_library_index():
    with open(LIBRARY_DB, "r") as f:
        return json.load(f)

def save_library_index(index):
    with open(LIBRARY_DB, "w") as f:
        json.dump(index, f, indent=2)





import re
from datetime import datetime

def _safe_label(s: str, maxlen: int = 40) -> str:
    """Make a filesystem-friendly label slug."""
    s = str(s).strip()
    if not s:
        s = "results"
    s = s.lower()
    s = re.sub(r"\s+", "_", s)
    s = re.sub(r"[^a-z0-9._-]", "", s)
    return s[:maxlen] or "results"

def compute_backeval_columns(df: pd.DataFrame,
                             include_cat: bool = False) -> pd.DataFrame:
    """
    Add O2_slope_noCAT and its stdev (and optionally CAT) to a copy of df.
    Assumes df has: H2O_rate, H2O_std, ROS_rate, ROS_std (numeric).
    """
    required = ["H2O_rate", "H2O_std", "ROS_rate", "ROS_std"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns for back-eval: {missing}")

    out = df.copy()

    # Coerce to numeric safely
    for col in required:
        out[col] = pd.to_numeric(out[col], errors="coerce")


    out["apparent_catalytic_rate"] = (out["H2O_rate"].fillna(0.0) +
                                    out["ROS_rate"].fillna(0.0))
    out["apparent_catalytic_rate_std"] = (out["H2O_std"].fillna(0.0)**2 +
                                        out["ROS_std"].fillna(0.0)**2)**0.5


    if include_cat:
        # With catalase (optional)
        out["O2_slope_CAT"] = -(out["H2O_rate"].fillna(0.0) + 0.5 * out["ROS_rate"].fillna(0.0))
        out["O2_slope_CAT_std"] = (out["H2O_std"].fillna(0.0)**2 + (0.25 * out["ROS_std"].fillna(0.0)**2)) ** 0.5

    return out

def write_backeval_results(df_aug: pd.DataFrame, base_label: str = None) -> Path:
    """
    Write the augmented results to LIBRARY_DIR as a new CSV and return its path.
    Also makes a lightweight sidecar JSON label for human readability.
    """
    ensure_library()  # uses your later definition (results_metaplotter/data)

    if base_label is None:
        # Try first non-empty Title, else generic
        title = None
        if "Title" in df_aug.columns and len(df_aug):
            title = str(df_aug["Title"].iloc[0])
        base_label = title if (title and title.strip()) else "backeval"
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = _safe_label(base_label)
    csv_path = LIBRARY_DIR / f"{slug}_backeval_{stamp}.csv"
    json_path = csv_path.with_suffix(".json")

    df_aug.to_csv(csv_path, index=False)
    with open(json_path, "w") as f:
        json.dump({"label": f"{base_label} (back-evaluated {stamp})"}, f, indent=2)

    return csv_path

def add_to_library(csv_path: Path):
    """Append a new CSV path to the library index if not already present."""
    index = load_library_index()
    p = str(csv_path.resolve())
    if p not in index:
        index.append(p)
        save_library_index(index)
        print(f"[ADDED] Back-evaluated file added to library: {csv_path}")
    else:
        print(f"[INFO] File already present in library: {csv_path}")




def add_results_from_dir(input_dir):
    ensure_library()
    input_dir = Path(input_dir).resolve()

    # Match ANY paired_ORR_export_*.csv file in the provided directory
    candidates = list(input_dir.glob("paired_ORR_export_*.csv"))
    if not candidates:
        print(f"[ERROR] No paired_ORR_export_*.csv file found in: {input_dir}")
        return

    selected_file = candidates[0]  # Pick the first match (or ask user to choose)
    index = load_library_index()
    if str(selected_file) in index:
        print(f"[INFO] File already in library: {selected_file}")
    else:
        index.append(str(selected_file))
        save_library_index(index)
        print(f"[ADDED] {selected_file}")





# - [ ] CHECK THIS! Right now it' hardcoding aaronledray, instead of apl or other mut!



def list_library():
    results_index = load_library_index()
    theoretical_data = load_theoretical_data()
    
    print("[LIBRARY ENTRIES]")
    for i, path in enumerate(results_index):
        print(f"{i+1}. {path}")
        try:
            df = pd.read_csv(path)
            for j, title in enumerate(df["Title"].fillna("Untitled")):
                print(f"   {i+1}.{j+1}: {title}")
        except Exception as e:
            print(f"[ERROR] Could not load {path}: {e}")

    if not theoretical_data.empty:
        print(f"{len(results_index)+1}. {THEORETICAL_RATES_CSV}")
        for j, title in enumerate(theoretical_data["Title"].fillna("Untitled")):
            print(f"   {len(results_index)+1}.{j+1}: {title}")









def load_all_results():
    index = load_library_index()
    all_data = []
    for path in index:
        try:
            df = pd.read_csv(path)
            all_data.append(df)
        except Exception as e:
            print(f"[WARN] Failed to load {path}: {e}")
    if not all_data:
        print("[INFO] No data to plot.")
        return None
    return pd.concat(all_data, ignore_index=True)










import textwrap









def plot_summary(data,
                 y_min_val=None,
                 y_max_val=None,
                 figsize_height=5,
                 font="DejaVu Sans"):

    import matplotlib.pyplot as plt
    import numpy as np
    import os
    from pathlib import Path

    LIBRARY_DIR = Path(__file__).parent / "data"
    titles = data["Title"].tolist()





    h2o = -data["H2O_rate"].to_numpy()
    h2o_std = data["H2O_std"].fillna(0).to_numpy()
    ros = -np.abs(data["ROS_rate"].to_numpy())  # always down
    ros_std = data["ROS_std"].fillna(0).to_numpy()

    n = len(titles)
    bar_width = 0.5
    fig_width = max(n * 0.5, 3)
    fig, ax = plt.subplots(figsize=(fig_width, figsize_height))
    x = np.arange(n)

    # H2O bars
    ax.bar(x, h2o, color='blue', edgecolor='black', width=bar_width, label='H₂O')
    # ROS bars
    ax.bar(x, ros, color='red', edgecolor='black', width=bar_width, label='ROS')

    # Manual error bars
    for i in range(n):
        # H2O error bars
        if np.isfinite(h2o[i]) and np.isfinite(h2o_std[i]):
            y_top_h2o = h2o[i] + h2o_std[i]
            ax.vlines(x[i], h2o[i], y_top_h2o, color='black', linewidth=1.2)
            ax.hlines(y_top_h2o, x[i] - 0.1, x[i] + 0.1, color='black', linewidth=1.2)

        # ROS error bars
        if np.isfinite(ros[i]) and np.isfinite(ros_std[i]):
            y_bot_ros = ros[i] - ros_std[i]
            ax.vlines(x[i], ros[i], y_bot_ros, color='black', linewidth=1.2)
            ax.hlines(y_bot_ros, x[i] - 0.1, x[i] + 0.1, color='black', linewidth=1.2)

    # Autoscaling y-axis
    all_y = np.concatenate([
        h2o + h2o_std,
        ros - ros_std,
        [0]
    ])
    finite_y = all_y[np.isfinite(all_y)]
    if finite_y.size == 0:
        y_min = y_min_val if y_min_val is not None else -1
        y_max = y_max_val if y_max_val is not None else 1
    else:
        y_min = y_min_val if y_min_val is not None else np.floor(finite_y.min() - 0.25)
        y_max = y_max_val if y_max_val is not None else np.ceil(finite_y.max() + 0.25)
    ax.set_ylim(y_min, y_max)

    # Labeling
    ax.set_ylabel(r'$\mu$M O$_2$ · $\mu$M$^{-1}$ enzyme · min$^{-1}$', fontsize=9, fontname=font)
    ax.set_title("H₂O vs. ROS production", fontsize=10, fontname=font)
    ax.set_xticks(x)
    ax.set_xticklabels([t.replace("_", " ") for t in titles], fontsize=8, fontname=font, rotation=45, ha='right')
    ax.tick_params(axis='y', labelsize=8)



    draw_vertical_arrow_and_label(
        ax=ax,
        arrow_x=n + (n * 0.025),
        arrow_start=y_max * 0.1,
        arrow_end=y_max * 0.9,
        label_x=n + (n * 0.1) + 0.5,
        label_y=(y_max * 0.5),
        label_text="Water production",
        color="blue"
    )

    draw_vertical_arrow_and_label(
        ax=ax,
        arrow_x=n + (n * 0.025),
        arrow_start=y_min * 0.1,
        arrow_end=y_min * 0.9,
        label_x=n + (n * 0.1) + 0.5,
        label_y=(y_min * 0.50),
        label_text="off-target ROS production",
        color="red"
    )





    # Save plot
    LIBRARY_DIR.mkdir(parents=True, exist_ok=True)
    png_path = LIBRARY_DIR / "H2O_vs_ROS.png"
    pdf_path = LIBRARY_DIR / "H2O_vs_ROS.pdf"
    fig.tight_layout()
    fig.savefig(png_path, dpi=600, bbox_inches='tight')
    fig.savefig(pdf_path, format='pdf', bbox_inches='tight')
    plt.show()
    plt.close()

    print(f"[PLOT SAVED] {png_path}")
    return png_path










def plot_grouped_summary(
    data,
    color_groups,              # [[0,1],[2,3],[4,5,6]]
    hatched_indices=None,      # [1,3,5]
    y_min_val=None,
    y_max_val=None,
    figsize_height=5,
    font="DejaVu Sans",
    alt_labels=None,           # already added in previous step
    color_series=None,         # NEW: user-provided colors
):
    import matplotlib.pyplot as plt
    import numpy as np
    import re
    from pathlib import Path
    from matplotlib.colors import is_color_like

    LIBRARY_DIR = Path(__file__).parent / "data"

    # --- default palette if user doesn't provide one ---
    default_colors = ['gray', 'blue', 'red', 'gold', 'black', 'green', 'purple', 'brown', 'pink', 'olive']
    colors = color_series if color_series else default_colors

    # Optional: validate user colors to fail fast with a clean error
    for c in colors:
        if not is_color_like(c):
            raise ValueError(f"Invalid color '{c}'. Use valid Matplotlib color names or hex codes.")




    # --- helpers --------------------------------------------------------------
    def _to_math_subscripts(label: str, paren_mode: str = "known") -> str:
        """
        Convert occurrences of '(subscript TEXT)' to Matplotlib mathtext '$_{TEXT}$'.
        Wrap alphabetic TEXT with \\mathrm{...} to avoid italic math by default.
        Optionally convert bare parenthetical tokens into subscripts too.
        """
        def repl(m):
            raw = m.group(1).strip()
            # if contains letters, use \mathrm{...}; otherwise keep as-is (numbers/symbols)
            if re.search(r"[A-Za-z]", raw):
                # escape backslashes and braces inside raw to avoid breaking mathtext
                safe = raw.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
                return r"$_{\mathrm{" + safe + r"}}$"
            else:
                return r"$_{" + raw + r"}$"

        # Replace every "(subscript ...)" with mathtext
        out = re.sub(r"\(subscript\s+([^)]+)\)", repl, label)
        if paren_mode == "all":
            out = re.sub(r"\(([^)]+)\)", repl, out)
        else:
            out = re.sub(r"\((HCO|SiR|B)\)", r"$_{\1}$", out, flags=re.IGNORECASE)
        return out

    def _build_labels(titles, alt):
        # default: from data["Title"] but replacing underscores with spaces (your current behavior)
        base = [t.replace("_", " ") for t in titles]
        paren_mode = "known"
        alt_values = alt
        if isinstance(alt, tuple) and len(alt) == 2:
            alt_values, paren_mode = alt

        if alt is None:
            return [_to_math_subscripts(lbl, paren_mode=paren_mode) for lbl in base]

        n = len(titles)
        # list case
        if isinstance(alt_values, list):
            if len(alt_values) != n:
                raise ValueError(f"alt_labels list must have length {n}, got {len(alt_values)}")
            return [_to_math_subscripts(str(s if s is not None else base[i]), paren_mode=paren_mode) for i, s in enumerate(alt_values)]

        # dict case: allow keys by index OR by original Title string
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

    # -------------------------------------------------------------------------


    titles = data["Title"].tolist()

    # Create color mapping from groups using the provided colors
    color_map = {}
    for group_idx, indices in enumerate(color_groups):
        color = colors[group_idx % len(colors)]
        for idx in indices:
            color_map[idx] = color

    # Default color for ungrouped indices
    for i in range(len(titles)):
        if i not in color_map:
            color_map[i] = 'lightgray'


    xtick_labels = _build_labels(titles, alt_labels)



    hatched_indices = hatched_indices or []

    h2o = -data["H2O_rate"].to_numpy()
    h2o_std = data["H2O_std"].fillna(0).to_numpy()
    ros = -np.abs(data["ROS_rate"].to_numpy())  # always down
    ros_std = data["ROS_std"].fillna(0).to_numpy()

    n = len(titles)
    bar_width = 0.5
    fig_width = max(n * 0.5, 3)
    fig, ax = plt.subplots(figsize=(fig_width, figsize_height))
    x = np.arange(n)

    # Plot bars individually to control colors and hatching
    for i in range(n):
        color = color_map[i]
        hatch = '///' if i in hatched_indices else None

        # H2O bars (above axis) - solid fill
        if h2o[i] > 0:  # Above axis
            ax.bar(x[i], h2o[i], color=color, edgecolor='black', width=bar_width,
                   hatch=hatch, alpha=0.8)
        else:  # Below axis - outline only with inset border
            ax.bar(x[i], h2o[i], facecolor='none', edgecolor='none', width=bar_width)
            inset = 0.02
            rect_width = bar_width - 2*inset
            rect = plt.Rectangle((x[i] - rect_width/2, 0), rect_width, h2o[i],
                                 facecolor='none', edgecolor=color, linewidth=2, hatch=hatch)
            ax.add_patch(rect)

        # ROS bars (below axis) - outline only with inset border
        ax.bar(x[i], ros[i], facecolor='none', edgecolor='none', width=bar_width)
        inset = 0.02
        rect_width = bar_width - 2*inset
        rect = plt.Rectangle((x[i] - rect_width/2, ros[i]), rect_width, -ros[i],
                             facecolor='none', edgecolor=color, linewidth=2, hatch=hatch)
        ax.add_patch(rect)

    # Manual error bars
    for i in range(n):
        # H2O error bars
        if np.isfinite(h2o[i]) and np.isfinite(h2o_std[i]):
            y_top_h2o = h2o[i] + h2o_std[i]
            ax.vlines(x[i], h2o[i], y_top_h2o, color='black', linewidth=1.2)
            ax.hlines(y_top_h2o, x[i] - 0.1, x[i] + 0.1, color='black', linewidth=1.2)

        # ROS error bars
        if np.isfinite(ros[i]) and np.isfinite(ros_std[i]):
            y_bot_ros = ros[i] - ros_std[i]
            ax.vlines(x[i], ros[i], y_bot_ros, color='black', linewidth=1.2)
            ax.hlines(y_bot_ros, x[i] - 0.1, x[i] + 0.1, color='black', linewidth=1.2)

    # Autoscaling y-axis
    all_y = np.concatenate([h2o + h2o_std, ros - ros_std, [0]])
    finite_y = all_y[np.isfinite(all_y)]
    if finite_y.size == 0:
        y_min = y_min_val if y_min_val is not None else -1
        y_max = y_max_val if y_max_val is not None else 1
    else:
        y_min = y_min_val if y_min_val is not None else np.floor(finite_y.min() - 0.25)
        y_max = y_max_val if y_max_val is not None else np.ceil(finite_y.max() + 0.25)
    ax.set_ylim(y_min, y_max)

    # Baseline
    ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8, alpha=0.7)

    # Labeling
    ax.set_ylabel(r'$\mu$M O$_2$ · $\mu$M$^{-1}$ enzyme · min$^{-1}$', fontsize=9, fontname=font)
    ax.set_title("H₂O vs. ROS production", fontsize=10, fontname=font)
    ax.set_xticks(x)
    ax.set_xticklabels(xtick_labels, fontsize=8, fontname=font, rotation=45, ha='right')
    ax.tick_params(axis='y', labelsize=8)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda val, p: f'{abs(val):.1f}'))

    # --- arrow helpers you already have elsewhere ---
    # draw_vertical_arrow_and_label(...) called below. Assumes it exists/imported.

    draw_vertical_arrow_and_label(
        ax=ax,
        arrow_x=n + (n * 0.025),
        arrow_start=y_max * 0.1,
        arrow_end=y_max * 0.9,
        label_x=n + (n * 0.1) + 0.3,
        label_y=(y_max * 0.5),
        label_text="Water production",
        color="black"
    )

    draw_vertical_arrow_and_label(
        ax=ax,
        arrow_x=n + (n * 0.025),
        arrow_start=y_min * 0.1,
        arrow_end=y_min * 0.9,
        label_x=n + (n * 0.1) + 0.3,
        label_y=(y_min * 0.50),
        label_text="off-target ROS production",
        color="black"
    )

    # Save
    LIBRARY_DIR.mkdir(parents=True, exist_ok=True)
    png_path = LIBRARY_DIR / "H2O_vs_ROS_grouped.png"
    pdf_path = LIBRARY_DIR / "H2O_vs_ROS_grouped.pdf"
    fig.tight_layout()
    fig.savefig(png_path, dpi=600, bbox_inches='tight')
    fig.savefig(pdf_path, format='pdf', bbox_inches='tight')
    plt.show()
    plt.close()

    print(f"[GROUPED PLOT SAVED] {png_path}")
    return png_path






def parse_group_input(input_str):
    """
    Parse user input like "[[0,1],[2,3],[4,5,6]]" into list of lists
    """
    try:
        # Remove whitespace and evaluate as Python literal
        import ast
        return ast.literal_eval(input_str.strip())
    except:
        print("[ERROR] Invalid format. Use format like: [[0,1],[2,3],[4,5,6]]")
        return None

def parse_index_list(input_str):
    """
    Parse user input like "[1,3,5]" into list of integers
    """
    try:
        import ast
        return ast.literal_eval(input_str.strip())
    except:
        print("[ERROR] Invalid format. Use format like: [1,3,5]")
        return None



def parse_color_series(s: str):
    """
    Accepts inputs like:
      - "['gray','blue','red']"
      - "[gray, blue, red]"
      - "gray, blue, red"
      - "gray blue red"
      - hex codes allowed: '#1f77b4'
    Returns a list of strings or None if empty.
    """
    if not s or not s.strip():
        return None
    raw = s.strip()
    # strip surrounding brackets if present
    if raw.startswith("[") and raw.endswith("]"):
        raw = raw[1:-1]
    # split on commas if any, else on whitespace
    parts = [p.strip().strip("'\"") for p in (raw.split(",") if "," in raw else raw.split())]
    return [p for p in parts if p]








def draw_vertical_arrow_and_label(ax,
                                  arrow_x,
                                  arrow_start,
                                  arrow_end,
                                  label_x,
                                  label_y,
                                  label_text,
                                  color,
                                  fontsize=9,
                                  fontname='DejaVu Sans',
                                  wrap_chars=15):
    """
    Draw a vertical arrow and a separate label at specified x/y positions.
    
    Parameters:
    - arrow_x: x-position of the arrow
    - arrow_start, arrow_end: y-coordinates of arrow (start → end)
    - label_x, label_y: coordinates for label text
    - label_text: string to display
    - wrap_chars: soft character limit for line breaks
    """

    # Draw the arrow
    ax.annotate(
        '', xy=(arrow_x, arrow_end), xytext=(arrow_x, arrow_start),
        arrowprops=dict(facecolor=color, edgecolor='none', width=1.5, headwidth=6),
        annotation_clip=False
    )

    # Wordwrap the label nicely without splitting words
    wrapped = textwrap.fill(label_text, width=wrap_chars, break_long_words=False)

    # Draw the label
    ax.text(label_x, label_y, wrapped,
            rotation=90,
            va='center', ha='center',
            fontsize=fontsize,
            color=color,
            fontname=fontname)
















def load_selected_results(compound_indices):
    """
    Given a list like ['1.2', '2.3', '6.1'], load only those specific rows
    from the indexed results files and the theoretical dataset.
    """
    index = load_library_index()
    selected_rows = []
    theoretical_df = load_theoretical_data()
    theoretical_idx = len(index)

    for compound_index in compound_indices:
        try:
            file_idx_str, row_idx_str = compound_index.split(".")
            file_idx = int(file_idx_str) - 1
            row_idx = int(row_idx_str) - 1

            if file_idx == theoretical_idx:
                if row_idx < 0 or row_idx >= len(theoretical_df):
                    print(f"[WARN] Row {row_idx+1} out of bounds for theoretical data")
                    continue
                selected_rows.append(theoretical_df.iloc[row_idx])
            elif 0 <= file_idx < len(index):
                csv_path = Path(index[file_idx])
                df = pd.read_csv(csv_path)
                if row_idx < 0 or row_idx >= len(df):
                    print(f"[WARN] Row {row_idx+1} out of bounds for file {csv_path.name}")
                    continue
                selected_rows.append(df.iloc[row_idx])
            else:
                print(f"[WARN] File index {file_idx+1} is invalid.")

        except (ValueError, IndexError) as e:
            print(f"[WARN] Could not parse index '{compound_index}': {e}")

    if not selected_rows:
        print("[ERROR] No valid rows selected.")
        return None

    return pd.DataFrame(selected_rows)

















from pathlib import Path
import json
import pandas as pd

# Constants for library
LIBRARY_DIR = Path("results_metaplotter/data")
LIBRARY_DB = LIBRARY_DIR / "library_index.json"





def ensure_library():
    LIBRARY_DIR.mkdir(parents=True, exist_ok=True)
    if not LIBRARY_DB.exists():
        with open(LIBRARY_DB, "w") as f:
            json.dump([], f)

def load_library_index():
    with open(LIBRARY_DB, "r") as f:
        return json.load(f)

def save_library_index(index):
    with open(LIBRARY_DB, "w") as f:
        json.dump(index, f, indent=2)






# Display function
def list_library_entries():
    ensure_library()
    index = load_library_index()
    if not index:
        print("[INFO] Library is empty.")
        return []
    print("\n[RESULTS IN LIBRARY]:")
    for i, path in enumerate(index):
        print(f"{i}. {Path(path).stem}")
    return index





# Edit label metadata
def edit_result_label(entry_path):
    csv_path = Path(entry_path)
    try:
        df = pd.read_csv(csv_path)
        print(f"\nCurrent label: {csv_path.stem}")
        new_label = input("Enter new label to store as metadata (or blank to cancel): ").strip()
        if new_label:
            label_json_path = csv_path.with_suffix(".json")
            with open(label_json_path, "w") as f:
                json.dump({"label": new_label}, f, indent=2)
            print(f"[UPDATED] Label saved to {label_json_path}")
    except Exception as e:
        print(f"[ERROR] Failed to edit label: {e}")





# Delete entry
# Soft-delete entry: remove from index, keep files
def delete_result_entry(index_list, idx_to_delete):
    try:
        path = Path(index_list[idx_to_delete])
        confirm = input(f"Remove '{path.name}' from library index? (y/n): ").strip().lower()
        if confirm == "y":
            del index_list[idx_to_delete]
            save_library_index(index_list)
            print(f"[REMOVED] '{path.name}' removed from index (files preserved).")
        else:
            print("[CANCELLED] No changes made.")
    except Exception as e:
        print(f"[ERROR] Could not remove entry: {e}")




THEORETICAL_RATES_CSV = Path("literature_data/theoretical_library_of_rates.csv")






def load_theoretical_data():
    if not THEORETICAL_RATES_CSV.exists():
        print(f"[WARN] Theoretical rates file not found: {THEORETICAL_RATES_CSV}")
        return pd.DataFrame()
    df = pd.read_csv(THEORETICAL_RATES_CSV)
    df["source"] = "theoretical"
    return df

















def main():
    ensure_library()

    while True:
        print("\n[ORR RESULTS META-PLOTTER MENU]")
        print("1. Add results from a directory")
        print("2. List current entries")
        print("3. Plot H₂O vs. ROS summary")
        print("4. Edit entry label")
        print("5. Delete an entry")
        print("6. Quit")
        print("7. Edit a single experiment")
        print("8. Export all rates (formatted table)")
        print("9. Export all rates to CSV")
        print("10. Plot H₂O vs. ROS with custom grouping/colors")
        print("11. Back-evaluate O₂ slopes (no-CAT) for a selection → save as new entry")

        choice = input("Enter choice (1–6): ").strip()



        if choice == "1":
            base_path = input("Enter base directory (e.g. data/20220713): ").strip()
            if base_path:
                full_path = Path(base_path).resolve() / "output_files" / "exported"
                if full_path.exists():
                    add_results_from_dir(full_path)
                else:
                    print(f"[ERROR] Expected subdirectory not found: {full_path}")
            else:
                print("[WARN] No path provided.")



        elif choice == "2":
            list_library()




        elif choice == "3":
            list_library()
            print("\nEnter compound indices of experiments to plot (e.g. 1.2,2.1), or type 'all' to plot everything.")
            selection = input("Selection: ").strip()

            if not selection:
                print("[CANCELLED] No selection made.")
                continue

            if selection.lower() == "all":
                selected_data = load_all_results()
            else:
                compound_indices = [s.strip() for s in selection.split(",") if "." in s]
                if not compound_indices:
                    print("[WARN] No valid input provided.")
                    continue
                selected_data = load_selected_results(compound_indices)

            if selected_data is not None:
                plot_summary(selected_data)





        elif choice == "4":
            index = load_library_index()
            if not index:
                print("[INFO] Library is empty.")
                continue
            list_library()
            try:
                idx = int(input("Enter index to edit label: ").strip())
                if 0 <= idx < len(index):
                    edit_result_label(index[idx])
                else:
                    print("[ERROR] Invalid index.")
            except ValueError:
                print("[ERROR] Please enter a valid number.")

        elif choice == "5":
            index = load_library_index()
            if not index:
                print("[INFO] Library is empty.")
                continue
            list_library()
            try:
                idx = int(input("Enter index to delete: ").strip())
                if 0 <= idx < len(index):
                    confirm = input(f"Confirm deletion of entry {idx}? (y/n): ").strip().lower()
                    if confirm == "y":
                        delete_result_entry(index, idx)
                else:
                    print("[ERROR] Invalid index.")
            except ValueError:
                print("[ERROR] Please enter a valid number.")

        elif choice == "6":
            print("Exiting.")
            break




        elif choice == "7":
            list_library()
            user_input = input("Enter compound index to edit (e.g. 2.1): ").strip()
            if not "." in user_input:
                print("[ERROR] Invalid format. Use e.g. 2.1 for entry 1 in file 2.")
            else:
                file_idx, row_idx = map(int, user_input.split("."))
                index = load_library_index()
                if file_idx - 1 not in range(len(index)):
                    print("[ERROR] File index out of range.")
                    continue

                file_path = Path(index[file_idx - 1])
                df = pd.read_csv(file_path)
                if row_idx - 1 not in range(len(df)):
                    print("[ERROR] Row index out of range.")
                    continue

                row = df.iloc[row_idx - 1]
                print("\n[EDIT MODE] Current values:")
                print(row)

                print("\nWhich field would you like to edit?")
                for i, col in enumerate(df.columns):
                    print(f"{i + 1}. {col}")

                try:
                    col_choice = int(input("Enter column number: ")) - 1
                    col_name = df.columns[col_choice]
                    new_value = input(f"Enter new value for '{col_name}': ")

                    # Attempt numeric conversion if appropriate
                    try:
                        new_value = float(new_value)
                    except ValueError:
                        pass  # Keep as string if not float

                    df.at[row_idx - 1, col_name] = new_value
                    df.to_csv(file_path, index=False)
                    print(f"[UPDATED] {col_name} set to {new_value} for entry {user_input}")
                except Exception as e:
                    print(f"[ERROR] Could not update: {e}")


        elif choice == "8":
            export_all_rates()



        elif choice == "9":
            export_path = export_rates_to_csv()
            if export_path:
                print(f"Data exported to: {export_path}")




        elif choice == "10":
            list_library()
            print("\nEnter compound indices of experiments to plot (e.g. 1.2,2.1), or type 'all' to plot everything.")
            selection = input("Selection: ").strip()

            if not selection:
                print("[CANCELLED] No selection made.")
                continue

            if selection.lower() == "all":
                selected_data = load_all_results()
            else:
                compound_indices = [s.strip() for s in selection.split(",") if "." in s]
                if not compound_indices:
                    print("[WARN] No valid input provided.")
                    continue
                selected_data = load_selected_results(compound_indices)

            if selected_data is None:
                continue

            # --- color groups (existing) ---
            print("\nDefine color groups as lists of indices (0-based indexing).")
            print("Example: [[0,1],[2,3],[4,5,6]] means indices 0,1 get color 1; 2,3 get color 2; etc.")
            color_input = input("Color groups: ").strip()

            color_groups = parse_group_input(color_input)
            if color_groups is None:
                continue

            # --- NEW: ask for a color series ---
            print("\nOptional: Provide a color series to use for groups (first group uses first color, etc.).")
            print("Leave blank to use the default palette.")
            print("Examples:")
            print("  gray, blue, red, gold, black, green, purple, brown, pink, olive")
            print("  #1f77b4, #ff7f0e, #2ca02c")
            color_series_input = input("Color series: ").strip()
            color_series = parse_color_series(color_series_input) if color_series_input else None

            # --- hatched indices (existing) ---
            print("\nOptional: Enter indices that should have hash patterns (e.g. [1,3,5]).")
            print("Leave blank for no hatching.")
            hatch_input = input("Hatched indices: ").strip()

            hatched_indices = []
            if hatch_input:
                hatched_indices = parse_index_list(hatch_input) or []

            # --- alt labels (existing from prior step) ---
            alt_labels = maybe_get_alt_labels(selected_data)

            plot_grouped_summary(
                data=selected_data,
                color_groups=color_groups,
                hatched_indices=hatched_indices,
                alt_labels=alt_labels,
                color_series=color_series,   # NEW
            )



        elif choice == "11":
            # Load either all data or a subset by compound indices
            list_library()
            print("\nEnter compound indices to back-evaluate (e.g. 1.2,2.1) or 'all'.")
            selection = input("Selection: ").strip()

            if not selection:
                print("[CANCELLED] No selection made.")
                continue

            if selection.lower() == "all":
                selected = load_all_results()
            else:
                compound_indices = [s.strip() for s in selection.split(",") if "." in s]
                if not compound_indices:
                    print("[WARN] No valid indices provided.")
                    continue
                selected = load_selected_results(compound_indices)

            if selected is None or selected.empty:
                print("[ERROR] No rows available to back-evaluate.")
                continue

            try:
                include_cat = input("Also compute 'with-CAT' slopes? [y/N]: ").strip().lower() == "y"
                augmented = compute_backeval_columns(selected, include_cat=include_cat)
            except Exception as e:
                print(f"[ERROR] Could not back-evaluate: {e}")
                continue

            # Let user provide a label for the output file name
            base_label = input("Optional label for saved file (blank = use Title/timestamp): ").strip() or None
            out_path = write_backeval_results(augmented, base_label=base_label)
            add_to_library(out_path)
            print(f"[DONE] Back-evaluated results written to: {out_path}")



        else:
            print("[ERROR] Invalid selection. Please enter 1–6.")






def maybe_get_alt_labels(data):
    """
    Prompt the user to optionally supply alternative x-tick labels that can include
    '(subscript X)' markers, which the plotting function will render as subscripts.
    Returns:
        None, (list[str|None], paren_mode), or (dict[str|int -> str], paren_mode)
    """
    resp = input("\nUse alternative plot labels with subscripts? [y/N]: ").strip().lower()
    if resp != "y":
        return None

    print("Subscript mode:")
    print("  1. Explicit only: use '(subscript X)'")
    print("  2. Known markers: also convert '(B)', '(HCO)', '(SiR)'")
    print("  3. Any '(X)': treat any parenthetical token as a subscript")
    sub_mode = input("Choose subscript mode [2]: ").strip().lower()
    paren_mode = "all" if sub_mode == "3" else "known"

    # Quick auto-pick if there's a convenient column present
    if "AltTitle" in data.columns:
        use_col = input("Detected column 'AltTitle'. Use it for labels? [Y/n]: ").strip().lower()
        if use_col in ("", "y"):
            # Convert NaNs/empty to None to keep defaults per-row
            vals = [(str(v) if (v is not None and str(v).strip() != "") else None) for v in data["AltTitle"].tolist()]
            return (vals, paren_mode)

    mode = input("Provide labels as (l)ist in order, or (d)ict by Title? [l/d]: ").strip().lower()
    if mode == "l":
        print("Enter one label per row. Use '(subscript X)' where needed. Leave blank to keep default.")
        labels = []
        titles = data["Title"].tolist()
        for i, title in enumerate(titles):
            s = input(f"Label for row {i} ({title}): ").strip()
            labels.append(s if s else None)  # None -> fallback to default for that row
        return (labels, paren_mode)

    # dict by Title (exact match) or by row index
    print("Enter Title/index -> label pairs. Press Enter on Title/index to finish.")
    print("  - For Title-key: type the exact Title from the table.")
    print("  - For index-key: prefix with '#', e.g. '#3' for row index 3.")
    mapping = {}
    while True:
        key = input("Title or #index: ").strip()
        if not key:
            break
        val = input("Label (supports '(subscript X)'): ").strip()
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






def export_all_rates():
    """Export all rates from library in a nicely formatted table"""
    index = load_library_index()
    theoretical_data = load_theoretical_data()
    
    print("\n" + "="*100)
    print("ALL RATES IN SYSTEM")
    print("="*100)
    
    # Header
    print(f"{'Index':<8} {'Title':<30} {'H2O_rate':<12} {'H2O_std':<10} {'ROS_rate':<12} {'ROS_std':<10} {'Source':<15}")
    print("-"*100)
    
    # Process experimental data
    for file_idx, path in enumerate(index):
        try:
            df = pd.read_csv(path)
            source_name = Path(path).stem
            
            for row_idx, row in df.iterrows():
                compound_index = f"{file_idx+1}.{row_idx+1}"
                title = str(row.get("Title", "Untitled"))[:28]  # Truncate long titles
                h2o_rate = f"{row.get('H2O_rate', 'N/A'):.4f}" if pd.notna(row.get('H2O_rate')) else "N/A"
                h2o_std = f"{row.get('H2O_std', 'N/A'):.4f}" if pd.notna(row.get('H2O_std')) else "N/A"
                ros_rate = f"{row.get('ROS_rate', 'N/A'):.4f}" if pd.notna(row.get('ROS_rate')) else "N/A"
                ros_std = f"{row.get('ROS_std', 'N/A'):.4f}" if pd.notna(row.get('ROS_std')) else "N/A"
                
                print(f"{compound_index:<8} {title:<30} {h2o_rate:<12} {h2o_std:<10} {ros_rate:<12} {ros_std:<10} {source_name:<15}")
                
        except Exception as e:
            print(f"ERROR loading {path}: {e}")
    
    # Process theoretical data
    if not theoretical_data.empty:
        theoretical_idx = len(index) + 1
        for row_idx, row in theoretical_data.iterrows():
            compound_index = f"{theoretical_idx}.{row_idx+1}"
            title = str(row.get("Title", "Untitled"))[:28]
            h2o_rate = f"{row.get('H2O_rate', 'N/A'):.4f}" if pd.notna(row.get('H2O_rate')) else "N/A"
            h2o_std = f"{row.get('H2O_std', 'N/A'):.4f}" if pd.notna(row.get('H2O_std')) else "N/A"
            ros_rate = f"{row.get('ROS_rate', 'N/A'):.4f}" if pd.notna(row.get('ROS_rate')) else "N/A"
            ros_std = f"{row.get('ROS_std', 'N/A'):.4f}" if pd.notna(row.get('ROS_std')) else "N/A"
            
            print(f"{compound_index:<8} {title:<30} {h2o_rate:<12} {h2o_std:<10} {ros_rate:<12} {ros_std:<10} {'theoretical':<15}")
    
    print("="*100)
    print(f"Total entries: {sum(len(pd.read_csv(p)) for p in index) + len(theoretical_data)}")





def export_rates_to_csv():
    """Export all rates to a CSV file for easy transfer"""
    index = load_library_index()
    theoretical_data = load_theoretical_data()
    
    all_rows = []
    
    # Process experimental data
    for file_idx, path in enumerate(index):
        try:
            df = pd.read_csv(path)
            source_name = Path(path).stem
            
            for row_idx, row in df.iterrows():
                all_rows.append({
                    'Index': f"{file_idx+1}.{row_idx+1}",
                    'Title': row.get("Title", "Untitled"),
                    'H2O_rate': row.get('H2O_rate'),
                    'H2O_std': row.get('H2O_std'),
                    'ROS_rate': row.get('ROS_rate'),
                    'ROS_std': row.get('ROS_std'),
                    'Source': source_name
                })
        except Exception as e:
            print(f"ERROR loading {path}: {e}")
    
    # Process theoretical data
    if not theoretical_data.empty:
        theoretical_idx = len(index) + 1
        for row_idx, row in theoretical_data.iterrows():
            all_rows.append({
                'Index': f"{theoretical_idx}.{row_idx+1}",
                'Title': row.get("Title", "Untitled"),
                'H2O_rate': row.get('H2O_rate'),
                'H2O_std': row.get('H2O_std'),
                'ROS_rate': row.get('ROS_rate'),
                'ROS_std': row.get('ROS_std'),
                'Source': 'theoretical'
            })
    
    if all_rows:
        export_df = pd.DataFrame(all_rows)
        export_path = LIBRARY_DIR / "exported_rates.csv"
        export_df.to_csv(export_path, index=False)
        print(f"[EXPORTED] All rates saved to: {export_path}")
        return export_path
    else:
        print("[ERROR] No data to export")
        return None



if __name__ == "__main__":
    main()
