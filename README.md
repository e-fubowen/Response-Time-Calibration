# Response Time Calibration

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![Status](https://img.shields.io/badge/status-stable-green.svg)](https://github.com/yourusername/Response-Time-Calibration)

一个专门用于分析语音助手响应时间的工具，能够从视频或音频文件中提取语音交互，自动识别用户语音和TTS（文本转语音）响应，并精确计算响应时间。

## 🚀 特性

- **🎯 精确响应时间分析**：高精度检测语音起止点，精确计算响应时间
- **📹 多格式支持**：支持MP4视频和WAV音频文件
- **🔍 智能语音检测**：使用Silero VAD模型进行语音活动检测
- **🏷️ 自动语音分类**：基于MFCC特征和DBSCAN聚类自动分类用户/TTS语音
- **🎚️ 高精度起止点检测**：融合多种检测算法，支持亚像素优化
- **🗣️ ASR语音转写**：集成FunASR引擎，支持繁简转换
- **🔄 智能交互配对**：自动配对用户查询与系统响应
- **📊 详细统计分析**：生成完整的响应时间分析报告
- **⚙️ 灵活配置**：YAML配置文件，支持自定义参数

## 📦 安装

### 环境要求

- Python 3.8+
- FFmpeg（用于视频处理）

### 安装步骤

1. **克隆仓库**
```bash
git clone https://github.com/yourusername/Response-Time-Calibration.git
cd Response-Time-Calibration
```

2. **创建虚拟环境**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **安装FFmpeg**
```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# Windows
# 从 https://ffmpeg.org/download.html 下载并添加到PATH
```

## 🎯 快速开始

### 基本使用

```python
from core.analyzer import VoiceResponseAnalyzer

# 创建分析器
analyzer = VoiceResponseAnalyzer()

# 分析视频文件
results = analyzer.analyze_video("path/to/your/video.mp4")

# 保存结果
results.to_csv("response_times.csv", index=False)
```

### 命令行使用

```bash
# 分析视频文件
python main.py

# 分析音频文件
python main.py --audio path/to/audio.wav
```

## ⚙️ 配置

项目使用YAML配置文件，默认配置位于 `config/default.yaml`。你可以修改配置参数来调整分析精度和性能。

### 主要配置项

```yaml
# VAD配置
vad:
  model: silero
  min_speech_duration: 0.3
  min_silence_duration: 0.5

# 分类配置
classification:
  clustering_method: dbscan
  eps: 0.3

# 起止点检测配置
onset_detection:
  methods: [energy, phase, spectral, complex]
  precision_target: "10ms"

# 配对配置
pairing:
  wakeup_keywords: ["小爱同学", "小爱", "你好小爱"]
  max_wait: 10.0
```

## 📊 输出格式

### CSV输出文件

分析结果将保存为CSV文件，包含以下字段：

| 字段 | 描述 |
|------|------|
| sequence | 序列号 |
| session_id | 会话ID |
| type | 响应类型（"唤醒响应"或"查询响应"） |
| query_text | 用户查询文本 |
| reply_text | 系统回复文本 |
| query_start | 查询开始时间（秒） |
| query_end | 查询结束时间（秒） |
| reply_start | 回复开始时间（秒） |
| reply_end | 回复结束时间（秒） |
| response_time_ms | 响应时间（毫秒） |
| precision | 精度标识 |

### 语音段文件

处理后的语音段将保存在 `segments_auto/` 目录中，命名格式为：
`seg_XXXX_start-end.wav`

## 📁 项目结构

```
Response-Time-Calibration/
├── main.py                    # 主程序入口
├── requirements.txt           # 项目依赖
├── config/                    # 配置文件目录
│   └── default.yaml          # 默认配置文件
├── core/                      # 核心功能模块
│   ├── __init__.py           # 模块初始化
│   ├── analyzer.py           # 主分析引擎
│   ├── audio_processor.py    # 音频处理模块
│   ├── asr_engine.py        # ASR识别引擎
│   ├── auto_classifier.py    # 自动语音分类器
│   ├── interaction_pairer.py # 交互配对器
│   ├── onset_detector.py     # 起止点检测器
│   └── vad_engine.py        # VAD语音检测引擎
├── utils/                     # 工具模块
│   ├── __init__.py
│   ├── config_loader.py      # 配置加载器
│   └── logger.py            # 日志管理
├── segments/                 # 语音段存储目录
├── logs/                    # 日志文件目录
└── examples/                # 示例文件
```

## 🧪 示例

### 示例1：分析视频文件

```python
from core.analyzer import VoiceResponseAnalyzer

# 创建分析器
analyzer = VoiceResponseAnalyzer()

# 分析视频
video_path = "path/to/your/video.mp4"
results = analyzer.analyze_video(video_path)

# 显示结果
print(f"检测到 {len(results)} 个交互")
print(f"平均响应时间: {results['response_time_ms'].mean():.1f}ms")

# 保存结果
results.to_csv("response_analysis.csv", index=False)
```

### 示例2：自定义配置

```python
from core.analyzer import VoiceResponseAnalyzer
from utils.config_loader import ConfigLoader

# 加载自定义配置
config = ConfigLoader("path/to/custom_config.yaml")
analyzer = VoiceResponseAnalyzer(config)

# 分析音频文件
audio_path = "path/to/audio.wav"
results = analyzer.analyze_audio(audio_path)
```

## 🔧 开发

### 环境设置

```bash
# 克隆仓库
git clone https://github.com/yourusername/Response-Time-Calibration.git
cd Response-Time-Calibration

# 创建开发环境
python -m venv venv
source venv/bin/activate

# 安装开发依赖
pip install -r requirements.txt
pip install pytest black flake8 mypy
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_analyzer.py

# 生成覆盖率报告
pytest --cov=core --cov-report=html
```

### 代码格式化

```bash
# 格式化代码
black .

# 检查代码风格
flake8 .

# 类型检查
mypy core/
```

## 📈 性能优化

### 1. GPU加速

如果支持CUDA，可以在配置中启用GPU：

```yaml
asr:
  use_gpu: true

vad:
  use_gpu: true
```

### 2. 批量处理

```python
# 批量处理多个文件
video_files = ["video1.mp4", "video2.mp4", "video3.mp4"]
for video_file in video_files:
    analyzer = VoiceResponseAnalyzer()
    results = analyzer.analyze_video(video_file)
    results.to_csv(f"results_{video_file}.csv", index=False)
```

## 🤝 贡献

欢迎贡献代码！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

### 贡献指南

- 遵循PEP 8代码规范
- 添加适当的测试
- 更新文档
- 确保所有测试通过

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🆘 支持

如果你遇到问题或有建议，请：

1. 查看 [FAQ](docs/FAQ.md)
2. 搜索现有的 [Issues](https://github.com/yourusername/Response-Time-Calibration/issues)
3. 创建新的 Issue

## 📞 联系方式

- 项目主页: https://github.com/yourusername/Response-Time-Calibration
- 问题反馈: https://github.com/yourusername/Response-Time-Calibration/issues
- 邮箱: your.email@example.com

## 🙏 致谢

- [Silero VAD](https://github.com/snakers4/silero-vad) - 语音活动检测模型
- [FunASR](https://github.com/alibaba-damo-academy/FunASR) - 自动语音识别
- [Librosa](https://librosa.org/) - 音频分析库

---

⭐ 如果这个项目对你有帮助，请考虑给我们一个星标！