#!/opt/anaconda3/bin/python


# USE:

# python single_analysis/pipeline.py data/A43Y_KPI7_2.csv

from pathlib import Path
import sys





# Add the repo root to sys.path so "core" is importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# YEAH ITS right....

# Fix Python module import style
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # Add root of oxytherm_tools to sys.path


import numpy as np
import argparse




# ?? no module named core???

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




def main():


    from pathlib import Path
    import sys
    parser = argparse.ArgumentParser(description="Load and check a single OxyTherm CSV file.")
    parser.add_argument("csv_file", type=str, help="Path to the CSV file to load")
    parser.add_argument("--SVD", action="store_true", help="Use SVD to fit linear slopes only")
    parser.add_argument("--kmod_blended", action="store_true", help="Use fixed k1/k2 and fit only kmod")
    parser.add_argument("--fit_k1_kmod", action="store_true", help="Fit k1 and kmod using fixed k2")

    args = parser.parse_args()
    filepath = args.csv_file

    # UnboundLocalError: local variable 'Path' referenced before assignment ???
    input_path = Path(filepath)

    fit_csv_path = input_path.parent / "fit_intervals.csv"

    fit_mode = None         # e.g. "fit_k1_kmod"
    k1_net = k2_net = kmod = None  # store values to write





    try:
        experiment: ORRExperiment = load_orr_csv(filepath)
        print(f"[SUCCESS] Loaded experiment '{experiment.title}' with {len(experiment.time)} time points.")




        # # BRINGING IN THE FIT INTERVALS FILE:
        # try:

        #     from pathlib import Path
        #     fit_csv_path = Path(filepath).parent / "fit_intervals.csv"
        #     s1, e1, s2, e2 = load_fit_intervals(experiment.title, csv_path=str(fit_csv_path))

        #     print(f"[INFO] Fit intervals: s1={s1}, e1={e1}, s2={s2}, e2={e2}")
        # except Exception as e:
        #     print(f"[WARN] Could not load fit intervals: {e}")
        #     s1 = e1 = s2 = e2 = None 



        # BRINGING IN THE FIT INTERVALS FILE:
        try:
            from pathlib import Path
            fit_csv_path = Path(filepath).parent / "fit_intervals.csv"
            s1, e1, s2, e2, s3 = load_fit_intervals(experiment.title, csv_path=str(fit_csv_path))

            print(f"[INFO] Fit intervals: s1={s1}, e1={e1}, s2={s2}, e2={e2}, s3={s3}")
        except Exception as e:
            print(f"[WARN] Could not load fit intervals: {e}")
            s1 = e1 = s2 = e2 = s3 = None







        enzyme_csv_path = input_path.parent / "enzyme_concentrations.csv"
        #print(f"[DEBUG] Looking for enzyme_concentrations.csv at: {enzyme_csv_path}")


        if not enzyme_csv_path.exists():
            print(f"[WARN] enzyme_concentrations.csv does not exist at expected location: {enzyme_csv_path}")
            enzyme_conc = None


        else:
            try:
                #print(f"[DEBUG] Attempting to load concentration for experiment title: '{experiment.title}'")
                enzyme_conc = load_enzyme_concentration(experiment.title, enzyme_csv_path)
                #print(f"[INFO] Loaded enzyme concentration for '{experiment.title}': {enzyme_conc:.2f} μM")
            except Exception as e:
                print(f"[WARN] Could not load enzyme concentration: {e}")
                enzyme_conc = None



        # Debug: show first few lines
        #print("\n[INFO] First few rows of raw data:")
        #print(experiment.raw_df.head())



        # Check dtype
        #print(f"\n[INFO] Time dtype: {experiment.time.dtype}, Oxygen dtype: {experiment.oxygen.dtype}")


        if not np.issubdtype(experiment.time.dtype, np.number):
            print("[WARN] Time data is not numeric!")
        if not np.issubdtype(experiment.oxygen.dtype, np.number):
            print("[WARN] Oxygen data is not numeric!")



    except Exception as e:
        print(f"[ERROR] Failed to load experiment from '{filepath}': {e}")
        return



    # Now! After successful load!!!!!:
    # Fit linear background once and pass it in:
    try:
        m_bg, b_bg = fit_linear_background(experiment.time, experiment.oxygen, s1, e1)
        print(f"[RESULT] Background rate: {m_bg:.4f} μM/s")
    except Exception as e:
        print(f"[WARN] Background rate fit failed: {e}")
        m_bg = b_bg = None



    # Ensure e2 is valid - that's End2, else it's the end
    if e2 is None or (isinstance(e2, float) and np.isnan(e2)):
        e2 = experiment.time[-1] # end, if:
        print(f"[INFO] End2 missing — using end of time series: {e2:.2f} s")












    # Extracting the catalytic region:
    mask = (experiment.time >= s2) & (experiment.time <= e2) # after start 2, below e2
    t_fit = experiment.time[mask] # timespan for fitting-area
    O2_fit = experiment.oxygen[mask] # same, relevant O2 data.

    if len(t_fit) == 0 or len(O2_fit) == 0:
        print(f"[ERROR] No data points found between Start2={s2} and End2={e2}")
        return


 



    if args.SVD:
        print("[INFO] Using SVD-based catalytic fit")
        
        O2_sim, slope1, slope2 = fit_catalyst_transition_svd(t_fit, O2_fit)
        k1p = slope1
        k2p = slope2
        kmod = None



    elif args.kmod_blended:
        print("[INFO] Using anchored-slope + kmod-blend catalytic fit")



        # - [X] Investigate
        # t_fit and O2_fit are the cat-data-ranges:
        O2_anchor_sim, _, k1p, k2p = fit_two_slope_guided(t_fit, O2_fit, anchor_fraction=0.05)



        # - [ ] Investigate

        # What is t0=s2 doing here, huh??
        O2_sim, kmod = fit_kmod_from_fixed_k1_k2(t_fit, O2_fit, k1p, k2p)




    plot_kwargs = {
        "exp": experiment,
        "s1": s1, "e1": e1, "s2": s2, "e2": e2,
        "m_bg": m_bg, "b_bg": b_bg,
        "output_dir": "output"
    }
 



    if args.fit_k1_kmod:
        print("[INFO] Using fixed-k2 + fit-k1-kmod catalytic fit")

        # settomg for logger:
        fit_mode = "fit_k1_kmod"
        from core.fit_catalyst_transition import (
            fit_kmod_from_fixed_k2_fit_k1,
            fit_linear_k2
        )



        # Step 1: Choose anchor point (s3)
        if s3 is not None:
            print(f"[INFO] Using Start3 = {s3} to define k2")
            anchor_point = s3
        else:
            # Compute anchor point 5% into (s2, e2)
            anchor_fraction = 0.05
            anchor_point = s2 + anchor_fraction * (e2 - s2)
            print(f"[INFO] No Start3 found → using anchor_fraction=0.05 → anchor = {anchor_point:.2f}")

        # Step 2: Compute k2 from late region
        try:
            k2p = fit_linear_k2(t_fit, O2_fit, anchor_point, e2)
        except Exception as e:
            raise RuntimeError(f"Failed to compute k2 using anchor_point={anchor_point:.2f}: {e}")

        # Step 3: Fit for k1 and kmod using fixed k2
        O2_sim, k1p, kmod = fit_kmod_from_fixed_k2_fit_k1(t_fit, O2_fit, k2p)

        # Step 4: Pass to plot
        plot_kwargs["O2_catalytic_fit"] = O2_sim
        plot_kwargs["t_catalytic_fit"] = t_fit

        # setting rates-to-record:
        k1_net = k1p - m_bg
        k2_net = k2p - m_bg

        
    else: # The 2-state other model, got some issues with that one though.
    
        try:
            O2_sim, (k1p, k2p, kmod) = fit_catalyst_transition_model(t_fit, O2_fit, O2_fit[0])
            print(f"[RESULT] Fit k1·E0 = {k1p:.4f}, k2·E0 = {k2p:.4f}, kmod = {kmod:.4f}")
        except Exception as e:
            print(f"[ERROR] Catalyst-transition model fitting failed: {e}")
            O2_sim = t_fit = None




    # PLOTTING: full-style of direct ORR assay

    #plot_path = plot_with_intervals(experiment, s1, e1, s2, e2)
    #plot_path = plot_with_intervals(experiment, s1, e1, s2, e2, m_bg, b_bg)
    # plot_path = plot_with_intervals(
    # experiment, s1, e1, s2, e2,
    # m_bg, b_bg,
    # O2_catalytic_fit=O2_sim,
    # t_catalytic_fit=t_fit,
    # )





    # only compute one anchored slope‐segment pass
    if args.SVD or args.kmod_blended:
        (t1, y1), (t2, y2), k1p, k2p = fit_two_slope_guided(
            t_fit, O2_fit, anchor_fraction=0.05
        )

    # Just those two cases!



    # branch on mode
    if args.SVD:
        # just stitch the two linear segments
        O2_sim = np.concatenate([y1, y2])
        plot_kwargs["O2_catalytic_fit"] = O2_sim
        plot_kwargs["t_catalytic_fit"] = t_fit




    elif args.kmod_blended:
        # anchor initial O2 at start of y1
        # Find first raw value ≥ s 
        #O2_initial = experiment.oxygen[experiment.time >= s2][0]


        O2_sim, kmod = fit_kmod_from_fixed_k1_k2(
            t_fit, O2_fit, k1p, k2p
        )
        plot_kwargs["O2_catalytic_fit"] = O2_sim
        plot_kwargs["t_catalytic_fit"] = t_fit

    else:
        plot_kwargs["O2_catalytic_fit"] = O2_sim
        plot_kwargs["t_catalytic_fit"] = t_fit

    plot_path = plot_with_intervals(**plot_kwargs)
    print(f"[PLOT] Saved annotated plot to: {plot_path}")


    # Ask user if they'd like to edit fit intervals
    edit_prompt = input("\nWould you like to edit the fit intervals? (y/n): ").strip().lower()




    while edit_prompt == 'y':
        edit_fit_intervals_for_title(experiment.title, str(fit_csv_path))

        # Reload intervals
        try:
            s1, e1, s2, e2 = load_fit_intervals(experiment.title, csv_path=str(fit_csv_path))
            print(f"[INFO] Reloaded intervals: s1={s1}, e1={e1}, s2={s2}, e2={e2}")
        except Exception as e:
            print(f"[ERROR] Failed to reload intervals: {e}")
            break

        # Fit background
        try:
            m_bg, b_bg = fit_linear_background(experiment.time, experiment.oxygen, s1, e1)
            print(f"[RESULT] Updated background rate: {m_bg:.4f} μM/s")
        except Exception as e:
            print(f"[WARN] Failed background fit: {e}")
            m_bg = b_bg = None





