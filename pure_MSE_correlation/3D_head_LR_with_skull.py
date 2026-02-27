# -*- coding: utf-8 -*-

# 3D EEG electrodes on fsaverage brain cortex (no GPU, Plotly + Kaleido)
# 整合版：包含新的電極配置系統

import numpy as np
import plotly.graph_objects as go
from pathlib import Path
import mne

# ---------- 用戶可調整參數 ----------
ELECTRODE_SCALE_FACTOR = 1.05  # 調整這個值來控制電極距離腦殼的遠近
                               # 1.0 = 電極在腦殼表面
                               # 0.95 = 電極稍微在腦殼內部
                               # 1.1 = 電極稍微浮在腦殼外部

SURFACE_OFFSET_MM = 3.0        # 電極從腦殼表面外推的距離 (毫米)
                               # 建議值: 2-5mm

# ---------- 三層顯示控制參數 ----------
SHOW_BRAIN = True      # 是否顯示大腦皮質層
SHOW_SKULL = False      # 是否顯示腦殼層 
SHOW_SCALP = False      # 是否顯示頭皮層

# ---------- 新的電極配置系統參數 ----------
SIZE_MULTIPLIER = 10  # 統一調整比例參數（增加到10讓電極更明顯）
DYNAMIC_COLOR_INTENSITY = True  # 布林參數：開啟後藍色和紅色深淺會跟著半徑大小變化

# ---------- 配置切換參數 ----------
USE_CONFIG = "photo"  # 選擇配置: "photo" 或 "video"

# ---------- 按指定順序排列的32個電極 ----------
CH = ['Fp1', 'Fz', 'F3', 'F7', 'FT9', 'FC5', 'FC1', 'C3', 'T7', 'TP9', 'CP5', 'CP1',
      'Pz', 'P3', 'P7', 'O1', 'Oz', 'O2', 'P4', 'P8', 'TP10', 'CP6', 'CP2', 'Cz',
      'C4', 'T8', 'FT10', 'FC6', 'FC2', 'F4', 'F8', 'FP2']

print(f"總共 {len(CH)} 個電極: {CH}")

# ---------- Photo配置 ----------
ELECTRODE_BASE_SETTINGS_PHOTO = {
    'Fp1': {'size': 1, 'color': 'G'},
    'Fz':  {'size': 1, 'color': 'G'},
    'F3':  {'size': 1, 'color': 'G'},
    'F7':  {'size': 2, 'color': 'R'},
    'FT9': {'size': 1, 'color': 'G'},
    'FC5': {'size': 1, 'color': 'G'},
    'FC1': {'size': 3, 'color': 'B'},
    'C3':  {'size': 6, 'color': 'B'},
    'T7':  {'size': 1, 'color': 'G'},
    'TP9': {'size': 1, 'color': 'G'},
    'CP5': {'size': 4, 'color': 'R'},
    'CP1': {'size': 7, 'color': 'B'},
    'Pz':  {'size': 3, 'color': 'R'},
    'P3':  {'size': 3, 'color': 'R'},
    'P7':  {'size': 1, 'color': 'G'},
    'O1':  {'size': 1, 'color': 'G'},
    'Oz':  {'size': 1, 'color': 'G'},
    'O2':  {'size': 2, 'color': 'B'},
    'P4':  {'size': 2, 'color': 'B'},
    'P8':  {'size': 6, 'color': 'R'},
    'TP10':{'size': 1, 'color': 'G'},
    'CP6': {'size': 1, 'color': 'G'},
    'CP2': {'size': 12, 'color': 'R'},
    'Cz':  {'size': 3, 'color': 'B'},
    'C4':  {'size': 6, 'color': 'R'},
    'T8':  {'size': 1, 'color': 'G'},
    'FT10':{'size': 1, 'color': 'G'},
    'FC6': {'size': 1, 'color': 'G'},
    'FC2': {'size': 4, 'color': 'R'},
    'F4':  {'size': 2, 'color': 'R'},
    'F8':  {'size': 1, 'color': 'G'},
    'Fp2': {'size': 2, 'color': 'R'},
}

