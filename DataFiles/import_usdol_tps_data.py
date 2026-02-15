import os
import re
import pandas as pd
from bs4 import BeautifulSoup
import os

def parse_html_file(filepath):
    with open(filepath, "r", encoding="windows-1252") as file:
        soup = BeautifulSoup(file, "html.parser")

    # Extract metadata
    header_table = soup.find_all("table")[0]
    header_cells = header_table.find_all("i")
    state = header_cells[0].text.split(":")[1].strip()
    year = header_cells[1].text.split(":")[1].strip()
    quarter = header_cells[3].text.split(":")[1].strip()

    # Locate data table
    data_table = soup.find_all("table")[1]
    data_rows = data_table.find_all("tr")[3:]

    records = []
    for row in data_rows:
        cols = row.find_all("td")
        if len(cols) < 3:
            continue
        measure = re.sub(r'\s+', ' ', cols[0].text.strip().replace("\xa0", " "))
        state_avg = cols[1].text.strip().replace("\xa0", "")
        natl_avg = cols[2].text.strip().replace("\xa0", "")
        if measure and (state_avg or natl_avg):
            records.append({
                "State": state,
                "Year": year,
                "Quarter": f"Q{quarter}",
                "Measure": measure,
                "State Avg": state_avg,
                "National Avg": natl_avg
            })

    return pd.DataFrame(records)

def build_master_csv(output_path="master_ui_tax_metrics.csv"):
    all_data = []

    for file in os.listdir():
        if file.endswith(".html"):
            print(f"Processing: {file}")
            try:
                df = parse_html_file(file)
                all_data.append(df)
            except Exception as e:
                print(f"Failed to parse {file}: {e}")

    if all_data:
        master_df = pd.concat(all_data, ignore_index=True)
        master_df.to_csv(output_path, index=False)
        print(f"\n[SUCCESS] Master CSV saved as: {output_path}")
    else:
        print("[WARNING] No valid HTML files found.")

if __name__ == "__main__":
    print("Current working directory:", os.getcwd())
    build_master_csv()
