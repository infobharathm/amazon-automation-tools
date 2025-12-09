# File: amazon_variation_builder.py

import pandas as pd
import re
from collections import defaultdict
import os
import glob

def extract_base_sku(sku: str) -> str:
    sku = str(sku) if not isinstance(sku, str) else sku
    parts = sku.split('_')
    if len(parts) >= 3:
        return '_'.join(parts[:-2])
    elif len(parts) == 2:
        return parts[0]
    return sku

def detect_variation_theme(skus: list[str]) -> str:
    themes = set()
    for sku in skus:
        sku = str(sku) if not isinstance(sku, str) else sku
        parts = sku.split('_')
        if len(parts) >= 3:
            themes.add("size_color")
        elif len(parts) == 2:
            if re.search(r"(s|m|l|xl|xxl|\d{1,2}-\d{1,2}_?yr)", parts[1].lower()):
                themes.add("size")
            else:
                themes.add("color")
    return themes.pop().capitalize().replace("_", "_") if len(themes) == 1 else "Size_Color"

def clean_title(title: str) -> str:
    return re.sub(r'\s*\(.*?\)|-PID\\d+|_\d{1,2}-\d{1,2}_?Yr', '', str(title)).strip()

def make_unique_columns(columns):
    seen = {}
    result = []
    for col in columns:
        if col not in seen:
            seen[col] = 0
            result.append(col)
        else:
            seen[col] += 1
            result.append(f"{col}__{seen[col]}")
    return result

def generate_variation_parents(df: pd.DataFrame) -> pd.DataFrame:
    grouped = defaultdict(list)
    for _, row in df.iterrows():
        sku = row["item_sku"]
        base = extract_base_sku(sku)
        grouped[base].append(row)

    output_rows = []
    for base_sku, children in grouped.items():
        if len(children) == 1:
            row = pd.Series({col: "" for col in df.columns})
            row.update(children[0])
            row["update_delete"] = "PartialUpdate"
            output_rows.append(row)
            continue

        first = children[0]
        variation_theme = detect_variation_theme([c["item_sku"] for c in children])

        parent = pd.Series({col: "" for col in df.columns})
        parent["item_sku"] = base_sku
        parent["parent_sku"] = ""
        parent["part_number"] = base_sku
        parent["parent_child"] = "parent"
        parent["relationship_type"] = ""
        parent["variation_theme"] = variation_theme
        parent["brand_name"] = first.get("brand_name", "")
        parent["update_delete"] = "Update"
        parent["manufacturer"] = first.get("manufacturer", "")
        parent["recommended_browse_nodes"] = first.get("recommended_browse_nodes", "")
        parent["item_name"] = clean_title(first.get("item_name", ""))
        parent["feed_product_type"] = first.get("feed_product_type", "")

        output_rows.append(parent)

        for child in children:
            if child["item_sku"] == base_sku:
                continue
            row = pd.Series({col: "" for col in df.columns})
            row.update(child)
            row["parent_sku"] = base_sku
            row["parent_child"] = "child"
            row["relationship_type"] = "variation"
            row["variation_theme"] = variation_theme
            row["update_delete"] = "PartialUpdate"
            output_rows.append(row)

    return pd.DataFrame(output_rows)

def main():
    input_folder = r"B:\\Amazon Listing Excel Files\\program input file"
    files = glob.glob(os.path.join(input_folder, "*.xlsm")) + glob.glob(os.path.join(input_folder, "*.xlsx"))

    if not files:
        print("❌ No .xlsm or .xlsx files found in the input folder.")
        return

    for input_path in files:
        print(f"🔄 Processing: {input_path}")
        df_raw = pd.read_excel(input_path, sheet_name="Template")
        df_raw.columns = make_unique_columns(df_raw.iloc[1].tolist())
        df_clean = df_raw.iloc[2:].reset_index(drop=True)
        df_final = generate_variation_parents(df_clean)

        output_path = input_path.replace("program input file", "program input file\\output")
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        filename = os.path.splitext(os.path.basename(input_path))[0] + "_with_variations.xlsx"
        full_output_path = os.path.join(os.path.dirname(output_path), filename)
        df_final.to_excel(full_output_path, index=False)
        print(f"✅ Saved: {full_output_path}")

if __name__ == "__main__":
    main()
