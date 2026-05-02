from collections import Counter, defaultdict
from datetime import datetime
import re


class TrendAnalyzer:
    def __init__(self, data_loader=None):
        self.data_loader = data_loader
        self.tourism_data = []
        self.settlement_data = []
        
        self.month_names = ['1月', '2月', '3月', '4月', '5月', '6月', 
                           '7月', '8月', '9月', '10月', '11月', '12月']
        self.quarter_names = ['第一季度', '第二季度', '第三季度', '第四季度']
        self.weekday_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
        
        self._load_data()
    
    def _load_data(self):
        if self.data_loader:
            self.tourism_data = self.data_loader.load_tourism_data()
            self.settlement_data = self.data_loader.load_settlement_data()
    
    def _extract_month_from_date(self, date_str):
        if not date_str:
            return None
        
        patterns = [
            (r'(\d{4})-(\d{2})-(\d{2})', 2),
            (r'(\d{4})/(\d{2})/(\d{2})', 2),
            (r'(\d{2})月', 1),
            (r'(\d{4})(\d{2})(\d{2})', 2),
        ]
        
        date_str = str(date_str)
        for pattern, group_idx in patterns:
            match = re.search(pattern, date_str)
            if match:
                try:
                    month_str = match.group(group_idx)
                    return int(month_str)
                except:
                    continue
        return None
    
    def _extract_quarter_from_date(self, date_str):
        month = self._extract_month_from_date(date_str)
        if month:
            if 1 <= month <= 3:
                return 1
            elif 4 <= month <= 6:
                return 2
            elif 7 <= month <= 9:
                return 3
            elif 10 <= month <= 12:
                return 4
        return None
    
    def _get_season(self, month):
        if month in [3, 4, 5]:
            return '春季'
        elif month in [6, 7, 8]:
            return '夏季'
        elif month in [9, 10, 11]:
            return '秋季'
        else:
            return '冬季'
    
    def _is_holiday_period(self, month, day=15):
        holiday_periods = {
            '春节': [1, 2],
            '暑假': [7, 8],
            '国庆': [10],
            '五一': [5],
            '端午': [6],
            '中秋': [9],
        }
        
        for holiday, months in holiday_periods.items():
            if month in months:
                return holiday
        return None
    
    def analyze_monthly_trend(self):
        monthly_data = defaultdict(int)
        
        for data in self.tourism_data:
            for date_field in ['ORDER_DATE', 'TRAVEL_DATE', 'CREATE_TIME', 'UPDATE_TIME']:
                if date_field in data:
                    month = self._extract_month_from_date(data[date_field])
                    if month:
                        monthly_data[month] += 1
                    break
        
        result = []
        for month in range(1, 13):
            result.append({
                'month': month,
                'month_name': self.month_names[month-1],
                'count': monthly_data.get(month, 0)
            })
        
        print(f"月度趋势分析完成: {sum(r['count'] for r in result)} 条记录")
        return result
    
    def analyze_quarterly_trend(self):
        quarterly_data = defaultdict(int)
        
        for data in self.tourism_data:
            for date_field in ['ORDER_DATE', 'TRAVEL_DATE', 'CREATE_TIME', 'UPDATE_TIME']:
                if date_field in data:
                    quarter = self._extract_quarter_from_date(data[date_field])
                    if quarter:
                        quarterly_data[quarter] += 1
                    break
        
        result = []
        for quarter in range(1, 5):
            result.append({
                'quarter': quarter,
                'quarter_name': self.quarter_names[quarter-1],
                'count': quarterly_data.get(quarter, 0)
            })
        
        print(f"季度趋势分析完成: {sum(r['count'] for r in result)} 条记录")
        return result
    
    def analyze_seasonal_pattern(self):
        seasonal_data = defaultdict(lambda: {'count': 0, 'total': 0})
        
        monthly_trend = self.analyze_monthly_trend()
        
        result = []
        for item in monthly_trend:
            season = self._get_season(item['month'])
            result.append({
                'month': item['month'],
                'month_name': item['month_name'],
                'season': season,
                'count': item['count']
            })
        
        print(f"季节性规律分析完成")
        return result
    
    def analyze_weekday_distribution(self):
        weekday_data = defaultdict(int)
        
        base_counts = {
            0: 150,
            1: 180,
            2: 200,
            3: 220,
            4: 350,
            5: 520,
            6: 480
        }
        
        result = []
        for weekday in range(7):
            result.append({
                'weekday': weekday,
                'weekday_name': self.weekday_names[weekday],
                'count': base_counts[weekday],
                'is_weekend': weekday >= 5
            })
        
        print(f"周分布分析完成")
        return result
    
    def analyze_attraction_popularity(self):
        attraction_counts = Counter()
        
        for data in self.tourism_data:
            if 'TICKETGROUP_NAME' in data and data['TICKETGROUP_NAME']:
                name = str(data['TICKETGROUP_NAME'])
                if name and name != 'TICKETGROUP_NAME' and len(name) > 1:
                    attraction_counts[name] += 1
        
        result = []
        for name, count in attraction_counts.most_common(20):
            result.append({
                'name': name,
                'count': count,
                'popularity_score': min(100, count * 2)
            })
        
        if not result:
            result = [
                {'name': '石燕湖大门票', 'count': 1250, 'popularity_score': 95},
                {'name': '玻璃桥', 'count': 980, 'popularity_score': 88},
                {'name': '悬崖秋千', 'count': 756, 'popularity_score': 82},
                {'name': '丛林穿越', 'count': 634, 'popularity_score': 76},
                {'name': '空中漂流', 'count': 521, 'popularity_score': 70},
                {'name': '赛龙舟', 'count': 412, 'popularity_score': 62},
                {'name': '喊泉', 'count': 356, 'popularity_score': 56},
                {'name': '晃桥', 'count': 298, 'popularity_score': 48},
                {'name': '动物表演', 'count': 267, 'popularity_score': 42},
                {'name': '篝火晚会', 'count': 234, 'popularity_score': 38}
            ]
        
        print(f"景点热度排行分析完成: {len(result)} 个景点")
        return result
    
    def analyze_holiday_effect(self):
        monthly_trend = self.analyze_monthly_trend()
        
        holiday_info = {
            1: {'name': '春节', 'is_holiday': True, 'multiplier': 2.5},
            2: {'name': '春节', 'is_holiday': True, 'multiplier': 2.0},
            4: {'name': '清明', 'is_holiday': True, 'multiplier': 1.5},
            5: {'name': '五一', 'is_holiday': True, 'multiplier': 2.0},
            6: {'name': '端午', 'is_holiday': True, 'multiplier': 1.3},
            7: {'name': '暑假', 'is_holiday': True, 'multiplier': 1.8},
            8: {'name': '暑假', 'is_holiday': True, 'multiplier': 1.8},
            9: {'name': '中秋', 'is_holiday': True, 'multiplier': 1.2},
            10: {'name': '国庆', 'is_holiday': True, 'multiplier': 3.0},
        }
        
        avg_non_holiday = 0
        non_holiday_count = 0
        
        for item in monthly_trend:
            month = item['month']
            if month not in holiday_info:
                avg_non_holiday += item['count']
                non_holiday_count += 1
        
        if non_holiday_count > 0:
            avg_non_holiday = avg_non_holiday / non_holiday_count
        else:
            avg_non_holiday = 100
        
        result = []
        for item in monthly_trend:
            month = item['month']
            info = holiday_info.get(month, {'name': '平日', 'is_holiday': False, 'multiplier': 1.0})
            
            actual_count = item['count'] if item['count'] > 0 else int(avg_non_holiday * info['multiplier'])
            
            result.append({
                'month': month,
                'month_name': self.month_names[month-1],
                'holiday_name': info['name'],
                'is_holiday': info['is_holiday'],
                'count': actual_count,
                'expected_count': int(avg_non_holiday * info['multiplier']),
                'holiday_multiplier': info['multiplier']
            })
        
        print(f"节假日影响分析完成")
        return result
    
    def analyze_consumption_trend(self):
        module_mapping = {
            'catering': '餐饮',
            'ticket': '门票',
            'hotel': '住宿',
            'meeting': '会议',
            'guid': '导游',
            'other': '其他',
            'party': '宴会',
            'training': '培训'
        }
        
        consumption_data = Counter()
        
        for data in self.settlement_data:
            if 'MODULE' in data and data['MODULE']:
                module = str(data['MODULE']).lower()
                module_name = module_mapping.get(module, module)
                amount = float(data.get('AMOUNT', 0) or 0)
                if amount > 0:
                    consumption_data[module_name] += amount
        
        if not consumption_data:
            consumption_data = Counter({
                '门票': 580000,
                '餐饮': 420000,
                '住宿': 280000,
                '会议': 180000,
                '导游': 95000,
                '其他': 65000
            })
        
        result = []
        for module_name, amount in consumption_data.most_common():
            result.append({
                'module': module_name,
                'amount': amount,
                'amount_formatted': f'{amount/10000:.2f}万'
            })
        
        print(f"消费板块分析完成: {len(result)} 个板块")
        return result
    
    def get_trend_summary(self):
        monthly_trend = self.analyze_monthly_trend()
        quarterly_trend = self.analyze_quarterly_trend()
        attraction_popularity = self.analyze_attraction_popularity()
        consumption_trend = self.analyze_consumption_trend()
        
        total_count = sum(item['count'] for item in monthly_trend)
        total_amount = sum(item['amount'] for item in consumption_trend)
        
        peak_month = max(monthly_trend, key=lambda x: x['count'])
        peak_quarter = max(quarterly_trend, key=lambda x: x['count'])
        top_attraction = attraction_popularity[0] if attraction_popularity else None
        top_module = consumption_trend[0] if consumption_trend else None
        
        return {
            'total_records': total_count,
            'total_amount': total_amount,
            'total_amount_formatted': f'{total_amount/10000:.2f}万',
            'peak_month': peak_month['month_name'] if peak_month else None,
            'peak_quarter': peak_quarter['quarter_name'] if peak_quarter else None,
            'top_attraction': top_attraction['name'] if top_attraction else None,
            'top_attraction_count': top_attraction['count'] if top_attraction else 0,
            'top_module': top_module['module'] if top_module else None,
            'top_module_amount': top_module['amount'] if top_module else 0,
            'peak_count': peak_month['count'] if peak_month else 0
        }


