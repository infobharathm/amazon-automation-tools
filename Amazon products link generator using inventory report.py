import pandas as pd
import os

# Set your input folder path
folder_path = r"B:\amazon link generator"

# List all .txt files in the folder
txt_files = [file for file in os.listdir(folder_path) if file.endswith(".txt")]

# Initialize empty list to store all data
all_data = []

# Process each .txt file
for file in txt_files:
    file_path = os.path.join(folder_path, file)
    try:
        # Read tab-separated file
        df = pd.read_csv(file_path, delimiter="\t", low_memory=False)

        # Check if required columns exist
        if "item-name" in df.columns and "asin1" in df.columns:
            sub_df = df[["item-name", "asin1"]].copy()
            all_data.append(sub_df)
        else:
            print(f"❌ Skipped {file} - Missing 'item-name' or 'asin1'")
    except Exception as e:
        print(f"❌ Error processing {file}: {e}")

# Combine all dataframes into one
if all_data:
    result_df = pd.concat(all_data, ignore_index=True)

    output_path = os.path.join(folder_path, "Amazon_Product_Links.xlsx")

    # Write using xlsxwriter to create clickable hyperlinks
    with pd.ExcelWriter(output_path, engine='xlsxwriter') as writer:
        result_df.to_excel(writer, sheet_name='Sheet1', index=False, startcol=0)

        workbook = writer.book
        worksheet = writer.sheets['Sheet1']

        # Add header for the new column
        worksheet.write(0, 2, "Amazon Product Link")

        # Loop through and write hyperlinks
        for row_num, asin in enumerate(result_df['asin1'], start=1):
            link = f"https://www.amazon.in/dp/{asin}"
            worksheet.write_url(row_num, 2, link, string=link)

    print(f"✅ Successfully saved with clickable links: {output_path}")
else:
    print("⚠️ No valid .txt files found or processed.")
