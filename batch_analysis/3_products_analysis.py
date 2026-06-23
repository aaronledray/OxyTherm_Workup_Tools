
import sys
from pathlib import Path

# Add the project root to sys.path
sys.path.append(str(Path(__file__).resolve().parent.parent))



import os
import argparse
import pandas as pd
import matplotlib.pyplot as plt

from core.pairing import build_catalase_pairs
from core.plotting_products import plot_products_analysis

from pathlib import Path

from core.pairing import build_catalase_pairs
from core.plotting_products import plot_products_analysis
from core.analysis_products import (
    pairwise_setter,
    calculate_rates,
    ProductsAnalysisExperiment,
    print_products_analysis_experiments,
    ORRExperiment
)






from core.analysis_products import (
    ProductsAnalysisExperiment,
    pairwise_setter,
    print_products_analysis_experiments,
)




from collections import defaultdict
from typing import List, Tuple, Dict





def load_results_with_averages(input_dir):
    path = os.path.join(input_dir, "output_files", "results_with_averages.csv")
    if not os.path.exists(path):
        raise FileNotFoundError(f"[ERROR] Cannot find: {path}")
    print(f"[LOAD] Found results_with_averages.csv at: {path}")
    return pd.read_csv(path)


import re
import sys






import re

def normalize_title(title):
    """
    Normalize a title for matching:
    - Replace multiple underscores with a single underscore
    - Lowercase
    - Remove 'CAT' (case-insensitive)
    - Strip trailing spaces
    """
    cleaned = re.sub(r'_+', '_', title)           # Collapse multiple underscores
    cleaned = cleaned.replace("CAT", "").lower()  # Remove 'CAT', lowercase
    cleaned = cleaned.strip()
    return cleaned



from difflib import get_close_matches
from fuzzywuzzy import fuzz, process
import sys



import re



from collections import defaultdict
import sys




import re





import re
import sys
from collections import defaultdict

def is_cat_title(title):
    """
    Returns True if the title indicates a catalase-containing sample.
    Matches strings like '_CAT_', '_cat', 'Catalase', etc.
    """
    return bool(re.search(r'(_cat_|_cat$|catalase)', title.lower()))













import re
import sys
from collections import defaultdict







# def normalize_experiment_title(title):
#     """
#     Normalize title for pairing:
#     - Lowercase
#     - Remove 'averaged'
#     - Remove '_catalase', '_cat'
#     - Remove '_NumX' and '_#' suffixes
#     - Collapse double underscores
#     """
#     title = title.lower()
#     title = title.replace(" averaged", "")
#     title = re.sub(r"(_catalase|_cat)(?=(_|$))", "", title)
#     title = re.sub(r"_num\d+", "", title)
#     title = re.sub(r"_\d+$", "", title)
#     title = title.replace("__", "_").strip("_")
#     return title




def normalize_experiment_title(title):
    """
    Normalize a title for pairing:
    - Lowercase
    - Remove 'averaged'
    - Remove '_cat' or '_catalase'
    - Remove trailing numbers (_1, _2, etc.)
    - Collapse underscores
    """
    title = title.lower().replace(" averaged", "")
    title = re.sub(r"(_catalase|_cat)(?=(_|$))", "", title)
    title = re.sub(r"_\d+$", "", title)
    title = re.sub(r"__+", "_", title).strip("_")
    return title



# def pair_cat_noncat_entries(experiments):
#     """
#     Pair CAT and non-CAT entries using normalized titles.
#     Supports both class objects and dicts.
#     Returns list of (noncat_index, cat_index) pairs.
#     """
#     groups = defaultdict(lambda: {'cat': None, 'noncat': None})

#     for i, exp in enumerate(experiments):
#         title = exp.title if hasattr(exp, 'title') else exp.get("Title")
#         if not title:
#             print(f"[WARN] Missing title at row {i}, skipping.")
#             continue

#         norm_title = normalize_experiment_title(title)
#         is_cat = '_catalase' in title.lower() or '_cat' in title.lower()

#         if is_cat:
#             groups[norm_title]['cat'] = i
#         else:
#             groups[norm_title]['noncat'] = i

#     pairs = []
#     unmatched = []

#     for key, entry in groups.items():
#         if entry['cat'] is not None and entry['noncat'] is not None:
#             pairs.append((entry['noncat'], entry['cat']))
#         else:
#             unmatched.append((key, entry))

