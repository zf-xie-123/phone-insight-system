from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
)
from reportlab.lib import colors
from reportlab.lib.units import inch
import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.chart import LineChart, Reference, BarChart, PieChart
import datetime
import os
from ..models.database import SessionLocal
from ..services.data_service import PhoneService

class BaseExporter:
    """基础导出器类"""
    def __init__(self, phone_ids: list):
        self.phone_ids = phone_ids
        self.db = SessionLocal()
        self.service = PhoneService(self.db)
        self.today = datetime.date.today()
        self.output_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "data", "exports"
        )
        os.makedirs(self.output_dir, exist_ok=True)

class PDFExporter(BaseExporter):
    """PDF导出器"""
    def export(self) -> str:
        """导出PDF报告"""
        filename = f"手机洞察报告_{self.today}.pdf"
        output_path = os.path.join(self.output_dir, filename)

        doc = SimpleDocTemplate(output_path, pagesize=A4)
        styles = getSampleStyleSheet()

        # 自定义样式
        title_style = ParagraphStyle(
            'Title',
            parent=styles['Title'],
            fontSize=24,
            alignment=TA_CENTER,
            spaceAfter=30
        )
        heading_style = ParagraphStyle(
            'Heading1',
            parent=styles['Heading1'],
            fontSize=16,
            spaceBefore=20,
            spaceAfter=12
        )
        body_style = ParagraphStyle(
            'Body',
            parent=styles['Normal'],
            fontSize=12,
            leading=16,
            alignment=TA_LEFT
        )

        story = []

        # 报告标题
        story.append(Paragraph("手机洞察报告", title_style))
        story.append(Paragraph(f"生成日期: {self.today}", body_style))
        story.append(Spacer(1, 30))

        phones = []
        for phone_id in self.phone_ids:
            phone = self.service.get_phone_by_id(phone_id)
            if phone:
                phones.append(phone)

        # 产品详情
        for phone in phones:
            story.append(Paragraph(f"{phone.name} 详细参数", heading_style))
            story.append(Spacer(1, 10))

            # 基本信息
            info_data = [
                ["品牌", phone.brand.name_cn if phone.brand and phone.brand.name_cn else phone.brand.name],
                ["型号", phone.name_cn if phone.name_cn else phone.name],
                ["发布时间", phone.release_date.strftime('%Y年%m月%d日') if phone.release_date else "-"],
                ["当前价格", f"¥{phone.current_price:,.0f}" if phone.current_price else "-"],
                ["处理器", phone.chip if phone.chip else "-"],
                ["内存", phone.ram if phone.ram else "-"],
                ["存储", phone.storage if phone.storage else "-"],
                ["屏幕尺寸", f"{phone.screen_size}英寸" if phone.screen_size else "-"],
                ["电池容量", f"{phone.battery_capacity}mAh" if phone.battery_capacity else "-"],
                ["后置摄像头", phone.rear_camera if phone.rear_camera else "-"],
                ["前置摄像头", phone.front_camera if phone.front_camera else "-"],
                ["5G支持", "支持" if phone.support_5g else "不支持"],
            ]

            table = Table(info_data, colWidths=[100, 300])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.lightblue),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'SimSun'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ]))
            story.append(table)

            # 价格历史
            history = self.service.get_price_history(phone.id)
            if history:
                story.append(Paragraph("价格历史", heading_style))
                story.append(Spacer(1, 10))
                history_data = [["日期", "价格"]]
                for record in history:
                    history_data.append([
                        record.record_date.strftime('%m-%d'),
                        f"¥{record.price:,.0f}"
                    ])

                table = Table(history_data, colWidths=[80, 100])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.lightgreen),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, -1), 'SimSun'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ]))
                story.append(table)

            story.append(Spacer(1, 20))

        # 生成报告
        try:
            doc.build(story)
            print(f"PDF报告已生成: {output_path}")
            return output_path
        except Exception as e:
            print(f"生成PDF报告失败: {e}")
            raise

