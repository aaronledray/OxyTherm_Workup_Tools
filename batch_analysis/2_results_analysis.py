import argparse
import os
import pandas as pd
from pathlib import Path
import sys

# Add core/ to path
sys.path.append(str(Path(__file__).resolve().parent.parent))


from core.results_plotting import (
    build_lists_of_rows_to_average_from_titles,
    average_selected_rows,
    plot_grouped_enzymatic_rate
)



import argparse
import os
import pandas as pd
from pathlib import Path
from core.results_plotting import (
    build_lists_of_rows_to_average_from_titles,
    average_selected_rows,
    plot_grouped_enzymatic_rate,
    average_selected_rows_multiple_columns
)






def ensure_omit_list_exists(results_csv_path):
    omit_path = Path(results_csv_path).parent / "omit_list.csv"
    if not omit_path.exists():
        omit_path.write_text("")  # blank file
        print(f"[INFO] Created empty omit_list.csv at: {omit_path}")
    return omit_path



def load_omit_indices(omit_list_path, results_df):
    if not omit_list_path.exists():
        return set()
    try:
        with open(omit_list_path, 'r') as f:
            omit_titles = [line.strip() for line in f if line.strip()]
        return set(results_df[results_df["Title"].isin(omit_titles)].index)
    except Exception as e:
        print(f"[WARN] Failed to load omit_list.csv: {e}")
        return set()



def infer_fit_model(row):
    if "fit_method" in row:
        method = str(row["fit_method"]).strip().lower()
    else:
        method = ""
    
    print(f"[DEBUG] inferring fit_model for row: fit_method = '{method}'")
    
    if method == "fit_k1_kmod":
        return "k1_kmod"
    elif method == "first_order_k1":
        return "first_order_k1"
    else:
        return "linear_k1"












