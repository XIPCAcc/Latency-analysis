import re
import matplotlib.pyplot as plt
import numpy as np
from collections import defaultdict
import argparse
import pandas as pd
import seaborn as sns
from matplotlib.gridspec import GridSpec
import os

def generate_percentile_plot(latencies, output_path):
    """生成百分位延迟分析图"""
    percentiles = np.arange(0, 100.1, 0.1)
    values = np.percentile(latencies, percentiles)
    
    plt.figure(figsize=(12, 6))
    plt.plot(percentiles, values, linewidth=2, color='darkorange')
    
    # 标记关键百分位
    for p in [50, 90, 95, 99, 99.9]:
        value = np.percentile(latencies, p)
        plt.scatter(p, value, color='red', zorder=5)
        plt.text(p+1, value*0.95, f'P{p}: {value:.3f}μs', 
                ha='left', va='top', fontsize=10,
                bbox=dict(facecolor='white', alpha=0.8))
    
    plt.title('IPI Latency Percentile Analysis')
    plt.xlabel('Percentile (%)')
    plt.ylabel('Latency (μs)')
    plt.grid(True, alpha=0.3)
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()

def generate_heatmap(latencies, output_path):
    """生成时间-延迟热力图"""
    # 将数据分箱（时间窗口 vs 延迟区间）
    time_bins = np.arange(0, len(latencies)+1, len(latencies)//20)
    latency_bins = np.linspace(0, np.percentile(latencies, 99.9), 20)
    
    heatmap_data = []
    for i in range(len(time_bins)-1):
        window = latencies[time_bins[i]:time_bins[i+1]]
        hist, _ = np.histogram(window, bins=latency_bins)
        heatmap_data.append(hist)
    
    plt.figure(figsize=(12, 6))
    sns.heatmap(heatmap_data, cmap='YlOrRd',
               xticklabels=[f"{x:.1f}" for x in latency_bins],
               yticklabels=[f"{i*5}%" for i in range(20)])
    plt.title('Time-Heatmap of IPI Latency')
    plt.xlabel('Latency Bins (μs)')
    plt.ylabel('Time Window (% of total)')
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()

def generate_core_latency_distribution(latencies, output_path):
    """生成单独的 Core Latency Distribution 图表"""
    plt.figure(figsize=(12, 6))
    
    # 主直方图
    min_lat, max_lat = min(latencies), max(latencies)
    bin_size = max(0.256, (max_lat-min_lat)/50)  # 动态bin大小
    bins = np.arange(min_lat, max_lat + bin_size, bin_size)
    
    n, bins, patches = plt.hist(latencies, bins=bins, color='skyblue', edgecolor='black')
    plt.title('Core Latency Distribution')
    plt.xlabel('Latency (μs)')
    plt.ylabel('Count')
    plt.yscale('log')
    plt.grid(True, alpha=0.3)
    
    # 标记峰值
    for i in range(len(n)):
        if n[i] == max(n):
            plt.text(bins[i]+bin_size/2, n[i], f'{int(n[i])}', 
                    ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()


def generate_enhanced_plots(stats, latencies, output_prefix):
    """生成全套增强版图表"""
    # 创建多面板报告
    plt.figure(figsize=(15, 18))
    gs = GridSpec(3, 2, figure=plt.gcf())
    
    # 面板1: 主直方图
    ax1 = plt.subplot(gs[0, 0])
    ax1.hist(latencies, bins=50, color='skyblue', edgecolor='black')
    ax1.set_title('Core Latency Distribution')
    ax1.set_yscale('log')
    
    # 面板2: CDF图
    ax2 = plt.subplot(gs[0, 1])
    sorted_lat = np.sort(latencies)
    yvals = np.arange(len(sorted_lat))/float(len(sorted_lat)-1)
    ax2.plot(sorted_lat, yvals*100, linewidth=2, color='purple')
    ax2.set_title('Cumulative Distribution')
    
    # 面板3: 百分位图
    ax3 = plt.subplot(gs[1, 0])
    percentiles = np.arange(0, 100.1, 0.1)
    values = np.percentile(latencies, percentiles)
    ax3.plot(percentiles, values, color='darkorange')
    ax3.set_title('Percentile Analysis')
    
    # 面板4: 热力图
    ax4 = plt.subplot(gs[1, 1])
    time_bins = np.arange(0, len(latencies)+1, len(latencies)//20)
    latency_bins = np.linspace(0, np.percentile(latencies, 99.9), 20)
    heatmap_data = []
    for i in range(len(time_bins)-1):
        window = latencies[time_bins[i]:time_bins[i+1]]
        hist, _ = np.histogram(window, bins=latency_bins)
        heatmap_data.append(hist)
    sns.heatmap(heatmap_data, cmap='YlOrRd', ax=ax4)
    ax4.set_title('Time-Heatmap')
    
    # 面板5: 箱线图
    ax5 = plt.subplot(gs[2, 0])
    sns.boxplot(x=latencies, ax=ax5, color='lightgreen')
    ax5.set_title('Boxplot (5th-95th Percentile)')
    
    # 面板6: 统计表格
    ax6 = plt.subplot(gs[2, 1])
    ax6.axis('off')
    table_data = [
        ["Avg", f"{stats['Average duration']['value']:.3f} μs"],
        ["P99", f"{np.percentile(latencies, 99):.3f} μs"],
        ["Max", f"{stats['Maximum duration']['value']:.3f} μs"],
        ["Rate", f"{stats['Message rate']['value']:,.0f} msg/s"]
    ]
    ax6.table(cellText=table_data, loc='center', cellLoc='center')
    
    plt.tight_layout()
    plt.savefig(f'{output_prefix}_full_report.png', dpi=300)
    plt.close()
    
    # 生成单独的 Core Latency Distribution 图表
    generate_core_latency_distribution(latencies, f'{output_prefix}_core_latency_distribution.png')

def read_txt_files(file_paths):
    """读取文件并打印基本信息"""
    contents = []
    for file_path in file_paths:
        try:
            with open(file_path, 'r') as f:
                content = f.read()
                print(f"\n=== File: {file_path} ===")
                print(f"Size: {len(content)} bytes")
                print("First 200 characters:")
                print(content[:200] + ("..." if len(content)>200 else ""))
                contents.append(content)
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
    return contents

def extract_latencies(file_content):
    """增强版数据提取"""
    latencies = []
    
    lines = file_content.split('\n')
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        match = re.search(r'time\[\d+\]\s*=\s*([\d.]+)\s*(us|μs|ns)', line)
        if not match:
            match = re.search(r'latency:\s*([\d.]+)\s*(us|μs|ns)', line)
        if not match:
            match = re.search(r'delay:\s*([\d.]+)\s*(us|μs|ns)', line)
        
        if match:
            value_str, unit = match.groups()
            factor = 1 if unit in ['us', 'μs'] else 0.001
            latencies.append(float(value_str) * factor)
    
    print(f"\nExtracted {len(latencies)} data points")
    if latencies:
        print("Sample data points:", latencies[:5])
    
    return latencies

def analyze_latencies(file_contents):
    """分析数据并打印统计信息"""
    all_latencies = []
    
    for i, content in enumerate(file_contents):
        latencies = extract_latencies(content)
        print(f"\nFile {i+1}: Found {len(latencies)} latency measurements")
        all_latencies.extend(latencies)
    
    return all_latencies

def plot_latency_distribution(latencies):
    """增强版绘图函数"""
    plt.figure(figsize=(14, 6))
    
    # 直方图
    plt.subplot(1, 2, 1)
    min_lat, max_lat = min(latencies), max(latencies)
    bin_size = max(0.256, (max_lat-min_lat)/20)  # 动态bin大小
    bins = np.arange(min_lat, max_lat + bin_size, bin_size)
    
    n, bins, patches = plt.hist(latencies, bins=bins, edgecolor='black', alpha=0.7)
    plt.title('User IPI Latency Distribution')
    plt.xlabel('Latency (μs)')
    plt.ylabel('Count')
    plt.grid(True, linestyle='--', alpha=0.6)
    
    # 标记峰值
    for i in range(len(n)):
        if n[i] == max(n):
            plt.text(bins[i]+bin_size/2, n[i], f'{n[i]}', 
                    ha='center', va='bottom')
    
    # 箱线图
    plt.subplot(1, 2, 2)
    box = plt.boxplot(latencies, vert=True, patch_artist=True,
                    boxprops=dict(facecolor='lightblue'))
    
    plt.title('User IPI Latency Boxplot')
    plt.ylabel('Latency (μs)')
    plt.xticks([1], ['User IPI'])
    plt.grid(True, linestyle='--', alpha=0.6)
    
    # 添加数值标签
    for line in ['medians', 'boxes', 'whiskers', 'caps']:
        for element in box[line]:
            if line == 'medians':
                x, y = element.get_xdata(), element.get_ydata()
                plt.text(x.mean(), y[0], f'{y[0]:.3f}', 
                        ha='center', va='bottom', color='red')
    
    plt.tight_layout()
    plt.savefig('ipi_latency_distribution.png', dpi=300)
    plt.show()
    
    # 详细统计信息
    print("\n=== Detailed Statistics ===")
    stats = {
        'Total samples': len(latencies),
        'Average (mean)': np.mean(latencies),
        'Median': np.median(latencies),
        'Minimum': np.min(latencies),
        'Maximum': np.max(latencies),
        'Standard deviation': np.std(latencies),
        '25th percentile': np.percentile(latencies, 25),
        '75th percentile': np.percentile(latencies, 75),
        '95th percentile': np.percentile(latencies, 95),
    }
    
    for k, v in stats.items():
        print(f"{k}: {v:.3f} μs")

def main():
    print("=== User IPI Latency Analyzer ===")
    parser = argparse.ArgumentParser(description='Analyze User IPI latency data from txt files')
    parser.add_argument('file_paths', metavar='FILE', type=str, nargs='+',
                       help='txt file(s) containing latency data')
    parser.add_argument('-o', '--output', default='output', help='Output directory path')
    args = parser.parse_args()
    
    # 创建输出目录
    output_dir = args.output
    os.makedirs(output_dir, exist_ok=True)
    print(f"\nCreating output directory: {output_dir}")

    print(f"\nAnalyzing {len(args.file_paths)} file(s)...")
    file_contents = read_txt_files(args.file_paths)
    latencies = analyze_latencies(file_contents)
    
    if not latencies:
        print("\nERROR: No valid latency data found. Please check:")
        print("1. File contains timing data in expected format")
        print("2. Time unit is supported (us, μs, ns)")
        print("3. Example valid line: 'time[1] = 1.536 us'")
        return
    
    print("\n=== Analysis Results ===")
    # plot_latency_distribution(latencies)
    
    # 创建默认stats
    stats = {
        'Average duration': {'value': np.mean(latencies), 'unit': 'μs'},
        'Maximum duration': {'value': np.max(latencies), 'unit': 'μs'},
        'Message rate': {'value': len(latencies)/10, 'unit': 'msg/s'}  # 假设10秒测试
    }

    # 生成图片到指定目录
    generate_percentile_plot(latencies, os.path.join(output_dir, 'percentile.png'))
    generate_heatmap(latencies, os.path.join(output_dir, 'heatmap.png'))
    generate_enhanced_plots(stats, latencies, os.path.join(output_dir, 'report'))

if __name__ == "__main__":
    main()
