import matplotlib.pyplot as plt
import numpy as np
import os
import re
import matplotlib.ticker as mticker


import os
import re
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

import pandas as pd










# def plot_products_analysis(products_analysis_worked_up, 
#                            rate_key="k1",
#                            indices=None, 
#                            font='DejaVu Sans', 
#                            title_fontsize=9, 
#                            axis_fontsize=8, 
#                            tick_fontsize=9, 
#                            figsize=(2, 4.5),
#                            custom_title=r'H$_2$O vs. ROS production',
#                            y_min_val=None, 
#                            y_max_val=None,
#                            y_major_interval=None,
#                            y_minor_interval=None,
#                            blue_label_text="Water production",
#                            red_label_text="off-target ROS production",
#                            red_label_y=0.33,
#                            red_arrow_start=0.08,
#                            red_arrow_end=0.00,
#                            blue_label_y=0.72,
#                            blue_arrow_start=0.85,
#                            blue_arrow_end=1.00,
#                            label_xshift=0.17,
#                            output_prefix="output_files/H2O_vs_ROS",
# ):
#     from pathlib import Path
#     import matplotlib.pyplot as plt
#     import matplotlib.ticker as mticker
#     import numpy as np
#     import re
#     import pandas as pd

#     def label_title(exp):
#         return re.sub(r'[_\s]+', ' ', exp.title).strip()

#     output_prefix = Path(output_prefix)
#     output_prefix.parent.mkdir(parents=True, exist_ok=True)

#     # Select subset of experiments
#     if indices is None:
#         indices = list(range(len(products_analysis_worked_up)))
#     selected_experiments = [products_analysis_worked_up[i] for i in indices]

#     # Pre-build lists
#     titles, H2O_rates, ROS_rates, H2O_stdevs, ROS_stdevs = [], [], [], [], []

#     for exp in selected_experiments:
#         try:
#             H2O = getattr(exp, f"H2O_rate_{rate_key}")
#             ROS = getattr(exp, f"ROS_rate_{rate_key}")
#             H2O_std = getattr(exp, f"H2O_stdev_{rate_key}", 0.0) or 0.0
#             ROS_std = getattr(exp, f"ROS_stdev_{rate_key}", 0.0) or 0.0

#             if pd.notna(H2O) and pd.notna(ROS):
#                 titles.append(label_title(exp))
#                 H2O_rates.append(abs(H2O))
#                 ROS_rates.append(-abs(ROS))
#                 H2O_stdevs.append(H2O_std)
#                 ROS_stdevs.append(ROS_std)
#         except AttributeError:
#             print(f"[WARN] Missing fields in {exp.title}")
#             continue

#     # Convert to arrays
#     H2O_rates = np.array(H2O_rates, dtype=float)
#     ROS_rates = np.array(ROS_rates, dtype=float)
#     H2O_stdevs = np.array(H2O_stdevs, dtype=float)
#     ROS_stdevs = np.array(ROS_stdevs, dtype=float)

#     # Exit if no data
#     if H2O_rates.size == 0 or ROS_rates.size == 0:
#         print("[ERROR] No valid H₂O or ROS rates. Skipping plot.")
#         return

#     x = np.arange(len(H2O_rates))
#     y_min = y_min_val if y_min_val is not None else ROS_rates.min() * 1.5
#     y_max = y_max_val if y_max_val is not None else H2O_rates.max() * 1.5

#     fig, ax = plt.subplots(figsize=figsize)
#     fig.subplots_adjust(right=0.75)

#     ax.bar(x, H2O_rates, yerr=H2O_stdevs, color='blue', edgecolor='black', capsize=5)
#     ax.bar(x, ROS_rates, yerr=ROS_stdevs, color='red', edgecolor='black', capsize=5)

#     ax.set_ylim(y_min, y_max)
#     ax.set_ylabel(r'$\mu$M O$_2$ · $\mu$M$^{-1}$ enzyme · min$^{-1}$', fontsize=axis_fontsize, fontname=font)
#     ax.set_title(custom_title, fontsize=title_fontsize, fontname=font)

