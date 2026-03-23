# 对话 TTS 生成器

一款面向英语听力教学与考试备考场景的 Windows 桌面应用，可将多角色英文对话脚本批量转换为 MP3 音频文件，使用微软 Edge TTS 神经网络语音，无需 API Key，开箱即用。

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Platform](https://img.shields.io/badge/平台-Windows-lightgrey)
![License](https://img.shields.io/badge/许可证-MIT-green)

---

## 界面预览

> 应用采用三栏布局，支持深色 / 浅色主题切换。

```
┌─────────────────────────────────────────────────────────────────┐
│  Dialogue TTS Generator   [🌐 已连接]                [☀ / 🌙]  │
├──────────────────┬──────────────────────┬───────────────────────┤
│    对话文本       │     角色声音分配      │    考试 / 教学选项    │
│                  │                      │                       │
│  [导入 .txt]     │  Alice  [女] [Aria▼] [▶]  │  □ 段落提示音    │
│  [文本编辑区]    │  Bob    [男] [Andrew▼][▶]  │  每段重复：2 次  │
│                  │  [+ 添加]  [− 删除]  │  段间停顿：10 秒      │
│  语速：          │                      │  □ 合并为一个文件     │
│ [慢][正常][快][考试]│  输出文件夹 …       │  音量：-3 dBFS        │
│  微调滑块        │  文件基础名 …        │                       │
├──────────────────┴──────────────────────┴───────────────────────┤
│  [生成 MP3]  [■ 停止]   ████████░░░   第1段 • 8/20 行…         │
├─────────────────────────────────────────────────────────────────┤
│  🎵 dialogue_1.mp3  [◀◀][▶/⏸][▶▶]   00:45 ────●──── 02:13    │
└─────────────────────────────────────────────────────────────────┘
```

---

## 功能介绍

### 核心 TTS
- **微软 Edge 神经网络语音** — 12 种高质量 en-US 声音，无需 API Key，完全免费
- **角色性别自动识别** — 内置约 500 个常见英文名词典，新角色自动匹配男 / 女声
- **逐角色声音分配** — 每个角色独立选择声音，通过下拉菜单切换
- **单句试听** — 点击每个角色行的 ▶ 按钮，生成前先试听效果

### 文本输入
- **导入 .txt 文件**或直接在编辑区粘贴文本
- **多段支持** — 用 `=== Dialogue N ===` 分隔符将多段对话写在同一个文件中，自动生成多个 MP3
- **自动文本清洗** — 去除 Tab、统一智能引号（`"` → `"`）、合并多余空行
- **灵活格式** — 支持中文角色名、全角冒号（`：`）、括号舞台注释 `(旁白)` 以及 `#` 注释行

### 语速控制

| 预设 | 速率 | 适用场景 |
|------|------|----------|
| 慢速 | −20% | 初学者、第一遍跟听 |
| 正常 | 0% | 标准语速 |
| 快速 | +20% | 模拟母语对话节奏 |
| 考试 | −10% | 英语考试标准语速（默认） |

提供 −50% 至 +50% 范围的微调滑块，可在预设基础上进一步调整。

### 考试 / 课堂模式
- **段落提示音** — 每段开头自动插入叮声 + 语音播报「Section 1. Section 1.」
- **重复播放** — 每段对话可重复播放 1–5 次
- **停顿控制** — 独立设置重复间停顿时长（0–30 秒）和段间停顿时长（0–60 秒）
- **合并为完整文件** — 将所有段落（含提示音和停顿）合并为一个 `_full.mp3`
- **音量标准化** — 输出前统一到指定 dBFS 电平（−1 / −3 / −6 / −9 / −12 dBFS）

### 稳定性
- **自动重试** — TTS 请求失败时自动重试 3 次，采用指数退避策略（1 秒 → 2 秒 → 4 秒）
- **随时停止** — 生成过程中可随时取消，已完成的文件不受影响
- **网络状态提示** — 启动时检测微软 TTS 服务连通性，每 60 秒刷新一次，断网时顶部显示醒目警告
- **ffmpeg 自动定位** — 优先使用随包内置的 ffmpeg，找不到则回退至系统 PATH

### 个性化偏好
- **声音模板** — 保存和加载角色→声音的映射组合（如「考试套装 A」「故事包 B」）
- **配置持久化** — 语速、停顿、输出目录、主题等全部设置自动保存到 `config.json`，下次启动自动恢复
- **深色 / 浅色主题** — 随时切换，立即生效

---

## 对话文本格式

```
=== Dialogue 1 ===
# 这是注释行，会被忽略

Alice: Good morning! Did you sleep well?
Bob: Not really. My neighbor decided 3am was the perfect time to practice drums.
Alice: That's terrible. Have you talked to them?
Bob: I tried. They said the neighbors on the other side encouraged them.

=== Dialogue 2 ===
(旁白) Tom: Walks into the room nervously.
Lily：Tom，你去哪儿了？我们找你找了十分钟。
Tom: I'm outside City Hall, and I have a serious problem.
```

**格式规则：**

| 规则 | 说明 |
|------|------|
| 基本格式 | `角色名: 台词内容` |
| 分段分隔符 | `=== Dialogue N ===` 或 `=== N ===`，每段生成独立文件 |
| 注释行 | 以 `#` 开头的行会被忽略 |
| 括号前缀 | `(旁白)`、`[Stage]`、`（注释）` 等括号内容会自动从角色名中去除 |
| 中文支持 | 中文角色名和全角冒号（`：`）完全兼容 |
| 空行 | 任意位置的空行均被忽略，不影响解析 |

---

## 可用声音列表

| 性别 | 声音名称 | 风格特点 |
|------|----------|----------|
| 女声 | AriaNeural | 表现力强、活泼生动，适合日常对话 |
| 女声 | EmmaNeural | 温暖自然 |
| 女声 | MichelleNeural | 清晰干练，适合播报 |
| 女声 | JennyNeural | 友好亲切，口语感强 |
| 女声 | AnaNeural | 轻柔温和 |
| 男声 | AndrewNeural | 轻松随意，年轻感强 |
| 男声 | RogerNeural | 成熟稳重，低沉有力 |
| 男声 | BrianNeural | 休闲自在，平易近人 |
| 男声 | ChristopherNeural | 低沉清晰 |
| 男声 | EricNeural | 自然中性 |
| 男声 | GuyNeural | 标准播音腔 |
| 男声 | SteffanNeural | 温暖自信 |

> 所有声音均为 `en-US` 神经网络语音，合成时需要联网（使用微软 Edge TTS 服务，完全免费，无需账号）。

---

## 安装与运行

### 环境要求

- Python 3.10 或更高版本
- [ffmpeg](https://ffmpeg.org/download.html) — 需在系统 PATH 中，或放置于 `vendor/ffmpeg/ffmpeg.exe`
- 网络连接（用于 TTS 合成）

### 安装依赖

```bash
pip install edge-tts customtkinter pygame pydub appdirs
```

或一键安装：

```bash
pip install -r requirements.txt
```

### 启动程序

```bash
python main.py
```

---

## ffmpeg 配置

ffmpeg 用于音频拼接和音量标准化，有以下两种配置方式：

**方式一 — 系统安装（推荐开发环境使用）：**

```bash
# Windows（使用 winget）
winget install ffmpeg

# 或从 https://ffmpeg.org/download.html 下载，
# 将 bin/ 目录添加到系统环境变量 PATH 中
```

**方式二 — 随应用内置：**

将 `ffmpeg.exe` 放置到以下路径：
```
tts_gui/
└── vendor/
    └── ffmpeg/
        └── ffmpeg.exe
```
程序启动时优先检测此路径，找不到时再回退到系统 PATH。

---

## 打包为独立 .exe（Windows）

1. 安装 PyInstaller：
   ```bash
   pip install pyinstaller
   ```

2. 将 `ffmpeg.exe` 放入 `vendor/ffmpeg/ffmpeg.exe`

3. （可选）将 256×256 的图标文件放置于 `assets/icon.ico`

4. 执行打包命令：
   ```bash
   pyinstaller tts_gui.spec --clean --noconfirm
   ```

5. 输出目录为 `dist/DialogueTTSGenerator/`，压缩后即可分发。目标机器无需安装 Python 或 ffmpeg。

> **预估包体积：** 约 120 MB（其中 ffmpeg.exe 约占 80 MB）

---

## 项目结构

```
tts_gui/
├── main.py                        # 程序入口
├── requirements.txt               # Python 依赖列表
├── tts_gui.spec                   # PyInstaller 打包配置
├── assets/
│   ├── icon.ico                   # 应用图标（自行替换）
│   └── ding.mp3                   # 段落提示音
├── vendor/
│   └── ffmpeg/
│       └── ffmpeg.exe             # 内置 ffmpeg（打包用）
└── app/
    ├── window.py                  # 主窗口，负责各面板组装与事件路由
    ├── models/
    │   ├── voices.py              # 声音列表与 VoiceAssignment 数据类
    │   └── name_gender.py         # 英文名 → 性别词典（约 500 条）
    ├── core/
    │   ├── parser.py              # 文本清洗与对话解析
    │   ├── generator.py           # 异步 TTS 生成（含重试与取消）
    │   └── ffmpeg_utils.py        # ffmpeg 路径解析 + pydub 初始化
    ├── utils/
    │   ├── config.py              # 配置持久化（config.json，防抖写入）
    │   ├── templates.py           # 声音模板保存 / 加载
    │   └── threading_helpers.py   # Worker 线程与 asyncio 桥接
    ├── panels/
    │   ├── text_panel.py          # 左栏：文本编辑 + 语速控制
    │   ├── voice_panel.py         # 中栏：声音分配 + 输出设置
    │   ├── exam_panel.py          # 右栏：考试 / 课堂选项
    │   ├── bottom_bar.py          # 生成按钮 + 进度条 + 日志
    │   └── player_bar.py          # 内嵌 MP3 播放器
    └── widgets/
        └── voice_row.py           # 单个角色行 widget
```

---

## 配置文件位置

所有设置自动保存，无需手动配置：

| 操作系统 | 配置文件路径 |
|----------|-------------|
| Windows | `%APPDATA%\DialogueTTS\config.json` |
| macOS | `~/Library/Application Support/DialogueTTS/config.json` |
| Linux | `~/.config/DialogueTTS/config.json` |

声音模板保存在同目录下的 `templates/` 子文件夹中。

---

## 已知限制

- **需要网络连接** — 微软 Edge TTS 为云服务，离线状态下无法合成
- **仅支持英文声音** — 当前声音列表限于 `en-US`；如需其他语言，可在 `app/models/voices.py` 中手动添加对应的 Neural 声音 ID
- **超长台词可能被截断** — 单行超过约 500 个字符时，TTS 服务可能静默截断，建议手动拆分
- **播放器依赖 pygame** — 若 pygame 未安装，内嵌播放器会被静默禁用，其他功能不受影响

---

## 许可证

MIT — 详见 [LICENSE](LICENSE) 文件。

---

## 致谢

- [edge-tts](https://github.com/rany2/edge-tts) — 微软 Edge TTS 服务的 Python 封装
- [customtkinter](https://github.com/TomSchimansky/CustomTkinter) — 现代化 tkinter UI 框架
- [pydub](https://github.com/jiaaro/pydub) — 音频处理库
- [pygame](https://www.pygame.org/) — 音频播放
