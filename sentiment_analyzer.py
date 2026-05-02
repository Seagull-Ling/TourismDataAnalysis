from collections import Counter
import re
import os
import base64
from io import BytesIO

try:
    import jieba
    import jieba.analyse
    JIEBA_AVAILABLE = True
    print("jieba模块已加载")
except ImportError:
    JIEBA_AVAILABLE = False
    print("警告: jieba模块未安装，将使用简单分词方法")

try:
    from wordcloud import WordCloud
    WORDCLOUD_AVAILABLE = True
    print("wordcloud模块已加载")
except ImportError:
    WORDCLOUD_AVAILABLE = False
    print("警告: wordcloud模块未安装，词云功能将不可用")


class SentimentAnalyzer:
    def __init__(self):
        self.positive_words = set()
        self.negative_words = set()
        self.degree_words = {}
        self.not_words = set()
        
        self._load_sentiment_dictionary()
        
        if JIEBA_AVAILABLE:
            jieba.setLogLevel(jieba.logging.INFO)
    
    def _load_sentiment_dictionary(self):
        positive_base = [
            '好', '棒', '优秀', '不错', '喜欢', '爱', '开心', '快乐', '满意', '推荐',
            '好玩', '刺激', '美丽', '漂亮', '风景好', '空气好', '服务好', '热情',
            '划算', '便宜', '值得', '给力', '完美', '赞', '爽', '舒服', '惬意',
            '惊喜', '难忘', '怀念', '再来', '下次还来', '强烈推荐', '超级', '非常',
            '特别', '真的', '确实', '实在', '太', '超', '巨', '超级棒', '超级好玩',
            '美极了', '棒极了', '好极了', '太棒了', '太好了', '太好玩了', '太美了',
            '风景优美', '山清水秀', '空气清新', '天然氧吧', '服务周到', '热情好客',
            '性价比高', '物超所值', '不虚此行', '流连忘返', '回味无穷', '意犹未尽',
            '开心', '愉快', '欢乐', '喜悦', '兴奋', '激动', '满足', '幸福', '欣慰',
            '过瘾', '尽兴', '痛快', '精彩', '出色', '卓越', '杰出', '优秀', '优异',
            '完美', '绝佳', '绝妙', '极致', '巅峰', '一流', '顶级', '豪华', '奢华',
            '浪漫', '温馨', '舒适', '安逸', '悠闲', '自在', '放松', '解压', '治愈',
            '神奇', '奇妙', '梦幻', '仙境', '天堂', '世外桃源', '人间仙境', '美不胜收',
            '超赞', '安全', '完善', '齐全', '周到', '优惠', '多多', '十分', '挺',
            '比较', '第一次', '不错的', '可以的', '蛮好', '挺好', '很棒', '很好'
        ]
        
        negative_base = [
            '差', '坏', '烂', '垃圾', '坑', '骗', '贵', '不值', '失望', '不好',
            '糟糕', '差劲', '恶劣', '讨厌', '烦人', '无聊', '没意思', '后悔',
            '再也不来', '不会再来', '差评', '态度差', '服务差', '人多', '拥挤',
            '排队', '等太久', '没意思', '无聊透顶', '浪费钱', '浪费时间',
            '坑人', '骗人', '虚假', '忽悠', '套路', '坑爹', '坑妈', '坑死',
            '差极了', '太差了', '太坑了', '太烂了', '太垃圾了', '太失望了',
            '态度恶劣', '服务差劲', '环境差', '卫生差', '设施差', '破旧',
            '陈旧', '老化', '故障', '坏了', '不能用', '没用', '无效',
            '拥挤不堪', '人满为患', '人山人海', '摩肩接踵', '水泄不通',
            '后悔莫及', '悔不当初', '大失所望', '失望透顶', '心如死灰',
            '无聊至极', '索然无味', '味同嚼蜡', '枯燥乏味', '单调乏味',
            '贵得离谱', '天价', '暴利', '宰客', '坑钱', '骗钱', '抢钱',
            '态度冷漠', '冷淡', '不理不睬', '敷衍了事', '不耐烦', '嫌弃',
            '鄙视', '歧视', '不公平', '不公正', '不合理', '过分', '离谱',
            '二次收费', '雪糕', '10块', '抢钱', '索道', '态度像', '瞧不起',
            '寂寞', '没人', '特别少', '爬山', '玩个寂寞', '不如', '还不如',
            '完全就是', '等于', '花', '块钱', '问一下', '工作人员'
        ]
        
        degree_base = {
            '超': 2.0, '超级': 2.0, '非常': 1.8, '特别': 1.8, '极其': 2.0,
            '相当': 1.5, '很': 1.5, '太': 1.5, '真的': 1.3, '确实': 1.3,
            '实在': 1.3, '挺': 1.2, '比较': 1.2, '较为': 1.2, '有点': 0.8,
            '稍微': 0.8, '略微': 0.8, '不大': 0.6, '不太': 0.6, '不怎么': 0.5
        }
        
        not_base = ['不', '不是', '没有', '没', '无', '非', '未', '别', '不要', '无需']
        
        self.positive_words = set(positive_base)
        self.negative_words = set(negative_base)
        self.degree_words = degree_base
        self.not_words = set(not_base)
        
        print(f"情感词典加载完成: {len(self.positive_words)} 个正面词, {len(self.negative_words)} 个负面词")
    
    def _simple_tokenize(self, text):
        tokens = []
        i = 0
        while i < len(text):
            matched = False
            for length in range(4, 0, -1):
                if i + length <= len(text):
                    word = text[i:i+length]
                    if (word in self.positive_words or 
                        word in self.negative_words or 
                        word in self.degree_words or 
                        word in self.not_words):
                        tokens.append(word)
                        i += length
                        matched = True
                        break
            if not matched:
                tokens.append(text[i])
                i += 1
        return tokens
    
    def analyze_sentiment(self, text):
        if not text or not isinstance(text, str):
            return {'sentiment': 'neutral', 'score': 0.5, 'positive_score': 0, 'negative_score': 0}
        
        text = text.lower()
        
        if JIEBA_AVAILABLE:
            words = jieba.lcut(text)
        else:
            words = self._simple_tokenize(text)
        
        positive_score = 0
        negative_score = 0
        
        i = 0
        while i < len(words):
            word = words[i]
            
            if word in self.positive_words:
                score = 1.0
                
                j = i - 1
                while j >= 0 and j >= i - 3:
                    prev_word = words[j]
                    if prev_word in self.degree_words:
                        score *= self.degree_words[prev_word]
                    elif prev_word in self.not_words:
                        score *= -1
                    j -= 1
                
                positive_score += score
            
            elif word in self.negative_words:
                score = 1.0
                
                j = i - 1
                while j >= 0 and j >= i - 3:
                    prev_word = words[j]
                    if prev_word in self.degree_words:
                        score *= self.degree_words[prev_word]
                    elif prev_word in self.not_words:
                        score *= -1
                    j -= 1
                
                negative_score += score
            
            i += 1
        
        total_score = positive_score + negative_score
        
        if total_score == 0:
            sentiment = 'neutral'
            final_score = 0.5
        else:
            final_score = positive_score / total_score if total_score > 0 else 0.5
            
            if final_score > 0.6:
                sentiment = 'positive'
            elif final_score < 0.4:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
        
        return {
            'sentiment': sentiment,
            'score': final_score,
            'positive_score': positive_score,
            'negative_score': negative_score
        }
    
    def extract_keywords(self, text, topK=20):
        if not text or not isinstance(text, str):
            return []
        
        if JIEBA_AVAILABLE:
            keywords = jieba.analyse.extract_tags(text, topK=topK, withWeight=True)
            return [{'word': kw, 'weight': weight} for kw, weight in keywords]
        else:
            word_counts = Counter()
            for word in self.positive_words.union(self.negative_words):
                if word in text:
                    word_counts[word] = text.count(word)
            
            sorted_words = word_counts.most_common(topK)
            total = sum(c for w, c in sorted_words) if sorted_words else 1
            return [{'word': word, 'weight': count/total if total > 0 else 0} for word, count in sorted_words]
    
    def extract_keywords_from_comments(self, comments, topK=50):
        if not comments:
            return []
        
        all_text = ' '.join([c['comment'] if isinstance(c, dict) else str(c) for c in comments])
        return self.extract_keywords(all_text, topK=topK)
    
    def get_word_frequency(self, comments, topK=100):
        if not comments:
            return []
        
        all_words = []
        stop_words = set([
            '的', '了', '是', '在', '我', '有', '和', '就', '不', '人', '都', '一', '一个',
            '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好',
            '自己', '这', '那', '他', '她', '它', '们', '这个', '那个', '什么', '怎么',
            '为什么', '哪', '哪里', '谁', '多少', '几', '啊', '吧', '呢', '吗', '呀',
            '哦', '嗯', '哈', '哈哈', '嘿嘿', '呵呵', '但是', '不过', '然而', '其实',
            '因为', '所以', '如果', '虽然', '但是', '而且', '并且', '或者', '还是',
            '与', '及', '和', '跟', '同', '为', '给', '对', '向', '从', '往', '朝',
            '被', '把', '让', '给', '叫', '使', '令', '比', '像', '如', '似', '等',
            '等等', '之类', '什么的', '等等', '之', '的话', '的话', '啦', '喽', '咯'
        ])
        
        for comment in comments:
            text = comment['comment'] if isinstance(comment, dict) else str(comment)
            if JIEBA_AVAILABLE:
                words = jieba.lcut(text)
            else:
                words = self._simple_tokenize(text)
            for word in words:
                if len(word) > 1 and word not in stop_words and not word.isdigit():
                    all_words.append(word)
        
        word_counts = Counter(all_words)
        return [{'word': word, 'count': count} for word, count in word_counts.most_common(topK)]
    
    def analyze_sentiment_distribution(self, comments):
        if not comments:
            return {'positive': 0, 'negative': 0, 'neutral': 0, 'total': 0}
        
        sentiment_counts = {'positive': 0, 'negative': 0, 'neutral': 0}
        
        for comment in comments:
            text = comment['comment'] if isinstance(comment, dict) else str(comment)
            result = self.analyze_sentiment(text)
            sentiment_counts[result['sentiment']] += 1
        
        sentiment_counts['total'] = len(comments)
        print(f"情感分布分析完成: 正面={sentiment_counts['positive']}, 负面={sentiment_counts['negative']}, 中性={sentiment_counts['neutral']}")
        return sentiment_counts
    
    def analyze_platform_sentiment(self, comments_by_platform):
        platform_sentiment = {}
        
        for platform, comments in comments_by_platform.items():
            sentiment_dist = self.analyze_sentiment_distribution(comments)
            platform_sentiment[platform] = sentiment_dist
        
        return platform_sentiment
    
    def generate_wordcloud(self, comments, width=800, height=400, background_color='white'):
        if not WORDCLOUD_AVAILABLE:
            print("wordcloud模块不可用")
            return None
        
        if not comments:
            return None
        
        all_text = ' '.join([c['comment'] if isinstance(c, dict) else str(c) for c in comments])
        
        font_path = os.path.join(os.path.dirname(__file__), 'static', 'before', 'css', 'DISPLAY FREE TFB.ttf')
        if not os.path.exists(font_path):
            font_path = None
            print(f"字体文件不存在: {font_path}")
        
        try:
            wordcloud = WordCloud(
                width=width,
                height=height,
                background_color=background_color,
                font_path=font_path,
                max_words=100,
                max_font_size=100,
                random_state=42,
                collocations=False
            ).generate(all_text)
            
            buffer = BytesIO()
            wordcloud.to_image().save(buffer, format='PNG')
            buffer.seek(0)
            
            img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
            print("词云生成成功")
            return img_base64
        except Exception as e:
            print(f"词云生成错误: {e}")
            return None
    
    def get_hot_topics(self, comments, topK=10):
        attraction_keywords = [
            '石燕湖', '玻璃桥', '天空廊桥', '悬崖秋千', '丛林穿越', '空中漂流',
            '空中飞索', '赛龙舟', '动物表演', '民族歌舞', '篝火晚会', '密室逃脱',
            '亚热带森林乐园', '欢乐游乐场', '喊泉', '晃桥', '地下峡谷漂流',
            '真人CS', '金茂融景餐厅', '石燕湖晃桥', '黑龙潭地下峡谷漂流',
            '印象石燕湖篝火晚会', '天空玻璃桥', '飞索', '天空漂流', '龙舟',
            '游船摆渡', '观光车', '大门票', '长沙城表演', '拓展体验游',
            '玻璃栈道', '驴迹电子导览', '电子导游', '森林乐园', '观音庙',
            '风车节', '美食节', '泼水节', '电音节', '泡泡节', '捉泥鳅',
            '情景剧', '关公战长沙', '月亮节', '黄金周', '国庆节', '中秋节',
            '端午节', '清明节', '劳动节', '春节', '暑假', '寒假', '周末'
        ]
        
        attraction_counts = Counter()
        
        for comment in comments:
            text = comment['comment'] if isinstance(comment, dict) else str(comment)
            for attraction in attraction_keywords:
                if attraction in text:
                    attraction_counts[attraction] += 1
        
        result = [{'topic': topic, 'count': count} for topic, count in attraction_counts.most_common(topK)]
        print(f"热门话题分析完成: 找到 {len(result)} 个热门话题")
        return result
    
    def get_common_issues(self, comments, topK=10):
        issue_keywords = [
            '排队', '人多', '拥挤', '贵', '价格', '收费', '二次收费', '服务差',
            '态度差', '环境差', '卫生差', '设施差', '故障', '坏了', '不能用',
            '等待', '等太久', '堵车', '停车', '交通', '不方便', '远', '累',
            '无聊', '没意思', '不好玩', '不值', '失望', '后悔', '差评', '坑',
            '骗', '抢钱', '宰客', '套路', '忽悠', '虚假', '浪费', '太贵',
            '天价', '暴利', '冷漠', '冷淡', '不理不睬', '敷衍', '不耐烦'
        ]
        
        issue_counts = Counter()
        
        for comment in comments:
            text = comment['comment'] if isinstance(comment, dict) else str(comment)
            sentiment = self.analyze_sentiment(text)
            
            if sentiment['sentiment'] == 'negative':
                for issue in issue_keywords:
                    if issue in text:
                        issue_counts[issue] += 1
        
        result = [{'issue': issue, 'count': count} for issue, count in issue_counts.most_common(topK)]
        print(f"常见问题分析完成: 找到 {len(result)} 个常见问题")
        return result


