"""
Weapons Model Download Helper
Provides instructions and links for downloading weapons detection models
"""

import webbrowser
import sys
from pathlib import Path

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*70)
    print(text)
    print("="*70 + "\n")

def main():
    """Main function"""
    
    print_header("WEAPONS DETECTION MODEL DOWNLOAD")
    
    print("To enable accurate weapon detection, you need a specialized YOLO model.")
    print("\nRecommended Models:")
    print()
    
    print("1. Roboflow Universe - Weapon Detection")
    print("   URL: https://universe.roboflow.com/")
    print("   Search for: 'weapon detection' or 'gun knife detection'")
    print("   Format: YOLOv8 PyTorch (.pt)")
    print()
    
    print("2. Popular Models:")
    print("   - Weapon Detection (Guns, Knives)")
    print("   - Sharp Objects Detection")
    print("   - Firearms Detection")
    print()
    
    print("3. Download Steps:")
    print("   a. Visit Roboflow Universe")
    print("   b. Search for weapon detection models")
    print("   c. Choose a model with good accuracy")
    print("   d. Download in YOLOv8 PyTorch format")
    print("   e. Save to: crowd_intel/models/weapon-detection.pt")
    print()
    
    print("4. Update Configuration:")
    print("   Edit config.json:")
    print('   "detection": {')
    print('     "model": "models/weapon-detection.pt"')
    print('   }')
    print()
    
    print_header("ALTERNATIVE: TRAIN YOUR OWN MODEL")
    
    print("You can also train a custom model:")
    print()
    print("1. Collect weapon images")
    print("2. Annotate with Roboflow")
    print("3. Export as YOLOv8 dataset")
    print("4. Train using Ultralytics:")
    print()
    print("   from ultralytics import YOLO")
    print("   model = YOLO('yolov8n.pt')")
    print("   model.train(data='weapons.yaml', epochs=100)")
    print()
    
    print_header("QUICK START")
    
    print("For testing purposes, the system currently uses the general YOLO model.")
    print("It can detect some objects but won't be accurate for weapons.")
    print()
    
    response = input("Open Roboflow Universe in browser? (y/n): ")
    if response.lower() == 'y':
        print("\nOpening browser...")
        webbrowser.open("https://universe.roboflow.com/search?q=weapon%20detection")
        print("✓ Browser opened")
    
    print("\n" + "="*70)
    print("For more information, see: GET_WEAPONS_MODEL.md")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
