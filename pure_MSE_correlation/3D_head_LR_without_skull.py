# -*- coding: utf-8 -*-

# 3D EEG electrodes on fsaverage brain cortex (no GPU, Plotly + Kaleido)
# 整合版：包含新的電極配置系統

import numpy as np
import plotly.graph_objects as go
from pathlib import Path
import mne

# ---------- 用戶可調整參數 ----------
ELECTRODE_SCALE_FACTOR = 1.05  # 調整這個值來控制電極距離大腦的遠近
                               # 1.0 = 電極在大腦表面
                               # 0.95 = 電極稍微在大腦內部
                               # 1.1 = 電極稍微浮在大腦外部

SURFACE_OFFSET_MM = 6.0       # 電極從腦表面外推的距離 (毫米)
                               # 建議值: 2-5mm

# ---------- 新的電極配置系統參數 ----------
SIZE_MULTIPLIER = 5  # 統一調整比例參數（輸入2則所有大小都*2）
DYNAMIC_COLOR_INTENSITY = False  # 布林參數：開啟後藍色和紅色深淺會跟著半徑大小變化

dist = 6 # multiple curcle distance 
Label_multiply = 2 # preset = 4 

# ---------- 按指定順序排列的32個電極 ----------
CH = ['Fp1', 'Fz', 'F3', 'F7', 'FT9', 'FC5', 'FC1', 'C3', 'T7', 'TP9', 'CP5', 'CP1',
      'Pz', 'P3', 'P7', 'O1', 'Oz', 'O2', 'P4', 'P8', 'TP10', 'CP6', 'CP2', 'Cz',
      'C4', 'T8', 'FT10', 'FC6', 'FC2', 'F4', 'F8', 'FP2']

print(f"總共 {len(CH)} 個電極: {CH}")

# ---------- 電極基礎設定（R/G/B系統）----------
# 原始大小範圍：1-12，顏色：R(red), G(grey), B(blue)

# Photo 
ELECTRODE_BASE_SETTINGS = {
    'Fp1': {'size': 1, 'color': 'G'},   # 藍色
    'Fz':  {'size': 1, 'color': 'G'},   # 紅色
    'F3':  {'size': 1, 'color': 'G'},   # 灰色
    'F7':  {'size': 2, 'color': 'R'},   # 灰色
    'FT9': {'size': 1, 'color': 'G'},   # 灰色
    'FC5': {'size': 1, 'color': 'G'},   # 灰色
    'FC1': {'size': 3, 'color': 'B'},   # 灰色
    'C3':  {'size': 6, 'color': 'B'},   # 灰色
    'T7':  {'size': 1, 'color': 'G'},   # 灰色
    'TP9': {'size': 1, 'color': 'G'},   # 灰色
    'CP5': {'size': 4, 'color': 'R'},   # 灰色
    'CP1': {'size': 7, 'color': 'B'},   # 灰色 +R 1 (ROW: 13)
    'Pz':  {'size': 3, 'color': 'R'},   # 紅色
    'P3':  {'size': 3, 'color': 'R'},   # 灰色 +B 1 (ROW: 15)
    'P7':  {'size': 1, 'color': 'G'},   # 灰色
    'O1':  {'size': 1, 'color': 'G'},   # 藍色
    'Oz':  {'size': 1, 'color': 'G'},   # 紅色
    'O2':  {'size': 2, 'color': 'B'},   # 藍色 
    'P4':  {'size': 2, 'color': 'B'},   # 灰色 
    'P8':  {'size': 6, 'color': 'R'},   # 灰色
    'TP10':{'size': 1, 'color': 'G'},   # 灰色
    'CP6': {'size': 1, 'color': 'G'},   # 灰色
    'CP2': {'size': 12, 'color': 'R'},   # 灰色
    'Cz':  {'size': 3, 'color': 'B'},   # 紅色 
    'C4':  {'size': 6, 'color': 'R'},   # 灰色
    'T8':  {'size': 1, 'color': 'G'},   # 灰色
    'FT10':{'size': 1, 'color': 'G'},   # 灰色
    'FC6': {'size': 1, 'color': 'G'},   # 灰色
    'FC2': {'size': 4, 'color': 'R'},   # 灰色
    'F4':  {'size': 2, 'color': 'R'},   # 灰色
    'F8':  {'size': 1, 'color': 'G'},   # 灰色
    'Fp2': {'size': 2, 'color': 'R'},   # 藍色
}