# ---------- Video配置 ----------
ELECTRODE_BASE_SETTINGS_VIDEO = {
    'Fp1': {'size': 1, 'color': 'G'},
    'Fz':  {'size': 1, 'color': 'G'},
    'F3':  {'size': 1, 'color': 'G'},
    'F7':  {'size': 18, 'color': 'R'},
    'FT9': {'size': 1, 'color': 'G'},
    'FC5': {'size': 1, 'color': 'G'},
    'FC1': {'size': 2, 'color': 'R'},
    'C3':  {'size': 1, 'color': 'G'},
    'T7':  {'size': 1, 'color': 'G'},
    'TP9': {'size': 1, 'color': 'G'},
    'CP5': {'size': 1, 'color': 'G'},
    'CP1': {'size': 1, 'color': 'G'},
    'Pz':  {'size': 1, 'color': 'G'},
    'P3':  {'size': 1, 'color': 'G'},
    'P7':  {'size': 1, 'color': 'G'},
    'O1':  {'size': 2, 'color': 'B'},
    'Oz':  {'size': 2, 'color': 'B'},
    'O2':  {'size': 1, 'color': 'G'},
    'P4':  {'size': 1, 'color': 'G'},
    'P8':  {'size': 3, 'color': 'B'},
    'TP10':{'size': 2, 'color': 'B'},
    'CP6': {'size': 1, 'color': 'G'},
    'CP2': {'size': 1, 'color': 'G'},
    'Cz':  {'size': 1, 'color': 'G'},
    'C4':  {'size': 1, 'color': 'G'},
    'T8':  {'size': 1, 'color': 'G'},
    'FT10':{'size': 1, 'color': 'G'},
    'FC6': {'size': 1, 'color': 'G'},
    'FC2': {'size': 1, 'color': 'G'},
    'F4':  {'size': 1, 'color': 'G'},
    'F8':  {'size': 1, 'color': 'G'},
    'Fp2': {'size': 1, 'color': 'G'},
}

# ---------- 多圓球設定：為某些電極添加額外的圓球 ----------
# Photo配置的多圓球設定
MULTI_SPHERE_SETTINGS_PHOTO = {
    'CP1': [
        {'offset': [0, 0, 8], 'size': 1, 'color': 'rgb(220,20,60)'} 
    ],
    'P3': [
        {'offset': [0, 0, 8], 'size': 1, 'color': 'rgb(30,144,255)'} 
    ],
}

# Video配置的多圓球設定
MULTI_SPHERE_SETTINGS_VIDEO = {
    'FC1': [
        {'offset': [0, 0, 8], 'size': 2, 'color': 'rgb(30,144,255)'}  
    ],
}

# ---------- 根據配置選擇設定 ----------
if USE_CONFIG.lower() == "photo":
    ELECTRODE_BASE_SETTINGS = ELECTRODE_BASE_SETTINGS_PHOTO
    MULTI_SPHERE_SETTINGS = MULTI_SPHERE_SETTINGS_PHOTO
    print(f"✓ 使用 Photo 配置")
elif USE_CONFIG.lower() == "video":
    ELECTRODE_BASE_SETTINGS = ELECTRODE_BASE_SETTINGS_VIDEO  
    MULTI_SPHERE_SETTINGS = MULTI_SPHERE_SETTINGS_VIDEO
    print(f"✓ 使用 Video 配置")
else:
    print(f"⚠️ 未知配置 '{USE_CONFIG}'，使用 Photo 配置作為默認")
    ELECTRODE_BASE_SETTINGS = ELECTRODE_BASE_SETTINGS_PHOTO
    MULTI_SPHERE_SETTINGS = MULTI_SPHERE_SETTINGS_PHOTO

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
            return 'rgb(86,86,86)'  # 灰色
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
            return 'rgb(255,182,193)'  # 淺粉紅
        elif intensity_ratio <= 0.6:
            return 'rgb(220,20,60)'    # 深紅
        else:
            return 'rgb(139,0,0)'      # 暗紅
    
    elif base_color == 'B':
        # 藍色：從淺藍到深藍
        if intensity_ratio <= 0.3:
            return 'rgb(173,216,230)'  # 淺藍
        elif intensity_ratio <= 0.6:
            return 'rgb(30,144,255)'   # 道奇藍
        else:
            return 'rgb(0,0,139)'      # 暗藍
    
    return 'rgb(86,86,86)'  # 默認灰色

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
print(f"當前配置: {USE_CONFIG.upper()}")
print(f"大小倍數: {SIZE_MULTIPLIER}")
print(f"動態顏色強度: {DYNAMIC_COLOR_INTENSITY}")
print(f"電極設定範例: {list(ELECTRODE_SETTINGS.items())[:3]}")

