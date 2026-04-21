# RTX VSR Upscaler

A simple, single-executable Windows GUI program that utilizes NVIDIA RTX VSR (Video Super Resolution) technology via FFmpeg's `scale_cuda` filter. Designed for high performance and low VRAM usage (streaming frames) with audio passthrough.

## Features
- **GPU Accelerated**: Uses NVIDIA NVENC and CUDA for low VRAM consumption (avoids full-frame memory loading).
- **Auto FFmpeg Setup**: If FFmpeg isn't present, the app downloads and extracts a static Windows build automatically.
- **Modern GUI**: Built with CustomTkinter (Dark Mode).
- **One-Click Build**: Includes a build script to generate a single `.exe` file.

## How to Build the Executable (.exe)
1. Ensure Python 3.10+ is installed on your Windows 11 machine.
2. Open a terminal or command prompt in this folder.
3. Run the `build.bat` script:
   ```cmd
   build.bat
   ```
4. The single executable file will be generated in the `dist` folder: `dist/RTX_VSR_Upscaler.exe`.

## How to Use
1. Launch `RTX_VSR_Upscaler.exe`.
2. Browse and select your input video.
3. Choose Output Resolution, VSR Quality (if applicable in your drivers), and NVENC Preset.
4. Click **Start Upscaling**.
5. Wait for the process to complete. The output will be saved as `*_upscaled.mp4` in the same directory as the original file.
