#!/opt/anaconda3/bin/python

# USE:

# python single_analysis/pipeline.py data/A43Y_KPI7_2.csv

from pathlib import Path
import sys



# YEAH ITS right....

# Fix Python module import style
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Add root of oxytherm_tools to sys.path




import numpy as np
import argparse
import pandas as pd


from core.fit_catalyst_transition import (
    fit_catalyst_transition_model,
    fit_kmod_from_fixed_k1_k2,
    fit_kmod_from_fixed_k2_fit_k1,
    fit_two_slope_guided,
    fit_linear_k1,
    fit_linear_k2
)


from core.fit_catalyst_transition import fit_catalyst_transition_model
from core.fit_catalyst_transition import fit_kmod_from_fixed_k1_k2
from core.load_experiments import load_orr_csv, ORRExperiment
from core.O2_consumed_plotter import plot_O2_consumed, plot_with_intervals
from core.load_experiments import load_fit_intervals
from core.fit_linear import fit_linear_background
from core.fit_interval_editor import edit_fit_intervals_for_title
from core.fit_catalyst_transition import fit_catalyst_transition_model
from core.load_experiments import load_enzyme_concentration
from core.fit_catalyst_transition import fit_catalyst_transition_svd
from core.fit_catalyst_transition import fit_two_slope_guided, fit_kmod_from_fixed_k1_k2
from core.fit_catalyst_transition import fit_two_slope_guided
from core.results_writer import write_results_csv


import re




# options for fit_model is a variable here!

def write_results_csv_batch(results_path, results):
    """
    Save a full new results.csv from a list of result dicts.
    """
    df = pd.DataFrame(results)
    df = df[[
        "title", "enzyme_conc", "fit_model",
        "k1_subtracted", "k2_subtracted", "kmod",
        "k1_minute_normalized", "k2_minute_normalized", "kmod_minute",
        # add more columns here if needed
    ]]
    df.columns = [
        "Title", "enzyme_concentration", "fit_model",
        "k1", "k2", "kmod",
        "k1_minute_normalized", "k2_minute_normalized", "kmod_minute"
    ]
    df.to_csv(results_path, index=False)






