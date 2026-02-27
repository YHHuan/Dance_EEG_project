import os
import numpy as np
import scipy.io
import pandas as pd

# Define the channel list (all lowercase for uniformity)
channels = ['fp1', 'fz', 'f3', 'f7', 'ft9', 'fc5', 'fc1', 'c3', 't7', 'tp9', 
            'cp5', 'cp1', 'pz', 'p3', 'p7', 'o1', 'oz', 'o2', 'p4', 'p8', 
            'tp10', 'cp6', 'cp2', 'cz', 'c4', 't8', 'ft10', 'fc6', 'fc2', 'f4', 
            'f8', 'fp2']
chan2idx = {ch.lower(): idx for idx, ch in enumerate(channels)}

def convert_to_float_matrix(mat):
    """
    Converts a 32x32 matrix (with possibly nested one-element arrays)
    into a numeric (float) NumPy array.
    """
    numeric_mat = np.empty(mat.shape, dtype=float)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            val = mat[i, j]
            if isinstance(val, np.ndarray):
                # If val is an array with one element, extract that element.
                if val.size == 1:
                    numeric_mat[i, j] = float(val.flat[0])
                else:
                    # Otherwise, take the first element (adjust if needed).
                    numeric_mat[i, j] = float(val.flat[0])
            else:
                numeric_mat[i, j] = float(val)
    return numeric_mat

def load_mat_data(filepath):
    data = scipy.io.loadmat(filepath)
    keys = [k for k in data.keys() if not k.startswith('__')]
    return {k: data[k] for k in keys}

def extract_valid_matrices(mat_array):
    """
    Extracts valid 32x32 matrices from the MATLAB cell array.
    For each cell (expected to be an array of shape (1, 5)):
      - For each frequency band, converts the matrix using convert_to_float_matrix,
        checks if it's not all zeros, and collects it.
    """
    valid_mats = []
    for cell in mat_array.flat:
        if isinstance(cell, np.ndarray) and cell.shape == (1, 5):
            mats = []
            for band_idx in range(cell.shape[1]):
                mat = cell[0, band_idx]
                if isinstance(mat, np.ndarray) and mat.shape == (32, 32):
                    try:
                        numeric_mat = convert_to_float_matrix(mat)
                        if not np.allclose(numeric_mat, 0):
                            mats.append(mat)
                        else:
                            mats.append(None)
                    except Exception as e:
                        print("Conversion error:", e)
                        mats.append(None)
                else:
                    mats.append(None)
            valid_mats.append(mats)
    return valid_mats

def compute_median_matrix(matrices):
    """
    Given a list of 2D matrices (each expected to be 32x32),
    convert each to a float array and compute the element-wise median,
    as well as the 25th (Q1) and 75th (Q3) percentiles.
    Returns a tuple (median, q1, q3) or None if no valid data.
    """
    valid = []
    for m in matrices:
        if m is not None:
            try:
                valid.append(convert_to_float_matrix(m))
            except Exception as e:
                print("Error in compute_median_matrix conversion:", e)
    if len(valid) == 0:
        return None
    stack = np.stack(valid, axis=0)
    median_mat = np.median(stack, axis=0)
    q1_mat = np.percentile(stack, 25, axis=0)
    q3_mat = np.percentile(stack, 75, axis=0)
    return (median_mat, q1_mat, q3_mat)

def compute_medians_for_condition(mat_data, var_name):
    """
    For a given mat_data dictionary and variable name (e.g., 'Cxy_pre_all'),
    compute the median, Q1, and Q3 matrices for each frequency band across valid entries.
    Returns a list (one per band) of tuples (median, q1, q3).
    """
    cell_array = mat_data[var_name]
    valid_entries = extract_valid_matrices(cell_array)
    print(f"Found {len(valid_entries)} valid entries for variable '{var_name}'")
    medians = []
    for band_idx in range(5):
        band_mats = [entry[band_idx] for entry in valid_entries if entry[band_idx] is not None]
        print(f"Band {band_idx}: found {len(band_mats)} valid matrices")
        median_tuple = compute_median_matrix(band_mats)
        if median_tuple is None:
            print(f"No valid median computed for band index {band_idx} in {var_name}")
        else:
            print(f"Median tuple for band index {band_idx} in {var_name} computed with median shape {median_tuple[0].shape}")
        medians.append(median_tuple)
    return medians

def compute_medians_for_pre_file(mat_data, col_idx, var_name):
    """
    For the file FFT_Coh_result_pre.mat (shape (15,2)), compute the median, Q1, and Q3 matrices
    for the given column index.
    """
    cell_array = mat_data[var_name]
    valid_entries = []
    for row in range(cell_array.shape[0]):
        cell = cell_array[row, col_idx]
        if isinstance(cell, np.ndarray) and cell.shape == (1, 5):
            mats = []
            for band_idx in range(5):
                mat = cell[0, band_idx]
                if isinstance(mat, np.ndarray) and mat.shape == (32,32):
                    try:
                        numeric_mat = convert_to_float_matrix(mat)
                        if not np.allclose(numeric_mat, 0):
                            mats.append(mat)
                        else:
                            mats.append(None)
                    except Exception:
                        mats.append(None)
                else:
                    mats.append(None)
            valid_entries.append(mats)
    print(f"Found {len(valid_entries)} valid entries for variable '{var_name}' in column {col_idx}")
    medians = []
    for band_idx in range(5):
        band_mats = [entry[band_idx] for entry in valid_entries if entry[band_idx] is not None]
        print(f"(Column {col_idx}) Band {band_idx}: found {len(band_mats)} valid matrices")
        median_tuple = compute_median_matrix(band_mats)
        if median_tuple is None:
            print(f"(Column {col_idx}) No valid median computed for band index {band_idx} in {var_name}")
        else:
            print(f"(Column {col_idx}) Median tuple for band index {band_idx} in {var_name} computed with median shape {median_tuple[0].shape}")
        medians.append(median_tuple)
    return medians

