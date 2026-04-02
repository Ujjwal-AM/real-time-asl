"""Setup and verify the ASL Recognition project."""
import os
import sys
from pathlib import Path
import subprocess

BASE_DIR = Path(__file__).parent

print("=" * 70)
print("ASL RECOGNITION PROJECT - SETUP AND VERIFICATION")
print("=" * 70)

# Step 1: Verify Python version
print("\n[1/6] Checking Python version...")
python_version = sys.version_info
print(f"✓ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
    print("❌ Python 3.8+ required!")
    sys.exit(1)

# Step 2: Verify dataset paths
print("\n[2/6] Verifying dataset paths...")

datasets = {
    "Training Dataset": BASE_DIR / "archive(2)" / "asl_alphabet_train" / "asl_alphabet_train",
    "Test Dataset": BASE_DIR / "archive(2)" / "asl_alphabet_test" / "asl_alphabet_test",
    "Video Dataset": BASE_DIR / "archive" / "videos"
}

all_datasets_ok = True
for name, path in datasets.items():
    if path.exists():
        if path.is_dir():
            # Count items
            items = list(path.iterdir())
            print(f"✓ {name}: {path}")
            print(f"  Contains: {len(items)} items")
        else:
            print(f"✓ {name}: {path} (file)")
    else:
        print(f"❌ {name}: NOT FOUND at {path}")
        all_datasets_ok = False

if not all_datasets_ok:
    print("\n⚠️  Some datasets are missing. Please check the paths.")

# Step 3: Check training dataset structure
print("\n[3/6] Analyzing training dataset...")
train_dir = datasets["Training Dataset"]
if train_dir.exists():
    class_folders = [f for f in train_dir.iterdir() if f.is_dir()]
    print(f"✓ Found {len(class_folders)} classes:")
    
    total_images = 0
    for folder in sorted(class_folders):
        images = list(folder.glob("*.jpg")) + list(folder.glob("*.png"))
        image_count = len(images)
        total_images += image_count
        status = "✓" if image_count > 0 else "⚠️ "
        print(f"  {status} {folder.name:15s}: {image_count:5d} images")
    
    print(f"\n  Total training images: {total_images}")
    
    if total_images == 0:
        print("  ❌ No training images found! Please check dataset.")
else:
    print("❌ Training directory not found!")

# Step 4: Check test dataset
print("\n[4/6] Analyzing test dataset...")
test_dir = datasets["Test Dataset"]
if test_dir.exists():
    test_images = list(test_dir.glob("*.jpg")) + list(test_dir.glob("*.png"))
    print(f"✓ Found {len(test_images)} test images")
    if len(test_images) > 0:
        print(f"  Sample files: {', '.join([img.name for img in test_images[:5]])}")
else:
    print("❌ Test directory not found!")

# Step 5: Create necessary directories
print("\n[5/6] Creating necessary directories...")
directories_to_create = [
    BASE_DIR / "model",
    BASE_DIR / "logs",
    BASE_DIR / "results"
]

for directory in directories_to_create:
    directory.mkdir(parents=True, exist_ok=True)
    print(f"✓ {directory.name}/ directory ready")

# Step 6: Check dependencies
print("\n[6/6] Checking Python dependencies...")
required_packages = [
    "tensorflow",
    "numpy",
    "pillow",
    "matplotlib",
    "fastapi",
    "uvicorn",
    "streamlit",
    "opencv-python",
    "requests",
    "pyttsx3"
]

missing_packages = []
for package in required_packages:
    try:
        __import__(package.replace("-", "_"))
        print(f"✓ {package}")
    except ImportError:
        print(f"❌ {package} - NOT INSTALLED")
        missing_packages.append(package)

# Summary
print("\n" + "=" * 70)
print("VERIFICATION SUMMARY")
print("=" * 70)

if all_datasets_ok and len(missing_packages) == 0:
    print("✓ All checks passed! System is ready.")
    print("\nNext steps:")
    print("1. Train the model:")
    print("   python train_model_fixed.py")
    print("\n2. Test the model:")
    print("   python test_model.py")
    print("\n3. Start the application:")
    print("   Terminal 1: python -m backend.main")
    print("   Terminal 2: streamlit run frontend/app.py")
else:
    if not all_datasets_ok:
        print("⚠️  Dataset issues detected. Please verify dataset paths.")
    
    if len(missing_packages) > 0:
        print(f"\n❌ Missing {len(missing_packages)} package(s).")
        print("\nInstall missing packages:")
        print(f"   pip install {' '.join(missing_packages)}")
        print("\nOr install all requirements:")
        print("   pip install -r requirements.txt")

print("=" * 70)

# Create a quick reference file
quick_ref_path = BASE_DIR / "QUICK_START.txt"
with open(quick_ref_path, 'w') as f:
    f.write("=" * 70 + "\n")
    f.write("ASL RECOGNITION - QUICK START GUIDE\n")
    f.write("=" * 70 + "\n\n")
    
    f.write("DATASET PATHS:\n")
    f.write("-" * 70 + "\n")
    for name, path in datasets.items():
        f.write(f"{name}:\n")
        f.write(f"  {path}\n\n")
    
    f.write("\nTRAINING WORKFLOW:\n")
    f.write("-" * 70 + "\n")
    f.write("1. Verify setup:\n")
    f.write("   python setup_and_verify.py\n\n")
    f.write("2. Install dependencies:\n")
    f.write("   pip install -r requirements.txt\n\n")
    f.write("3. Train model:\n")
    f.write("   python train_model_fixed.py\n\n")
    f.write("4. Test model:\n")
    f.write("   python test_model.py\n\n")
    
    f.write("\nRUNNING THE APPLICATION:\n")
    f.write("-" * 70 + "\n")
    f.write("Terminal 1 - Backend:\n")
    f.write("   python -m backend.main\n\n")
    f.write("Terminal 2 - Frontend:\n")
    f.write("   streamlit run frontend/app.py\n\n")
    
    f.write("\nTROUBLESHOOTING:\n")
    f.write("-" * 70 + "\n")
    f.write("- If model not found: Run training first\n")
    f.write("- If backend fails: Check port 8000 is free\n")
    f.write("- If frontend fails: Check port 8501 is free\n")
    f.write("- If camera fails: Close other apps using webcam\n")
    f.write("=" * 70 + "\n")

print(f"\n✓ Quick reference saved to: {quick_ref_path}")