#     # Display proposed pairs
#     print("\n🧪 Proposed Catalase / Non-Catalase Pairs:")
#     for noncat_idx, cat_idx in pairs:
#         t1 = experiments[noncat_idx].title if hasattr(experiments[noncat_idx], 'title') else experiments[noncat_idx]["Title"]
#         t2 = experiments[cat_idx].title if hasattr(experiments[cat_idx], 'title') else experiments[cat_idx]["Title"]
#         print(f"  - {t1:45s} ⇄ {t2}")




#     # Show unmatched
#     if unmatched:
#         print("\n⚠️ Unmatched constructs (only CAT or only non-CAT):")
#         for key, entry in unmatched:
#             if entry['cat'] is not None:
#                 t = experiments[entry['cat']].title if hasattr(experiments[entry['cat']], 'title') else experiments[entry['cat']]["Title"]
#                 print(f"  CAT only:     {t}")
#             if entry['noncat'] is not None:
#                 t = experiments[entry['noncat']].title if hasattr(experiments[entry['noncat']], 'title') else experiments[entry['noncat']]["Title"]
#                 print(f"  non-CAT only: {t}")

#     confirm = input("\nProceed with these pairs? (y/n): ").strip().lower()
#     if confirm != 'y':
#         print("[ABORT] Pairing aborted by user.")
#         sys.exit(0)

#     print(f"[INFO] Confirmed {len(pairs)} catalase/non-catalase pairs.\n")
#     return pairs




def pair_cat_noncat_entries(experiments):
    groups = defaultdict(lambda: {'cat': None, 'noncat': None})

    for i, exp in enumerate(experiments):
        title = exp.title if hasattr(exp, 'title') else exp.get("Title")
        if not title:
            continue

        is_cat = "_cat" in title.lower() or "catalase" in title.lower()
        norm_title = normalize_experiment_title(title)

        if is_cat:
            groups[norm_title]['cat'] = i
        else:
            groups[norm_title]['noncat'] = i

    # Now match
    pairs = []
    unmatched = []

    for key, entry in groups.items():
        if entry['cat'] is not None and entry['noncat'] is not None:
            pairs.append((entry['noncat'], entry['cat']))
        else:
            unmatched.append((key, entry))

    # Logging
    print("\n🧪 Proposed Catalase / Non-Catalase Pairs:")
    for noncat_idx, cat_idx in pairs:
        t1 = experiments[noncat_idx]["Title"]
        t2 = experiments[cat_idx]["Title"]
        print(f"  - {t1:40s} ⇄ {t2}")

    if unmatched:
        print("\n⚠️ Unmatched constructs:")
        for key, entry in unmatched:
            if entry['noncat'] is not None:
                print(f"  non-CAT only: {experiments[entry['noncat']]['Title']}")
            if entry['cat'] is not None:
                print(f"  CAT only:     {experiments[entry['cat']]['Title']}")

    confirm = input("\nProceed with these pairs? (y/n): ").strip().lower()
    if confirm != 'y':
        print("[ABORT] Pairing aborted by user.")
        sys.exit(0)

    print(f"[INFO] Confirmed {len(pairs)} catalase/non-catalase pairs.\n")
    return pairs















