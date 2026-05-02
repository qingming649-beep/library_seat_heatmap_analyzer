import os
import sys
from config import DATA_DIR, OUTPUT_DIR


def print_banner():
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                                                                ║
║          图书馆座位使用分析系统 v1.0                          ║
║          Library Seat Usage Analysis System                   ║
║                                                                ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)


def ensure_directories():
    for dir_path in [DATA_DIR, OUTPUT_DIR]:
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
            print(f"已创建目录: {dir_path}")


def check_dependencies():
    required_packages = [
        'pandas',
        'numpy',
        'matplotlib',
        'seaborn',
        'openpyxl',
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("错误: 缺少必要的依赖包")
        print("请运行以下命令安装依赖:")
        print(f"  pip install {' '.join(missing_packages)}")
        print("\n或者使用 requirements.txt:")
        print("  pip install -r requirements.txt")
        return False
    
    return True


def main():
    print_banner()
    
    if not check_dependencies():
        sys.exit(1)
    
    ensure_directories()
    
    print("\n" + "=" * 60)
    print("步骤 1: 生成模拟数据")
    print("=" * 60)
    
    from data_generator import main as generate_data
    seats_df, reservations_df = generate_data()
    
    print("\n" + "=" * 60)
    print("步骤 2: 数据分析")
    print("=" * 60)
    
    from analyzer import main_analysis
    analysis_results = main_analysis(seats_df, reservations_df)
    
    print("\n" + "=" * 60)
    print("步骤 3: 可视化图表生成")
    print("=" * 60)
    
    from visualizer import generate_all_charts
    generate_all_charts(analysis_results)
    
    print("\n" + "=" * 60)
    print("分析完成！结果汇总")
    print("=" * 60)
    
    summary = analysis_results['summary_report']
    print("\n【汇总统计】")
    for col in summary.columns:
        print(f"  {col}: {summary[col].iloc[0]}")
    
    print("\n【输出文件】")
    print(f"  数据目录: {DATA_DIR}")
    print(f"  输出目录: {OUTPUT_DIR}")
    
    print("\n【生成的图表】")
    for filename in os.listdir(OUTPUT_DIR):
        if filename.endswith('.png'):
            print(f"  - {filename}")
    
    print("\n【生成的汇总表】")
    for filename in os.listdir(OUTPUT_DIR):
        if filename.endswith('.xlsx'):
            print(f"  - {filename}")
    
    print("\n" + "=" * 60)
    print("程序执行完成！")
    print("=" * 60)


if __name__ == '__main__':
    main()