'''
# Video
ELECTRODE_BASE_SETTINGS = {
    'Fp1': {'size': 1, 'color': 'G'},   # 藍色
    'Fz':  {'size': 1, 'color': 'G'},   # 紅色
    'F3':  {'size': 1, 'color': 'G'},   # 灰色
    'F7':  {'size': 10, 'color': 'R'},   # 灰色 #其實是18但太大了
    'FT9': {'size': 1, 'color': 'G'},   # 灰色
    'FC5': {'size': 1, 'color': 'G'},   # 灰色
    'FC1': {'size': 2, 'color': 'R'},   # 灰色 +B 1 (ROW: 8)
    'C3':  {'size': 1, 'color': 'G'},   # 灰色
    'T7':  {'size': 1, 'color': 'G'},   # 灰色
    'TP9': {'size': 1, 'color': 'G'},   # 灰色
    'CP5': {'size': 1, 'color': 'G'},   # 灰色
    'CP1': {'size': 1, 'color': 'G'},   # 灰色
    'Pz':  {'size': 1, 'color': 'G'},   # 紅色
    'P3':  {'size': 1, 'color': 'G'},   # 灰色
    'P7':  {'size': 1, 'color': 'G'},   # 灰色
    'O1':  {'size': 2, 'color': 'B'},   # 藍色
    'Oz':  {'size': 2, 'color': 'B'},   # 紅色
    'O2':  {'size': 1, 'color': 'G'},   # 藍色
    'P4':  {'size': 1, 'color': 'G'},   # 灰色
    'P8':  {'size': 3, 'color': 'B'},   # 灰色
    'TP10':{'size': 2, 'color': 'B'},   # 灰色
    'CP6': {'size': 1, 'color': 'G'},   # 灰色
    'CP2': {'size': 1, 'color': 'G'},   # 灰色
    'Cz':  {'size': 1, 'color': 'G'},   # 紅色
    'C4':  {'size': 1, 'color': 'G'},   # 灰色
    'T8':  {'size': 1, 'color': 'G'},   # 灰色
    'FT10':{'size': 1, 'color': 'G'},   # 灰色
    'FC6': {'size': 1, 'color': 'G'},   # 灰色
    'FC2': {'size': 1, 'color': 'G'},   # 灰色
    'F4':  {'size': 1, 'color': 'G'},   # 灰色
    'F8':  {'size': 1, 'color': 'G'},   # 灰色
    'Fp2': {'size': 1, 'color': 'G'},   # 藍色
}

'''
# ---------- 多圓球設定：為某些電極添加額外的圓球 ----------
# photo
MULTI_SPHERE_SETTINGS = {
    # 格式: 'channel': [
    #   {'offset': [x,y,z], 'size': size, 'color': 'color'},  # 額外圓球1
    #   {'offset': [x,y,z], 'size': size, 'color': 'color'},  # 額外圓球2
    # ]
    
    # 範例：在Cz添加一個小圓球（上方疊加）
    
    'CP1': [
        {'offset': [0, 0, 0 ], 'size': 2 * SIZE_MULTIPLIER, 'color': 'rgb(220,20,60)'} 
    ],
    
    'P3': [
        {'offset': [0, 0, 0 ], 'size': 2 * SIZE_MULTIPLIER, 'color': 'rgb(30,144,255)'} 
    ],
    
    # 您可以為任何channel添加多圓球設定
    # offset是相對於原電極位置的偏移量 [x,y,z] 毫米
    # 正值: x=右, y=後, z=上
}

'''
#video
MULTI_SPHERE_SETTINGS = {
    # 格式: 'channel': [
    #   {'offset': [x,y,z], 'size': size, 'color': 'color'},  # 額外圓球1
    #   {'offset': [x,y,z], 'size': size, 'color': 'color'},  # 額外圓球2
    # ]
    
    # 範例：在Cz添加一個小圓球（上方疊加）
    'FC1': [
        {'offset': [dist, 1, 1], 'size': 1 * * SIZE_MULTIPLIER, 'color': 'rgb(30,144,255)'}  
    ],
    
    
    # 您可以為任何channel添加多圓球設定
    # offset是相對於原電極位置的偏移量 [x,y,z] 毫米
    # 正值: x=右, y=後, z=上
}
'''

