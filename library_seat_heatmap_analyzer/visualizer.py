import os
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import pandas as pd
import numpy as np
from config import OUTPUT_DIR, FLOORS, TIME_SLOTS


def ensure_output_dir():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)


def set_chinese_font():
    import platform
    system = platform.system()
    
    font_candidates = []
    if system == 'Windows':
        font_candidates = [
            'Microsoft YaHei',
            'SimHei',
            'SimSun',
            'KaiTi',
            'FangSong',
            'NSimSun',
            'STSong',
        ]
    elif system == 'Darwin':
        font_candidates = [
            'Arial Unicode MS',
            'PingFang SC',
            'STHeiti',
            'Hiragino Sans GB',
        ]
    else:
        font_candidates = [
            'Noto Sans CJK SC',
            'WenQuanYi Micro Hei',
            'WenQuanYi Zen Hei',
            'AR PL UMing CN',
        ]
    
    font_candidates.append('DejaVu Sans')
    
    from matplotlib import font_manager
    available_fonts = {f.name for f in font_manager.fontManager.ttflist}
    
    selected_font = None
    for font in font_candidates:
        if font in available_fonts:
            selected_font = font
            break
    
    if selected_font:
        plt.rcParams['font.sans-serif'] = [selected_font] + plt.rcParams['font.sans-serif']
    
    plt.rcParams['axes.unicode_minus'] = False
    plt.rcParams['figure.dpi'] = 120
    plt.rcParams['figure.figsize'] = (12, 8)
    
    return selected_font


