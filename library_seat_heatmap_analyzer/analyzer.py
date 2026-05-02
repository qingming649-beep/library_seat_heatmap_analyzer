import os
import pandas as pd
import numpy as np
from datetime import datetime
from config import OUTPUT_DIR, TIME_SLOTS, FLOORS


def ensure_output_dir():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)


def load_data(seats_path, reservations_path):
    seats_df = pd.read_csv(seats_path, encoding='utf-8-sig')
    reservations_df = pd.read_csv(reservations_path, encoding='utf-8-sig')
    return seats_df, reservations_df


def calculate_floor_usage(reservations_df, seats_df):
    total_seats_per_floor = seats_df.groupby('floor').size().reset_index(name='total_seats')
    
    valid_reservations = reservations_df[
        ~reservations_df['status'].isin(['已取消'])
    ].copy()
    
    floor_stats = valid_reservations.groupby('floor').agg(
        total_reservations=('reservation_id', 'count'),
        completed_reservations=('status', lambda x: (x == '已完成').sum()),
        no_show_reservations=('status', lambda x: (x == '违约').sum()),
        unique_users=('user_id', 'nunique')
    ).reset_index()
    
    floor_stats = floor_stats.merge(total_seats_per_floor, on='floor')
    
    total_time_slots = reservations_df['time_slot'].nunique() * reservations_df['reservation_date'].nunique()
    max_possible_reservations = floor_stats['total_seats'] * total_time_slots
    
    floor_stats['usage_rate'] = floor_stats['total_reservations'] / max_possible_reservations
    floor_stats['no_show_rate'] = floor_stats['no_show_reservations'] / floor_stats['total_reservations']
    floor_stats['completion_rate'] = floor_stats['completed_reservations'] / floor_stats['total_reservations']
    
    floor_stats['usage_rate_pct'] = (floor_stats['usage_rate'] * 100).round(2)
    floor_stats['no_show_rate_pct'] = (floor_stats['no_show_rate'] * 100).round(2)
    floor_stats['completion_rate_pct'] = (floor_stats['completion_rate'] * 100).round(2)
    
    return floor_stats


def calculate_time_slot_usage(reservations_df, seats_df):
    valid_reservations = reservations_df[
        ~reservations_df['status'].isin(['已取消'])
    ]
    
    time_slot_stats = valid_reservations.groupby('time_slot').agg(
        total_reservations=('reservation_id', 'count'),
        no_show_reservations=('status', lambda x: (x == '违约').sum()),
    ).reset_index()
    
    total_days = reservations_df['reservation_date'].nunique()
    total_seats = len(seats_df)
    max_per_slot = total_seats * total_days
    
    time_slot_stats['usage_rate'] = time_slot_stats['total_reservations'] / max_per_slot
    time_slot_stats['no_show_rate'] = time_slot_stats['no_show_reservations'] / time_slot_stats['total_reservations']
    time_slot_stats['usage_rate_pct'] = (time_slot_stats['usage_rate'] * 100).round(2)
    time_slot_stats['no_show_rate_pct'] = (time_slot_stats['no_show_rate'] * 100).round(2)
    
    return time_slot_stats


def calculate_heatmap_data(reservations_df, seats_df):
    valid_reservations = reservations_df[
        ~reservations_df['status'].isin(['已取消'])
    ]
    
    heatmap_data = valid_reservations.groupby(['floor', 'time_slot']).agg(
        total_reservations=('reservation_id', 'count'),
        no_show_reservations=('status', lambda x: (x == '违约').sum()),
    ).reset_index()
    
    floor_seats = seats_df.groupby('floor').size().to_dict()
    total_days = reservations_df['reservation_date'].nunique()
    
    heatmap_data['max_possible'] = heatmap_data['floor'].map(floor_seats) * total_days
    heatmap_data['usage_rate'] = heatmap_data['total_reservations'] / heatmap_data['max_possible']
    heatmap_data['no_show_rate'] = heatmap_data['no_show_reservations'] / heatmap_data['total_reservations']
    
    return heatmap_data


def calculate_no_show_ranking(reservations_df, top_n=20):
    valid_reservations = reservations_df[
        ~reservations_df['status'].isin(['已取消'])
    ]
    
    user_stats = valid_reservations.groupby('user_id').agg(
        total_reservations=('reservation_id', 'count'),
        no_show_reservations=('status', lambda x: (x == '违约').sum()),
        completed_reservations=('status', lambda x: (x == '已完成').sum()),
    ).reset_index()
    
    user_stats = user_stats[user_stats['total_reservations'] >= 3]
    
    user_stats['no_show_rate'] = user_stats['no_show_reservations'] / user_stats['total_reservations']
    user_stats['no_show_rate_pct'] = (user_stats['no_show_rate'] * 100).round(2)
    
    ranking = user_stats.sort_values(
        by=['no_show_rate', 'no_show_reservations'],
        ascending=[False, False]
    ).head(top_n)
    
    ranking = ranking.reset_index(drop=True)
    ranking['rank'] = ranking.index + 1
    
    return ranking