# ---------- 顏色深淺計算函數 ----------
def get_color_intensity(base_color, size, max_size=12):
    """
    根據半徑大小計算顏色深淺
    size: 當前電極大小
    max_size: 最大電極大小
    """
    if not DYNAMIC_COLOR_INTENSITY or base_color == 'G':
        # 如果不開啟動態顏色或是灰色，返回固定顏色
        if base_color == 'G':
            return 'rgb(0,0,0)'  # 灰色
        elif base_color == 'R':
            return 'rgb(220,20,60)'  # 深紅
        elif base_color == 'B':
            return 'rgb(30,144,255)'  # 道奇藍
        return base_color
    
    # 計算強度比例 (size越大，顏色越深)
    intensity_ratio = size / max_size
    
    if base_color == 'R':
        # 紅色：從淺紅到深紅
        if intensity_ratio <= 0.3:
            return 'rgb(139,0,0)'   # 暗紅
        elif intensity_ratio <= 0.6:
            return 'rgb(220,20,60)'    # 深紅
        else:
            return 'rgb(255,182,193)'   # 淺粉紅  
    
    elif base_color == 'B':
        # 藍色：從淺藍到深藍
        if intensity_ratio <= 0.3:
            return 'rgb(0,0,139)'  # 暗藍
        elif intensity_ratio <= 0.6:
            return 'rgb(30,144,255)'   # 道奇藍
        else:
            return 'rgb(173,216,230)'      # 淺藍
    
    return 'rgb(0,0,0)'  # 默認灰色

# ---------- 最終電極設定生成函數 ----------
def generate_electrode_settings():
    """生成最終的電極設定"""
    final_settings = {}
    
    for electrode in CH:
        if electrode in ELECTRODE_BASE_SETTINGS:
            base_settings = ELECTRODE_BASE_SETTINGS[electrode]
            
            # 計算調整後的大小
            adjusted_size = base_settings['size'] * SIZE_MULTIPLIER
            
            # 計算顏色
            base_color = base_settings['color']
            final_color = get_color_intensity(base_color, base_settings['size'])
            
            final_settings[electrode] = {
                'size': adjusted_size,
                'color': final_color
            }
        else:
            # 如果電極不在基礎設定中，使用默認值
            final_settings[electrode] = {
                'size': 12 * SIZE_MULTIPLIER,
                'color': 'rgb(86,86,86)'  # 默認灰色
            }
    
    return final_settings

# 生成最終的電極設定
ELECTRODE_SETTINGS = generate_electrode_settings()

print(f"=== 電極配置 ===")
print(f"大小倍數: {SIZE_MULTIPLIER}")
print(f"動態顏色強度: {DYNAMIC_COLOR_INTENSITY}")
print(f"電極設定範例: {list(ELECTRODE_SETTINGS.items())[:3]}")

# ---------- 下載/定位 fsaverage & 取大腦皮質表面 ----------
fs_dir = mne.datasets.fetch_fsaverage(verbose=True)
subjects_dir = str(Path(fs_dir).parent)

# 使用pial表面（比inflated更快加載）
lh_pial_path = Path(subjects_dir) / 'fsaverage' / 'surf' / 'lh.pial'
rh_pial_path = Path(subjects_dir) / 'fsaverage' / 'surf' / 'rh.pial'

lh_rr, lh_tris = mne.read_surface(lh_pial_path)
rh_rr, rh_tris = mne.read_surface(rh_pial_path)

# 合併左右半球
rh_tris_offset = rh_tris + len(lh_rr)
brain_vertices = np.vstack([lh_rr, rh_rr])
brain_faces = np.vstack([lh_tris, rh_tris_offset])

x_brain, y_brain, z_brain = brain_vertices[:,0], brain_vertices[:,1], brain_vertices[:,2]
faces_i, faces_j, faces_k = brain_faces[:,0], brain_faces[:,1], brain_faces[:,2]

# ---------- 10–20/10–10 電極座標 ----------
mont = mne.channels.make_standard_montage('standard_1020')