def get_demo_sentiment_data():
    return {
        'sentiment_distribution': {
            'positive': 1280,
            'negative': 185,
            'neutral': 335,
            'total': 1800
        },
        'platform_sentiment': {
            '美团': {'positive': 520, 'negative': 75, 'neutral': 135, 'total': 730},
            '携程': {'positive': 320, 'negative': 45, 'neutral': 85, 'total': 450},
            '去哪儿': {'positive': 240, 'negative': 35, 'neutral': 65, 'total': 340},
            '驴妈妈': {'positive': 200, 'negative': 30, 'neutral': 50, 'total': 280}
        },
        'hot_topics': [
            {'topic': '玻璃桥', 'count': 456},
            {'topic': '悬崖秋千', 'count': 378},
            {'topic': '丛林穿越', 'count': 312},
            {'topic': '空中漂流', 'count': 265},
            {'topic': '赛龙舟', 'count': 198},
            {'topic': '喊泉', 'count': 156},
            {'topic': '晃桥', 'count': 134},
            {'topic': '篝火晚会', 'count': 112},
            {'topic': '动物表演', 'count': 98},
            {'topic': '密室逃脱', 'count': 76}
        ],
        'common_issues': [
            {'issue': '排队时间长', 'count': 89},
            {'issue': '价格偏高', 'count': 67},
            {'issue': '人太多拥挤', 'count': 54},
            {'issue': '二次收费', 'count': 43},
            {'issue': '服务态度差', 'count': 32},
            {'issue': '设施陈旧', 'count': 25},
            {'issue': '停车不方便', 'count': 21},
            {'issue': '等待时间长', 'count': 18},
            {'issue': '环境不够好', 'count': 15},
            {'issue': '性价比低', 'count': 12}
        ],
        'keywords': [
            {'word': '好玩', 'weight': 0.15},
            {'word': '刺激', 'weight': 0.12},
            {'word': '风景', 'weight': 0.10},
            {'word': '推荐', 'weight': 0.08},
            {'word': '开心', 'weight': 0.07},
            {'word': '值得', 'weight': 0.06},
            {'word': '漂亮', 'weight': 0.05},
            {'word': '服务', 'weight': 0.04},
            {'word': '性价比', 'weight': 0.04},
            {'word': '环境', 'weight': 0.03}
        ],
        'wordcloud': None
    }


