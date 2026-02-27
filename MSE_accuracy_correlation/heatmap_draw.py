import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import scipy.io
from matplotlib.colors import LinearSegmentedColormap
import os

# 載入 .mat 檔案 (使用相對路徑)
photo_diff_path = './correlation_photo_diff_permutation.mat'
video_diff_path = './correlation_video_diff_permutation.mat'

photo_data = scipy.io.loadmat(photo_diff_path)
video_data = scipy.io.loadmat(video_diff_path)

# 提取相關性和 p 值數據
correlation_results_photo = photo_data['correlation_photo_diff']  # 形狀: (20, 32, 3)
p_values_photo = photo_data['p_value_photo_diff']  # 形狀: (20, 32, 3)

correlation_results_video = video_data['correlation_video_diff']  # 形狀: (20, 32, 3)
p_values_video = video_data['p_value_video_diff']  # 形狀: (20, 32, 3)

# EEG 通道名稱
EEG_channels = ['Fp1', 'Fz', 'F3', 'F7', 'FT9', 'FC5', 'FC1', 'C3', 'T7', 'TP9',
                'CP5', 'CP1', 'Pz', 'P3', 'P7', 'O1', 'Oz', 'O2', 'P4', 'P8',
                'TP10', 'CP6', 'CP2', 'Cz', 'C4', 'T8', 'FT10', 'FC6', 'FC2',
                'F4', 'F8', 'FP2']

# --- 新增：定義要顯示的 Channel Filter ---
# 使用 set 來儲存，可以自動處理您清單中的重複項，且查找效能更好
EEG_channels_photo_set = set([
    'F7', 'FC1', 'C3', 'CP5', 'CP1', 'Pz', 'P3', 'O2', 'P4', 'P8', 
    'CP2', 'Cz', 'C4', 'FC2', 'F4', 'FP2'
])

EEG_channels_video_set = set([
    'F7', 'FC1', 'O1', 'Oz', 'P8', 'TP10'
])

# 建立一個字典方便在迴圈中取用
channel_filters = {
    'Photo': EEG_channels_photo_set,
    'Video': EEG_channels_video_set
}
# -------------------------------------

# 評估指標
evaluations = ['Recognized', 'Accuracy', 'Correct_RT']

# 資料集字典
datasets = {
    'Photo': (correlation_results_photo, p_values_photo),
    'Video': (correlation_results_video, p_values_video)
}

# p 值顯著性閾值
p_threshold = 0.01

# 定義自訂色彩映射
# (色彩映射 cdict_new 定義保持不變)
cdict_new = {
    'red':   ((0.0, 0.19607843137254902, 0.19607843137254902),  # 萊姆綠 R (負極值)
              (0.5, 0.8274509803921568, 0.8274509803921568),  # 淺灰色 R (零值)
              (1.0, 1.0,                 1.0)),                 # 橘色 R (正極值)

    'green': ((0.0, 0.803921568627451,   0.803921568627451),    # 萊姆綠 G
              (0.5, 0.8274509803921568, 0.8274509803921568),  # 淺灰色 G
              (1.0, 0.6470588235294118, 0.6470588235294118)),  # 橘色 G

    'blue':  ((0.0, 0.19607843137254902, 0.19607843137254902),  # 萊姆綠 B
              (0.5, 0.8274509803921568, 0.8274509803921568),  # 淺灰色 B
              (1.0, 0.0,                 0.0))                  # 橘色 B
}
custom_cmap = LinearSegmentedColormap('LimeGreenLightGrayOrange', cdict_new)
custom_cmap.set_bad(color='lightgray')  # 將 NaN 或被遮罩的值設為淺灰色

# 定義 X 軸刻度標籤
xtick_labels_list = [f"{i}-{i+4}" for i in range(1, 101, 5)]

# 收集顯著結果
significant_results = []

