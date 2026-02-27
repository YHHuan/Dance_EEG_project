from PIL import Image, ImageDraw, ImageFont
import os

# Define the labels again to ensure consistency
evaluations = ['Dance_move_order', 'sense_of_rhythm', 'gazing', 'Timing', 'Spacing']
bands = ['alpha', 'gamma']
performance_timings = ['W4', 'W15', 'W15-W4']
conditions = ['Photo', 'Video', 'EC']

# Input directory for individual plots
input_dir = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\Coherence_dance_correlation\\plots'

# Output directory for combined plots
combined_output_dir = 'C:\\Users\\micha\\Downloads\\my_research\\dance\\Coherence_dance_correlation\\combined_plots'
os.makedirs(combined_output_dir, exist_ok=True)

# Function to combine images side by side with a title
def combine_images_with_title(images, title, output_path):
    widths, heights = zip(*(i.size for i in images))
    total_width = sum(widths)
    max_height = max(heights)

    # Create a new image with space for the title
    title_height = 50
    combined_image = Image.new('RGB', (total_width, max_height + title_height), (255, 255, 255))
    draw = ImageDraw.Draw(combined_image)

    # Set the font size
    font_size = 30
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except IOError:
        font = ImageFont.load_default()

    # Draw the title on the new image
    text_x = total_width // 2
    draw.text((text_x, (title_height - font_size) // 2), title, fill="black", font=font, anchor="mm")

    # Paste the images below the title
    x_offset = 0
    for im in images:
        combined_image.paste(im, (x_offset, title_height))
        x_offset += im.width

    combined_image.save(output_path)

# Loop through each combination and generate combined plots
for evaluation in evaluations:
    for band in bands:
        for condition in conditions:
            image_paths = []
            for performance_timing in performance_timings:
                image_filename = f"{band.capitalize()}_{evaluation}_{performance_timing}_{condition}.png"
                image_path = os.path.join(input_dir, image_filename)
                if os.path.exists(image_path):
                    image_paths.append(image_path)

            if len(image_paths) == 3:  # Ensure all three images are available
                images = [Image.open(img_path) for img_path in image_paths]
                combined_title = f"{band.capitalize()} Band Coherence: {evaluation}, {condition}"
                combined_filename = f"{band.capitalize()}_{evaluation}_{condition}_combined.png"
                combined_image_path = os.path.join(combined_output_dir, combined_filename)
                combine_images_with_title(images, combined_title, combined_image_path)