#     ax.set_xticks(x)
#     ax.set_xticklabels(titles, fontsize=tick_fontsize, fontname=font, rotation=45, ha='right')
#     ax.tick_params(axis='y', labelsize=tick_fontsize)

#     if y_major_interval:
#         ax.yaxis.set_major_locator(mticker.MultipleLocator(y_major_interval))
#     if y_minor_interval:
#         ax.yaxis.set_minor_locator(mticker.MultipleLocator(y_minor_interval))

#     ann_x = 1.0 + label_xshift

#     # Red label and arrow
#     ax.text(ann_x, red_label_y, red_label_text, transform=ax.transAxes,
#             rotation=90, color='red', fontsize=6, fontweight='bold', ha='center', va='center')
#     ax.annotate("", xy=(ann_x, red_arrow_end), xytext=(ann_x, red_arrow_start),
#                 xycoords='axes fraction', textcoords='axes fraction',
#                 arrowprops=dict(arrowstyle="->", color='red', lw=1.5), clip_on=False)

#     # Blue label and arrow
#     ax.text(ann_x, blue_label_y, blue_label_text, transform=ax.transAxes,
#             rotation=90, color='blue', fontsize=6, fontweight='bold', ha='center', va='center')
#     ax.annotate("", xy=(ann_x, blue_arrow_end), xytext=(ann_x, blue_arrow_start),
#                 xycoords='axes fraction', textcoords='axes fraction',
#                 arrowprops=dict(arrowstyle="->", color='blue', lw=1.5), clip_on=False)

#     plt.tight_layout()

#     png_path = output_prefix.with_suffix(".png")
#     pdf_path = output_prefix.with_suffix(".pdf")

#     print(f"[DEBUG] Saving plots to: {png_path}")
#     plt.savefig(png_path, dpi=600, bbox_inches='tight')
#     plt.savefig(pdf_path, format='pdf', bbox_inches='tight')
#     print(f"[SAVE] {png_path}")
#     print(f"[SAVE] {pdf_path}")

#     plt.show()
#     plt.close()



# def plot_products_analysis(products_analysis_worked_up, 
#                            rate_key="k1",
#                            indices=None, 
#                            font='DejaVu Sans', 
#                            title_fontsize=9, 
#                            axis_fontsize=8, 
#                            tick_fontsize=9, 
#                            figsize=(2, 4.5),
#                            custom_title=r'H$_2$O vs. ROS production',
#                            y_min_val=None, 
#                            y_max_val=None,
#                            y_major_interval=None,
#                            y_minor_interval=None,
#                            blue_label_text="Water production",
#                            red_label_text="off-target ROS production",
#                            red_label_y=0.33,
#                            red_arrow_start=0.08,
#                            red_arrow_end=0.00,
#                            blue_label_y=0.72,
#                            blue_arrow_start=0.85,
#                            blue_arrow_end=1.00,
#                            label_xshift=0.17,
#                            output_prefix="output_files/H2O_vs_ROS",
# ):
#     from pathlib import Path
#     import matplotlib.pyplot as plt
#     import matplotlib.ticker as mticker
#     import numpy as np
#     import pandas as pd
#     import re

#     def label_title(title):
#         return re.sub(r'[_\s]+', ' ', title).strip()

#     output_prefix = Path(output_prefix)
#     output_prefix.parent.mkdir(parents=True, exist_ok=True)

#     if indices is None:
#         indices = list(range(len(products_analysis_worked_up)))
#     selected_experiments = [products_analysis_worked_up[i] for i in indices]

#     titles, H2O_rates, ROS_rates, H2O_stdevs, ROS_stdevs = [], [], [], [], []

#     for exp in selected_experiments:
#         try:
#             title = exp["title"]
#             H2O = exp[f"H2O_rate_{rate_key}"]
#             ROS = exp[f"ROS_rate_{rate_key}"]
#             H2O_std = exp.get(f"H2O_stdev_{rate_key}", 0.0) or 0.0
#             ROS_std = exp.get(f"ROS_stdev_{rate_key}", 0.0) or 0.0

