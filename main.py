from protocol import GraphicalProtocol
from image_generator import generate_matrix_image
from decoder import Decoder

def main():
    mode = input("Do you want to encode or decode? (e/d): ").lower()
    
    if mode == 'e':
        # Encoding mode
        message = input("Enter a message: ")
        try:
            protocol = GraphicalProtocol(message, matrix_size=21)
            protocol.encode_message()
            matrix = protocol.get_matrix()
            color_map = protocol.get_color_map()
            generate_matrix_image(matrix, color_map, output_file='matrix.png', logo_path='logo.png')
            print("Matrix image generated as 'matrix.png'")
        except ValueError as e:
            print(f"Error: {e}")
    elif mode == 'd':
        # Decoding mode
        filename = input("Enter the filename of the image to decode (e.g., input.png): ")
        try:
            decoder = Decoder()
            decoded_text = decoder.decode(filename)
            print(f"Decoded message: {decoded_text}")
        except Exception as e:
            print(f"Error during decoding: {e}")
    else:
        print("Invalid mode. Please choose 'e' to encode or 'd' to decode.")

if __name__ == "__main__":
    main()