def plot_k1_k2_comparison(pairs, output_path, df):
    import matplotlib.pyplot as plt
    from pathlib import Path

    labels = []
    heights = []
    errors = []
    colors = []
    rate_types = []

    skipped_entries = 0
    skipped_titles = []

    seen = set()  # ADD THIS at the top of the function or loop

    for noncat_idx, cat_idx in pairs:
        noncat = df.iloc[noncat_idx]
        cat = df.iloc[cat_idx]
        base_label = noncat["Title"].replace(" averaged", "")

        for row, cat_status, color in [(noncat, "No CAT", "gray"), (cat, "+ CAT", "blue")]:
            
            rate_used = None
            rate_std = 0.0
            rate_type = None

            k1 = row.get("k1_minute_normalized")
            k2 = row.get("k2_minute_normalized")

            if pd.notna(k2):
                rate_used = abs(k2)
                rate_std = row.get("k2_minute_normalized_std", 0.0)
                rate_type = "k2"
            elif pd.notna(k1):
                rate_used = abs(k1)
                rate_std = row.get("k1_minute_normalized_std", 0.0)
                rate_type = "k1"

            if rate_used is not None:
                label_key = (row["Title"], cat_status, rate_type)
                if label_key in seen:
                    continue
                seen.add(label_key)

                label = f"{base_label} {cat_status} {rate_type}"
                labels.append(label)
                heights.append(rate_used)
                errors.append(rate_std if pd.notna(rate_std) else 0.0)
                colors.append(color)
                rate_types.append(rate_type)

            else:
                skipped_entries += 1
                skipped_titles.append(f"{row['Title']} ({cat_status})")
                print(f"[SKIP] {row['Title']} ({cat_status}): missing k1 ({k1}) and k2 ({k2})")

    # Plotting
    x = range(len(labels))
    fig, ax = plt.subplots(figsize=(12, 6))
    bars = ax.bar(x, heights, yerr=errors, capsize=4, color=colors)

    for i, (bar, rtype) in enumerate(zip(bars, rate_types)):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.1,
            rtype,
            ha="center",
            va="bottom",
            fontsize=8,
            rotation=0
        )

    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=45, ha='right')
    ax.set_ylabel("Rate (μM O₂ / min / μM enzyme)")
    ax.set_title("Catalase Effect on k1 and k2")
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.show()

    print(f"[PLOT] Saved k1/k2 comparison plot to: {output_path}")
    print(f"[SUMMARY] Total bars: {len(labels)} | Skipped entries: {skipped_entries}")

    # Save skipped entries to a text file
    if skipped_entries > 0:
        skip_log_path = Path(output_path).parent / "skipped_entries.txt"
        with open(skip_log_path, "w") as f:
            for title in skipped_titles:
                f.write(title + "\n")
        print(f"[INFO] Skipped entry titles saved to: {skip_log_path}")









def save_paired_results(pairs, output_csv):
    paired_rows = []
    for noncat, cat in pairs:
        paired_rows.append(noncat)
        paired_rows.append(cat)
    df_paired = pd.DataFrame(paired_rows)
    df_paired.to_csv(output_csv, index=False)
    print(f"[SAVE] Paired results written to: {Path(output_csv).resolve()}")











# Re-import everything after kernel reset
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import os
import re







def extract_rate_data(group, rate_cols):
    means, stds = [], []
    for col in rate_cols:
        values = group[col].dropna()
        if len(values) > 0:
            means.append(np.mean(np.abs(values)))
            stds.append(np.std(np.abs(values)))
        else:
            means.append(0)
            stds.append(0)
    return means, stds



import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import os