# --- 修改：建立並儲存熱圖的函數 ---
# 新增 channel_filter_set 參數
def create_heatmap(data_slice, p_value_slice, mode, evaluation, current_xtick_labels, channel_filter_set):
    # 設定全域字型為 Arial 並增加字型大小
    plt.rcParams['font.family'] = 'Arial'
    plt.rcParams['font.size'] = 14  # 可根據需要調整全域字型大小

    fig, ax = plt.subplots(figsize=(12, 10), facecolor='white')
    
    # --- 修改：建立遮罩 ---
    # 遮罩條件：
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
        data_slice.T,  # 轉置數據以符合期望的軸向
        mask=mask,     # 套用組合後的遮罩
        annot=False,   # 不顯示數值註釋
        cmap=custom_cmap,  # 使用自訂的色彩映射
        center=0,      # 將色彩映射的中心設為 0
        vmin=-1,       # 設定色彩映射的最小值
        vmax=1,        # 設定色彩映射的最大值
        xticklabels=current_xtick_labels[:data_slice.shape[0]],  # 設定 X 軸刻度標籤
        yticklabels=EEG_channels,  # 設定 Y 軸刻度標籤
        cbar_kws={'label': 'Spearman Rho value', 'shrink': 1.0},  # Colorbar 設定
        linewidths=1,  # 設定儲存格間格線的寬度
        linecolor='gray'  # 設定儲存格間格線的顏色
    )

    ax.set_facecolor('white')  # 設定座標軸背景色
    plt.xticks(rotation=30, fontsize=14)  # 調整 X 軸刻度字型大小與旋轉角度
    plt.yticks(fontsize=14)  # 調整 Y 軸刻度字型大小
    plt.ylabel('EEG electrodes', fontsize=16)  # 設定 Y 軸標籤與字型大小
    plt.xlabel('Scale factor', fontsize=16)  # 設定 X 軸標籤與字型大小
    plt.title(f"{mode} - {evaluation}", fontsize=18, pad=20)  # 設定圖表標題與字型大小，並調整間距

    # 自動調整版面配置以獲得更好的外觀
    plt.tight_layout()

    # 更新儲存熱圖的輸出路徑 (使用相對路徑)
    output_filename = f'{mode}_Condition_{evaluation}.png'
    output_path = os.path.join('./', output_filename)  # 修改為相對路徑
    plt.savefig(output_path, bbox_inches='tight', dpi=300)  # 儲存圖片
    plt.close(fig)  # 關閉圖表以釋放記憶體

# --- 修改：迭代處理資料集和評估指標 ---
for mode, (correlation_data, p_value_data) in datasets.items():
    # 根據 mode 獲取對應的 channel filter
    current_filter_set = channel_filters[mode]
    
    for eval_idx, evaluation in enumerate(evaluations):
        data_slice = correlation_data[:, :, eval_idx]
        p_value_slice = p_value_data[:, :, eval_idx]
        
        # 呼叫 create_heatmap 函數，並傳入 current_filter_set
        create_heatmap(data_slice, p_value_slice, mode, evaluation, xtick_labels_list, current_filter_set)

        # 收集顯著的非零結果
        for scale_idx in range(data_slice.shape[0]):  # scale_idx 從 0 開始
            for channel_idx, channel_name in enumerate(EEG_channels):
                r_value = data_slice[scale_idx, channel_idx]
                p_value = p_value_slice[scale_idx, channel_idx]

                # --- 修改：檢查 p 值、r 值，並新增 channel_name 是否在 filter set 中的檢查 ---
                if (p_value < p_threshold and 
                    not np.isnan(r_value) and 
                    r_value != 0 and 
                    channel_name in current_filter_set): # <--- 新增的過濾條件
                    
                    scale_label_to_report = xtick_labels_list[scale_idx] if scale_idx < len(xtick_labels_list) else f"Scale Index {scale_idx+1}"
                    significant_results.append([mode, evaluation, channel_name, scale_label_to_report, p_value, r_value])

# 為顯著結果建立 DataFrame 並匯出到 Excel
significant_df = pd.DataFrame(significant_results, columns=['Mode', 'Evaluation', 'Channel', 'Scale Factor Label', 'P-Value', 'R-Value'])

# 更新 Excel 輸出路徑 (使用相對路徑)
output_excel_filename = 'Significant_Correlation_Results_Filtered.xlsx' # 檔名加個 "Filtered"
output_excel_path = os.path.join('./', output_excel_filename)  # 修改為相對路徑
significant_df.to_excel(output_excel_path, index=False)

print("熱圖已成功產生並儲存。")
print(f"『已過濾』的顯著結果已儲存至 Excel： {output_excel_path}")