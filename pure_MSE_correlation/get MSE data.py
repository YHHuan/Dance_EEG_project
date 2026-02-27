import pandas as pd
import os

# Set the p-value threshold
p_threshold = 0.1

# List of channel names (32 channels)
channel_names = [
    'Fp1', 'Fz', 'F3', 'F7', 'FT9', 'FC5', 'FC1', 'C3', 'T7', 'TP9', 'CP5', 'CP1',
    'Pz', 'P3', 'P7', 'O1', 'Oz', 'O2', 'P4', 'P8', 'TP10', 'CP6', 'CP2', 'Cz',
    'C4', 'T8', 'FT10', 'FC6', 'FC2', 'F4', 'F8', 'FP2'
]

# Function to read all sheets from an Excel file
def read_all_sheets(file_path):
    excel_data = pd.ExcelFile(file_path)
    return {sheet_name: excel_data.parse(sheet_name) for sheet_name in excel_data.sheet_names}

# Function to filter significant results
def filter_significant_results(data, condition_name):
    p_vals = data['p_vals'].set_index('Unnamed: 0')
    z_vals = data['W_vals_with_direction'].set_index('Unnamed: 0')

    results = []
    # Iterate over the 32 channels (rows) and 100 scales (columns)
    for channel_idx, channel_name in enumerate(channel_names):
        if channel_idx in p_vals.index:  # Ensure channel exists in index
            print(f"Processing Channel: {channel_name} (Index {channel_idx})")  # Debugging

            for mse_scale in p_vals.columns:  # Iterate over scales (columns)
                p_val = p_vals.at[channel_idx, mse_scale]
                if p_val <= p_threshold:
                    z_val = z_vals.at[channel_idx, mse_scale]
                    results.append({
                        'Condition': condition_name,
                        'Channel': channel_name,
                        'MSE Scale': mse_scale,
                        'p_value': p_val,
                        'signed_W_value': z_val
                    })
                    print(f"Significant result - {channel_name}, Scale: {mse_scale}, p: {p_val}, z: {z_val}")
    return pd.DataFrame(results)

# Paths to input files
base_path = "C:/Users/micha/Downloads/my_research/dance/pure_MSE_correlation/"
photo_file = os.path.join(base_path, "Photo_results_with_direction.xlsx")
video_file = os.path.join(base_path, "Video_results_with_direction.xlsx")
ec_file = os.path.join(base_path, "EC_results_with_direction.xlsx")

# Read the data
photo_data = read_all_sheets(photo_file)
video_data = read_all_sheets(video_file)
ec_data = read_all_sheets(ec_file)

# Filter the results
photo_results = filter_significant_results(photo_data, 'Photo')
video_results = filter_significant_results(video_data, 'Video')
ec_results = filter_significant_results(ec_data, 'EC')

# Combine all the results
combined_results = pd.concat([photo_results, video_results, ec_results], ignore_index=True)

# Save the output
output_path = os.path.join(base_path, "combined_significant_results.xlsx")
os.makedirs(os.path.dirname(output_path), exist_ok=True)
combined_results.to_excel(output_path, index=False)

print("Combined significant results saved at:", output_path)

# Display the first few rows to verify output
print(combined_results.head())
