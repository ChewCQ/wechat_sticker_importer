# WeChat Sticker Importer (Android ADB)

**English** | [简体中文](README.zh-CN.md)

Batch-import custom stickers into WeChat on your **real Android phone** via ADB — no emulator login (avoids account ban risk) and no PC WeChat client needed (since newer WeChat PC versions removed the right-click "Add to Stickers" option).

## How It Works

1. Pushes **1 sticker at a time** to `/sdcard/Pictures/StickerImport/current.jpg` and triggers Android's media scanner so it appears as the newest image in WeChat's gallery picker.
2. Uses `adb shell input tap` to tap `+` → select the newest image → tap **Next** → tap **Add**.
3. Polls `dumpsys window` (`EmojiCustomUI`) so it waits until WeChat finishes uploading before moving to the next sticker (never desyncs even if uploads vary in speed).
4. Logs each completed filename to `imported_log.txt` so you can stop (`Ctrl+C`) and resume anytime.

> **Note**: WeChat limits custom stickers to **999 total** and automatically skips exact duplicate image hashes.

## Prerequisites

- **Python 3.10+**
- **ADB** (included with [scrcpy](https://github.com/Genymobile/scrcpy) or Android Platform Tools)
  - Windows: `winget install Genymobile.scrcpy`
- **Android phone** with **USB Debugging** enabled:
  - *Settings → About phone → tap Build number 7 times → Developer options → USB debugging*
  - *(Xiaomi / OPPO / vivo users: also enable **USB debugging (Security settings)** so ADB can simulate taps.)*

## Usage

### 1. (Optional) Resize & compress your sticker images
```bash
pip install -r requirements.txt
python prepare_stickers.py ./my_stickers -o ./stickers_ready --max-size 512 --quality 85
```
Add `--split-white-bg` to separate white-background stickers (`white_bg/`) from colored-background posts (`other_bg/`).

### 2. Batch-import into WeChat
1. Plug in your Android phone via USB and allow USB debugging.
2. Open **WeChat** on your phone and go to **Me → Stickers → Gear icon → Custom Stickers** (`添加的单个表情`).
3. Keep the phone on that screen and run:
   ```bash
   python import_stickers.py ./stickers_ready --limit 500
   ```
   *(Avoid taking screenshots or saving new photos while it runs, since the script selects the newest image in the picker.)*

## Troubleshooting

- **Coordinates off on your phone?** The script auto-scales from `1088x2400` using `adb shell wm size`. If your WeChat UI layout differs slightly, adjust `REF_POS` at the top of `import_stickers.py`.
- **Multiple ADB devices connected?** Pass `--device <serial>` (see `adb devices`).
