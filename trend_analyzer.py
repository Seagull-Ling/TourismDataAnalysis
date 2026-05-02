import pandas as pd
import numpy as np
from collections import Counter
from datetime import datetime
import calendar


class TrendAnalyzer:
    def __init__(self, data_loader=None):
        self.data_loader = data_loader
        self.tourism_data = None
        self.settlement_data = None
    
    def load_data(self):
        if self.data_loader is None:
            from data_loader import DataLoader
            self.data_loader = DataLoader()
        
        self.tourism_data = self.data_loader.load_tourism_data()
        self.settlement_data = self.data_loader.load_settlement_data()
    
    def analyze_monthly_trend(self):
        if self.tourism_data is None:
            self.load_data()
        
        monthly_counts = Counter()
        
        for item in self.tourism_data:
            if 'CREATE_DATE' in item and item['CREATE_DATE']:
                try:
                    if isinstance(item['CREATE_DATE'], float):
                        date_str = str(int(item['CREATE_DATE']))
                    else:
                        date_str = str(item['CREATE_DATE'])
                    
                    if len(date_str) >= 6:
                        year_month = date_str[:6]
                        monthly_counts[year_month] += 1
                except Exception as e:
                    continue
        
        sorted_months = sorted(monthly_counts.items(), key=lambda x: x[0])
        
        return [
            {
                'month': f"{ym[:4]}-{ym[4:6]}",
                'count': count,
                'year': int(ym[:4]),
                'month_num': int(ym[4:6])
            }
            for ym, count in sorted_months
        ]
    
    def analyze_quarterly_trend(self):
        monthly_trend = self.analyze_monthly_trend()
        
        quarterly_counts = {}
        
        for item in monthly_trend:
            year = item['year']
            month = item['month_num']
            quarter = (month - 1) // 3 + 1
            key = f"{year}Q{quarter}"
            
            if key not in quarterly_counts:
                quarterly_counts[key] = {
                    'quarter': key,
                    'count': 0,
                    'year': year,
                    'quarter_num': quarter
                }
            
            quarterly_counts[key]['count'] += item['count']
        
        sorted_quarters = sorted(quarterly_counts.values(), key=lambda x: x['quarter'])
        
        return sorted_quarters
    
    def analyze_seasonal_pattern(self):
        monthly_trend = self.analyze_monthly_trend()
        
        seasonal_counts = {i: 0 for i in range(1, 13)}
        seasonal_years = {i: set() for i in range(1, 13)}
        
        for item in monthly_trend:
            month = item['month_num']
            seasonal_counts[month] += item['count']
            seasonal_years[month].add(item['year'])
        
        seasonal_avg = {}
        for month in range(1, 13):
            year_count = len(seasonal_years[month])
            if year_count > 0:
                avg = seasonal_counts[month] / year_count
            else:
                avg = seasonal_counts[month]
            
            seasonal_avg[month] = {
                'month': calendar.month_name[month],
                'month_num': month,
                'total_count': seasonal_counts[month],
                'avg_count': avg,
                'year_count': year_count
            }
        
        return [seasonal_avg[month] for month in range(1, 13)]
    
    def analyze_weekday_distribution(self):
        if self.tourism_data is None:
            self.load_data()
        
        weekday_counts = Counter()
        
        for item in self.tourism_data:
            if 'CREATE_DATE' in item and item['CREATE_DATE']:
                try:
                    if isinstance(item['CREATE_DATE'], float):
                        date_str = str(int(item['CREATE_DATE']))
                    else:
                        date_str = str(item['CREATE_DATE'])
                    
                    if len(date_str) == 8:
                        year = int(date_str[:4])
                        month = int(date_str[4:6])
                        day = int(date_str[6:8])
                        date_obj = datetime(year, month, day)
                        weekday = date_obj.weekday()
                        weekday_counts[weekday] += 1
                except Exception as e:
                    continue
        
        weekday_names = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
        
        result = []
        for weekday in range(7):
            result.append({
                'weekday': weekday_names[weekday],
                'weekday_num': weekday,
                'count': weekday_counts.get(weekday, 0),
                'is_weekend': weekday >= 5
            })
        
        return result
    
    def analyze_holiday_effect(self):
        if self.tourism_data is None:
            self.load_data()
        
        holiday_periods = {
            '春节': [1, 2],
            '清明节': [4],
            '劳动节': [5],
            '端午节': [6],
            '中秋节': [9, 10],
            '国庆节': [10],
            '暑假': [7, 8],
            '寒假': [1, 2, 12]
        }
        
        monthly_trend = self.analyze_monthly_trend()
        
        holiday_analysis = {}
        
        for holiday, months in holiday_periods.items():
            holiday_analysis[holiday] = {
                'holiday': holiday,
                'months': months,
                'total_count': 0,
                'monthly_avg': 0,
                'monthly_data': []
            }
            
            for item in monthly_trend:
                if item['month_num'] in months:
                    holiday_analysis[holiday]['total_count'] += item['count']
                    holiday_analysis[holiday]['monthly_data'].append({
                        'month': item['month'],
                        'count': item['count']
                    })
            
            month_count = len(holiday_analysis[holiday]['monthly_data'])
            if month_count > 0:
                holiday_analysis[holiday]['monthly_avg'] = (
                    holiday_analysis[holiday]['total_count'] / month_count
                )
        
        return list(holiday_analysis.values())
    
    def analyze_attraction_popularity(self):
        if self.tourism_data is None:
            self.load_data()
        
        attraction_counts = Counter()
        
        for item in self.tourism_data:
            if 'TICKETGROUP_NAME' in item and item['TICKETGROUP_NAME']:
                attraction_counts[item['TICKETGROUP_NAME']] += 1
        
        sorted_attractions = attraction_counts.most_common(20)
        
        return [
            {
                'name': name,
                'count': count,
                'rank': idx + 1
            }
            for idx, (name, count) in enumerate(sorted_attractions)
        ]
    
    def analyze_consumption_trend(self):
        if self.settlement_data is None:
            self.load_data()
        
        module_types = Counter()
        module_amounts = {}
        
        for item in self.settlement_data:
            if 'MODULE_TYPE' in item and item['MODULE_TYPE']:
                module_type = item['MODULE_TYPE']
                module_types[module_type] += 1
                
                if 'PAYMENT_AMOUNT' in item and item['PAYMENT_AMOUNT']:
                    try:
                        amount = float(item['PAYMENT_AMOUNT'])
                        if module_type not in module_amounts:
                            module_amounts[module_type] = 0
                        module_amounts[module_type] += amount
                    except Exception as e:
                        continue
        
        result = []
        for module_type, count in module_types.most_common():
            result.append({
                'module_type': module_type,
                'count': count,
                'total_amount': module_amounts.get(module_type, 0),
                'avg_amount': module_amounts.get(module_type, 0) / count if count > 0 else 0
            })
        
        return result
    
    def analyze_payment_method_trend(self):
        if self.settlement_data is None:
            self.load_data()
        
        payment_methods = Counter()
        
        for item in self.settlement_data:
            if 'PAYMENT_METHOD_NAME' in item and item['PAYMENT_METHOD_NAME']:
                payment_methods[item['PAYMENT_METHOD_NAME']] += 1
        
        sorted_methods = payment_methods.most_common(15)
        
        return [
            {
                'method': method,
                'count': count,
                'rank': idx + 1
            }
            for idx, (method, count) in enumerate(sorted_methods)
        ]
    
    def get_trend_summary(self):
        if self.tourism_data is None:
            self.load_data()
        
        monthly_trend = self.analyze_monthly_trend()
        seasonal_pattern = self.analyze_seasonal_pattern()
        weekday_dist = self.analyze_weekday_distribution()
        attraction_popularity = self.analyze_attraction_popularity()
        
        total_count = sum(item['count'] for item in monthly_trend)
        
        peak_month = max(seasonal_pattern, key=lambda x: x['avg_count'])
        low_month = min(seasonal_pattern, key=lambda x: x['avg_count'])
        
        weekend_count = sum(item['count'] for item in weekday_dist if item['is_weekend'])
        weekday_count = sum(item['count'] for item in weekday_dist if not item['is_weekend'])
        
        top_attraction = attraction_popularity[0] if attraction_popularity else None
        
        return {
            'total_visits': total_count,
            'month_count': len(monthly_trend),
            'peak_month': peak_month['month'],
            'peak_month_count': peak_month['avg_count'],
            'low_month': low_month['month'],
            'low_month_count': low_month['avg_count'],
            'weekend_visits': weekend_count,
            'weekday_visits': weekday_count,
            'weekend_ratio': weekend_count / (weekend_count + weekday_count) if (weekend_count + weekday_count) > 0 else 0,
            'top_attraction': top_attraction['name'] if top_attraction else None,
            'top_attraction_count': top_attraction['count'] if top_attraction else 0
        }