# NIX, bring in as part of NORMAL LOOP:

        # Fit catalytic region
        try:
            # Ensure e2 is valid
            if e2 is None or (isinstance(e2, float) and np.isnan(e2)):
                e2 = experiment.time[-1]
                print(f"[INFO] End2 missing — using end of time series: {e2:.2f} s")

            mask = (experiment.time >= s2) & (experiment.time <= e2)
            t_fit = experiment.time[mask]
            O2_fit = experiment.oxygen[mask]

            if len(t_fit) == 0 or len(O2_fit) == 0:
                raise ValueError(f"No data points found between Start2={s2} and End2={e2}")

            O2_initial = O2_fit[0]

            O2_sim, (k1p, k2p, kmod) = fit_catalyst_transition_model(t_fit, O2_fit, O2_initial)
            print(f"[RESULT] Updated k1·E₀ = {k1p:.4f}, k2·E₀ = {k2p:.4f}, kmod = {kmod:.4f}")
        except Exception as e:
            print(f"[WARN] Failed catalyst-transition fit: {e}")
            O2_sim = t_fit = None




        # Re-plot with updated fits
        try:
            plot_path = plot_with_intervals(
                experiment, s1, e1, s2, e2,
                m_bg, b_bg,
                O2_catalytic_fit=O2_sim,
                t_catalytic_fit=t_fit
            )


            print(f"[PLOT] Re-saved annotated plot: {plot_path}")
        except Exception as e:
            print(f"[ERROR] Failed to replot: {e}")

        # Prompt again
        edit_prompt = input("\nEdit again? (y/n): ").strip().lower()



