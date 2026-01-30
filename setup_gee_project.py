#!/usr/bin/env python
"""
Quick setup script to create a Google Cloud Project for Earth Engine
Run this if you don't have a project yet
"""

import ee
import sys
import webbrowser
import time

print("=" * 70)
print("Google Earth Engine Project Setup")
print("=" * 70)

print("\nOpening Google Cloud Console...")
print("You need to create a Cloud Project for Earth Engine.\n")

# Open the console
console_url = "https://console.cloud.google.com/projectcreate"
webbrowser.open(console_url)

print("A browser window should have opened.")
print("\nSteps:")
print("  1. Enter a Project Name (e.g., 'EcoVision')")
print("  2. Click 'CREATE'")
print("  3. Wait for it to be created (1-2 minutes)")
print("  4. Come back here and press Enter to continue")
print("\n" + "=" * 70)

input("Press Enter after creating the project...")

print("\nNow enabling Earth Engine API...")
ee_console = "https://console.cloud.google.com/apis/library/earthengine.googleapis.com"
webbrowser.open(ee_console)

print("\nSteps:")
print("  1. Click 'ENABLE'")
print("  2. Wait for it to finish")
print("  3. Come back here and press Enter")

input("Press Enter after enabling Earth Engine API...")

print("\nOpening Earth Engine Code Editor...")
code_editor = "https://code.earthengine.google.com/"
webbrowser.open(code_editor)

print("\nThe Code Editor should have opened.")
print("You should now be able to use Earth Engine!")
print("\nRun the test again:")
print("  python test_gee.py")

print("\n" + "=" * 70)
