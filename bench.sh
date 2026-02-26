#!/bin/zsh

for file in files/*; do
    if [[ -f "$file" ]]; then
        echo "======================================"
        echo "Benchmarking: $file"
        echo "======================================"
        
        # Original SHA
        ORIG_SHA=$(shasum -a 256 "$file" | awk '{print $1}')
        echo "Original SHA256: $ORIG_SHA"
        
        # Compress
        out_x4="${file}.x4"
        ./x4c compress "$file" "$out_x4"
        
        # Decompress
        decoded="decoded_$(basename "$file")"
        ./x4c decompress "$out_x4" "$decoded"
        
        # New SHA
        NEW_SHA=$(shasum -a 256 "$decoded" | awk '{print $1}')
        
        if [[ "$ORIG_SHA" == "$NEW_SHA" ]]; then
            echo "\n✅ SUCCESS: Bit-perfect restoration!"
        else
            echo "\n❌ FAILED: SHA256 mismatch! $ORIG_SHA != $NEW_SHA"
        fi
        
        echo "--------------------------------------"
        # Cleanup
        rm "$out_x4" "$decoded"
    fi
done
