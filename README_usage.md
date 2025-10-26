# Volume Cropping Script for 3D TIFF Data

## Overview
The `crop_volume.py` script is a Python tool for cropping 3D multi-frame TIFF volumes around user-determined values with selective axis padding. It's designed for scientific imaging applications, particularly fracture analysis in geological or medical volumes.

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Dependencies
```bash
pip install numpy
pip install Pillow
```

### Optional Dependency (Recommended)
For better multi-frame TIFF handling:
```bash
pip install tifffile
```

**Note**: If `tifffile` installation fails due to compatibility issues, the script will automatically fall back to Pillow for multi-frame operations.

## Quick Start

```bash
# Basic usage - crop around value 1 with XY padding
python3 crop_volume.py input.tif output.tif -a xy -p 10

# Example with fracture data
python3 crop_volume.py fracture.tif cropped_fracture.tif -a xy -p 5 --fill-value 0
```

## Parameters

### Required Arguments
- `input_file`: Path to input multi-frame TIFF file
- `output_file`: Path for output cropped TIFF file

### Optional Arguments
- `-a, --pad-axes`: Which axes to apply padding to *(required)*
  - `xy`: pad X and Y axes, no padding on Z axis
  - `xz`: pad X and Z axes, no padding on Y axis  
  - `yz`: pad Y and Z axes, no padding on X axis

- `-p, --padding`: Number of voxels for padding (default: 10)
- `-t, --target-values`: Target values to crop around (default: [1])
- `--fill-value`: Fill padded regions with specific value (default: use existing volume data)
- `--threshold`: Use thresholding instead of specific values (binarizes volume)

## Usage Examples

### Scientific Imaging Workflows

#### 1. Fracture Network Analysis
```bash
# Crop fracture regions with clean zero-padding on YX axes
python3 crop_volume.py analogue_fracture_connected.tif cropped_analogue.tif -a xy -p 1 --fill-value 0
```

#### 2. Medical Volumetric Data
```bash
# Crop around tumor regions with XY padding
python3 crop_volume.py ct_scan.tif tumor_cropped.tif -a xy -p 15 -t 1
```

#### 3. Threshold-based Segmentation
```bash
# Crop using intensity threshold
python3 crop_volume.py volume.tif threshold_cropped.tif -a yz -p 5 --threshold 0.5
```

#### 4. Multi-value Targeting
```bash
# Crop around specific material values
python3 crop_volume.py material_volume.tif multi-material.tif -a xy -p 10 -t 1 2 3
```

#### 5. Selective Padding Control
```bash
# Pad only Y and Z axes, preserve exact X boundaries
python3 crop_volume.py scan.tif precision_crop.tif -a yz -p 3
```

### Advanced Usage

#### Custom Fill Values
```bash
# Fill padding with maximum intensity
python3 crop_volume.py scan.tif bright_pad.tif -a xz -p 5 --fill-value 255

# Fill padding with intermediate values
python3 crop_volume.py scan.tif gray_pad.tif -a xy -p 8 --fill-value 128
```

#### Processing Multiple Files
```bash
# Create a batch script
#!/bin/bash
for file in *.tif; do
    python3 crop_volume.py "$file" "cropped_$file" -a yz -p 5 --fill-value 0
done
```

## Output Information

The script provides detailed output including:
- **Volume dimensions**: Original vs. cropped shapes
- **Compression efficiency**: Volume reduction percentage
- **Data preservation**: Count of target voxels maintained
- **Padding details**: Applied padding configuration

Example output:
```
Loading volume: fracture.tif
Loaded volume with shape: (1480, 457, 1873)
Found target values in range:
  Z: 13 to 1467
  Y: 45 to 412  
  X: 0 to 1872
After selective padding (xy):
  Z: 13 to 1467 (padded: no)
  Y: 44 to 413 (padded: yes)
  X: 0 to 1872 (padded: yes)
Cropped volume shape: (1455, 370, 1873)
Volume reduction: 19.43%
Target voxel count: 45,234,891
```

## Technical Details

### Coordinate System
- **Z axis**: Depth/slices (frame stack dimension)
- **Y axis**: Height (vertical dimension)  
- **X axis**: Width (horizontal dimension)

### File Format Support
- **Input**: Multi-frame TIFF files
- **Output**: Multi-frame TIFF files with LZW compression
- **Data types**: uint8, uint16, uint32 (converted to uint8 if needed)

### Performance Considerations
- **RAM usage**: Approximately 3x the input file size during processing
- **Processing time**: Scales with volume size and padding amount
- **Storage**: Output files may be smaller/larger depending on content density

## Troubleshooting

### Common Issues

#### Memory Errors
```bash
# Reduce padding or process smaller regions
python3 crop_volume.py large_volume.tif smaller_output.tif -a xy -p 2
```

#### Multi-frame Issues
```bash
# Ensure input has multiple frames
python3 -c "from PIL import Image; print(Image.open('input.tif').n_frames)"
```

#### Permission Errors
```bash
# Check file permissions
chmod 644 input.tif
chmod 644 output_directory/
```

## File Structure Example

```
project/
├── crop_volume.py          # Main cropping script
├── fracture.tif           # Sample input volume
├── cropped_output.tif     # Processed result
└── README_usage.md       # This documentation
```

## License and Support

This script is designed for academic and research use. For technical issues or feature requests, please check the error messages and verify your input files meet the required format specifications.

## Version History

- **v1.0**: Basic volume cropping with selective padding
- **v1.1**: Added custom fill-value functionality
- **v1.2**: Improved multi-frame TIFF handling and error recovery
