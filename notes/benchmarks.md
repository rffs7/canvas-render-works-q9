# Benchmarks

Frame drawing is CPU-bound in Pillow; encoding is libx264 medium.
A 25s vertical clip at 30fps is 750 frames. Rendering on a clean
CI runner avoids tying up a workstation and gives reproducible
output. Queue is serialized so renders never compete for CPU.