def plot_all_rates_barplot(df, output_path="ALL_ORR_barplot.png", font='DejaVu Sans', figsize=(10, 5)):
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd
    import os

    def simplify_name(title):
        base = title.replace('averaged', '')
        parts = base.split('_')
        parts = [p for p in parts if not p.isdigit() and p.lower() != 'vs']
        return ' '.join(sorted(set(parts))).strip()

    # ─── Filter for averaged entries ────────────────────────────────
    df = df.copy()
    df = df[df['Title'].str.contains('averaged', case=False, na=False)].copy()
    if df.empty:
        print("[WARNING] No 'averaged' rows found in input DataFrame.")
        return

    df['label'] = df['Title'].apply(simplify_name)

    # ─── Rate columns and matching std columns ──────────────────────
    col_std_map = {
        'linear_k1': 'linear_k1_std',
        'k1_minute_normalized': 'k1_minute_normalized_std',
        'k2_minute_normalized': 'k2_minute_normalized_std'
    }


    rate_cols = [col for col in col_std_map if col in df.columns]
    if not rate_cols:
        print("[ERROR] No valid rate columns found.")
        return





    # ─── Group and aggregate ────────────────────────────────────────
    grouped = df.groupby('label')
    labels = []
    bar_data = []

    for label, group in grouped:
        row = []
        for col in rate_cols:
            std_col = col_std_map[col]

            # Choose model-specific logic
            if col == 'k1_minute_normalized':
                # Accept both linear and k1_kmod, depending on model
                values = group.loc[group['fit_model'].isin(['linear', 'k1_kmod']), col].dropna()
                stds = group.loc[group['fit_model'].isin(['linear', 'k1_kmod']), std_col].fillna(0.0) if std_col in group else pd.Series([0.0] * len(values))
            elif col == 'k2_minute_normalized':
                values = group.loc[group['fit_model'] == 'k1_kmod', col].dropna()
                stds = group.loc[group['fit_model'] == 'k1_kmod', std_col].fillna(0.0) if std_col in group else pd.Series([0.0] * len(values))
            elif col == 'linear_k1':
                values = group.loc[group['fit_model'] == 'linear', col].dropna()
                stds = group.loc[group['fit_model'] == 'linear', std_col].fillna(0.0) if std_col in group else pd.Series([0.0] * len(values))
            else:
                values = pd.Series()
                stds = pd.Series()

            avg = abs(values.mean()) if not values.empty else 0.0
            std = stds.mean() if not stds.empty else 0.0
            row.append((avg, std))

        labels.append(label)
        bar_data.append(row)





    bar_data = np.array(bar_data, dtype=object)
    n_groups = len(labels)
    n_bars_per_group = len(rate_cols)
    bar_width = 0.15
    x = np.arange(n_groups)

    # ─── Plot ────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=figsize)

    for i in range(n_bars_per_group):
        offset = (i - n_bars_per_group / 2) * bar_width + bar_width / 2
        heights = [bar_data[j][i][0] for j in range(n_groups)]
        errors = [bar_data[j][i][1] for j in range(n_groups)]
        ax.bar(x + offset, heights, yerr=errors, width=bar_width, label=rate_cols[i], capsize=3)

    # ─── Formatting ─────────────────────────────────────────────────
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=7, fontname=font)
    ax.set_ylabel(r'$\mu$M O$_2$ · $\mu$M$^{-1}$ enzyme · min$^{-1}$', fontsize=9, fontname=font)
    ax.tick_params(axis='y', labelsize=7)
    ax.legend(fontsize=7)
    ax.set_title("All ORR Rates", fontsize=10, fontname=font)
    fig.subplots_adjust(left=0.15, right=0.95, bottom=0.25)

    plt.savefig(output_path, dpi=300)
    plt.show()
    plt.close()
    print(f"[PLOT] Saved all-rates barplot to: {output_path}")










import argparse
import os
from pathlib import Path
import pandas as pd
import copy



import argparse
import os
from pathlib import Path
import pandas as pd
import copy



import argparse
import os
from pathlib import Path
import pandas as pd
import copy








import argparse
import os




import os
import argparse
import pandas as pd
import matplotlib.pyplot as plt




def confirm_pairs(index_pairs, experiments, label=""):
    if not index_pairs:
        print(f"[WARN] No {label} pairs found.")
        return False

    print(f"\n[INFO] Proposed {label.upper()} pairs:")
    for idx_a, idx_b in index_pairs:
        try:
            a = experiments[idx_a]
            b = experiments[idx_b]
            print(f"  → {a.title}  ⟷  {b.title}")
        except (IndexError, AttributeError) as e:
            print(f"[ERROR] Invalid pair ({idx_a}, {idx_b}): {e}")
            return False

    response = input("\nProceed with these pairs? (y/n): ")
    return response.lower().startswith("y")








def convert_pairs_to_experiments(
    pairs: List[Tuple[int, int]],
    all_experiments: List[Dict],
    rate_col: str,
    stdev_col: str,
    fit_model: str,
    rate_type: str
) -> List[ProductsAnalysisExperiment]:
    results = []

    for noncat_idx, cat_idx in pairs:
        noncat = all_experiments[noncat_idx]
        cat = all_experiments[cat_idx]

        exp = ProductsAnalysisExperiment(
            title=f"{noncat['Title']} vs {cat['Title']}",
            fit_model=fit_model,
            rate_type=rate_type,

            # Use rate_col and stdev_col as H2O and ROS data
            H2O_rate=noncat.get(rate_col),
            ROS_rate=cat.get(rate_col),
            H2O_std=noncat.get(stdev_col),
            ROS_std=cat.get(stdev_col),

            # Enzymatic rate (just alias ROS rate here)
            rate=cat.get(rate_col),
            rate_std=cat.get(stdev_col),

            # Map enzyme_concentration → concentration
            concentration=cat.get("enzyme_concentration"),

            # Map pH directly
            pH=cat.get("pH"),

            # If you compute apparent catalytic rate, add it here
            apparent_catalytic_rate=None,
            apparent_catalytic_rate_std=None,
        )

        results.append(exp)

    return results





