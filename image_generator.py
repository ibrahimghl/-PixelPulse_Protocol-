from PIL import Image, ImageDraw
import numpy as np

def generate_matrix_image(matrix, color_map, output_file='matrix.png', logo_path='logo.png'):
    size = matrix.shape[0]
    cell_size = 20  # Pixels per cell
    img_size = size * cell_size
    image = Image.new('RGB', (img_size, img_size), 'white')
    draw = ImageDraw.Draw(image)

    # Draw circles centered in each cell
    radius = 9  # Radius of the circle (diameter = 18 pixels)
    for i in range(size):
        for j in range(size):
            center_x = j * cell_size + cell_size // 2
            center_y = i * cell_size + cell_size // 2
            x0 = center_x - radius
            y0 = center_y - radius
            x1 = center_x + radius
            y1 = center_y + radius
            color_idx = matrix[i, j]
            color = color_map[list(color_map.keys())[color_idx]]
            draw.ellipse([(x0, y0), (x1, y1)], fill=color)
            drawn_color = image.getpixel((center_x, center_y))[:3]
            print(f"Cell ({i}, {j}): Expected color = {color}, Drawn color at center = {drawn_color}")

    # Embed logo
    logo_size = 5 * cell_size  # 5x5 cells
    try:
        logo = Image.open(logo_path).resize((logo_size, logo_size), Image.Resampling.LANCZOS)
        logo_pos = ((img_size - logo_size) // 2, (img_size - logo_size) // 2)
        image.paste(logo, logo_pos, logo if logo.mode == 'RGBA' else None)
    except FileNotFoundError:
        print(f"Logo file '{logo_path}' not found. Skipping logo embedding.")

    image.save(output_file)