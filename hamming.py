def encode_hamming(data_bits):
    # Hamming code for 4 data bits (7-bit codeword)
    if len(data_bits) != 4:
        data_bits.extend([0] * (4 - len(data_bits)))
    d1, d2, d3, d4 = data_bits
    p1 = d1 ^ d2 ^ d4
    p2 = d1 ^ d3 ^ d4
    p3 = d2 ^ d3 ^ d4
    return [p1, p2, d1, p3, d2, d3, d4]

def decode_hamming(codeword):
    # Decode Hamming (7,4) code, correcting up to one error
    if len(codeword) != 7:
        raise ValueError("Hamming codeword must be 7 bits long")
    
    p1, p2, d1, p3, d2, d3, d4 = codeword
    
    # Calculate syndrome bits
    s1 = (p1 + d1 + d2 + d4) % 2  # Check parity bit 1
    s2 = (p2 + d1 + d3 + d4) % 2  # Check parity bit 2
    s3 = (p3 + d2 + d3 + d4) % 2  # Check parity bit 3
    
    # Syndrome indicates the position of the error (if any)
    syndrome = s3 * 4 + s2 * 2 + s1
    if syndrome != 0:
        # Correct the bit at the syndrome position (1-based index, adjust to 0-based)
        error_pos = syndrome - 1
        if 0 <= error_pos < 7:
            codeword[error_pos] = 1 - codeword[error_pos]  # Flip the erroneous bit
    
    # Extract data bits (d1, d2, d3, d4)
    return [codeword[2], codeword[4], codeword[5], codeword[6]]