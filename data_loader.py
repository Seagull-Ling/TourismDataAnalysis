import os
import xlrd
import pandas as pd
from collections import Counter


class DataLoader:
    def __init__(self, base_dir=None):
        if base_dir is None:
            self.base_dir = os.path.dirname(os.path.abspath(__file__))
        else:
            self.base_dir = base_dir
        
        self.templates_dir = os.path.join(self.base_dir, 'templates')
        self.txt_dir = os.path.join(self.templates_dir, 'txt')
        self.xls_dir = os.path.join(self.templates_dir, 'xls')
    
    def load_comments_from_txt(self, file_path):
        comments = []
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                for line in lines:
                    line = line.strip()
                    if line:
                        comments.append(line)
        return comments
    
    def load_all_comments(self):
        all_comments = {}
        
        platforms = {
            '美团': os.path.join(self.txt_dir, '美团.txt'),
            '携程': os.path.join(self.txt_dir, '携程.txt'),
            '去哪儿': os.path.join(self.txt_dir, '去哪儿.txt'),
            '驴妈妈': os.path.join(self.txt_dir, '驴妈妈.txt')
        }
        
        for platform, file_path in platforms.items():
            comments = self.load_comments_from_txt(file_path)
            all_comments[platform] = comments
        
        return all_comments
    
    def load_comments_from_xls(self, file_path):
        comments = []
        if os.path.exists(file_path):
            try:
                wb = xlrd.open_workbook(file_path)
                ws = wb.sheet_by_index(0)
                
                for row_idx in range(1, ws.nrows):
                    if ws.ncols >= 3:
                        comment = ws.row_values(row_idx)[2]
                        if comment and isinstance(comment, str) and comment.strip():
                            comments.append(comment.strip())
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
        
        return comments
    
    def load_all_comments_with_details(self):
        all_comments = []
        
        xls_files = {
            '美团': os.path.join(self.xls_dir, 'comment_美团.xls'),
            '携程': os.path.join(self.xls_dir, 'comment_携程.xls'),
            '去哪儿网': os.path.join(self.xls_dir, 'comment_去哪儿网.xls'),
            '驴妈妈': os.path.join(self.xls_dir, 'comment_驴妈妈.xls')
        }
        
        for platform, file_path in xls_files.items():
            if os.path.exists(file_path):
                try:
                    wb = xlrd.open_workbook(file_path)
                    ws = wb.sheet_by_index(0)
                    
                    for row_idx in range(1, ws.nrows):
                        row_data = ws.row_values(row_idx)
                        if len(row_data) >= 3:
                            comment = row_data[2]
                            star = row_data[1] if len(row_data) > 1 else None
                            comment_time = row_data[3] if len(row_data) > 3 else None
                            
                            if comment and isinstance(comment, str) and comment.strip():
                                all_comments.append({
                                    'platform': platform,
                                    'comment': comment.strip(),
                                    'star': star,
                                    'comment_time': comment_time
                                })
                except Exception as e:
                    print(f"Error reading {file_path}: {e}")
        
        return all_comments
    
    def load_order_data(self):
        order_data = {}
        
        xls_files = {
            '团队预定订单数据': os.path.join(self.xls_dir, '团队预定订单数据.xls'),
            '团队预定订单旅游板块明细数据': os.path.join(self.xls_dir, '团队预定订单旅游板块明细数据.xls'),
            '团队预定订单餐饮板块明细数据': os.path.join(self.xls_dir, '团队预定订单餐饮板块明细数据.xls'),
            '团队预定订单会议板块明细数据': os.path.join(self.xls_dir, '团队预定订单会议板块明细数据.xls'),
            '团队预定订单拓展培训板块明细数据': os.path.join(self.xls_dir, '团队预定订单拓展培训板块明细数据.xls'),
            '团队结算明细': os.path.join(self.xls_dir, '团队结算明细.xls'),
            '团队结算支付明细': os.path.join(self.xls_dir, '团队结算支付明细.xls')
        }
        
        for name, file_path in xls_files.items():
            if os.path.exists(file_path):
                try:
                    df = pd.read_excel(file_path)
                    order_data[name] = df
                except Exception as e:
                    print(f"Error reading {file_path}: {e}")
        
        return order_data
    
    def load_tourism_data(self):
        file_path = os.path.join(self.xls_dir, '团队预定订单旅游板块明细数据.xls')
        data = []
        
        if os.path.exists(file_path):
            try:
                wb = xlrd.open_workbook(file_path)
                ws = wb.sheet_by_index(0)
                
                headers = ws.row_values(0)
                for row_idx in range(1, ws.nrows):
                    row_data = ws.row_values(row_idx)
                    data.append(dict(zip(headers, row_data)))
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
        
        return data
    
    def load_settlement_data(self):
        file_path = os.path.join(self.xls_dir, '团队结算明细.xls')
        data = []
        
        if os.path.exists(file_path):
            try:
                wb = xlrd.open_workbook(file_path)
                ws = wb.sheet_by_index(0)
                
                headers = ws.row_values(0)
                for row_idx in range(1, ws.nrows):
                    row_data = ws.row_values(row_idx)
                    data.append(dict(zip(headers, row_data)))
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
        
        return data
    
    def get_attractions_list(self):
        tourism_data = self.load_tourism_data()
        
        attractions = Counter()
        for item in tourism_data:
            if 'TICKETGROUP_NAME' in item and item['TICKETGROUP_NAME']:
                attractions[item['TICKETGROUP_NAME']] += 1
        
        return [{'name': name, 'count': count} for name, count in attractions.most_common()]
    
    def get_platforms_list(self):
        return ['美团', '携程', '去哪儿网', '驴妈妈']


if __name__ == '__main__':
    loader = DataLoader()
    
    print("=== 测试数据加载 ===")
    
    comments = loader.load_all_comments_with_details()
    print(f"总评论数: {len(comments)}")
    
    attractions = loader.get_attractions_list()
    print(f"热门景点数: {len(attractions)}")
    print(f"前5个景点: {attractions[:5]}")
    
    platforms = loader.get_platforms_list()
    print(f"平台列表: {platforms}")
