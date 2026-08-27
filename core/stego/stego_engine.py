"""
LSB Pixel Shuffling Steganography Engine.
"""
import random
from PIL import Image

class StegoEngine:
    def __init__(self):
        self.HEADER_BITS = 32 

    def max_payload_bytes(self, image_path: str) -> int:
        with Image.open(image_path) as img:
            total_pixels = img.size[0] * img.size[1]
        return max(0, (total_pixels * 3 - self.HEADER_BITS) // 8)

    def _to_bits(self, data: bytes) -> str:
        return ''.join([f"{b:08b}" for b in data]) 
        
    def _to_bytes(self, bit_string: str) -> bytes:
        return bytes([int(bit_string[i:i+8], 2) for i in range(0, len(bit_string), 8)]) 

    def encode(self, image_path: str, payload: bytes, output_path: str, seed: str = None):
        img = Image.open(image_path).convert('RGB')
        pixels = img.load()
        width, height = img.size
        total_pixels = width * height
        
        max_bits = total_pixels * 3 
        max_allowed_bytes = (max_bits - self.HEADER_BITS) // 8 
        
        if len(payload) > max_allowed_bytes:
            raise ValueError(f"CRITICAL: Payload ({len(payload)} bytes) exceeds limit ({max_allowed_bytes} bytes).")
            
        payload_len = len(payload)
        header_bytes = payload_len.to_bytes(4, byteorder='big')
        master_bits = self._to_bits(header_bytes + payload)
        
        pixel_map = list(range(total_pixels))
        if seed:
            random.Random(seed).shuffle(pixel_map) 

        bit_idx = 0 
        for i in range(len(pixel_map)):
            if bit_idx >= len(master_bits):
                break
            x = pixel_map[i] % width
            y = pixel_map[i] // width
            r, g, b = pixels[x, y]
            
            if bit_idx < len(master_bits):
                r = (r & 0xFE) | int(master_bits[bit_idx])
                bit_idx += 1
            if bit_idx < len(master_bits):
                g = (g & 0xFE) | int(master_bits[bit_idx])
                bit_idx += 1
            if bit_idx < len(master_bits):
                b = (b & 0xFE) | int(master_bits[bit_idx])
                bit_idx += 1
                
            pixels[x, y] = (r, g, b)
            
        img.save(output_path, format="PNG") 

    def decode(self, image_path: str, seed: str = None) -> bytes:
        img = Image.open(image_path).convert('RGB')
        pixels = img.load()
        width, height = img.size
        total_pixels = width * height
        
        pixel_map = list(range(total_pixels))
        if seed:
            random.Random(seed).shuffle(pixel_map) 
            
        extracted_bits = []
        payload_len = None
        total_target_bits = self.HEADER_BITS 
        
        for i in range(total_pixels):
            if len(extracted_bits) >= total_target_bits:
                break
            x = pixel_map[i] % width
            y = pixel_map[i] // width
            r, g, b = pixels[x, y]
            
            extracted_bits.append(str(r & 1))
            extracted_bits.append(str(g & 1))
            extracted_bits.append(str(b & 1))
            
            if payload_len is None and len(extracted_bits) >= self.HEADER_BITS:
                header_str = ''.join(extracted_bits[:self.HEADER_BITS])
                payload_len = int(header_str, 2)
                max_allowed_bytes = (total_pixels * 3 - self.HEADER_BITS) // 8
                if payload_len > max_allowed_bytes:
                    raise ValueError("Invalid stego payload length for this image.")
                total_target_bits = self.HEADER_BITS + (payload_len * 8) 
                
        if payload_len is None or len(extracted_bits) < total_target_bits:
            raise ValueError("Stego image does not contain a complete payload.")
        final_bits = ''.join(extracted_bits[self.HEADER_BITS : self.HEADER_BITS + (payload_len * 8)]) 
        return self._to_bytes(final_bits)