from collections import Counter, defaultdict
import math
import os

try:
    import jieba
    import jieba.analyse
    JIEBA_AVAILABLE = True
except ImportError:
    JIEBA_AVAILABLE = False
    print("警告: jieba模块未安装，推荐功能将使用简化模式")


class RecommendationEngine:
    def __init__(self, data_loader=None):
        self.data_loader = data_loader
        self.attraction_data = None
        self.comment_data = None
        self.attraction_keywords = {}
        self.attraction_tags = {}
        self.tag_attractions = defaultdict(list)
        
        self._initialize()
    
    def _initialize(self):
        if self.data_loader is None:
            from data_loader import DataLoader
            self.data_loader = DataLoader()
        
        self.attraction_data = self.data_loader.get_attractions_list()
        self.comment_data = self.data_loader.load_all_comments_with_details()
        
        self._build_attraction_profile()
        self._build_tag_index()
    
    def _build_attraction_profile(self):
        attraction_comments = defaultdict(list)
        
        attraction_keywords_list = [
            '石燕湖', '玻璃桥', '天空廊桥', '悬崖秋千', '丛林穿越', '空中漂流',
            '空中飞索', '赛龙舟', '动物表演', '民族歌舞', '篝火晚会', '密室逃脱',
            '亚热带森林乐园', '欢乐游乐场', '喊泉', '晃桥', '地下峡谷漂流',
            '真人CS', '金茂融景餐厅', '石燕湖晃桥', '黑龙潭地下峡谷漂流',
            '印象石燕湖篝火晚会', '天空玻璃桥', '丛林穿越', '空中飞索', '悬崖秋千',
            '游船摆渡', '观光车', '大门票', '长沙城表演', '妇女节半价票',
            '拓展体验游', '飞索', '天空漂流', '龙舟', '喊泉', '玻璃栈道',
            '驴迹电子导览', '电子导游', '森林乐园', '观音庙', '风车节',
            '美食节', '泼水节', '电音节', '泡泡节', '捉泥鳅', '情景剧',
            '关公战长沙', '月亮节', '黄金周', '国庆节', '中秋节', '端午节',
            '清明节', '劳动节', '春节', '暑假', '寒假', '周末', '工作日'
        ]
        
        for comment in self.comment_data:
            text = comment['comment']
            for attraction in attraction_keywords_list:
                if attraction in text:
                    attraction_comments[attraction].append(text)
        
        for attraction in attraction_keywords_list:
            comments = attraction_comments.get(attraction, [])
            if comments:
                all_text = ' '.join(comments)
                
                if JIEBA_AVAILABLE:
                    keywords = jieba.analyse.extract_tags(all_text, topK=30, withWeight=True)
                    keyword_list = [{'word': kw, 'weight': weight} for kw, weight in keywords]
                else:
                    keyword_list = self._simple_extract_keywords(all_text, topK=30)
                
                self.attraction_keywords[attraction] = {
                    'keywords': keyword_list,
                    'comment_count': len(comments),
                    'comments': comments[:10]
                }
                
                tags = self._extract_tags_from_comments(comments)
                self.attraction_tags[attraction] = tags
                
                for tag in tags:
                    self.tag_attractions[tag].append(attraction)
    
    def _simple_extract_keywords(self, text, topK=30):
        tag_candidates = [
            '刺激', '惊险', '好玩', '有趣', '美丽', '风景好', '空气好', '服务好',
            '划算', '便宜', '值得', '推荐', '适合家庭', '适合情侣', '适合朋友',
            '适合老人', '适合小孩', '适合团建', '适合放松', '适合拍照',
            '网红打卡', '避暑', '天然氧吧', '山水风光', '人文景观',
            '游乐设施', '表演', '美食', '住宿', '交通方便', '停车方便',
            '需要排队', '人多', '价格高', '二次收费', '设施陈旧'
        ]
        
        found = []
        for tag in tag_candidates:
            if tag in text:
                found.append({'word': tag, 'weight': text.count(tag) / len(text) * 100})
        
        found.sort(key=lambda x: x['weight'], reverse=True)
        return found[:topK]
    
    def _extract_tags_from_comments(self, comments):
        tag_candidates = [
            '刺激', '惊险', '好玩', '有趣', '美丽', '风景好', '空气好', '服务好',
            '划算', '便宜', '值得', '推荐', '适合家庭', '适合情侣', '适合朋友',
            '适合老人', '适合小孩', '适合团建', '适合放松', '适合拍照',
            '网红打卡', '避暑', '天然氧吧', '山水风光', '人文景观',
            '游乐设施', '表演', '美食', '住宿', '交通方便', '停车方便',
            '需要排队', '人多', '价格高', '二次收费', '设施陈旧'
        ]
        
        found_tags = set()
        all_text = ' '.join(comments)
        
        for tag in tag_candidates:
            if tag in all_text:
                found_tags.add(tag)
        
        return list(found_tags)
    
    def calculate_similarity(self, attraction1, attraction2):
        keywords1 = self.attraction_keywords.get(attraction1, {}).get('keywords', [])
        keywords2 = self.attraction_keywords.get(attraction2, {}).get('keywords', [])
        
        if not keywords1 or not keywords2:
            return 0.0
        
        kw_dict1 = {kw['word']: kw['weight'] for kw in keywords1}
        kw_dict2 = {kw['word']: kw['weight'] for kw in keywords2}
        
        all_words = set(kw_dict1.keys()).union(set(kw_dict2.keys()))
        
        vector1 = [kw_dict1.get(word, 0) for word in all_words]
        vector2 = [kw_dict2.get(word, 0) for word in all_words]
        
        dot_product = sum(v1 * v2 for v1, v2 in zip(vector1, vector2))
        magnitude1 = math.sqrt(sum(v ** 2 for v in vector1))
        magnitude2 = math.sqrt(sum(v ** 2 for v in vector2))
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        
        cosine_similarity = dot_product / (magnitude1 * magnitude2)
        
        tags1 = set(self.attraction_tags.get(attraction1, []))
        tags2 = set(self.attraction_tags.get(attraction2, []))
        
        if tags1 and tags2:
            tag_similarity = len(tags1.intersection(tags2)) / len(tags1.union(tags2))
        else:
            tag_similarity = 0.0
        
        combined_similarity = cosine_similarity * 0.6 + tag_similarity * 0.4
        
        return combined_similarity
    
    def recommend_similar_attractions(self, attraction_name, top_k=5):
        if attraction_name not in self.attraction_keywords:
            return []
        
        similarities = []
        
        for other_attraction in self.attraction_keywords:
            if other_attraction != attraction_name:
                similarity = self.calculate_similarity(attraction_name, other_attraction)
                if similarity > 0:
                    similarities.append({
                        'name': other_attraction,
                        'similarity': similarity,
                        'tags': self.attraction_tags.get(other_attraction, []),
                        'comment_count': self.attraction_keywords.get(other_attraction, {}).get('comment_count', 0)
                    })
        
        similarities.sort(key=lambda x: x['similarity'], reverse=True)
        
        return similarities[:top_k]
    
    def recommend_by_tags(self, user_tags, top_k=10):
        if not user_tags:
            return []
        
        user_tag_set = set(user_tags)
        
        attraction_scores = []
        
        for attraction, tags in self.attraction_tags.items():
            if not tags:
                continue
            
            tag_set = set(tags)
            match_count = len(user_tag_set.intersection(tag_set))
            
            if match_count > 0:
                score = match_count / len(user_tag_set)
                
                attraction_scores.append({
                    'name': attraction,
                    'score': score,
                    'matched_tags': list(user_tag_set.intersection(tag_set)),
                    'all_tags': tags,
                    'comment_count': self.attraction_keywords.get(attraction, {}).get('comment_count', 0)
                })
        
        attraction_scores.sort(key=lambda x: x['score'], reverse=True)
        
        return attraction_scores[:top_k]
    
    def recommend_route(self, user_preferences, duration='1天'):
        recommended_attractions = self.recommend_by_tags(user_preferences, top_k=15)
        
        if not recommended_attractions:
            return {
                'duration': duration,
                'route': [],
                'message': '没有找到符合您偏好的景点'
            }
        
        route = []
        
        if duration == '1天':
            selected = recommended_attractions[:5]
            route = [
                {
                    'time': '09:00 - 10:30',
                    'activity': selected[0]['name'] if len(selected) > 0 else '景点1',
                    'description': '开始一天的旅程，体验核心景点',
                    'tags': selected[0]['all_tags'] if len(selected) > 0 else []
                },
                {
                    'time': '10:45 - 12:00',
                    'activity': selected[1]['name'] if len(selected) > 1 else '景点2',
                    'description': '体验刺激或休闲项目',
                    'tags': selected[1]['all_tags'] if len(selected) > 1 else []
                },
                {
                    'time': '12:00 - 13:30',
                    'activity': '午餐休息',
                    'description': '在景区餐厅享用美食',
                    'tags': ['美食', '休息']
                },
                {
                    'time': '13:30 - 15:00',
                    'activity': selected[2]['name'] if len(selected) > 2 else '景点3',
                    'description': '下午继续体验精彩项目',
                    'tags': selected[2]['all_tags'] if len(selected) > 2 else []
                },
                {
                    'time': '15:15 - 16:30',
                    'activity': selected[3]['name'] if len(selected) > 3 else '景点4',
                    'description': '欣赏风景或观看表演',
                    'tags': selected[3]['all_tags'] if len(selected) > 3 else []
                },
                {
                    'time': '16:45 - 17:30',
                    'activity': selected[4]['name'] if len(selected) > 4 else '景点5',
                    'description': '结束前的最后一个精彩项目',
                    'tags': selected[4]['all_tags'] if len(selected) > 4 else []
                }
            ]
        
        elif duration == '2天':
            selected = recommended_attractions[:8]
            route = [
                {
                    'day': '第一天',
                    'activities': [
                        {
                            'time': '09:00 - 10:30',
                            'activity': selected[0]['name'] if len(selected) > 0 else '景点1',
                            'description': '抵达景区，开始第一天旅程',
                            'tags': selected[0]['all_tags'] if len(selected) > 0 else []
                        },
                        {
                            'time': '10:45 - 12:00',
                            'activity': selected[1]['name'] if len(selected) > 1 else '景点2',
                            'description': '体验核心项目',
                            'tags': selected[1]['all_tags'] if len(selected) > 1 else []
                        },
                        {
                            'time': '12:00 - 13:30',
                            'activity': '午餐休息',
                            'description': '享用景区美食',
                            'tags': ['美食', '休息']
                        },
                        {
                            'time': '13:30 - 15:00',
                            'activity': selected[2]['name'] if len(selected) > 2 else '景点3',
                            'description': '下午继续游玩',
                            'tags': selected[2]['all_tags'] if len(selected) > 2 else []
                        },
                        {
                            'time': '15:15 - 17:00',
                            'activity': selected[3]['name'] if len(selected) > 3 else '景点4',
                            'description': '欣赏傍晚风景',
                            'tags': selected[3]['all_tags'] if len(selected) > 3 else []
                        },
                        {
                            'time': '19:00 - 21:00',
                            'activity': '篝火晚会/夜场活动',
                            'description': '体验夜间精彩活动',
                            'tags': ['夜景', '表演', '热闹']
                        }
                    ]
                },
                {
                    'day': '第二天',
                    'activities': [
                        {
                            'time': '09:00 - 10:30',
                            'activity': selected[4]['name'] if len(selected) > 4 else '景点5',
                            'description': '第二天新的体验',
                            'tags': selected[4]['all_tags'] if len(selected) > 4 else []
                        },
                        {
                            'time': '10:45 - 12:00',
                            'activity': selected[5]['name'] if len(selected) > 5 else '景点6',
                            'description': '体验更多精彩项目',
                            'tags': selected[5]['all_tags'] if len(selected) > 5 else []
                        },
                        {
                            'time': '12:00 - 13:30',
                            'activity': '午餐休息',
                            'description': '享受悠闲午餐时光',
                            'tags': ['美食', '休息']
                        },
                        {
                            'time': '13:30 - 15:00',
                            'activity': selected[6]['name'] if len(selected) > 6 else '景点7',
                            'description': '下午休闲时光',
                            'tags': selected[6]['all_tags'] if len(selected) > 6 else []
                        },
                        {
                            'time': '15:15 - 16:30',
                            'activity': selected[7]['name'] if len(selected) > 7 else '景点8',
                            'description': '结束愉快的两天旅程',
                            'tags': selected[7]['all_tags'] if len(selected) > 7 else []
                        }
                    ]
                }
            ]
        
        return {
            'duration': duration,
            'route': route,
            'total_attractions': len(recommended_attractions),
            'user_preferences': user_preferences
        }
    
    def get_all_attractions(self):
        return [
            {
                'name': name,
                'tags': self.attraction_tags.get(name, []),
                'comment_count': self.attraction_keywords.get(name, {}).get('comment_count', 0),
                'keywords': self.attraction_keywords.get(name, {}).get('keywords', [])[:10]
            }
            for name in self.attraction_keywords
        ]
    
    def get_all_tags(self):
        all_tags = set()
        for tags in self.attraction_tags.values():
            all_tags.update(tags)
        return list(all_tags)
    
    def get_popular_recommendations(self, top_k=10):
        attraction_popularity = []
        
        for name, data in self.attraction_keywords.items():
            attraction_popularity.append({
                'name': name,
                'comment_count': data.get('comment_count', 0),
                'tags': self.attraction_tags.get(name, []),
                'keywords': data.get('keywords', [])[:5]
            })
        
        attraction_popularity.sort(key=lambda x: x['comment_count'], reverse=True)
        
        return attraction_popularity[:top_k]


