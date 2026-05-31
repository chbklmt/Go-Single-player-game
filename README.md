# 围棋 AI 对战 / Go AI Battle

[English](#english) | [中文](#chinese)

<a name="chinese"></a>

## 简介

一款基于 Python + Pygame 开发的本地围棋 AI 对战应用，采用现代化的苹果风格 UI 设计。支持 19x19 标准棋盘，内置简易 AI，可选配置 KataGo 专业引擎。

### ✨ 特性

- 🎨 **现代化 UI** - 毛玻璃质感、浅色渐变背景、平滑动画过渡
- 🤖 **双 AI 引擎** - 内置 5 档难度 AI + 可选 KataGo 专业引擎
- 🎮 **完整规则** - 提子、禁入点、打劫检测、自动数子
- 💾 **即开即用** - 单文件 EXE (27MB)，无需安装 Python
- 🌐 **中文界面** - 全中文操作界面

### 📸 截图

**主菜单 - 苹果风格设计**

![主菜单](screenshots/menu.png)

**对局界面 - 19x19 标准棋盘**

![对局界面](screenshots/game.png)

## 快速开始

### 方式 1：直接运行 EXE（推荐）

1. 下载 [Releases](../../releases) 中的 `围棋AI对战.exe`
2. 双击运行即可

### 方式 2：从源码运行

```bash
# 克隆仓库
git clone https://github.com/chbklmt/Go-Single-player-game.git
cd Go-Single-player-game

# 安装依赖
pip install -r requirements.txt

# 运行
python main.py
```

## 配置 KataGo（可选）

如需使用专业 AI 引擎，在 EXE 同目录或项目根目录创建以下结构：

```
engines/
└── katago/
    ├── katago.exe          # KataGo 可执行文件
    ├── model.bin.gz        # 神经网络模型
    └── config.cfg          # 配置文件
```

下载地址：[KataGo Releases](https://github.com/lightvector/KataGo/releases)

## 使用说明

### 菜单流程

1. **选择难度** - 入门 / 简单 / 普通 / 困难 / 专家
2. **选择执棋** - 执黑先行 / 执白后行
3. **确认开始** - 查看配置并开始对局

### 对局操作

- **落子** - 鼠标点击棋盘交叉点
- **停一手** - 跳过本回合
- **结束数子** - 触发终局计算（需确认）
- **认输** - 直接认输
- **重新开始** - 开始新对局
- **返回菜单** - 返回主菜单

## 技术架构

- **UI 框架**: Pygame 2.5+
- **AI 引擎**: 
  - 内置启发式 AI（5 档难度）
  - KataGo GTP 适配器（可选）
- **游戏逻辑**: 完整围棋规则实现
- **打包工具**: PyInstaller

详见 [CLAUDE.md](CLAUDE.md) 了解代码架构。

## 开发

```bash
# 安装开发依赖
pip install -r requirements.txt

# 运行应用
python main.py

# 打包 EXE
pyinstaller --onefile --windowed --name="围棋AI对战" main.py
```

## 许可证

[MIT License](LICENSE)

---

<a name="english"></a>

## Introduction

A local Go AI battle application built with Python + Pygame, featuring a modern Apple-style UI design. Supports standard 19x19 board, built-in simple AI, and optional KataGo professional engine.

### ✨ Features

- 🎨 **Modern UI** - Frosted glass effect, light gradient background, smooth animations
- 🤖 **Dual AI Engines** - Built-in 5-level AI + optional KataGo professional engine
- 🎮 **Complete Rules** - Capture, suicide prevention, ko detection, automatic scoring
- 💾 **Ready to Use** - Single-file EXE (27MB), no Python installation required
- 🌐 **Chinese Interface** - Full Chinese UI

### 📸 Screenshots

*(Screenshots to be added)*

## Quick Start

### Option 1: Run EXE Directly (Recommended)

1. Download `围棋AI对战.exe` from [Releases](../../releases)
2. Double-click to run

### Option 2: Run from Source

```bash
# Clone repository
git clone https://github.com/chbklmt/Go-Single-player-game.git
cd Go-Single-player-game

# Install dependencies
pip install -r requirements.txt

# Run
python main.py
```

## Configure KataGo (Optional)

To use the professional AI engine, create the following structure in the same directory as the EXE or project root:

```
engines/
└── katago/
    ├── katago.exe          # KataGo executable
    ├── model.bin.gz        # Neural network model
    └── config.cfg          # Configuration file
```

Download: [KataGo Releases](https://github.com/lightvector/KataGo/releases)

## Usage

### Menu Flow

1. **Select Difficulty** - Beginner / Easy / Normal / Hard / Expert
2. **Select Color** - Play Black / Play White
3. **Confirm Start** - Review settings and start game

### Game Controls

- **Place Stone** - Click on board intersection
- **Pass** - Skip current turn
- **Count Territory** - Trigger game end calculation (requires confirmation)
- **Resign** - Resign immediately
- **New Game** - Start a new game
- **Return to Menu** - Go back to main menu

## Technical Architecture

- **UI Framework**: Pygame 2.5+
- **AI Engines**: 
  - Built-in heuristic AI (5 difficulty levels)
  - KataGo GTP adapter (optional)
- **Game Logic**: Complete Go rules implementation
- **Packaging**: PyInstaller

See [CLAUDE.md](CLAUDE.md) for code architecture details.

## Development

```bash
# Install development dependencies
pip install -r requirements.txt

# Run application
python main.py

# Build EXE
pyinstaller --onefile --windowed --name="围棋AI对战" main.py
```

## License

[MIT License](LICENSE)
