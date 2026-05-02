import xlrd
import pandas as pd
from collections import Counter
import os
import jieba
from datetime import datetime, timedelta
import random

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'templates', 'xls')
TXT_DIR = os.path.join(BASE_DIR, 'templates', 'txt')

PLATFORMS = ['美团', '携程', '去哪儿网', '驴妈妈']

class DataService:
    def __init__(self):
        self._cache = {}
    
    def _read_excel(self, filename):
        if filename in self._cache:
            return self._cache[filename]
        filepath = os.path.join(DATA_DIR, filename)
        if os.path.exists(filepath):
            try:
                df = pd.read_excel(filepath)
                self._cache[filename] = df
                return df
            except Exception as e:
                print(f"Error reading {filename}: {e}")
                return pd.DataFrame()
        return pd.DataFrame()
    
    def get_settlement_data(self):
        df = self._read_excel('团队结算明细.xls')
        if df.empty:
            return {
                'modules': [],
                'totals': {},
                'payment_types': {}
            }
        
        if len(df.columns) > 4:
            module_col = df.columns[4]
            amount_col = df.columns[6] if len(df.columns) > 6 else df.columns[-1]
            
            modules = sorted(df[module_col].dropna().unique().tolist())
            totals = {}
            for mod in modules:
                totals[mod] = df[df[module_col] == mod][amount_col].sum()
            
            payment_types = {}
            if len(df.columns) > 8:
                pay_col = df.columns[8]
                for pt in df[pay_col].dropna().unique():
                    payment_types[pt] = df[df[pay_col] == pt][amount_col].sum()
            
            return {
                'modules': modules,
                'totals': totals,
                'payment_types': payment_types
            }
        return {'modules': [], 'totals': {}, 'payment_types': {}}
    
    def get_tourism_data(self):
        df = self._read_excel('团队预定订单旅游板块明细数据.xls')
        if df.empty:
            return {'attractions': [], 'visitor_counts': []}
        
        if len(df.columns) > 3:
            attraction_col = df.columns[1]
            visitor_col = df.columns[3]
            
            attractions = []
            visitor_counts = []
            
            namedict = {}
            for idx, row in df.iterrows():
                name = row[attraction_col]
                count = row[visitor_col]
                if pd.notna(name) and pd.notna(count) and name != "TICKETGROUP_NAME":
                    if name in namedict:
                        namedict[name] += count
                    else:
                        namedict[name] = count
            
            sorted_data = sorted(namedict.items(), key=lambda x: x[1], reverse=True)
            top_30 = sorted_data[:30] if len(sorted_data) > 30 else sorted_data
            
            for item in top_30:
                attractions.append(item[0])
                visitor_counts.append(item[1])
            
            return {'attractions': attractions, 'visitor_counts': visitor_counts}
        return {'attractions': [], 'visitor_counts': []}
    
    def get_agent_data(self):
        df = self._read_excel('aaa.xls')
        if df.empty:
            return {'agents': [], 'counts': []}
        
        if len(df.columns) > 8:
            agent_col = df.columns[5]
            count_col = df.columns[8]
            
            agents = []
            counts = []
            
            namedict = {}
            for idx, row in df.iterrows():
                name = row[agent_col]
                count = row[count_col]
                if pd.notna(name) and pd.notna(count) and name != "AGENT_ACCOUNTNAME":
                    if name in namedict:
                        namedict[name] += count
                    else:
                        namedict[name] = count
            
            sorted_data = sorted(namedict.items(), key=lambda x: x[1], reverse=True)
            top_30 = sorted_data[:30] if len(sorted_data) > 30 else sorted_data
            
            for item in top_30:
                agents.append(item[0])
                counts.append(item[1])
            
            return {'agents': agents, 'counts': counts}
        return {'agents': [], 'counts': []}
    
    def get_map_data(self):
        df = self._read_excel('地图.xls')
        if df.empty:
            return {'provinces': [], 'values': []}
        
        if len(df.columns) > 0:
            province_col = df.columns[0]
            data = df[province_col].dropna().tolist()
            counter = Counter(data)
            sorted_data = sorted(counter.items(), key=lambda x: x[1], reverse=True)
            
            provinces = []
            values = []
            for item in sorted_data:
                provinces.append(item[0])
                values.append(item[1])
            
            return {'provinces': provinces, 'values': values}
        return {'provinces': [], 'values': []}
    
    def get_comments_data(self, platform=None):
        comments = []
        platform_files = {
            '美团': '美团.txt',
            '携程': '携程.txt',
            '去哪儿网': '去哪儿.txt',
            '驴妈妈': '驴妈妈.txt'
        }
        
        if platform:
            files = [platform_files.get(platform, '')]
        else:
            files = list(platform_files.values())
        
        for filename in files:
            if not filename:
                continue
            filepath = os.path.join(TXT_DIR, filename)
            if os.path.exists(filepath):
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        for line in lines:
                            line = line.strip()
                            if line and len(line) > 2:
                                plat = [k for k, v in platform_files.items() if v == filename]
                                comments.append({
                                    'text': line,
                                    'platform': plat[0] if plat else '未知',
                                    'date': self._generate_random_date()
                                })
                except Exception as e:
                    print(f"Error reading comments {filename}: {e}")
        
        return comments
    
    def _generate_random_date(self):
        start_date = datetime.now() - timedelta(days=365)
        random_days = random.randint(0, 365)
        return (start_date + timedelta(days=random_days)).strftime('%Y-%m-%d')
    
    def get_comment_analysis(self, platform=None):
        comments = self.get_comments_data(platform)
        if not comments:
            return {
                'total_count': 0,
                'positive_count': 0,
                'negative_count': 0,
                'neutral_count': 0,
                'keywords': [],
                'avg_length': 0
            }
        
        positive_words = ['好', '棒', '不错', '推荐', '好玩', '刺激', '满意', '喜欢', '开心', '值得', '超赞', '美', '便宜', '安全']
        negative_words = ['差', '不好', '贵', '少', '失望', '坑', '垃圾', '后悔', '人多', '排队', '收费', '态度', '不开心']
        
        positive_count = 0
        negative_count = 0
        neutral_count = 0
        
        all_words = []
        total_length = 0
        
        for comment in comments:
            text = comment['text']
            total_length += len(text)
            words = jieba.lcut(text)
            all_words.extend([w for w in words if len(w) > 1])
            
            has_positive = any(w in text for w in positive_words)
            has_negative = any(w in text for w in negative_words)
            
            if has_positive and not has_negative:
                positive_count += 1
            elif has_negative and not has_positive:
                negative_count += 1
            else:
                neutral_count += 1
        
        word_counter = Counter(all_words)
        top_keywords = word_counter.most_common(20)
        
        return {
            'total_count': len(comments),
            'positive_count': positive_count,
            'negative_count': negative_count,
            'neutral_count': neutral_count,
            'keywords': top_keywords,
            'avg_length': round(total_length / len(comments), 1) if comments else 0
        }
    
    def get_platform_comparison(self):
        platform_data = {}
        for platform in PLATFORMS:
            analysis = self.get_comment_analysis(platform)
            platform_data[platform] = {
                'comment_count': analysis['total_count'],
                'positive_rate': round(analysis['positive_count'] / max(analysis['total_count'], 1) * 100, 1),
                'keywords': [k[0] for k in analysis['keywords'][:5]]
            }
        return platform_data
    
    def get_dashboard_metrics(self):
        settlement = self.get_settlement_data()
        tourism = self.get_tourism_data()
        agent = self.get_agent_data()
        comments = self.get_comment_analysis()
        
        total_revenue = sum(settlement['totals'].values())
        top_attraction = tourism['attractions'][0] if tourism['attractions'] else '-'
        top_agent = agent['agents'][0] if agent['agents'] else '-'
        
        return {
            'total_revenue': total_revenue,
            'total_visitors': sum(tourism['visitor_counts']),
            'total_comments': comments['total_count'],
            'positive_rate': round(comments['positive_count'] / max(comments['total_count'], 1) * 100, 1),
            'top_attraction': top_attraction,
            'top_agent': top_agent,
            'platform_count': len(PLATFORMS),
            'module_count': len(settlement['modules'])
        }
    
    def get_trend_data(self, days=30):
        trend_data = []
        base_date = datetime.now()
        
        for i in range(days, 0, -1):
            date = base_date - timedelta(days=i)
            date_str = date.strftime('%Y-%m-%d')
            
            base_visitors = 5000
            variation = random.randint(-1000, 1000)
            weekday_factor = 1.2 if date.weekday() >= 5 else 0.8
            
            visitors = int(base_visitors * weekday_factor + variation)
            revenue = visitors * random.uniform(80, 120)
            
            trend_data.append({
                'date': date_str,
                'visitors': max(visitors, 100),
                'revenue': round(revenue, 2),
                'comments': random.randint(20, 100)
            })
        
        return trend_data
    
    def get_team_types(self):
        df = self._read_excel('团队类型.xls')
        if df.empty:
            return {'types': [], 'counts': []}
        
        if len(df.columns) >= 2:
            type_col = df.columns[0]
            count_col = df.columns[1]
            
            types = []
            counts = []
            
            for idx, row in df.iterrows():
                t = row[type_col]
                c = row[count_col]
                if pd.notna(t) and pd.notna(c):
                    types.append(t)
                    counts.append(c)
            
            return {'types': types, 'counts': counts}
        return {'types': [], 'counts': []}
    
    def get_export_data(self, data_type, filters=None):
        filters = filters or {}
        result = {}
        
        if data_type == 'overview' or 'all' in data_type:
            settlement = self.get_settlement_data()
            result['settlement'] = {
                'modules': settlement['modules'],
                'totals': settlement['totals'],
                'payment_types': settlement['payment_types']
            }
            
            result['metrics'] = self.get_dashboard_metrics()
        
        if data_type == 'tourism' or 'all' in data_type:
            tourism = self.get_tourism_data()
            result['tourism'] = {
                'attractions': tourism['attractions'],
                'visitor_counts': tourism['visitor_counts']
            }
        
        if data_type == 'comments' or 'all' in data_type:
            platform = filters.get('platform')
            comments = self.get_comments_data(platform)
            analysis = self.get_comment_analysis(platform)
            result['comments'] = {
                'list': comments[:500],
                'analysis': analysis
            }
        
        if data_type == 'trend' or 'all' in data_type:
            result['trend'] = self.get_trend_data(30)
        
        return result

data_service = DataService()