if __name__ == '__main__':
    engine = RecommendationEngine()
    
    print("=== 测试推荐引擎 ===")
    
    print("\n=== 所有景点 ===")
    attractions = engine.get_all_attractions()
    for attr in attractions[:10]:
        print(f"{attr['name']} - 评论数: {attr['comment_count']}, 标签: {attr['tags'][:5]}")
    
    print("\n=== 所有标签 ===")
    tags = engine.get_all_tags()
    print(f"共有 {len(tags)} 个标签: {tags}")
    
    print("\n=== 相似景点推荐 ===")
    test_attraction = '玻璃桥'
    similar = engine.recommend_similar_attractions(test_attraction, top_k=5)
    print(f"与 '{test_attraction}' 相似的景点:")
    for item in similar:
        print(f"  {item['name']} - 相似度: {item['similarity']:.2f}, 标签: {item['tags'][:3]}")
    
    print("\n=== 基于标签推荐 ===")
    user_tags = ['刺激', '好玩', '风景好', '适合家庭']
    recommended = engine.recommend_by_tags(user_tags, top_k=5)
    print(f"偏好标签: {user_tags}")
    for item in recommended:
        print(f"  {item['name']} - 匹配度: {item['score']:.2f}, 匹配标签: {item['matched_tags']}")
    
    print("\n=== 路线推荐 ===")
    route = engine.recommend_route(['刺激', '好玩', '风景好'], duration='1天')
    print(f"路线时长: {route['duration']}")
    for item in route['route']:
        print(f"  {item['time']}: {item['activity']} - {item['description']}")
    
    print("\n=== 热门推荐 ===")
    popular = engine.get_popular_recommendations(top_k=5)
    print("最热门的景点:")
    for item in popular:
        print(f"  {item['name']} - 评论数: {item['comment_count']}")