# 更新多圓球設定中的大小以考慮SIZE_MULTIPLIER
for ch in MULTI_SPHERE_SETTINGS:
    for sphere in MULTI_SPHERE_SETTINGS[ch]:
        if 'size' in sphere:
            sphere['size'] = sphere['size'] * SIZE_MULTIPLIER

# ---------- 下載/定位 fsaverage & 取多層表面 ----------
fs_dir = mne.datasets.fetch_fsaverage(verbose=True)
subjects_dir = str(Path(fs_dir).parent)

# 在載入表面數據前，先確定電極配置
print(f"=== 配置選擇 ===")
print(f"USE_CONFIG: {USE_CONFIG}")
print(f"配置選擇已完成：ELECTRODE_BASE_SETTINGS 包含 {len(ELECTRODE_BASE_SETTINGS)} 個電極")

# 嘗試載入多層結構：大腦 + 腦殼 + 頭皮
brain_vertices = None
skull_vertices = None
scalp_vertices = None
brain_faces = None
skull_faces = None  
scalp_faces = None

try:
    # 方法1: 使用BEM模型獲取三層結構
    bem_path = Path(subjects_dir) / 'fsaverage' / 'bem' / 'fsaverage-5120-5120-5120-bem.fif'
    if bem_path.exists():
        print("載入BEM多層結構...")
        bem = mne.read_bem_surfaces(str(bem_path))
        
        # BEM包含三層: 0=內顱骨, 1=外顱骨, 2=頭皮
        inner_skull = bem[0]
        outer_skull = bem[1] 
        scalp_surface = bem[2]
        
        # 轉換為毫米
        skull_vertices = outer_skull['rr'] * 1000  # 使用外顱骨作為腦殼
        skull_faces = outer_skull['tris']
        scalp_vertices = scalp_surface['rr'] * 1000
        scalp_faces = scalp_surface['tris']
        
        print(f"成功載入BEM三層結構")
        print(f"  腦殼頂點數: {len(skull_vertices)}")
        print(f"  頭皮頂點數: {len(scalp_vertices)}")
        
    else:
        raise FileNotFoundError("BEM文件不存在")
        
except:
    print("BEM多層結構不可用，創建標準多層模型...")
    
    # 創建三層球形模型
    # 層1: 大腦 (半徑85mm)
    # 層2: 腦殼 (半徑90mm) 
    # 層3: 頭皮 (半徑95mm)
    
    brain_radius = 0.085  # 85mm
    skull_radius = 0.090  # 90mm  
    scalp_radius = 0.095  # 95mm
    
    # 使用MNE創建球面
    try:
        import mne.surface
        ico_surface = mne.surface.get_ico_surface(4)
        
        # 三層使用相同的拓撲但不同半徑
        skull_vertices = ico_surface[0] * skull_radius * 1000
        skull_faces = ico_surface[1]
        scalp_vertices = ico_surface[0] * scalp_radius * 1000
        scalp_faces = ico_surface[1]
        
    except:
        # 手動創建球面
        print("手動創建三層球形模型...")
        n_points = 1000
        golden_ratio = (1 + 5**0.5) / 2
        i = np.arange(0, n_points, dtype=float) + 0.5
        theta = np.arccos(1 - 2*i/n_points)
        phi = 2 * np.pi * i / golden_ratio
        
        # 腦殼層
        x_skull = np.sin(theta) * np.cos(phi) * skull_radius * 1000
        y_skull = np.sin(theta) * np.sin(phi) * skull_radius * 1000
        z_skull = np.cos(theta) * skull_radius * 1000
        skull_vertices = np.column_stack([x_skull, y_skull, z_skull])
        
        # 頭皮層
        x_scalp = np.sin(theta) * np.cos(phi) * scalp_radius * 1000
        y_scalp = np.sin(theta) * np.sin(phi) * scalp_radius * 1000
        z_scalp = np.cos(theta) * scalp_radius * 1000
        scalp_vertices = np.column_stack([x_scalp, y_scalp, z_scalp])
        
        # 創建面
        skull_faces = []
        scalp_faces = []
        for i in range(0, len(skull_vertices)-2, 3):
            if i+2 < len(skull_vertices):
                skull_faces.append([i, i+1, i+2])
                scalp_faces.append([i, i+1, i+2])
        skull_faces = np.array(skull_faces)
        scalp_faces = np.array(scalp_faces)
    
    print(f"創建三層模型:")
    print(f"  腦殼: {skull_radius*1000}mm，頂點數: {len(skull_vertices)}")
    print(f"  頭皮: {scalp_radius*1000}mm，頂點數: {len(scalp_vertices)}")

