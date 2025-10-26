#!/usr/bin/env python3
"""
Script to crop 3D volume around user-determined values with selective axis padding.
Process the fracture.tif volume and crop around fracture regions (value=1).
"""

import argparse
import numpy as np
from PIL import Image
import os
import sys
from typing import List, Tuple


def load_volume(filepath: str) -> np.ndarray:
    """Load multi-frame TIFF as 3D numpy array."""
    try:
        img = Image.open(filepath)
        n_frames = getattr(img, 'n_frames', 1)
        
        if n_frames == 1:
            return np.array(img)[np.newaxis, ...]
        
        # Load all frames
        frames = []
        for i in range(n_frames):
            img.seek(i)
            frames.append(np.array(img))
        
        volume = np.stack(frames, axis=0)  # Shape: (Z, Y, X)
        print(f"Loaded volume with shape: {volume.shape}")
        return volume
        
    except Exception as e:
        raise RuntimeError(f"Error loading volume: {e}")


def find_bounding_box(volume: np.ndarray, target_values: List[int]) -> Tuple[List[int], List[int]]:
    """Find bounding box around all voxels matching target values."""
    mask = np.zeros_like(volume, dtype=bool)
    for val in target_values:
        mask |= (volume == val)
    
    if not np.any(mask):
        raise ValueError(f"No voxels found with target values {target_values}")
    
    # Find indices where mask is True
    indices = np.where(mask)
    
    # Get bounds for each dimension (Z, Y, X)
    min_coords = [int(indices[i].min()) for i in range(3)]
    max_coords = [int(indices[i].max()) for i in range(3)]
    
    print(f"Found target values in range:")
    print(f"  Z: {min_coords[0]} to {max_coords[0]}")
    print(f"  Y: {min_coords[1]} to {max_coords[1]}") 
    print(f"  X: {min_coords[2]} to {max_coords[2]}")
    
    return min_coords, max_coords


def apply_selective_padding(min_coords: List[int], max_coords: List[int], 
                          volume_shape: List[int], padding: int, 
                          pad_axes: str) -> Tuple[List[int], List[int], List[int]]:
    """Apply padding to selected axes only."""
    
    padded_min = min_coords.copy()
    padded_max = max_coords.copy()
    
    # Z axis (0), Y axis (1), X axis (2)
    axis_map = {'x': 2, 'y': 1, 'z': 0}
    
    pad_axes_list = [axis_map[ax] for ax in pad_axes.lower()]
    
    for i in range(3):
        if i in pad_axes_list:
            # Apply padding
            padded_min[i] = max(0, padded_min[i] - padding)
            padded_max[i] = min(volume_shape[i] - 1, padded_max[i] + padding)
        # else: no padding for this axis
    
    print(f"After selective padding ({pad_axes}):")
    print(f"  Z: {padded_min[0]} to {padded_max[0]} (padded: {'yes' if 0 in pad_axes_list else 'no'})")
    print(f"  Y: {padded_min[1]} to {padded_max[1]} (padded: {'yes' if 1 in pad_axes_list else 'no'})")
    print(f"  X: {padded_min[2]} to {padded_max[2]} (padded: {'yes' if 2 in pad_axes_list else 'no'})")
    
    # Return padding info for use in filling
    padding_info = [padding if i in pad_axes_list else 0 for i in range(3)]
    return padded_min, padded_max, padding_info


def crop_volume(volume: np.ndarray, min_coords: List[int], max_coords: List[int], 
                padding_value: int = None, padding_info: List[int] = None, 
                original_coords: Tuple[List[int], List[int]] = None) -> np.ndarray:
    """Crop volume to specified bounding box with optional padding value."""
    # Convert to slice notation for cropping
    slices = tuple(slice(min_coords[i], max_coords[i] + 1) for i in range(3))
    cropped = volume[slices]
    
    # If padding value specified, fill the padded regions
    if padding_value is not None and padding_info is not None and original_coords is not None:
        orig_min, orig_max = original_coords
        
        # Create mask for regions that need padding
        mask = np.ones(cropped.shape, dtype=bool)
        
        # For axes with padding, mark the padded regions
        for i in range(3):
            if padding_info[i] > 0:
                # Start padding region
                start_pad = min_coords[i] - orig_min[i]
                start_pad = max(0, start_pad)
                end_pad = orig_min[i] - min_coords[i] + padding_info[i]
                end_pad = max(0, end_pad)
                
                # End padding region
                start_end_pad = (orig_max[i] + 1) - min_coords[i]
                start_end_pad = max(0, start_end_pad)
                end_end_pad = (max_coords[i] - orig_max[i]) + padding_info[i]
                end_end_pad = max(0, end_end_pad)
                
                if i == 0:  # Z axis
                    mask[start_pad:min(start_pad + padding_info[i], cropped.shape[0]), :, :] = False
                    mask[start_end_pad:min(start_end_pad + padding_info[i], cropped.shape[0]), :, :] = False
                elif i == 1:  # Y axis
                    mask[:, start_pad:min(start_pad + padding_info[i], cropped.shape[1]), :] = False
                    mask[:, start_end_pad:min(start_end_pad + padding_info[i], cropped.shape[1]), :] = False
                elif i == 2:  # X axis
                    mask[:, :, start_pad:min(start_pad + padding_info[i], cropped.shape[2])] = False
                    mask[:, :, start_end_pad:min(start_end_pad + padding_info[i], cropped.shape[2])] = False
        
        # Fill padded regions with specified value
        cropped = np.where(mask, cropped, padding_value)
    
    print(f"Cropped volume shape: {cropped.shape}")
    return cropped