#             if pd.notna(H2O) and pd.notna(ROS):
#                 titles.append(label_title(title))
#                 H2O_rates.append(abs(H2O))
#                 ROS_rates.append(-abs(ROS))
#                 H2O_stdevs.append(H2O_std)
#                 ROS_stdevs.append(ROS_std)
#         except KeyError:
#             print(f"[WARN] Missing expected field(s) in: {exp.get('title', 'UNKNOWN')}")
#             continue

#     if not H2O_rates or not ROS_rates:
#         print("[ERROR] No valid H₂O or ROS rates. Skipping plot.")
#         return

#     H2O_rates = np.array(H2O_rates)
#     ROS_rates = np.array(ROS_rates)
#     H2O_stdevs = np.array(H2O_stdevs)
#     ROS_stdevs = np.array(ROS_stdevs)

#     x = np.arange(len(H2O_rates))
#     y_min = y_min_val if y_min_val is not None else ROS_rates.min() * 1.5
#     y_max = y_max_val if y_max_val is not None else H2O_rates.max() * 1.5

#     fig, ax = plt.subplots(figsize=figsize)
#     fig.subplots_adjust(right=0.75)

#     ax.bar(x, H2O_rates, yerr=H2O_stdevs, color='blue', edgecolor='black', capsize=5)
#     ax.bar(x, ROS_rates, yerr=ROS_stdevs, color='red', edgecolor='black', capsize=5)

#     ax.set_ylim(y_min, y_max)
#     ax.set_ylabel(r'$\mu$M O$_2$ · $\mu$M$^{-1}$ enzyme · min$^{-1}$', fontsize=axis_fontsize, fontname=font)
#     ax.set_title(custom_title, fontsize=title_fontsize, fontname=font)

#     ax.set_xticks(x)
#     ax.set_xticklabels(titles, fontsize=tick_fontsize, fontname=font, rotation=45, ha='right')
#     ax.tick_params(axis='y', labelsize=tick_fontsize)

#     if y_major_interval:
#         ax.yaxis.set_major_locator(mticker.MultipleLocator(y_major_interval))
#     if y_minor_interval:
#         ax.yaxis.set_minor_locator(mticker.MultipleLocator(y_minor_interval))

#     ann_x = 1.0 + label_xshift

#     ax.text(ann_x, red_label_y, red_label_text, transform=ax.transAxes,
#             rotation=90, color='red', fontsize=6, fontweight='bold', ha='center', va='center')
#     ax.annotate("", xy=(ann_x, red_arrow_end), xytext=(ann_x, red_arrow_start),
#                 xycoords='axes fraction', textcoords='axes fraction',
#                 arrowprops=dict(arrowstyle="->", color='red', lw=1.5), clip_on=False)

#     ax.text(ann_x, blue_label_y, blue_label_text, transform=ax.transAxes,
#             rotation=90, color='blue', fontsize=6, fontweight='bold', ha='center', va='center')
#     ax.annotate("", xy=(ann_x, blue_arrow_end), xytext=(ann_x, blue_arrow_start),
#                 xycoords='axes fraction', textcoords='axes fraction',
#                 arrowprops=dict(arrowstyle="->", color='blue', lw=1.5), clip_on=False)

#     plt.tight_layout()

#     png_path = output_prefix.with_suffix(".png")
#     pdf_path = output_prefix.with_suffix(".pdf")

#     print(f"[DEBUG] Saving plots to: {png_path}")
#     plt.savefig(png_path, dpi=600, bbox_inches='tight')
#     plt.savefig(pdf_path, format='pdf', bbox_inches='tight')
#     print(f"[SAVE] {png_path}")
#     print(f"[SAVE] {pdf_path}")

#     plt.show()
#     plt.close()







# import matplotlib.pyplot as plt
# import numpy as np
# from pathlib import Path