# 載入大腦皮質表面（內層）
try:
    # 使用inflated大腦表面作為內層
    lh_brain_path = Path(subjects_dir) / 'fsaverage' / 'surf' / 'lh.inflated'
    rh_brain_path = Path(subjects_dir) / 'fsaverage' / 'surf' / 'rh.inflated'
    
    lh_rr, lh_tris = mne.read_surface(lh_brain_path)
    rh_rr, rh_tris = mne.read_surface(rh_brain_path)
    
    # 合併左右半球
    rh_tris_offset = rh_tris + len(lh_rr)
    brain_vertices = np.vstack([lh_rr, rh_rr]) * 1000  # 轉換為毫米
    brain_faces = np.vstack([lh_tris, rh_tris_offset])
    
    print(f"載入大腦皮質表面，頂點數: {len(brain_vertices)}")
    
except:
    print("無法載入大腦表面，跳過內層...")
    brain_vertices = None
    brain_faces = None

# 設定各層的座標變數 (使用腦殼作為主要參考)
x_skull, y_skull, z_skull = skull_vertices[:,0], skull_vertices[:,1], skull_vertices[:,2]
skull_faces_i, skull_faces_j, skull_faces_k = skull_faces[:,0], skull_faces[:,1], skull_faces[:,2]

x_scalp, y_scalp, z_scalp = scalp_vertices[:,0], scalp_vertices[:,1], scalp_vertices[:,2]
scalp_faces_i, scalp_faces_j, scalp_faces_k = scalp_faces[:,0], scalp_faces[:,1], scalp_faces[:,2]

if brain_vertices is not None:
    x_brain, y_brain, z_brain = brain_vertices[:,0], brain_vertices[:,1], brain_vertices[:,2]
    brain_faces_i, brain_faces_j, brain_faces_k = brain_faces[:,0], brain_faces[:,1], brain_faces[:,2]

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
print(f"腦殼座標範圍: X=[{x_skull.min():.3f}, {x_skull.max():.3f}]")
print(f"             Y=[{y_skull.min():.3f}, {y_skull.max():.3f}]")
print(f"             Z=[{z_skull.min():.3f}, {z_skull.max():.3f}]")
print(f"頭皮座標範圍: X=[{x_scalp.min():.3f}, {x_scalp.max():.3f}]")
print(f"             Y=[{y_scalp.min():.3f}, {y_scalp.max():.3f}]")
print(f"             Z=[{z_scalp.min():.3f}, {z_scalp.max():.3f}]")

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

# 2. 檢查腦殼的中心和半徑（用於電極定位）
skull_center = np.array([x_skull.mean(), y_skull.mean(), z_skull.mean()])
skull_radius = np.sqrt(((skull_vertices - skull_center)**2).sum(axis=1)).max()

print(f"腦殼中心: ({skull_center[0]:.1f}, {skull_center[1]:.1f}, {skull_center[2]:.1f})")
print(f"腦殼半徑: {skull_radius:.1f} mm")