# 檢查哪些電極在montage中存在
available_chs = list(mont.get_positions()['ch_pos'].keys())
missing_chs = [ch for ch in CH if ch not in available_chs]
present_chs = [ch for ch in CH if ch in available_chs]

print(f"可用電極 ({len(present_chs)}個): {present_chs}")
if missing_chs:
    print(f"缺失電極 ({len(missing_chs)}個): {missing_chs}")

# 只使用存在的電極
CH_available = present_chs
pos_original = np.vstack([mont.get_positions()['ch_pos'][ch] for ch in CH_available])

# 檢查座標範圍
print(f"電極座標範圍: X=[{pos_original[:,0].min():.3f}, {pos_original[:,0].max():.3f}]")
print(f"             Y=[{pos_original[:,1].min():.3f}, {pos_original[:,1].max():.3f}]")
print(f"             Z=[{pos_original[:,2].min():.3f}, {pos_original[:,2].max():.3f}]")
print(f"大腦座標範圍: X=[{x_brain.min():.3f}, {x_brain.max():.3f}]")
print(f"             Y=[{y_brain.min():.3f}, {y_brain.max():.3f}]")
print(f"             Z=[{z_brain.min():.3f}, {z_brain.max():.3f}]")

# 使用MNE的方法來正確對齊電極到fsaverage
info = mne.create_info(ch_names=CH_available, sfreq=1000, ch_types='eeg')
info.set_montage(mont)

# 變換電極座標到fsaverage空間
subjects_dir_path = Path(subjects_dir)
trans = mne.transforms.Transform('head', 'mri')  # 創建變換矩陣

# 使用MNE的內建方法來獲取正確的電極位置
pos = []
for ch in CH_available:
    ch_pos = mont.get_positions()['ch_pos'][ch]
    pos.append(ch_pos)
pos = np.array(pos)

print(f"變換後電極數量: {len(pos)}")
print(f"第一個電極位置: {pos[0] if len(pos) > 0 else 'None'}")

# ---------- 座標系轉換：電極從公尺轉為毫米，並正確縮放 ----------
# 1. 轉換單位：公尺 -> 毫米
pos_mm = pos * 1000  # 從m轉換到mm

print(f"轉為mm後電極座標範圍: X=[{pos_mm[:,0].min():.1f}, {pos_mm[:,0].max():.1f}]")
print(f"                      Y=[{pos_mm[:,1].min():.1f}, {pos_mm[:,1].max():.1f}]")
print(f"                      Z=[{pos_mm[:,2].min():.1f}, {pos_mm[:,2].max():.1f}]")

# 2. 檢查大腦的中心和半徑
brain_center = np.array([x_brain.mean(), y_brain.mean(), z_brain.mean()])
brain_radius = np.sqrt(((np.column_stack([x_brain, y_brain, z_brain]) - brain_center)**2).sum(axis=1)).max()

print(f"大腦中心: ({brain_center[0]:.1f}, {brain_center[1]:.1f}, {brain_center[2]:.1f})")
print(f"大腦半徑: {brain_radius:.1f} mm")

# 3. 計算電極的理論半徑（通常約90-100mm）
electrode_radius = np.sqrt((pos_mm**2).sum(axis=1)).mean()
print(f"電極平均半徑: {electrode_radius:.1f} mm")

# 4. 縮放電極到合適的大腦尺寸（使用用戶可調參數）
target_radius = brain_radius * ELECTRODE_SCALE_FACTOR  # 使用用戶定義的縮放因子
scale_factor = target_radius / electrode_radius
pos_scaled = pos_mm * scale_factor

print(f"使用縮放因子: {ELECTRODE_SCALE_FACTOR}")
print(f"目標半徑: {target_radius:.1f} mm")

# 5. 移動到大腦中心
pos_final = pos_scaled + brain_center - pos_scaled.mean(axis=0)

print(f"最終電極座標範圍: X=[{pos_final[:,0].min():.1f}, {pos_final[:,0].max():.1f}]")
print(f"                  Y=[{pos_final[:,1].min():.1f}, {pos_final[:,1].max():.1f}]")
print(f"                  Z=[{pos_final[:,2].min():.1f}, {pos_final[:,2].max():.1f}]")

