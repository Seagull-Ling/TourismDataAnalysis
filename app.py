from flask import Flask, render_template, jsonify, request
import xlrd
import xlwt
from collections import Counter
import pandas as pd
import json

from data_loader import DataLoader
from sentiment_analyzer import SentimentAnalyzer, get_demo_sentiment_data
from trend_analyzer import TrendAnalyzer, get_demo_trend_data
from recommendation_engine import RecommendationEngine, get_demo_recommendation_data

app = Flask(__name__)

data_loader = DataLoader()
sentiment_analyzer = SentimentAnalyzer()
trend_analyzer = TrendAnalyzer(data_loader)
recommendation_engine = None

def get_recommendation_engine():
    global recommendation_engine
    if recommendation_engine is None:
        recommendation_engine = RecommendationEngine(data_loader)
    return recommendation_engine


@app.route('/')
def index():
    return render_template("index.html")


@app.route('/index')
def home():
    return index()


@app.route('/sentiment')
def sentiment():
    return render_template("sentiment_analysis.html")


@app.route('/trend')
def trend():
    return render_template("trend_analysis.html")


@app.route('/recommendation')
def recommendation():
    return render_template("recommendation.html")


@app.route('/aaa')
def aaa():
    return render_template("index2.html")


@app.route('/bbb')
def bbb():
    return render_template("index3.html")


@app.route('/ccc')
def ccc():
    return render_template("bigdata.html")


@app.route('/ddd')
def ddd():
    return render_template("survey.html")


@app.route('/test')
def test():
    workBook1 = xlrd.open_workbook('templates\\xls\\团队结算明细.xls')
    sheet1 = workBook1.sheets()[0]

    aa = Counter(sheet1.col_values(4))
    moduleName = []
    moduleName = sorted(set(aa))

    otherTotal = 0
    cateringTotal = 0
    ticketTotal = 0
    hotelTotal = 0
    meetingTotal = 0
    trainingTotal = 0
    guidTotal = 0
    partyTotal = 0

    list = []
    sheet1_nrows = sheet1.nrows
    for i in range(sheet1_nrows):
        if sheet1.row_values(i)[4] == 'catering':
            cateringTotal += sheet1.row_values(i)[6]
        if sheet1.row_values(i)[4] == 'guid':
            guidTotal += sheet1.row_values(i)[6]
        if sheet1.row_values(i)[4] == 'ticket':
            ticketTotal += sheet1.row_values(i)[6]
        if sheet1.row_values(i)[4] == 'hotel':
            hotelTotal += sheet1.row_values(i)[6]
        if sheet1.row_values(i)[4] == 'meeting':
            meetingTotal += sheet1.row_values(i)[6]
        if sheet1.row_values(i)[4] == 'other':
            otherTotal += sheet1.row_values(i)[6]
        if sheet1.row_values(i)[4] == 'party':
            partyTotal += sheet1.row_values(i)[6]
        if sheet1.row_values(i)[4] == 'training':
            trainingTotal += sheet1.row_values(i)[6]

    lastNamedict=[]
    bb(lastNamedict)

    province=[]
    nums=[]
    map(province,nums)

    return render_template("test.html", moduleName=moduleName, cateringTotal=cateringTotal,
                           guidTotal=guidTotal,
                           ticketTotal=ticketTotal, hotelTotal=hotelTotal, meetingTotal=meetingTotal,
                           otherTotal=otherTotal, partyTotal=partyTotal, trainingTotal=trainingTotal,
                           lastNamedict=lastNamedict,
                           province=province,nums=nums)


@app.route('/a')
def a():
    province = []
    nums = []
    map(province, nums)
    return render_template("a.html",province=province,nums=nums)


@app.route('/b')
def b():
    natu=[]
    num=[]
    naturePerson(natu,num)
    return render_template("b.html",natu=natu,num=num)


@app.route('/test2')
def test2():
    return render_template("test2.html")


@app.route('/test3')
def test3():
    return render_template("test3.html")


@app.route('/test33')
def test33():
    return render_template("test33.html")


@app.route('/test4')
def test4():
    return render_template("test4.html")


@app.route('/d')
def d():
    img_path = '/static/before/images/bg.png'
    img_stream = return_img_stream(img_path)
    return render_template('d.html',
                           img_stream=img_stream)