# def plot_products_analysis(
#     experiments,
#     output_prefix="output_files/H2O_vs_ROS",
#     custom_title=r'H$_2$O vs. ROS production',
#     font='DejaVu Sans',
#     title_fontsize=10,
#     axis_fontsize=9,
#     tick_fontsize=6,
#     figsize=(2, 4.5),
#     y_min_val=None,
#     y_max_val=None,
#     y_major_interval=None,
#     y_minor_interval=None,
#     blue_label_text="Water production",
#     red_label_text="off-target ROS production",
#     blue_label_y=0.72,
#     red_arrow_start=0.85,
#     red_arrow_end=1.00,
#     blue_arrow_start=0.08,
#     blue_arrow_end=0.00,
#     red_label_y=0.33,
#     label_xshift=0.17,
# ):
#     def label_title(title):
#         import re
#         return re.sub(r'[_\s]+', ' ', title).strip()

#     Path(output_prefix).parent.mkdir(parents=True, exist_ok=True)

#     titles, H2O_rates, ROS_rates, H2O_stdevs, ROS_stdevs = [], [], [], [], []

#     for exp in experiments:
#         if exp.H2O_rate is not None and exp.ROS_rate is not None:
#             titles.append(label_title(exp.title))
#             H2O_rates.append(abs(exp.H2O_rate))
#             ROS_rates.append(-abs(exp.ROS_rate))
#             H2O_stdevs.append(exp.H2O_stdev or 0.0)
#             ROS_stdevs.append(exp.ROS_stdev or 0.0)

#     if not H2O_rates or not ROS_rates:
#         print("[ERROR] No valid H₂O or ROS rates. Skipping plot.")
#         return

#     H2O_rates = np.array(H2O_rates)
#     ROS_rates = np.array(ROS_rates)
#     H2O_stdevs = np.array(H2O_stdevs)
#     ROS_stdevs = np.array(ROS_stdevs)

#     x = np.arange(len(H2O_rates))
#     width = 0.4

#     fig, ax = plt.subplots(figsize=figsize)





#     # Plot stacked bars (centered on x, both same x locations)
#     bars_H2O = ax.bar(x, H2O_rates, yerr=H2O_stdevs, capsize=3, color='blue', label='H₂O')
#     bars_ROS = ax.bar(x, ROS_rates, yerr=ROS_stdevs, capsize=3, color='red', label='ROS')




#     # Format x-axis
#     ax.set_xticks(x)
#     ax.set_xticklabels(titles, rotation=45, fontsize=tick_fontsize, fontname=font)

#     # Format y-axis
#     ax.set_ylabel(r'$\mu$M O$_2$ · $\mu$M$^{-1}$ enzyme · min$^{-1}$', fontsize=axis_fontsize, fontname=font)
#     if y_min_val is not None or y_max_val is not None:
#         ax.set_ylim(bottom=y_min_val, top=y_max_val)
#     ax.tick_params(axis='y', labelsize=tick_fontsize)



#     # Optional y-axis grid intervals
#     if y_major_interval:
#         ax.yaxis.set_major_locator(plt.MultipleLocator(y_major_interval))
#     if y_minor_interval:
#         ax.yaxis.set_minor_locator(plt.MultipleLocator(y_minor_interval))
#         ax.grid(True, which='minor', linestyle=':', linewidth=0.5, alpha=0.6)

#     ax.set_title(custom_title, fontsize=title_fontsize, fontname=font)





#     # Blue arrow (up) and label
#     x_arrow_blue = -label_xshift
#     ax.annotate('', xy=(x_arrow_blue, blue_arrow_end), xytext=(x_arrow_blue, blue_arrow_start),
#                 arrowprops=dict(facecolor='blue', shrink=0.05, width=1.5, headwidth=6),
#                 annotation_clip=False)
#     ax.text(x_arrow_blue, blue_label_y, blue_label_text,
#             rotation=90, va='center', ha='center', fontsize=axis_fontsize,
#             color='blue', fontname=font)