import os
import pandas as pd
import matplotlib.pyplot as plt
import argparse






# ─── Handle Missing Std Columns with Fallback ─────────────────────────────────────

def fill_missing_std(df, rate_col, std_col):
    if rate_col not in df.columns:
        print(f"[WARN] Rate column '{rate_col}' missing entirely — skipping std fallback.")
        return df

    if std_col not in df.columns:
        print(f"[INFO] Std column '{std_col}' missing. Creating with zeros.")
        df[std_col] = 0.0
    else:
        null_std_count = df[std_col].isnull().sum()
        if null_std_count > 0:
            print(f"[INFO] Filling {null_std_count} missing values in '{std_col}' with 0.0.")
            df[std_col] = df[std_col].fillna(0.0)
    return df





import csv
from datetime import date








def export_orr_results(paired_experiments, output_path):
    from datetime import date
    import csv

    with open(output_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Title", "Background Slope", "Background R²",
            "Catalytic Slope", "Catalytic R²",
            "Enzymatic Rate (uMol O2/uMol enzyme/min)",
            "Enzymatic Rate (uMol O2/uMol enzyme/min)_std",
            "concentration",
            "apparent_catalytic_rate", "apparent_catalytic_rate_std",
            "H2O_rate", "H2O_std", "ROS_rate", "ROS_std",
            "pH", "processing_date"
        ])
        
        for expt in paired_experiments:
            title = getattr(expt, "custom_title", getattr(expt, "title", ""))

            writer.writerow([
                title,
                "",  # Background Slope
                "",  # Background R²
                "",  # Catalytic Slope
                "",  # Catalytic R²
                getattr(expt, "rate", ""),
                getattr(expt, "rate_std", ""),
                getattr(expt, "concentration", ""),
                getattr(expt, "apparent_catalytic_rate", ""),
                getattr(expt, "apparent_catalytic_rate_std", ""),
                getattr(expt, "H2O_rate", ""),
                getattr(expt, "H2O_std", ""),     # use standardized field name
                getattr(expt, "ROS_rate", ""),
                getattr(expt, "ROS_std", ""),     # use standardized field name
                getattr(expt, "pH", ""),
                date.today().isoformat()
            ])

    print(f"[EXPORT] Paired ORR results saved to: {output_path}")






def select_experiments_for_export(linear, k1, k2):
    """
    Presents all available experiments in a numbered CLI list across categories.
    Returns a flat list of experiments selected by the user.
    """
    all_experiments = []
    index_to_exp = {}

    print("\n[SELECT EXPERIMENTS TO EXPORT]")
    idx = 0
    for group_name, group in [("linear", linear), ("k1", k1), ("k2", k2)]:
        if group:
            for exp in group:
                label = getattr(exp, "title", f"{group_name}_exp_{idx}")
                print(f"{idx}. [{group_name}] {label}")
                index_to_exp[idx] = exp
                all_experiments.append(exp)
                idx += 1

    selected = input("Enter indices of experiments to export (e.g. 1,3,7): ").strip()
    selected_indices = [int(s) for s in selected.split(",") if s.strip().isdigit()]
    return [index_to_exp[i] for i in selected_indices if i in index_to_exp]