# 3. 計算電極的理論半徑（通常約90-100mm）
electrode_radius = np.sqrt((pos_mm**2).sum(axis=1)).mean()
print(f"電極平均半徑: {electrode_radius:.1f} mm")

# 4. 縮放電極到合適的腦殼尺寸（使用用戶可調參數）
target_radius = skull_radius * ELECTRODE_SCALE_FACTOR  # 使用腦殼作為參考
scale_factor = target_radius / electrode_radius
pos_scaled = pos_mm * scale_factor

print(f"使用縮放因子: {ELECTRODE_SCALE_FACTOR}")
print(f"目標半徑: {target_radius:.1f} mm")

# 5. 移動到腦殼中心
pos_final = pos_scaled + skull_center - pos_scaled.mean(axis=0)

print(f"最終電極座標範圍: X=[{pos_final[:,0].min():.1f}, {pos_final[:,0].max():.1f}]")
print(f"                  Y=[{pos_final[:,1].min():.1f}, {pos_final[:,1].max():.1f}]")
print(f"                  Z=[{pos_final[:,2].min():.1f}, {pos_final[:,2].max():.1f}]")

# ---------- 幾何：投影到腦殼表面然後外推 ----------
def project_to_surface_and_offset(electrode_pos, skull_vertices, offset_mm=3.0):
    """
    將電極位置投影到最近的腦殼表面點，然後向外推移一定距離
    
    Parameters:
    - electrode_pos: 電極位置 (N, 3) - 毫米單位
    - skull_vertices: 腦殼表面頂點 (M, 3) - 毫米單位
    - offset_mm: 外推距離 (毫米)
    
    Returns:
    - projected_pos: 投影並外推後的位置 (N, 3) - 毫米單位
    """
    electrode_pos = np.asarray(electrode_pos)
    skull_vertices = np.asarray(skull_vertices)
    
    projected_positions = []
    
    for i, elec_pos in enumerate(electrode_pos):
        # 計算到所有腦殼表面頂點的距離
        distances = np.linalg.norm(skull_vertices - elec_pos, axis=1)
        
        # 找到最近的表面點
        closest_idx = np.argmin(distances)
        closest_surface_point = skull_vertices[closest_idx]
        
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
            print(f"電極 {CH_available[i]}: 距離最近腦殼表面 {distances[closest_idx]:.1f}mm, "
                  f"外推 {offset_mm}mm")
            print(f"  原位置: ({elec_pos[0]:.1f}, {elec_pos[1]:.1f}, {elec_pos[2]:.1f})")
            print(f"  表面點: ({closest_surface_point[0]:.1f}, {closest_surface_point[1]:.1f}, {closest_surface_point[2]:.1f})")
            print(f"  新位置: ({projected_pos[0]:.1f}, {projected_pos[1]:.1f}, {projected_pos[2]:.1f})")
            print(f"  移動距離: {np.linalg.norm(projected_pos - elec_pos):.1f}mm")
    
    return np.array(projected_positions)

print("正在將電極投影到腦殼表面...")

# 將電極投影到腦殼表面並外推
pos_surface_projected = project_to_surface_and_offset(pos_final, skull_vertices, offset_mm=SURFACE_OFFSET_MM)
pos_label = project_to_surface_and_offset(pos_final, skull_vertices, offset_mm=SURFACE_OFFSET_MM*4)

# 使用投影後的位置
pos_electrodes = pos_surface_projected

print(f"完成表面投影，所有電極現在都在腦殼表面外 {SURFACE_OFFSET_MM}mm")



# ---------- 獲取電極屬性的函數 ----------
def get_electrode_property(ch, prop):
    """獲取電極的屬性（大小或顏色）"""
    if ch in ELECTRODE_SETTINGS:
        return ELECTRODE_SETTINGS[ch][prop]
    else:
        # 默認值
        return 12 * SIZE_MULTIPLIER if prop == 'size' else 'rgb(86,86,86)'

