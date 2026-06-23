

# import os
# import pandas as pd
# from pathlib import Path

# def write_results_csv(
#     title,
#     enzyme_conc,
#     k1_subtracted,
#     k2_subtracted,
#     kmod,
#     pH=None,
#     buffer=None,
#     catalase=None,
#     temperature=None,
#     input_csv_path=None,
# ):
#     """
#     Write or update a row in results.csv with catalytic fit parameters.
#     """
#     # Compute normalized rates
   
#     k1_norm = 60 * k1_subtracted / enzyme_conc if enzyme_conc is not None and k1_subtracted is not None else None
#     k2_norm = 60 * k2_subtracted / enzyme_conc if enzyme_conc is not None and k2_subtracted is not None else None
#     kmod_min = 60 * kmod if kmod is not None else None


#     # Determine output path
#     input_path = Path(input_csv_path)
#     out_dir = input_path.parent / "output_files"
#     out_dir.mkdir(exist_ok=True)
#     result_path = out_dir / "results.csv"

#     # Load or create DataFrame
#     if result_path.exists():
#         df = pd.read_csv(result_path)
#     else:
#         df = pd.DataFrame(columns=[
#             "Title", "enzyme_concentration", "pH", "buffer", "catalase", "temperature",
#             "k1", "k2", "kmod",
#             "k1_minute_normalized", "k2_minute_normalized", "kmod_minute"
#         ])

#     # Check for existing row
#     if title in df["Title"].values:
#         idx = df.index[df["Title"] == title][0]
#     else:
#         idx = len(df)
#         df.loc[idx, "Title"] = title

#     # Helper to preserve filled values
#     def safe_set(col, val):
#         if col not in df.columns:
#             df[col] = None  # Add column if missing
#         if pd.isna(df.loc[idx, col]) or df.loc[idx, col] in ["", None]:
#             df.loc[idx, col] = val


#     # Update fields
#     safe_set("enzyme_concentration", enzyme_conc)
#     safe_set("pH", pH)
#     safe_set("buffer", buffer)
#     safe_set("catalase", catalase)
#     safe_set("temperature", temperature)

#     df.loc[idx, "k1"] = k1_subtracted
#     df.loc[idx, "k2"] = k2_subtracted
#     df.loc[idx, "kmod"] = kmod

#     df.loc[idx, "k1_minute_normalized"] = k1_norm
#     df.loc[idx, "k2_minute_normalized"] = k2_norm
#     df.loc[idx, "kmod_minute"] = kmod_min

#     df.to_csv(result_path, index=False)
#     print(f"[SAVE] Results written/updated at: {result_path}")




# import os
# import pandas as pd
# from pathlib import Path

# def write_results_csv(
#     title,
#     enzyme_conc,
#     k1_subtracted,
#     k2_subtracted,
#     kmod,
#     fit_model=None,  # ✅ NEW ARG
#     pH=None,
#     buffer=None,
#     catalase=None,
#     temperature=None,
#     input_csv_path=None,
# ):
#     """
#     Write or update a row in results.csv with catalytic fit parameters.
#     """
#     # Compute normalized rates
#     k1_norm = 60 * k1_subtracted / enzyme_conc if enzyme_conc is not None and k1_subtracted is not None else None
#     k2_norm = 60 * k2_subtracted / enzyme_conc if enzyme_conc is not None and k2_subtracted is not None else None
#     kmod_min = 60 * kmod if kmod is not None else None

#     # Determine output path
#     input_path = Path(input_csv_path)
#     out_dir = input_path.parent / "output_files"
#     out_dir.mkdir(exist_ok=True)
#     result_path = out_dir / "results.csv"

#     # Load or create DataFrame
#     if result_path.exists():
#         df = pd.read_csv(result_path)
#     else:
#         df = pd.DataFrame(columns=[
#             "Title", "enzyme_concentration", "pH", "buffer", "catalase", "temperature",
#             "fit_model",  # ✅ ADD COLUMN
#             "k1", "k2", "kmod",
#             "k1_minute_normalized", "k2_minute_normalized", "kmod_minute"
#         ])

