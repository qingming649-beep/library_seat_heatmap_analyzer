import os
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from config import (
    DATA_DIR, FLOORS, SEATS_PER_FLOOR, TIME_SLOTS,
    START_DATE, END_DATE, NUM_DAYS, USAGE_PATTERNS, DEFAULT_NO_SHOW_RATE
)


def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)


def generate_seats_data():
    seats = []
    seat_id = 1
    
    for floor in FLOORS:
        areas = ['A区', 'B区', 'C区', 'D区', 'E区']
        seats_per_area = SEATS_PER_FLOOR // len(areas)
        
        for area_idx, area in enumerate(areas):
            for seat_num in range(1, seats_per_area + 1):
                full_seat_num = f"{area}{seat_num:02d}"
                seat = {
                    'seat_id': seat_id,
                    'floor': floor,
                    'area': area,
                    'seat_number': full_seat_num,
                    'has_power': random.random() < 0.75,
                    'near_window': random.random() < 0.30,
                    'is_active': True,
                    'seat_type': random.choices(
                        ['单人座', '双人座', '研讨座'],
                        weights=[0.7, 0.2, 0.1]
                    )[0]
                }
                seats.append(seat)
                seat_id += 1
    
    return pd.DataFrame(seats)


def generate_user_ids(num_users=5000):
    user_ids = []
    prefixes = ['2022', '2023', '2024', '2025']
    departments = ['CS', 'EE', 'ME', 'CE', 'MA', 'PH', 'CH', 'BI', 'EC', 'BA']
    
    for _ in range(num_users):
        prefix = random.choice(prefixes)
        dept = random.choice(departments)
        suffix = f"{random.randint(1, 9999):04d}"
        user_id = f"{prefix}{dept}{suffix}"
        user_ids.append(user_id)
    
    return user_ids


def get_time_slot_category(time_slot_idx, is_weekend):
    if is_weekend:
        patterns = USAGE_PATTERNS['weekend']
    else:
        patterns = USAGE_PATTERNS['weekday']
    
    if time_slot_idx <= 1:
        return 'morning_peak', patterns['morning_peak']
    elif time_slot_idx == 2:
        return 'noon', patterns['noon']
    elif time_slot_idx <= 4:
        return 'afternoon', patterns['afternoon']
    else:
        return 'evening', patterns['evening']


def generate_reservations_data(seats_df, user_ids):
    reservations = []
    reservation_id = 1
    
    active_seats = seats_df[seats_df['is_active']]
    seat_ids = active_seats['seat_id'].tolist()
    
    for day_offset in range(NUM_DAYS):
        current_date = START_DATE + timedelta(days=day_offset)
        is_weekend = current_date.weekday() >= 5
        
        for time_slot_idx, (start_time, end_time) in enumerate(TIME_SLOTS):
            category, (min_rate, max_rate) = get_time_slot_category(time_slot_idx, is_weekend)
            usage_rate = random.uniform(min_rate, max_rate)
            
            num_reservations = int(len(seat_ids) * usage_rate)
            selected_seats = random.sample(seat_ids, num_reservations)
            
            for seat_id in selected_seats:
                seat_info = active_seats[active_seats['seat_id'] == seat_id].iloc[0]
                
                is_no_show = random.random() < DEFAULT_NO_SHOW_RATE
                is_cancelled = random.random() < 0.05 and not is_no_show
                
                if is_cancelled:
                    status = '已取消'
                    check_in_time = None
                    check_out_time = None
                elif is_no_show:
                    status = '违约'
                    check_in_time = None
                    check_out_time = None
                else:
                    status = '已完成'
                    check_in_offset = random.randint(-10, 30)
                    check_in_dt = datetime.strptime(
                        f"{current_date.strftime('%Y-%m-%d')} {start_time}",
                        '%Y-%m-%d %H:%M'
                    ) + timedelta(minutes=check_in_offset)
                    check_in_time = check_in_dt.strftime('%Y-%m-%d %H:%M')
                    
                    check_out_offset = random.randint(-30, 10)
                    check_out_dt = datetime.strptime(
                        f"{current_date.strftime('%Y-%m-%d')} {end_time}",
                        '%Y-%m-%d %H:%M'
                    ) + timedelta(minutes=check_out_offset)
                    check_out_time = check_out_dt.strftime('%Y-%m-%d %H:%M')
                
                reservation = {
                    'reservation_id': reservation_id,
                    'user_id': random.choice(user_ids),
                    'seat_id': seat_id,
                    'floor': seat_info['floor'],
                    'area': seat_info['area'],
                    'seat_number': seat_info['seat_number'],
                    'reservation_date': current_date.strftime('%Y-%m-%d'),
                    'time_slot': f"{start_time}-{end_time}",
                    'start_time': f"{current_date.strftime('%Y-%m-%d')} {start_time}",
                    'end_time': f"{current_date.strftime('%Y-%m-%d')} {end_time}",
                    'status': status,
                    'check_in_time': check_in_time,
                    'check_out_time': check_out_time,
                    'is_peak_hour': category in ['morning_peak', 'evening'],
                    'is_weekend': is_weekend,
                }
                reservations.append(reservation)
                reservation_id += 1
    
    return pd.DataFrame(reservations)


def main():
    print("正在生成模拟数据...")
    ensure_data_dir()
    
    print("1. 生成座位信息表...")
    seats_df = generate_seats_data()
    seats_path = os.path.join(DATA_DIR, 'seats.csv')
    seats_df.to_csv(seats_path, index=False, encoding='utf-8-sig')
    print(f"   已生成 {len(seats_df)} 个座位信息")
    
    print("2. 生成用户ID池...")
    user_ids = generate_user_ids()
    print(f"   已生成 {len(user_ids)} 个用户ID")
    
    print("3. 生成预约和签到数据...")
    reservations_df = generate_reservations_data(seats_df, user_ids)
    reservations_path = os.path.join(DATA_DIR, 'reservations.csv')
    reservations_df.to_csv(reservations_path, index=False, encoding='utf-8-sig')
    print(f"   已生成 {len(reservations_df)} 条预约记录")
    
    print("\n数据生成完成！")
    print(f"座位数据: {seats_path}")
    print(f"预约数据: {reservations_path}")
    
    return seats_df, reservations_df


if __name__ == '__main__':
    main()
