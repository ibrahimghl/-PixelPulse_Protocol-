from PIL import Image
import numpy as np
from hamming import decode_hamming
from utils import binary_to_text

class Decoder:
    def __init__(self):
        self.matrix_size = 21
        self.cell_size = None  # Will be calculated dynamically
        self.color_map = {
            (255, 0, 0): 0,    # Red: 00
            (0, 255, 0): 1,    # Green: 01
            (0, 0, 255): 2,    # Blue: 10
            (0, 0, 0): 3,      # Black: 11
            (255, 255, 0): 4   # Yellow (for markers)
        }
        self.adjusted_color_map = None

    def get_closest_color(self, rgb):
        """Find the closest color value based on RGB values with tolerance."""
        if rgb == (255, 255, 255):
            print("Warning: White pixel detected, defaulting to 0 (Red)")
            return 0  # Default to Red if white is detected (background)
        
        min_dist = float('inf')
        closest_value = 0
        color_map_to_use = self.adjusted_color_map or self.color_map
        for color_rgb, value in color_map_to_use.items():
            dist = sum((c1 - c2) ** 2 for c1, c2 in zip(rgb, color_rgb)) ** 0.5
            if dist < min_dist:
                min_dist = dist
                closest_value = value
        return closest_value

    def read_cell(self, img, row, col):
        """Read the average color value of a small region at (row, col)."""
        center_x = int(col * self.cell_size + self.cell_size / 2)
        center_y = int(row * self.cell_size + self.cell_size / 2)
        
        # Read a 3x3 region around the center to mitigate resizing effects
        region_size = max(1, int(self.cell_size / 10))  # Adjust region size based on cell size
        pixels = []
        for dy in range(-region_size, region_size + 1):
            for dx in range(-region_size, region_size + 1):
                x = center_x + dx
                y = center_y + dy
                if 0 <= x < img.width and 0 <= y < img.height:
                    pixel = img.getpixel((x, y))[:3]
                    pixels.append(pixel)
        
        if not pixels:
            print(f"Warning: No pixels found for cell ({row}, {col}), defaulting to 0 (Red)")
            return 0
        
        # Compute average RGB of the region
        avg_rgb = tuple(
            int(sum(channel) / len(pixels))
            for channel in zip(*pixels)
        )
        value = self.get_closest_color(avg_rgb)
        print(f"Cell ({row}, {col}): Average RGB = {avg_rgb}, Value = {value}")
        return value

    def adjust_color_map(self, img):
        """Adjust color map using calibration strip (columns 11-14)."""
        print("Adjusting color map using calibration strip:")
        self.adjusted_color_map = {}
        expected_colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (0, 0, 0)]  # Red, Green, Blue, Black
        calibration_successful = True
        for col, expected_rgb in enumerate(expected_colors, start=11):
            rgb = img.getpixel((int(col * self.cell_size + self.cell_size / 2), int(self.cell_size / 2)))[:3]
            print(f"Calibration cell (0, {col}): Expected RGB = {expected_rgb}, Read RGB = {rgb}")
            if rgb == expected_rgb:
                self.adjusted_color_map[rgb] = self.color_map[expected_rgb]
            else:
                print(f"Warning: Calibration mismatch at column {col}, keeping default color map.")
                calibration_successful = False
                break

        if not calibration_successful:
            self.adjusted_color_map = None
        else:
            self.adjusted_color_map[(255, 255, 0)] = 4

        if self.adjusted_color_map is None:
            print("Using default color map due to calibration failure.")
        else:
            print(f"Adjusted color map: {self.adjusted_color_map}")

    def correct_orientation(self, img):
        """Detect and correct the orientation of the image using three corner markers."""
        corners = [
            (0, 0),                    # Top-left
            (0, self.matrix_size-1),   # Top-right
            (self.matrix_size-1, 0),   # Bottom-left
            (self.matrix_size-1, self.matrix_size-1)  # Bottom-right (no marker)
        ]

        marker_positions = []
        for row, col in corners:
            value = self.read_cell(img, row, col)
            if value == 4:  # Yellow marker
                marker_positions.append((row, col))

        if len(marker_positions) != 3:
            print(f"Warning: Expected 3 yellow markers, found {len(marker_positions)}. Assuming no rotation.")
            return img

        marker_positions.sort()
        print(f"Yellow markers found at positions: {marker_positions}")

        if marker_positions == [(0, 0), (0, 20), (20, 0)]:
            print("Image orientation: Correct (0°)")
            angle = 0
        elif marker_positions == [(0, 0), (20, 0), (20, 20)]:
            print("Image orientation: Rotated 90° clockwise")
            angle = -90
        elif marker_positions == [(0, 20), (20, 0), (20, 20)]:
            print("Image orientation: Rotated 180°")
            angle = -180
        elif marker_positions == [(0, 20), (0, 0), (20, 20)]:
            print("Image orientation: Rotated 270° clockwise (90° counterclockwise)")
            angle = -270
        else:
            print("Warning: Unexpected marker positions. Assuming no rotation.")
            angle = 0

        if angle != 0:
            print(f"Rotating image by {angle} degrees to correct orientation.")
            img = img.rotate(angle, expand=False, fillcolor='white')
        else:
            print("Image is already in the correct orientation.")

        return img

    def decode(self, filename):
        """Decode the message from the given image file."""
        img = Image.open(filename).convert('RGB')
        width, height = img.size
        
        # Calculate cell_size based on image dimensions
        if width != height:
            raise ValueError(f"Image must be square, got {width}x{height}")
        self.cell_size = width / self.matrix_size
        print(f"Calculated cell_size: {self.cell_size} pixels")

        img = self.correct_orientation(img)
        self.adjust_color_map(img)

        size_bits = ''
        print("Reading matrix size from columns 1-5:")
        for col in range(1, 6):
            value = self.read_cell(img, 0, col)
            size_bits += str(value)
        print(f"Size bits read: {size_bits}")
        matrix_size_read = int(size_bits, 2)
        if matrix_size_read != self.matrix_size:
            raise ValueError(f"Matrix size mismatch: expected {self.matrix_size}, read {matrix_size_read}")

        length_bits = ''
        print("Reading message length from columns 6-10:")
        for col in range(6, 11):
            value = self.read_cell(img, 0, col)
            length_bits += str(value)
        print(f"Length bits read: {length_bits}")
        msg_length = int(length_bits, 2)

        msg_bits = msg_length * 8
        hamming_blocks = (msg_bits + 3) // 4
        total_bits = hamming_blocks * 7

        logo_area = range(self.matrix_size//2 - 2, self.matrix_size//2 + 3)
        bit_idx = 0
        data_bits = []
        for i in range(1, self.matrix_size-1):
            for j in range(1, self.matrix_size-1):
                if i in logo_area and j in logo_area:
                    continue
                if bit_idx < total_bits:
                    value = self.read_cell(img, i, j)
                    if value == 4:
                        continue
                    bits = [int(b) for b in format(value, '02b')]
                    data_bits.extend(bits)
                    bit_idx += 2

        decoded_bits = ''
        for i in range(0, len(data_bits) - 6, 7):
            if i + 7 > len(data_bits):
                break
            block = data_bits[i:i+7]
            decoded_block = decode_hamming(block)
            decoded_bits += ''.join(map(str, decoded_block))

        decoded_text = binary_to_text(decoded_bits[:msg_length * 8])
        return decoded_text