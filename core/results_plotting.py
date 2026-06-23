import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict
import os
import re
import pandas as pd







# def plot_grouped_enzymatic_rate(
#     results_df,
#     column_to_plot,
#     group_keyword_map=None,
#     group_order=None,
#     figsize=(10, 6),
#     figure_title='O.R.R. Enzymatic Rates',
#     ylabel=r'$\mu$M O$_2$ · $\mu$M$^{-1}$ enzyme · min$^{-1}$',
#     rotation=45,
#     output_file='comparison_plot.png',
#     y_max_override=None,
#     sort=False,
#     n_threshold=1
# ):
#     """
#     Plot grouped or ungrouped bars with error caps and n=1 labeling.
#     """
#     std_col = column_to_plot + '_std'
#     has_std = std_col in results_df.columns

#     df = results_df.dropna(subset=[column_to_plot]).copy()
#     df[std_col] = df[std_col].fillna(0) if has_std else 0

#     construct_data = defaultdict(dict)
#     averaged_titles = df[df['Title'].str.endswith("averaged")]['Title'].tolist()
#     averaged_bases = [title.replace(" averaged", "") for title in averaged_titles]

#     for _, row in df.iterrows():
#         title = row['Title']
#         is_avg = title.endswith("averaged")
#         normalized_title = re.sub(r'[-_\s]+', '_', title.replace(" averaged", ""))
#         base = re.sub(r'(_\d+)?$', '', normalized_title)

#         if not is_avg and base in averaged_bases:
#             continue

#         group = 'All'
#         if group_keyword_map:
#             for group_label, keyword in group_keyword_map.items():
#                 if keyword in title:
#                     match = re.match(r'(.+?)_KPI[67]', normalized_title)
#                     base = match.group(1) if match else base
#                     group = group_label
#                     break

#         construct_data[base][group] = {
#             'mean': abs(row[column_to_plot]),
#             'std': row[std_col],
#             'n': int(row.get('n', 1)) if not pd.isna(row.get('n', 1)) else 1
#         }


#     group_labels = group_order if group_keyword_map else ['All']
#     group_colors = {label: color for label, color in zip(group_labels, ['black', 'blue', 'gray'])}

#     constructs = sorted(construct_data.keys())
#     if sort:
#         constructs.sort(key=lambda k: construct_data[k][group_labels[0]].get('mean', np.nan))

#     n_constructs = len(constructs)
#     n_groups = len(group_labels)
#     x = np.arange(n_constructs)
#     bar_width = 0.8 / n_groups

#     # fig, ax = plt.subplots(figsize=figsize)
    
#     # Dynamically scale figure width based on number of constructs
#     base_width_per_bar = 0.5  # <-- change this number to control density
#     fig_width = max(base_width_per_bar * n_constructs, 4)  # minimum width of 4
#     fig, ax = plt.subplots(figsize=(fig_width, figsize[1]))  # scale x, keep y as-is

#     for i, group in enumerate(group_labels):
#         bar_positions = x + i * bar_width
#         heights, stds = [], []

#         for construct in constructs:
#             entry = construct_data[construct].get(group, None)
#             if entry:
#                 heights.append(entry['mean'])
#                 stds.append(entry['std'])
#             else:
#                 heights.append(0)
#                 stds.append(0)

#         color = group_colors.get(group, 'gray')
#         ax.bar(bar_positions, heights, width=bar_width, label=group, color=color)

#         for j, construct in enumerate(constructs):
#             entry = construct_data[construct].get(group, None)
#             if not entry:
#                 continue
#             h, s, n = entry['mean'], entry['std'], entry['n']
#             xi = bar_positions[j]

#             if s > 0:
#                 cap_width = bar_width * 0.5
#                 y_top = h + s
#                 ax.vlines(xi, h, y_top, color=color, linewidth=1.2)
#                 ax.hlines(y_top, xi - cap_width/2, xi + cap_width/2, color=color, linewidth=1.2)

#             if n <= n_threshold:
#                 ax.text(xi, h + 0.03, f'n={n}', ha='center', va='bottom', fontsize=8)

#     max_y = max(
#         (entry['mean'] + entry['std']
#          for construct in construct_data.values()
#          for entry in construct.values()),
#         default=1
#     )
#     y_max = y_max_override if y_max_override is not None else max_y * 1.2
#     ax.set_ylim(0, y_max)