def main():

 

    parser = argparse.ArgumentParser(description="Run OxyTherm batch analysis on all .csv files in a directory.")
    parser.add_argument(
        "--input_dir",
        type=str,
        default=".",
        help="Path to the folder containing .csv files (default = current directory)"
    )
    parser.add_argument(
        "--no_plot",
        action="store_true",
        help="Skip plotting and fit interval editing prompts"
    )


    parser.add_argument("--SVD", action="store_true", help="Use SVD to fit linear slopes only")
    parser.add_argument("--kmod_blended", action="store_true", help="Use fixed k1/k2 and fit only kmod")
    parser.add_argument("--fit_k1_kmod", action="store_true", help="Fit k1 and kmod using fixed k2")

    args = parser.parse_args()
    # filepath = args.csv_file

    # UnboundLocalError: local variable 'Path' referenced before assignment ???
    input_dir = Path(args.input_dir)
    csv_files = sorted(input_dir.glob("*.csv"))


    # At the top of your main(), after parsing args:
    all_results = []


    if not csv_files:
        print("[WARN] No .csv files found in:", input_dir)
        return

    all_experiments = []

    for csv_path in csv_files:
        print(f"\n--- Processing {csv_path.name} ---")

        input_path = csv_path.resolve()
        experiment_title = csv_path.stem

        try:
            # Load experiment
            experiment = load_orr_csv(str(csv_path))

            #experiment = load_experiment(str(csv_path))
            print(f"[SUCCESS] Loaded experiment '{experiment.title}' with {len(experiment.time)} time points.")
            all_experiments.append(experiment)  # ✅ Keep track for later export
        except Exception as e:
            print(f"[ERROR] Failed to load {csv_path.name}: {e}")
            continue



        # Load fit intervals
        fit_csv_path = input_path.parent / "fit_intervals.csv"



        if not fit_csv_path.exists():
            print(f"[INFO] fit_intervals.csv not found — creating stub at {fit_csv_path}")
            with open(fit_csv_path, 'w') as f:
                f.write("Title,Start1,End1,Start2,End2,Start3,fit_method\n")
                for csv in csv_files:
                    title = csv.stem
                    # Default values: Start1=0.0, End1=45.0, Start2=60.0
                    f.write(f"{title},0.0,45.0,60.0,,,linear_k1\n")
            print("✅ Stub created with default entries.")
            print("⚠️  Aborting run. Please review and adjust fit_intervals.csv, then re-run.")
            return



        print(fit_csv_path)
        try:
            s1, e1, s2, e2, s3, fit_method = load_fit_intervals(experiment.title, csv_path=str(fit_csv_path))
            print(f"[INFO] Fit intervals: s1={s1}, e1={e1}, s2={s2}, e2={e2}, s3={s3}")
            

            if not fit_method:
                fit_method = "linear_k1"
                print("[INFO] No fit_method specified — defaulting to 'linear_k1'")

            fit_mode = fit_method  # Always assign here


            # if not fit_method:
            #     fit_method = "linear_k1"
            #     print("[INFO] No fit_method specified — defaulting to 'linear_k1'")




        except Exception as e:
            print(f"[WARN] Could not load fit intervals: {e}")
            print("[INFO] Creating fallback fit_intervals.csv...")

            # Define default interval values
            s1 = 0.0
            e1 = 45.0
            s2 = 60.0
            e2 = None
            s3 = None
            fit_method = "linear_k1"

            import csv
            if not fit_csv_path.exists():
                with open(fit_csv_path, "w", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=[
                        "Title", "Start1", "End1", "Start2", "End2", "Start3", "fit_method"
                    ])
                    writer.writeheader()
                    writer.writerow({
                        "Title": experiment.title,
                        "Start1": s1,
                        "End1": e1,
                        "Start2": s2,
                        "End2": "",
                        "Start3": "",
                        "fit_method": fit_method
                    })
                print(f"[INFO] Wrote default fit_intervals.csv to: {fit_csv_path}")
            else:
                print(f"[INFO] fit_intervals.csv already exists at: {fit_csv_path}")





        # # Load enzyme concentration
        # enzyme_csv_path = input_path.parent / "enzyme_concentrations.csv"
        # enzyme_conc = None
        # if enzyme_csv_path.exists():
        #     try:
        #         df = pd.read_csv(enzyme_csv_path)
        #         row = df[df["Title"] == experiment.title]
        #         if not row.empty:
        #             enzyme_conc = float(row["Concentration (uM)"].values[0])
        #             print(f"[INFO] Loaded enzyme concentration for '{experiment.title}': {enzyme_conc:.2f} μM")
        #     except Exception as e:
        #         print(f"[WARN] Failed to read enzyme concentration: {e}")
        # else:
        #     print(f"[WARN] enzyme_concentrations.csv does not exist at: {enzyme_csv_path}")



        # Load enzyme concentration
        enzyme_csv_path = input_path.parent / "enzyme_concentrations.csv"
        enzyme_conc = None

        if enzyme_csv_path.exists():
            try:
                df = pd.read_csv(enzyme_csv_path)
                row = df[df["Title"] == experiment.title]
                if not row.empty:
                    enzyme_conc = float(row["Concentration (uM)"].values[0])
                    print(f"[INFO] Loaded enzyme concentration for '{experiment.title}': {enzyme_conc:.2f} μM")
                else:
                    print(f"[WARN] No concentration found for '{experiment.title}' in enzyme_concentrations.csv")
                    enzyme_conc = 20.0  # fallback default
                    print(f"[INFO] Defaulting to 20 μM for now. Please update the file: {enzyme_csv_path}")
            except Exception as e:
                print(f"[WARN] Failed to read enzyme concentration: {e}")
        else:
            # Create the file with default values for all .csv files
            print(f"[WARN] enzyme_concentrations.csv does not exist at: {enzyme_csv_path}")
            print(f"[INFO] Creating it now with default 20 μM for each experiment in: {input_dir}")
            import csv

            all_titles = [f.stem for f in csv_files]
            with open(enzyme_csv_path, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=["Title", "Concentration (uM)"])
                writer.writeheader()
                for title in all_titles:
                    writer.writerow({"Title": title, "Concentration (uM)": 20.0})

            print("✅ enzyme_concentrations.csv created with default values.")
            print("⚠️ Please update the concentrations manually, then re-run the script.")
            exit(0)




        # Initialize placeholders for result logging
        fit_mode = None
        k1_net = k2_net = kmod = None




        # Fit background
        try:
            m_bg, b_bg = fit_linear_background(experiment.time, experiment.oxygen, s1, e1)
            print(f"[RESULT] Background rate: {m_bg:.4f} μM/s")
        except Exception as e:
            print(f"[WARN] Background rate fit failed: {e}")
            m_bg = b_bg = None







        # ✅ Extract the catalytic region — insert your block **here**
        # Handle missing End2 gracefully
        if e2 is None:
            e2 = experiment.time[-1]
            print(f"[INFO] End2 missing — using last time point: {e2:.2f} s")

            
        if s2 is None:
            print(f"[ERROR] Start2 is missing — cannot define catalytic window for '{experiment.title}'")
            continue  # Skip this file

        mask = (experiment.time >= s2) & (experiment.time <= e2)
        t_fit = experiment.time[mask]
        O2_fit = experiment.oxygen[mask]

        if len(t_fit) == 0 or len(O2_fit) == 0:
            print(f"[ERROR] No data points found between Start2={s2} and End2={e2}")
            #continue  # skip this file







