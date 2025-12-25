"""
Test script to manually launch Electron overlay
Run this to debug Electron launch issues
"""

import os
import subprocess
import sys
import time

def test_electron_launch():
    """Test launching Electron overlay"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    react_overlay_dir = os.path.join(current_dir, 'react_overlay')
    
    print(f"React overlay directory: {react_overlay_dir}")
    print(f"Directory exists: {os.path.exists(react_overlay_dir)}")
    
    if not os.path.exists(react_overlay_dir):
        print("ERROR: React overlay directory not found!")
        return
    
    node_modules = os.path.join(react_overlay_dir, 'node_modules')
    print(f"node_modules exists: {os.path.exists(node_modules)}")
    
    package_json = os.path.join(react_overlay_dir, 'package.json')
    print(f"package.json exists: {os.path.exists(package_json)}")
    
    if not os.path.exists(node_modules):
        print("\nERROR: Dependencies not installed!")
        print("Please run: cd react_overlay && npm install")
        return
    
    print("\nLaunching Electron...")
    print("Command: npm run electron:dev")
    print(f"Working directory: {react_overlay_dir}")
    
    if sys.platform == 'win32':
        # Windows - show output
        process = subprocess.Popen(
            'npm run electron:dev',
            cwd=react_overlay_dir,
            shell=True
        )
        print(f"Process started with PID: {process.pid}")
        print("Electron window should appear in a few seconds...")
        print("Press Ctrl+C to stop")
        
        try:
            process.wait()
        except KeyboardInterrupt:
            print("\nStopping Electron...")
            process.terminate()
    else:
        # Linux/Mac
        process = subprocess.Popen(
            ['npm', 'run', 'electron:dev'],
            cwd=react_overlay_dir
        )
        print(f"Process started with PID: {process.pid}")
        process.wait()

if __name__ == "__main__":
    test_electron_launch()

