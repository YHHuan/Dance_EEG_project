import os
from PIL import Image, ImageDraw, ImageFont

# Define paths
input_path = r"C:\Users\micha\Downloads\my_research\dance\MSE_dance_correlation\Normal_MSE_without_log"
output_path = r"C:\Users\micha\Downloads\my_research\dance\MSE_dance_correlation"

# Define types, conditions, and evaluation names
types = ["photo", "video", "EC"]
conditions = ["Condition A", "Condition B", "Condition C", "Condition D", "Condition E"]
evaluations = ['Dance_move_order', 'sense_of_rhythm', 'gazing', 'Timing', 'Spacing']
file_patterns = ["Pre", "Post", "Post-pre"]

# Function to generate file indices
def generate_file_indices():
    indices = {}
    counter = 1
    for pattern in file_patterns:
        for t in types:
            for i, c in enumerate(conditions):
                indices[f"{pattern}/{t}/{c}"] = counter
                counter += 1
    return indices

file_indices = generate_file_indices()

# Create the output directory if it doesn't exist
if not os.path.exists(output_path):
    os.makedirs(output_path)

# Function to combine images horizontally with a title
def combine_images_with_title(images, title, output_filename):
    widths, heights = zip(*(i.size for i in images))
    total_width = sum(widths)
    max_height = max(heights) + 100  # Adding more space for title
    
    new_img = Image.new('RGB', (total_width, max_height), (255, 255, 255))
    draw = ImageDraw.Draw(new_img)
    try:
        font = ImageFont.truetype("arial.ttf", 64)  # Make title font size bigger
    except IOError:
        font = ImageFont.load_default()
    
    title_bbox = draw.textbbox((0, 0), title, font=font)
    title_width = title_bbox[2] - title_bbox[0]
    title_position = ((total_width - title_width) // 2, 10)
    draw.text(title_position, title, fill="black", font=font)
    
    x_offset = 0
    y_offset = 100  # Offset for the title
    for img in images:
        new_img.paste(img, (x_offset, y_offset))
        x_offset += img.width
        
    new_img.save(output_filename)

# Combine images for each type and condition
for t in types:
    for i, c in enumerate(conditions):
        images = []
        for pattern in file_patterns:
            idx = file_indices[f"{pattern}/{t}/{c}"]
            filename = f"heatmap_{idx}.png"  # Assuming the images are in PNG format
            img_path = os.path.join(input_path, filename)
            if os.path.exists(img_path):
                images.append(Image.open(img_path))
            else:
                print(f"File not found: {img_path}")

        if images:
            title = f"{t} condition {evaluations[i]}"
            output_filename = os.path.join(output_path, f"combined_{t}_{evaluations[i].replace(' ', '_')}.png")
            combine_images_with_title(images, title, output_filename)

print("Image combining complete.")
