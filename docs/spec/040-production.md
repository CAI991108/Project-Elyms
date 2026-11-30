# 040 · 生产

> 状态：骨架（2026-11-08）。不是决定。

## 决定

- 片子的渲染核心是纯函数：状态 + 时间 → 帧缓冲；同一输入 → 同一帧。
- 生产要可恢复：state / checkpoint 记录阶段、证据、下一步。
- 评审要区分「机器可判定」与「需要品味」：前者用脚本，后者用人/模型判断。

## 阶段（骨架）

research → proposal → script → shot plan → assets → frames → edit → compose → review

## 门（骨架）

- **审批门**：proposal / script / shot plan / assets / publish 停一次。
- **预合成校验**：delivery promise（TUI 字符格、无 3D、不绑骨）、slideshow risk、renderer 存在。
- **渲染后自检**：ffprobe、抽帧、音频峰值、字幕/歌词位置、promise。
- **决策审计**：每个风格/技术选择留备选、置信度、理由。
- **预算**：estimate → reserve → reconcile；单次阈值与总上限。

## 开着的口

- 每道门的触发条件、检查项、失败动作 → #14
- 10 秒样片的门怎么跑 → #14
- 预算上限 → 未定

## 证据

- inbox 010（切点自检）、016（分阶段门/细节清单）、017（审批/预合成/自检/审计）、007（确定性检测）
- #7 出片管线

## 关联票

- #14 片子生产治理与验收
