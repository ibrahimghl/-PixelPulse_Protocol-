def text_to_binary(text):
    """Convert text to binary string."""
    binary = ''.join(format(ord(c), '08b') for c in text)
    return binary

def binary_to_text(binary_data):
    """Convert binary string to text."""
    # Ensure the binary string length is a multiple of 8
    padding = (8 - (len(binary_data) % 8)) % 8
    binary_data += '0' * padding
    
    text = ''
    for i in range(0, len(binary_data), 8):
        byte = binary_data[i:i+8]
        if len(byte) == 8:
            char_code = int(byte, 2)
            text += chr(char_code)
    return text