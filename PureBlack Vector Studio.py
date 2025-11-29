import os
import subprocess
import numpy as np
from PIL import Image
from collections import defaultdict
import math
import getpass  

# 📁 Input / Output folders
input_folder = "input_images"
temp_folder = "temp_bw"
output_svg_folder = "output_svg"
output_eps_folder = "output_eps"
output_group_folder = "output_groups"

for folder in [input_folder, temp_folder, output_svg_folder, output_eps_folder, output_group_folder]:
    os.makedirs(folder, exist_ok=True)

BLACK_THRESHOLD = 120  # black shape isolation
FINAL_SIZE = (3000, 3000)  # 3000×3000 px
PPI = 300

# 🔍 Ghostscript path detection (Windows + others)
def get_gs_command():
    if os.name == "nt":
        possible = [
            r"C:\Program Files\gs\gs10.06.0\bin\gswin64c.exe",
            r"C:\Program Files\gs\gs10.05.0\bin\gswin64c.exe",
            r"C:\Program Files (x86)\gs\gs10.06.0\bin\gswin32c.exe",
            r"C:\Program Files (x86)\gs\gs10.05.0\bin\gswin32c.exe",
        ]
        for path in possible:
            if os.path.isfile(path):
                return path
        return "gswin64c"
    else:
        return "gs"

GS_CMD = get_gs_command()

# 🌀 Convert EPS → CMYK EPS @300PPI + fixed canvas size (silent mode)
def convert_to_cmyk_eps(input_eps, output_eps):
    subprocess.run([
        GS_CMD,
        "-dNOPAUSE", "-dBATCH", "-dSAFER",
        "-sDEVICE=eps2write",
        "-dUseCIEColor",
        f"-r{PPI}",
        "-dEPSCrop",
        f"-sOutputFile={output_eps}",
        input_eps
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

# 🧠 Image → PBM (black/white mask)
def raster_to_pbm(image_path, pbm_path):
    img = Image.open(image_path).convert("L")
    data = np.array(img)
    mask = data < BLACK_THRESHOLD
    bw = Image.fromarray(np.where(mask, 0, 255).astype(np.uint8))
    bw.save(pbm_path, format="PPM")

# 📐 Center and scale image to 3000×3000
def center_scale_to_canvas(image: Image.Image, size=(3000,3000), scale_factor=0.85):
    w, h = image.size
    target_w, target_h = size
    scale = min(target_w / w, target_h / h) * scale_factor
    new_w = int(w * scale)
    new_h = int(h * scale)
    img_resized = image.resize((new_w, new_h), Image.LANCZOS)
    canvas = Image.new("L", size, 255)
    offset_x = (target_w - new_w) // 2
    offset_y = (target_h - new_h) // 2
    canvas.paste(img_resized, (offset_x, offset_y))
    return canvas

print("🔄 Processing images...")

groups = defaultdict(list)

# 🖼️ Step 1: Process individual images
for filename in os.listdir(input_folder):
    if filename.lower().endswith((".png", ".jpg", ".jpeg")):
        base_name = os.path.splitext(filename)[0]
        prefix = ''.join([c for c in base_name if not c.isdigit()]).rstrip("_-") or base_name

        img_path = os.path.join(input_folder, filename)
        pbm_path = os.path.join(temp_folder, base_name + ".pbm")
        raster_to_pbm(img_path, pbm_path)

        svg_path = os.path.join(output_svg_folder, base_name + ".svg")
        raw_eps = os.path.join(output_eps_folder, base_name + "_raw.eps")
        final_eps = os.path.join(output_eps_folder, base_name + ".eps")

        subprocess.run(["potrace", "-s", "-o", svg_path, pbm_path],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        subprocess.run(["potrace", "-e", "-o", raw_eps, pbm_path],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

        convert_to_cmyk_eps(raw_eps, final_eps)
        os.remove(raw_eps)

        groups[prefix].append(pbm_path)
        print(f"✅ {filename} → EPS + SVG (CMYK) saved")

# 🧩 Step 2: Group merge → one EPS per prefix
for prefix, pbms in groups.items():
    count = len(pbms)
    images = [Image.open(p).convert("L") for p in pbms]
    cols = math.ceil(math.sqrt(count))
    rows = math.ceil(count / cols)
    w, h = images[0].size

    composite = Image.new("L", (cols * w, rows * h), 255)
    for idx, img in enumerate(images):
        r = idx // cols
        c = idx % cols
        composite.paste(img, (c * w, r * h))

    composite_fixed = center_scale_to_canvas(composite, FINAL_SIZE)
    merged_pbm = os.path.join(temp_folder, f"{prefix}_merged.pbm")
    composite_fixed.save(merged_pbm, format="PPM")

    raw_group_eps = os.path.join(output_group_folder, f"{prefix}_final_raw.eps")
    final_group_eps = os.path.join(output_group_folder, f"{prefix}_final.eps")

    subprocess.run(["potrace", "-e", "-o", raw_group_eps, merged_pbm],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    convert_to_cmyk_eps(raw_group_eps, final_group_eps)
    os.remove(raw_group_eps)

    print(f"📂 Group EPS created (CMYK, centered 3000×3000): {final_group_eps}")

# ✅ Final success message
print("\n🎉 Image processing complete! Aapke output folders mein sari files generate ho chuki hain.")
print(f"📁 SVG: {output_svg_folder}")
print(f"📁 EPS (Single): {output_eps_folder}")
print(f"📁 EPS (Grouped): {output_group_folder}")

# --- Personalized Roman Urdu Footer ---
CONTACT_NAME = "Qaisar Rafique"
CONTACT_NUMBER = "0305-7425107"

print(f"\n 🖥️  {getpass.getuser()} 📝  Agar aap ko tool mein koi bhi changes chahiye ho, : 🛠️  {CONTACT_NAME}:📥 {CONTACT_NUMBER} ")