#     ax.set_xticks(x + bar_width * (n_groups - 1) / 2)
#     ax.set_xticklabels(constructs, rotation=rotation, ha='right')
#     ax.set_ylabel(ylabel)
#     ax.set_title(figure_title)
#     if len(group_labels) > 1:
#         ax.legend()
#     plt.tight_layout()
#     plt.savefig(output_file, dpi=300, bbox_inches='tight')
#     plt.show()
#     plt.close()





# def simplify_name(title):
#     title = title.replace(" averaged", "").strip()
#     title = title.replace("-", "_")
#     title = re.sub(r"_cat(_|$)", "_", title, flags=re.IGNORECASE)
#     title = re.sub(r"_+", "_", title)
#     return title.strip("_").lower()




import re

# def simplify_name(title):
#     title = title.replace(" averaged", "").strip()
#     title = title.replace("-", "_")
#     title = re.sub(r"_cat(_|$)", "_", title, flags=re.IGNORECASE)
#     title = re.sub(r"_+", "_", title)  # collapse multiple underscores
#     return title.strip("_").lower()


def normalize_for_plotting_title(title: str) -> str:
    """
    Normalize title for plotting:
    - Lowercase
    - Replace hyphens with underscores
    - Collapse multiple underscores
    - Keep CAT/non-CAT and KPI6/KPI7 distinction
    - Preserve all tokens except trailing ' averaged'
    """
    title = title.replace(" averaged", "")
    title = title.lower().replace("-", "_")
    title = re.sub(r"_+", "_", title)
    return title.strip("_")


# def normalize_experiment_title(title):
#     title = title.lower()
#     title = title.replace(" averaged", "")
#     title = re.sub(r"_num\d+|_rep\d+|_\d+$", "", title)
#     title = re.sub(r"_+", "_", title)
#     return title.strip("_")




# def simplify_for_averaging(title):
#     title = title.replace(" averaged", "").strip()
#     title = title.replace("-", "_")
#     title = re.sub(r"_num\d+|_rep\d+|_\d+$", "", title, flags=re.IGNORECASE)
#     title = re.sub(r"_+", "_", title)
#     return title.strip("_").lower()


import re

def normalize_experiment_title(title):
    title = title.lower()
    title = title.replace(" averaged", "")
    title = re.sub(r"_num\d+|_rep\d+|_\d+$", "", title)
    title = title.replace("-", "_")
    title = re.sub(r"__+", "_", title)  # collapse accidental multiple underscores
    return title.strip("_")


def simplify_for_averaging(title):
    title = title.lower().replace(" averaged", "").strip()
    title = title.replace("-", "_")
    title = re.sub(r"_num\d+|_rep\d+|_\d+$", "", title, flags=re.IGNORECASE)
    title = re.sub(r"__+", "_", title)  # collapse accidental double underscores
    return title.strip("_")









import re
from collections import defaultdict
import numpy as np
import matplotlib.pyplot as plt
import os






