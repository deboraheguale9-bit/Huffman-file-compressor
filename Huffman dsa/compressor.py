
def count_frequencies(filename):
   

    frequencies = [0] * 256

    with open(filename, "rb") as file:
        data = file.read()

    for byte in data:
        frequencies[byte] += 1

    return frequencies



class Node:
    def __init__(self, byte_value=None, frequency=0,
                 left=None, right=None):

        self.byte_value = byte_value
        self.frequency = frequency
        self.left = left
        self.right = right

      
        if byte_value is not None:
            self.min_byte = byte_value
        else:
            self.min_byte = min(left.min_byte, right.min_byte)

    def is_leaf(self):
        return self.left is None and self.right is None


import heapq


def build_huffman_tree(frequencies):

    heap = []

    
    for byte_value in range(256):

        if frequencies[byte_value] > 0:

            node = Node(
                byte_value=byte_value,
                frequency=frequencies[byte_value]
            )

           
            heapq.heappush(
                heap,
                (node.frequency, node.min_byte, node)
            )

   
    if len(heap) == 0:
        return None

    
    while len(heap) > 1:

        
        freq1, min1, left_node = heapq.heappop(heap)
        freq2, min2, right_node = heapq.heappop(heap)

        
        parent = Node(
            frequency=freq1 + freq2,
            left=left_node,
            right=right_node
        )

       
        heapq.heappush(
            heap,
            (parent.frequency, parent.min_byte, parent)
        )

    
    return heapq.heappop(heap)[2]



def generate_codes(root):

    codes = {}

    def traverse(node, current_code):

        
        if node.is_leaf():
            codes[node.byte_value] = current_code
            return

        
        traverse(node.left, current_code + "0")

        
        traverse(node.right, current_code + "1")

    if root is None:
        return codes

   
    if root.is_leaf():
        codes[root.byte_value] = "0"
        return codes

    traverse(root, "")

    return codes



def pack_bits(data, codes):

   
    if len(codes) <= 1:
        return b""

    packed_data = bytearray()

    current_byte = 0
    bit_count = 0

    for byte_value in data:

        code = codes[byte_value]

        for bit in code:

            current_byte = (current_byte << 1) | int(bit)
            bit_count += 1

            
            if bit_count == 8:

                packed_data.append(current_byte)

                current_byte = 0
                bit_count = 0

    
    if bit_count > 0:

        current_byte = current_byte << (8 - bit_count)

        packed_data.append(current_byte)

    return bytes(packed_data)




def compress_file(input_filename, output_filename):

    
    with open(input_filename, "rb") as file:
        data = file.read()

    
    frequencies = count_frequencies(input_filename)

    
    root = build_huffman_tree(frequencies)

    
    codes = generate_codes(root)

    
    payload = pack_bits(data, codes)

    
    k = sum(1 for f in frequencies if f > 0)

    
    header = b"HUF1\n"
    header += str(k).encode("ascii") + b"\n"

    
    for byte_value in range(256):

        if frequencies[byte_value] > 0:

            line = f"{byte_value} {frequencies[byte_value]}\n"
            header += line.encode("ascii")

    
    with open(output_filename, "wb") as file:
        file.write(header)
        file.write(payload)

    
    original_size = len(data)
    archive_size = len(header) + len(payload)

    print("Compression completed!")
    print("Original size:", original_size, "bytes")
    print("Archive size:", archive_size, "bytes")

    if original_size == 0:
        print("Percentage saved: N/A")
    else:
        saved = 100 * (1 - archive_size / original_size)
        print("Percentage saved:", round(saved, 2), "%")

compress_file("input.txt", "output.huf")