class ExcelExporter(BaseExporter):
    """Excel导出器"""
    def export(self) -> str:
        """导出Excel数据"""
        filename = f"手机数据_{self.today}.xlsx"
        output_path = os.path.join(self.output_dir, filename)

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "手机详细参数"

        # 设置标题
        title = ws.cell(row=1, column=1, value="手机洞察报告")
        title.font = Font(name="微软雅黑", size=16, bold=True)
        ws.merge_cells("A1:G1")
        title.alignment = Alignment(horizontal="center", vertical="center")

        ws.cell(row=2, column=1, value=f"生成日期: {self.today}")

        # 列标题
        headers = [
            "品牌", "型号", "发布时间", "当前价格", "处理器", "内存", "存储",
            "屏幕尺寸", "电池容量", "后置摄像头", "前置摄像头", "5G支持"
        ]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=4, column=col, value=header)
            cell.font = Font(name="微软雅黑", size=11, bold=True)
            cell.fill = openpyxl.styles.PatternFill(
                start_color="E6E6E6",
                end_color="E6E6E6",
                fill_type="solid"
            )
            cell.alignment = Alignment(horizontal="center")

        phones = []
        for phone_id in self.phone_ids:
            phone = self.service.get_phone_by_id(phone_id)
            if phone:
                phones.append(phone)

        # 数据填充
        row = 5
        for phone in phones:
            data = [
                phone.brand.name_cn if phone.brand and phone.brand.name_cn else phone.brand.name,
                phone.name_cn if phone.name_cn else phone.name,
                phone.release_date.strftime('%Y-%m-%d') if phone.release_date else "-",
                f"¥{phone.current_price:,.0f}" if phone.current_price else "-",
                phone.chip if phone.chip else "-",
                phone.ram if phone.ram else "-",
                phone.storage if phone.storage else "-",
                f"{phone.screen_size}英寸" if phone.screen_size else "-",
                f"{phone.battery_capacity}mAh" if phone.battery_capacity else "-",
                phone.rear_camera if phone.rear_camera else "-",
                phone.front_camera if phone.front_camera else "-",
                "支持" if phone.support_5g else "不支持"
            ]
            for col, value in enumerate(data, 1):
                cell = ws.cell(row=row, column=col, value=value)
                cell.alignment = Alignment(horizontal="center")
            row += 1

        # 调整列宽
        col_widths = [12, 25, 15, 15, 25, 10, 10, 12, 12, 30, 20, 8]
        for col, width in enumerate(col_widths, 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = width

        # 添加边框
        thin = Side(border_style="thin", color="000000")
        for row in ws.iter_rows(min_row=4, max_row=row-1, min_col=1, max_col=len(headers)):
            for cell in row:
                cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)

        # 价格趋势工作表
        ws_trend = wb.create_sheet("价格趋势")
        ws_trend.cell(row=1, column=1, value="价格趋势分析")
        ws_trend.merge_cells("A1:G1")
        ws_trend.cell(row=1, column=1).font = Font(name="微软雅黑", size=14, bold=True)

        chart_data = {}
        for phone in phones:
            history = self.service.get_price_history(phone.id)
            if history:
                chart_data[phone.name] = [
                    (record.record_date, float(record.price))
                    for record in history
                ]

        # 创建价格趋势图表
        if chart_data:
            chart = LineChart()
            chart.title = "手机价格趋势"
            chart.style = 13
            chart.y_axis.title = "价格(元)"
            chart.x_axis.title = "日期"
            chart.height = 10
            chart.width = 20

            # 准备图表数据
            data_rows = []
            dates = sorted({date for phone in chart_data.values() for date, _ in phone})

            # 表头
            ws_trend.cell(row=3, column=1, value="日期")
            for col, phone_name in enumerate(chart_data.keys(), 2):
                ws_trend.cell(row=3, column=col, value=phone_name)

            # 数据行
            for row, date_val in enumerate(dates, 4):
                ws_trend.cell(row=row, column=1, value=date_val)
                for col, phone_name in enumerate(chart_data.keys(), 2):
                    price = next((p for d, p in chart_data[phone_name] if d == date_val), None)
                    if price:
                        ws_trend.cell(row=row, column=col, value=price)

            # 设置图表数据源
            data = Reference(ws_trend, min_col=2, min_row=3, max_row=row, max_col=len(chart_data)+1)
            categories = Reference(ws_trend, min_col=1, min_row=4, max_row=row)
            chart.add_data(data, titles_from_data=True)
            chart.set_categories(categories)
            ws_trend.add_chart(chart, "I5")

        # 保存文件
        try:
            wb.save(output_path)
            print(f"Excel文件已生成: {output_path}")
            return output_path
        except Exception as e:
            print(f"生成Excel文件失败: {e}")
            raise