def plot_grouped_enzymatic_rate(
    results_df,
    column_to_plot,
    group_keyword_map=None,
    group_order=None,
    figsize=(10, 6),
    figure_title='O.R.R. Enzymatic Rates',
    ylabel=r'O$_2$ reduction rate (min$^{-1}$)',
    rotation=45,
    output_file='comparison_plot.png',
    y_max_override=None,
    sort=False,
    n_threshold=1
):
    """
    Plot grouped or ungrouped bars with error caps and n=1 labeling.

    Saves both PNG and PDF, adds whitespace, and prettifies construct labels.

    """


    std_col = column_to_plot + '_std'
    has_std = std_col in results_df.columns

    df = results_df.dropna(subset=[column_to_plot]).copy()
    df[std_col] = df[std_col].fillna(0) if has_std else 0

    construct_data = defaultdict(dict)


    print(f"[DEBUG] Plotting column: {column_to_plot}")
    print(f"[DEBUG] Total entries in DataFrame: {len(df)}")
    print(f"[DEBUG] Unique titles passed in:\n{df['Title'].unique().tolist()}")

    for _, row in df.iterrows():
        title = row['Title']
        group = 'All'


        norm_name = normalize_for_plotting_title(title)

        if group_keyword_map:
            for group_label, keyword in group_keyword_map.items():
                if keyword.lower() in title.lower():
                    group = group_label
                    break



        construct_data[norm_name][group] = {
            'mean': abs(row[column_to_plot]),
            'std': row.get(std_col, 0.0),
            'n': int(row.get('n', 1)) if not pd.isna(row.get('n', 1)) else 1
        }


    print("\n[DEBUG] Constructs prepared for plotting:")
    for construct, groups in construct_data.items():
        print(f"  {construct}:")
        for grp, val in groups.items():
            print(f"    - group={grp}, mean={val['mean']}, std={val['std']}, n={val['n']}")


    group_labels = group_order if group_keyword_map else ['All']
    group_colors = {label: color for label, color in zip(group_labels, ['black', 'blue', 'gray'])}

    constructs = sorted(construct_data.keys())
    if sort:
        constructs.sort(key=lambda k: construct_data[k][group_labels[0]].get('mean', np.nan))

    n_constructs = len(constructs)
    n_groups = len(group_labels)
    x = np.arange(n_constructs)
    bar_width = 0.8 / n_groups

    # Scale width by number of bars
    base_width_per_bar = 0.5
    fig_width = max(base_width_per_bar * n_constructs, 1)
    fig, ax = plt.subplots(figsize=(fig_width, figsize[1]))

    for i, group in enumerate(group_labels):
        bar_positions = x + i * bar_width
        heights, stds = [], []

        for construct in constructs:
            entry = construct_data[construct].get(group)
            if entry:
                heights.append(entry['mean'])
                stds.append(entry['std'])
            else:
                heights.append(0)
                stds.append(0)

        color = group_colors.get(group, 'gray')
        ax.bar(bar_positions, heights, width=bar_width, label=group, color=color)

        for j, construct in enumerate(constructs):
            entry = construct_data[construct].get(group)
            if not entry:
                continue
            h, s, n = entry['mean'], entry['std'], entry['n']
            xi = bar_positions[j]

            if s > 0:
                cap_width = bar_width * 0.5
                y_top = h + s
                ax.vlines(xi, h, y_top, color=color, linewidth=1.2)
                ax.hlines(y_top, xi - cap_width/2, xi + cap_width/2, color=color, linewidth=1.2)

            if n <= n_threshold:
                ax.text(xi, h + 0.03, f'n={n}', ha='center', va='bottom', fontsize=8)

    max_y = max(
        (entry['mean'] + entry['std']
         for group in construct_data.values()
         for entry in group.values()),
        default=1
    )
    y_max = y_max_override if y_max_override is not None else max_y * 1.2
    ax.set_ylim(0, y_max)


    # Cleaned construct labels (underscores → spaces)
    cleaned_labels = [label.replace('_', ' ') for label in constructs]

    ax.set_xticks(x + bar_width * (n_groups - 1) / 2)
    ax.set_xticklabels(cleaned_labels, rotation=rotation, ha='right')
    ax.set_ylabel(ylabel)
    ax.set_title(figure_title)
    if len(group_labels) > 1:
        ax.legend()

    plt.subplots_adjust(left=0.15, right=0.95, top=0.88, bottom=0.25)
    plt.tight_layout()

    png_path = output_file if output_file.endswith('.png') else output_file + ".png"
    pdf_path = os.path.splitext(png_path)[0] + ".pdf"

    plt.savefig(png_path, dpi=300, bbox_inches='tight')
    plt.savefig(pdf_path, dpi=300, bbox_inches='tight')
    print(f"[SAVED] Plot saved to: {png_path} and {pdf_path}")

    plt.show()
    plt.close()









# def build_lists_of_rows_to_average_from_titles(results_df):
#     """
#     Groups rows by normalized base titles for averaging.
#     Strips suffixes like _Num1, _Try2, _Rep3, _1, etc.
#     Skips rows containing 'averaged' in title.
#     Preserves CAT/non-CAT and KPI6/KPI7 distinctions.
#     """
#     import re
#     from collections import defaultdict

#     groups = defaultdict(list)

#     for idx, title in enumerate(results_df['Title']):
#         if 'averaged' in title.lower():
#             continue

#         # Normalize hyphens to underscores
#         title = title.replace('-', '_')

#         # Strip replicate suffix (_Num1, _Rep2, _3, etc.)
#         base_title = re.sub(r'(_(Num|Try|Rep|Repeat|Trial)?\d+)$', '', title, flags=re.IGNORECASE)

#         # Clean double underscores
#         base_title = re.sub(r'_+', '_', base_title).strip('_')

#         groups[base_title].append(idx)

#     return list(groups.values())



# def build_lists_of_rows_to_average_from_titles(results_df):
#     """
#     Groups rows by normalized base titles for averaging.

#     - Strips suffixes like _Num1, _Try2, _Rep3, _1, etc.
#     - Skips rows containing 'averaged' in title.
#     - Preserves CAT/non-CAT, KPI6/KPI7, and construct identity (e.g., HCO_APX vs SiR_APX).
#     """
#     import re
#     from collections import defaultdict

