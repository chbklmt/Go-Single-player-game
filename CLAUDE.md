# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

本地 19x19 围棋 AI 对战应用，使用 Python + Pygame 构建。支持人机对弈，内置简易 AI，可选配置 KataGo 引擎。

## 运行与开发

```bash
# 安装依赖
pip install -r requirements.txt

# 运行应用
python main.py
```

无测试套件。应用为单体 GUI 程序，验证修改需直接运行。

## 架构要点

### 模块职责

- **`game/`**: 核心围棋逻辑
  - `board.py`: 棋盘常量、坐标转换（包括 GTP 格式）、基础工具函数
  - `game_state.py`: 游戏状态管理，包含完整规则实现（提子、禁入点、打劫检测、终局计算）
  
- **`ai/`**: AI 引擎层
  - `simple_ai.py`: 内置启发式 AI，五个难度等级通过候选池大小控制
  - `katago_engine.py`: KataGo GTP 适配器，通过 subprocess 管道通信
  
- **`ui/`**: Pygame UI 层
  - `app.py`: 主应用循环，管理菜单/游戏模式切换、AI 线程协调
  - `board_view.py`: 棋盘渲染与鼠标交互
  - `theme.py` / `widgets.py`: UI 样式与组件

### 关键设计

**AI 线程模型**  
AI 计算在后台线程执行，避免阻塞 60fps 主循环。流程：
1. 检测到 AI 回合时，设置 `ai_pending_since` 时间戳
2. 250ms 延迟后启动 `_calculate_ai_move` 线程
3. 线程完成后将结果写入 `ai_result`
4. 主循环在 `_apply_ai_result()` 中检查并应用结果

**注意**：线程中传递 `job_state` 快照，应用结果前检查 `job_state is self.state` 确保状态未变。

**KataGo 集成**  
通过 GTP（Go Text Protocol）与 KataGo 通信：
- 启动时检查 `engines/katago/` 下的三个文件（exe/model/config）
- 每次 `genmove` 前通过 `sync_from_state()` 重放完整棋谱同步状态
- 缺失 KataGo 时自动降级到内置 AI

**游戏规则实现**  
`GameState.play()` 执行完整规则检查：
1. 在副本棋盘上试探落子
2. 提取对方无气棋块
3. 检查己方棋块是否有气（禁入点）
4. 检查局面哈希是否重复（打劫/循环）
5. 通过后更新实际状态

**中文 UI**  
界面使用中文，字体硬编码为 `C:/Windows/Fonts/msyh.ttc`（微软雅黑）。修改 UI 文本时保持中文，或需同步更新 `DIFFICULTY_LABELS` 等映射。

## KataGo 配置

将以下文件放入 `engines/katago/` 启用 KataGo：
- `katago.exe` (Windows 可执行文件)
- `model.bin.gz` (神经网络模型)
- `config.cfg` (KataGo 配置文件)

缺失时应用自动使用内置 AI，无需额外配置。
