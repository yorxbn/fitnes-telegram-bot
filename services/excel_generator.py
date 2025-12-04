import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Font, Alignment
from datetime import datetime
import logging
import os

logger = logging.getLogger(__name__)

class ExcelReportGenerator:
    def __init__(self, db_manager):
        self.db = db_manager
    
    async def generate_user_report(self, user_id, days=30):
        try:
            metrics = await self.db.get_user_metrics_df(user_id, days)
            if metrics.empty:
                return None
            
            wb = Workbook()
            wb.remove(wb.active)
            
            self._create_summary_sheet(wb, metrics, user_id)
            self._create_weight_sheet(wb, metrics)
            self._create_nutrition_sheet(wb, metrics)

            os.makedirs("data/reports", exist_ok=True)
            filename = f"data/reports/report_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            wb.save(filename)
            
            logger.info(f"Отчет создан {filename}")
            return filename
        except Exception as e:
            logger.error(f"Ошибка генерации отчета: {e}")
            return None
    
    def _create_summary_sheet(self, wb, metrics, user_id):
        ws = wb.create_sheet("Сводка")
        
        ws['A1'] = "Фитнес-отчет"
        ws['A1'].font = Font(size=16, bold=True)
        ws['A3'] = "Период отчета:"
        ws['B3'] = f"{metrics['date'].min()} - {metrics['date'].max()}"
        ws['A4'] = "Всего записей:"
        ws['B4'] = len(metrics)
        ws['A5'] = "ID пользователя:"
        ws['B5'] = user_id
        
        weight_data = metrics[metrics['weight'].notna()]
        if not weight_data.empty:
            ws['A7'] = "Статистика пользователя"
            ws['A7'].font = Font(bold=True)
            ws['A8'] = "Начальный вес:"
            ws['B8'] = f"{weight_data.iloc[-1]['weight']} кг"
            ws['A9'] = "Текущий вес:"
            ws['B9'] = f"{weight_data.iloc[0]['weight']} кг"
            ws['A10'] = "Прогресс"
            change = weight_data.iloc[0]['weight'] - weight_data.iloc[-1]['weight']
            ws['B10'] = f"{change:+.1f} кг"
        
        nutrition_data = metrics[metrics['calories'].notna()]
        if not nutrition_data.empty:
            ws['A12'] = "Статистика питания"
            ws['A12'].font = Font(bold=True)
            ws['A13'] = "Среднее кол-во калорий:"
            ws['B13'] = f"{nutrition_data['calories'].mean():.0f} ккал/день"
            ws['A14'] = "Среднее кол-во белков:"
            ws['B14'] = f"{nutrition_data['protein'].mean():.0f} г/день"
            ws['A15'] = "Среднее кол-во жиров:"
            ws['B15'] = f"{nutrition_data['fat'].mean():.0f} г/день"
            ws['A16'] = "Среднее кол-во углеводов:"
            ws['B16'] = f"{nutrition_data['carbs'].mean():.0f} г/день"
    
    def _create_weight_sheet(self, wb, metrics):
        weight_data = metrics[metrics['weight'].notna()]
        if weight_data.empty:
            return
        
        ws = wb.create_sheet("Вес")
        ws['A1'] = "Дата"
        ws['B1'] = "Вес (кг)"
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
        headers = ["Дата", "Калории", "Белки", "Жиры", "Углеводы"]
        
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)
            ws.cell(row=1, column=col).font = Font(bold=True)
        
        for row, (_, record) in enumerate(nutrition_data.iterrows(), 2):
            ws.cell(row=row, column=1, value=record['date'])
            ws.cell(row=row, column=2, value=record['calories'])
            ws.cell(row=row, column=3, value=record['protein'])
            ws.cell(row=row, column=4, value=record['fat'])
            ws.cell(row=row, column=5, value=record['carbs'])