def calculate_area_usage(reservations_df, seats_df):
    valid_reservations = reservations_df[
        ~reservations_df['status'].isin(['已取消'])
    ]
    
    area_stats = valid_reservations.groupby(['floor', 'area']).agg(
        total_reservations=('reservation_id', 'count'),
        no_show_reservations=('status', lambda x: (x == '违约').sum()),
    ).reset_index()
    
    area_seats = seats_df.groupby(['floor', 'area']).size().reset_index(name='area_seats')
    area_stats = area_stats.merge(area_seats, on=['floor', 'area'])
    
    total_days = reservations_df['reservation_date'].nunique()
    total_slots = reservations_df['time_slot'].nunique()
    
    area_stats['max_possible'] = area_stats['area_seats'] * total_days * total_slots
    area_stats['usage_rate'] = area_stats['total_reservations'] / area_stats['max_possible']
    area_stats['no_show_rate'] = area_stats['no_show_reservations'] / area_stats['total_reservations']
    area_stats['usage_rate_pct'] = (area_stats['usage_rate'] * 100).round(2)
    area_stats['no_show_rate_pct'] = (area_stats['no_show_rate'] * 100).round(2)
    
    return area_stats


def generate_summary_report(reservations_df, seats_df, floor_stats, time_slot_stats, no_show_ranking):
    summary = {
        '统计周期': [f"{reservations_df['reservation_date'].min()} 至 {reservations_df['reservation_date'].max()}"],
        '总座位数': [len(seats_df)],
        '总预约数': [len(reservations_df)],
        '已完成预约': [(reservations_df['status'] == '已完成').sum()],
        '违约数': [(reservations_df['status'] == '违约').sum()],
        '已取消': [(reservations_df['status'] == '已取消').sum()],
        '整体使用率': [f"{(floor_stats['usage_rate'].mean() * 100).round(2)}%"],
        '整体违约率': [f"{(floor_stats['no_show_rate'].mean() * 100).round(2)}%"],
        '使用人数': [reservations_df['user_id'].nunique()],
    }
    
    summary_df = pd.DataFrame(summary)
    return summary_df


def export_to_excel(all_data, output_path):
    ensure_output_dir()
    
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        for sheet_name, df in all_data.items():
            df.to_excel(writer, sheet_name=sheet_name, index=False)
    
    print(f"数据已导出到: {output_path}")


def main_analysis(seats_df, reservations_df):
    print("正在进行数据分析...")
    
    print("1. 计算楼层使用率...")
    floor_stats = calculate_floor_usage(reservations_df, seats_df)
    
    print("2. 计算时段使用率...")
    time_slot_stats = calculate_time_slot_usage(reservations_df, seats_df)
    
    print("3. 生成热力图数据...")
    heatmap_data = calculate_heatmap_data(reservations_df, seats_df)
    
    print("4. 计算违约率排行...")
    no_show_ranking = calculate_no_show_ranking(reservations_df)
    
    print("5. 计算区域使用率...")
    area_stats = calculate_area_usage(reservations_df, seats_df)
    
    print("6. 生成汇总报告...")
    summary_report = generate_summary_report(
        reservations_df, seats_df, floor_stats, time_slot_stats, no_show_ranking
    )
    
    all_data = {
        '汇总报告': summary_report,
        '楼层统计': floor_stats,
        '时段统计': time_slot_stats,
        '热力图数据': heatmap_data,
        '违约率排行': no_show_ranking,
        '区域统计': area_stats,
    }
    
    excel_path = os.path.join(OUTPUT_DIR, '分析结果汇总表.xlsx')
    export_to_excel(all_data, excel_path)
    
    return {
        'floor_stats': floor_stats,
        'time_slot_stats': time_slot_stats,
        'heatmap_data': heatmap_data,
        'no_show_ranking': no_show_ranking,
        'area_stats': area_stats,
        'summary_report': summary_report,
    }


if __name__ == '__main__':
    from data_generator import main as generate_data
    seats_df, reservations_df = generate_data()
    results = main_analysis(seats_df, reservations_df)
