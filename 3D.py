from mayavi import mlab
import pandas as pd
import numpy as np

# --- 1. 參數設定區 (可在此處輕鬆調整圖表內容) ---

# 軸線主標題
AXIS_TITLES = {
    'x': 'Population (X)',
    'y': 'Evaluation (Y)',
    'z': 'Function (Z)'
}

# 軸線標籤
# 順序：由原點向外延伸
X_LABELS = ['Experts', 'Healthy young adults', 'Healthy elderly', 'clinical population']  # Population
Y_LABELS_REVERSED = ['Behavior', 'Resting', 'Task-based']  # Evaluation (previously reversed)
Z_LABELS_REVERSED = ['Physical Fitness', 'Movement Coordination', 'Memory', 'Mood', 'Social']  # Function (previously reversed)

# 標籤顏色 (Mayavi uses RGB values 0-1)
# 順序：對應上方標籤順序
X_COLORS = [(0.083, 0.396, 0.753), (0.129, 0.588, 0.953), (0.392, 0.71, 0.965), (0.733, 0.871, 0.984)]  # Population colors
Y_COLORS_REVERSED = [(1.0, 0.804, 0.824), (0.898, 0.451, 0.451), (0.776, 0.157, 0.157)]  # Evaluation colors
Z_COLORS_REVERSED = [(0.180, 0.490, 0.196), (0.298, 0.686, 0.314), (0.506, 0.780, 0.518), (0.784, 0.902, 0.788)]  # Function colors

# 軸線最大長度
AXIS_LENGTH = 12

# Research Focus (研究重點) settings
FOCUS_POINT_LABEL = 'Research Focus'
# Coordinates defining the boundaries of the research focus box
FOCUS_BOX_RANGES = {
    'x_range': [3 - 0.5, 3 + 0.5],  # Healthy elderly is at x=3, small range around it
    'y_range': [3 - 0.5, 3 + 0.5],  # Task-based is at y=3, small range around it
    'z_range': [1, 5]  # Physical Fitness (Z=1) to Social (Z=5)
}

# --- 2. 文章資料設定 (未來可從 Excel 讀取) ---

# Define the path to the CSV file containing the future paper data
EXCEL_FILE_PATH = 'research_data.csv'

# Create three dictionaries for mapping labels to numerical coordinates
population_map = {label: i + 1 for i, label in enumerate(X_LABELS)}
evaluation_map = {label: i + 1 for i, label in enumerate(Y_LABELS_REVERSED)}
function_map = {label: i + 1 for i, label in enumerate(Z_LABELS_REVERSED)}

# Define a function to get coordinates from labels
def get_coords_from_labels(population_label, evaluation_label, function_label):
    """
    Converts axis feature labels into numerical coordinates.
    """
    try:
        x_coord = population_map[population_label]
        y_coord = evaluation_map[evaluation_label]
        z_coord = function_map[function_label]
        return {'x': x_coord, 'y': y_coord, 'z': z_coord}
    except KeyError as e:
        print(f"Warning: Label '{e.args[0]}' not found in the corresponding axis map.")
        return None

# Read the data from the CSV file into a pandas DataFrame.
try:
    df_future_articles = pd.read_csv(EXCEL_FILE_PATH)
    print(f"Successfully read data from {EXCEL_FILE_PATH}")
except FileNotFoundError:
    print(f"Error: The file '{EXCEL_FILE_PATH}' was not found. Using dummy data for demonstration.")
    # Create dummy data for demonstration
    df_future_articles = pd.DataFrame({
        'Population': ['Experts', 'Healthy young adults', 'Healthy elderly', 'clinical population'],
        'Evaluation': ['Behavior', 'Resting', 'Task-based', 'Behavior'],
        'Function': ['Physical Fitness', 'Memory', 'Social', 'Mood'],
        'influence': [10, 15, 20, 12],
        'name': ['Study A', 'Study B', 'Study C', 'Study D']
    })

# Process the data
article_data_list = []
if not df_future_articles.empty:
    print("\nProcessing data from the file...")
    for index, row in df_future_articles.iterrows():
        if all(col in df_future_articles.columns for col in ['Population', 'Evaluation', 'Function', 'influence', 'name']):
            population_label = row['Population']
            evaluation_label = row['Evaluation']
            function_label = row['Function']
            influence = row['influence']
            name = row['name']

            coords = get_coords_from_labels(population_label, evaluation_label, function_label)

            if coords:
                article_data_list.append({
                    'x': coords['x'],
                    'y': coords['y'],
                    'z': coords['z'],
                    'influence': influence,
                    'name': name
                })

