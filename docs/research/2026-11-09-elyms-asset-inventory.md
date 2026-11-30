# 曳尔沐（`090_elyms`）资产名清单 —— 1.5 客户端解包

> 票 [#19](https://github.com/CAI991108/Project-Elyms/issues/19) 产出 A。**只含名字，不含任何文件。**
> 取数：2026-11-09，本机国服 1.5 客户端（`PatchPaks`，2026-11-06）。方法与密钥见 [NTE 解包：密钥、命令、失效后去哪找](2026-11-09-nte-unpack-key-and-toolchain.md)。
> 许可：**未授权 · 只作 L3 参照 · 不可公开分发**（#16 台账第一行，见 `docs/spec/050-assets.md`）。

## 0. 结论

- 内部名 **`090_elyms`**，只存在于 1.5 的 `PatchPaks`（基础包 `Paks` 里 0 条）→ 确是 1.5 新增角色。
- 与她相关的路径 **5,188** 条，去重后 **3,359** 个唯一资产名。
- 动作 **521** 个唯一资产名（另有 649 条 `Exe01_NPC029/030_*` 演出 montage）。
- NPC 互动 **23 个 act** —— 最接近 ADR-0001 所说的「离散习惯」的一层。
- 时装 **4 套**：base / fashion1 / fashion2 / nighty，各带独立骨骼与发型、挂件。
- 语音 **3 条 Wwise 事件**（NPC024 / NPC027 / NPC029，各一条 `SSC_ELYMS_001`）。
- **台词不在 `.locres`**：546,259 条路径里 `.locres` 为 0；文本在 `Content/Text/**/ST_*.uasset`（StringTable）。产出 B 因此改道，见 §8。

## 1. 复现

```powershell
$r = "work\retoc-test\retoc.exe"
$k = "<key，见 2026-11-09-nte-unpack-key-and-toolchain.md>"
$c = "C:\Program Files\Neverness To Everness\Client\WindowsNoEditor\HT\Content"

& $r --aes-key $k list --path --all "$c\Paks"      > "work\nte_extract\list-Paks.txt"
& $r --aes-key $k list --path --all "$c\PatchPaks" > "work\nte_extract\list-PatchPaks.txt"
```

然后在两份清单里按 `090_elyms`（大小写不敏感）过滤。全量 546,259 条路径，她占 5,188 条。

## 2. 动作（#5 的直接输入）

### 2.1 族分布（521 条唯一名，`Characters/Player/090_elyms/animation/`）

| 族 | 数量 | 说明 / 例子 |
| --- | --- | --- |
| `base` | 245 | 移动与基础姿态；内部再分 selfie 74、climb 27、sprintacross 20、slowacross 18、jumpdown 12、jump 11、run 11、sprint 10、special 9、stand 7、sprintvault 5、walk 5、airacross 4 |
| `Elyms_*`（other） | 69 | 不带 `char_` 前缀的一层：`Elyms_Aim*`、`Elyms_Melee1..5`、`Elyms_UltraSkill*`、UI 转场 `UI_Elyms_StandtoDisk` / `DisktoTetris` / `TetristoStand`、时装秀 `Fashionshow_Fashion_1090_*` |
| 麻将 | 5 | `char_player_1090_Mahjong_*`，不是她本体 |
| `climb` | 48 | `climb_slowdown_loopL/R`、`climb_sprintL_start` |
| `skill` | 42 | 见 2.3 |
| `interaction` | 23 | `interaction_containment`、`interaction_DiceTreasurebox` |
| `swim` | 18 | `swim_loop`、`Swim_InBS`、`swim_die` |
| `ui` | 15 | `ui_stand_disk`、`ui_stand_disk_selfie` |
| `gliding` | 12 | `gliding_airend`、`Gliding_BS` |
| `combat` | 10 | `combat_diaupbe/uploop/upup` |
| `die` | 5 | `die_diaup`、`die_stand` |
| fashion / nighty 皮肤 UI | 7 | `fashion1_skin_base_ui_idle` 等 |
| `impact` | 3 | `impact_reaction_{run,sprint,walk}_BS` |
| `WalkRun` | 2 | `WalkRun_L/R` |
| 单件 blendspace / 相机 / CAS | 15 | `GlidingLandedMobileBS1D`、`NormalVinesBS`、`cam_char_elyms_skill_ultraskill2_1` |

### 2.2 NPC 互动（23 个 act，`Characters/Npc/NPC_030/ACTanimation/`）

每个 act 有 `_start` / `_loop` / `_end` 与 `_Montage` 变体，共 82 个文件。这是「习惯库」最直接的候选集：

| act | 含义 | act | 含义 |
| --- | --- | --- | --- |
| `born` | 登场 | `message` | 看消息 |
| `greet` | 打招呼 | `draw` | 画画 |
| `hug_{f,m}` | 拥抱（双人版） | `latteart` | 拉花 |
| `givemefive_{f,m}` | 击掌（双人版） | `complain` | 抱怨 |
| `backsit` | 靠坐 | `doubleheart` | 比心 |
| `sit` / `sitground` / `sitSofa` | 三种坐 | `swimring_{loop,handupL,angry01,angry02}` | 泳圈 |
| `lie` | 躺 | `playphone` | 玩手机 |

### 2.3 技能动作（42）

`skill_appear` · `skill_aim_{entry,loop,fire,end,Left,Right,Forward,Back}` · `skill_melee_1..5` · `skill_meleeB_1..3` · `skill_evadeback` · `skill_evadeforward_a` · `skill_perfectevadeback` · `skill_perfectfront` · `skill_PerfectEvadeAtk` · `skill_QTE` · `skill_skill_1..3` · `skill_airattack_{entry,loop,end}` · `skill_ultraskill{,1,2,_end}` · `skill_xietongA/B` · `skill_branch{,1}` · `skill_branch_idle_{pose,up_pose,down_pose}` · `skill_packup` · `skill_dissolve`

### 2.4 演出与剧情（不在 521 里）

| 目录 | 条数 | 说明 |
| --- | --- | --- |
| `090_elyms/DHanimation/` | 649 | `Exe01_NPC029_*`（8 条）与 `Exe01_NPC030_*`（其余），带 `_f` / `_m` 双人版；命名是编号，不含语义 |
| `sequence_pack/cutscenes` | 99 | 过场 |
| `sequence_pack/SkillsAnimation_Live` | 77 | 技能演出 |
| `sequence_pack/Favor` | 32 | 好感度剧情 |

## 3. 表情与口型

- 位置：`Characters/L10N_mouth/{en,ja,ko}/Player/090_elyms/New_Morpher/faceDH/`
- 条数：**en 495 / ja 507 / ko 506**（三语各一套，文件名相同）
- 命名：`Exe01_NPC030_NNN_Montage`、`TExe01_NPC030_NNN_Montage`（NNN 为三位编号）
- 另有 3 个面部基础资产：`090_elyms_face`、`player_090_elyms_face`、`player_090_elyms_face_Curve1`

## 4. 时装（4 套）

| 套装 | 路径数 | 部件 |
| --- | --- | --- |
| base | — | `hair` 30 / `hairBL` 8 / `hairBR` 8 / `ter/outline/*` 12 / `ramp` 等 |
| `090_elyms_fashion1` | 104 | hair、hairBL、hairBR（各带 `_AB` / `_BS1D` / `_idle` / `_run` / `_skin` / `_Skeleton`） |
| `090_elyms_fashion2` | 76 | bowL、bowR、ChestRibbon、headband |
| `090_elyms_nighty` | 81 | hair（含 `sitSofa` / `message` / `tetris` 变体）、`_skin`、`_PhysicsAsset` |

规律：每套 = `MeshAsset_Player090_<set>` + `player_090_elyms_<set>` + 若干挂件目录（`*_AB` 动画蓝图、`*_skin` 网格/骨骼、`*.ubulk` 大块数据）。

## 5. 语音

| 事件 | 路径 |
| --- | --- |
| NPC024 | `WwiseAudio/Events/Voice/Char/NPC024/Play_Vo_Char_NPC024_SSC_ELYMS_001.uasset` |
| NPC027 | `WwiseAudio/Events/Voice/Char/NPC027/Play_Vo_Char_NPC027_SSC_Elyms_001.uasset` |
| NPC029 | `WwiseAudio/Events/Voice/Char/NPC029/Play_Vo_Char_NPC029_SSC_ELYMS_001.uasset` |

注：只有事件名；音频实体（`.bnk` / `.wem`）不在 Elyms 路径下。`WwiseAudio` 共 42,230 条路径，要定位她的 bank 得按事件名反查。

## 6. 技能与蓝图

- `Blueprints/Abilities`：**151** 个唯一名，其中 `GA_Elyms_*` 12 个、`Buff_Elyms_*` 29 个
- GA 全名：`GA_Elyms_Appear` · `GA_Elyms_Evade` · `GA_Elyms_Melee` · `GA_Elyms_MeleeB` · `GA_Elyms_PerfectEvade` · `GA_Elyms_QTE` · `GA_Elyms_Skill` · `GA_Elyms_UltraSkill` · `GA_Elyms_UltraSkillB` · `GA_Elyms_XieTongSkillA` · `GA_Elyms_XieTongSkillB` · `GA_ElymsUltraSkillBase`
- 其它：`Blueprints/GameplayCue` 20、`Blueprints/Weapon` 7、`Blueprints/Character` 5、`Blueprints/Level` 9、`Characters/AnimInterface` 10

## 7. UI / FX / 武器

| 组 | 条数 | 例子 |
| --- | --- | --- |
| `UI/UI_Icon` | 26 | `Elyms_Skill1..3`、`Elyms_UltraSkill1/2`、`Elyms_Pas1..3`、`Elyms_QTE`、`Characterawaken_elyms`、`YH_UI_Item_SpecialGiftElyms1..3` |
| `UI/UI` + `UI/Blueprints` | 9 | `BPUI_Elyms_Skill`、`BPUI_ElymsUltraSkill`、`BPUI_CharacterSlotElyms` |
| `FX/Nia` | 155 | 她的专属特效 |
| `FX/Mat` | 115 | 特效材质 |
| `FX/Mesh` | 42 | 特效网格 |
| 武器 | 3 把 | `player_090_weapon1`(5) / `weapon3`(7) / `weapon4`(9) |

## 8. 台词：改判（`.locres` 不存在）

- **事实**：546,259 条路径中 `.locres` 为 **0**；`Content/Text/` 185 条全是 `.uasset`，其中 `Text/Dialogue/ST_Dialogue_*.uasset` 是 **StringTable**（`ST_Dialogue_Chat`、`ST_Dialogue_Date`、`ST_Dialogue_Liking` …）。
- 与 Elyms 直接相关的文本只有 1 条：`Content/Text/PlayerSkillDes/Elyms_SkillDes.uasset`（技能描述）。
- 1,737 条 `Content/Dialogue/*.uasset` 按角色或编号命名（`Anomaly_001`、`Ailisi_DLG_LJ_K110201`），**没有一条带 elyms** —— 她的剧情台词要么在这些编号资产里被引用，要么在 StringTable 里按 key 走。
- 所以 **#19 步骤 4 的前提不成立**。要取文本得解析 Zen 包里的 StringTable / FText；`retoc to-legacy -f <filter>` 能先把单个包转成 legacy，但仍需 uasset 属性解析器（或 FModel + usmap）。这一步另立票（#21），不塞回 #19。

## 9. 给 #5 的首批候选习惯（不看一帧就能列）

| 习惯 | 资产依据 |
| --- | --- |
| 待机 / 站定 | `char_elyms_base_stand*`、`ui_stand_disk*` |
| 走 / 跑 / 冲刺 | `WalkRun_L/R`、`base_walk*`、`base_run*`、`base_sprint*` |
| 跳 / 落地 | `base_jump*`、`base_jumpdown*`、`JumpLandedMobileBS1D` |
| 攀爬 | `climb_*`（48） |
| 滑翔 | `gliding_*`（12） |
| 游泳 | `swim_*`（18） |
| 坐下 | `npc_elyms_act_sit*`、`sitground*`、`sitSofa*` |
| 躺下 | `npc_elyms_act_lie*` |
| 看手机 / 读消息 | `npc_elyms_act_playphone*`、`message*` |
| 打招呼 / 击掌 / 拥抱 | `greet`、`givemefive_{f,m}*`、`hug_{f,m}*` |
| 比心 | `doubleheart*` |
| 画画 / 拉花 | `draw*`、`latteart*` |
| 抱怨 | `complain*` |
| 自拍 | `base_selfie_*`（74） |
| 倒下 | `die_*`（5） |

## 10. 资产本体（2026-11-09 追加，票 [#24](https://github.com/CAI991108/Project-Elyms/issues/24)）

发起人当日授权推翻 008 的「不做 A」，所以这一节记**文件本体**（不是清单）。

| 项 | 值 |
| --- | --- |
| 落点 | `work\nte_extract\assets\HT\Content\...`（仓库外） |
| 文件数 | **5,188**，与 §0 的 5,188 条路径一一对应，缺失 0 |
| 体积 | 0.625 GB |
| 扩展名 | `.uasset` 5,054（199.7 MB）/ `.ubulk` 134（439.9 MB） |
| 分组 | Characters 4,435 · FX 313 · sequence_pack 208 · Blueprints 192 · UI 35 · WwiseAudio 3 · DataTable 1 · Text 1 |

方法：`retoc unpack` 跑 `PatchPaks` 的 chunk0/1/2/4（她不在基础包里），按 `elyms` 筛；chunk3 的 319 条用 `retoc get` 逐 chunk 补，总计 5,188/5,188。

三条限制：

1. 这些是 **Zen 包**（文件头 `00 00 00 00`，不是 legacy 的 `C1 83 2A 9E`）。FModel / Blender 直接读单文件读不了——要导出网格 / 贴图，仍应让 FModel 开 `.utoc`（配 1.5 usmap），或用 umodel 的 NTE 专用 build。
2. `.ubulk` 是贴图 / 大块数据，440 MB，占总量 70%；最大的两个是 `T_GetPlayer_Elyms_04/05`（各 16 MB）。
3. `to-legacy` 这条「更可用」的路没打通：补丁容器单独转报 `FPackageId … has no path name entry`（名字表在基础包），而合并目录需要硬链接 / 软链接，Program Files 的源文件被 ACL 拒绝（两种链接都失败）。要 legacy 版，走 FModel 导出，或换有管理员权限的会话。

口径：**未授权、只限本机研究、不进 git、不进公开片子、不二次分发**（宪章 §6）。

### 10.1 legacy 版（同日追加）

`to-legacy` 最终打通了。做法不是提权，而是**把容器复制进一个目录**——硬链接 / 软链接对 `Program Files` 里的源文件都被 ACL 拒绝（`mklink /H`、`fsutil hardlink`、PowerShell HardLink 三种都报 Access denied）。

| 项 | 值 |
| --- | --- |
| 落点 | `work\nte_extract\legacy\HT\Content\...` |
| 文件 | **10,242**：`.uasset` 5,054 / `.uexp` 5,054 / `.ubulk` 134 |
| 体积 | 644.7 MB |
| 格式 | `.uasset` 文件头 `C1 83 2A 9E`（legacy）+ 配套 `.uexp` |
| 命令 | `retoc --aes-key <key> to-legacy -f 090_elyms -f Elyms -f elyms -f ELYMS --no-shaders --no-script-objects <union> <out>` |

- **为什么要合并目录**：补丁容器单独转会报 `FPackageId … has no path name entry`（名字表在基础包 `Paks` 里）。
- **代价**：`union` 是 14 个容器的完整复制，79 GB；转完即删，磁盘回到 400 GB 可用。
- **与 raw 完全对齐**：5,054 / 5,054（差 0），`.ubulk` 134 / 134，每条 `.uasset` 都有配套 `.uexp`。
- **一次踩坑**：第一轮只给 `-f 090_elyms -f Elyms -f elyms`，漏了两条路径里写成大写 `ELYMS` 的语音事件（`Play_Vo_Char_NPC024/029_SSC_ELYMS_001`）。过滤器是**大小写敏感**的 `contains`，补 `-f ELYMS` 后全中。
- 这套 `.uasset` + `.uexp` + `.ubulk` 是 UE 传统工具链认的格式（UAssetGUI / Blender UE 导入器 / UE Viewer）；FModel 仍可直接读 `.utoc`，两条路都通。

## 11. 音频：定位到了，但媒体取不出（2026-11-09 追加，未完成）

**已确认的事实**

- IoStore 里**没有任何** `.wem` / `.bnk`：546,259 条路径只有 `.uasset` / `.ubulk` / `.umap`。
- 音频在 legacy pak：`TagPatchPaks\pakchunk101/102` 里能扫出大量 `BKHD`（Wwise bank）与 `RIFF`（wem）魔数 —— 101 基础包 14,768 个 BKHD、17,273 个 RIFF。
- 3 条语音事件的 `.uasset` 自带 bank 路径：`WwiseAudio/Event/{Chinese,English,Japanese}/Play_Vo_Char_NPC0xx_SSC_ELYMS_001.bnk`。
- 用 Wwise 的 FNV-1（小写）把事件名算成 32-bit id，再按 pak 里的 `BKHD` 头匹配，定位到：
  - `pakchunk101-Windows_0_P.pak`：NPC024 @ `0x1FCBD7`、NPC027 @ `0x2173C7`
  - `pakchunk102-Windows_0_P.pak`：NPC024 @ `0x48E035`、NPC027 @ `0x4AA035`、NPC029 @ `0x4DE835`
- 3 个 bank 已切出（各 864 B，`BKHD` + `HIRC`），在 `work\nte_extract\audio\`。

**卡点**

1. bank 只有 `BKHD` + `HIRC`，**没有 DIDX/DATA** → 音频是 streamed，媒体是独立 `.wem`；EventAction 的 target 也不在本 bank，对象图跨 bank。
2. pak 索引**不含文件名**：解密后只有挂载点 `../../../../HT/Content/WwiseAudio/`，其余是哈希/二进制（UTF-8 与 UTF-16 都找不到文件名）。
3. pak footer 被改过：`IndexOffset` 要 −1 才读得到索引，204 B 的 footer 对不上任何标准 `FPakInfo` 尺寸；`repak 0.2.3` 十二个版本全部试读失败，`retoc` 不读 pak。

**若要继续，三条路**

1. FModel / CUE4Parse（社区称已支持 NTE 改法）导出 Wwise 与媒体；
2. 逆 pak 的路径哈希 + Wwise 对象图，按 media id 取 `.wem`（数小时级）；
3. 不取文件，改实机录制 —— 宪章 §6 本来就把官方语音定为 L3，且已决定自建音色。

## 12. legacy 资产盘点（2026-11-09 追加）

位置：`work\nte_extract\legacy\HT\Content\`，共 **10,242 文件 / 644.7 MB / 5,054 个资产**。

### 12.1 按目录

| 顶层 | 资产数 | 文件数 | 体积 |
| --- | --- | --- | --- |
| `Characters` | 4,336 | 8,771 | 557.5 MB |
| `FX` | 292 | 605 | 23.9 MB |
| `sequence_pack` | 194 | 402 | 55.1 MB |
| `Blueprints` | 192 | 384 | 2.6 MB |
| `UI` | 35 | 70 | 5.6 MB |
| `WwiseAudio` | 3 | 6 | ~0 |
| `DataTable` / `Text` | 各 1 | 4 | ~0 |

### 12.2 美术资产（重点）

| 类别 | 数量 | 体积 | 说明 |
| --- | --- | --- | --- |
| 角色网格 `MeshAsset_*` | 4 | 129 KB | base / fashion1 / fashion2 / nighty 各一套 |
| 网格几何 `.ubulk` | 20 | 51 MB | 本体 12.1 MB、fashion1 11.5、fashion2 11.3、nighty 11.1，其余武器 |
| 骨骼 `_Skeleton` | 14 | 36 KB | 主骨架 14.7 KB |
| 物理 `_PhysicsAsset` | 7 | 15 KB | |
| 材质 `M_` / `MI_` | 224 | ~1 MB | 角色 + 特效材质 |
| 贴图 `T_` | 93 | 0.1 MB（头） | 像素在 `.ubulk`：**82 张 / 383 MB**，每张约 5.33 MB |
| 特效网格 `SM_` | 26 | 50 KB | 技能/枪线/箱体等 |
| Niagara `NS_` | 182 | 4.3 MB | 技能与常驻特效 |
| UI 资产 | 35 | 5.6 MB | 26 个图标（技能/被动/QTE/礼物）+ 9 个蓝图 |
| 动画 | **3,333** | ~147 MB | 见 12.3 |
| 蓝图 | 192 | 2.6 MB | `GA_Elyms_*` 12、`Buff_Elyms_*` 29、GameplayCue 20 等 |

体积占比：贴图 bulk 383 MB（59%）> 动画 ~147 MB（23%）> 网格 51 MB（8%）> 其余。

### 12.3 动画细分

| 目录 | 文件 | 体积 | 内容 |
| --- | --- | --- | --- |
| `090_elyms/animation` | 1,058 | 48.7 MB | 529 个动作资产 |
| `090_elyms/DHanimation` | 1,298 | 30.1 MB | 649 个演出 montage |
| `090_elyms/NEW_morpher` | 2,204 | 4.7 MB | 1,102 个面部 morph |
| `Characters/L10N_mouth` | 3,016 | 7.9 MB | 1,508 个口型（en/ja/ko 三语） |
| `sequence_pack` | 402 | 55.1 MB | 过场 / 技能演出 / 好感度 |

### 12.4 这套东西能干什么、不能干什么

- **能**：在 Blender 里重建她的 4 套外观（网格 + 骨骼 + 材质 + 贴图）；把 521 个动作与 649 个演出 montage 当参考或重定向；拿 26 个 UI 图标与 182 个 Niagara 做特效参考。
- **不能**：直接双击打开 —— legacy `.uasset` 需要 UE5.6 对应的 UAssetGUI / Blender UE 导入器 / UE Viewer；贴图像素在 `.ubulk` 里，需要工具合并（FModel / umodel 直接导出 PNG 更省事）。
- **没有**：音频（见 §11）、地图（只抓了 `elyms` 相关）。

## 13. 在 Blender 里打开（2026-11-09 追加）

### 13.1 先认清「要打开哪个文件」

| 想要 | 打开这个 | 配套 |
| --- | --- | --- |
| 她的身体网格 | `Characters\Player\090_elyms\player_090_elyms_skin.uasset` | 同名 `.uexp` + `.ubulk`（12.7 MB 几何/蒙皮） |
| 四套外观 | base `090_elyms\player_090_elyms_skin.uasset`<br>fashion1 `090_elyms_fashion1\player_090_elyms_fashion1.uasset`<br>fashion2 `090_elyms_fashion2\player_090_elyms_fashion2_skin.uasset`<br>nighty `090_elyms_nighty\player_090_elyms_nighty_skin.uasset` | 各自 `.ubulk`（11.7–12.7 MB 几何/蒙皮） |
| 骨骼 | `090_elyms\player_090_elyms_skin_Skeleton.uasset` | 头发/领结等挂件各带自己的小骨架 |
| 动作 | `090_elyms\animation\<子目录>\char_elyms_*.uasset`（多为 `AnimSequence`） | 同目录 `*_Montage` 是带事件的版本 |
| 贴图 | 各部件 `ter\T_player_090_elyms_*.uasset`（`_d` / `_n` / `_m` / `_id` / `_mask`） | 像素在同名 `.ubulk` |
| 武器 | `player_090_weapon1/3/4\player_090_weapon*_skin.uasset` | 各自骨架 |

**别打开 `MeshAsset_Player090.uasset`** —— 它是个 Blueprint/数据资产（引用网格用），不是网格本体。

### 13.2 三条路

| 路线 | 工具 | 优点 | 代价 |
| --- | --- | --- | --- |
| A（推荐） | **FModel** 直接开游戏 `.utoc` → 导出 glTF + PNG → Blender `File > Import > glTF 2.0` | 骨骼/权重/材质槽都带出来；FModel 自带贴图解码（会剥 `ubulk` 头） | 要 1.5 的 usmap；FModel 读容器，不读我们这份散文件 |
| B | **umodel**（spiritovod 的 UE5 build）→ 导出 PSK/PSKX + PSA → Blender 装 PSK/PSA 导入插件 | 动画导出最顺；直接读安装目录 | 材质要手接；PSK 导入要缩放 0.01 |
| C | 直接开 legacy `.uasset`（UAssetAPI 系的 Blender 导入插件） | 不用再碰安装目录，用我们现在这份 | 插件必须支持 **UE5.6** 的 legacy 格式，很多只到 5.4/5.5；材质/贴图常要手接 |

### 13.3 最小验证步骤

1. 导入 `player_090_elyms_skin.uasset` —— 应该看到带骨骼的人形网格；
2. 导入 `char_elyms_base_blink.uasset`（`AnimSequence`）—— 验证骨骼能驱动；
3. 导入 `ter\T_player_090_elyms_*_d.uasset` 的贴图 —— 接到材质上。

若第 1 步插件报版本不支持，直接换路线 A（FModel），不要在插件上耗。

## 附录 A · 动作全量（521）

按族列出；`char_elyms_` 前缀保留，便于回查。

### base（245）

char_elyms_base_air_loop, char_elyms_base_airacross_high, char_elyms_base_airacross_high_Montage, char_elyms_base_airacross_high_torun, char_elyms_base_airacross_high_tostand, char_elyms_base_blink, char_elyms_base_blink_Montage, char_elyms_base_climb_rightangle_tosprintclimb, char_elyms_base_climb_rightangle_tosprintclimb_Montage, char_elyms_base_climb_rightangle_tostepon, char_elyms_base_climb_rightangle_tostepon_Montage, char_elyms_base_climb_slowin, char_elyms_base_climb_slowin_pe, char_elyms_base_climb_sprint_stepon, char_elyms_base_climb_sprint_stepon_Montage, char_elyms_base_climb_sprint_stepon_tosprint, char_elyms_base_climb_sprint_stepon_tostand, char_elyms_base_climb_sprintin, char_elyms_base_climb_sprintin_Montage, char_elyms_base_climb_sprintjump_in, char_elyms_base_climb_sprintL, char_elyms_base_climb_sprintL_start, char_elyms_base_climb_sprintL_stop, char_elyms_base_climb_sprintR, char_elyms_base_climb_sprintR_start, char_elyms_base_climb_sprintR_stop, char_elyms_base_climb_sprintU, char_elyms_base_climb_sprintU_start, char_elyms_base_climb_sprintU_stop, char_elyms_base_climb_sprintU_stop_Eaves, char_elyms_base_climb_sprintU_stop_idle, char_elyms_base_climb_sprintU_toslow, char_elyms_base_climb_stepon, char_elyms_base_climb_stepon_Montage, char_elyms_base_headC_f, char_elyms_base_headD_f, char_elyms_base_headL_f, char_elyms_base_headR_f, char_elyms_base_headU_f, char_elyms_base_hsD_f, char_elyms_base_hsDL_f, char_elyms_base_hsDR_f, char_elyms_base_hsL_f, char_elyms_base_hsR_f, char_elyms_base_hsU_f, char_elyms_base_hsUL_f, char_elyms_base_hsUR_f, char_elyms_base_jump_move_entry_left, char_elyms_base_jump_move_entry_right, char_elyms_base_jump_move_in_left, char_elyms_base_jump_move_in_right, char_elyms_base_jump_roll, char_elyms_base_jump_rollrun, char_elyms_base_jump_rollsprint, char_elyms_base_jump_rollstand, char_elyms_base_jump_second, char_elyms_base_jump_situ_entry, char_elyms_base_jump_situ_in, char_elyms_base_jumpdown_high, char_elyms_base_jumpdown_high_jump_entry, char_elyms_base_jumpdown_high_jump_in, char_elyms_base_jumpdown_highstand, char_elyms_base_jumpdown_low, char_elyms_base_jumpdown_low_jump_entry, char_elyms_base_jumpdown_low_jump_in, char_elyms_base_jumpdown_low_torun, char_elyms_base_jumpdown_low_tosprint, char_elyms_base_jumpdown_low_towalk, char_elyms_base_jumpdown_lowrun, char_elyms_base_jumpdown_lowstand, char_elyms_base_movepose_f, char_elyms_base_run, char_elyms_base_run_enterB_L, char_elyms_base_run_enterB_Lstart, char_elyms_base_run_enterB_R, char_elyms_base_run_enterB_Rstart, char_elyms_base_run_enterFL, char_elyms_base_run_enterFR, char_elyms_base_run_impackL, char_elyms_base_run_impackR, char_elyms_base_run_stopL, char_elyms_base_run_stopR, char_elyms_base_runB_f, char_elyms_base_runbase_f, char_elyms_base_runC_f, char_elyms_base_runF_f, char_elyms_base_runL, char_elyms_base_runL_f, char_elyms_base_runR_f, char_elyms_base_selfie_act_001, char_elyms_base_selfie_act_001_BS, char_elyms_base_selfie_act_001_down_pose, char_elyms_base_selfie_act_001_idle_pose, char_elyms_base_selfie_act_001_left_pose, char_elyms_base_selfie_act_001_middle_pose, char_elyms_base_selfie_act_001_right_pose, char_elyms_base_selfie_act_001_up_pose, char_elyms_base_selfie_act_001_walk, char_elyms_base_selfie_act_002, char_elyms_base_selfie_act_002_BS, char_elyms_base_selfie_act_002_down_pose, char_elyms_base_selfie_act_002_idle_pose, char_elyms_base_selfie_act_002_left_pose, char_elyms_base_selfie_act_002_middle_pose, char_elyms_base_selfie_act_002_right_pose, char_elyms_base_selfie_act_002_up_pose, char_elyms_base_selfie_act_002_walk, char_elyms_base_selfie_act_003, char_elyms_base_selfie_act_003_BS, char_elyms_base_selfie_act_003_down_pose, char_elyms_base_selfie_act_003_idle_pose, char_elyms_base_selfie_act_003_left_pose, char_elyms_base_selfie_act_003_middle_pose, char_elyms_base_selfie_act_003_right_pose, char_elyms_base_selfie_act_003_up_pose, char_elyms_base_selfie_act_003_walk, char_elyms_base_selfie_act_004, char_elyms_base_selfie_act_004_BS, char_elyms_base_selfie_act_004_down_pose, char_elyms_base_selfie_act_004_idle_pose, char_elyms_base_selfie_act_004_left_pose, char_elyms_base_selfie_act_004_middle_pose, char_elyms_base_selfie_act_004_right_pose, char_elyms_base_selfie_act_004_up_pose, char_elyms_base_selfie_act_004_walk, char_elyms_base_selfie_act_005, char_elyms_base_selfie_act_005_BS, char_elyms_base_selfie_act_005_down_pose, char_elyms_base_selfie_act_005_idle_pose, char_elyms_base_selfie_act_005_left_pose, char_elyms_base_selfie_act_005_middle_pose, char_elyms_base_selfie_act_005_right_pose, char_elyms_base_selfie_act_005_up_pose, char_elyms_base_selfie_act_005_walk, char_elyms_base_selfie_emoji_001, char_elyms_base_selfie_emoji_001_Montage, char_elyms_base_selfie_emoji_002, char_elyms_base_selfie_emoji_002_Montage, char_elyms_base_selfie_emoji_003, char_elyms_base_selfie_emoji_003_Montage, char_elyms_base_selfie_emoji_004, char_elyms_base_selfie_emoji_004_Montage, char_elyms_base_selfie_emoji_005, char_elyms_base_selfie_emoji_005_Montage, char_elyms_base_selfie_emoji_006, char_elyms_base_selfie_emoji_006_Montage, char_elyms_base_selfie_emoji_007, char_elyms_base_selfie_emoji_007_Montage, char_elyms_base_selfie_emoji_008, char_elyms_base_selfie_emoji_008_Montage, char_elyms_base_selfie_headD, char_elyms_base_selfie_headF, char_elyms_base_selfie_headL, char_elyms_base_selfie_headR, char_elyms_base_selfie_headU, char_elyms_base_Selfie_Idle_BS, char_elyms_base_selfie_idle_down_pose, char_elyms_base_selfie_idle_pose, char_elyms_base_selfie_idle_up_pose, char_elyms_base_selfie_left_pose, char_elyms_base_selfie_middle_pose, char_elyms_base_selfie_right_pose, char_elyms_base_selfie_walkF, char_elyms_base_slowacross_high_L, char_elyms_base_slowacross_high_L_Montage, char_elyms_base_slowacross_high_R, char_elyms_base_slowacross_high_R_Montage, char_elyms_base_slowacross_high_torun, char_elyms_base_slowacross_high_tostand, char_elyms_base_slowacross_low_L, char_elyms_base_slowacross_low_L_Montage, char_elyms_base_slowacross_low_R, char_elyms_base_slowacross_low_R_Montage, char_elyms_base_slowacross_low_torun_L, char_elyms_base_slowacross_low_torun_R, char_elyms_base_slowacross_low_tostand_L, char_elyms_base_slowacross_low_tostand_R, char_elyms_base_slowacross_middle_L, char_elyms_base_slowacross_middle_L_Montage, char_elyms_base_slowacross_middle_R, char_elyms_base_slowacross_middle_R_Montage, char_elyms_base_special_show_1, char_elyms_base_special_show_1_Montage, char_elyms_base_special_show_2_Montage, char_elyms_base_special_show_3, char_elyms_base_special_turn_Montage, char_elyms_base_special_turnL_135, char_elyms_base_special_turnL_60, char_elyms_base_special_turnR_135, char_elyms_base_special_turnR_60, char_elyms_base_sprint, char_elyms_base_sprint_impackL, char_elyms_base_sprint_impackR, char_elyms_base_sprint_reverse, char_elyms_base_sprint_reverse_Montage, char_elyms_base_sprint_stop_toRun, char_elyms_base_sprint_stop_toRun_Montage, char_elyms_base_sprint_stop_toRunL, char_elyms_base_sprint_stopL, char_elyms_base_sprint_stopR, char_elyms_base_sprintacross_high_wide_L, char_elyms_base_sprintacross_high_wide_L_Montage, char_elyms_base_sprintacross_high_wide_L_tosprint, char_elyms_base_sprintacross_high_wide_R, char_elyms_base_sprintacross_high_wide_R_Montage, char_elyms_base_sprintacross_high_wide_R_tosprint, char_elyms_base_sprintacross_low_L, char_elyms_base_sprintacross_low_L_Montage, char_elyms_base_sprintacross_low_narrow_L_toairloop, char_elyms_base_sprintacross_low_narrow_R_toairloop, char_elyms_base_sprintacross_low_R, char_elyms_base_sprintacross_low_R_Montage, char_elyms_base_sprintacross_low_wide_L, char_elyms_base_sprintacross_low_wide_R, char_elyms_base_sprintacross_middle_L, char_elyms_base_sprintacross_middle_L_Montage, char_elyms_base_sprintacross_middle_R, char_elyms_base_sprintacross_middle_R_Montage, char_elyms_base_sprintacross_middle_wide_L, char_elyms_base_sprintacross_middle_wide_R, char_elyms_base_sprintL, char_elyms_base_sprintvault_high, char_elyms_base_sprintvault_high_Montage, char_elyms_base_sprintvault_high_toairloop, char_elyms_base_sprintvault_high_tosprint, char_elyms_base_sprintvault_high_tostand, char_elyms_base_stand_exclusive, char_elyms_base_stand_exclusive1, char_elyms_base_stand_pe, char_elyms_base_stand_pe_toexclusive, char_elyms_base_stand_show_1, char_elyms_base_stand_show_2, char_elyms_base_stand_warn, char_elyms_base_standbase_f, char_elyms_base_turn_Montage, char_elyms_base_turnL_135, char_elyms_base_turnL_60, char_elyms_base_turnR_135, char_elyms_base_turnR_60, char_elyms_base_walk, char_elyms_base_walk_impackL, char_elyms_base_walk_impackR, char_elyms_base_walk_stopL, char_elyms_base_walk_stopR, char_elyms_base_walkL

### other（69）

DieMontage, Elyms_AimBSX, Elyms_AimBSY, Elyms_AimEnd, Elyms_AimEntry, Elyms_AimFire, Elyms_AimMoveBS, Elyms_AirAttack, Elyms_AirAttackEnd, Elyms_Appear, Elyms_Appear_Parry, Elyms_AppearB_Parry, Elyms_AppearMelee, Elyms_AppearMeleeB, Elyms_Branch_AimOffset, Elyms_Branch1, Elyms_Branch1_1, Elyms_BuffCue, Elyms_Dissolve, Elyms_EvadeBack, Elyms_EvadeForward, Elyms_HalfHitMontage, Elyms_HitBackMontage, Elyms_HitDown, Elyms_HitOut, Elyms_Melee1, Elyms_Melee2, Elyms_Melee3, Elyms_Melee4, Elyms_Melee5, Elyms_MeleeB1, Elyms_MeleeB2, Elyms_MeleeB3, Elyms_MeleeBPre, Elyms_MeleePre, Elyms_PackUp, Elyms_PerfectEvadeAtk, Elyms_PerfectEvadeBack, Elyms_PerfectEvadeFront, Elyms_QTE, Elyms_Skill1, Elyms_Skill1_1, Elyms_Skill2, Elyms_Skill3, Elyms_UltraSkill, Elyms_UltraSkill1, Elyms_UltraSkill1_1, Elyms_UltraSkill2, Elyms_XieTongA, Elyms_XieTongB, Fashionshow_Fashion_1090_1, Fashionshow_Fashion_1090_2, Fashionshow_Fashion_1090_nighty, NPC030_bsbaishou_loop, NPC030_bsbaishou_start, NPC030_chayaoL_loop, NPC030_chayaoL_loop_Montage, NPC030_chayaoL_strat, UI_Elyms_CharacterInfo, UI_Elyms_Characterinfoldle, UI_Elyms_DisktoStand, UI_Elyms_DisktoTetris, UI_Elyms_LikeabilityGift, UI_Elyms_LikeabilityGift_Montage, UI_Elyms_StandtoDisk, UI_Elyms_StandtoDisk_selfie, UI_Elyms_StandtoTetris, UI_Elyms_TetristoDisk, UI_Elyms_TetristoStand

### climb（48）

char_elyms_climb_slowdown_endL, char_elyms_climb_slowdown_endR, char_elyms_climb_slowdown_loopL, char_elyms_climb_slowdown_loopR, char_elyms_climb_slowdown_peL, char_elyms_climb_slowdown_peR, char_elyms_climb_slowld_endL, char_elyms_climb_slowld_endR, char_elyms_climb_slowld_loopL, char_elyms_climb_slowld_loopR, char_elyms_climb_slowld_peL, char_elyms_climb_slowld_peR, char_elyms_climb_slowleft_endL, char_elyms_climb_slowleft_endR, char_elyms_climb_slowleft_loopL, char_elyms_climb_slowleft_loopR, char_elyms_climb_slowleft_peL, char_elyms_climb_slowleft_peR, char_elyms_climb_slowlu_endL, char_elyms_climb_slowlu_endR, char_elyms_climb_slowlu_loopL, char_elyms_climb_slowlu_loopR, char_elyms_climb_slowlu_peL, char_elyms_climb_slowlu_peR, char_elyms_climb_slowrd_endL, char_elyms_climb_slowrd_endR, char_elyms_climb_slowrd_loopL, char_elyms_climb_slowrd_loopR, char_elyms_climb_slowrd_peL, char_elyms_climb_slowrd_peR, char_elyms_climb_slowright_endL, char_elyms_climb_slowright_endR, char_elyms_climb_slowright_loopL, char_elyms_climb_slowright_loopR, char_elyms_climb_slowright_peL, char_elyms_climb_slowright_peR, char_elyms_climb_slowru_endL, char_elyms_climb_slowru_endR, char_elyms_climb_slowru_loopL, char_elyms_climb_slowru_loopR, char_elyms_climb_slowru_peL, char_elyms_climb_slowru_peR, char_elyms_climb_slowup_endL, char_elyms_climb_slowup_endR, char_elyms_climb_slowup_loopL, char_elyms_climb_slowup_loopR, char_elyms_climb_slowup_peL, char_elyms_climb_slowup_peR

### skill（42）

char_elyms_skill_aim_Back, char_elyms_skill_aim_end, char_elyms_skill_aim_entry, char_elyms_skill_aim_fire, char_elyms_skill_aim_Forward, char_elyms_skill_aim_Left, char_elyms_skill_aim_loop, char_elyms_skill_aim_Right, char_elyms_skill_airattack_end, char_elyms_skill_airattack_entry, char_elyms_skill_airattack_loop, char_elyms_skill_appear, char_elyms_skill_branch_idle_down_pose, char_elyms_skill_branch_idle_pose, char_elyms_skill_branch_idle_up_pose, char_elyms_skill_branch1, char_elyms_skill_dissolve, char_elyms_skill_evadeback, char_elyms_skill_evadeforward_a, char_elyms_skill_melee_1, char_elyms_skill_melee_2, char_elyms_skill_melee_3, char_elyms_skill_melee_4, char_elyms_skill_melee_5, char_elyms_skill_meleeB_1, char_elyms_skill_meleeB_2, char_elyms_skill_meleeB_3, char_elyms_skill_packup, char_elyms_skill_PerfectEvadeAtk, char_elyms_skill_perfectevadeback, char_elyms_skill_perfectfront, char_elyms_skill_QTE, char_elyms_skill_skill_1, char_elyms_skill_skill_2, char_elyms_skill_skill_2_cam, char_elyms_skill_skill_3, char_elyms_skill_ultraskill, char_elyms_skill_ultraskill_end, char_elyms_skill_ultraskill1, char_elyms_skill_ultraskill2, char_elyms_skill_xietongA, char_elyms_skill_xietongB

### interaction（23）

char_elyms_interaction_containment, char_elyms_interaction_containment_Montage, char_elyms_interaction_DiceTreasurebox_Montage, char_elyms_interaction_phone_end, char_elyms_interaction_phone_loop, char_elyms_interaction_phone_loop_show, char_elyms_interaction_phone_Montage, char_elyms_interaction_phone_start, char_elyms_interaction_pickup, char_elyms_interaction_press, char_elyms_interaction_pushL, char_elyms_interaction_pushR, char_elyms_interaction_sit_end, char_elyms_interaction_sit_end_left, char_elyms_interaction_sit_end_right, char_elyms_interaction_sit_loop, char_elyms_interaction_sit_start, char_elyms_interaction_take, char_elyms_interaction_take_Montage, char_elyms_interaction_takeaway, char_elyms_interaction_takeaway_Montage, char_elyms_interaction_takeover, char_elyms_interaction_takeover_Montage

### swim（18）

char_elyms_swim_die, char_elyms_Swim_InBS, char_elyms_swim_loop, char_elyms_swim_loop_in, char_elyms_swim_loop_in_left, char_elyms_swim_loop_in_right, char_elyms_swim_loop_left, char_elyms_swim_loop_right, char_elyms_Swim_LoopBS, char_elyms_swim_pe, char_elyms_swim_pe_left, char_elyms_swim_pe_right, char_elyms_Swim_PeBS, char_elyms_swim_speedloop, char_elyms_swim_speedloop_in, char_elyms_swim_speedloop_left, char_elyms_swim_speedloop_right, char_elyms_Swim_SpeedLoopBS

### ui（15）

char_elyms_ui_stand_disk, char_elyms_ui_stand_disk_selfie, char_elyms_ui_stand_disk_tope, char_elyms_ui_stand_disk_totetris, char_elyms_ui_stand_pe, char_elyms_ui_stand_pe_todisk, char_elyms_ui_stand_pe_totetris, char_elyms_ui_stand_team, char_elyms_ui_stand_team_Montage, char_elyms_ui_stand_tetris, char_elyms_ui_stand_tetris_todisk, char_elyms_ui_stand_tetris_tope, char_elyms_ui_stand_tope, char_elyms_ui_stand_toteam, char_elyms_ui_stand_toteam_Montage

### gliding（12）

char_elyms_gliding_airend, char_elyms_gliding_backpe, char_elyms_Gliding_BS, char_elyms_gliding_floorend, char_elyms_gliding_flybackleft, char_elyms_gliding_flybackright, char_elyms_gliding_flyfloorend, char_elyms_gliding_flyleft, char_elyms_gliding_flype, char_elyms_gliding_flyright, char_elyms_gliding_in, char_elyms_gliding_pe

### combat（10）

char_elyms_combat_diaupbe, char_elyms_combat_diauploop, char_elyms_combat_diaupup, char_elyms_combat_front, char_elyms_combat_halfhit, char_elyms_combat_leftback, char_elyms_combat_link, char_elyms_combat_linkrest, char_elyms_combat_linkrest_Montage, char_elyms_combat_rightback

### die（5）

char_elyms_die_diaup, char_elyms_die_diaup_pose, char_elyms_die_stand, char_elyms_die_stand_Montage_fantasy, char_elyms_die_stand_pose

### mahjong（5）

char_player_1090_Mahjong_PlayMahjong, char_player_1090_Mahjong_PlayMahjong_Montage, char_player_1090_Mahjong_SittingPosture, char_player_1090_Mahjong_SittingPosture_Montage, char_player_1090_Mahjong_Stand_Right

### fashion（4）

char_elyms_fashion1_skin_base_ui_idle, char_elyms_fashion1_skin_base_ui_show, char_elyms_fashion2_skin_base_ui_idle, char_elyms_fashion2_skin_base_ui_show

### nighty（3）

char_elyms_nighty_skin_base_ui_idle, char_elyms_nighty_skin_base_ui_show, char_elyms_nighty_skin_base_ui_show_Montage

### impact（3）

char_elyms_impact_reaction_run_BS, char_elyms_impact_reaction_sprint_BS, char_elyms_impact_reaction_walk_BS

### walkrun（2）

char_elyms_WalkRun_L, char_elyms_WalkRun_R

### vinesendrbs（1）

char_elyms_VinesEndRBS

### vinesendlbs（1）

char_elyms_VinesEndLBS

### cam（1）

cam_char_elyms_skill_ultraskill2_1

### cas（1）

CAS_1090_MahjongTwoRoleThrow

### slowtofastvinesbs（1）

char_elyms_SlowToFastVinesBS1D

### fasttoidlevinesbs（1）

char_elyms_FastToIdleVinesBS1D

### selfie（1）

char_elyms_Selfie_LookAround_BS

### jumplandedmobilebs（1）

char_elyms_JumpLandedMobileBS1D

### fasttoslowvinesbs（1）

char_elyms_FastToSlowVinesBS1D

### normalvinesperbs（1）

char_elyms_NormalVinesPeRBS

### normalvinespelbs（1）

char_elyms_NormalVinesPeLBS

### normalvinesbs（1）

char_elyms_NormalVinesBS

### fastvinesblendspace（1）

char_elyms_FastVinesBlendSpace1D

### glidinglandedmobilebs（1）

char_elyms_GlidingLandedMobileBS1D

### lookaroundblendspace（1）

char_elyms_LookAroundBlendSpace

### normalvinesreversebs（1）

char_elyms_NormalVinesReverseBS

### lean（1）

char_elyms_Lean_BS

（共 521 条；由 retoc 0.1.5 清单按 char_elyms_<族> 分组生成。）

