Classic Cartoonizer
A deterministic digital image processing (DIP) system that converts photographs into artistic representations using classical computer vision techniques. This project implements five modalities without using machine learning: Edge Detection, Color Quantization, Cartoon, HQ (B&W halftone), and Painting (gradient-oriented strokes).

Technical Overview
The system applies a series of classic DIP operators to achieve the desired artistic effects. Each modality is built from a pipeline of modular operations.

Pre-processing: Application of median filtering to suppress impulse noise while preserving edge sharpness.

Edge Detection (Canny): A sequence that includes Gaussian smoothing, gradient calculation with the Sobel operator, non-maximum suppression, and hysteresis with adaptive thresholds based on the image's median intensity.

Mathematical Morphology: Dilation/erosion operations and their compositions (opening/closing) to refine the thickness and continuity of strokes and contours.

Edge-preserving Filtering: Use of bilateral filtering to smooth color transitions in homogeneous regions without blurring contours.

Color Quantization: The k-means algorithm applied in the Lab color space, where the K parameter controls the level of color abstraction.

Cartoon Composition: A bitwise operation between the inverted edges and the quantized image to overlay dark contours on flat colors.

HQ Effect: Combination of high-sensitivity edges with ordered dithering (using a Bayer matrix) to simulate the appearance of halftone printing.

Painting Effect: Deterministic generation of gradient-oriented strokes at multiple scales, which are accumulated in a buffer to construct the final image.

Project Structure
The repository is organized in a modular fashion to separate logic, data, and configuration.

Plaintext

cartoonizador/
├── data/
│   ├── entradas/          # Input images
│   └── saidas/            # Processing results
├── src/
│   └── cartoonizer/
│       ├── __init__.py
│       ├── main.py        # CLI and interactive menu
│       ├── ops.py         # Operators (edges, morphology, dither, etc.)
│       └── pipeline.py    # Effect chaining
├── config/
│   └── settings.json      # Presets and parameters (optional)
├── .vscode/
│   └── launch.json        # Quick execution settings (optional)
├── requirements.txt
└── README.md
Installation and Setup
Follow the steps below to configure the environment and install the necessary dependencies.

Prerequisites
Python 3.11+ (3.12 or 3.13 recommended)

Operating System: Windows 10/11, Linux, or macOS

An updated version of pip

Virtual Environment and Dependencies
Create a virtual environment and install the packages from the requirements.txt file.

Windows (PowerShell):

PowerShell

# Create and activate the virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Upgrade pip and install dependencies
pip install --upgrade pip
pip install -r requirements.txt
Linux/macOS (bash):

Bash

# Create and activate the virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Upgrade pip and install dependencies
pip install --upgrade pip
pip install -r requirements.txt
OpenCV Installation (if needed)
If OpenCV is not installed correctly via requirements.txt, you can install it manually:

Bash

# Version with GUI
pip install opencv-contrib-python==4.10.0.84

# Or headless version (for servers, without GUI)
pip install opencv-contrib-python-headless
Prepare Data Directories
Create the folders for input and output images.

Windows (PowerShell):

PowerShell

New-Item -ItemType Directory -Force -Path .\data\entradas
New-Item -ItemType Directory -Force -Path .\data\saidas
Linux/macOS (bash):

Bash

mkdir -p data/entradas data/saidas
Optional TypeScript/Node.js Configuration
If the project uses an externally generated configuration file:

Bash

npm ci
npm run build  # Generates the config/settings.json file
Effects and Parameters
Each effect has a specific pipeline and key parameters that can be adjusted.

1. Edge Detection
Sequence: Image → Grayscale → Median Filter → Adaptive Canny → (Optional) Dilation.

Presets:

Simple: Higher thresholds, resulting in fewer edges and fine strokes.

Complete: Lower thresholds with dilation, capturing more details with bolder strokes.

Main Parameters: canny_sigma (sensitivity) and espessura_borda (structuring element size for dilation).

2. Color Quantization (k-means)
Sequence: Image → Bilateral Filter → Convert to Lab → k-means → Reconstruct → Convert to BGR.

Presets:

Simple: Low K (4-6) and light smoothing, for a flat effect.

Complete: Medium/high K (10-16) and intense smoothing, to preserve nuances.

Main Parameters: k_cores, bilateral_d, bilateral_sigma_c, bilateral_sigma_s.