# Update the df_articles DataFrame with the data from the Excel file
df_articles = pd.DataFrame(article_data_list)

if not df_articles.empty:
    print("\nProcessed article data:")
    print(df_articles.head())
else:
    print("\nNo valid article data was loaded from the CSV file.")

# --- 3. 開始繪圖 ---

# Create a new Mayavi figure
fig = mlab.figure(size=(800, 600), bgcolor=(0.1, 0.1, 0.1))  # Dark background

# --- 手動繪製軸線 ---
# X-axis
mlab.plot3d([0, AXIS_LENGTH], [0, 0], [0, 0], color=(1, 1, 1), tube_radius=0.05)
# Y-axis
mlab.plot3d([0, 0], [0, AXIS_LENGTH], [0, 0], color=(1, 1, 1), tube_radius=0.05)
# Z-axis
mlab.plot3d([0, 0], [0, 0], [0, AXIS_LENGTH], color=(1, 1, 1), tube_radius=0.05)

# --- 繪製各軸的標籤和主標題 ---
def add_axis_labels(axis, labels, colors, length, title):
    """輔助函式：在指定軸上添加文字標籤和主標題"""
    for i, (label, color) in enumerate(zip(labels, colors)):
        pos = i + 1  # Use numerical position directly
        if axis == 'x':
            mlab.text3d(pos, 0, 0, label, color=color, scale=0.3)
        elif axis == 'y':
            mlab.text3d(0, pos, 0, label, color=color, scale=0.3)
        elif axis == 'z':
            mlab.text3d(0, 0, pos, label, color=color, scale=0.3)
    
    # Add main title at the end of the axis
    title_color = (1, 0, 0) if axis == 'x' else (0, 1, 0) if axis == 'y' else (0, 0, 1)
    if axis == 'x':
        mlab.text3d(length + 1, 0, 0, title, color=title_color, scale=0.4)
    elif axis == 'y':
        mlab.text3d(0, length + 1, 0, title, color=title_color, scale=0.4)
    elif axis == 'z':
        mlab.text3d(0, 0, length + 1, title, color=title_color, scale=0.4)

add_axis_labels('x', X_LABELS, X_COLORS, AXIS_LENGTH, AXIS_TITLES['x'])
add_axis_labels('y', Y_LABELS_REVERSED, Y_COLORS_REVERSED, AXIS_LENGTH, AXIS_TITLES['y'])
add_axis_labels('z', Z_LABELS_REVERSED, Z_COLORS_REVERSED, AXIS_LENGTH, AXIS_TITLES['z'])

# --- 繪製研究重點 (Research Focus) as a 3D Box ---
# Define the vertices of the box
x_s = FOCUS_BOX_RANGES['x_range'][0]
x_e = FOCUS_BOX_RANGES['x_range'][1]
y_s = FOCUS_BOX_RANGES['y_range'][0]
y_e = FOCUS_BOX_RANGES['y_range'][1]
z_s = FOCUS_BOX_RANGES['z_range'][0]
z_e = FOCUS_BOX_RANGES['z_range'][1]

# Draw box edges using lines
# Bottom face
mlab.plot3d([x_s, x_e], [y_s, y_s], [z_s, z_s], color=(1, 0.84, 0), tube_radius=0.02)
mlab.plot3d([x_e, x_e], [y_s, y_e], [z_s, z_s], color=(1, 0.84, 0), tube_radius=0.02)
mlab.plot3d([x_e, x_s], [y_e, y_e], [z_s, z_s], color=(1, 0.84, 0), tube_radius=0.02)
mlab.plot3d([x_s, x_s], [y_e, y_s], [z_s, z_s], color=(1, 0.84, 0), tube_radius=0.02)

