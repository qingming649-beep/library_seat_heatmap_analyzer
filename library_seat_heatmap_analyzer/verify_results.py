import os
import pandas as pd
import numpy as np
from config import DATA_DIR, OUTPUT_DIR, FLOORS, TIME_SLOTS


def print_header(title):
    print("\n" + "=" * 80)
    print(f"【{title}】")
    print("=" * 80)


def check_excel_sheets():
    print_header("检查1: Excel工作表数量和名称")
    
    excel_path = os.path.join(OUTPUT_DIR, '分析结果汇总表.xlsx')
    
    if not os.path.exists(excel_path):
        print(f"错误: Excel文件不存在: {excel_path}")
        return None
    
    xl = pd.ExcelFile(excel_path)
    sheet_names = xl.sheet_names
    
    print(f"Excel文件路径: {excel_path}")
    print(f"工作表数量: {len(sheet_names)}")
    print(f"工作表列表:")
    for i, name in enumerate(sheet_names, 1):
        print(f"  {i}. {name}")
    
    expected_sheets = [
        '汇总报告', '楼层统计', '时段统计', '热力图数据', 
        '违约率排行', '区域统计'
    ]
    
    print(f"\n预期工作表: {expected_sheets}")
    print(f"实际工作表: {sheet_names}")
    
    missing = set(expected_sheets) - set(sheet_names)
    extra = set(sheet_names) - set(expected_sheets)
    
    if missing:
        print(f"\n⚠️ 缺失的工作表: {missing}")
    if extra:
        print(f"\n⚠️ 额外的工作表: {extra}")
    if not missing and not extra:
        print(f"\n✓ 工作表数量和名称完全匹配")
    
    return sheet_names


def read_and_print_all_sheets():
    print_header("检查3: 读取并打印每个sheet的前5行")
    
    excel_path = os.path.join(OUTPUT_DIR, '分析结果汇总表.xlsx')
    xl = pd.ExcelFile(excel_path)
    
    for sheet_name in xl.sheet_names:
        print(f"\n--- 工作表: {sheet_name} ---")
        df = pd.read_excel(excel_path, sheet_name=sheet_name)
        print(f"形状: {df.shape[0]}行 × {df.shape[1]}列")
        print(f"列名: {list(df.columns)}")
        print("\n前5行数据:")
        print(df.head().to_string())
        print()


def verify_calculations():
    print_header("检查2: 验证指标计算公式")
    
    seats_df = pd.read_csv(os.path.join(DATA_DIR, 'seats.csv'), encoding='utf-8-sig')
    reservations_df = pd.read_csv(os.path.join(DATA_DIR, 'reservations.csv'), encoding='utf-8-sig')
    
    print("\n【基础数据校验】")
    print(f"总座位数: {len(seats_df)}")
    print(f"总预约记录数: {len(reservations_df)}")
    print(f"状态分布:")
    print(reservations_df['status'].value_counts().to_string())
    print(f"\n日期范围: {reservations_df['reservation_date'].min()} 至 {reservations_df['reservation_date'].max()}")
    print(f"天数: {reservations_df['reservation_date'].nunique()}")
    print(f"时段数: {reservations_df['time_slot'].nunique()}")
    
    valid_reservations = reservations_df[~reservations_df['status'].isin(['已取消'])]
    total_days = reservations_df['reservation_date'].nunique()
    total_time_slots = reservations_df['time_slot'].nunique()
    total_seats = len(seats_df)
    
    max_possible_total = total_seats * total_days * total_time_slots
    
    print(f"\n【关键统计量】")
    print(f"有效预约(排除已取消): {len(valid_reservations)}")
    print(f"理论最大预约次数(座位数×天数×时段数): {max_possible_total}")
    print(f"  = {total_seats}座位 × {total_days}天 × {total_time_slots}时段")
    
    overall_usage = len(valid_reservations) / max_possible_total * 100
    overall_no_show = (valid_reservations['status'] == '违约').sum() / len(valid_reservations) * 100
    
    print(f"\n【重新计算整体指标】")
    print(f"整体使用率 = 有效预约数 / 理论最大预约次数")
    print(f"  = {len(valid_reservations)} / {max_possible_total} = {overall_usage:.2f}%")
    print(f"整体违约率 = 违约数 / 有效预约数")
    print(f"  = {(valid_reservations['status'] == '违约').sum()} / {len(valid_reservations)} = {overall_no_show:.2f}%")
    
    print(f"\n【楼层级指标验证】")
    
    floor_stats = []
    for floor in sorted(reservations_df['floor'].unique()):
        floor_seats = len(seats_df[seats_df['floor'] == floor])
        floor_reservations = valid_reservations[valid_reservations['floor'] == floor]
        floor_total = len(floor_reservations)
        floor_no_show = (floor_reservations['status'] == '违约').sum()
        floor_completed = (floor_reservations['status'] == '已完成').sum()
        
        floor_max = floor_seats * total_days * total_time_slots
        floor_usage = floor_total / floor_max * 100
        floor_no_show_rate = floor_no_show / floor_total * 100 if floor_total > 0 else 0
        
        floor_stats.append({
            'floor': floor,
            'floor_seats': floor_seats,
            'valid_reservations': floor_total,
            'no_show': floor_no_show,
            'completed': floor_completed,
            'max_possible': floor_max,
            'usage_rate_pct': round(floor_usage, 2),
            'no_show_rate_pct': round(floor_no_show_rate, 2),
        })
        
        print(f"\n{floor}楼:")
        print(f"  座位数: {floor_seats}")
        print(f"  有效预约: {floor_total}")
        print(f"  违约数: {floor_no_show}")
        print(f"  已完成: {floor_completed}")
        print(f"  理论最大值: {floor_max} = {floor_seats} × {total_days} × {total_time_slots}")
        print(f"  使用率: {floor_total} / {floor_max} = {floor_usage:.2f}%")
        print(f"  违约率: {floor_no_show} / {floor_total} = {floor_no_show_rate:.2f}%")
    
    return pd.DataFrame(floor_stats), valid_reservations, total_days, total_time_slots