3. Cartoon (Classic Composition)
Sequence: Quantized Image + Inverted Canny Edges → bitwise_and to overlay dark contours.

Main Parameters: k_cores, canny_sigma, espessura_borda.

4. HQ (Black & White with Halftone)
Sequence: High-sensitivity edges → Grayscale → (Optional) Ordered Dithering (Bayer) → Contrast adjustment.

Main Parameters: canny_sigma, espessura_borda, usar_halftone, halftone_n.

5. Painting (Oriented Strokes)
Sequence per scale: Gaussian Smoothing → Sobel Gradients (gx/gy) → Gradient Orientation → Significant Point Sampling → Oriented Line Drawing → Accumulation and Normalization.

Main Parameters: Scale lists (strokes_radii, strokes_steps, strokes_thresh, strokes_len) and stroke_jitter.

Usage
The system can be operated via an interactive menu or directly from the command line (CLI).

Interactive Menu
For a guided experience, run the interactive text menu:

Bash

python src/cartoonizer/main.py
The menu offers the following options:

Edge Detection

Color Quantization

Cartoon Effect

HQ Style

Painting Effect

Complete Conversion (all styles)

Exit

The typical workflow is: select an option → choose one or more images from data/entradas/ → select a preset (where applicable) → wait for processing → results will be saved in data/saidas/.

Command Line (CLI) Examples
For automation and granular control, use the CLI arguments.

Cartoon Effect (flat colors + fine edges):

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo cartoon --k_cores 10 --canny_sigma 0.33 --espessura_borda 2
Edge Detection (Simple):

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo bordas --canny_sigma 0.70 --espessura_borda 1
Edge Detection (Complete):

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo bordas --canny_sigma 0.33 --espessura_borda 3
Color Quantization (Simple, K=6):

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo quantizacao --k_cores 6 --bilateral_d 3 --bilateral_sigma_c 30 --bilateral_sigma_s 30
HQ Effect with Halftone (8×8 Bayer matrix):

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo hq --canny_sigma 0.25 --espessura_borda 2 --usar_halftone true --halftone_n 8
Painting Effect (default multi-scale parameters):

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo pintura
Process all styles for the same image set:

Bash

python src/cartoonizer/main.py --entrada data/entradas --saida data/saidas --estilo all
VS Code Execution (Optional)
Configure the .vscode/launch.json file to point to src/cartoonizer/main.py and include the desired arguments (e.g., "--estilo", "<mode>"). Press F5 to start execution.

Best Practices and Tips
Use images of moderate resolution to balance execution time and quality. For large batches, consider resizing the images beforehand.

Adjust k_cores (quantization) and canny_sigma (edges) according to the image content. Portraits generally work well with a lower K, while detailed urban scenes may require a higher K and "complete" edges.

In the HQ effect, the halftone_n parameter controls the halftone granularity (higher values result in more spaced-out and regular dots).

For reproducible results, fix the random seeds in algorithms with pseudo-random sampling (such as the painting effect).

Known Limitations
Parameter Sensitivity: Images with very different characteristics may require fine-tuning of parameters for optimal results.

Sequential Processing: The processing of large batches is sequential. A future version could integrate parallelization.

Evaluation Metrics: This project focuses on visual evaluation. Quantitative metrics like SSIM or PSNR could be integrated in future versions for comparative analysis.

License and Credits
This project is free for educational and academic use. For commercial use, please credit the author. The system was structured as a classical DIP baseline, with an emphasis on technical clarity, modularity, and reproducibility.

Quick Setup Commands
Copy and paste the command block corresponding to your operating system for a quick setup.

<details>
<summary><strong>Windows (PowerShell)</strong></summary>

PowerShell

# 1. Set up environment and dependencies
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt

# 2. Optional TypeScript configuration
npm ci
npm run build

# 3. Prepare directories
New-Item -ItemType Directory -Force -Path .\data\entradas
New-Item -ItemType Directory -Force -Path .\data\saidas

# 4. Run
python src/cartoonizer/main.py
</details>

<details>
<summary><strong>Linux / macOS (bash)</strong></summary>

Bash

# 1. Set up environment and dependencies
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 2. Optional TypeScript configuration
npm ci
npm run build

# 3. Prepare directories
mkdir -p data/entradas data/saidas

# 4. Run
python src/cartoonizer/main.py
</details>