# Top face
mlab.plot3d([x_s, x_e], [y_s, y_s], [z_e, z_e], color=(1, 0.84, 0), tube_radius=0.02)
mlab.plot3d([x_e, x_e], [y_s, y_e], [z_e, z_e], color=(1, 0.84, 0), tube_radius=0.02)
mlab.plot3d([x_e, x_s], [y_e, y_e], [z_e, z_e], color=(1, 0.84, 0), tube_radius=0.02)
mlab.plot3d([x_s, x_s], [y_e, y_s], [z_e, z_e], color=(1, 0.84, 0), tube_radius=0.02)

# Vertical edges
mlab.plot3d([x_s, x_s], [y_s, y_s], [z_s, z_e], color=(1, 0.84, 0), tube_radius=0.02)
mlab.plot3d([x_e, x_e], [y_s, y_s], [z_s, z_e], color=(1, 0.84, 0), tube_radius=0.02)
mlab.plot3d([x_e, x_e], [y_e, y_e], [z_s, z_e], color=(1, 0.84, 0), tube_radius=0.02)
mlab.plot3d([x_s, x_s], [y_e, y_e], [z_s, z_e], color=(1, 0.84, 0), tube_radius=0.02)

# Add semi-transparent mesh for the box
vertices = np.array([
    [x_s, y_s, z_s], [x_e, y_s, z_s], [x_e, y_e, z_s], [x_s, y_e, z_s],
    [x_s, y_s, z_e], [x_e, y_s, z_e], [x_e, y_e, z_e], [x_s, y_e, z_e]
])
triangles = [
    [0, 1, 2], [0, 2, 3],  # Bottom
    [4, 5, 6], [4, 6, 7],  # Top
    [0, 1, 5], [0, 5, 4],  # Front
    [2, 3, 7], [2, 7, 6],  # Back
    [0, 3, 7], [0, 7, 4],  # Left
    [1, 2, 6], [1, 6, 5]   # Right
]
mlab.triangular_mesh(vertices[:, 0], vertices[:, 1], vertices[:, 2], triangles, 
                     color=(1, 0.84, 0), opacity=0.3)

# --- 繪製文章資料點 ---
if not df_articles.empty:
    # Normalize influence values for sphere scaling
    min_size = 0.1
    max_size = 0.5
    normalized_sizes = (df_articles['influence'] - df_articles['influence'].min()) / \
                      (df_articles['influence'].max() - df_articles['influence'].min()) * \
                      (max_size - min_size) + min_size
    
    # Plot spheres for each article
    for idx, row in df_articles.iterrows():
        sphere = mlab.points3d(row['x'], row['y'], row['z'], 
                              scale_factor=normalized_sizes[idx],
                              color=(0.5, 0.5, 0.5),
                              resolution=20)
        # Add labels for articles
        mlab.text3d(row['x'] + 0.2, row['y'] + 0.2, row['z'] + 0.2, 
                   row['name'], scale=0.15, color=(0.8, 0.8, 0.8))
else:
    print("Skipping plotting of article data as df_articles is empty.")

# --- 4. 圖表整體佈局與外觀設定 ---

# Set the camera view
mlab.view(azimuth=45, elevation=60, distance=25, focalpoint=(6, 6, 6))

# Add title
mlab.title('3D 研究領域視覺化圖表', height=0.95, size=0.5, color=(1, 1, 1))

# Configure axes (Mayavi's axes are different from Plotly)
# Remove default axes and grid
mlab.axes(extent=[0, AXIS_LENGTH, 0, AXIS_LENGTH, 0, AXIS_LENGTH], 
          nb_labels=0, line_width=0)

# --- 5. 顯示圖表 ---
print("\nVisualization complete. Close the window when done.")
mlab.show()

# --- Debug Helper Functions ---
def debug_print_data():
    """Print debug information about the data"""
    print("\n=== DEBUG INFORMATION ===")
    print(f"Number of articles loaded: {len(df_articles)}")
    if not df_articles.empty:
        print("\nArticle positions:")
        for idx, row in df_articles.iterrows():
            print(f"  {row['name']}: ({row['x']}, {row['y']}, {row['z']}) - Influence: {row['influence']}")
    print(f"\nFocus box ranges:")
    print(f"  X: {FOCUS_BOX_RANGES['x_range']}")
    print(f"  Y: {FOCUS_BOX_RANGES['y_range']}")
    print(f"  Z: {FOCUS_BOX_RANGES['z_range']}")
    print("========================\n")

# Call debug function
debug_print_data()