# WAIT A SEC!!!



        fit_mode = fit_method  # for logging and results

        from core.fit_catalyst_transition import (
            fit_kmod_from_fixed_k2_fit_k1,
            fit_linear_k2
        )



        # # -- Dispatch to appropriate method
        # if fit_method == "fit_k1_kmod":


        #     # -- Choose anchor point for k2 fit
        #     if s3 is not None:
        #         anchor_point = s3
        #         print(f"[INFO] Using Start3 = {anchor_point} to define k2")
        #     else:
        #         anchor_fraction = 0.05
        #         anchor_point = s2 + anchor_fraction * (e2 - s2)
        #         print(f"[INFO] No Start3 found → using anchor_fraction=0.05 → anchor = {anchor_point:.2f}")

        #     # -- Fit k2
        #     try:
        #         k2p = fit_linear_k2(t_fit, O2_fit, anchor_point, e2)
        #     except Exception as e:
        #         print(f"[ERROR] Could not compute k2: {e}")
        #         #continue


        #     try:
        #         O2_sim, k1p, kmod = fit_kmod_from_fixed_k2_fit_k1(t_fit, O2_fit, k2p)
        #     except Exception as e:
        #         print(f"[ERROR] Fitting k1/kmod failed: {e}")
        #         #continue

        #     fit_mode = "fit_k1_kmod"


        #     # Subtract background
        #     if m_bg is not None:
        #         k1_net = k1p - m_bg
        #         k2_net = k2p - m_bg
        #     else:
        #         k1_net = k1p
        #         k2_net = k2p


        if fit_method == "fit_k1_kmod":

            # -- Choose anchor point for k2 fit
            if s3 is not None:
                anchor_point = s3
                print(f"[INFO] Using Start3 = {anchor_point} to define k2")
            else:
                anchor_fraction = 0.05
                anchor_point = s2 + anchor_fraction * (e2 - s2)
                print(f"[INFO] No Start3 found → using anchor_fraction=0.05 → anchor = {anchor_point:.2f}")

            # Try fitting k2
            try:
                k2p = fit_linear_k2(t_fit, O2_fit, anchor_point, e2)
            except Exception as e:
                print(f"[ERROR] Could not compute k2: {e}")
                continue  # Skip this experiment safely

            # Try fitting k1 and kmod using fixed k2
            try:
                O2_sim, k1p, kmod = fit_kmod_from_fixed_k2_fit_k1(t_fit, O2_fit, k2p)
            except Exception as e:
                print(f"[ERROR] Fitting k1/kmod failed: {e}")
                continue  # Skip this experiment safely

            # Only if all above succeeded:
            fit_mode = "fit_k1_kmod"

            # Subtract background
            if m_bg is not None:
                k1_net = k1p - m_bg
                k2_net = k2p - m_bg
            else:
                k1_net = k1p
                k2_net = k2p





        # elif fit_mode == "first_order_k1":
        #     from core.fit_models import fit_k1_first_order

        #     result = fit_k1_first_order(experiment.time, experiment.signal, s2, e2)
        #     k1_net = result["rate"]
        #     kmod = None
        #     k2_net = None


        elif fit_method == "first_order_k1":
            from core.fit_models import fit_k1_first_order

            try:
                result = fit_k1_first_order(t_fit, O2_fit, s2, e2)
                k1p = result["rate"]
                O2_sim = result["fit_y"]
                fit_mode = "first_order_k1"
                kmod = None
                k2_net = None

                if m_bg is not None:
                    k1_net = k1p - m_bg
                else:
                    k1_net = k1p

            except Exception as e:
                print(f"[ERROR] First-order fit failed: {e}")
                continue




        elif fit_method == "linear_k1":
            from core.fit_catalyst_transition import simulate_linear_decay

            try:
                # Fit left anchor (k1 only)
                from core.fit_catalyst_transition import fit_linear_k1
                #k1p = fit_linear_k1(t_fit, O2_fit, s2, anchor_point)

                k1p = fit_linear_k1(t_fit, O2_fit, s2, e2)
                O2_start = O2_fit[0]
                O2_sim = simulate_linear_decay(t_fit, k1p, O2_start, s2)



                kmod = None  # not used in this mode
                
                #O2_sim = simulate_linear_decay(t_fit, O2_fit[0], k1p)
            except Exception as e:
                print(f"[ERROR] Linear k1 fit failed: {e}")
                #continue

            fit_mode = "linear_k1"

            if m_bg is not None:
                k1_net = k1p - m_bg
                k2_net = None  # Not used in this mode
            else:
                k1_net = k1p
                k2_net = None


        else:
            print(f"[ERROR] Unknown fit_method: '{fit_method}'")
            #continue












        experiment_dir = csv_path.parent
        output_dir = experiment_dir / "output_files"
        output_dir.mkdir(parents=True, exist_ok=True)

        plot_filename = f"{experiment.title}_O2trace_annotated.png"
        plot_path = output_dir / plot_filename







        plot_kwargs = {
            "exp": experiment,
            "s1": s1, "e1": e1, "s2": s2, "e2": e2,
            "m_bg": m_bg, "b_bg": b_bg,
            "O2_catalytic_fit": O2_sim,
            "t_catalytic_fit": t_fit,
            "output_file": str(plot_path),  # ✅ Use this instead
        }
        # Plot!



        if not args.no_plot:
            # existing code for plotting and editing intervals
    
            plot_with_intervals(**plot_kwargs)







            k2p = None
            kmod = None


            print(f"[PLOT] Saved annotated plot to: {plot_path}")


            # === LOOP UNTIL USER IS SATISFIED WITH FIT INTERVALS ===
            while True:
                edit_prompt = input("\nWould you like to edit the fit intervals? (y/n): ").strip().lower()
                if edit_prompt != 'y':
                    break

                # Launch CLI editor
                from core.fit_interval_editor import edit_fit_intervals_for_title
                edit_fit_intervals_for_title(experiment.title, str(fit_csv_path))

                # Reload intervals
                try:
                    s1, e1, s2, e2, s3, fit_method = load_fit_intervals(experiment.title, csv_path=str(fit_csv_path))
                    print(f"[INFO] Reloaded intervals: s1={s1}, e1={e1}, s2={s2}, e2={e2}, s3={s3}")
                except Exception as e:
                    print(f"[ERROR] Failed to reload intervals: {e}")
                    break

                # Recompute background
                try:
                    m_bg, b_bg = fit_linear_background(experiment.time, experiment.oxygen, s1, e1)
                    print(f"[RESULT] Updated background rate: {m_bg:.4f} μM/s")
                except Exception as e:
                    print(f"[WARN] Background fit failed: {e}")
                    m_bg = b_bg = None




                # Re-extract catalytic window


                if e2 is None:
                    e2 = experiment.time[-1]
                    print(f"[INFO] End2 missing — using last time point: {e2:.2f} s")

                mask = (experiment.time >= s2) & (experiment.time <= e2)
                t_fit = experiment.time[mask]
                O2_fit = experiment.oxygen[mask]






                if len(t_fit) == 0 or len(O2_fit) == 0:
                    print(f"[ERROR] No data between Start2={s2} and End2={e2}")
                    break







                # === REFIT based on current mode ===
                try:
                    if fit_method == "fit_k1_kmod":
                        anchor_point = s3 if s3 is not None else s2 + 0.05 * (e2 - s2)
                        k2p = fit_linear_k2(t_fit, O2_fit, anchor_point, e2)
                        O2_sim, k1p, kmod = fit_kmod_from_fixed_k2_fit_k1(t_fit, O2_fit, k2p)

                    elif fit_method == "linear_k1":
                        k1p = fit_linear_k1(t_fit, O2_fit, s2, e2)
                        O2_sim = simulate_linear_decay(t_fit, k1p, O2_fit[0], s2)
                        k2p = kmod = None

                    elif fit_method == "first_order_k1":
                        from core.fit_models import fit_k1_first_order
                        result = fit_k1_first_order(t_fit, O2_fit, s2, e2)
                        k1p = result["rate"]
                        O2_sim = result["fit_y"]
                        k2p = kmod = None

                    else:
                        raise ValueError(f"Unknown fit method: {fit_method}")






                    # Update plot kwargs
                    plot_kwargs.update({
                        "s1": s1, "e1": e1, "s2": s2, "e2": e2,
                        "m_bg": m_bg, "b_bg": b_bg,
                        "O2_catalytic_fit": O2_sim,
                        "t_catalytic_fit": t_fit
                    })




                    # Plot again
                    plot_path = plot_with_intervals(**plot_kwargs)
                    print(f"[PLOT] Re-saved annotated plot: {plot_path}")

                except Exception as e:
                    print(f"[ERROR] Refit or replot failed: {e}")
                    break






            print("\n📊 Fit Summary:")
            print(f"  Background rate:        {m_bg:.4f} μM/s")
            if k1p is not None: print(f"  k1: {k1p:.4f} μM/s")
            if k2p is not None: print(f"  k2: {k2p:.4f} μM/s")
            if kmod is not None: print(f"  Catalyst transition kmod: {kmod:.4f} s⁻¹")



        k1_min_norm = 60 * k1_net / enzyme_conc if enzyme_conc and k1_net is not None else None
        k2_min_norm = 60 * k2_net / enzyme_conc if enzyme_conc and k2_net is not None else None
        kmod_min = 60 * kmod if kmod is not None else None



        # if fit_mode in {"fit_k1_kmod", "linear_k1", "first_order_k1"} and k1_net is not None:
        #     from core.results_writer import write_results_csv


        if fit_mode in {"fit_k1_kmod", "linear_k1", "first_order_k1"} and k1_net is not None:
            all_results.append({
                "input_csv_path": csv_path,
                "title": experiment.title,
                "enzyme_conc": enzyme_conc,
                "k1_subtracted": k1_net,
                "k2_subtracted": k2_net,
                "kmod": kmod,
                "fit_model": fit_mode,
                "k1_minute_normalized": k1_min_norm,
                "k2_minute_normalized": k2_min_norm,
                "kmod_minute": kmod_min
            })
        else:
            print(f"[SKIP] No results saved for '{experiment.title}' — unsupported mode or missing values.")



    # Path to results.csv
    results_path = input_dir / "output_files" / "results.csv"

    if all_results:
        if results_path.exists():
            response = input(f"[WARN] '{results_path.name}' already exists. Overwrite entire file? (y/n): ").strip().lower()
            if response != 'y':
                print("[ABORT] User declined overwrite. No results were saved.")
                return

        # Now write all collected results

        write_results_csv_batch(
            results_path=results_path,
            results=all_results
        )
        print(f"[SAVE] Wrote {len(all_results)} entries to: {results_path}")
    else:
        print("[INFO] No results to write — skipping file generation.")




    print("\n[EXPORT] Choose which experimental traces to export to CSV:")
    for idx, exp in enumerate(all_results):
        print(f"{idx + 1}. {exp['title']}")

    selection = input("\nEnter numbers of experiments to export (e.g. 1,3,5): ").strip()
    

    selected_indices = set()
    try:
        selected_indices = {int(i.strip()) - 1 for i in selection.split(",") if i.strip().isdigit()}
    except Exception:
        print("[ERROR] Invalid input format. Skipping export.")

    experiments_to_export = [all_experiments[i] for i in selected_indices]

    enzyme_csv_path = input_path.parent / "enzyme_concentrations.csv"
    enzyme_conc_lookup = {}

    if enzyme_csv_path.exists():
        try:
            df_enzyme = pd.read_csv(enzyme_csv_path)
            for _, row in df_enzyme.iterrows():
                enzyme_conc_lookup[row["Title"]] = float(row["Concentration (uM)"])
            print(f"[INFO] Loaded {len(enzyme_conc_lookup)} enzyme concentrations from {enzyme_csv_path}")
        except Exception as e:
            print(f"[WARN] Failed to read enzyme concentrations: {e}")
            enzyme_conc_lookup = {}
    else:
        print(f"[WARN] enzyme_concentrations.csv not found at {enzyme_csv_path}")
        enzyme_conc_lookup = {}


    export_dir = input_path.parent / "output_files" / "exported"

    export_dir.mkdir(parents=True, exist_ok=True)

    for experiment in experiments_to_export:
        title = experiment.title  # using .title since it's a dataclass
        enzyme_conc = enzyme_conc_lookup.get(title, 20.0)

        safe_title = re.sub(r'[^a-zA-Z0-9_]+', '_', title.strip()).lower()
        export_path = export_dir / f"{safe_title}_export.csv"

        if export_path.exists():
            response = input(f"[WARN] '{export_path.name}' exists. Overwrite? (y/n): ").strip().lower()
            if response != 'y':
                print("[SKIP] Export canceled.")
                continue

        df = experiment.raw_df.copy()
        df.insert(0, "enzyme_concentration_uM", enzyme_conc)

        df.to_csv(export_path, index=False)
        print(f"[EXPORT] Saved to: {export_path}")


if __name__ == "__main__":
    main()