def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input_dir", required=True)
    parser.add_argument("--output_dir", default=None)
    args = parser.parse_args()


    from pathlib import Path

    input_dir = Path(args.input_dir.rstrip("/"))
    output_dir = Path(args.output_dir.rstrip("/")) if args.output_dir else input_dir / "output_files"
    input_csv = input_dir / "output_files" / "results_with_averages.csv"

    # Ensure output_files directory exists
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"[INFO] Reading input: {input_csv}")
    df = pd.read_csv(input_csv)
    print(df)
    print(f"[INFO] Saving outputs to: {output_dir}")



        # Apply to all known rate types
    df = fill_missing_std(df, "k1_minute_normalized", "k1_minute_normalized_std")
    df = fill_missing_std(df, "k2_minute_normalized", "k2_minute_normalized_std")







    # if "linear_k1" in df.columns:
    #     linear_df = df[
    #         (df["fit_model"] == "fit_linear_k1") & 
    #         (df["Title"].str.contains("averaged", case=False, na=False)) & 
    #         (df["linear_k1"].notnull())
    #     ]
    #     print(linear_df)


    #     linear_pairs = pair_cat_noncat_entries(linear_df.to_dict(orient="records"))

    #     if linear_pairs:
    #         #experiments = convert_pairs_to_experiments(linear_pairs, "linear_k", "linear_k_stdev", "linear", "linear")

    #         linear_experiments = convert_pairs_to_experiments(
    #             linear_pairs,
    #             linear_df.to_dict(orient="records"),
    #             "linear_k1",
    #             "linear_k1_std",
    #             "linear",
    #             "linear"
    #         )



    #         plot_products_analysis(
    #             linear_experiments,
    #             os.path.join(output_dir, "products_analysis_linear"),
    #             "Products Analysis (Linear Fit)",
    #             #y_min_val=-30,
    #             #y_max_val=30,
    #             )



    # else:
    #     print("[INFO] 'linear_k1' column not found — skipping linear_k1 analysis.")
    #     linear_df = pd.DataFrame()  # fallback empty DataFrame if needed later



    if "k1_minute_normalized" in df.columns:
        linear_df = df[
            (df["fit_model"] == "linear_k1") &
            (df["Title"].str.contains("averaged", case=False, na=False)) &
            (df["k1_minute_normalized"].notnull()) &
            (df["k1_minute_normalized_std"].notnull())
        ]
        print("[INFO] Linear averaged entries:")
        print(linear_df)

        linear_pairs = pair_cat_noncat_entries(linear_df.to_dict(orient="records"))

        if linear_pairs:
            linear_experiments = convert_pairs_to_experiments(
                linear_pairs,
                linear_df.to_dict(orient="records"),
                "k1_minute_normalized",
                "k1_minute_normalized_std",
                "linear_k1",
                "linear"
            )

            plot_products_analysis(
                linear_experiments,
                os.path.join(output_dir, "products_analysis_linear"),
                "Products Analysis (Linear Fit)"
            )
        else:
            print("[INFO] No linear catalase/non-catalase pairs found.")
    else:
        print("[SKIP] 'k1_minute_normalized' not found. Skipping linear analysis.")









    # === K1 Analysis (if data exists) ===
    if {"k1_minute_normalized", "k1_minute_normalized_std"}.issubset(df.columns):
        k1_df = df[
            (df["fit_model"] == "fit_k1_kmod") &
            (df["Title"].str.contains("averaged", case=False, na=False)) &
            (df["k1_minute_normalized"].notnull()) &
            (df["k1_minute_normalized_std"].notnull())
        ]
        k1_records = k1_df.to_dict(orient="records")
        k1_pairs = pair_cat_noncat_entries(k1_records)


        print(k1_df)


        if k1_pairs:
            k1_experiments = convert_pairs_to_experiments(
                k1_pairs,
                k1_records,
                "k1_minute_normalized",
                "k1_minute_normalized_std",
                "k1_kmod",
                "k1"
            )
            plot_products_analysis(
                k1_experiments,
                os.path.join(output_dir, "products_analysis_k1"),
                "Products Analysis (Two-k Fit, k1)",
                #y_min_val=-10,
                #y_max_val=10,
            )
        else:
            print("[INFO] No k1 catalase/non-catalase pairs found.")
    else:
        print("[SKIP] 'k1_minute_normalized[_std]' not found. Skipping K1 analysis.")







    # === K2 Analysis (if data exists) ===
    if {"k2_minute_normalized", "k2_minute_normalized_std"}.issubset(df.columns):
        k2_df = df[
            (df["fit_model"] == "fit_k1_kmod") & 
            (df["Title"].str.contains("averaged", case=False, na=False)) & 
            (df["k2_minute_normalized"].notnull()) &
            (df["k2_minute_normalized_std"].notnull())
        ]
        k2_records = k2_df.to_dict(orient="records")
        k2_pairs = pair_cat_noncat_entries(k2_records)

        if k2_pairs:
            k2_experiments = convert_pairs_to_experiments(
                k2_pairs,
                k2_records,
                "k2_minute_normalized",
                "k2_minute_normalized_std",
                "k1_kmod",
                "k2"
            )
            plot_products_analysis(
                k2_experiments,
                os.path.join(output_dir, "products_analysis_k2"),
                "Products Analysis (Two-k Fit, k2)",
                #y_min_val=-10,
                #y_max_val=10,
            )
        else:
            print("[INFO] No k2 catalase/non-catalase pairs found.")
    else:
        print("[SKIP] 'k2_minute_normalized[_std]' not found. Skipping K2 analysis.")








    # === First-Order k1 Analysis ===
    if {"first_order_k1", "first_order_k1_std"}.issubset(df.columns):
        fo_df = df[
            (df["fit_model"] == "first_order_k1") &
            (df["Title"].str.contains("averaged", case=False, na=False)) &
            (df["k1_minute_normalized"].notnull()) &
            (df["k1_minute_normalized_std"].notnull())
        ]
        fo_records = fo_df.to_dict(orient="records")
        fo_pairs = pair_cat_noncat_entries(fo_records)

        if fo_pairs:
            fo_experiments = convert_pairs_to_experiments(
                fo_pairs,
                fo_records,
                "k1_minute_normalized",
                "k1_minute_normalized_std",
                "first_order_k1",
                "first_order_k1"
            )
            plot_products_analysis(
                fo_experiments,
                os.path.join(output_dir, "products_analysis_first_order_k1"),
                "Products Analysis (First-Order Fit)",
                #y_min_val=-10,
                #y_max_val=10,
            )
        else:
            print("[INFO] No first-order catalase/non-catalase pairs found.")
    else:
        print("[SKIP] 'first_order_k1[_std]' not found. Skipping First-Order analysis.")




    print("\n[FINISHED] ORR products analysis complete.")









    # export_sets = {
    #     "linear": linear_experiments if "linear_experiments" in locals() else None,
    #     "k1": k1_experiments if "k1_experiments" in locals() else None,
    #     "k2": k2_experiments if "k2_experiments" in locals() else None,
    #     "first_order_k1": fo_experiments if "fo_experiments" in locals() else None
    # }


    # print("\n[EXPORT OPTIONS] Choose datasets to export:")


    # for name, expts in export_sets.items():
    #     if expts:
    #         response = input(f"\nExport '{name}' dataset? (y/n): ").strip().lower()
    #         if response == "y":
    #             filename = f"paired_ORR_export_{name}.csv"
    #             output_path = output_dir / filename
    #             if output_path.exists():
    #                 confirm = input(f"[WARN] '{filename}' already exists. Overwrite? (y/n): ").strip().lower()
    #                 if confirm != "y":
    #                     print("[SKIP] Export cancelled.")
    #                     continue



    #             for i, expt in enumerate(expts):
    #                 current_title = getattr(expt, "title", f"Experiment_{i+1}")
    #                 print(f"\nCurrent title: '{current_title}'")
    #                 print("e.g. 'HCO-APX-A43Y + Cu(II)'")
    #                 new_title = input("Provide new title? (leave blank to keep current): ").strip()
    #                 if new_title:
    #                     expt.custom_title = new_title  # Store it separately


    #             for expt in linear_experiments:
    #                 print(f"[DEBUG] {expt.title}: H2O_std={expt.H2O_std}, ROS_std={expt.ROS_std}, pH={expt.pH}, concentration={expt.concentration}")

    #             # Final export
    #             export_orr_results(expts, output_path)
    #     else:
    #         print(f"[SKIP] No data available for '{name}' dataset.")






    selected_experiments = select_experiments_for_export(
        linear_experiments if "linear_experiments" in locals() else [],
        k1_experiments if "k1_experiments" in locals() else [],
        k2_experiments if "k2_experiments" in locals() else [],
    )

    if not selected_experiments:
        print("[INFO] No experiments selected.")
    else:
        # Ask for optional title overrides
        for i, expt in enumerate(selected_experiments):
            current_title = getattr(expt, "title", f"Experiment_{i+1}")
            print(f"\nCurrent title: '{current_title}'")
            new_title = input("Provide new title? (leave blank to keep current): ").strip()
            if new_title:
                expt.custom_title = new_title

        output_path = output_dir / "exported" / "paired_ORR_export_custom.csv"
        if output_path.exists():
            confirm = input(f"[WARN] '{output_path.name}' already exists. Overwrite? (y/n): ").strip().lower()
            if confirm != "y":
                print("[SKIP] Export cancelled.")
        else:
            export_orr_results(selected_experiments, output_path)



if __name__ == "__main__":
    main()






# - [ ] UPDATE to include the additional model!!!