if __name__ == '__main__':
    from data_loader import DataLoader
    
    loader = DataLoader()
    analyzer = TrendAnalyzer(loader)
    
    print("=== 测试趋势分析 ===")
    
    print("\n=== 月度趋势 ===")
    monthly = analyzer.analyze_monthly_trend()
    for item in monthly[:12]:
        print(f"{item['month']}: {item['count']}")
    
    print("\n=== 季度趋势 ===")
    quarterly = analyzer.analyze_quarterly_trend()
    for item in quarterly:
        print(f"{item['quarter']}: {item['count']}")
    
    print("\n=== 季节性规律 ===")
    seasonal = analyzer.analyze_seasonal_pattern()
    for item in seasonal:
        print(f"{item['month']}: 平均 {item['avg_count']:.0f}")
    
    print("\n=== 周分布 ===")
    weekday = analyzer.analyze_weekday_distribution()
    for item in weekday:
        print(f"{item['weekday']}: {item['count']}")
    
    print("\n=== 节假日影响 ===")
    holiday = analyzer.analyze_holiday_effect()
    for item in holiday:
        print(f"{item['holiday']}: 总数 {item['total_count']}, 月均 {item['monthly_avg']:.0f}")
    
    print("\n=== 景点热度 ===")
    attraction = analyzer.analyze_attraction_popularity()
    for item in attraction[:10]:
        print(f"{item['rank']}. {item['name']}: {item['count']}")
    
    print("\n=== 消费趋势 ===")
    consumption = analyzer.analyze_consumption_trend()
    for item in consumption:
        print(f"{item['module_type']}: 数量 {item['count']}, 总金额 {item['total_amount']:.0f}")
    
    print("\n=== 支付方式 ===")
    payment = analyzer.analyze_payment_method_trend()
    for item in payment[:10]:
        print(f"{item['rank']}. {item['method']}: {item['count']}")
    
    print("\n=== 趋势摘要 ===")
    summary = analyzer.get_trend_summary()
    for key, value in summary.items():
        print(f"{key}: {value}")
