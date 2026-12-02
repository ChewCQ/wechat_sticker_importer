# WeChat Sticker Importer (Android ADB)

**English** | [简体中文](#中文说明)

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

> **Prepare your images first**: Put all your sticker images into one folder (e.g. `./my_stickers`). Supported formats: `.jpg`, `.jpeg`, `.png`, `.gif`, `.webp` (WeChat requires each sticker to be under ~1 MB). If you have animated `.gif` stickers, skip Step 1 for them and pass them directly to `import_stickers.py`.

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
4. **Put your phone down and leave it unattended:**
   - The script automatically keeps your screen awake while plugged in (`svc power stayon usb`), so you don't need to touch the phone while it runs.
   - Avoid locking the screen, switching apps, taking screenshots, or saving new photos (the script always picks the newest image in the gallery).
   - **Need your phone back mid-run?** Press `Ctrl+C` in the terminal—it cleans up the temp file, restores normal screen sleep, and saves progress to `imported_log.txt`. Plug back in and re-run the same command anytime to resume.

## Troubleshooting

- **Coordinates off on your phone?** The script auto-scales from `1088x2400` using `adb shell wm size`. If your WeChat UI layout differs slightly, adjust `REF_POS` at the top of `import_stickers.py`.
- **Multiple ADB devices connected?** Pass `--device <serial>` (see `adb devices`).
- **Missed a sticker earlier?** Open `imported_log.txt`, delete the line(s) for any missing filename(s), save, and re-run the script — it will automatically re-import only the missing ones while skipping everything else in the log.

---

## 中文说明

[English](#wechat-sticker-importer-android-adb) | **简体中文**

通过 ADB 在**实体安卓手机**上自动批量导入微信自定义表情包——无需登录模拟器（避免封号风险），也不依赖旧版电脑微信（新版微信 PC 端已移除右键“添加到表情”功能）。

### 原理说明

1. 每次向手机 `/sdcard/Pictures/StickerImport/current.jpg` 推送 **1 张**图片，并触发系统媒体扫描，使其出现在微信相册选择器的最新位置。
2. 通过 `adb shell input tap` 自动点击 `+` → 选中最新图片 → 点击 **下一步** → 点击 **添加**。
3. 轮询 `dumpsys window` 检测 `EmojiCustomUI` 窗口焦点，确保微信真正上传完成并返回表情管理页后才继续下一张（不会因网络波动而错位）。
4. 每完成一张都会记录到 `imported_log.txt`，随时按 `Ctrl+C` 中断后重新运行可自动断点续传。

> **注意**：微信自定义表情上限为 **999 个**，且会自动跳过完全相同的重复图片。

### 准备工作

- **Python 3.10+**
- **ADB**（安装 [scrcpy](https://github.com/Genymobile/scrcpy) 或 Android Platform Tools 即可自带）
- Windows 一键安装：`winget install Genymobile.scrcpy`
- **安卓手机**开启 **USB 调试**：
- *设置 → 关于手机 → 连续点击版本号 7 次 → 开发者选项 → 开启 USB 调试*
- *（小米 / OPPO / vivo 手机还需开启 **USB 调试（安全设置）**，否则无法模拟点击。）*

### 使用方法

> **提前准备好图片文件夹**：把所有想导入的表情包图片放进同一个文件夹（例如 `./my_stickers`）。支持格式：`.jpg`、`.jpeg`、`.png`、`.gif`、`.webp`（微信要求单张表情不超过约 1 MB）。如果有**动态 `.gif` 表情**，请跳过第 1 步压缩，直接交给 `import_stickers.py` 导入即可。

#### 1.（可选）批量压缩/缩放图片
```bash
pip install -r requirements.txt
python prepare_stickers.py ./my_stickers -o ./stickers_ready --max-size 512 --quality 85
```
加上 `--split-white-bg` 可自动按边缘是否为白底将图片分到 `white_bg/` 和 `other_bg/` 两个文件夹。

#### 2. 批量导入到微信
1. 用数据线连接安卓手机并允许 USB 调试。
2. 在手机上打开 **微信 → 我 → 表情 → 右上角齿轮 → 添加的单个表情**。
3. 保持手机停留在 `添加的单个表情` 页面，运行：
   ```bash
   python import_stickers.py ./stickers_ready --limit 500
   ```
4. **放下手机即可自动运行：**
   - 脚本会自动开启 USB 充电常亮（`svc power stayon usb`），运行期间无需手动点击或保持屏幕唤醒。
   - 请勿锁屏、切换应用、截屏或保存新图片（脚本默认选择相册中最新的一张图）。
   - **中途需要拿回手机？** 在终端按 `Ctrl+C` 即可安全停止——脚本会自动清理临时文件、恢复正常息屏设置，并将进度保存在 `imported_log.txt`。下次插回数据线运行同一命令即可断点续传。

### 常见问题

- **不同分辨率手机坐标不准？** 脚本会通过 `adb shell wm size` 基于 `1088x2400` 自动等比缩放坐标。如果微信界面比例仍有细微差异，可微调 `import_stickers.py` 顶部的 `REF_POS`。
- **电脑同时连了多个 ADB 设备（如模拟器）？** 脚本默认优先选择 USB 实体手机，也可用 `--device <设备序列号>` 手动指定（通过 `adb devices` 查看）。
- **中途漏掉某几张表情？** 打开 `imported_log.txt`，删掉对应漏传图片的文件名那几行并保存，然后重新运行脚本——程序会自动补传被删掉记录的图片，并跳过日志中已有的其余图片。