def save_volume(volume: np.ndarray, filepath: str):
    """Save 3D volume as multi-frame TIFF."""
    try:
        # Convert to uint8 if needed
        if volume.dtype != np.uint8:
            volume = volume.astype(np.uint8)
        
        # Try using tifffile first (better for multi-frame TIFFs)
        try:
            import tifffile
            tifffile.imwrite(filepath, volume, compression='lzw')
            print(f"Saved cropped volume to: {filepath}")
            return
        except ImportError:
            print("tifffile not available, using PIL fallback...")
        except Exception as e:
            print(f"tifffile failed, using PIL fallback: {e}")
        
        # PIL fallback method - build complete sequence then save once
        n_frames = volume.shape[0]
        
        # Create all frame images
        frames = []
        for i in range(n_frames):
            frame = Image.fromarray(volume[i], mode='L')
            frames.append(frame)
        
        # Save all frames at once
        frames[0].save(filepath, format='TIFF', compression='lzw', save_all=True, append_images=frames[1:])
        
        print(f"Saved cropped volume to: {filepath}")
        
    except Exception as e:
        raise RuntimeError(f"Error saving volume: {e}")


def main():
    parser = argparse.ArgumentParser(description='Crop 3D volume around user-determined values with selective axis padding')
    parser.add_argument('input_file', help='Input TIFF file path')
    parser.add_argument('output_file', help='Output TIFF file path')
    parser.add_argument('-t', '--target-values', type=int, nargs='+', default=[1], 
                       help='Target values to crop around (default: [1])')
    parser.add_argument('-p', '--padding', type=int, default=10,
                       help='Padding in voxels (default: 10)')
    parser.add_argument('-a', '--pad-axes', choices=['xy', 'xz', 'yz'], required=True,
                       help='Which axes to pad: xy, xz, or yz')
    parser.add_argument('--fill-value', type=int,
                       help='Value to fill padded regions with (default: use existing volume data)')
    parser.add_argument('--threshold', type=float,
                       help='Use threshold instead of target values (binarizes volume)')
    
    args = parser.parse_args()
    
    try:
        # Validate input file
        if not os.path.exists(args.input_file):
            raise FileNotFoundError(f"Input file not found: {args.input_file}")
        
        # Load volume
        print(f"Loading volume: {args.input_file}")
        volume = load_volume(args.input_file)
        
        # Apply threshold if specified
        if args.threshold is not None:
            volume = (volume > args.threshold).astype(np.uint8)
            target_values = [1]
            print(f"Applied threshold {args.threshold}, now using target values {target_values}")
        else:
            target_values = args.target_values
        
        print(f"Target values: {target_values}")
        print(f"Padding: {args.padding} voxels on axes {args.pad_axes}")
        
        # Find bounding box
        min_coords, max_coords = find_bounding_box(volume, target_values)
        
        # Apply selective padding
        volume_shape = list(volume.shape)
        padded_min, padded_max, padding_info = apply_selective_padding(
            min_coords, max_coords, volume_shape, args.padding, args.pad_axes
        )
        
        # Crop volume with optional fill value
        if args.fill_value is not None:
            print(f"Filling padded regions with value: {args.fill_value}")
            cropped_volume = crop_volume(volume, padded_min, padded_max, 
                                        args.fill_value, padding_info, 
                                        (min_coords, max_coords))
        else:
            cropped_volume = crop_volume(volume, padded_min, padded_max)
        
        # Save result
        save_volume(cropped_volume, args.output_file)
        
        # Print summary
        print("\nSummary:")
        print(f"Original volume shape: {volume.shape}")
        print(f"Cropped volume shape: {cropped_volume.shape}")
        print(f"Volume reduction: {1 - cropped_volume.size/volume.size:.2%}")
        print(f"Target voxel count: {np.sum(np.isin(cropped_volume, target_values))}")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