#     groups = defaultdict(list)

#     for idx, title in enumerate(results_df['Title']):
#         if 'averaged' in title.lower():
#             continue

#         # Normalize all hyphens to underscores
#         title = title.replace('-', '_')

#         # Strip replicate suffixes (_Num1, _Rep2, _Trial3, _4, etc.)
#         base_title = re.sub(r'(_(num|try|rep|repeat|trial)?\d+)$', '', title, flags=re.IGNORECASE)

#         # Collapse multiple underscores, strip leading/trailing
#         base_title = re.sub(r'_+', '_', base_title).strip('_')

#         groups[base_title].append(idx)

#     return list(groups.values())







def build_lists_of_rows_to_average_from_titles(results_df):
    """
    Groups rows by normalized base titles for averaging.

    - Strips suffixes like _Num1, _Try2, _Rep3, _1, etc.
    - Skips rows containing 'averaged' in title.
    - Preserves CAT/non-CAT, KPI6/KPI7, and construct identity (e.g., HCO_APX vs SiR_APX).
    - Prints groupings for debugging.
    """
    import re
    from collections import defaultdict

    groups = defaultdict(list)

    for idx, title in enumerate(results_df['Title']):
        original_title = title

        if 'averaged' in title.lower():
            continue

        # Normalize hyphens and collapse multiple underscores
        title = title.replace('-', '_')
        title = re.sub(r'(_(num|try|rep|repeat|trial)?\d+)$', '', title, flags=re.IGNORECASE)
        title = re.sub(r'_+', '_', title).strip('_')

        groups[title].append(idx)

    print("[DEBUG] Grouping summary for averaging:")
    for base, indices in groups.items():
        # print(f"  → {base} ({len(indices)} entries): {[results_df.loc[i, 'Title'] for i in indices]}")
        print(f"  → {base} ({len(indices)} entries): {[results_df.iloc[i]['Title'] for i in indices]}")

    return list(groups.values())







import numpy as np
import pandas as pd











# def average_selected_rows(results_df, lists_of_rows, column_to_average, omit_indices=None, output_column=None):
#     """
#     Averages selected rows by groups, writing result to `output_column`.
#     Clusters by name, then by fit_model type.
#     Handles all declared fit_model types: 'linear_k1', 'k1_kmod', 'first_order_k1'.
#     """
#     omit_indices = omit_indices or set()
#     output_column = output_column or column_to_average
#     std_col = output_column + "_std"

#     new_rows = []

#     for rows in lists_of_rows:
#         # Skip entirely if all rows are omitted
#         valid_rows = [idx for idx in rows if idx not in omit_indices]
#         if not valid_rows:
#             continue

#         selected = results_df.loc[valid_rows].copy()

#         # Fallback inference of fit_model (if missing)
#         if "fit_model" not in selected.columns:
#             selected["fit_model"] = selected.get("kmod", pd.Series([np.nan] * len(selected))).apply(
#                 lambda x: "k1_kmod" if pd.notna(x) else "linear_k1"
#             )

#         for model in selected["fit_model"].unique():
#             model_subset = selected[selected["fit_model"] == model]

#             if model_subset[column_to_average].isna().all():
#                 continue

#             average_value = model_subset[column_to_average].mean()
#             std_value = model_subset[column_to_average].std()

#             average_row = pd.Series({col: np.nan for col in results_df.columns})


#             average_row[output_column] = average_value


            
#             average_row[std_col] = std_value
#             average_row["n"] = len(model_subset)




#             for idx, title in enumerate(results_df['Title']):
#                 if 'averaged' in title.lower():
#                     continue

#                 base_title = re.sub(r'(_?(cat)?(_?(Num|Try|Rep|Repeat|Trial)?)?\d+)$', '', title, flags=re.IGNORECASE)
#                 base_title = base_title.replace('__', '_').strip('_')

#                 print(f"[DEBUG] Title: {title} → Base title: {base_title}")

#                 groups[base_title].append(idx)


#             average_row["Title"] = str(f"{base_title} averaged")
#             #average_row["Title"] = str(f"{base_title} averaged")
#             average_row["fit_model"] = str(model)

#             new_rows.append(average_row)

#     if new_rows:
#         results_df = pd.concat([results_df, pd.DataFrame(new_rows)], ignore_index=True)

#     return results_df



import numpy as np
import pandas as pd
import re




