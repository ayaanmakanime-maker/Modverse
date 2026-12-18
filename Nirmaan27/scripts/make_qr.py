"""Generate the registration QR code from the exact URL in config, then verify it decodes."""
import json, sys, pathlib
import qrcode, cv2, numpy as np
from qrcode.constants import ERROR_CORRECT_Q
ROOT = pathlib.Path(__file__).resolve().parents[1]
cfg = json.loads((ROOT / "config/nirmaan27.json").read_text())
url = cfg["event"]["registrationUrl"]
qr = qrcode.QRCode(error_correction=ERROR_CORRECT_Q, box_size=20, border=4)
qr.add_data(url); qr.make(fit=True)
# dark modules on ivory: high contrast, scanner friendly
img = qr.make_image(fill_color=(5, 3, 10), back_color=(255, 250, 240)).convert("RGB")
for p in [ROOT / "assets/qr/registration_qr.png", ROOT / "remotion/public/qr/registration_qr.png"]:
    p.parent.mkdir(parents=True, exist_ok=True); img.save(p)
arr = cv2.imread(str(ROOT / "assets/qr/registration_qr.png"))
data, pts, _ = cv2.QRCodeDetector().detectAndDecode(arr)
ok = data == url
print(json.dumps({"version": qr.version, "modules": qr.modules_count, "size": img.size, "decoded": data, "matches": ok}, indent=1))
(ROOT / "assets/qr/registration_qr.verify.json").write_text(json.dumps({"url": url, "decoded": data, "matches": ok, "version": qr.version, "ecc": "Q"}, indent=1))
sys.exit(0 if ok else 1)
