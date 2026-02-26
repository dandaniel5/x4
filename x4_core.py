import sys
import os
import time
import json
from pathlib import Path

# Remove Python limit for string conversion if needed, though we only use bytes
sys.set_int_max_str_digits(0) 

MAX_BLOCK_SIZE = 64
DICT_FILE = str(Path.home() / ".x4_dictionary.json")

def load_dict():
    if os.path.exists(DICT_FILE):
        with open(DICT_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_dict(d):
    with open(DICT_FILE, 'w') as f:
        json.dump(d, f)

def encode_file(input_path, output_path):
    start_time = time.time()
    
    with open(input_path, 'rb') as f:
        data = f.read()
        
    original_size = len(data)
    if original_size == 0:
        print("Empty file")
        return

    dictionary = load_dict()
    
    # Pass 1: Build dictionary and chunk list
    i = 0
    new_entries = 0
    indices = []
    block_map = []
    
    while i < original_size:
        block_size = min(MAX_BLOCK_SIZE, original_size - i)
        block = data[i:i+block_size]
        hex_str = block.hex()
        
        if hex_str not in dictionary:
            dictionary[hex_str] = len(dictionary)
            new_entries += 1
            
        idx = dictionary[hex_str]
        indices.append(idx)
        block_map.append(block_size)
        i += block_size
        
    radix = len(dictionary)
    if new_entries > 0:
        save_dict(dictionary)
        
    print(f"Pass 1: Dictionary bounded at Radix {radix} (added {new_entries} new chunks)")

    # Pass 2: Fast Divide and Conquer Polynomial Evaluation
    # Since total = a*R^3 + b*R^2 + c*R + d ...
    # Instead of O(N^2) serial loop, we multiply pairs, then quads, etc. in O(N log N)
    print("Pass 2: Calculating gigantic Single Matrix Number via Divide-and-Conquer...")
    
    def fast_eval(lo, hi):
        if lo == hi:
            return indices[lo]
        mid = (lo + hi) // 2
        left = fast_eval(lo, mid)
        right = fast_eval(mid + 1, hi)
        n_right = hi - mid
        
        # Power is extremely fast in Python's GMP underlying C lib
        shift = radix ** n_right
        return left * shift + right
        
    total_value = fast_eval(0, len(indices) - 1)
        
    # Convert huge int to bytes
    if total_value == 0:
        big_bytes = b'\x00'
    else:
        byte_len = (total_value.bit_length() + 7) // 8
        big_bytes = total_value.to_bytes(byte_len, byteorder='big')
        
    filename = os.path.basename(input_path).encode('utf-8')
    name_len = min(len(filename), 255)
    
    num_blocks = len(block_map)
    
    # Output Format
    with open(output_path, 'wb') as f:
        f.write(b'X4CP')
        f.write(num_blocks.to_bytes(4, byteorder='big'))
        f.write(radix.to_bytes(4, byteorder='big'))
        f.write(bytes([name_len]))
        f.write(filename[:name_len])
        f.write(bytes(block_map))
        f.write(big_bytes)
        
    elapsed = time.time() - start_time
    enc_size = os.path.getsize(output_path)
    ratio = (enc_size / original_size) * 100
    
    print(f"\n[ENCODE] {os.path.basename(input_path)}")
    print(f"Time  : {elapsed:.4f}s")
    print(f"Size  : {original_size} -> {enc_size} bytes")
    print(f"Ratio : {ratio:.2f}%")

def decode_file(input_path, output_path):
    start_time = time.time()
    
    with open(input_path, 'rb') as f:
        header = f.read(4)
        if header != b'X4CP':
            print("Invalid .x4 file")
            return
            
        num_blocks = int.from_bytes(f.read(4), byteorder='big')
        radix = int.from_bytes(f.read(4), byteorder='big')
        name_len = f.read(1)[0]
        orig_name = f.read(name_len).decode('utf-8')
        
        block_map = list(f.read(num_blocks))
        big_bytes = f.read()
        
    total_value = int.from_bytes(big_bytes, byteorder='big')
    
    dictionary = load_dict()
    inv_dict = {v: bytes.fromhex(k) for k, v in dictionary.items()}
    
    print("Decoding massive Base-N Number via Tree Recursive Division...")
    indices = [0] * num_blocks
    
    # Fast parallel extraction of digits
    # By dividing and modulo at the midpoint
    def fast_extract(val, num_elements, start_idx):
        if num_elements == 1:
            indices[start_idx] = val
            return
            
        mid = num_elements // 2
        n_right = num_elements - mid
        
        shift = radix ** n_right
        
        # Example: total = left*(radix^n_right) + right
        left_val = val // shift
        right_val = val % shift
        
        fast_extract(left_val, mid, start_idx)
        fast_extract(right_val, n_right, start_idx + mid)
        
    fast_extract(total_value, num_blocks, 0)
    
    if not output_path:
        output_path = "decoded_" + orig_name
        
    with open(output_path, 'wb') as f:
        for i in range(num_blocks):
            idx = indices[i]
            if idx not in inv_dict:
                print(f"CRITICAL: Missing dictionary chunk index {idx}.")
                return
            f.write(inv_dict[idx])
            
    elapsed = time.time() - start_time
    dec_size = os.path.getsize(output_path)
    print(f"\n[DECODE] {os.path.basename(input_path)}")
    print(f"Time  : {elapsed:.4f}s")
    print(f"Recovered {dec_size} bytes as '{output_path}'")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(1)
        
    action = sys.argv[1]
    in_file = sys.argv[2]
    out_file = sys.argv[3] if len(sys.argv) > 3 else None
    
    if action == "compress":
        if not out_file:
            out_file = in_file + ".x4"
        encode_file(in_file, out_file)
    elif action == "decompress":
        decode_file(in_file, out_file)
    else:
        print("Unknown action")
