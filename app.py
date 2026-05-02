from flask import Flask, render_template, jsonify, request, send_file, session, make_response
from functools import wraps
import os
import json
from datetime import datetime
from data_service import data_service
from export_service import export_service
from i18n import get_translation, translations

app = Flask(__name__)
app.secret_key = 'tourism_data_analysis_secret_key_2024'

DEFAULT_LANG = 'zh'
DEFAULT_THEME = 'dark'

@app.context_processor
def inject_global_vars():
    return {
        'now': datetime.now,
        'datetime': datetime,
    }

def get_preferences():
    lang = request.cookies.get('lang', session.get('lang', DEFAULT_LANG))
    theme = request.cookies.get('theme', session.get('theme', DEFAULT_THEME))
    return lang, theme

@app.route('/')
def index():
    lang, theme = get_preferences()
    i18n = get_translation(lang)
    resp = make_response(render_template("index.html", i18n=i18n, lang=lang, theme=theme))
    resp.set_cookie('lang', lang, max_age=30*24*60*60)
    resp.set_cookie('theme', theme, max_age=30*24*60*60)
    return resp

@app.route('/index')
def home():
    return index()

@app.route('/lang/<lang_code>')
def set_language(lang_code):
    if lang_code in translations:
        session['lang'] = lang_code
        referrer = request.referrer or '/'
        resp = make_response(jsonify({'success': True, 'lang': lang_code}))
        resp.set_cookie('lang', lang_code, max_age=30*24*60*60)
        return resp
    return jsonify({'success': False, 'error': 'Invalid language code'})

@app.route('/theme/<theme_name>')
def set_theme(theme_name):
    if theme_name in ['light', 'dark']:
        session['theme'] = theme_name
        resp = make_response(jsonify({'success': True, 'theme': theme_name}))
        resp.set_cookie('theme', theme_name, max_age=30*24*60*60)
        return resp
    return jsonify({'success': False, 'error': 'Invalid theme name'})

@app.route('/api/translations/<lang>')
def get_translations_api(lang):
    return jsonify(get_translation(lang))

@app.route('/dashboard')
def dashboard():
    lang, theme = get_preferences()
    i18n = get_translation(lang)
    return render_template("dashboard.html", i18n=i18n, lang=lang, theme=theme)

@app.route('/export')
def export_page():
    lang, theme = get_preferences()
    i18n = get_translation(lang)
    return render_template("export.html", i18n=i18n, lang=lang, theme=theme)

@app.route('/api/dashboard/metrics')
def api_dashboard_metrics():
    filters = request.args.to_dict()
    metrics = data_service.get_dashboard_metrics()
    return jsonify(metrics)

@app.route('/api/dashboard/trend')
def api_dashboard_trend():
    days = int(request.args.get('days', 30))
    trend = data_service.get_trend_data(days)
    return jsonify(trend)

@app.route('/api/dashboard/comments')
def api_dashboard_comments():
    platform = request.args.get('platform')
    analysis = data_service.get_comment_analysis(platform)
    return jsonify(analysis)

@app.route('/api/dashboard/platforms')
def api_dashboard_platforms():
    comparison = data_service.get_platform_comparison()
    return jsonify(comparison)

@app.route('/api/dashboard/settlement')
def api_dashboard_settlement():
    settlement = data_service.get_settlement_data()
    return jsonify(settlement)

@app.route('/api/dashboard/tourism')
def api_dashboard_tourism():
    tourism = data_service.get_tourism_data()
    return jsonify(tourism)

@app.route('/api/dashboard/map')
def api_dashboard_map():
    map_data = data_service.get_map_data()
    return jsonify(map_data)

@app.route('/api/dashboard/agents')
def api_dashboard_agents():
    agents = data_service.get_agent_data()
    return jsonify(agents)

@app.route('/api/dashboard/team-types')
def api_dashboard_team_types():
    team_types = data_service.get_team_types()
    return jsonify(team_types)

@app.route('/api/export/generate', methods=['POST'])
def api_generate_report():
    data = request.json or {}
    format_type = data.get('format', 'excel')
    modules = data.get('modules', ['overview'])
    filters = data.get('filters', {})
    
    try:
        if format_type == 'pdf':
            filepath, filename = export_service.generate_pdf_report(modules, filters)
        else:
            filepath, filename = export_service.generate_excel_report(modules, filters)
        
        if os.path.exists(filepath):
            return jsonify({
                'success': True,
                'filename': filename,
                'download_url': f'/api/export/download/{filename}'
            })
        else:
            return jsonify({'success': False, 'error': 'File generation failed'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/export/download/<filename>')
def api_download_report(filename):
    from export_service import EXPORT_DIR
    filepath = os.path.join(EXPORT_DIR, filename)
    
    if os.path.exists(filepath):
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename
        )
    return jsonify({'success': False, 'error': 'File not found'})

@app.route('/aaa')
def aaa():
    return render_template("index2.html")

@app.route('/bbb')
def bbb():
    return render_template("index3.html")

@app.route('/ccc')
def ccc():
    lang, theme = get_preferences()
    i18n = get_translation(lang)
    return render_template("bigdata.html", i18n=i18n, lang=lang, theme=theme)

@app.route('/ddd')
def ddd():
    return render_template("survey.html")

import xlrd
from collections import Counter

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
    map_func(province,nums)

    lang, theme = get_preferences()
    i18n = get_translation(lang)

    return render_template("test.html", moduleName=moduleName, cateringTotal=cateringTotal,
                           guidTotal=guidTotal,
                           ticketTotal=ticketTotal, hotelTotal=hotelTotal, meetingTotal=meetingTotal,
                           otherTotal=otherTotal, partyTotal=partyTotal, trainingTotal=trainingTotal,
                           lastNamedict=lastNamedict,
                           province=province,nums=nums, i18n=i18n, lang=lang, theme=theme)

@app.route('/a')
def a():
    province = []
    nums = []
    map_func(province, nums)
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

def map_func(province,nums):
    work = xlrd.open_workbook('templates/xls/地图.xls')
    sheet = work.sheets()[0]
    data = sheet.col_values(0)
    tem = Counter(data)
    fidata = sorted(tem.items(), key=lambda tem: tem[1], reverse=True)

    for i in fidata:
        province.append(i[0])
        nums.append(i[1])

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
