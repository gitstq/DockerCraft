<div align="center">

# 🐳 DockerCraft

**Lightweight Terminal Docker Intelligent Management Engine**

**轻量级终端Docker智能管理引擎**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Required-2496ED?logo=docker)](https://docker.com)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-orange.svg)]()

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

<a name="english"></a>
## 🎉 English

### ✨ Features

- 🚀 **Zero Dependencies** - Pure Python standard library, no pip install required
- 🎨 **Interactive TUI** - Beautiful terminal interface with keyboard navigation
- 🏥 **Health Diagnostics** - Intelligent container health scoring and recommendations
- 💡 **Resource Optimization** - Detect waste and optimize Docker resource usage
- 📊 **Real-time Monitoring** - CPU/Memory usage stats for running containers
- 🔧 **Full Management** - Complete container, image, volume, and network management
- 🌈 **Multi-theme Support** - Default, Dark, Light, Ocean themes
- ⚡ **Lightning Fast** - Optimized for speed, minimal resource footprint

### 🚀 Quick Start

#### Requirements
- Python 3.8+
- Docker installed and running

#### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/DockerCraft.git
cd DockerCraft

# Install
pip install .

# Or run directly without installation
python -m dockercraft
```

#### Usage

```bash
# Launch interactive TUI
dockercraft

# List containers
dockercraft ps
dockercraft ps -a

# Container operations
dockercraft start <container>
dockercraft stop <container>
dockercraft restart <container>
dockercraft rm <container>

# View logs
dockercraft logs <container> -n 100

# Image management
dockercraft images
dockercraft pull <image>
dockercraft rmi <image>

# Health check
dockercraft health

# Resource optimization
dockercraft optimize

# System cleanup
dockercraft prune --all
```

### 📖 TUI Navigation

| Key | Action |
|-----|--------|
| `↑/↓` | Navigate list |
| `Enter` | Start/Stop container |
| `l` | View logs |
| `s` | Start container |
| `p` | Stop container |
| `d` | Remove item |
| `r` | Refresh |
| `C/I/V/N/H/O` | Switch views |
| `q` | Quit |

### 💡 Health Check Scoring

DockerCraft analyzes containers across 5 dimensions:

1. **Running State** (30%) - Container uptime and exit codes
2. **Restart Policy** (20%) - Restart count and configuration
3. **Resource Limits** (20%) - Memory/CPU constraints
4. **Health Config** (15%) - Health check settings
5. **Log Errors** (15%) - Error patterns in logs

Score interpretation:
- **80-100**: Healthy ✅
- **50-79**: Warning ⚠️
- **0-49**: Critical 🔴

### 📦 Project Structure

```
dockercraft/
├── dockercraft/
│   ├── __init__.py
│   ├── core.py           # Main application logic
│   ├── docker_client.py  # Docker API client
│   ├── health.py         # Health diagnostics
│   ├── optimizer.py      # Resource optimization
│   └── ui.py             # TUI interface
├── tests/
├── scripts/
│   ├── build.sh
│   └── install.sh
├── setup.py
├── requirements.txt
└── README.md
```

### 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<a name="简体中文"></a>
## 🎉 简体中文

### ✨ 核心特性

- 🚀 **零依赖** - 纯Python标准库实现，无需pip安装依赖
- 🎨 **交互式TUI** - 美观的终端界面，支持键盘导航
- 🏥 **健康诊断** - 智能容器健康度评分与优化建议
- 💡 **资源优化** - 检测浪费并优化Docker资源使用
- 📊 **实时监控** - 运行容器的CPU/内存使用统计
- 🔧 **全面管理** - 完整的容器、镜像、卷、网络管理
- 🌈 **多主题支持** - 默认、暗黑、明亮、海洋主题
- ⚡ **极速轻量** - 针对速度优化，资源占用极小

### 🚀 快速开始

#### 环境要求
- Python 3.8+
- 已安装并运行的Docker

#### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/DockerCraft.git
cd DockerCraft

# 安装
pip install .

# 或直接运行，无需安装
python -m dockercraft
```

#### 使用方法

```bash
# 启动交互式TUI
dockercraft

# 列出容器
dockercraft ps
dockercraft ps -a

# 容器操作
dockercraft start <容器名>
dockercraft stop <容器名>
dockercraft restart <容器名>
dockercraft rm <容器名>

# 查看日志
dockercraft logs <容器名> -n 100

# 镜像管理
dockercraft images
dockercraft pull <镜像名>
dockercraft rmi <镜像ID>

# 健康检查
dockercraft health

# 资源优化
dockercraft optimize

# 系统清理
dockercraft prune --all
```

### 📖 TUI导航

| 按键 | 功能 |
|-----|------|
| `↑/↓` | 列表导航 |
| `Enter` | 启动/停止容器 |
| `l` | 查看日志 |
| `s` | 启动容器 |
| `p` | 停止容器 |
| `d` | 删除项目 |
| `r` | 刷新 |
| `C/I/V/N/H/O` | 切换视图 |
| `q` | 退出 |

### 💡 健康检查评分

DockerCraft从5个维度分析容器健康度：

1. **运行状态** (30%) - 容器运行时间和退出码
2. **重启策略** (20%) - 重启次数和配置
3. **资源限制** (20%) - 内存/CPU限制设置
4. **健康检查** (15%) - 健康检查配置
5. **日志错误** (15%) - 日志中的错误模式

评分解读：
- **80-100**: 健康 ✅
- **50-79**: 警告 ⚠️
- **0-49**: 严重 🔴

### 📦 项目结构

```
dockercraft/
├── dockercraft/
│   ├── __init__.py
│   ├── core.py           # 主应用逻辑
│   ├── docker_client.py  # Docker API客户端
│   ├── health.py         # 健康诊断
│   ├── optimizer.py      # 资源优化
│   └── ui.py             # TUI界面
├── tests/
├── scripts/
│   ├── build.sh
│   └── install.sh
├── setup.py
├── requirements.txt
└── README.md
```

### 🤝 贡献指南

欢迎提交Pull Request参与贡献！

### 📄 开源协议

本项目采用MIT协议开源 - 详见 [LICENSE](LICENSE) 文件。

---

<a name="繁體中文"></a>
## 🎉 繁體中文

### ✨ 核心特性

- 🚀 **零依賴** - 純Python標準庫實現，無需pip安裝依賴
- 🎨 **交互式TUI** - 美觀的終端界面，支援鍵盤導航
- 🏥 **健康診斷** - 智能容器健康度評分與優化建議
- 💡 **資源優化** - 檢測浪費並優化Docker資源使用
- 📊 **實時監控** - 運行容器的CPU/記憶體使用統計
- 🔧 **全面管理** - 完整的容器、映像檔、卷、網路管理
- 🌈 **多主題支援** - 預設、暗黑、明亮、海洋主題
- ⚡ **極速輕量** - 針對速度優化，資源佔用極小

### 🚀 快速開始

#### 環境要求
- Python 3.8+
- 已安裝並運行的Docker

#### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/DockerCraft.git
cd DockerCraft

# 安裝
pip install .

# 或直接運行，無需安裝
python -m dockercraft
```

#### 使用方法

```bash
# 啟動交互式TUI
dockercraft

# 列出容器
dockercraft ps
dockercraft ps -a

# 容器操作
dockercraft start <容器名>
dockercraft stop <容器名>
dockercraft restart <容器名>
dockercraft rm <容器名>

# 查看日誌
dockercraft logs <容器名> -n 100

# 映像檔管理
dockercraft images
dockercraft pull <映像檔名>
dockercraft rmi <映像檔ID>

# 健康檢查
dockercraft health

# 資源優化
dockercraft optimize

# 系統清理
dockercraft prune --all
```

### 📖 TUI導航

| 按鍵 | 功能 |
|-----|------|
| `↑/↓` | 列表導航 |
| `Enter` | 啟動/停止容器 |
| `l` | 查看日誌 |
| `s` | 啟動容器 |
| `p` | 停止容器 |
| `d` | 刪除項目 |
| `r` | 刷新 |
| `C/I/V/N/H/O` | 切換視圖 |
| `q` | 退出 |

### 💡 健康檢查評分

DockerCraft從5個維度分析容器健康度：

1. **運行狀態** (30%) - 容器運行時間和退出碼
2. **重啟策略** (20%) - 重啟次數和配置
3. **資源限制** (20%) - 記憶體/CPU限制設定
4. **健康檢查** (15%) - 健康檢查配置
5. **日誌錯誤** (15%) - 日誌中的錯誤模式

評分解讀：
- **80-100**: 健康 ✅
- **50-79**: 警告 ⚠️
- **0-49**: 嚴重 🔴

### 📦 項目結構

```
dockercraft/
├── dockercraft/
│   ├── __init__.py
│   ├── core.py           # 主應用邏輯
│   ├── docker_client.py  # Docker API客戶端
│   ├── health.py         # 健康診斷
│   ├── optimizer.py      # 資源優化
│   └── ui.py             # TUI界面
├── tests/
├── scripts/
│   ├── build.sh
│   └── install.sh
├── setup.py
├── requirements.txt
└── README.md
```

### 🤝 貢獻指南

歡迎提交Pull Request參與貢獻！

### 📄 開源協議

本項目採用MIT協議開源 - 詳見 [LICENSE](LICENSE) 文件。

---

## 🔗 Links

- **GitHub**: https://github.com/gitstq/DockerCraft
- **Issues**: https://github.com/gitstq/DockerCraft/issues
- **Releases**: https://github.com/gitstq/DockerCraft/releases

## ⭐ Star History

If you find DockerCraft helpful, please give us a star! ⭐

---

<div align="center">

Made with ❤️ by DockerCraft Team

</div>
