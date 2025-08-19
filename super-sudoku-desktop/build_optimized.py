#!/usr/bin/env python3
"""
Optimized build script for Super Sudoku
Creates a lightweight version without AI dependencies bundled
"""

import subprocess
import sys
import os
import shutil
import platform

def build_optimized():
    """Build optimized version without AI dependencies"""
    
    print("Building optimized Super Sudoku (without bundled AI)...")
    print("AI features will be available if user installs AI dependencies separately")
    
    # Clean previous builds (Windows-compatible)
    if os.path.exists('build'):
        print("Cleaning build directory...")
        shutil.rmtree('build', ignore_errors=True)
    if os.path.exists('dist'):
        print("Cleaning dist directory...")
        shutil.rmtree('dist', ignore_errors=True)
        
    # Build command
    cmd = [
        'pyinstaller',
        'SuperSudoku.spec',
        '--clean',
        '--noconfirm'
    ]
    
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        print("\nBuild completed successfully!")
        
        # Determine executable name based on platform
        is_windows = platform.system().lower() == 'windows'
        exe_name = 'SuperSudoku.exe' if is_windows else 'SuperSudoku'
        exe_path = os.path.join('dist', exe_name)
        
        print(f"Executable location: {os.path.abspath(exe_path)}")
        
        # Check file size
        if os.path.exists(exe_path):
            size_bytes = os.path.getsize(exe_path)
            size_mb = size_bytes / (1024 * 1024)
            print(f"File size: {size_mb:.1f} MB")
            
            if size_mb < 500:  # Less than 500MB is good
                print("Nice build size. ")
            else:
                print("Might be some build issues, it's kinda large")
        
        print(f"\nTo run: .\\dist\\{exe_name}" if is_windows else f"\nTo run: ./dist/{exe_name}")
    else:
        print("Build failed!")
        sys.exit(1)

if __name__ == "__main__":
    build_optimized()