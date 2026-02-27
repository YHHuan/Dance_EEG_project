import pandas as pd
import os

# --- Configuration ---
# File containing electrode to brain region mapping
# NOTE: The filename matches the typo in your screenshot.
lookup_file = 'brain_to_electrode.xlsx'

# List of data files to process
data_files = [
    'Significant_Channel_Pairs_photo_negative.xlsx',
    'Significant_Channel_Pairs_photo_positive.xlsx',
    'Significant_Channel_Pairs_video_positive.xlsx',
    'Significant_Channel_Pairs_video_negative.xlsx'
]

# Name for the output Excel file
output_file = 'Region_Connectivity_Counts.xlsx'

# Define the exact order and names for rows and columns in the output matrices
region_labels = [
    'L Frontal', 'L Parietal', 'L Temporal', 'L Occipital',
    'M Occipital', 'M Temporal', 'M Parietal', 'M Frontal',
    'R Occipital', 'R Temporal', 'R Parietal', 'R Frontal'
]

# --- Main Script ---

def create_connectivity_matrices():
    """
    Main function to read electrode data, process channel pairs,
    and generate symmetric connectivity matrices.
    """
    # 1. Prepare the electrode-to-region lookup map
    try:
        df_lookup = pd.read_excel(lookup_file)
        # Create the combined region label (e.g., "L" + " " + "Frontal")
        df_lookup['Region'] = df_lookup['Hemisphere'] + ' ' + df_lookup['Lobe']
        # Handle case-insensitivity by converting electrode labels to uppercase
        df_lookup['Labels_upper'] = df_lookup['Labels'].str.upper()
        # Create the dictionary for fast lookups: {'FP1': 'L Frontal', ...}
        electrode_map = pd.Series(df_lookup['Region'].values, index=df_lookup['Labels_upper']).to_dict()
        print("✅ Successfully created electrode-to-region map.")
    except FileNotFoundError:
        print(f"❌ Error: Lookup file '{lookup_file}' not found. Please make sure it's in the same directory as the script.")
        return
    except Exception as e:
        print(f"❌ An error occurred while reading the lookup file: {e}")
        return

    # 2. Process each data file and write to a single output Excel file
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        print(f"\nProcessing data files and writing to '{output_file}'...")

        for file_path in data_files:
            if not os.path.exists(file_path):
                print(f"⚠️ Warning: Data file '{file_path}' not found. Skipping.")
                continue

            print(f"  - Processing '{file_path}'...")
            try:
                df_data = pd.read_excel(file_path)
            except Exception as e:
                print(f"    Could not read {file_path}. Error: {e}. Skipping.")
                continue

            # Initialize an empty matrix with your specified labels and order
            matrix = pd.DataFrame(0, index=region_labels, columns=region_labels)

            # Iterate through each channel pair and update the matrix
            for index, row in df_data.iterrows():
                # Convert channel names to uppercase for case-insensitive matching
                ch1 = str(row['Channel_1']).upper()
                ch2 = str(row['Channel_2']).upper()

                # Find the corresponding regions from our map
                region1 = electrode_map.get(ch1)
                region2 = electrode_map.get(ch2)

                # If both channels are successfully mapped to regions, increment the count
                if region1 and region2 and region1 in region_labels and region2 in region_labels:
                    matrix.loc[region1, region2] += 1
                else:
                    if not region1:
                        print(f"    - Warning: Electrode '{row['Channel_1']}' not found in the lookup table.")
                    if not region2:
                        print(f"    - Warning: Electrode '{row['Channel_2']}' not found in the lookup table.")

            # Create the symmetric matrix by adding the matrix with its transpose.
            # This ensures the count for (A, B) is the same as (B, A).
            symmetric_matrix = matrix + matrix.T

            # Create a clean sheet name from the file name
            # e.g., 'Significant_Channel_Pairs_photo_negative.xlsx' -> 'photo_negative'
            sheet_name = file_path.replace('Significant_Channel_Pairs_', '').replace('.xlsx', '')

            # Write the resulting symmetric matrix to a new sheet
            symmetric_matrix.to_excel(writer, sheet_name=sheet_name)
            print(f"    ✅ Successfully created sheet: '{sheet_name}'")

    print("\n🎉 Processing complete! The output file has been saved.")

# Run the main function
if __name__ == "__main__":
    create_connectivity_matrices()