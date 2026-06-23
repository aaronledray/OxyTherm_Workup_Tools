from dataclasses import dataclass
import numpy as np
import pandas as pd
import os



@dataclass
class ORRExperiment:
    title: str
    time: np.ndarray
    oxygen: np.ndarray
    raw_df: pd.DataFrame





def load_orr_csv(filepath: str) -> ORRExperiment:
    """
    Robustly loads an OxyTherm CSV by scanning for first data line ('0.0') and extracting columns manually.
    """
    with open(filepath, 'r') as file:
        lines = file.readlines()

    # Find where data starts
    try:
        start_index = next(i for i, line in enumerate(lines) if line.startswith('0.0'))
    except StopIteration:
        raise ValueError(f"No line starting with '0.0' found in file: {filepath}")

    # Slice from first data row until a 'Stop' line (if present)
    data_lines = []
    for line in lines[start_index:]:
        if 'Stop' in line:
            break
        data_lines.append(line.strip())

    # Parse columns manually
    time_vals = []
    oxygen_vals = []
    for line in data_lines:
        parts = line.split(',')
        if len(parts) >= 2:
            try:
                time_vals.append(float(parts[0]))
                oxygen_vals.append(float(parts[1]))
            except ValueError:
                continue  # skip invalid rows

    time = np.array(time_vals)
    oxygen = np.array(oxygen_vals)
    title = os.path.splitext(os.path.basename(filepath))[0]

    # Construct raw_df just for display/reference
    raw_df = pd.DataFrame({'Time': time, 'Oxygen 1': oxygen})

    return ORRExperiment(title=title, time=time, oxygen=oxygen, raw_df=raw_df)








import pandas as pd
import numpy as np





import pandas as pd

# def load_fit_intervals(title: str, csv_path: str = "fit_intervals.csv") -> tuple[float, float, float, float, float | None]:
#     """
#     Loads interval definitions (s1, e1, s2, e2, s3) for a given experiment title from a CSV.

#     The CSV must contain columns: 'Title', 'Start1', 'End1', 'Start2', 'End2'.
#     If 'Start3' is missing or not present for a given row, returns None for it.
#     """
#     df = pd.read_csv(csv_path)
#     row = df[df["Title"] == title]

#     if row.empty:
#         raise ValueError(f"Title '{title}' not found in {csv_path}")

#     s1 = float(row["Start1"])
#     e1 = float(row["End1"])
#     s2 = float(row["Start2"])
#     e2 = float(row["End2"])

#     s3 = None  # default if Start3 not present
#     if "Start3" in df.columns:
#         val = row["Start3"].values[0]
#         if pd.notna(val):
#             s3 = float(val)

#     return s1, e1, s2, e2, s3





import pandas as pd



def load_fit_intervals(title: str, csv_path: str = "fit_intervals.csv") -> tuple:
    """
    Loads interval definitions (s1, e1, s2, e2, s3, fit_method) for a given experiment title.

    Returns:
        s1 (float): Start1
        e1 (float): End1
        s2 (float or None): Start2 (None if missing)
        e2 (float or None): End2 (None if missing)
        s3 (float or None): Start3 (None if missing)
        fit_method (str or None): Fit method string (None if missing)
    """
    import pandas as pd

    df = pd.read_csv(csv_path)
    df["Title"] = df["Title"].astype(str)
    title = str(title)

    row = df[df["Title"] == title]
    if row.empty:
        raise ValueError(f"[ERROR] Title '{title}' not found in {csv_path}")

    row = row.iloc[0]

    s1 = float(row["Start1"])
    e1 = float(row["End1"])
    s2 = float(row["Start2"]) if "Start2" in df.columns and pd.notna(row["Start2"]) else None
    e2 = float(row["End2"]) if "End2" in df.columns and pd.notna(row["End2"]) else None
    s3 = float(row["Start3"]) if "Start3" in df.columns and pd.notna(row["Start3"]) else None
    fit_method = str(row["fit_method"]).strip() if "fit_method" in df.columns and pd.notna(row["fit_method"]) else None

    return s1, e1, s2, e2, s3, fit_method




# adding above into load_experiments.py

# such that they can be used for fitting the background rate and showing thedotted-vertical-lines for the catalytic region (start2, end2)




# core/load_experiments.py



def load_enzyme_concentration(title, csv_path):
    """
    Load the enzyme concentration for a given experiment title from a CSV file.

    Parameters:
        title (str): The experiment title to match.
        csv_path (str or Path): Path to the enzyme_concentrations.csv file.

    Returns:
        float: The concentration (μM) or raises KeyError if not found.
    """
    df = pd.read_csv(csv_path)
    match = df[df['Title'] == title]

    if match.empty:
        raise KeyError(f"No concentration entry found for title '{title}' in {csv_path}")
    
    return float(match["Concentration (uM)"].values[0])



