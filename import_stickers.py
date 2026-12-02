import argparse
import glob
import os
import re
import shutil
import subprocess
import time

REMOTE_DIR = "/sdcard/Pictures/StickerImport"
REMOTE_FILE = f"{REMOTE_DIR}/current.jpg"

# Reference coordinates calibrated on 1088x2400 (WeChat Android Custom Stickers)
REF_W, REF_H = 1088, 2400
REF_POS = {
    "plus": (110, 370),         # '+' button on EmojiCustomUI
    "second_tile": (480, 310),  # Checkbox of newest image (tile #2, right of camera)
    "next": (940, 2320),        # 'Next' / '下一步' button
    "add": (940, 2290),         # Green 'Add' / '添加' button
}


def find_adb(user_adb: str | None) -> str:
    if user_adb:
        return user_adb
    found = shutil.which("adb")
    if found:
        return found
    # Check common Windows WinGet scrcpy location
    local_app = os.environ.get("LOCALAPPDATA", "")
    winget_dir = os.path.join(local_app, "Microsoft", "WinGet", "Packages")
    if os.path.isdir(winget_dir):
        for root, _, files in os.walk(winget_dir):
            if "adb.exe" in files:
                return os.path.join(root, "adb.exe")
    raise FileNotFoundError("adb not found in PATH. Install Android Platform Tools or scrcpy, or pass --adb.")


def detect_device(adb_path: str, user_device: str | None) -> str:
    if user_device:
        return user_device
    res = subprocess.run([adb_path, "devices"], capture_output=True, text=True, check=True)
    devices = []
    for line in res.stdout.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 2 and parts[1] == "device":
            devices.append(parts[0])
    # Prefer physical USB devices over emulator TCP/IP addresses (127.0.0.1:...)
    usb_devices = [d for d in devices if not d.startswith("127.0.0.1:") and not d.startswith("emulator-")]
    if usb_devices:
        return usb_devices[0]
    if devices:
        return devices[0]
    raise RuntimeError("No authorized Android devices found. Check USB debugging and run 'adb devices'.")


def get_screen_size(adb_path: str, device: str) -> tuple[int, int]:
    res = subprocess.run([adb_path, "-s", device, "shell", "wm", "size"], capture_output=True, text=True, check=True)
    m = re.search(r"(\d+)x(\d+)", res.stdout)
    if not m:
        return REF_W, REF_H
    return int(m.group(1)), int(m.group(2))


def scale_pos(pos: tuple[int, int], w: int, h: int) -> tuple[int, int]:
    return (round(pos[0] * w / REF_W), round(pos[1] * h / REF_H))


def adb_cmd(adb_path: str, device: str, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run([adb_path, "-s", device, *args], capture_output=True, text=True, check=check)


def tap(adb_path: str, device: str, pos: tuple[int, int]) -> None:
    adb_cmd(adb_path, device, "shell", "input", "tap", str(pos[0]), str(pos[1]))


def scan_media(adb_path: str, device: str, path: str) -> None:
    adb_cmd(
        adb_path,
        device,
        "shell",
        "am",
        "broadcast",
        "-a",
        "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
        "-d",
        f"file://{path}",
    )


def wait_until_focus(adb_path: str, device: str, substring: str, timeout: float = 15.0, negate: bool = False) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        res = adb_cmd(adb_path, device, "shell", "dumpsys window | grep mCurrentFocus", check=False)
        matched = substring in res.stdout
        if (not matched) if negate else matched:
            return True
        time.sleep(0.25)
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch import WeChat custom stickers on Android via ADB")
    parser.add_argument("folder", help="Folder containing sticker images (.jpg/.png/.gif/.webp)")
    parser.add_argument("--adb", default=None, help="Path to adb executable (auto-detected by default)")
    parser.add_argument("--device", default=None, help="ADB device serial (auto-detects USB phone by default)")
    parser.add_argument("--log", default="imported_log.txt", help="Progress log file (default: imported_log.txt)")
    parser.add_argument("--limit", type=int, default=500, help="Max stickers to import in this run (default: 500)")
    args = parser.parse_args()

    adb_path = find_adb(args.adb)
    device = detect_device(adb_path, args.device)
    w, h = get_screen_size(adb_path, device)
    pos = {k: scale_pos(v, w, h) for k, v in REF_POS.items()}
    print(f"Using device {device} ({w}x{h}) -> scaled coords: {pos}")

    files = []
    for ext in ("*.jpg", "*.jpeg", "*.png", "*.gif", "*.webp"):
        files.extend(glob.glob(os.path.join(args.folder, ext)))
    files.sort()

    done_set = set()
    if os.path.exists(args.log):
        with open(args.log, "r", encoding="utf-8") as f:
            done_set = {line.strip() for line in f if line.strip()}

    pending = [f for f in files if os.path.basename(f) not in done_set]
    to_run = pending[: args.limit]
    print(f"Total: {len(files)} | Already done: {len(done_set)} | Running now: {len(to_run)}")

    adb_cmd(adb_path, device, "shell", "mkdir", "-p", REMOTE_DIR)
    adb_cmd(adb_path, device, "shell", "svc", "power", "stayon", "usb")

    try:
        for idx, path in enumerate(to_run, 1):
            name = os.path.basename(path)
            if not wait_until_focus(adb_path, device, "EmojiCustomUI", timeout=10.0):
                print("Error: Phone is not on WeChat Custom Stickers (EmojiCustomUI). Stopping.")
                break

            print(f"[{idx}/{len(to_run)}] Importing {name}...", flush=True)
            adb_cmd(adb_path, device, "push", path, REMOTE_FILE)
            scan_media(adb_path, device, REMOTE_FILE)
            time.sleep(0.7)

            tap(adb_path, device, pos["plus"])
            if not wait_until_focus(adb_path, device, "EmojiCustomUI", timeout=5.0, negate=True):
                tap(adb_path, device, pos["plus"])
                if not wait_until_focus(adb_path, device, "EmojiCustomUI", timeout=5.0, negate=True):
                    print("  Failed to open gallery picker. Stopping.")
                    break
            time.sleep(0.6)

            tap(adb_path, device, pos["second_tile"])
            time.sleep(0.4)
            tap(adb_path, device, pos["next"])
            time.sleep(1.0)

            tap(adb_path, device, pos["add"])
            if not wait_until_focus(adb_path, device, "EmojiCustomUI", timeout=20.0):
                print("  Timed out waiting for upload to finish. Stopping.")
                break
            time.sleep(0.3)

            adb_cmd(adb_path, device, "shell", "rm", "-f", REMOTE_FILE)
            scan_media(adb_path, device, REMOTE_FILE)

            with open(args.log, "a", encoding="utf-8") as f:
                f.write(name + "\n")
    except KeyboardInterrupt:
        print("\nStopped by user. Progress saved.")
    finally:
        adb_cmd(adb_path, device, "shell", "rm", "-f", REMOTE_FILE)
        scan_media(adb_path, device, REMOTE_FILE)
        adb_cmd(adb_path, device, "shell", "svc", "power", "stayon", "false")
        print("Done!")


if __name__ == "__main__":
    main()