def plot_floor_usage(floor_stats):
    set_chinese_font()
    ensure_output_dir()
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('图书馆各楼层使用情况分析', fontsize=16, fontweight='bold')
    
    ax1 = axes[0, 0]
    floors = floor_stats['floor'].astype(str)
    x = np.arange(len(floors))
    width = 0.35
    
    ax1.bar(x - width/2, floor_stats['usage_rate_pct'], width, label='使用率', color='#2E86AB')
    ax1.set_xlabel('楼层')
    ax1.set_ylabel('百分比 (%)')
    ax1.set_title('各楼层使用率')
    ax1.set_xticks(x)
    ax1.set_xticklabels(floors)
    ax1.legend()
    
    for i, v in enumerate(floor_stats['usage_rate_pct']):
        ax1.text(i - width/2, v + 1, f'{v}%', ha='center', fontsize=9)
    
    ax2 = axes[0, 1]
    ax2.bar(x - width/2, floor_stats['no_show_rate_pct'], width, label='违约率', color='#F24236')
    ax2.set_xlabel('楼层')
    ax2.set_ylabel('百分比 (%)')
    ax2.set_title('各楼层违约率')
    ax2.set_xticks(x)
    ax2.set_xticklabels(floors)
    ax2.legend()
    
    for i, v in enumerate(floor_stats['no_show_rate_pct']):
        ax2.text(i - width/2, v + 0.5, f'{v}%', ha='center', fontsize=9)
    
    ax3 = axes[1, 0]
    colors = plt.cm.Set3(np.linspace(0, 1, len(floors)))
    wedges, texts, autotexts = ax3.pie(
        floor_stats['total_reservations'],
        labels=floors,
        colors=colors,
        autopct='%1.1f%%',
        startangle=90
    )
    ax3.set_title('各楼层预约量占比')
    
    ax4 = axes[1, 1]
    ax4.axis('off')
    
    summary_text = "楼层使用概况\n"
    summary_text += "=" * 30 + "\n"
    for _, row in floor_stats.iterrows():
        summary_text += f"\n{int(row['floor'])}楼:\n"
        summary_text += f"  总座位数: {int(row['total_seats'])}\n"
        summary_text += f"  使用率: {row['usage_rate_pct']}%\n"
        summary_text += f"  违约率: {row['no_show_rate_pct']}%\n"
        summary_text += f"  预约数: {int(row['total_reservations'])}\n"
        summary_text += f"  使用人数: {int(row['unique_users'])}\n"
    
    ax4.text(0.05, 0.95, summary_text, fontsize=10, va='top', family='monospace')
    
    plt.tight_layout()
    output_path = os.path.join(OUTPUT_DIR, '楼层使用率分析.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"图表已保存: {output_path}")


def plot_time_slot_usage(time_slot_stats):
    set_chinese_font()
    ensure_output_dir()
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle('各时段座位使用情况', fontsize=16, fontweight='bold')
    
    time_slots = time_slot_stats['time_slot'].tolist()
    x_pos = np.arange(len(time_slots))
    
    ax1 = axes[0]
    bars1 = ax1.bar(x_pos, time_slot_stats['usage_rate_pct'], color='#4ECDC4', alpha=0.8)
    ax1.set_xlabel('时段')
    ax1.set_ylabel('使用率 (%)')
    ax1.set_title('各时段座位使用率')
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(time_slots, rotation=45, ha='right')
    
    for bar in bars1:
        height = bar.get_height()
        ax1.text(
            bar.get_x() + bar.get_width()/2.,
            height + 0.5,
            f'{height}%',
            ha='center', va='bottom', fontsize=9
        )
    
    ax2 = axes[1]
    bars2 = ax2.bar(x_pos, time_slot_stats['no_show_rate_pct'], color='#FF6B6B', alpha=0.8)
    ax2.set_xlabel('时段')
    ax2.set_ylabel('违约率 (%)')
    ax2.set_title('各时段违约率')
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(time_slots, rotation=45, ha='right')
    
    for bar in bars2:
        height = bar.get_height()
        ax2.text(
            bar.get_x() + bar.get_width()/2.,
            height + 0.3,
            f'{height}%',
            ha='center', va='bottom', fontsize=9
        )
    
    plt.tight_layout()
    output_path = os.path.join(OUTPUT_DIR, '时段使用率分析.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"图表已保存: {output_path}")


def plot_heatmap(heatmap_data):
    set_chinese_font()
    ensure_output_dir()
    
    all_time_slots = sorted(heatmap_data['time_slot'].unique())
    all_floors = sorted(heatmap_data['floor'].unique())
    
    heatmap_matrix = pd.DataFrame(index=all_floors, columns=all_time_slots)
    
    for _, row in heatmap_data.iterrows():
        heatmap_matrix.loc[row['floor'], row['time_slot']] = row['usage_rate'] * 100
    
    heatmap_matrix = heatmap_matrix.astype(float)
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    sns.heatmap(
        heatmap_matrix,
        annot=True,
        fmt='.1f',
        cmap='YlOrRd',
        ax=ax,
        cbar_kws={'label': '使用率 (%)'},
        linewidths=0.5,
        vmin=0,
        vmax=100
    )
    
    ax.set_title('座位使用率热力图 (楼层 vs 时段)', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlabel('时段', fontsize=12)
    ax.set_ylabel('楼层', fontsize=12)
    ax.set_yticklabels([f'{int(f)}楼' for f in all_floors], rotation=0)
    
    plt.tight_layout()
    output_path = os.path.join(OUTPUT_DIR, '座位使用率热力图.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"图表已保存: {output_path}")


def plot_no_show_ranking(no_show_ranking):
    set_chinese_font()
    ensure_output_dir()
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 7))
    
    ax1 = axes[0]
    ranks = no_show_ranking['rank'].tolist()
    no_show_rates = no_show_ranking['no_show_rate_pct'].tolist()
    user_labels = [f'#{r}' for r in ranks]
    
    colors = plt.cm.Reds(np.linspace(0.4, 0.9, len(ranks)))
    bars = ax1.barh(range(len(ranks)), no_show_rates, color=colors)
    ax1.set_yticks(range(len(ranks)))
    ax1.set_yticklabels(user_labels)
    ax1.invert_yaxis()
    ax1.set_xlabel('违约率 (%)')
    ax1.set_title('违约率排行榜 TOP 20', fontsize=14, fontweight='bold')
    
    for i, bar in enumerate(bars):
        width = bar.get_width()
        ax1.text(
            width + 0.3,
            bar.get_y() + bar.get_height()/2,
            f'{no_show_rates[i]}%',
            va='center', fontsize=9
        )
    
    ax2 = axes[1]
    ax2.axis('off')
    
    detail_text = "违约率排行榜详情\n"
    detail_text += "=" * 50 + "\n"
    detail_text += f"{'排名':<6}{'用户ID':<18}{'违约率':<10}{'违约次数':<10}{'总预约':<10}\n"
    detail_text += "-" * 50 + "\n"
    
    for _, row in no_show_ranking.iterrows():
        detail_text += (
            f"{int(row['rank']):<6}"
            f"{row['user_id']:<18}"
            f"{row['no_show_rate_pct']}%{'':<6}"
            f"{int(row['no_show_reservations']):<10}"
            f"{int(row['total_reservations']):<10}\n"
        )
    
    ax2.text(0.02, 0.98, detail_text, fontsize=9, va='top', family='monospace')
    
    plt.tight_layout()
    output_path = os.path.join(OUTPUT_DIR, '违约率排行榜.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"图表已保存: {output_path}")


def plot_area_usage(area_stats):
    set_chinese_font()
    ensure_output_dir()
    
    floors = sorted(area_stats['floor'].unique())
    areas = sorted(area_stats['area'].unique())
    
    fig, axes = plt.subplots(len(floors), 1, figsize=(14, 4 * len(floors)))
    if len(floors) == 1:
        axes = [axes]
    
    fig.suptitle('各楼层区域使用率分布', fontsize=16, fontweight='bold')
    
    colors = plt.cm.tab10(np.linspace(0, 1, len(areas)))
    
    for idx, floor in enumerate(floors):
        ax = axes[idx]
        floor_data = area_stats[area_stats['floor'] == floor].sort_values('area')
        
        x_pos = np.arange(len(floor_data))
        bars = ax.bar(x_pos, floor_data['usage_rate_pct'], color=colors)
        
        ax.set_xlabel('区域')
        ax.set_ylabel('使用率 (%)')
        ax.set_title(f'{int(floor)}楼 各区域使用率')
        ax.set_xticks(x_pos)
        ax.set_xticklabels(floor_data['area'].tolist())
        
        for i, bar in enumerate(bars):
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width()/2.,
                height + 1,
                f'{height}%',
                ha='center', va='bottom', fontsize=9
            )
    
    plt.tight_layout()
    output_path = os.path.join(OUTPUT_DIR, '区域使用率分析.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"图表已保存: {output_path}")


def generate_all_charts(analysis_results):
    print("\n正在生成可视化图表...")
    
    print("1. 生成楼层使用率图表...")
    plot_floor_usage(analysis_results['floor_stats'])
    
    print("2. 生成时段使用率图表...")
    plot_time_slot_usage(analysis_results['time_slot_stats'])
    
    print("3. 生成热力图...")
    plot_heatmap(analysis_results['heatmap_data'])
    
    print("4. 生成违约率排行图表...")
    plot_no_show_ranking(analysis_results['no_show_ranking'])
    
    print("5. 生成区域使用率图表...")
    plot_area_usage(analysis_results['area_stats'])
    
    print("\n所有图表生成完成！")


if __name__ == '__main__':
    pass