#     # Check for existing row
#     if title in df["Title"].values:
#         idx = df.index[df["Title"] == title][0]
#     else:
#         idx = len(df)
#         df.loc[idx, "Title"] = title

#     # Helper to preserve filled values
#     def safe_set(col, val):
#         if col not in df.columns:
#             df[col] = None  # Add column if missing
#         if pd.isna(df.loc[idx, col]) or df.loc[idx, col] in ["", None]:
#             df.loc[idx, col] = val

#     # Update fields
#     safe_set("enzyme_concentration", enzyme_conc)
#     safe_set("pH", pH)
#     safe_set("buffer", buffer)
#     safe_set("catalase", catalase)
#     safe_set("temperature", temperature)
#     safe_set("fit_model", fit_model)  # ✅ UPDATE FIT MODEL

#     df.loc[idx, "k1"] = k1_subtracted
#     df.loc[idx, "k2"] = k2_subtracted
#     df.loc[idx, "kmod"] = kmod

#     df.loc[idx, "k1_minute_normalized"] = k1_norm
#     df.loc[idx, "k2_minute_normalized"] = k2_norm
#     df.loc[idx, "kmod_minute"] = kmod_min

#     df.to_csv(result_path, index=False)
#     print(f"[SAVE] Results written/updated at: {result_path}")


import os
import pandas as pd
from pathlib import Path




def write_results_csv(
    title,
    enzyme_conc,
    k1_subtracted,
    k2_subtracted,
    kmod,
    fit_model=None,
    pH=None,
    buffer=None,
    catalase=None,
    temperature=None,
    input_csv_path=None,
    k1_minute_normalized=None,  # ✅ Accept externally pre-computed values
    k2_minute_normalized=None,
    kmod_minute=None,
):
    """
    Write or update a row in results.csv with catalytic fit parameters.
    """

    # Fallback compute if not passed in explicitly
    if k1_minute_normalized is None and enzyme_conc and k1_subtracted is not None:
        k1_minute_normalized = 60 * k1_subtracted / enzyme_conc
    if k2_minute_normalized is None and enzyme_conc and k2_subtracted is not None:
        k2_minute_normalized = 60 * k2_subtracted / enzyme_conc
    if kmod_minute is None and kmod is not None:
        kmod_minute = 60 * kmod

    # Determine output path
    input_path = Path(input_csv_path)
    out_dir = input_path.parent / "output_files"
    out_dir.mkdir(exist_ok=True)
    result_path = out_dir / "results.csv"

    # Load or initialize results DataFrame
    if result_path.exists():
        df = pd.read_csv(result_path)
    else:
        df = pd.DataFrame(columns=[
            "Title", "enzyme_concentration", "pH", "buffer", "catalase", "temperature",
            "fit_model",
            "k1", "k2", "kmod",
            "k1_minute_normalized", "k2_minute_normalized", "kmod_minute"
        ])

    # Find or create row
    if title in df["Title"].values:
        idx = df.index[df["Title"] == title][0]
    else:
        idx = len(df)
        df.loc[idx, "Title"] = title

    # Safely update values
    def safe_set(col, val):
        if col not in df.columns:
            df[col] = None
        if pd.isna(df.loc[idx, col]) or df.loc[idx, col] in ["", None]:
            df.loc[idx, col] = val

    safe_set("enzyme_concentration", enzyme_conc)
    safe_set("pH", pH)
    safe_set("buffer", buffer)
    safe_set("catalase", catalase)
    safe_set("temperature", temperature)
    safe_set("fit_model", fit_model)

    df.loc[idx, "k1"] = k1_subtracted
    df.loc[idx, "k2"] = k2_subtracted
    df.loc[idx, "kmod"] = kmod

    df.loc[idx, "k1_minute_normalized"] = k1_minute_normalized
    df.loc[idx, "k2_minute_normalized"] = k2_minute_normalized
    df.loc[idx, "kmod_minute"] = kmod_minute

    df.to_csv(result_path, index=False)
    print(f"[SAVE] Results written/updated at: {result_path}")