#     # Red arrow (down) and label
#     x_arrow_red = -label_xshift * 2
#     ax.annotate('', xy=(x_arrow_red, red_arrow_end), xytext=(x_arrow_red, red_arrow_start),
#                 arrowprops=dict(facecolor='red', shrink=0.05, width=1.5, headwidth=6),
#                 annotation_clip=False)
#     ax.text(x_arrow_red, red_label_y, red_label_text,
#             rotation=90, va='center', ha='center', fontsize=axis_fontsize,
#             color='red', fontname=font)

#     plt.savefig(output_prefix + ".png", dpi=300)
#     plt.show()
#     plt.close()
#     print(f"[PLOT] Saved products analysis plot to: {output_prefix}.png")





import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path






# def plot_products_analysis(
#     experiments,
#     output_prefix="output_files/H2O_vs_ROS",
#     custom_title=r'H$_2$O vs. ROS production',
#     font='DejaVu Sans',
#     title_fontsize=10,
#     axis_fontsize=9,
#     tick_fontsize=6,
#     figsize=None,  # Set to None to calculate dynamically
#     y_min_val=None,
#     y_max_val=None,
#     y_major_interval=None,
#     y_minor_interval=None,
#     blue_label_text="Water production",
#     red_label_text="off-target ROS production",
#     blue_label_y=0.72,
#     red_arrow_start=0.85,
#     red_arrow_end=1.00,
#     blue_arrow_start=0.08,
#     blue_arrow_end=0.00,
#     red_label_y=0.33,
#     label_xshift=0.17,
# ):
#     def label_title(title):
#         import re
#         return re.sub(r'[_\s]+', ' ', title).strip()

#     Path(output_prefix).parent.mkdir(parents=True, exist_ok=True)

#     titles, H2O_rates, ROS_rates, H2O_stdevs, ROS_stdevs = [], [], [], [], []

#     for exp in experiments:
#         if exp.H2O_rate is not None and exp.ROS_rate is not None:
#             titles.append(label_title(exp.title))
#             H2O_rates.append(abs(exp.H2O_rate))
#             ROS_rates.append(-abs(exp.ROS_rate))
#             H2O_stdevs.append(exp.H2O_stdev or 0.0)
#             ROS_stdevs.append(exp.ROS_stdev or 0.0)

#     if not H2O_rates or not ROS_rates:
#         print("[ERROR] No valid H₂O or ROS rates. Skipping plot.")
#         return

#     H2O_rates = np.array(H2O_rates)
#     ROS_rates = np.array(ROS_rates)
#     H2O_stdevs = np.array(H2O_stdevs)
#     ROS_stdevs = np.array(ROS_stdevs)

#     x = np.arange(len(H2O_rates))

#     # Dynamic figsize based on number of experiments
#     if figsize is None:
#         unit_width = 0.45  # width per experiment
#         height = 4.5
#         width = max(2, unit_width * len(H2O_rates))
#         figsize = (width, height)

#     fig, ax = plt.subplots(figsize=figsize)

#     # Plot stacked bars at the same x location
#     ax.bar(x, H2O_rates, yerr=H2O_stdevs, capsize=3, color='blue', label='H₂O')
#     ax.bar(x, ROS_rates, yerr=ROS_stdevs, capsize=3, color='red', label='ROS')

#     # Format x-axis with correct alignment
#     ax.set_xticks(x)
#     ax.set_xticklabels(titles, rotation=45, ha='right', fontsize=tick_fontsize, fontname=font)

#     # Format y-axis
#     ax.set_ylabel(r'$\mu$M O$_2$ · $\mu$M$^{-1}$ enzyme · min$^{-1}$', fontsize=axis_fontsize, fontname=font)
#     if y_min_val is not None or y_max_val is not None:
#         ax.set_ylim(bottom=y_min_val, top=y_max_val)
#     ax.tick_params(axis='y', labelsize=tick_fontsize)
#     ax.yaxis.set_label_coords(-0.12, 0.5)  # (x, y): x < 0 is to the left




