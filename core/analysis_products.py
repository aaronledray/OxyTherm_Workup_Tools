# core/analysis_products.py

from dataclasses import dataclass
import numpy as np


import pandas as pd



from dataclasses import dataclass
from typing import Optional





from dataclasses import dataclass
from typing import Optional


# @dataclass
# class ProductsAnalysisExperiment:
#     title: str
#     H2O_rate: Optional[float]
#     ROS_rate: Optional[float]
#     H2O_stdev: Optional[float]
#     ROS_stdev: Optional[float]
#     fit_model: Optional[str] = None
#     rate_type: Optional[str] = None



from dataclasses import dataclass
from typing import Optional







@dataclass
class ProductsAnalysisExperiment:
    title: str
    fit_model: str
    rate_type: str

    H2O_rate: Optional[float] = None
    ROS_rate: Optional[float] = None
    H2O_std: Optional[float] = None
    ROS_std: Optional[float] = None

    rate: Optional[float] = None
    rate_std: Optional[float] = None
    concentration: Optional[float] = None
    apparent_catalytic_rate: Optional[float] = None
    apparent_catalytic_rate_std: Optional[float] = None
    pH: Optional[float] = None

    custom_title: Optional[str] = None





from dataclasses import dataclass

@dataclass
class ORRExperiment:
    title: str
    rate: float
    stdev: float = None
    fit_model: str = None
    rate_type: str = None







def calculate_rates(noncat_exp, cat_exp, rate_column="k1_minute_normalized"):
    """
    Given a pair of ORRExperiment objects (noncat and cat), calculate H2O and ROS rates and their stdevs.
    """
    std_column = rate_column + "_std"

    k_noncat = abs(noncat_exp.rate if rate_column in noncat_exp.__dict__ else np.nan)
    k_cat = abs(cat_exp.rate if rate_column in cat_exp.__dict__ else np.nan)
    std_noncat = getattr(noncat_exp, 'stdev', np.nan)
    std_cat = getattr(cat_exp, 'stdev', np.nan)

    if pd.isna(k_noncat) or pd.isna(k_cat):
        return None

    H2O = k_noncat + k_cat
    ROS = k_noncat - k_cat

    if not pd.isna(std_noncat) and not pd.isna(std_cat):
        H2O_stdev = np.std([std_noncat, std_cat], ddof=1)
    else:
        H2O_stdev = 0.0

    ROS_stdev = 0.5 * H2O_stdev  # placeholder

    return {
        "title": noncat_exp.title.replace(" averaged", ""),
        "H2O_rate": H2O,
        "ROS_rate": ROS,
        "H2O_stdev": H2O_stdev,
        "ROS_stdev": ROS_stdev,
        "fit_model": noncat_exp.fit_model,
        "rate_type": noncat_exp.rate_type
    }



def pairwise_setter(df, pairs, rate_column="k1_minute_normalized"):
    """
    Apply calculate_rates to all CAT/non-CAT pairs using the specified rate column.
    """
    results = []
    for i1, i2 in pairs:
        result = calculate_rates(df.iloc[i1], df.iloc[i2], rate_column=rate_column)
        if result:
            results.append(result)
    return results




def print_products_analysis_experiments(experiments):
    print("\n📊 Final Product Analysis Results:")
    for exp in experiments:
        print(f"- {exp.title:30s} | H₂O: {exp.H2O_rate:.2f}, ROS: {exp.ROS_rate:.2f}")