def average_selected_rows(results_df, lists_of_rows, column_to_average, omit_indices=None, output_column=None):
    """
    Averages selected rows by groups, writing result to `output_column`.
    Handles 'linear_k1', 'k1_kmod', 'first_order_k1'.
    """
    omit_indices = omit_indices or set()
    output_column = output_column or column_to_average
    std_col = output_column + "_std"

    new_rows = []

    for rows in lists_of_rows:
        valid_rows = [idx for idx in rows if idx not in omit_indices]
        if not valid_rows:
            continue

        selected = results_df.loc[valid_rows].copy()

        # Fallback: infer fit_model if missing
        if "fit_model" not in selected.columns:
            selected["fit_model"] = selected.get("kmod", pd.Series([np.nan] * len(selected))).apply(
                lambda x: "k1_kmod" if pd.notna(x) else "linear_k1"
            )

        for model in selected["fit_model"].unique():
            model_subset = selected[selected["fit_model"] == model]

            if model_subset[column_to_average].isna().all():
                continue

            average_value = model_subset[column_to_average].mean()
            std_value = model_subset[column_to_average].std()

            # average_row = pd.Series({col: np.nan for col in results_df.columns})
            average_row = pd.Series({col: np.nan for col in results_df.columns}, dtype=object)

            average_row[output_column] = average_value
            average_row[std_col] = std_value
            average_row["n"] = len(model_subset)

            # Compute base_title from first entry in subset
            first_title = str(model_subset["Title"].iloc[0])
            # base_title = re.sub(r'(_?(cat)?(_?(Num|Try|Rep|Repeat|Trial)?)?\d+)$', '', first_title, flags=re.IGNORECASE)
            base_title = re.sub(r'(_(cat)?(Num|Try|Rep|Repeat|Trial)?\d+)$', '', first_title, flags=re.IGNORECASE)

            base_title = base_title.replace('__', '_').strip('_')

            average_row["Title"] = f"{base_title} averaged"
            average_row["fit_model"] = model

            new_rows.append(average_row)

    if new_rows:
        results_df = pd.concat([results_df, pd.DataFrame(new_rows)], ignore_index=True)

    return results_df






def average_selected_rows_multiple_columns(results_df, lists_of_rows, columns_to_average, omit_indices=None):
    """
    Averages selected rows by groups, writing results to `column` and `column_std` for each in `columns_to_average`.
    Handles all declared fit_model types: 'linear_k1', 'k1_kmod', 'first_order_k1'.
    """
    import re
    import numpy as np
    import pandas as pd

    omit_indices = omit_indices or set()
    new_rows = []

    for rows in lists_of_rows:
        valid_rows = [idx for idx in rows if idx not in omit_indices]
        if not valid_rows:
            continue

        selected = results_df.loc[valid_rows].copy()

        # Infer fit_model if not present
        if "fit_model" not in selected.columns:
            selected["fit_model"] = selected.get("kmod", pd.Series([np.nan] * len(selected))).apply(
                lambda x: "k1_kmod" if pd.notna(x) else "linear_k1"
            )

        for model in selected["fit_model"].unique():
            model_subset = selected[selected["fit_model"] == model]
            if model_subset.empty:
                continue

            # Create the averaged row with blank columns
            average_row = pd.Series({col: np.nan for col in results_df.columns}, dtype=object)
            average_row["fit_model"] = model
            average_row["n"] = len(model_subset)

            # Derive base title from the first row in the group
            first_title = str(model_subset["Title"].iloc[0])
            base_title = re.sub(r'(_(cat)?(num|try|rep|repeat|trial)?\d+)$', '', first_title, flags=re.IGNORECASE)
            base_title = re.sub(r'_+', '_', base_title).strip('_')
            average_row["Title"] = f"{base_title} averaged"

            any_values = False
            for col in columns_to_average:
                if col not in model_subset.columns:
                    continue

                values = model_subset[col].dropna()
                if values.empty:
                    continue

                any_values = True
                average_row[col] = values.mean()
                average_row[col + "_std"] = values.std()

            if any_values:
                print(f"[AVERAGE] {average_row['Title']}: model={model}, n={average_row['n']}")
                new_rows.append(average_row)

    if new_rows:
        results_df = pd.concat([results_df, pd.DataFrame(new_rows)], ignore_index=True)

    return results_df










import numpy as np
import pandas as pd
import re








