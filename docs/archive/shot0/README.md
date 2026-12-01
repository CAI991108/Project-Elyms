# Shot 0 本地实验（2026-11-12，历史）

这里是 2026-11-12 的桌面原生终端实验，**不是当前流程**。

当前唯一输入是上游 git 里的：

    assets/bundles/shot0-2026-11-13

契约 v3 / 19 单元 / 1,783 帧 / transparency: none。引擎 #12 已完成，能直接读。

当前预览/校验：

    python tools/check_bundle.py assets/bundles/shot0-2026-11-13
    python tools/preview/play_bundle.py assets/bundles/shot0-2026-11-13 --unit pose-01-idle

下一步是看 L1 160 的终端原生清晰度，决定 L1 够不够；2× 需要 L2，不是这套 L1 kit。

## 保留

- take0.sh / stop0.sh / term-a.sh / term-b.sh：旧 Hyprland 录制实验
- renders/shot0-native.mp4：旧原生终端预览
- POST.md / SHOT-0.md：旧记录
- bundles/clip-01-cutout-termbg：旧实验 bundle

## 已移除

- import_pose.py、RAW-CUT.md：已被上游 tools/shot0/to_bundle.py 取代
- pose-idle / 6 段 clip 蒙太奇：已否并清理
