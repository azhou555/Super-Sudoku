#!/usr/bin/env python3
"""
AI Dependencies Installer for Super Sudoku
This script helps users install the AI dependencies needed for Arlo assistant features.
"""

import subprocess
import sys
import os
from pathlib import Path

def check_pip():
    """Check if pip is available"""
    try:
        subprocess.run([sys.executable, "-m", "pip", "--version"], 
                      check=True, capture_output=True)
        return True
    except subprocess.CalledProcessError:
        return False

def install_dependencies():
    """Install AI dependencies"""
    ai_deps = [
        "langchain",
        "langchain-community", 
        "langchain-openai",
        "langchain-text-splitters",
        "openai",
        "pypdf",
        "PyPDF2"
    ]
    
    print("Installing AI dependencies for Super Sudoku...")
    print("This may take a few minutes...\n")
    
    for dep in ai_deps:
        print(f"Installing {dep}...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", dep], 
                          check=True, capture_output=True)
            print(f"✓ {dep} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to install {dep}")
            print(f"Error: {e}")
            return False
    
    return True

def main():
    print("Super Sudoku - AI Dependencies Installer")
    print("=" * 40)
    
    if not check_pip():
        print("Error: pip is not available. Please install pip first.")
        input("Press Enter to exit...")
        return
    
    print("This will install the following AI dependencies:")
    print("- langchain")
    print("- langchain-community")
    print("- langchain-openai")
    print("- langchain-text-splitters")
    print("- openai")
    print("- pypdf")
    print("- PyPDF2")
    print()
    
    response = input("Do you want to continue? (y/N): ").strip().lower()
    if response not in ['y', 'yes']:
        print("Installation cancelled.")
        input("Press Enter to exit...")
        return
    
    if install_dependencies():
        print("\n" + "=" * 40)
        print("✓ All AI dependencies installed successfully!")
        print("\nYou can now use Arlo assistant features in Super Sudoku.")
        print("Don't forget to configure your OpenAI API key in Settings.")
    else:
        print("\n" + "=" * 40)
        print("✗ Some dependencies failed to install.")
        print("Please check the errors above and try again.")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()