# - now: linear fit upon the background region - start1 to end1
#   - include in plot: using blue solid line, the linear fit to start1 end1, that's the 'background rate'



    if m_bg is not None and b_bg is not None and O2_sim is not None:
        print("\n📊 Fit Summary:")
        print(f"  Background rate:        {m_bg:.4f} μM/s")

        if args.SVD:
            print("Catalytic slopes (SVD fit):")



        elif args.kmod_blended:
            print("Catalytic model (anchored k1/k2, fit kmod):")
            print(f"  k1: {k1p:.4f} μM/s")
            print(f"  k2: {k2p:.4f} μM/s")
            print(f"  Catalyst transition kmod: {kmod:.4f} s⁻¹")






        elif args.fit_k1_kmod:
            print("Catalytic model (fixed k2, fit k1 + kmod):")
            print(f"  k1: {k1p:.4f} μM/s")
            print(f"  k2 (fixed): {k2p:.4f} μM/s")
            print(f"  Catalyst transition kmod: {kmod:.4f} s⁻¹")



        else:
            print("Catalytic rates - (not dividing by enzyme concentration):")
            print(f"  Catalytic k1·E₀:        {k1p:.4f} μM/s")
            print(f"  Catalytic k2·E₀:        {k2p:.4f} μM/s")
            print(f"  Catalyst transition kmod: {kmod:.4f} s⁻¹")


        print(f"  Δk1 = k1·E₀ - background: {k1p - m_bg:.4f} μM/s")
        print(f"  Δk2 = k2·E₀ - background: {k2p - m_bg:.4f} μM/s")


        if enzyme_conc and not args.SVD:
            k1_cat = (k1p / enzyme_conc) * 60
            k2_cat = (k2p / enzyme_conc) * 60
            print(f"\nNormalized catalytic rates (μM·min⁻¹·μM⁻¹ enzyme):")
            print(f"  k1 catalytic rate: {k1_cat:.4f} μM·min⁻¹·μM⁻¹")
            print(f"  k2 catalytic rate: {k2_cat:.4f} μM·min⁻¹·μM⁻¹")


    # === Final results write ===
    if fit_mode == "fit_k1_kmod" and all(v is not None for v in [k1_net, k2_net, kmod, enzyme_conc]):
        from core.results_writer import write_results_csv

        write_results_csv(
            input_csv_path=filepath,
            title=experiment.title,
            enzyme_conc=enzyme_conc,
            #background_rate=m_bg,
            k1_subtracted=k1_net,
            k2_subtracted=k2_net,
            kmod=kmod
        )
        print("[SAVE] Results written to results.csv")
    else:
        print("[SKIP] Results not written — missing values or unsupported fit mode.")





if __name__ == "__main__":
    main()