# ---------- 幾何：投影到腦表面然後外推 ----------
def project_to_surface_and_offset(electrode_pos, brain_vertices, offset_mm=3.0):
    """
    將電極位置投影到最近的腦表面點，然後向外推移一定距離
    
    Parameters:
    - electrode_pos: 電極位置 (N, 3) - 毫米單位
    - brain_vertices: 腦表面頂點 (M, 3) - 毫米單位
    - offset_mm: 外推距離 (毫米)
    
    Returns:
    - projected_pos: 投影並外推後的位置 (N, 3) - 毫米單位
    """
    electrode_pos = np.asarray(electrode_pos)
    brain_vertices = np.asarray(brain_vertices)
    
    projected_positions = []
    
    for i, elec_pos in enumerate(electrode_pos):
        # 計算到所有腦表面頂點的距離
        distances = np.linalg.norm(brain_vertices - elec_pos, axis=1)
        
        # 找到最近的表面點
        closest_idx = np.argmin(distances)
        closest_surface_point = brain_vertices[closest_idx]
        
        # 計算從表面點到電極的方向向量
        direction = elec_pos - closest_surface_point
        direction_norm = np.linalg.norm(direction)
        
        if direction_norm > 1e-6:  # 避免除零
            direction_unit = direction / direction_norm
        else:
            # 如果電極剛好在表面點上，使用向外的徑向方向
            direction_unit = closest_surface_point / np.linalg.norm(closest_surface_point)
        
        # 從表面點向外推移指定距離（直接使用毫米，不轉換單位）
        projected_pos = closest_surface_point + direction_unit * offset_mm
        projected_positions.append(projected_pos)
        
        if i < 5:  # 只打印前5個電極的調試信息
            print(f"電極 {CH_available[i]}: 距離最近表面 {distances[closest_idx]:.1f}mm, "
                  f"外推 {offset_mm}mm")
            print(f"  原位置: ({elec_pos[0]:.1f}, {elec_pos[1]:.1f}, {elec_pos[2]:.1f})")
            print(f"  表面點: ({closest_surface_point[0]:.1f}, {closest_surface_point[1]:.1f}, {closest_surface_point[2]:.1f})")
            print(f"  新位置: ({projected_pos[0]:.1f}, {projected_pos[1]:.1f}, {projected_pos[2]:.1f})")
            print(f"  移動距離: {np.linalg.norm(projected_pos - elec_pos):.1f}mm")
    
    return np.array(projected_positions)

print("正在將電極投影到腦表面...")

# 將電極投影到腦表面並外推
pos_surface_projected = project_to_surface_and_offset(pos_final, brain_vertices, offset_mm=SURFACE_OFFSET_MM)
pos_label = project_to_surface_and_offset(pos_final, brain_vertices, offset_mm=SURFACE_OFFSET_MM*Label_multiply)

# 使用投影後的位置
pos_electrodes = pos_surface_projected

print(f"完成表面投影，所有電極現在都在腦表面外 {SURFACE_OFFSET_MM}mm")



# ---------- 獲取電極屬性的函數 ----------
def get_electrode_property(ch, prop):
    """獲取電極的屬性（大小或顏色）"""
    if ch in ELECTRODE_SETTINGS:
        return ELECTRODE_SETTINGS[ch][prop]
    else:
        # 默認值
        return 12 * SIZE_MULTIPLIER if prop == 'size' else 'rgb(86,86,86)'

# 生成每個電極的大小和顏色列表
electrode_sizes = [get_electrode_property(ch, 'size') for ch in CH_available]
electrode_colors = [get_electrode_property(ch, 'color') for ch in CH_available]

LABEL_COLOR = "black"  # 白背景下用黑色標籤
LABEL_SIZE = 10