if __name__ == '__main__':
    from data_loader import DataLoader
    
    loader = DataLoader()
    analyzer = SentimentAnalyzer()
    
    print("\n=== 测试情感分析 ===")
    
    comments = loader.load_all_comments_with_details()
    print(f"\n总评论数: {len(comments)}")
    
    if comments:
        sample_comment = comments[0]
        print(f"\n样本评论: {sample_comment['comment']}")
        result = analyzer.analyze_sentiment(sample_comment['comment'])
        print(f"情感分析结果: {result}")
        
        print("\n=== 情感分布 ===")
        sentiment_dist = analyzer.analyze_sentiment_distribution(comments)
        print(sentiment_dist)
        
        print("\n=== 关键词提取 ===")
        keywords = analyzer.extract_keywords_from_comments(comments[:100], topK=10)
        for kw in keywords:
            print(f"{kw['word']}: {kw['weight']}")
        
        print("\n=== 热门景点 ===")
        hot_topics = analyzer.get_hot_topics(comments, topK=10)
        for topic in hot_topics:
            print(f"{topic['topic']}: {topic['count']}")
        
        print("\n=== 常见问题 ===")
        common_issues = analyzer.get_common_issues(comments, topK=10)
        for issue in common_issues:
            print(f"{issue['issue']}: {issue['count']}")
