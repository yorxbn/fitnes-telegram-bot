import sys
import os
import pandas as pd
import openpyxl
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Font, Alignment
from datetime import datetime, timedelta
import logging
from services.database import DatabaseManager
logger = logging.getLogger(__name__)

class ExcelReportGenerator:
    def __init__(self,db_manager:DatabaseManager):
        self.db = db_manager
    def generate_user_report(self, user_id, days=30):
        try:
            metrics=self.db.get_user_metrics(user_id, days)
            if metrics.empty:
                return None
            #создаем эксель
            wb = Workbook()
            wb.remove(wb.active)
            self._create_summary_sheet(wb, metrics, user_id)
            self._create_weight_sheet(wb, metrics)
            self._create_nutrition_sheet(wb, metrics)

            filename = f"data/report_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            wb.save(filename)
            logger.info(f"отчет создан {filename}")
            return filename
        except Exception as e:
            logger.error(f"ошибка генерации отчета: {e}")
    #сам эксель отчет
    def _create_summary_sheet(self, wb, metrics, user_id):
        ws = wb.create_sheet("сводка")
        #блок кода про пользователя и сам анализ
        ws['A1'] = "фитнес-отчет"
        ws['A1'].font = Font(size=16, bold=True)
        ws['A3'] = "период отчета:"
        ws['B3'] = f"{metrics['date'].min()} - {metrics['date'].max()}"
        ws['A4'] = "всего записей:"
        ws['B4'] = len(metrics)
        ws['A5'] = "id пользователя:"
        ws['B5'] = user_id
    #отчет по весу
        weight_data = metrics[metrics['weight'].notna()]
        if not weight_data.empty:
            ws['A7'] = "статистика пользователя"
            ws['A7'].font = Font(bold=True)
            ws['A8'] = "начальный вес:"
            ws['B8'] = f"{weight_data.iloc[-1]['weight']} кг"
            ws['A9'] = "текущий вес:"
            ws['B9'] = f"{weight_data.iloc[0]['weight']} кг"
            ws['A10'] = "прогресс"
            change = weight_data.iloc[0]['weight'] - weight_data.iloc[-1]['weight']
            ws['B10'] = f"{change:+.1f} кг"
    #анализ питания
        nutrition_data = metrics[metrics['calories'].notna()]
        if not nutrition_data.empty:
            ws['A12'] = "статистика питания"
            ws['A12'].font = Font(bold=True)
            ws['A13'] = "Среднее колво калорий:"
            ws['B13'] = f"{nutrition_data['calories'].mean():.0f} ккал/день"
            ws['A14'] = "Среднее колво белков:"
            ws['B14'] = f"{nutrition_data['protein'].mean():.0f} г/день"
            ws['A15'] = "среднее колво жиров:"
            ws['B15'] = f"{nutrition_data['fat'].mean():.0f} г/день"
            ws['A16'] = "среднее колво углеводов:"
            ws['B16'] = f"{nutrition_data['carbs'].mean():.0f} г/день"
    def _create_weight_sheet(self,wb,metrics):
        weight_data = metrics[metrics['weight'].notna()]
        if weight_data.empty:
            return
        ws = wb.create_sheet("вес")
        #таблица с весом
        ws['A1'] = "дата"
        ws['B1'] = "вес (кг)"
        ws['A1'].font = Font(bold=True)
        ws['B1'].font = Font(bold=True)
        for row, (_, record) in enumerate(weight_data.iterrows(), 2):
            ws[f'A{row}'] = record['date']
            ws[f'B{row}'] = record['weight']
    def _create_nutrition_sheet(self, wb, metrics):
        nutrition_data = metrics[metrics['calories'].notna()]
        if nutrition_data.empty:
            return
        ws = wb.create_sheet("Питание")
        headers = ["дата", "калории", "белки", "жиры", "углеводы"]
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)
            ws.cell(row=1, column=col).font = Font(bold=True)
        for row, (_, record) in enumerate(nutrition_data.iterrows(), 2):
            ws.cell(row=row, column=1, value=record['date'])
            ws.cell(row=row, column=2, value=record['calories'])
            ws.cell(row=row, column=3, value=record['protein'])
            ws.cell(row=row, column=4, value=record['fat'])
            ws.cell(row=row, column=5, value=record['carbs'])
