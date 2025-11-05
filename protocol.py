import numpy as np
from hamming import encode_hamming
from utils import text_to_binary

class GraphicalProtocol:
    def __init__(self, message, matrix_size=21):
        self.message = message
        self.matrix_size = matrix_size
        self.colors = {0: 'Red', 1: 'Green', 2: 'Blue', 3: 'Black', 4: 'Yellow'}
        self.color_map = {
            'Red': (255, 0, 0),
            'Green': (0, 255, 0),
            'Blue': (0, 0, 255),
            'Black': (0, 0, 0),
            'Yellow': (255, 255, 0)
        }
        self.matrix = np.zeros((matrix_size, matrix_size), dtype=int)
        self.cell_bits = 2  # Each triangle encodes 2 bits

    def encode_message(self):
        # Convert message to binary
        binary = text_to_binary(self.message)
        # Apply Hamming code
        block_size = 4  # 4 data bits per Hamming block
        hamming_bits = []
        for i in range(0, len(binary), block_size):
            block = binary[i:i+block_size].ljust(block_size, '0')
            hamming_bits.extend(encode_hamming([int(b) for b in block]))
        # Calculate required cells
        total_bits = len(hamming_bits) + 10  # 5 bits for size + 5 bits for length
        required_cells = (total_bits + self.cell_bits - 1) // self.cell_bits
        if required_cells > (self.matrix_size - 2) ** 2 - 25:  # Account for logo area
            raise ValueError("Message too long for matrix size")
        # Place protocol-specific data
        self._place_markers()
        self._place_size_info()
        self._place_length_info(len(self.message))
        self._place_color_calibration()
        # Place message data
        self._place_message_data(hamming_bits)

    def _place_markers(self):
        # Corner markers (Yellow triangles) in three corners
        corners = [(0, 0), (0, self.matrix_size-1), (self.matrix_size-1, 0)]  # Top-left, Top-right, Bottom-left
        for x, y in corners:
            self.matrix[x, y] = 4  # Yellow

    def _place_size_info(self):
        # Encode matrix size in top row (binary as colors, 5 bits)
        size_bits = format(self.matrix_size, '08b')[-5:]  # Take last 5 bits (e.g., 21 = 10101)
        print(f"Encoding matrix size {self.matrix_size} as bits: {size_bits}")
        for i, bit in enumerate(size_bits):
            self.matrix[0, i+1] = int(bit)
            print(f"Column {i+1}: Bit = {bit}, Color = {'Green' if bit == '1' else 'Red'}")

    def _place_length_info(self, length):
        # Encode message length in top row (5 bits)
        length_bits = format(length, '08b')[-5:]  # Take last 5 bits
        print(f"Encoding message length {length} as bits: {length_bits}")
        for i, bit in enumerate(length_bits):
            col = i + 6
            self.matrix[0, col] = int(bit)
            print(f"Column {col}: Bit = {bit}, Color = {'Green' if bit == '1' else 'Red'}")

    def _place_color_calibration(self):
        # Place color references in top row
        for i, color_idx in enumerate([0, 1, 2, 3]):  # Red, Green, Blue, Black
            self.matrix[0, i+11] = color_idx  # Start at column 11

    def _place_message_data(self, bits):
        bit_idx = 0
        logo_area = range(self.matrix_size//2 - 2, self.matrix_size//2 + 3)
        for i in range(1, self.matrix_size-1):
            for j in range(1, self.matrix_size-1):
                if i in logo_area and j in logo_area:
                    continue
                if bit_idx < len(bits):
                    # Take next 2 bits
                    pair = bits[bit_idx:bit_idx+2]
                    if len(pair) == 1:
                        pair.append(0)
                    value = pair[0] * 2 + pair[1]
                    self.matrix[i, j] = value
                    bit_idx += 2

    def get_matrix(self):
        return self.matrix

    def get_color_map(self):
        return self.color_map