#     # Optional y-axis grid intervals
#     if y_major_interval:
#         ax.yaxis.set_major_locator(plt.MultipleLocator(y_major_interval))
#     if y_minor_interval:
#         ax.yaxis.set_minor_locator(plt.MultipleLocator(y_minor_interval))
#         ax.grid(True, which='minor', linestyle=':', linewidth=0.5, alpha=0.6)

#     ax.set_title(custom_title, fontsize=title_fontsize, fontname=font)

#     # Blue arrow (up) and label
#     x_arrow_blue = -label_xshift
#     ax.annotate('', xy=(x_arrow_blue, blue_arrow_end), xytext=(x_arrow_blue, blue_arrow_start),
#                 arrowprops=dict(facecolor='blue', shrink=0.05, width=1.5, headwidth=6),
#                 annotation_clip=False)
#     ax.text(x_arrow_blue, blue_label_y, blue_label_text,
#             rotation=90, va='center', ha='center', fontsize=axis_fontsize,
#             color='blue', fontname=font)

#     # Red arrow (down) and label
#     x_arrow_red = -label_xshift * 2
#     ax.annotate('', xy=(x_arrow_red, red_arrow_end), xytext=(x_arrow_red, red_arrow_start),
#                 arrowprops=dict(facecolor='red', shrink=0.05, width=1.5, headwidth=6),
#                 annotation_clip=False)
#     ax.text(x_arrow_red, red_label_y, red_label_text,
#             rotation=90, va='center', ha='center', fontsize=axis_fontsize,
#             color='red', fontname=font)



#     fig.subplots_adjust(left=0.22)  # Adjust this value as needed


#     plt.savefig(output_prefix + ".png", dpi=300)
#     plt.show()
#     plt.close()
#     print(f"[PLOT] Saved products analysis plot to: {output_prefix}.png")










import textwrap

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






import re



import re



def simplify_experiment_label(title: str) -> str:
    """
    Clean and simplify experiment titles for cleaner x-axis labels.
    Removes 'vs ...', trailing digits, extra words like 'averaged', etc.
    Examples:
      - 'A43Y_KPI7_2 averaged vs A43Y_CAT_KPI7_1' -> 'A43Y KPI7'
      - 'HCO_APX_KPI6_1 vs HCO_APX_CAT_KPI6_1'    -> 'HCO APX KPI6'
    """
    # Remove everything after 'vs' to keep only the first experiment
    title = title.split("vs")[0].strip()

    # Remove the word 'averaged' and collapse underscores
    title = title.replace("averaged", "")
    title = title.replace("_", " ")

    # Remove trailing numbers (e.g. replicate suffixes)
    title = re.sub(r'\b\d+\b', '', title)

    # Clean up multiple spaces
    title = re.sub(r'\s+', ' ', title).strip()

    return title






