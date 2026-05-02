import os
import pandas as pd
from datetime import datetime
from data_service import data_service
import xlwt
from io import BytesIO

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False
    print("Warning: reportlab not installed. PDF export will be disabled.")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXPORT_DIR = os.path.join(BASE_DIR, 'exports')

if not os.path.exists(EXPORT_DIR):
    os.makedirs(EXPORT_DIR)

class ExportService:
    def __init__(self):
        self._register_fonts()
    
    def _register_fonts(self):
        if HAS_REPORTLAB:
            font_paths = [
                'C:/Windows/Fonts/simhei.ttf',
                'C:/Windows/Fonts/msyh.ttc',
                'C:/Windows/Fonts/simsun.ttc',
            ]
            font_registered = False
            for font_path in font_paths:
                if os.path.exists(font_path):
                    try:
                        pdfmetrics.registerFont(TTFont('ChineseFont', font_path))
                        font_registered = True
                        break
                    except:
                        continue
            if not font_registered:
                print("Warning: No Chinese font found. PDF may have display issues.")
    
    def generate_excel_report(self, modules, filters=None):
        filters = filters or {}
        export_data = {}
        
        for module in modules:
            module_data = data_service.get_export_data(module, filters)
            export_data.update(module_data)
        
        output = BytesIO()
        workbook = xlwt.Workbook(encoding='utf-8')
        
        if 'metrics' in export_data:
            self._create_metrics_sheet(workbook, export_data['metrics'])
        
        if 'settlement' in export_data:
            self._create_settlement_sheet(workbook, export_data['settlement'])
        
        if 'tourism' in export_data:
            self._create_tourism_sheet(workbook, export_data['tourism'])
        
        if 'comments' in export_data:
            self._create_comments_sheet(workbook, export_data['comments'])
        
        if 'trend' in export_data:
            self._create_trend_sheet(workbook, export_data['trend'])
        
        workbook.save(output)
        output.seek(0)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = "tourism_report_" + timestamp + ".xls"
        filepath = os.path.join(EXPORT_DIR, filename)
        
        with open(filepath, 'wb') as f:
            f.write(output.getvalue())
        
        return filepath, filename
    
    def _create_metrics_sheet(self, workbook, metrics):
        sheet = workbook.add_sheet('核心指标', cell_overwrite_ok=True)
        
        title_style = xlwt.easyxf('font: bold on, height 240; align: horz center, vert center;')
        header_style = xlwt.easyxf('font: bold on; pattern: pattern solid, fore_color gray25;')
        normal_style = xlwt.easyxf('align: horz left;')
        
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        sheet.write(0, 0, '旅游数据分析报告 - 核心指标', title_style)
        sheet.write(1, 0, '生成时间: ' + current_time, normal_style)
        
        headers = ['指标名称', '数值']
        for col, header in enumerate(headers):
            sheet.write(3, col, header, header_style)
        
        total_revenue = metrics.get('total_revenue', 0)
        total_visitors = metrics.get('total_visitors', 0)
        total_comments = metrics.get('total_comments', 0)
        positive_rate = metrics.get('positive_rate', 0)
        platform_count = metrics.get('platform_count', 0)
        module_count = metrics.get('module_count', 0)
        
        metrics_list = [
            ('总收入', "{:,.2f} 元".format(total_revenue)),
            ('总游客数', "{:,} 人".format(total_visitors)),
            ('评论总数', "{:,} 条".format(total_comments)),
            ('好评率', "{}%".format(positive_rate)),
            ('热门景区', metrics.get('top_attraction', '-')),
            ('热门旅行社', metrics.get('top_agent', '-')),
            ('平台数量', "{} 个".format(platform_count)),
            ('业务模块数', "{} 个".format(module_count)),
        ]
        
        for row, (name, value) in enumerate(metrics_list, start=4):
            sheet.write(row, 0, name, normal_style)
            sheet.write(row, 1, value, normal_style)
        
        sheet.col(0).width = 256 * 20
        sheet.col(1).width = 256 * 40
    
    def _create_settlement_sheet(self, workbook, settlement):
        sheet = workbook.add_sheet('消费模块', cell_overwrite_ok=True)
        
        header_style = xlwt.easyxf('font: bold on; pattern: pattern solid, fore_color gray25;')
        normal_style = xlwt.easyxf('align: horz left;')
        money_style = xlwt.easyxf('align: horz right;')
        
        sheet.write(0, 0, '消费模块统计', header_style)
        
        headers = ['业务模块', '消费金额']
        for col, header in enumerate(headers):
            sheet.write(2, col, header, header_style)
        
        totals = settlement.get('totals', {})
        for row, (module, total) in enumerate(totals.items(), start=3):
            sheet.write(row, 0, str(module), normal_style)
            sheet.write(row, 1, float(total) if isinstance(total, (int, float)) else 0, money_style)
        
        sheet.col(0).width = 256 * 20
        sheet.col(1).width = 256 * 20
    
    def _create_tourism_sheet(self, workbook, tourism):
        sheet = workbook.add_sheet('景区数据', cell_overwrite_ok=True)
        
        header_style = xlwt.easyxf('font: bold on; pattern: pattern solid, fore_color gray25;')
        normal_style = xlwt.easyxf('align: horz left;')
        
        sheet.write(0, 0, '景区人流量统计', header_style)
        
        headers = ['排名', '景区名称', '游客数量']
        for col, header in enumerate(headers):
            sheet.write(2, col, header, header_style)
        
        attractions = tourism.get('attractions', [])
        visitor_counts = tourism.get('visitor_counts', [])
        
        for i, (attraction, count) in enumerate(zip(attractions, visitor_counts), start=1):
            row = i + 2
            sheet.write(row, 0, i, normal_style)
            sheet.write(row, 1, str(attraction), normal_style)
            sheet.write(row, 2, int(count) if isinstance(count, (int, float)) else 0, normal_style)
        
        sheet.col(0).width = 256 * 8
        sheet.col(1).width = 256 * 40
        sheet.col(2).width = 256 * 15
    
    def _create_comments_sheet(self, workbook, comments):
        sheet = workbook.add_sheet('评论分析', cell_overwrite_ok=True)
        
        header_style = xlwt.easyxf('font: bold on; pattern: pattern solid, fore_color gray25;')
        normal_style = xlwt.easyxf('align: horz left;')
        
        sheet.write(0, 0, '评论数据统计', header_style)
        
        analysis = comments.get('analysis', {})
        stats = [
            ('评论总数', analysis.get('total_count', 0)),
            ('好评数', analysis.get('positive_count', 0)),
            ('差评数', analysis.get('negative_count', 0)),
            ('中性评论', analysis.get('neutral_count', 0)),
            ('平均评论长度', analysis.get('avg_length', 0)),
        ]
        
        for row, (name, value) in enumerate(stats, start=2):
            sheet.write(row, 0, name, header_style if row == 2 else normal_style)
            sheet.write(row, 1, value)
        
        sheet.write(9, 0, '热门关键词', header_style)
        keywords = analysis.get('keywords', [])
        for row, (word, count) in enumerate(keywords, start=10):
            sheet.write(row, 0, word)
            sheet.write(row, 1, count)
        
        comments_list = comments.get('list', [])[:100]
        if comments_list:
            sheet_details = workbook.add_sheet('评论详情', cell_overwrite_ok=True)
            headers = ['评论内容', '平台', '日期']
            for col, header in enumerate(headers):
                sheet_details.write(0, col, header, header_style)
            
            for row, comment in enumerate(comments_list, start=1):
                sheet_details.write(row, 0, str(comment.get('text', '')))
                sheet_details.write(row, 1, str(comment.get('platform', '')))
                sheet_details.write(row, 2, str(comment.get('date', '')))
            
            sheet_details.col(0).width = 256 * 60
            sheet_details.col(1).width = 256 * 15
            sheet_details.col(2).width = 256 * 15
    
    def _create_trend_sheet(self, workbook, trend):
        sheet = workbook.add_sheet('趋势数据', cell_overwrite_ok=True)
        
        header_style = xlwt.easyxf('font: bold on; pattern: pattern solid, fore_color gray25;')
        normal_style = xlwt.easyxf('align: horz left;')
        
        headers = ['日期', '游客数', '收入(元)', '评论数']
        for col, header in enumerate(headers):
            sheet.write(0, col, header, header_style)
        
        for row, item in enumerate(trend, start=1):
            sheet.write(row, 0, str(item.get('date', '')))
            sheet.write(row, 1, int(item.get('visitors', 0)))
            sheet.write(row, 2, float(item.get('revenue', 0)))
            sheet.write(row, 3, int(item.get('comments', 0)))
        
        for col in range(4):
            sheet.col(col).width = 256 * 15
    
    def generate_pdf_report(self, modules, filters=None):
        if not HAS_REPORTLAB:
            raise ImportError("reportlab library is required for PDF export")
        
        filters = filters or {}
        export_data = {}
        
        for module in modules:
            module_data = data_service.get_export_data(module, filters)
            export_data.update(module_data)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = "tourism_report_" + timestamp + ".pdf"
        filepath = os.path.join(EXPORT_DIR, filename)
        
        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )
        
        story = []
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontName='ChineseFont' if HAS_REPORTLAB else 'Helvetica-Bold',
            fontSize=24,
            spaceAfter=20,
            textColor=colors.HexColor('#1a5276')
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontName='ChineseFont' if HAS_REPORTLAB else 'Helvetica-Bold',
            fontSize=16,
            spaceBefore=15,
            spaceAfter=10,
            textColor=colors.HexColor('#2c3e50')
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontName='ChineseFont' if HAS_REPORTLAB else 'Helvetica',
            fontSize=11,
            spaceAfter=6
        )
        
        story.append(Paragraph('旅游数据分析报告', title_style))
        story.append(Spacer(1, 20))
        
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        story.append(Paragraph('生成时间: ' + current_time, normal_style))
        story.append(Spacer(1, 20))
        
        if 'metrics' in export_data:
            story.append(Paragraph('一、核心指标', heading_style))
            metrics = export_data['metrics']
            
            total_revenue = metrics.get('total_revenue', 0)
            total_visitors = metrics.get('total_visitors', 0)
            total_comments = metrics.get('total_comments', 0)
            positive_rate = metrics.get('positive_rate', 0)
            
            revenue_str = "{:,.2f} 元".format(total_revenue)
            visitors_str = "{:,} 人".format(total_visitors)
            comments_str = "{:,} 条".format(total_comments)
            rate_str = "{}%".format(positive_rate)
            top_attr = str(metrics.get('top_attraction', '-'))
            top_agent = str(metrics.get('top_agent', '-'))
            
            metrics_data = [
                ['指标', '数值'],
                ['总收入', revenue_str],
                ['总游客数', visitors_str],
                ['评论总数', comments_str],
                ['好评率', rate_str],
                ['热门景区', top_attr],
                ['热门旅行社', top_agent],
            ]
            
            table = Table(metrics_data, colWidths=[2.5*inch, 3*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, -1), 'ChineseFont' if HAS_REPORTLAB else 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8f9fa')),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ]))
            story.append(table)
            story.append(Spacer(1, 15))
        
        if 'settlement' in export_data:
            story.append(Paragraph('二、消费模块分布', heading_style))
            settlement = export_data['settlement']
            totals = settlement.get('totals', {})
            
            if totals:
                settlement_data = [['业务模块', '消费金额']]
                for module, total in totals.items():
                    total_str = "{:,.2f} 元".format(float(total))
                    settlement_data.append([str(module), total_str])
                
                table = Table(settlement_data, colWidths=[2.5*inch, 3*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27ae60')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, -1), 'ChineseFont' if HAS_REPORTLAB else 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
                ]))
                story.append(table)
            story.append(Spacer(1, 15))
        
        if 'tourism' in export_data:
            story.append(Paragraph('三、景区人流量排名', heading_style))
            tourism = export_data['tourism']
            attractions = tourism.get('attractions', [])
            visitor_counts = tourism.get('visitor_counts', [])
            
            if attractions:
                tourism_data = [['排名', '景区名称', '游客数量']]
                for i, (attraction, count) in enumerate(zip(attractions[:10], visitor_counts[:10]), 1):
                    count_num = int(count) if isinstance(count, (int, float)) else 0
                    count_str = "{:,} 人".format(count_num)
                    tourism_data.append([str(i), str(attraction), count_str])
                
                table = Table(tourism_data, colWidths=[1*inch, 3*inch, 1.5*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e67e22')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, -1), 'ChineseFont' if HAS_REPORTLAB else 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
                ]))
                story.append(table)
            story.append(Spacer(1, 15))
        
        if 'comments' in export_data:
            story.append(Paragraph('四、评论分析', heading_style))
            comments = export_data['comments']
            analysis = comments.get('analysis', {})
            
            total_count_str = str(analysis.get('total_count', 0))
            positive_count_str = str(analysis.get('positive_count', 0))
            negative_count_str = str(analysis.get('negative_count', 0))
            neutral_count_str = str(analysis.get('neutral_count', 0))
            avg_length_str = str(analysis.get('avg_length', 0))
            
            comments_data = [
                ['统计项', '数值'],
                ['评论总数', total_count_str],
                ['好评数', positive_count_str],
                ['差评数', negative_count_str],
                ['中性评论', neutral_count_str],
                ['平均评论长度', avg_length_str],
            ]
            
            table = Table(comments_data, colWidths=[2.5*inch, 3*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9b59b6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, -1), 'ChineseFont' if HAS_REPORTLAB else 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
            ]))
            story.append(table)
            
            keywords = analysis.get('keywords', [])
            if keywords:
                story.append(Spacer(1, 10))
                story.append(Paragraph('热门关键词:', normal_style))
                keyword_list = [word + '(' + str(count) + ')' for word, count in keywords[:10]]
                keyword_str = ', '.join(keyword_list)
                story.append(Paragraph(keyword_str, normal_style))
        
        doc.build(story)
        return filepath, filename

export_service = ExportService()
