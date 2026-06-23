# batch_analysis/4_report_compiler.py

import os
import base64
import pandas as pd
import argparse
import webbrowser
import pdfkit
from pathlib import Path


def encode_image_to_base64(image_path):
    with open(image_path, 'rb') as img_file:
        return base64.b64encode(img_file.read()).decode('utf-8')





def generate_html_summary_with_ros_and_orr_embedded(
    output_dir,
    title="ORR Analysis Summary",
    html_filename="workup_summary_embedded.html",
):
    """
    Generates a standalone HTML file in `output_dir` embedding:
    - Summary plots (ROS, ORR comparison, all experiments)
    - Additional analysis plots
    - enzyme_concentrations.csv table from parent dir
    - All *_annotated.png trace views
    """
    html_path = os.path.join(output_dir, html_filename)

    # List of key labeled images to include
    labeled_images = [


        (
            "products_analysis_linear.png", 
            "Products Analysis (Linear)", 
            "max-width: 400px;"
        ),
        (
            "products_analysis_k1.png", 
            "Products Analysis (k<sub>1</sub>)", 
            "max-width: 400px;"
        ),
        (
            "products_analysis_k2.png", 
            "Products Analysis (k<sub>2</sub>)", 
            "max-width: 400px;"
        ),
        (
            "linear_k_grouped_plot.png", 
            "Grouped Linear k Plot", 
            "max-width: 400px;"
        ),
        (
            "k1_minute_normalized_grouped_plot.png", 
            "Grouped k<sub>1</sub> Rate Plot", 
            "max-width: 400px;"
        ),
        (
            "k2_minute_normalized_grouped_plot.png", 
            "Grouped k<sub>2</sub> Rate Plot", 
            "max-width: 400px;"
        ),

    ]









    images = []
    for filename, label, style in labeled_images:
        path = os.path.join(output_dir, filename)
        if os.path.exists(path):
            images.append((label, path, style))

    # Annotated trace views
    annotated_images = sorted([
        f for f in os.listdir(output_dir) if f.endswith('_annotated.png')
    ])
    for filename in annotated_images:
        full_path = os.path.join(output_dir, filename)
        images.append((filename, full_path, "max-width: 800px;"))

    # Enzyme concentration table from parent directory
    parent_dir = os.path.abspath(os.path.join(output_dir, ".."))
    enzyme_csv_path = os.path.join(parent_dir, "enzyme_concentrations.csv")
    enzyme_table_html = ""
    if os.path.exists(enzyme_csv_path):
        try:
            df_enzyme = pd.read_csv(enzyme_csv_path)
            enzyme_table_html = df_enzyme.to_html(index=False, border=1)
        except Exception as e:
            enzyme_table_html = f"<p>⚠️ Failed to load enzyme concentrations table: {e}</p>"

    # Write HTML
    with open(html_path, 'w') as f:
        f.write(f"<html><head><title>{title}</title></head><body>\n")
        f.write(f"<h1>{title}</h1>\n")
        for label, path, style in images:
            encoded_img = encode_image_to_base64(path)
            f.write(f"<h3>{label}</h3>\n")
            f.write(f'<img src="data:image/png;base64,{encoded_img}" style="{style}"><br><br>\n')

        if enzyme_table_html:
            f.write("<h2>Enzyme Concentrations Table</h2>\n")
            f.write(enzyme_table_html)

        f.write("</body></html>\n")

    print(f"✅ Standalone embedded HTML summary created at: {html_path}")
    return html_path


def convert_html_to_pdf(html_path, pdf_output_path=None, wkhtmltopdf_path="/usr/local/bin/wkhtmltopdf"):
    """
    Converts an HTML file to PDF using pdfkit and wkhtmltopdf.
    """
    if pdf_output_path is None:
        pdf_output_path = os.path.splitext(html_path)[0] + ".pdf"

    try:
        config = pdfkit.configuration(wkhtmltopdf=wkhtmltopdf_path)
        pdfkit.from_file(html_path, pdf_output_path, configuration=config)
        print(f"✅ PDF created at: {pdf_output_path}")
        return pdf_output_path
    except Exception as e:
        print(f"❌ Failed to generate PDF: {e}")
        print("⚠️  Make sure wkhtmltopdf is installed and accessible.")
        return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compile standalone HTML and PDF reports from ORR analysis results.")
    parser.add_argument(
        "--input_dir",
        type=str,
        required=True,
        help="Path to the parent directory containing output_files/"
    )
    parser.add_argument(
        "--open", action="store_true", help="Automatically open the generated HTML and PDF files"
    )

    args = parser.parse_args()
    base_dir = Path(args.input_dir).resolve()
    output_dir = base_dir / "output_files"

    if not output_dir.exists():
        print(f"[ERROR] output_files directory not found in: {base_dir}")
    else:
        html_path = generate_html_summary_with_ros_and_orr_embedded(output_dir=output_dir)
        # pdf_path = convert_html_to_pdf(html_path)  # optional

        if args.open:
            webbrowser.open(f"file://{html_path}")
            # if pdf_path:
            #     webbrowser.open(f"file://{pdf_path}")