def plot_products_analysis(
    experiments,
    output_prefix="output_files/H2O_vs_ROS",
    custom_title=r'H$_2$O vs. ROS production',
    font='DejaVu Sans',
    title_fontsize=8,
    axis_fontsize=7,
    tick_fontsize=6,
    figsize=None,  # Set to None to calculate dynamically
    y_min_val=None,
    y_max_val=None,
    y_major_interval=None,
    y_minor_interval=None,
    blue_label_text="Water production",
    red_label_text="off-target ROS production",
    label_xshift=0.17,
):


    Path(output_prefix).parent.mkdir(parents=True, exist_ok=True)

    titles, H2O_rates, ROS_rates, H2O_stds, ROS_stds = [], [], [], [], []

    for exp in experiments:
        if exp.H2O_rate is not None and exp.ROS_rate is not None:



            titles.append(simplify_experiment_label(exp.title))




            H2O_rates.append(abs(exp.H2O_rate))
            ROS_rates.append(-abs(exp.ROS_rate))
            H2O_stds.append(exp.H2O_std or 0.0)
            ROS_stds.append(exp.ROS_std or 0.0)

    if not H2O_rates or not ROS_rates:
        print("[ERROR] No valid H₂O or ROS rates. Skipping plot.")
        return

    H2O_rates = np.array(H2O_rates)
    ROS_rates = np.array(ROS_rates)
    H2O_stds = np.array(H2O_stds)
    ROS_stds = np.array(ROS_stds)

    x = np.arange(len(H2O_rates))



    # Dynamic figsize based on number of experiments
    if figsize is None:
        unit_width = 0.45  # width per experiment
        height = 4.5
        width = max(2, unit_width * len(H2O_rates))
        figsize = (width, height)

    fig, ax = plt.subplots(figsize=figsize)




    # # Compute dynamic y-axis range if not provided
    # if y_min_val is None or y_max_val is None:
    #     y_max_val = max(H2O_rates + H2O_stdevs + abs(ROS_rates) + ROS_stdevs) * 1.1
    #     y_min_val = -y_max_val * 1.1

    #     ax.set_ylim(y_min_val, y_max_val)





    # Plot stacked bars at the same x location
    ax.bar(x, H2O_rates, yerr=H2O_stds, capsize=3, color='blue', label='H₂O')
    ax.bar(x, ROS_rates, yerr=ROS_stds, capsize=3, color='red', label='ROS')

    # Format x-axis with correct alignment
    ax.set_xticks(x)
    ax.set_xticklabels(titles, rotation=45, ha='right', fontsize=tick_fontsize, fontname=font)


    # Set or calculate y-limits
    if y_min_val is None:
        y_min_val = 1.1*(ROS_rates.min() - ROS_stds.max())
    if y_max_val is None:
        y_max_val = 1.1*(H2O_rates.max() + H2O_stds.max())



    ax.set_ylim(y_min_val, y_max_val)
    ax.set_ylabel(r'$\mu$M O$_2$ · $\mu$M$^{-1}$ enzyme · min$^{-1}$',
                  fontsize=axis_fontsize, fontname=font)
    ax.tick_params(axis='y', labelsize=tick_fontsize)








    #ax.yaxis.set_label_coords(-0.05, 0.5) # what's the second number do...?

    # Optional y-axis grid intervals
    if y_major_interval:
        ax.yaxis.set_major_locator(plt.MultipleLocator(y_major_interval))
    if y_minor_interval:
        ax.yaxis.set_minor_locator(plt.MultipleLocator(y_minor_interval))
        ax.grid(True, which='minor', linestyle=':', linewidth=0.5, alpha=0.6)

    ax.set_title(custom_title, fontsize=title_fontsize, fontname=font)

    # ─── Draw arrows and labels ──────────────────────────────────────







    y_range = y_max_val - y_min_val
    arrow_x = len(H2O_rates) + 0.0

    draw_vertical_arrow_and_label(
        ax,
        arrow_x=arrow_x,
        arrow_start=y_max_val - 0.4*y_range,
        arrow_end=y_max_val - 0.10*y_range,
        label_x=arrow_x + 0.6,
        label_y=y_max_val - 0.25 * y_range,
        label_text=blue_label_text,
        color='blue',
        fontsize=axis_fontsize - 2,
        fontname=font,
        wrap_chars=14
    )

    draw_vertical_arrow_and_label(
        ax,
        arrow_x=arrow_x,
        arrow_start=y_min_val + 0.40*y_range,
        arrow_end=y_min_val + 0.10*y_range,
        label_x=arrow_x + 0.6,
        label_y=y_min_val + 0.25 * y_range,
        label_text=red_label_text,
        color='red',
        fontsize=axis_fontsize - 2,
        fontname=font,
        wrap_chars=14
    )




    fig.subplots_adjust(left=0.22, right=0.8, bottom=0.25)

    plt.savefig(output_prefix + ".png", dpi=300)
    plt.show()
    plt.close()
    print(f"[PLOT] Saved products analysis plot to: {output_prefix}.png")
