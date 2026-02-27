import numpy as np
import matplotlib.pyplot as plt
import scipy.io
import os
from matplotlib.patches import Rectangle

# --- 新增：定義要顯示的 Channel Filter ---
EEG_channels_photo_set = set([
    'F7', 'FC1', 'C3', 'CP5', 'CP1', 'Pz', 'P3', 'O2', 'P4', 'P8', 
    'CP2', 'Cz', 'C4', 'FC2', 'F4', 'FP2'
])

EEG_channels_video_set = set([
    'F7', 'FC1', 'O1', 'Oz', 'P8', 'TP10'
])

# 建立 filter 字典
channel_filters = {
    'Photo': EEG_channels_photo_set,
    'Video': EEG_channels_video_set
}
# -------------------------------------


# ——— User settings ———
baseline_mat_file = r'./MSE_dance_diff_permutation_baseline.mat'
diff_mat_file     = r'./MSE_dance_diff_permutation.mat'

corr_var = 'correlation_dance_diff'
pv_var   = 'p_value_dance_diff'

conditions    = ['Photo','Video']
dance_aspects = ['Dance_move_order','sense_of_rhythm','gazing','Timing','Spacing']

EEG_labels = [
    'FP1','Fz','F3','F7','FT9','FC5','FC1','C3','T7','TP9','CP5','CP1',
    'Pz','P3','P7','O1','Oz','O2','P4','P8','TP10','CP6','CP2','Cz',
    'C4','T8','FT10','FC6','FC2','F4','F8','FP2'
]

p_threshold = 0.01
background_color = 'white'
# ——————————————————————

# load data
mat_base = scipy.io.loadmat(baseline_mat_file)
mat_diff = scipy.io.loadmat(diff_mat_file)

corr_base = mat_base[corr_var]   # shape (3,20,32,5)
pv_base   = mat_base[pv_var]
corr_diff = mat_diff[corr_var]
pv_diff   = mat_diff[pv_var]

n_scales = corr_base.shape[1]   # =20
groups   = n_scales // 2       # =10
scale_labels = [f"{i*10+1}-{(i+1)*10}" for i in range(groups)]

warnings = []

for cond_idx, cond in enumerate(conditions):
    
    # --- 新增：根據 condition 取得對應的 filter set ---
    current_filter_set = channel_filters[cond]
    # -----------------------------------------------

    for asp_idx, asp in enumerate(dance_aspects):
        b_corr = corr_base[cond_idx, :, :, asp_idx]
        b_p    = pv_base  [cond_idx, :, :, asp_idx]
        d_corr = corr_diff[cond_idx, :, :, asp_idx]
        d_p    = pv_diff  [cond_idx, :, :, asp_idx]

        # create a square figure
        fig, ax = plt.subplots(figsize=(12, 10))


        fig.patch.set_facecolor(background_color)
        ax.set_facecolor(background_color)
        

        # shrink the axes a bit so cells sit nicely in the square canvas
        ax.set_position([0.1, 0.1, 0.85, 0.85])  
        ax.set_aspect('auto')

        # draw cells
        for ch in range(32):
            
            # --- 新增：取得當前 channel 名稱 ---
            channel_name = EEG_labels[ch]
            # ---------------------------------

            for g in range(groups):
                # — baseline cell
                rv = b_corr[2*g:2*g+2, ch]
                pv = b_p  [2*g:2*g+2, ch]
                if (pv < p_threshold).all() and rv[0]*rv[1] < 0:
                    warnings.append(f"⚠ {cond}/{asp}  {EEG_labels[ch]}  {scale_labels[g]} baseline opposite signs")
                
                # --- 修改：加入 channel_name in current_filter_set 的檢查 ---
                if np.any(pv < p_threshold) and (channel_name in current_filter_set):
                    idx = np.argmin(pv)
                    color = 'red' if rv[idx] > 0 else 'blue'
                else:
                    color = 'lightgray'
                ax.add_patch(Rectangle((2*g, ch), 1, 1, color=color, linewidth=0))

                # — difference cell
                rv = d_corr[2*g:2*g+2, ch]
                pv = d_p  [2*g:2*g+2, ch]
                if (pv < p_threshold).all() and rv[0]*rv[1] < 0:
                    warnings.append(f"⚠ {cond}/{asp}  {EEG_labels[ch]}  {scale_labels[g]} diff opposite signs")
                
                # --- 修改：加入 channel_name in current_filter_set 的檢查 ---
                if np.any(pv < p_threshold) and (channel_name in current_filter_set):
                    idx = np.argmin(pv)
                    color = 'orange' if rv[idx] > 0 else 'limegreen'
                else:
                    color = 'lightgray'
                ax.add_patch(Rectangle((2*g+1, ch), 1, 1, color=color, linewidth=0))

        # grid lines
        # (以下繪製 grid、ticks, labels, savefig 的部分保持不變)
        # horizontal at every row
        for y in range(33):
            ax.hlines(y, xmin=0, xmax=groups*2, color='black', linewidth=0.5, zorder=1)
        # vertical at the 2-column boundaries
        for x in range(0, groups*2+1, 2):
            ax.vlines(x, ymin=0, ymax=32, color='black', linewidth=0.5, zorder=1)

        # ticks & labels
        ax.set_xticks([2*g + 1 for g in range(groups)])
        ax.set_xticklabels(scale_labels,) # rotation = 45,  ha='right'
        ax.set_yticks([i + 0.5 for i in range(32)])
        ax.set_yticklabels(EEG_labels)
        ax.set_xlim(0, groups*2)
        ax.set_ylim(32, 0) # 保持 Y 軸從上到下

        ax.set_xlabel('MSE Scale (grouped)', fontsize=14)
        ax.set_ylabel('EEG Channel', fontsize=14)
        ax.set_title(f'{cond} – {asp}', fontsize=16, pad=12)

        plt.tight_layout()
        plt.savefig(f'{cond}_{asp}_paired_heatmap.png', dpi=300)
        plt.close()

# emit any warnings
if warnings:
    print("Warnings:")
    for w in warnings:
        print(" ", w)
else:
    print("No opposing-sign warnings.")
print("Done — 10 square figures saved (with channel filtering).")