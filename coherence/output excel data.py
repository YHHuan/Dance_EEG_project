import pandas as pd

# Define file paths and channel names
file_paths = {
    "EC": r"C:\Users\micha\Downloads\research\dance\coherence\Coh_ttest_results_EC.xlsx",
    "Photo": r"C:\Users\micha\Downloads\research\dance\coherence\Coh_ttest_results_Photo.xlsx",
    "Video": r"C:\Users\micha\Downloads\research\dance\coherence\Coh_ttest_results_Video.xlsx"
}
channel_names = [
    'FP1', 'Fz', 'F3', 'F7', 'FT9', 'FC5', 'FC1', 'C3', 'T7', 'TP9', 'CP5', 'CP1',
    'Pz', 'P3', 'P7', 'O1', 'Oz', 'O2', 'P4', 'P8', 'TP10', 'CP6', 'CP2', 'Cz',
    'C4', 'T8', 'FT10', 'FC6', 'FC2', 'F4', 'F8', 'FP2'
]

# Set the significance threshold for p-values
p_value_threshold = 0.01

# Load the files and prepare dataframes for each condition
data_frames = {condition: pd.read_excel(file_path, sheet_name=None) for condition, file_path in file_paths.items()}

# Prepare a list to collect significant results across all files
significant_results = []

# Process each file and band
for condition, sheets in data_frames.items():
    for band in ["delta", "theta", "alpha", "beta", "gamma"]:
        # Load z and p values for each band
        z_values = sheets[f"{band}_zstats"]
        p_values = sheets[f"{band}_pvals"]
        
        # Check each p_value and z_value pair in the matrix
        for i in range(len(channel_names)):
            for j in range(i+1, len(channel_names)):  # Only check upper triangle due to symmetry
                p_value = p_values.iloc[i, j]
                z_value = z_values.iloc[i, j]
                
                if p_value < p_value_threshold:
                    significant_results.append({
                        "Condition": condition,
                        "Band": band,
                        "p_value": p_value,
                        "W_value": z_value,
                        "Channel_1": channel_names[i],
                        "Channel_2": channel_names[j]
                    })

# Convert significant results to DataFrame
significant_df = pd.DataFrame(significant_results)

# Save to Excel
output_path = r"C:\Users\micha\Downloads\research\dance\coherence\Significant_Channel_Pairs.xlsx"
significant_df.to_excel(output_path, index=False)

print(f"Significant channel pairs saved to {output_path}")
