
# OxyTherm_Tools

**OxyTherm_Tools** is a modular Python pipeline for analyzing oxygen consumption kinetics from Oxygraph-style CSV experiments. It provides tools for batch processing, catalytic window fitting, kinetic modeling (linear and catalytic-transition models), normalization by enzyme concentration across experiments, group averaging, data visualization, and HTML report generation.


---

## Project Structure

```

OxyTherm_Tools/
├── batch_analysis/           # Step-wise CLI scripts: fitting, averaging, visualization, reporting
├── core/                     # Core utilities: file loading, fitting logic, plotting, result writing
├── catalyst_simulator/       # Animated theoretical simulations of oxygen kinetics
├── literature_data/          # CLI tools for curated literature-derived rate reconstruction and plotting
├── data/                     # User-supplied experimental folders (e.g., data/20240601/)
└── output_files/             # Auto-generated plots, CSVs, and reports (per batch run)

````




---






## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/your-username/OxyTherm_Tools.git
   cd OxyTherm_Tools
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. (Optional) For PDF report generation:

   - macOS: `brew install --cask wkhtmltopdf`
   - Ubuntu: `sudo apt install wkhtmltopdf`



---

## Workflow

### 1. Prepare Your Input Folder

Each experiment batch should reside in a folder such as:

```
data/20240601/
```

This folder should contain:

- Raw `.csv` traces (from Oxygraph)
- `fit_intervals.csv` (automatically generated if missing)
- `enzyme_concentrations.csv` (optional; defaults to 20 µM if missing)


### 2. Fit Raw Experimental Data

```bash
python batch_analysis/1_fitting_raw_data.py --input_dir data/20240601/
```


python batch_analysis/1_fitting_raw_data.py --input_dir "data/BG_for_APL/20250705/"


other flags:

no_plot optional!! like --no_plot












### 3. Normalize, Average, and Plot Results, products-analysis, ORR stacked plot


```bash
python batch_analysis/2_results_analysis.py --input_dir data/20240601/
```






### 4. Analyze Catalase vs Non-Catalase Product Profiles

```bash
python batch_analysis/3_products_analysis.py --input_dir data/20240601/
```





### 5. Compile Embedded HTML Summary Report

```bash
python batch_analysis/4_report_compiler.py --input_dir data/20240601/ --open
```

















---


### 6: SIMULATOR:

- The two-linear-k model simulation:

python catalyst_simulator/run_simulation.py

python catalyst_simulator/animated_2linear.py --gif


- first-order decay sim:
    - note: if not passing --gif, just shows animation.

python catalyst_simulator/animated_first_order.py --gif















---

## Output Files

All results are saved in:

```
data/YYYYMMDD/output_files/
```

Typical contents include:

- `results.csv` – Per-experiment raw fits
- `results_with_averages.csv` – Normalized and averaged rates
- `omit_list.csv` – Manually editable list of rows to exclude from averaging
- `*_O2trace_annotated.png` – Annotated trace plots
- `*_grouped_plot.png` – Grouped rate comparisons
- `products_analysis_*.png` – Catalase vs non-Catalase bar plots
- `workup_summary_embedded.html` – Standalone HTML report









---

## Supported Fitting Models

| Model         | CLI Argument    | Description                                |
| ------------- | --------------- | ------------------------------------------ |
| `linear_k1`   | default         | Linear fit over catalytic region           |
| `fit_k1_kmod` | `--fit_k1_kmod` | Two-slope transition model (fit k₁ and kmod) |
| `SVD`         | `--SVD`         | SVD-based slope estimation (background only) |








---

## Animated Kinetics Simulations

For visualizing model behavior:

```bash
cd catalyst_simulator/
python animated_simulator3.py           # Two-rate catalytic transition simulation
python animated_first_order_decay.py    # First-order oxygen decay simulation
```

Add the `--gif` flag to export an animated .gif instead of using the interactive display.

---







## Notes

- If `fit_intervals.csv` is missing, it is auto-generated with:
  - `Start1 = 0.0`, `End1 = 45.0`, `Start2 = 60.0`
- If `enzyme_concentrations.csv` is missing, all entries are assumed to be 20.0 µM
- Replicates are averaged using normalization of titles (e.g. `_Num1`, `_2`, etc.)
- Catalase pairing is inferred using heuristic matching of `'Catalase'` in the experiment title







---

## Requirements

- Python 3.8+
- `pandas`
- `numpy`
- `matplotlib`
- `fuzzywuzzy`
- `pdfkit` (optional for PDF output)

---
 

