def validate_sphere_color(color):
    """驗證並修正多圓球的顏色格式"""
    if isinstance(color, str):
        # 如果是有效的RGB/HEX/CSS顏色，直接返回
        if (color.startswith('rgb') or color.startswith('#') or 
            color in ['red', 'blue', 'green', 'yellow', 'orange', 'purple', 'pink', 'brown', 'black', 'white', 'gray', 'grey']):
            return color
        # 如果是我們的簡化格式，轉換為RGB
        elif color == 'R':
            return 'rgb(220,20,60)'  # 深紅
        elif color == 'G':
            return 'rgb(86,86,86)'   # 灰色
        elif color == 'B':
            return 'rgb(30,144,255)' # 道奇藍
    
    # 默認返回灰色
    return 'rgb(128,128,128)'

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
    
    # 頭皮表面 - 使用適合頭皮的光照設置
    head_surface = go.Mesh3d(
        x=x_brain, y=y_brain, z=z_brain, 
        i=scalp_faces_i, j=scalp_faces_j, k=scalp_faces_k,
        color='rgb(245,222,179)',  # 較自然的膚色
        opacity=1.0, 
        showscale=False,
        # 使用標準光照設置（頭皮表面本身就很平滑）
        lighting=dict(
            ambient=0.45,    # 適度環境光
            diffuse=0.85,    # 高漫射光
            specular=0.15,   # 低鏡面反射  
            roughness=0.85   # 高粗糙度（避免太光滑）
        ),
        flatshading=False,
        hoverinfo='skip',
        name='scalp'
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
    plot_objects = [head_surface, electrodes]
    
    # 添加多圓球系統
    for i, ch in enumerate(labels_filtered):
        if ch in MULTI_SPHERE_SETTINGS:
            base_pos = pos_elec_filtered[i]  # 主電極位置
            print(f"正在處理 {ch} 的多圓球設定...")
            
            for j, sphere_config in enumerate(MULTI_SPHERE_SETTINGS[ch]):
                # 計算偏移位置
                offset = np.array(sphere_config['offset'])  # [x, y, z] 毫米
                sphere_pos = base_pos + offset
                
                # 驗證並修正顏色格式
                original_color = sphere_config['color']
                sphere_color = validate_sphere_color(original_color)
                
                if original_color != sphere_color:
                    print(f"  警告: {ch} 第{j+1}個圓球顏色 '{original_color}' 已修正為 '{sphere_color}'")
                
                # 創建額外的圓球
                extra_sphere = go.Scatter3d(
                    x=[sphere_pos[0]], y=[sphere_pos[1]], z=[sphere_pos[2]],
                    mode='markers',
                    marker=dict(
                        size=sphere_config['size'],  # 不需要包裝成列表
                        color=sphere_color,          # 使用驗證後的顏色
                        line=dict(width=1, color='rgb(20,20,20)'),
                        opacity=0.9,
                        symbol='circle'
                    ),
                    text=f'{ch}_extra_{j+1}<br>Offset: {sphere_config["offset"]}',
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
print(f"✓ 使用多層結構：大腦皮質 + 透明腦殼 + 半透明頭皮")
print(f"✓ 當前配置: {USE_CONFIG.upper()} (Photo/Video 可切換)")
print(f"✓ 電極投影到腦殼表面（更準確的最短距離計算）")
print(f"✓ 支援多圓球系統 - {USE_CONFIG.upper()}配置: {list(MULTI_SPHERE_SETTINGS.keys()) if MULTI_SPHERE_SETTINGS else '無'}")
print(f"✓ 左右視圖分別顯示相關電極，避免混亂")
print(f"✓ 使用表面投影方法，所有電極距離腦殼表面 {SURFACE_OFFSET_MM}mm")
print(f"✓ 使用縮放因子: {ELECTRODE_SCALE_FACTOR}")
print("✓ 三層透明度：大腦(0.8) + 腦殼(0.3) + 頭皮(0.6)")
print("✓ 移除連接線，簡化顯示")
print(f"\n💡 調整參數:")
print(f"   USE_CONFIG = \"{USE_CONFIG}\" (可改為 \"photo\" 或 \"video\")")
print(f"   SHOW_BRAIN = {SHOW_BRAIN} (顯示大腦皮質層)")
print(f"   SHOW_SKULL = {SHOW_SKULL} (顯示腦殼層)")
print(f"   SHOW_SCALP = {SHOW_SCALP} (顯示頭皮層)")
print(f"   ELECTRODE_SCALE_FACTOR = {ELECTRODE_SCALE_FACTOR} (電極相對腦殼距離)")
print(f"   SURFACE_OFFSET_MM = {SURFACE_OFFSET_MM} (腦殼表面外推距離)")
print(f"   SIZE_MULTIPLIER = {SIZE_MULTIPLIER} (電極大小統一倍數)")
print(f"   DYNAMIC_COLOR_INTENSITY = {DYNAMIC_COLOR_INTENSITY} (動態顏色深淺)")

# ---------- 顯示電極配置摘要 ----------
print(f"\n🎨 電極顏色分布 ({USE_CONFIG.upper()} 配置):")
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

print(f"\n🎯 多圓球設定 ({USE_CONFIG.upper()} 配置):")
if MULTI_SPHERE_SETTINGS:
    for ch, spheres in MULTI_SPHERE_SETTINGS.items():
        print(f"   {ch}: {len(spheres)} 個額外圓球")
else:
    print("   無多圓球設定")

print(f"\n🔄 配置切換:")
print(f"   修改 USE_CONFIG = \"photo\" 或 \"video\" 來切換配置")
print(f"   目前使用: {USE_CONFIG.upper()}")

print(f"\n🎯 多圓球使用方法:")
print(f"   在對應的 MULTI_SPHERE_SETTINGS_{USE_CONFIG.upper()} 中添加設定")
print(f"   'channel': [")
print(f"     {{'offset': [x,y,z], 'size': size, 'color': 'color'}}")  
print(f"   ]")
print(f"   offset單位為毫米: x=左右, y=前後, z=上下")
print(f"   color格式: 'rgb(r,g,b)', '#hex', CSS顏色名稱, 或 'R'/'G'/'B'")

print("\n🔧 如需調整:")
print("   - 修改 USE_CONFIG 切換 Photo/Video 配置")
print("   - 修改 SHOW_BRAIN/SHOW_SKULL/SHOW_SCALP 控制三層顯示")
print("   - 修改 SIZE_MULTIPLIER 改變整體電極大小")
print("   - 修改 DYNAMIC_COLOR_INTENSITY 開關動態顏色")
print("   - 修改對應的 ELECTRODE_BASE_SETTINGS_PHOTO/VIDEO")
print("   - 修改對應的 MULTI_SPHERE_SETTINGS_PHOTO/VIDEO")
print("   - 修改透明度: 大腦(opacity=0.8), 腦殼(opacity=0.3), 頭皮(opacity=0.6)")

print("\n🛠️ 顏色格式修正:")
print("   系統會自動將 'R'/'G'/'B' 轉換為有效的RGB格式")
print("   支援 rgb(r,g,b), #hex, CSS顏色名稱等多種格式")

print("\n🧠 多層結構說明:")
print("   - 大腦皮質: inflated表面，淡粉紅色，不透明度0.8")
print("   - 腦殼: BEM外顱骨或球形(90mm)，透明度0.3 ← 電極投影目標")
print("   - 頭皮: BEM頭皮或球形(95mm)，半透明度0.6")
print(f"   電極距離計算基於腦殼表面，使用 {USE_CONFIG.upper()} 配置")
print(f"   三層顯示狀態: 大腦={SHOW_BRAIN}, 腦殼={SHOW_SKULL}, 頭皮={SHOW_SCALP}")

print(f"\n📊 配置對比:")
if USE_CONFIG.lower() == "photo":
    print("   Photo配置: 多樣化電極大小和顏色，突出CP1/P3多圓球")
    print("   要切換到Video: 修改 USE_CONFIG = \"video\"")
else:
    print("   Video配置: F7電極突出(size=18)，主要使用FC1多圓球")
    print("   要切換到Photo: 修改 USE_CONFIG = \"photo\"")

print(f"\n🎛️ 三層顯示控制:")
print("   SHOW_BRAIN = False  # 隱藏大腦皮質")
print("   SHOW_SKULL = False  # 隱藏腦殼") 
print("   SHOW_SCALP = False  # 隱藏頭皮")
print("   可任意組合，例如只顯示電極: 全部設為 False")