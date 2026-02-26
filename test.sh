#!/bin/zsh
echo "Testing X4 Compressor (CLI)"
echo "---------------------------"

# Create a 2MB file of random bytes
echo "Creating a dummy 2MB file..."
dd if=/dev/urandom of=dummy_test.bin bs=1m count=2 2>/dev/null

echo "\n>> Compressing 2MB File"
time ./x4c compress dummy_test.bin dummy_out.x4

echo "\n>> Decompressing"
time ./x4c decompress dummy_out.x4 decoded_dummy_test.bin

echo "\n>> Validating SHA256"
shasum -a 256 dummy_test.bin decoded_dummy_test.bin

echo "\nCleaning up..."
rm dummy_test.bin dummy_out.x4 decoded_dummy_test.bin