# ---------- 建一張視角圖 ----------
def make_fig(view='left'):
    # 根據視角篩選電極（減少混亂）
    midline_electrodes = ['Fz', 'Cz', 'Pz', 'Oz', 'Fpz']  # 中線電極
    
    if view == 'left':
        # 左側視圖：中線 + 左側電極（奇數或L結尾）
        visible_electrodes = []
        for ch in CH_available:
            if (ch in midline_electrodes or 
                ch.endswith('1') or ch.endswith('3') or ch.endswith('5') or ch.endswith('7') or ch.endswith('9') or
                'L' in ch or ch in ['T7', 'P7', 'F7', 'TP9', 'FT9']):
                visible_electrodes.append(ch)
    else:  # right
        # 右側視圖：中線 + 右側電極（偶數或R結尾）
        visible_electrodes = []
        for ch in CH_available:
            if (ch in midline_electrodes or 
                ch.endswith('2') or ch.endswith('4') or ch.endswith('6') or ch.endswith('8') or ch.endswith('10') or
                'R' in ch or ch in ['T8', 'P8', 'F8', 'TP10', 'FT10']):
                visible_electrodes.append(ch)
    
    # 創建過濾後的電極索引
    visible_indices = [i for i, ch in enumerate(CH_available) if ch in visible_electrodes]
    
    print(f"{view.capitalize()} view: 顯示 {len(visible_electrodes)} 個電極: {visible_electrodes}")
    
    # 過濾電極位置和屬性
    pos_elec_filtered = pos_electrodes[visible_indices]
    pos_label_filtered = pos_label[visible_indices]
    sizes_filtered = [electrode_sizes[i] for i in visible_indices]
    colors_filtered = [electrode_colors[i] for i in visible_indices]
    labels_filtered = [CH_available[i] for i in visible_indices]
    
    # 大腦皮質表面 - 參考代碼的平衡光照設置
    brain = go.Mesh3d(
        x=x_brain, y=y_brain, z=z_brain, 
        i=faces_i, j=faces_j, k=faces_k,
        color='rgb(220,220,220)',  # 參考代碼的顏色
        opacity=1.0, 
        showscale=False,
        # 使用參考代碼的光照設置（既不太光滑也不太粗糙）
        
        lighting=dict(
            ambient=0.5,    # 適度環境光 0.45
            diffuse=1,    # 高漫射光 0.85 呈現固有顏色
            specular=0.1,   # 低鏡面反射  0.15 光澤感
            roughness=1   # 高粗糙度（避免太光滑）0.85 打散光澤
        ),
        
        flatshading=False,
        hoverinfo='skip',
        name='brain'
    )
    
    # 主電極
    electrodes = go.Scatter3d(
        x=pos_elec_filtered[:,0], y=pos_elec_filtered[:,1], z=pos_elec_filtered[:,2],
        mode='markers',
        marker=dict(
            size=sizes_filtered, 
            color=colors_filtered, 
            line=dict(width=2, color='rgb(20,20,20)'),  # 深色邊框
            opacity=0.9,
            symbol='circle'
        ),
        text=[f'{ch}<br>Size: {get_electrode_property(ch, "size")}<br>Base Color: {ELECTRODE_BASE_SETTINGS.get(ch, {}).get("color", "G")}' for ch in labels_filtered],
        hoverinfo='text', 
        name='main_electrodes'
    )
    
    # 收集所有要繪製的對象
    plot_objects = [brain, electrodes]
    
    # 添加多圓球系統
    for i, ch in enumerate(labels_filtered):
        if ch in MULTI_SPHERE_SETTINGS:
            base_pos = pos_elec_filtered[i]  # 主電極位置
            
            for j, sphere_config in enumerate(MULTI_SPHERE_SETTINGS[ch]):
                # 計算偏移位置
                offset = np.array(sphere_config['offset'])  # [x, y, z] 毫米
                sphere_pos = base_pos + offset
                
                # 創建額外的圓球
                extra_sphere = go.Scatter3d(
                    x=[sphere_pos[0]], y=[sphere_pos[1]], z=[sphere_pos[2]],
                    mode='markers',
                    marker=dict(
                        size=[sphere_config['size']], 
                        color=[sphere_config['color']], 
                        line=dict(width=1, color='rgb(20,20,20)'),
                        opacity=0.9,
                        symbol='circle'
                    ),
                    text=[f'{ch}_extra_{j+1}<br>Offset: {sphere_config["offset"]}'],
                    hoverinfo='text', 
                    name=f'{ch}_sphere_{j+1}',
                    showlegend=False
                )
                plot_objects.append(extra_sphere)
    
    # 標籤
    labels = go.Scatter3d(
        x=pos_label_filtered[:,0], y=pos_label_filtered[:,1], z=pos_label_filtered[:,2],
        mode='text', 
        text=labels_filtered,
        textfont=dict(
            color=LABEL_COLOR, 
            size=LABEL_SIZE, 
            family="Arial"
        ),
        hoverinfo='skip', 
        name='labels'
    )
    plot_objects.append(labels)
    
    # 設置視角
    if view=='left':   
        cam = dict(eye=dict(x=-2.1, y=0.0, z=0.0))  # 參考代碼的視角
    elif view=='right':
        cam = dict(eye=dict(x=2.1, y=0.0, z=0.0))   # 參考代碼的視角
    else: 
        raise ValueError("view must be left or right")

    fig = go.Figure(data=plot_objects)  # 使用包含所有對象的列表
    fig.update_layout(
        scene=dict(
            xaxis=dict(visible=False), 
            yaxis=dict(visible=False), 
            zaxis=dict(visible=False),
            aspectmode='data', 
            bgcolor='white',  # 白色背景
            camera=cam
        ),
        paper_bgcolor='white',  # 白色背景
        margin=dict(l=0,r=0,t=0,b=0),
        showlegend=False,
        width=900,
        height=700
    )
    return fig

