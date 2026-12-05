"""Estimate signature and frame overhead for a toy firmware update."""

from math import ceil

FIRMWARE_BYTES = 65536
PAYLOAD_PER_FRAME = 64
FRAME_OVERHEAD = 16
BITS_PER_SECOND = 12000

for profile, signature_bytes in (("ML-DSA-44", 2420), ("SLH-DSA-SHA2-128s", 7856)):
    frames = ceil((FIRMWARE_BYTES + signature_bytes) / PAYLOAD_PER_FRAME)
    transfer_bytes = FIRMWARE_BYTES + signature_bytes + frames * FRAME_OVERHEAD
    print(f"{profile}: {frames} frames, {transfer_bytes} bytes, {8 * transfer_bytes / BITS_PER_SECOND:.1f} s")
