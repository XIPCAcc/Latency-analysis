# IPI Latency Analyzer

一个用于分析处理器间中断(IPI)延迟的工具，能够从文本文件中提取延迟数据并生成多种可视化图表。

## 功能特性

- **数据提取**：支持多种格式的延迟数据提取（us、μs、ns单位）
- **统计分析**：计算平均值、中位数、最大值等关键统计指标
- **可视化输出**：
  - 百分位分析图（Percentile Analysis）
  - 时间-延迟热力图（Time-Heatmap）
  - 核心延迟分布图（Core Latency Distribution）
  - 完整报告（包含多个分析面板）

## 安装依赖

```bash
pip install matplotlib numpy pandas seaborn
```

## 使用方法

### 基本用法

```bash
python analyze_ipi_latency.py <数据文件1> <数据文件2> ...
```

### 示例

```bash
# 分析单个数据文件
python analyze_ipi_latency.py 1001.txt

# 分析多个数据文件
python analyze_ipi_latency.py 1001.txt 1002.txt 1003.txt

# 指定输出目录
python analyze_ipi_latency.py -o AsyncSigal 1000_000_uni.txt
```

### 支持的数据格式

工具会自动识别以下格式的延迟数据：

- `time[1] = 1.536 us`
- `time[1] = 195885 ns`
- `latency: 1.536 μs`
- `delay: 1.536 us`
- `1.536 us`
- `1.536 μs`
- `1536 ns`

## 输出说明

执行命令后，工具会在指定的输出目录（默认为`output`）中生成以下文件：

- `percentile.png` - 百分位延迟分析图
- `heatmap.png` - 时间-延迟热力图
- `report_core_latency_distribution.png` - 核心延迟分布图
- `report_full_report.png` - 完整分析报告（多面板）

## 示例输出

### 百分位分析图
显示不同百分位的延迟值，标记了关键百分位（50%、90%、95%、99%、99.9%）

### 热力图
展示延迟在时间轴上的分布情况，帮助识别延迟峰值出现的时间点

### 完整报告
包含多个分析面板：
- 核心延迟分布直方图
- 累积分布图
- 百分位分析图
- 热力图
- 箱线图
- 关键统计数据表格

## 数据文件示例

数据文件应包含时间延迟测量值，例如：

```
time[1] = 1.536 us
time[2] = 1.648 us
time[3] = 1.472 us
...
```

或

```
latency: 1.536 μs
latency: 1.648 μs
latency: 1.472 μs
...
```

## 常见问题

1. **错误：No valid latency data found**
   - 检查数据文件是否包含有效的延迟数据
   - 确保时间单位正确（us、μs、ns）
   - 查看文件格式是否符合支持的格式

2. **图表不显示**
   - 工具默认只生成图表文件，不显示图表
   - 如果需要显示图表，可以取消注释 `plot_latency_distribution(latencies)` 行

## 项目结构

```
├── analyze_ipi_latency.py    # 主分析脚本
├── AsyncSigal/               # 示例输出目录
├── AsyncUintr/               # 示例输出目录
├── test_output/              # 示例输出目录
├── 1001.txt                  # 示例数据文件
├── 1002.txt                  # 示例数据文件
├── 1003.txt                  # 示例数据文件
└── README.md                 # 本文档
```

## 注意事项

- 工具会自动处理不同时间单位的转换（ns → us）
- 对于大型数据集，生成图表可能需要一些时间
- 建议使用Python 3.6+版本运行此工具