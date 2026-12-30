# Huffman File Compressor

## Overview

A command-line Python program for lossless compression and decompression of individual files using Huffman coding. The program counts byte frequencies, constructs a binary Huffman tree, generates variable-length codes, and packs encoded bits into an archive. Decompression reconstructs the tree from the archive header and restores the original bytes independently of the compression process.

## Requirements

- Python 3
- No external packages or compilation required

## Files

- `huff.py`: Huffman compression, decompression, and command-line interface
- `README.md`: Instructions and tests
- `report.pdf`: Algorithm explanation, analysis, and test results

## Execution

Run the following commands in a terminal opened in the project directory.

Compression:

```bash
python3 huff.py compress input.txt output.huf
```

Decompression:

```bash
python3 huff.py decompress output.huf restored.txt
```

Use different paths for input and output files. Compression reports the original size, total archive size, and percentage saved, calculated as `100 * (1 - archive_size / original_size)`. For an empty file, the percentage is `N/A`.

## Archive Format

Each `.huf` archive consists of an ASCII header immediately followed by a binary payload:

1. Signature: `HUF1` followed by a line feed.
2. Distinct-byte count: decimal `k` (0 to 256) followed by a line feed.
3. Frequency table: `k` lines of `byte_value frequency`, ordered by ascending byte value.
4. Payload: Huffman codes packed from the most significant bit to the least significant bit, with zero padding in the unused low bits of the final byte.

The tree is constructed by repeatedly merging the two lowest-frequency nodes. Ties are resolved by the smallest descendant byte value. The first removed node becomes the left child (bit `0`); the second becomes the right child (bit `1`).

Empty files produce the seven-byte archive `HUF1\n0\n`. Files containing one distinct byte store its frequency without a payload.

## Testing

Each test uses separate compression and decompression commands. On macOS or Linux, `cmp` verifies byte-for-byte equality; a successful comparison exits with status 0.

### Empty file

```bash
python3 -c 'open("empty.txt", "wb").close()'
python3 huff.py compress empty.txt empty.huf
python3 huff.py decompress empty.huf empty_restored.txt
cmp empty.txt empty_restored.txt
```

Expected archive size: 7 bytes.

### Single repeated byte

```bash
python3 -c 'open("repeated.txt", "wb").write(b"A" * 1000)'
python3 huff.py compress repeated.txt repeated.huf
python3 huff.py decompress repeated.huf repeated_restored.txt
cmp repeated.txt repeated_restored.txt
```

Expected: 1,000 restored bytes and no compressed payload.

### BANANA

```bash
python3 -c 'open("banana.txt", "wb").write(b"BANANA")'
python3 huff.py compress banana.txt banana.huf
python3 huff.py decompress banana.huf banana_restored.txt
cmp banana.txt banana_restored.txt
```

Expected: 6-byte input, 24-byte archive, payload `9B 00` (hexadecimal).

### Equal frequencies

```bash
python3 -c 'open("equal.txt", "wb").write(b"ABCD")'
python3 huff.py compress equal.txt equal.huf
python3 huff.py decompress equal.huf equal_restored.txt
cmp equal.txt equal_restored.txt
```

Expected payload: `1B` (hexadecimal).

### Binary data

```bash
python3 -c 'open("binary.bin", "wb").write(bytes(range(256)))'
python3 huff.py compress binary.bin binary.huf
python3 huff.py decompress binary.huf binary_restored.bin
cmp binary.bin binary_restored.bin
```

Expected: exact recovery of all byte values from 0 to 255.

### Repetitive text

```bash
python3 -c 'open("banana1000.txt", "wb").write(b"BANANA" * 1000)'
python3 huff.py compress banana1000.txt banana1000.huf
python3 huff.py decompress banana1000.huf banana1000_restored.txt
cmp banana1000.txt banana1000_restored.txt
```

Expected: exact recovery and an archive smaller than 6,000 bytes.

### Damaged archives

Create three invalid archives from `banana.huf`:

```bash
python3 -c 'd=open("banana.huf","rb").read(); open("bad_signature.huf","wb").write(b"XXXX"+d[4:])'
python3 -c 'd=open("banana.huf","rb").read(); open("bad_table.huf","wb").write(d.replace(b"66 1\n",b""))'
python3 -c 'd=open("banana.huf","rb").read(); open("truncated.huf","wb").write(d[:-1])'
```

Attempt to decompress each archive:

```bash
python3 huff.py decompress bad_signature.huf invalid1.txt
python3 huff.py decompress bad_table.huf invalid2.txt
python3 huff.py decompress truncated.huf invalid3.txt
```

Expected: an error for each damaged archive, with no successful restoration message.