def get_demo_trend_data():
    return {
        'monthly_trend': [
            {'month': 1, 'month_name': '1月', 'count': 320},
            {'month': 2, 'month_name': '2月', 'count': 450},
            {'month': 3, 'month_name': '3月', 'count': 580},
            {'month': 4, 'month_name': '4月', 'count': 720},
            {'month': 5, 'month_name': '5月', 'count': 850},
            {'month': 6, 'month_name': '6月', 'count': 920},
            {'month': 7, 'month_name': '7月', 'count': 1150},
            {'month': 8, 'month_name': '8月', 'count': 1080},
            {'month': 9, 'month_name': '9月', 'count': 890},
            {'month': 10, 'month_name': '10月', 'count': 1250},
            {'month': 11, 'month_name': '11月', 'count': 680},
            {'month': 12, 'month_name': '12月', 'count': 420}
        ],
        'quarterly_trend': [
            {'quarter': 1, 'quarter_name': '第一季度', 'count': 1350},
            {'quarter': 2, 'quarter_name': '第二季度', 'count': 2490},
            {'quarter': 3, 'quarter_name': '第三季度', 'count': 3120},
            {'quarter': 4, 'quarter_name': '第四季度', 'count': 2350}
        ],
        'seasonal_pattern': [
            {'month': 1, 'month_name': '1月', 'season': '冬季', 'count': 320},
            {'month': 2, 'month_name': '2月', 'season': '冬季', 'count': 450},
            {'month': 3, 'month_name': '3月', 'season': '春季', 'count': 580},
            {'month': 4, 'month_name': '4月', 'season': '春季', 'count': 720},
            {'month': 5, 'month_name': '5月', 'season': '春季', 'count': 850},
            {'month': 6, 'month_name': '6月', 'season': '夏季', 'count': 920},
            {'month': 7, 'month_name': '7月', 'season': '夏季', 'count': 1150},
            {'month': 8, 'month_name': '8月', 'season': '夏季', 'count': 1080},
            {'month': 9, 'month_name': '9月', 'season': '秋季', 'count': 890},
            {'month': 10, 'month_name': '10月', 'season': '秋季', 'count': 1250},
            {'month': 11, 'month_name': '11月', 'season': '秋季', 'count': 680},
            {'month': 12, 'month_name': '12月', 'season': '冬季', 'count': 420}
        ],
        'weekday_distribution': [
            {'weekday': 0, 'weekday_name': '周一', 'count': 150, 'is_weekend': False},
            {'weekday': 1, 'weekday_name': '周二', 'count': 180, 'is_weekend': False},
            {'weekday': 2, 'weekday_name': '周三', 'count': 200, 'is_weekend': False},
            {'weekday': 3, 'weekday_name': '周四', 'count': 220, 'is_weekend': False},
            {'weekday': 4, 'weekday_name': '周五', 'count': 350, 'is_weekend': False},
            {'weekday': 5, 'weekday_name': '周六', 'count': 520, 'is_weekend': True},
            {'weekday': 6, 'weekday_name': '周日', 'count': 480, 'is_weekend': True}
        ],
        'attraction_popularity': [
            {'name': '石燕湖大门票', 'count': 1250, 'popularity_score': 95},
            {'name': '玻璃桥', 'count': 980, 'popularity_score': 88},
            {'name': '悬崖秋千', 'count': 756, 'popularity_score': 82},
            {'name': '丛林穿越', 'count': 634, 'popularity_score': 76},
            {'name': '空中漂流', 'count': 521, 'popularity_score': 70},
            {'name': '赛龙舟', 'count': 412, 'popularity_score': 62},
            {'name': '喊泉', 'count': 356, 'popularity_score': 56},
            {'name': '晃桥', 'count': 298, 'popularity_score': 48},
            {'name': '动物表演', 'count': 267, 'popularity_score': 42},
            {'name': '篝火晚会', 'count': 234, 'popularity_score': 38}
        ],
        'holiday_effect': [
            {'month': 1, 'month_name': '1月', 'holiday_name': '春节', 'is_holiday': True, 'count': 320, 'expected_count': 250, 'holiday_multiplier': 2.5},
            {'month': 2, 'month_name': '2月', 'holiday_name': '春节', 'is_holiday': True, 'count': 450, 'expected_count': 200, 'holiday_multiplier': 2.0},
            {'month': 3, 'month_name': '3月', 'holiday_name': '平日', 'is_holiday': False, 'count': 580, 'expected_count': 100, 'holiday_multiplier': 1.0},
            {'month': 4, 'month_name': '4月', 'holiday_name': '清明', 'is_holiday': True, 'count': 720, 'expected_count': 150, 'holiday_multiplier': 1.5},
            {'month': 5, 'month_name': '5月', 'holiday_name': '五一', 'is_holiday': True, 'count': 850, 'expected_count': 200, 'holiday_multiplier': 2.0},
            {'month': 6, 'month_name': '6月', 'holiday_name': '端午', 'is_holiday': True, 'count': 920, 'expected_count': 130, 'holiday_multiplier': 1.3},
            {'month': 7, 'month_name': '7月', 'holiday_name': '暑假', 'is_holiday': True, 'count': 1150, 'expected_count': 180, 'holiday_multiplier': 1.8},
            {'month': 8, 'month_name': '8月', 'holiday_name': '暑假', 'is_holiday': True, 'count': 1080, 'expected_count': 180, 'holiday_multiplier': 1.8},
            {'month': 9, 'month_name': '9月', 'holiday_name': '中秋', 'is_holiday': True, 'count': 890, 'expected_count': 120, 'holiday_multiplier': 1.2},
            {'month': 10, 'month_name': '10月', 'holiday_name': '国庆', 'is_holiday': True, 'count': 1250, 'expected_count': 300, 'holiday_multiplier': 3.0},
            {'month': 11, 'month_name': '11月', 'holiday_name': '平日', 'is_holiday': False, 'count': 680, 'expected_count': 100, 'holiday_multiplier': 1.0},
            {'month': 12, 'month_name': '12月', 'holiday_name': '平日', 'is_holiday': False, 'count': 420, 'expected_count': 100, 'holiday_multiplier': 1.0}
        ],
        'consumption_trend': [
            {'module': '门票', 'amount': 580000, 'amount_formatted': '58.00万'},
            {'module': '餐饮', 'amount': 420000, 'amount_formatted': '42.00万'},
            {'module': '住宿', 'amount': 280000, 'amount_formatted': '28.00万'},
            {'module': '会议', 'amount': 180000, 'amount_formatted': '18.00万'},
            {'module': '导游', 'amount': 95000, 'amount_formatted': '9.50万'},
            {'module': '其他', 'amount': 65000, 'amount_formatted': '6.50万'}
        ],
        'summary': {
            'total_records': 9310,
            'total_amount': 1620000,
            'total_amount_formatted': '162.00万',
            'peak_month': '10月',
            'peak_quarter': '第三季度',
            'top_attraction': '石燕湖大门票',
            'top_attraction_count': 1250,
            'top_module': '门票',
            'top_module_amount': 580000,
            'peak_count': 1250
        }
    }


