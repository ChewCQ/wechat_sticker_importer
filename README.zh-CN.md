# 微信表情包批量导入工具 (Android ADB)

[English](README.md) | **简体中文**

通过 ADB 在**实体安卓手机**上自动批量导入微信自定义表情包——无需登录模拟器（避免封号风险），也不依赖旧版电脑微信（新版微信 PC 端已移除右键“添加到表情”功能）。

## 原理说明

1. 每次向手机 `/sdcard/Pictures/StickerImport/current.jpg` 推送 **1 张**图片，并触发系统媒体扫描，使其出现在微信相册选择器的最新位置。
2. 通过 `adb shell input tap` 自动点击 `+` → 选中最新图片 → 点击 **下一步** → 点击 **添加**。
3. 轮询 `dumpsys window` 检测 `EmojiCustomUI` 窗口焦点，确保微信真正上传完成并返回表情管理页后才继续下一张（不会因网络波动而错位）。
4. 每完成一张都会记录到 `imported_log.txt`，随时按 `Ctrl+C` 中断后重新运行可自动断点续传。

> **注意**：微信自定义表情上限为 **999 个**，且会自动跳过完全相同的重复图片。

## 准备工作

- **Python 3.10+**
- **ADB**（安装 [scrcpy](https://github.com/Genymobile/scrcpy) 或 Android Platform Tools 即可自带）
  - Windows 一键安装：`winget install Genymobile.scrcpy`
- **安卓手机**开启 **USB 调试**：
  - *设置 → 关于手机 → 连续点击版本号 7 次 → 开发者选项 → 开启 USB 调试*
  - *（小米 / OPPO / vivo 手机还需开启 **USB 调试（安全设置）**，否则无法模拟点击。）*

## 使用方法

### 1.（可选）批量压缩/缩放图片
```bash
pip install -r requirements.txt
python prepare_stickers.py ./my_stickers -o ./stickers_ready --max-size 512 --quality 85
```
加上 `--split-white-bg` 可自动按边缘是否为白底将图片分到 `white_bg/` 和 `other_bg/` 两个文件夹。

### 2. 批量导入到微信
1. 用数据线连接安卓手机并允许 USB 调试。
2. 在手机上打开 **微信 → 我 → 表情 → 右上角齿轮 → 添加的单个表情**。
3. 保持手机停留在 `添加的单个表情` 页面，运行：
   ```bash
   python import_stickers.py ./stickers_ready --limit 500
   ```
   *（运行期间请勿截屏或保存新图片到手机，以免影响“最新图片”的位置。）*

## 常见问题

- **不同分辨率手机坐标不准？** 脚本会通过 `adb shell wm size` 基于 `1088x2400` 自动等比缩放坐标。如果微信界面比例仍有细微差异，可微调 `import_stickers.py` 顶部的 `REF_POS`。
- **电脑同时连了多个 ADB 设备（如模拟器）？** 脚本默认优先选择 USB 实体手机，也可用 `--device <设备序列号>` 手动指定（通过 `adb devices` 查看）。