# File paths (adjust if needed)
mat_file_ec = r'C:\Users\micha\Downloads\research\dance\coherence\FFT_Coh_result_EC.mat'
mat_file_pre = r'C:\Users\micha\Downloads\research\dance\coherence\FFT_Coh_result_pre.mat'
excel_file = r'C:\Users\micha\Downloads\research\dance\coherence\Tables_MSE, Coherence, Correlation stats_20250404.xlsx'
output_excel_file = r'C:\Users\micha\Downloads\research\dance\coherence\Tables_MSE, Coherence, Correlation stats_20250404_filled.xlsx'

# Load .mat files
data_ec = load_mat_data(mat_file_ec)
data_pre = load_mat_data(mat_file_pre)

# Compute medians for EC (Resting state)
medians_ec_pre = compute_medians_for_condition(data_ec, 'Cxy_pre_all')
medians_ec_post = compute_medians_for_condition(data_ec, 'Cxy_post_all')

# Compute medians for Photo/Video (assuming column 0: Photo, column 1: Video)
medians_pre_pre = compute_medians_for_pre_file(data_pre, 0, 'Cxy_pre_all')
medians_pre_post = compute_medians_for_pre_file(data_pre, 1, 'Cxy_pre_all')
medians_post_pre = compute_medians_for_pre_file(data_pre, 0, 'Cxy_post_all')
medians_post_post = compute_medians_for_pre_file(data_pre, 1, 'Cxy_post_all')

# Read the Excel file
df = pd.read_excel(excel_file, sheet_name='Coherence')

def get_median_value(median_tuple, elec1, elec2):
    """
    Given a tuple (median, q1, q3) of 32x32 matrices and two electrode names,
    return a formatted string "median [q1-q3]" with three digits after the decimal.
    """
    if median_tuple is None:
        return np.nan
    median_matrix, q1_matrix, q3_matrix = median_tuple
    idx1 = chan2idx.get(elec1.lower())
    idx2 = chan2idx.get(elec2.lower())
    if idx1 is None or idx2 is None:
        return np.nan
    median_val = median_matrix[idx1, idx2]
    q1_val = q1_matrix[idx1, idx2]
    q3_val = q3_matrix[idx1, idx2]
    return f"{median_val:.3f} [{q1_val:.3f}-{q3_val:.3f}]"

# Prepare to update Excel data.
current_condition = None
pre_median_vals = []
post_median_vals = []

# Define frequency band order (assumed order: Delta, Theta, Alpha, Beta, Gamma)
band_order = ['delta', 'theta', 'alpha', 'beta', 'gamma']

for idx, row in df.iterrows():
    # Identify condition header rows (where electrode fields are empty)
    if pd.isna(row['Unnamed: 2']) and pd.isna(row['Unnamed: 3']) and isinstance(row['Coherence'], str):
        cond = row['Coherence'].strip().lower()
        if 'photo' in cond:
            current_condition = 'photo'
        elif 'video' in cond:
            current_condition = 'video'
        elif 'rest' in cond or 'ec' in cond:
            current_condition = 'ec'
        else:
            current_condition = None
        pre_median_vals.append(row['Unnamed: 4'])
        post_median_vals.append(row['Unnamed: 5'])
        print(f"Row {idx}: Set current condition to {current_condition}")
    else:
        freq_band = str(row['Coherence']).strip().lower()
        elec1 = str(row['Unnamed: 2']).strip()
        elec2 = str(row['Unnamed: 3']).strip()
        
        if freq_band in band_order:
            band_idx = band_order.index(freq_band)
        else:
            band_idx = None
        
        pre_val = np.nan
        post_val = np.nan
        
        if band_idx is not None and current_condition is not None:
            if current_condition == 'photo':
                median_pre = medians_pre_pre[band_idx]
                median_post = medians_post_pre[band_idx]
            elif current_condition == 'video':
                median_pre = medians_pre_post[band_idx]
                median_post = medians_post_post[band_idx]
            elif current_condition == 'ec':
                median_pre = medians_ec_pre[band_idx]
                median_post = medians_ec_post[band_idx]
            else:
                median_pre = None
                median_post = None

            pre_val = get_median_value(median_pre, elec1, elec2) if median_pre is not None else np.nan
            post_val = get_median_value(median_post, elec1, elec2) if median_post is not None else np.nan
            print(f"Row {idx}: {freq_band} {elec1}-{elec2} -> Pre: {pre_val}, Post: {post_val}")
        
        pre_median_vals.append(pre_val)
        post_median_vals.append(post_val)

df['Unnamed: 4'] = pre_median_vals
df['Unnamed: 5'] = post_median_vals

with pd.ExcelWriter(output_excel_file, engine='openpyxl') as writer:
    df.to_excel(writer, sheet_name='Coherence', index=False)

print("Updated Excel file saved to:", output_excel_file)