# ---------- 產生左右兩張 ----------
print("正在生成左側視圖...")
fig_left = make_fig('left')
fig_left.write_image("EEG32_cortex_left.png", scale=3)

print("正在生成右側視圖...")
fig_right = make_fig('right')
fig_right.write_image("EEG32_cortex_right.png", scale=3)

print("已保存: EEG32_cortex_left.png / EEG32_cortex_right.png")
print(f"✓ 支援多圓球系統 - 目前範例: Cz(上疊), Fz(並排), Pz(上下疊)")
print(f"✓ 左右視圖分別顯示相關電極，避免混亂")
print(f"✓ 使用表面投影方法，所有電極距離腦表面 {SURFACE_OFFSET_MM}mm")
print(f"✓ 使用縮放因子: {ELECTRODE_SCALE_FACTOR}")
print("✓ 使用參考代碼的平衡光照設置（既不太光滑也不太粗糙）")
print("✓ 移除連接線，簡化顯示")
print(f"\n💡 調整參數:")
print(f"   ELECTRODE_SCALE_FACTOR = {ELECTRODE_SCALE_FACTOR} (電極整體距離)")
print(f"   SURFACE_OFFSET_MM = {SURFACE_OFFSET_MM} (表面外推距離)")
print(f"   SIZE_MULTIPLIER = {SIZE_MULTIPLIER} (電極大小統一倍數)")
print(f"   DYNAMIC_COLOR_INTENSITY = {DYNAMIC_COLOR_INTENSITY} (動態顏色深淺)")

# ---------- 顯示電極配置摘要 ----------
print(f"\n🎨 電極顏色分布:")
color_count = {'R': 0, 'G': 0, 'B': 0}
multi_sphere_count = 0
for ch in CH_available:
    if ch in ELECTRODE_BASE_SETTINGS:
        color_count[ELECTRODE_BASE_SETTINGS[ch]['color']] += 1
    if ch in MULTI_SPHERE_SETTINGS:
        multi_sphere_count += len(MULTI_SPHERE_SETTINGS[ch])

print(f"   紅色(R) 電極: {color_count['R']} 個")
print(f"   灰色(G) 電極: {color_count['G']} 個") 
print(f"   藍色(B) 電極: {color_count['B']} 個")
print(f"   額外圓球: {multi_sphere_count} 個")

print(f"\n🎯 多圓球使用方法:")
print(f"   在 MULTI_SPHERE_SETTINGS 中為任意channel添加額外圓球:")
print(f"   'channel': [")
print(f"     {{'offset': [x,y,z], 'size': size, 'color': 'color'}}")  
print(f"   ]")
print(f"   offset單位為毫米: x=左右, y=前後, z=上下")

print("\n🔧 如需調整:")
print("   - 修改 SIZE_MULTIPLIER 改變整體電極大小")
print("   - 修改 DYNAMIC_COLOR_INTENSITY 開關動態顏色")
print("   - 修改 ELECTRODE_BASE_SETTINGS 改變個別電極屬性")
print("   - 修改 MULTI_SPHERE_SETTINGS 添加多圓球效果")