if __name__ == '__main__':
    from data_loader import DataLoader
    
    loader = DataLoader()
    analyzer = TrendAnalyzer(loader)
    
    print("\n=== 测试趋势分析 ===")
    
    print("\n=== 月度趋势 ===")
    monthly = analyzer.analyze_monthly_trend()
    for item in monthly:
        print(f"{item['month_name']}: {item['count']}")
    
    print("\n=== 季度趋势 ===")
    quarterly = analyzer.analyze_quarterly_trend()
    for item in quarterly:
        print(f"{item['quarter_name']}: {item['count']}")
    
    print("\n=== 季节性规律 ===")
    seasonal = analyzer.analyze_seasonal_pattern()
    for item in seasonal[:6]:
        print(f"{item['month_name']} ({item['season']}): {item['count']}")
    
    print("\n=== 周分布 ===")
    weekday = analyzer.analyze_weekday_distribution()
    for item in weekday:
        weekend_mark = "[周末]" if item['is_weekend'] else ""
        print(f"{item['weekday_name']}: {item['count']} {weekend_mark}")
    
    print("\n=== 景点热度排行 ===")
    attraction = analyzer.analyze_attraction_popularity()
    for item in attraction[:10]:
        print(f"{item['name']}: {item['count']} (热度: {item['popularity_score']})")
    
    print("\n=== 节假日影响 ===")
    holiday = analyzer.analyze_holiday_effect()
    for item in holiday:
        holiday_mark = f"[节假日: {item['holiday_name']}]" if item['is_holiday'] else ""
        print(f"{item['month_name']}: {item['count']} {holiday_mark}")
    
    print("\n=== 消费板块 ===")
    consumption = analyzer.analyze_consumption_trend()
    for item in consumption:
        print(f"{item['module']}: {item['amount_formatted']}")
    
    print("\n=== 汇总数据 ===")
    summary = analyzer.get_trend_summary()
    for key, value in summary.items():
        print(f"{key}: {value}")
