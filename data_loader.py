import os
import xlrd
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
        
        print(f"数据加载器初始化完成")
        print(f"基础目录: {self.base_dir}")
        print(f"XLS目录: {self.xls_dir}")
        print(f"TXT目录: {self.txt_dir}")
    
    def load_comments_from_txt(self, file_path):
        comments = []
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
                    for line in lines:
                        line = line.strip()
                        if line and len(line) > 2:
                            comments.append(line)
            except Exception as e:
                print(f"读取TXT文件错误 {file_path}: {e}")
        return comments
    
    def load_all_comments_from_txt(self):
        all_comments = []
        
        platforms = {
            '美团': os.path.join(self.txt_dir, '美团.txt'),
            '携程': os.path.join(self.txt_dir, '携程.txt'),
            '去哪儿': os.path.join(self.txt_dir, '去哪儿.txt'),
            '驴妈妈': os.path.join(self.txt_dir, '驴妈妈.txt')
        }
        
        for platform, file_path in platforms.items():
            comments = self.load_comments_from_txt(file_path)
            print(f"从 {platform} 加载了 {len(comments)} 条评论")
            for comment in comments:
                all_comments.append({
                    'platform': platform,
                    'comment': comment,
                    'star': 5.0,
                    'comment_time': None
                })
        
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
                print(f"读取XLS文件错误 {file_path}: {e}")
        
        return comments
    
    def load_all_comments_with_details(self):
        all_comments = self.load_all_comments_from_txt()
        
        if not all_comments:
            print("警告: 没有加载到任何评论数据!")
        else:
            print(f"总共加载了 {len(all_comments)} 条评论")
        
        return all_comments
    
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
                
                print(f"加载了 {len(data)} 条旅游订单数据")
            except Exception as e:
                print(f"读取旅游数据错误: {e}")
        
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
                
                print(f"加载了 {len(data)} 条结算数据")
            except Exception as e:
                print(f"读取结算数据错误: {e}")
        
        return data
    
    def get_attractions_list(self):
        tourism_data = self.load_tourism_data()
        
        attractions = Counter()
        for item in tourism_data:
            if 'TICKETGROUP_NAME' in item and item['TICKETGROUP_NAME']:
                name = str(item['TICKETGROUP_NAME'])
                if name and name != 'TICKETGROUP_NAME':
                    attractions[name] += 1
        
        result = [{'name': name, 'count': count} for name, count in attractions.most_common()]
        print(f"获取了 {len(result)} 个景点")
        return result
    
    def get_platforms_list(self):
        return ['美团', '携程', '去哪儿', '驴妈妈']


if __name__ == '__main__':
    loader = DataLoader()
    
    print("\n=== 测试数据加载 ===")
    
    comments = loader.load_all_comments_with_details()
    print(f"\n总评论数: {len(comments)}")
    
    if comments:
        print(f"\n样本评论:")
        for i, c in enumerate(comments[:5]):
            print(f"{i+1}. [{c['platform']}] {c['comment'][:50]}...")
    
    attractions = loader.get_attractions_list()
    print(f"\n热门景点数: {len(attractions)}")
    if attractions:
        print(f"前5个景点:")
        for a in attractions[:5]:
            print(f"  - {a['name']}: {a['count']}")
    
    platforms = loader.get_platforms_list()
    print(f"\n平台列表: {platforms}")