def main():

    parser = argparse.ArgumentParser(description="Analyze results.csv and plot grouped enzymatic rates.")
    #parser.add_argument('--results_csv', type=str, required=True, help="Path to results.csv")
    #parser.add_argument('--output_dir', type=str, default=None, help="Optional: output directory")
    parser.add_argument('--input_dir', type=str, help="experiment set directory")
    args = parser.parse_args()

    input_dir = Path(args.input_dir).resolve()
    results_csv = input_dir / "output_files" / "results.csv"
    output_dir = input_dir / "output_files"

    # make if doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # Load and normalize DataFrame:
        # results_df contains ALL imported data from results.csv!
    results_df = pd.read_csv(results_csv)
    results_df.columns = (
        results_df.columns
        .str.replace('µ', 'u')
        .str.replace('₂', '2')
        .str.strip()
    )

    results_df["Title"] = results_df["Title"].astype(str)
    results_df["fit_model"] = results_df["fit_model"].fillna("unknown").astype(str)
    

    # Ensure omit list
    omit_list_path = output_dir / "omit_list.csv"
    if not omit_list_path.exists():
        omit_list_path.write_text("")
        print(f"[INFO] Created empty omit_list.csv at: {omit_list_path}")

    try:
        omit_titles = [line.strip() for line in omit_list_path.read_text().splitlines() if line.strip()]
        omit_indices = set(results_df[results_df["Title"].isin(omit_titles)].index)
    except Exception as e:
        print(f"[WARN] Failed to load omit list: {e}")
        omit_indices = set()





    print("[INFO] fit_model value counts:")
    print(results_df["fit_model"].value_counts(dropna=False))


    # --- AVERAGING specifically across the groups!


    # # ─── Averaging for k1/k2 model (fit_model == 'k1_kmod') ─────────────────────────
    # kmod_only_df = results_df[
    #     (results_df["fit_model"] == "fit_k1_kmod") &
    #     (~results_df["Title"].str.contains("averaged", case=False, na=False))
    # ].copy()
    # print(kmod_only_df)


    # kmod_k1_df = []
    # kmod_k2_df = []
    # linear_df = []
    # first_order_df = []

    # if not kmod_only_df.empty:

    #     #kmod_lists = build_lists_of_rows_to_average_from_titles(kmod_only_df)
    #     raw_kmod_df = kmod_only_df[~kmod_only_df["Title"].str.contains("averaged", case=False, na=False)].copy()
    #     kmod_lists = build_lists_of_rows_to_average_from_titles(raw_kmod_df)
    #     kmod_k1_df = average_selected_rows(
    #         results_df,
    #         kmod_lists,
    #         column_to_average="k1_minute_normalized",
    #         output_column="k1_minute_normalized",
    #         omit_indices=omit_indices
    #     )
    #     kmod_k2_df = average_selected_rows(
    #         results_df,
    #         kmod_lists,
    #         column_to_average="k2_minute_normalized",
    #         output_column="k2_minute_normalized",
    #         omit_indices=omit_indices
    #     )
    # else:
    #     print("[WARN] No k1_kmod entries found for averaging.")

    # # ─── Averaging for linear model (fit_model == 'linear') ─────────────────────────
    # linear_only_df = results_df[
    #     (results_df["fit_model"] == "linear_k1") &
    #     (~results_df["Title"].str.contains("averaged", case=False, na=False))
    # ].copy()
    # print(linear_only_df)


    # if not linear_only_df.empty:

    #     # linear_lists = build_lists_of_rows_to_average_from_titles(linear_only_df)
    #     raw_linear_df = linear_only_df[~linear_only_df["Title"].str.contains("averaged", case=False, na=False)].copy()
    #     linear_lists = build_lists_of_rows_to_average_from_titles(raw_linear_df)
    #     linear_df = average_selected_rows(
    #         results_df,
    #         linear_lists,
    #         column_to_average="k1_minute_normalized",
    #         output_column="k1_minute_normalized",
    #         omit_indices=omit_indices
    #     )
    # else:
    #     print("[WARN] No linear entries found for averaging.")

    # print("Checking averaged first-order rows:")
    # #print(results_df[results_df["fit_model"] == "first_order_k1"][["Title", "first_order_k1", "first_order_k1_std"]])

    # # ─── Averaging for first_order_k1 model ─────────────────────────
    # first_order_only_df = results_df[
    #     (results_df["fit_model"] == "first_order_k1") &
    #     (~results_df["Title"].str.contains("averaged", case=False, na=False))
    # ].copy()



    # if not first_order_only_df.empty:

    #     print("First order df not empty!")
    #     # first_order_lists = build_lists_of_rows_to_average_from_titles(first_order_only_df)
    #     raw_first_order_df = first_order_only_df[~first_order_only_df["Title"].str.contains("averaged", case=False, na=False)].copy()
    #     first_order_lists = build_lists_of_rows_to_average_from_titles(raw_first_order_df)
    #     first_order_df = average_selected_rows(
    #         results_df,
    #         first_order_lists,
    #         column_to_average="k1_minute_normalized",
    #         output_column="k1_minute_normalized",
    #         omit_indices=omit_indices
    #     )
    # else:
    #     print("[WARN] No first_order_k1 entries found for averaging.")



    lists_to_average = build_lists_of_rows_to_average_from_titles(results_df)

    # results_df = average_selected_rows(
    #     results_df,
    #     build_lists_of_rows_to_average_from_titles(results_df),
    #     column_to_average="k1_minute_normalized",
    #     output_column="k1_minute_normalized",
    #     omit_indices=omit_indices
    # )


    results_df = average_selected_rows_multiple_columns(
        results_df,
        build_lists_of_rows_to_average_from_titles(results_df),
        columns_to_average=["k1_minute_normalized", "k2_minute_normalized"],
        omit_indices=omit_indices
    )





    # # ─── Averaging DataFrames Initialization ──────────────────────────────
    #     # each gets their fitgroup, which is further processed:
    # linear_averaged_df = pd.DataFrame()
    # kmod_k1_df = pd.DataFrame()
    # kmod_k2_df = pd.DataFrame()
    # first_order_df = pd.DataFrame()



    # # ─── Averaging for k1/k2 model ─────────────────────────
    # kmod_only_df = results_df[
    #     (results_df["fit_model"] == "fit_k1_kmod") #&
    #     #(~results_df["Title"].str.contains("averaged", case=False, na=False))
    # ].copy()

    # print(kmod_only_df)

    # if not kmod_only_df.empty:
    #     kmod_lists = build_lists_of_rows_to_average_from_titles(kmod_only_df)
    #     kmod_k1_df = average_selected_rows(
    #         kmod_only_df, kmod_lists,
    #         column_to_average="k1_minute_normalized",
    #         output_column="k1_minute_normalized",
    #         omit_indices=omit_indices
    #     )
    #     #print(kmod_k1_df)
    #     kmod_k2_df = average_selected_rows(
    #         kmod_only_df, kmod_lists,
    #         column_to_average="k2_minute_normalized",
    #         output_column="k2_minute_normalized",
    #         omit_indices=omit_indices
    #     )
    #     #print(kmod_k2_df)
    #     # Merge the two averaged outputs on 'Title'
    #     kmod_only_df = pd.merge(
    #         kmod_k1_df,
    #         kmod_k2_df.drop(columns=["fit_model"]),  # Avoid duplicate/conflicting columns
    #         on="Title",
    #         how="outer"
    #     )

    #     print(kmod_only_df)


    # else:
    #     print("[WARN] No k1_kmod entries found for averaging.")





    # # ─── Averaging for linear model ─────────────────────────
    # linear_only_df = results_df[
    #     (results_df["fit_model"] == "linear_k1") #&
    #     #(~results_df["Title"].str.contains("averaged", case=False, na=False))
    # ].copy()



    # if not linear_only_df.empty:
    #     linear_lists = build_lists_of_rows_to_average_from_titles(linear_only_df)
    #     linear_averaged_df = average_selected_rows(
    #         linear_only_df, linear_lists,
    #         column_to_average="k1_minute_normalized",
    #         output_column="k1_minute_normalized",
    #         omit_indices=omit_indices
    #     )
    # else:
    #     print("[WARN] No linear entries found for averaging.")

    # # ─── Averaging for first_order_k1 model ─────────────────────────
    # first_order_only_df = results_df[
    #     (results_df["fit_model"] == "first_order_k1") #&
    #     #(~results_df["Title"].str.contains("averaged", case=False, na=False))
    # ].copy()

    # if not first_order_only_df.empty:
    #     first_order_lists = build_lists_of_rows_to_average_from_titles(first_order_only_df)
    #     first_order_df = average_selected_rows(
    #         first_order_df, first_order_lists,
    #         column_to_average="k1_minute_normalized",
    #         output_column="k1_minute_normalized",
    #         omit_indices=omit_indices
    #     )
    # else:
    #     print("[WARN] No first_order_k1 entries found for averaging.")



    # ─── Save ONLY Averaged Rows ──────────────────────────────────────────────────────

    # # Filter to only rows with 'averaged' in the Title (case-insensitive)
    # averaged_df = results_df[
    #     results_df["Title"].str.contains(" averaged", case=False, na=False)
    # ]
        

    # df_linear = pd.DataFrame(linear_df)
    # df_kmod_k1 = pd.DataFrame(kmod_k1_df)
    # df_kmod_k2 = pd.DataFrame(kmod_k2_df)
    # df_first_order = pd.DataFrame(first_order_df)


    
    # averaged_df = pd.concat([linear_only_df, kmod_only_df, first_order_only_df], ignore_index=True)
    # print(averaged_df)



    
    # print("Columns in averaged_df:", averaged_df.columns.tolist())


    # Write only averaged rows to CSV
    output_csv = output_dir / "results_with_averages.csv"

    # averaged_df.to_csv(output_csv, index=False)


    if output_csv.exists():
        prompt = input(f"[WARN] '{output_csv.name}' already exists. Overwrite? (y/n): ").strip().lower()
        if prompt != 'y':
            print("[ABORT] User declined overwrite of averaged results.")
            return

    results_df.to_csv(output_csv, index=False)
    print(f"Averaged results written to: {output_csv} (only 'averaged' rows)")



    # print(f"Averaged results written to: {output_csv} (only 'averaged' rows)")












    # ─── Plotting ────────────────────────────────────────────────────────────────





    # ── Plot only linear-fit averages (fit_model == 'linear') ─────────────────────

    if "k1_minute_normalized" in results_df.columns:
        # df_linear = results_df[
        #     (results_df["fit_model"] == "linear_k1") &
        #     (results_df["Title"].str.contains(" averaged", case=False, na=False))
        # ]

        df_linear = results_df[
            (results_df["fit_model"] == "linear_k1") &
            (results_df["k1_minute_normalized"].notna()) &
            (results_df["Title"].str.contains(" averaged", case=False, na=False))
        ]


        if not df_linear.empty:
            plot_grouped_enzymatic_rate(
                df_linear,
                column_to_plot="k1_minute_normalized",
                sort=True,
                output_file=str(output_dir / "linear_k_grouped_plot.png"),
                n_threshold=0,
                figsize=(6, 5),
                figure_title="O.R.R. Enzymatic Rates (linear fits)"
            )
        else:
            print("[WARN] No averaged linear_k1 entries found to plot.")
    else:
        print("[WARN] 'k1_minute_normalized' column not found. Skipping linear plot.")






    # ── Plot only k1_kmod-fit averages (fit_model == 'k1_kmod') ───────────────────
    df_k1_kmod = results_df[
        (results_df["fit_model"] == "fit_k1_kmod") &
        (results_df["k1_minute_normalized"].notna()) &
        (results_df["Title"].str.contains(" averaged", case=False, na=False))
    ]

    plot_grouped_enzymatic_rate(
        df_k1_kmod,
        column_to_plot="k1_minute_normalized",
        sort=True,
        output_file=str(output_dir / "k1_minute_normalized_grouped_plot.png"),
        n_threshold=0,
        figsize=(6, 5),
        figure_title="O.R.R. Enzymatic Rates (two-linear-fits model, k1)"
    )



    # ── Plot all k2 fits (assumes only available when using k1_kmod fits) ─────────
    df_k2_all = results_df[
        (results_df["k2_minute_normalized"].notna()) &
        (results_df["Title"].str.contains(" averaged", case=False, na=False))
    ]





    plot_grouped_enzymatic_rate(
        df_k2_all,
        column_to_plot="k2_minute_normalized",
        sort=True,
        output_file=str(output_dir / "k2_minute_normalized_grouped_plot.png"),
        n_threshold=0,
        figsize=(6, 5),
        figure_title="O.R.R. Enzymatic Rates (two-linear fits model, k2)"
    )



    # print(results_df[results_df["Title"].str.contains("averaged", case=False, na=False)][["Title", "first_order_k1"]])

    # -- Plotting the first_order_k1 set safely
    if "k1_minute_normalized" in results_df.columns:
        df_first_order = results_df[
            (results_df["fit_model"] == "first_order_k1") &
            (results_df["k1_minute_normalized"].notna()) &
            (results_df["Title"].str.contains(" averaged", case=False, na=False))
        ]

        if not df_first_order.empty:
            plot_grouped_enzymatic_rate(
                df_first_order,
                column_to_plot="k1_minute_normalized",
                sort=True,
                output_file=str(output_dir / "first_order_k1_grouped_plot.png"),
                n_threshold=0,
                figsize=(6, 5),
                figure_title="O.R.R. Enzymatic Rates (first-order fits)"
            )
        else:
            print("[WARN] No averaged first-order entries found to plot.")
    else:
        print("[WARN] 'k1_minute_normalized' column not found in DataFrame. Skipping first-order plot.")






if __name__ == "__main__":
    main()
