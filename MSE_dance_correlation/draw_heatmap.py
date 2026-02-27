import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
import pandas as pd
import scipy.io
import os

# --- 新增：定義要顯示的 Channel Filter ---
EEG_channels_photo_set = set([
    'F7', 'FC1', 'C3', 'CP5', 'CP1', 'Pz', 'P3', 'O2', 'P4', 'P8', 
    'CP2', 'Cz', 'C4', 'FC2', 'F4', 'FP2'
])

EEG_channels_video_set = set([
    'F7', 'FC1', 'O1', 'Oz', 'P8', 'TP10'
])
# -------------------------------------


script_dir = os.path.dirname(os.path.abspath(__file__)) 
# Load the MAT file containing the correlation and p-value data
mat_file_path =  os.path.join(script_dir, 'MSE_dance_diff_permutation_baseline.mat')
# mat_file_path = r'C:\Users\micha\Downloads\my_research\dance\MSE_dance_correlation\MSE_dance_diff_permutation.mat'
mat_data = scipy.io.loadmat(mat_file_path)

# Extract the 'correlation_dance_diff' and 'p_value_dance_diff' data
correlation_results_all = mat_data['correlation_dance_diff']  # Shape: (3, 20, 32, 5)
p_value_results_all = mat_data['p_value_dance_diff']  # Shape: (3, 20, 32, 5)

# EEG channel names (32 channels)
EEG_channels = ['Fp1', 'Fz', 'F3', 'F7', 'FT9', 'FC5', 'FC1', 'C3', 'T7', 'TP9',
                'CP5', 'CP1', 'Pz', 'P3', 'P7', 'O1', 'Oz', 'O2', 'P4', 'P8',
                'TP10', 'CP6', 'CP2', 'Cz', 'C4', 'T8', 'FT10', 'FC6', 'FC2',
                'F4', 'F8', 'FP2']

# --- 新增：建立 Channel Filter 字典 ---
# 為 'EC' 建立一個包含所有 channel 的 set (即不過濾)
EEG_channels_all_set = set(EEG_channels)

# 建立 filter 字典
channel_filters = {
    'Photo': EEG_channels_photo_set,
    'Video': EEG_channels_video_set,
    'EC': EEG_channels_all_set  # 'EC' 使用全體 channels
}
# -------------------------------------

# Dance quality aspects (5 aspects)
dance_aspects = [
    'Movement Sequence Memory',
    'Rhythm',
    'Eye Contact',
    'Time',
    'Space'
]

# Conditions
conditions = ['Photo', 'Video', 'EC']

# Define a custom colormap
cdict = {
    'red':   ((0.0, 0.1, 0.1), (0.5, 0.9, 0.9), (1.0, 1.0, 1.0)),
    'green': ((0.0, 0.1, 0.1), (0.5, 0.9, 0.9), (1.0, 0.0, 0.0)),
    'blue':  ((0.0, 1.0, 1.0), (0.5, 0.9, 0.9), (1.0, 0.1, 0.1))
}
custom_cmap = LinearSegmentedColormap('BlueLighterGreyRed', cdict)
custom_cmap.set_bad(color='lightgray')  # NaN values set to light gray

# Define xtick labels (grouped as 1-5, 6-10, ..., 96-100)
xtick_labels = [f"{i}-{i+4}" for i in range(1, 101, 5)]  # Correct grouping

# P-value threshold for significance
p_threshold = 0.01