@app.route('/api/sentiment/overview')
def api_sentiment_overview():
    try:
        print("=== 情感分析API被调用 ===")
        comments = data_loader.load_all_comments_with_details()
        print(f"加载了 {len(comments)} 条评论")
        
        if not comments:
            print("使用演示情感数据")
            demo_data = get_demo_sentiment_data()
            return jsonify({
                'success': True,
                'is_demo': True,
                **demo_data
            })
        
        sentiment_distribution = sentiment_analyzer.analyze_sentiment_distribution(comments)
        print(f"情感分布: {sentiment_distribution}")
        
        comments_by_platform = {}
        platforms = data_loader.get_platforms_list()
        for platform in platforms:
            platform_comments = [c for c in comments if c.get('platform') == platform]
            if platform_comments:
                comments_by_platform[platform] = platform_comments
        
        platform_sentiment = sentiment_analyzer.analyze_platform_sentiment(comments_by_platform)
        print(f"平台情感: {platform_sentiment}")
        
        hot_topics = sentiment_analyzer.get_hot_topics(comments, topK=10)
        print(f"热门话题: {hot_topics}")
        
        common_issues = sentiment_analyzer.get_common_issues(comments, topK=10)
        print(f"常见问题: {common_issues}")
        
        keywords = sentiment_analyzer.extract_keywords_from_comments(comments, topK=20)
        print(f"关键词: {keywords[:5] if keywords else '无'}")
        
        wordcloud = None
        try:
            wordcloud = sentiment_analyzer.generate_wordcloud(comments)
        except Exception as e:
            print(f"词云生成错误: {e}")
        
        response_data = {
            'success': True,
            'is_demo': False,
            'sentiment_distribution': sentiment_distribution,
            'platform_sentiment': platform_sentiment,
            'hot_topics': hot_topics,
            'common_issues': common_issues,
            'keywords': keywords,
            'wordcloud': wordcloud
        }
        
        print(f"返回数据: sentiment_distribution has data = {sentiment_distribution['total'] > 0}")
        print(f"返回数据: hot_topics count = {len(hot_topics)}")
        print(f"返回数据: common_issues count = {len(common_issues)}")
        
        if sentiment_distribution['total'] == 0 or not hot_topics:
            print("实际数据为空，使用演示数据")
            demo_data = get_demo_sentiment_data()
            return jsonify({
                'success': True,
                'is_demo': True,
                **demo_data
            })
        
        return jsonify(response_data)
    except Exception as e:
        print(f"情感分析API错误: {e}")
        import traceback
        traceback.print_exc()
        demo_data = get_demo_sentiment_data()
        return jsonify({
            'success': True,
            'is_demo': True,
            **demo_data
        })


@app.route('/api/trend/overview')
def api_trend_overview():
    try:
        print("=== 趋势分析API被调用 ===")
        
        monthly_trend = trend_analyzer.analyze_monthly_trend()
        quarterly_trend = trend_analyzer.analyze_quarterly_trend()
        seasonal_pattern = trend_analyzer.analyze_seasonal_pattern()
        weekday_distribution = trend_analyzer.analyze_weekday_distribution()
        attraction_popularity = trend_analyzer.analyze_attraction_popularity()
        holiday_effect = trend_analyzer.analyze_holiday_effect()
        consumption_trend = trend_analyzer.analyze_consumption_trend()
        summary = trend_analyzer.get_trend_summary()
        
        monthly_count = sum(item['count'] for item in monthly_trend)
        print(f"月度趋势总记录数: {monthly_count}")
        
        if monthly_count == 0 or not attraction_popularity:
            print("实际趋势数据为空，使用演示数据")
            demo_data = get_demo_trend_data()
            return jsonify({
                'success': True,
                'is_demo': True,
                **demo_data
            })
        
        return jsonify({
            'success': True,
            'is_demo': False,
            'monthly_trend': monthly_trend,
            'quarterly_trend': quarterly_trend,
            'seasonal_pattern': seasonal_pattern,
            'weekday_distribution': weekday_distribution,
            'attraction_popularity': attraction_popularity,
            'holiday_effect': holiday_effect,
            'consumption_trend': consumption_trend,
            'summary': summary
        })
    except Exception as e:
        print(f"趋势分析API错误: {e}")
        import traceback
        traceback.print_exc()
        demo_data = get_demo_trend_data()
        return jsonify({
            'success': True,
            'is_demo': True,
            **demo_data
        })


@app.route('/api/recommend/init')
def api_recommend_init():
    try:
        print("=== 推荐引擎初始化API被调用 ===")
        engine = get_recommendation_engine()
        
        attractions = engine.get_all_attractions()
        tags = engine.get_all_tags()
        popular = engine.get_popular_recommendations(top_k=10)
        
        print(f"景点数量: {len(attractions)}")
        print(f"标签数量: {len(tags)}")
        
        if not attractions:
            print("使用演示推荐数据")
            demo_data = get_demo_recommendation_data()
            return jsonify({
                'success': True,
                'is_demo': True,
                **demo_data
            })
        
        return jsonify({
            'success': True,
            'is_demo': False,
            'attractions': attractions,
            'tags': tags,
            'popular': popular
        })
    except Exception as e:
        print(f"推荐引擎初始化API错误: {e}")
        import traceback
        traceback.print_exc()
        demo_data = get_demo_recommendation_data()
        return jsonify({
            'success': True,
            'is_demo': True,
            **demo_data
        })