# def average_selected_rows(results_df, lists_of_rows, column_to_average, omit_indices=None, output_column=None):
#     """
#     Averages selected rows by groups, writing result to `output_column`.
#     Handles 'linear_k1', 'k1_kmod', 'first_order_k1'.
#     """
#     omit_indices = omit_indices or set()
#     output_column = output_column or column_to_average
#     std_col = output_column + "_std"

#     new_rows = []

#     for rows in lists_of_rows:
#         valid_rows = [idx for idx in rows if idx not in omit_indices]
#         if not valid_rows:
#             continue

#         selected = results_df.loc[valid_rows].copy()

#         # Fallback inference of fit_model if missing
#         if "fit_model" not in selected.columns:
#             selected["fit_model"] = selected.get("kmod", pd.Series([np.nan] * len(selected))).apply(
#                 lambda x: "k1_kmod" if pd.notna(x) else "linear_k1"
#             )

#         for model in selected["fit_model"].unique():
#             model_subset = selected[selected["fit_model"] == model]

#             if model_subset[column_to_average].isna().all():
#                 continue

#             average_value = model_subset[column_to_average].mean()
#             std_value = model_subset[column_to_average].std()

#             average_row = pd.Series({col: np.nan for col in results_df.columns}, dtype=object)
#             average_row[output_column] = average_value
#             average_row[std_col] = std_value
#             average_row["n"] = len(model_subset)

#             # # Robust base title: keep CAT/non-CAT distinction, remove only replicates
#             # first_title = str(model_subset["Title"].iloc[0])
#             # base_title = re.sub(r'(_(Num|Try|Rep|Repeat|Trial)?\d+)$', '', first_title, flags=re.IGNORECASE)
#             # base_title = base_title.replace('__', '_').strip('_')


#             # Robust base title: keep CAT/non-CAT distinction, remove only replicate suffixes
#             first_title = str(model_subset["Title"].iloc[0])
#             first_title = first_title.replace('-', '_')
#             base_title = re.sub(r'(_(Num|Try|Rep|Repeat|Trial)?\d+)$', '', first_title, flags=re.IGNORECASE)
#             base_title = re.sub(r'_+', '_', base_title).strip('_')



#             average_row["Title"] = str(f"{base_title} averaged")
#             average_row["fit_model"] = str(model)

#             new_rows.append(average_row)

#     if new_rows:
#         results_df = pd.concat([results_df, pd.DataFrame(new_rows)], ignore_index=True)

#     print("[DEBUG] Averaged titles in results_df:")
#     print(results_df[results_df["Title"].str.contains("averaged", case=False, na=False)]["Title"].unique())

#     return results_df





# def average_selected_rows(results_df, lists_of_rows, column_to_average, omit_indices=None, output_column=None):
#     """
#     Averages selected rows by groups, writing result to `output_column`.
#     Assumes all rows in each group share the same fit_model.
#     Adds a new row with 'Title averaged' per group.
#     """
#     import re
#     import numpy as np
#     import pandas as pd

#     omit_indices = omit_indices or set()
#     output_column = output_column or column_to_average
#     std_col = output_column + "_std"
#     new_rows = []

#     for rows in lists_of_rows:
#         valid_rows = [idx for idx in rows if idx not in omit_indices]
#         if not valid_rows:
#             continue

#         subset = results_df.loc[valid_rows].copy()

#         if subset[column_to_average].isna().all():
#             print(f"[SKIP] All NaN in '{column_to_average}' for rows: {[results_df.loc[i, 'Title'] for i in valid_rows]}")
#             continue

#         avg_val = subset[column_to_average].mean()
#         std_val = subset[column_to_average].std()

#         average_row = pd.Series({col: np.nan for col in results_df.columns})
#         average_row[output_column] = avg_val
#         average_row[std_col] = std_val
#         average_row["n"] = len(subset)
#         average_row["fit_model"] = subset["fit_model"].iloc[0]

#         first_title = subset["Title"].iloc[0]
#         base_title = re.sub(r'(_(Num|Try|Rep|Repeat|Trial)?\d+)$', '', first_title, flags=re.IGNORECASE)
#         base_title = re.sub(r'_+', '_', base_title).strip('_')

#         averaged_title = f"{base_title} averaged"
#         average_row["Title"] = averaged_title

#         print(f"[AVERAGE] {averaged_title}: model={average_row['fit_model']}, n={len(subset)}, mean={avg_val:.4f}, std={std_val:.4f}")
#         new_rows.append(average_row)

#     if new_rows:
#         results_df = pd.concat([results_df, pd.DataFrame(new_rows)], ignore_index=True)

#     return results_df
