import os
import subprocess
import sys
import shutil

def install(package):
    subprocess.check_call([sys.executable, "-m", "pip", "install", package])

# 1. Install Python libraries
modules = ["Pillow", "numpy", "customtkinter"]
for m in modules:
    try:
        __import__(m.lower())
        print(f"✅ {m} already installed")
    except ImportError:
        print(f"📦 Installing {m} ...")
        install(m)

# 2. Check Potrace
print("\n🔍 Checking Potrace...")
potrace_exists = False
if os.name == "nt":
    for path in os.environ["PATH"].split(os.pathsep):
        exe_path = os.path.join(path, "potrace.exe")
        if os.path.isfile(exe_path):
            potrace_exists = True
            break
else:
    potrace_exists = shutil.which("potrace") is not None

if potrace_exists:
    print("✅ Potrace is installed and available in PATH.")
else:
    print("⚠️ Potrace not found! Please download it from:")
    print("👉 https://potrace.sourceforge.net/")
    if os.name == "nt":
        print("📌 Move potrace.exe to C:\\Windows\\ folder after download.")

# 3. Check Ghostscript (gs)
print("\n🔍 Checking Ghostscript...")
ghostscript_exists = False
if os.name == "nt":
    for path in os.environ["PATH"].split(os.pathsep):
        exe_path = os.path.join(path, "gswin64c.exe")
        if os.path.isfile(exe_path):
            ghostscript_exists = True
            break
else:
    ghostscript_exists = shutil.which("gs") is not None

if ghostscript_exists:
    print("✅ Ghostscript is installed and available in PATH.")
else:
    print("⚠️ Ghostscript not found!")
    print("👉 Download for Windows: https://ghostscript.com/releases/gsdnld.html")
    print("👉 macOS: brew install ghostscript")
    print("👉 Linux: sudo apt install ghostscript")