@app.route('/api/recommend/similar')
def api_recommend_similar():
    try:
        attraction_name = request.args.get('attraction', '')
        print(f"=== 相似景点推荐API被调用: {attraction_name} ===")
        
        if not attraction_name:
            return jsonify({
                'success': False,
                'error': '请提供景点名称'
            })
        
        engine = get_recommendation_engine()
        recommendations = engine.recommend_similar_attractions(attraction_name, top_k=5)
        
        print(f"推荐结果数量: {len(recommendations)}")
        
        return jsonify({
            'success': True,
            'attraction': attraction_name,
            'recommendations': recommendations
        })
    except Exception as e:
        print(f"相似推荐API错误: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        })


@app.route('/api/recommend/by_tags')
def api_recommend_by_tags():
    try:
        tags_str = request.args.get('tags', '[]')
        print(f"=== 标签推荐API被调用: {tags_str} ===")
        
        tags = json.loads(tags_str)
        
        if not tags:
            return jsonify({
                'success': False,
                'error': '请提供标签'
            })
        
        engine = get_recommendation_engine()
        recommendations = engine.recommend_by_tags(tags, top_k=10)
        
        print(f"标签推荐结果数量: {len(recommendations)}")
        
        return jsonify({
            'success': True,
            'tags': tags,
            'recommendations': recommendations
        })
    except Exception as e:
        print(f"标签推荐API错误: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        })


@app.route('/api/recommend/route')
def api_recommend_route():
    try:
        preferences_str = request.args.get('preferences', '[]')
        preferences = json.loads(preferences_str)
        duration = request.args.get('duration', '1天')
        
        print(f"=== 路线推荐API被调用: preferences={preferences}, duration={duration} ===")
        
        if not preferences:
            return jsonify({
                'success': False,
                'error': '请提供偏好标签'
            })
        
        engine = get_recommendation_engine()
        route = engine.recommend_route(preferences, duration=duration)
        
        return jsonify({
            'success': True,
            **route
        })
    except Exception as e:
        print(f"路线推荐API错误: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        })


def return_img_stream(img_local_path):
    import base64
    img_stream = ''
    with open(img_local_path, 'r') as img_f:
        img_stream = img_f.read()
        img_stream = base64.b64encode(img_stream)
    return img_stream


def naturePerson(natu,num):
    wb = xlrd.open_workbook("templates/xls/团队预定订单旅游板块明细数据.xls")
    ws = wb.sheet_by_index(0)
    total_list = []
    for row in range(ws.nrows):
        row_list = ws.row_values(row)
        total_list.append(row_list)

    namedict = {}
    for items in total_list:
        if items[1] == None or items[1] == "TICKETGROUP_NAME":
            continue
        else:
            if items[1] in namedict.keys():
                namedict[items[1]] += items[3]
            else:
                namedict.setdefault(items[1], items[3])

    sortNamedict = sorted(namedict.items(), key=lambda namedict: namedict[1], reverse=True)

    lastNamedict = []
    for i in range(30):
        lastNamedict.append(sortNamedict[i])

    for i in lastNamedict:
        natu.append(i[0])
        num.append(i[1])


def bb(lastNamedict):
   wb = xlrd.open_workbook("templates/xls/aaa.xls")
   ws = wb.sheet_by_index(0)
   total_list = []
   for row in range(ws.nrows):
      row_list = ws.row_values(row)
      total_list.append(row_list)

   namedict = {}
   for items in total_list:
      if items[5] == None or items[5] == "AGENT_ACCOUNTNAME":
         continue
      else:
         if items[5] in namedict.keys():
            namedict[items[5]] += items[8]
         else:
            namedict.setdefault(items[5], items[8])

   sortNamedict = sorted(namedict.items(), key=lambda namedict: namedict[1], reverse=True)

   for i in range(30):
      lastNamedict.append(sortNamedict[i])


def map(province,nums):
    work = xlrd.open_workbook('templates/xls/地图.xls')
    sheet = work.sheets()[0]
    data = sheet.col_values(0)
    tem = Counter(data)
    fidata = sorted(tem.items(), key=lambda tem: tem[1], reverse=True)

    for i in fidata:
        province.append(i[0])
        nums.append(i[1])


if __name__ == '__main__':
    print("\n" + "="*60)
    print("旅游数据分析平台 - 智能分析模块已集成")
    print("="*60)
    print("\n可用功能:")
    print("  1. 评论情感分析系统 - /sentiment")
    print("  2. 客流趋势分析系统 - /trend")
    print("  3. 智能推荐引擎 - /recommendation")
    print("\n启动服务器...")
    app.run(debug=True, host='0.0.0.0', port=5000)