def check_heatmap_structure(valid_reservations, total_days, total_time_slots):
    print_header("检查4: 检查热力图数据结构")
    
    excel_path = os.path.join(OUTPUT_DIR, '分析结果汇总表.xlsx')
    heatmap_df = pd.read_excel(excel_path, sheet_name='热力图数据')
    
    print(f"热力图数据形状: {heatmap_df.shape}")
    print(f"列名: {list(heatmap_df.columns)}")
    
    print(f"\n楼层数: {heatmap_df['floor'].nunique()}")
    print(f"楼层列表: {sorted(heatmap_df['floor'].unique())}")
    print(f"时段数: {heatmap_df['time_slot'].nunique()}")
    print(f"时段列表: {sorted(heatmap_df['time_slot'].unique())}")
    
    expected_rows = heatmap_df['floor'].nunique() * heatmap_df['time_slot'].nunique()
    print(f"\n预期行数(楼层数×时段数): {expected_rows}")
    print(f"实际行数: {len(heatmap_df)}")
    
    if len(heatmap_df) == expected_rows:
        print("✓ 数据行数正确，是完整的楼层×时段矩阵")
    else:
        print("⚠️ 数据行数不匹配，可能存在缺失数据")
    
    print(f"\n验证使用率计算 (以1楼第一个时段为例):")
    
    sample_floor = heatmap_df['floor'].iloc[0]
    sample_time_slot = heatmap_df['time_slot'].iloc[0]
    
    from config import FLOORS
    
    seats_df = pd.read_csv(os.path.join(DATA_DIR, 'seats.csv'), encoding='utf-8-sig')
    floor_seats_count = len(seats_df[seats_df['floor'] == sample_floor])
    
    sample_reservations = valid_reservations[
        (valid_reservations['floor'] == sample_floor) & 
        (valid_reservations['time_slot'] == sample_time_slot)
    ]
    
    sample_row = heatmap_df[
        (heatmap_df['floor'] == sample_floor) & 
        (heatmap_df['time_slot'] == sample_time_slot)
    ].iloc[0]
    
    max_possible = floor_seats_count * total_days
    actual_count = len(sample_reservations)
    calculated_usage = actual_count / max_possible * 100
    
    print(f"\n抽样验证: {sample_floor}楼 - {sample_time_slot}")
    print(f"  该楼层座位数: {floor_seats_count}")
    print(f"  天数: {total_days}")
    print(f"  理论最大值: {max_possible} = {floor_seats_count} × {total_days}")
    print(f"  实际有效预约数: {actual_count}")
    print(f"  手工计算使用率: {calculated_usage:.4f}%")
    print(f"  表中记录使用率: {sample_row['usage_rate'] * 100:.4f}%")
    
    if abs(calculated_usage - sample_row['usage_rate'] * 100) < 0.01:
        print("✓ 计算结果一致")
    else:
        print("⚠️ 计算结果不一致")
    
    print(f"\n热力图数据前10行:")
    print(heatmap_df.head(10).to_string())


def verify_no_show_ranking(valid_reservations):
    print_header("验证违约率排行逻辑")
    
    excel_path = os.path.join(OUTPUT_DIR, '分析结果汇总表.xlsx')
    ranking_df = pd.read_excel(excel_path, sheet_name='违约率排行')
    
    print(f"排行表行数: {len(ranking_df)}")
    print(f"列名: {list(ranking_df.columns)}")
    
    print(f"\n验证排行计算逻辑 (抽样前3名):")
    print(f"筛选条件: 总预约数 >= 3")
    
    for idx, row in ranking_df.head(3).iterrows():
        user_id = row['user_id']
        user_reservations = valid_reservations[valid_reservations['user_id'] == user_id]
        
        total = len(user_reservations)
        no_show = (user_reservations['status'] == '违约').sum()
        completed = (user_reservations['status'] == '已完成').sum()
        no_show_rate = no_show / total * 100 if total > 0 else 0
        
        print(f"\n排名 {int(row['rank'])}: 用户 {user_id}")
        print(f"  表中记录 - 总预约:{int(row['total_reservations'])}, 违约:{int(row['no_show_reservations'])}, 已完成:{int(row['completed_reservations'])}, 违约率:{row['no_show_rate_pct']}%")
        print(f"  原始数据 - 总预约:{total}, 违约:{no_show}, 已完成:{completed}, 违约率:{no_show_rate:.2f}%")
        
        if (total == row['total_reservations'] and 
            no_show == row['no_show_reservations'] and
            abs(no_show_rate - row['no_show_rate_pct']) < 0.01):
            print("  ✓ 数据一致")
        else:
            print("  ⚠️ 数据不一致")


def main():
    print("=" * 80)
    print("图书馆座位使用分析系统 - 结果校验程序")
    print("=" * 80)
    
    sheet_names = check_excel_sheets()
    
    if sheet_names:
        floor_stats_df, valid_reservations, total_days, total_time_slots = verify_calculations()
        
        check_heatmap_structure(valid_reservations, total_days, total_time_slots)
        
        verify_no_show_ranking(valid_reservations)
        
        read_and_print_all_sheets()
    
    print("\n" + "=" * 80)
    print("校验完成")
    print("=" * 80)


if __name__ == '__main__':
    main()