# --- 修改：函數定義，增加 channel_filter_set 參數 ---
def create_heatmap(data_slice, aspect_name, condition_name, p_value_slice, channel_filter_set):
    # Set the global font to Arial and increase font size
    plt.rcParams['font.family'] = 'Arial'
    plt.rcParams['font.size'] = 14  # Adjust global font size as needed

    fig, ax = plt.subplots(figsize=(12, 10), facecolor='white')  # Adjusted figure size

    # --- 修改：遮罩邏輯 ---
    # 1. 原始數據是 NaN
    nan_mask = np.isnan(data_slice.T)
    
    # 2. p 值不顯著 (>= 閾值)
    p_mask = (p_value_slice.T >= p_threshold)

    # 3. Channel 不在指定的 filter set 中
    # 建立一個 (32,) 的 1D 遮罩，True 代表 "不在 set 中"
    channel_mask_1d = np.array([channel not in channel_filter_set for channel in EEG_channels])
    # 將 1D 遮罩擴展為 (32, 20) 的 2D 遮罩
    num_scales = data_slice.shape[0]
    channel_mask_2d = np.tile(channel_mask_1d[:, np.newaxis], (1, num_scales))

    # 組合所有遮罩條件：滿足任一條件即遮罩 (設為 True)
    mask = nan_mask | p_mask | channel_mask_2d
    # -------------------------

    sns.heatmap(
        data_slice.T,
        mask=mask, # 套用組合後的遮罩
        annot=False,
        cmap=custom_cmap,
        center=0,
        vmin=-1,
        vmax=1,
        xticklabels=xtick_labels[:data_slice.shape[0]],  # Adjust xtick labels
        yticklabels=EEG_channels,
        cbar_kws={'label': 'Spearman Rho value', 'shrink': 0.9},  # Adjust colorbar size
        linewidths=0.3,  # Thinner grid lines
        linecolor='gray',  # grey grid lines
        ax=ax
    )

    ax.set_xticklabels(xtick_labels[:data_slice.shape[0]], rotation=30, ha='right', fontsize=14)  # Adjust x-tick font size
    ax.set_yticklabels(EEG_channels, fontsize=14)  # Adjust y-tick font size
    plt.ylabel('EEG Electrodes', fontsize=16)  # Increase font size for ylabel
    plt.xlabel('Scale factor', fontsize=16)  # Increase font size for xlabel
    plt.title(f"Heatmap of {aspect_name} - {condition_name}", fontsize=18, pad=20)  # Adjust title padding
    plt.tight_layout()

    # Save the heatmap
    filename = os.path.join(script_dir , f'{condition_name}_{aspect_name}_correlation_baseline.png'
    )
    plt.savefig(filename, bbox_inches='tight', dpi=300)
    plt.close()

# --- 修改：主迴圈 ---
significant_results = []

for cond_idx, condition_name in enumerate(conditions):
    
    # --- 新增：取得當前的 channel filter ---
    current_filter_set = channel_filters[condition_name]
    # -----------------------------------

    for aspect_idx, aspect_name in enumerate(dance_aspects):
        data_slice = correlation_results_all[cond_idx, :, :, aspect_idx]  # Extract data slice
        p_value_slice = p_value_results_all[cond_idx, :, :, aspect_idx]  # Extract p-value slice
        
        # --- 修改：呼叫函數時傳入 filter set ---
        create_heatmap(data_slice, aspect_name, condition_name, p_value_slice, current_filter_set)

        # Collect significant non-zero results based on p-value threshold
        for scale in range(data_slice.shape[0]):
            for channel_idx, channel_name in enumerate(EEG_channels):
                r_value = data_slice[scale, channel_idx]
                p_value = p_value_slice[scale, channel_idx]

                # --- 修改：加入 channel filter 檢查 ---
                if (p_value < p_threshold and 
                    r_value != 0 and 
                    channel_name in current_filter_set): # <--- 新增的過濾條件
                    
                    significant_results.append([condition_name, aspect_name, channel_name, scale + 1, p_value, r_value])

# Create a DataFrame for significant results and export to Excel
significant_df = pd.DataFrame(significant_results, columns=['Condition', 'Dance Evaluation', 'Channel', 'Scale', 'P-Value', 'R-Value'])

# --- 修改：更新 Excel 輸出檔名 ---
output_excel_path = os.path.join(script_dir , 'Significant_Correlation_Results_Filtered_baseline.xlsx')
significant_df.to_excel(output_excel_path, index=False)

print("Heatmaps (filtered) generated and saved successfully.")
print(f"Significant results (filtered) saved to Excel: {output_excel_path}")