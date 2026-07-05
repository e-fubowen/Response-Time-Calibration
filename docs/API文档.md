# API 文档

本文档详细介绍了 Response Time Calibration 的 API 接口和使用方法。

## 目录

- [核心类](#核心类)
  - [VoiceResponseAnalyzer](#voiceresponseanalyzer)
  - [AudioProcessor](#audioprocessor)
  - [VADEngine](#vadengine)
  - [AutoVoiceClassifier](#autovoiceclassifier)
  - [InteractionPairer](#interactionpairer)
  - [ASREngine](#asrengine)
  - [HighPrecisionOnsetDetector](#highprecisiononsetdetector)
- [工具类](#工具类)
  - [ConfigLoader](#configloader)
  - [Logger](#logger)
- [数据结构](#数据结构)
  - [分析结果](#分析结果)
  - [语音段信息](#语音段信息)
  - [交互配对](#交互配对)
- [配置文件](#配置文件)
- [示例代码](#示例代码)

## 核心类

### VoiceResponseAnalyzer

主要的分析引擎，协调整个分析流程。

```python
from core.analyzer import VoiceResponseAnalyzer
from utils.config_loader import ConfigLoader
```

#### 构造函数

```python
def __init__(self, config_path: str = None)
```

**参数:**
- `config_path` (str, optional): 配置文件路径，默认为 None（使用默认配置）

**示例:**
```python
# 使用默认配置
analyzer = VoiceResponseAnalyzer()

# 使用自定义配置
analyzer = VoiceResponseAnalyzer("config/custom.yaml")
```

#### 方法

##### analyze_video

分析视频文件，提取音频并进行响应时间分析。

```python
def analyze_video(self, video_path: str, output_csv: str = None) -> pd.DataFrame
```

**参数:**
- `video_path` (str): 视频文件路径
- `output_csv` (str, optional): 输出CSV文件路径，默认为 None

**返回:**
- `pd.DataFrame`: 分析结果DataFrame

**示例:**
```python
results = analyzer.analyze_video("video.mp4")
print(f"检测到 {len(results)} 个交互")
```

##### analyze_audio

直接分析音频文件。

```python
def analyze_audio(self, audio_path: str, output_csv: str = None) -> pd.DataFrame
```

**参数:**
- `audio_path` (str): 音频文件路径
- `output_csv` (str, optional): 输出CSV文件路径，默认为 None

**返回:**
- `pd.DataFrame`: 分析结果DataFrame

**示例:**
```python
results = analyzer.analyze_audio("audio.wav")
```

##### format_results

格式化分析结果。

```python
def format_results(self, results: List[Dict]) -> pd.DataFrame
```

**参数:**
- `results` (List[Dict]): 原始结果列表

**返回:**
- `pd.DataFrame`: 格式化后的DataFrame

### AudioProcessor

音频处理模块，负责音频文件的读写和处理。

```python
from core.audio_processor import AudioProcessor
```

#### 构造函数

```python
def __init__(self, config: ConfigLoader)
```

**参数:**
- `config` (ConfigLoader): 配置对象

#### 方法

##### extract_audio_from_video

从视频文件中提取音频。

```python
def extract_audio_from_video(self, video_path: str, output_path: str) -> str
```

**参数:**
- `video_path` (str): 视频文件路径
- `output_path` (str): 输出音频文件路径

**返回:**
- `str`: 提取的音频文件路径

**示例:**
```python
audio_path = audio_processor.extract_audio_from_video("video.mp4", "temp_audio.wav")
```

##### load_audio

加载音频文件。

```python
def load_audio(self, audio_path: str) -> Tuple[np.ndarray, int]
```

**参数:**
- `audio_path` (str): 音频文件路径

**返回:**
- `Tuple[np.ndarray, int]`: 音频数据和采样率

**示例:**
```python
audio_data, sr = audio_processor.load_audio("audio.wav")
```

##### save_segment

保存语音片段。

```python
def save_segment(self, audio_pydub, start: float, end: float, output_path: str)
```

**参数:**
- `audio_pydub`: Pydub音频对象
- `start` (float): 开始时间（秒）
- `end` (float): 结束时间（秒）
- `output_path` (str): 输出文件路径

**示例:**
```python
audio_processor.save_segment(audio_pydub, 1.0, 3.0, "segment.wav")
```

### VADEngine

语音活动检测引擎，使用Silero VAD模型进行语音检测。

```python
from core.vad_engine import VADEngine
```

#### 构造函数

```python
def __init__(self, config: ConfigLoader)
```

**参数:**
- `config` (ConfigLoader): 配置对象

#### 方法

##### detect_speech

检测语音段。

```python
def detect_speech(self, audio_data: np.ndarray) -> List[Tuple[float, float]]
```

**参数:**
- `audio_data` (np.ndarray): 音频数据

**返回:**
- `List[Tuple[float, float]]`: 语音段列表（开始时间，结束时间）

**示例:**
```python
segments = vad_engine.detect_speech(audio_data)
```

##### filter_segments

过滤语音段。

```python
def filter_segments(self, segments: List[Tuple[float, float]], audio_pydub, audio_processor: AudioProcessor) -> List[Tuple[float, float]]
```

**参数:**
- `segments` (List[Tuple[float, float]]): 原始语音段列表
- `audio_pydub`: Pydub音频对象
- `audio_processor` (AudioProcessor): 音频处理器对象

**返回:**
- `List[Tuple[float, float]]`: 过滤后的语音段列表

### AutoVoiceClassifier

自动语音分类器，基于MFCC特征和DBSCAN聚类自动分类用户/TTS语音。

```python
from core.auto_classifier import AutoVoiceClassifier
```

#### 构造函数

```python
def __init__(self, config: ConfigLoader)
```

**参数:**
- `config` (ConfigLoader): 配置对象

#### 方法

##### classify_all_segments

分类所有语音段。

```python
def classify_all_segments(self, segments_info: List[Dict]) -> List[Dict]
```

**参数:**
- `segments_info` (List[Dict]): 语音段信息列表

**返回:**
- `List[Dict]`: 分类后的语音段信息列表

**示例:**
```python
classified_segments = classifier.classify_all_segments(segments_info)
```

### InteractionPairer

交互配对器，自动配对用户查询与系统响应。

```python
from core.interaction_pairer import InteractionPairer
```

#### 构造函数

```python
def __init__(self, config: ConfigLoader)
```

**参数:**
- `config` (ConfigLoader): 配置对象

#### 方法

##### pair_interactions

配对交互。

```python
def pair_interactions(self, segments: List[Dict]) -> List[Dict]
```

**参数:**
- `segments` (List[Dict]): 语音段列表

**返回:**
- `List[Dict]]: 配对后的交互列表

**示例:**
```python
pairs = pairer.pair_interactions(classified_segments)
```

### ASREngine

ASR语音转写引擎，使用FunASR进行语音识别。

```python
from core.asr_engine import ASREngine
```

#### 构造函数

```python
def __init__(self, config: ConfigLoader)
```

**参数:**
- `config` (ConfigLoader): 配置对象

#### 方法

##### transcribe

转换单个音频文件。

```python
def transcribe(self, audio_path: str) -> str
```

**参数:**
- `audio_path` (str): 音频文件路径

**返回:**
- `str`: 转写文本

**示例:**
```python
text = asr_engine.transcribe("audio.wav")
```

##### transcribe_batch

批量转写音频文件。

```python
def transcribe_batch(self, audio_paths: List[str]) -> List[str]
```

**参数:**
- `audio_paths` (List[str]): 音频文件路径列表

**返回:**
- `List[str]`: 转写文本列表

### HighPrecisionOnsetDetector

高精度起止点检测器，融合多种检测算法。

```python
from core.onset_detector import HighPrecisionOnsetDetector
```

#### 构造函数

```python
def __init__(self, config: ConfigLoader)
```

**参数:**
- `config` (ConfigLoader): 配置对象

#### 方法

##### detect_onset

检测语音起点。

```python
def detect_onset(self, audio_path: str) -> float
```

**参数:**
- `audio_path` (str): 音频文件路径

**返回:**
- `float`: 起点偏移量（秒）

**示例:**
```python
onset_offset = onset_detector.detect_onset("audio.wav")
```

##### detect_offset

检测语音终点。

```python
def detect_offset(self, audio_path: str) -> float
```

**参数:**
- `audio_path` (str): 音频文件路径

**返回:**
- `float`: 终点偏移量（秒）

**示例:**
```python
offset_time = onset_detector.detect_offset("audio.wav")
```

## 工具类

### ConfigLoader

配置加载器，负责加载和管理YAML配置文件。

```python
from utils.config_loader import ConfigLoader
```

#### 构造函数

```python
def __init__(self, config_path: str = None)
```

**参数:**
- `config_path` (str, optional): 配置文件路径，默认为 None

#### 方法

##### load_config

加载配置文件。

```python
def load_config(self, config_path: str) -> Dict
```

**参数:**
- `config_path` (str): 配置文件路径

**返回:**
- `Dict`: 配置字典

##### get

获取配置值。

```python
def get(self, key: str, default=None)
```

**参数:**
- `key` (str): 配置键
- `default` (optional): 默认值

**返回:**
- 配置值或默认值

**示例:**
```python
config = ConfigLoader()
vad_config = config.get_vad_config()
```

### Logger

日志管理器，提供统一的日志功能。

```python
from utils.logger import logger
```

#### 使用方法

```python
# 记录不同级别的日志
logger.info("信息日志")
logger.warning("警告日志")
logger.error("错误日志")
logger.debug("调试日志")
```

## 数据结构

### 分析结果

分析结果以 pandas DataFrame 格式返回，包含以下字段：

| 字段 | 类型 | 描述 |
|------|------|------|
| sequence | int | 序列号 |
| session_id | int | 会话ID |
| type | str | 响应类型（"唤醒响应"或"查询响应"） |
| query_text | str | 用户查询文本 |
| reply_text | str | 系统回复文本 |
| query_start | float | 查询开始时间（秒） |
| query_end | float | 查询结束时间（秒） |
| reply_start | float | 回复开始时间（秒） |
| reply_end | float | 回复结束时间（秒） |
| response_time_ms | float | 响应时间（毫秒） |
| precision | str | 精度标识 |

**示例:**
```python
import pandas as pd

results = analyzer.analyze_video("video.mp4")

# 基本统计
print(f"总交互数: {len(results)}")
print(f"平均响应时间: {results['response_time_ms'].mean():.1f}ms")

# 筛选特定类型
wakeup_responses = results[results['type'] == '唤醒响应']
query_responses = results[results['type'] == '查询响应']

# 保存结果
results.to_csv("response_times.csv", index=False)
```

### 语音段信息

语音段信息以字典列表格式存储，包含以下字段：

| 字段 | 类型 | 描述 |
|------|------|------|
| id | int | 段ID |
| path | str | 文件路径 |
| start | float | 开始时间（秒） |
| end | float | 结束时间（秒） |
| duration | float | 持续时间（秒） |
| type | str | 语音类型（"user", "tts", "unknown"） |
| onset_offset | float | 起点偏移量（秒） |
| onset_time | float | 实际开始时间（秒） |
| end_time | float | 实际结束时间（秒） |
| real_duration | float | 实际持续时间（秒） |
| text | str | 转写文本 |

**示例:**
```python
segments_info = [
    {
        'id': 0,
        'path': 'segments_auto/seg_0001_0.64s-3.23s.wav',
        'start': 0.64,
        'end': 3.23,
        'duration': 2.59,
        'type': 'user',
        'text': '你好小爱同学'
    }
]
```

### 交互配对

交互配对以字典列表格式存储，包含以下字段：

| 字段 | 类型 | 描述 |
|------|------|------|
| round | int | 轮次 |
| type | str | 交互类型（"wakeup", "query"） |
| user_seg | Dict | 用户语音段信息 |
| tts_seg | Dict | TTS语音段信息 |
| user_text | str | 用户文本 |
| tts_text | str | TTS文本 |
| response_time | float | 响应时间（秒） |

**示例:**
```python
pairs = [
    {
        'round': 0,
        'type': 'wakeup',
        'user_seg': {...},
        'tts_seg': {...},
        'user_text': '小爱同学',
        'tts_text': '我在，有什么可以帮您的吗？',
        'response_time': 0.85
    }
]
```

## 配置文件

配置文件采用 YAML 格式，主要包含以下部分：

```yaml
# VAD配置
vad:
  model: silero
  min_speech_duration: 0.3
  min_silence_duration: 0.5
  energy_threshold: 0.01
  frame_size_ms: 10

# 分类配置
classification:
  clustering_method: dbscan
  eps: 0.3
  min_samples: 3
  tts_stability_threshold: 0.15
  duration_std_threshold: 0.5
  min_segment_duration: 0.3

# 起止点检测配置
onset_detection:
  methods: [energy, phase, spectral, complex]
  precision_target: "10ms"
  enable_subpixel_refinement: true
  sample_rate: 16000

# 配对配置
pairing:
  min_gap: 0.1
  max_wait: 10.0
  wakeup_keywords: ["小爱同学", "小爱", "你好小爱"]
  exit_keywords: ["退出语音", "退出", "最初语音"]
  clarification_keywords: ["请问", "您是想", "您是问"]

# ASR配置
asr:
  model: funasr
  language: zh
  use_gpu: false
  model_revision: "v2.0.4"

# 输出配置
output:
  csv_filename: "response_times_auto.csv"
  save_segments: true
  segments_dir: "segments_auto"
  precision_display: 2

# 处理配置
processing:
  use_cache: true
  cache_dir: "./cache"
  log_level: "INFO"
```

## 示例代码

### 基本使用

```python
from core.analyzer import VoiceResponseAnalyzer

# 创建分析器
analyzer = VoiceResponseAnalyzer()

# 分析视频
results = analyzer.analyze_video("video.mp4")

# 显示结果
print(f"检测到 {len(results)} 个交互")
print(f"平均响应时间: {results['response_time_ms'].mean():.1f}ms")

# 保存结果
results.to_csv("response_times.csv", index=False)
```

### 自定义配置

```python
from core.analyzer import VoiceResponseAnalyzer
from utils.config_loader import ConfigLoader

# 加载自定义配置
config = ConfigLoader("config/custom.yaml")
analyzer = VoiceResponseAnalyzer(config)

# 分析音频
results = analyzer.analyze_audio("audio.wav")
```

### 批量处理

```python
import os
from pathlib import Path
from core.analyzer import VoiceResponseAnalyzer

def process_directory(input_dir: str, output_dir: str):
    """批量处理目录中的所有视频文件"""
    
    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    
    # 获取所有视频文件
    video_files = list(Path(input_dir).glob("*.mp4"))
    
    for video_file in video_files:
        print(f"处理: {video_file}")
        
        # 创建分析器
        analyzer = VoiceResponseAnalyzer()
        
        # 分析视频
        results = analyzer.analyze_video(str(video_file))
        
        # 保存结果
        output_file = Path(output_dir) / f"{video_file.stem}_results.csv"
        results.to_csv(output_file, index=False)
        
        print(f"结果已保存: {output_file}")

# 使用示例
process_directory("videos/", "results/")
```

### 性能监控

```python
import time
import psutil
from core.analyzer import VoiceResponseAnalyzer

def analyze_with_monitoring(video_path: str):
    """带性能监控的分析"""
    
    # 监控开始
    start_time = time.time()
    process = psutil.Process()
    initial_memory = process.memory_info().rss / 1024 / 1024  # MB
    
    # 创建分析器
    analyzer = VoiceResponseAnalyzer()
    
    # 分析视频
    results = analyzer.analyze_video(video_path)
    
    # 监控结束
    end_time = time.time()
    final_memory = process.memory_info().rss / 1024 / 1024  # MB
    
    # 计算统计信息
    processing_time = end_time - start_time
    memory_usage = final_memory - initial_memory
    
    print(f"处理时间: {processing_time:.2f}秒")
    print(f"内存使用: {memory_usage:.2f}MB")
    print(f"检测到交互数: {len(results)}")
    print(f"平均响应时间: {results['response_time_ms'].mean():.1f}ms")
    
    return results

# 使用示例
results = analyze_with_monitoring("video.mp4")
```

### 自定义语音分类

```python
from core.auto_classifier import AutoVoiceClassifier
from utils.config_loader import ConfigLoader

# 创建自定义分类器
config = ConfigLoader()
classifier = AutoVoiceClassifier(config)

# 自定义分类逻辑
def custom_classifier(segments_info):
    """自定义分类函数"""
    classified_segments = []
    
    for segment in segments_info:
        # 这里添加自定义分类逻辑
        if segment['duration'] > 2.0:
            segment['type'] = 'tts'
        else:
            segment['type'] = 'user'
        
        classified_segments.append(segment)
    
    return classified_segments

# 使用自定义分类
classified_segments = custom_classifier(segments_info)
```

### 错误处理

```python
from core.analyzer import VoiceResponseAnalyzer
import logging

def safe_analyze_video(video_path: str):
    """安全分析视频，包含错误处理"""
    
    try:
        # 创建分析器
        analyzer = VoiceResponseAnalyzer()
        
        # 分析视频
        results = analyzer.analyze_video(video_path)
        
        return results
        
    except FileNotFoundError:
        logging.error(f"文件未找到: {video_path}")
        return None
        
    except Exception as e:
        logging.error(f"分析过程中发生错误: {e}")
        return None

# 使用示例
results = safe_analyze_video("video.mp4")
if results is not None:
    print(f"分析成功，检测到 {len(results)} 个交互")
```

## API 版本兼容性

当前 API 版本：1.0.0

### 向后兼容性

- 主要接口保持向后兼容
- 配置文件格式保持兼容
- 输出格式保持兼容

### 废弃警告

- 某些旧版本的配置参数可能被废弃
- 建议使用最新的配置格式

### 更新计划

- 计划支持更多音频格式
- 计划增加实时分析功能
- 计划增加更多机器学习模型

---

更多详细信息请参考 [用户指南](用户指南.md) 和 [配置指南](configuration.md)。