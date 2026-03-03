from openpyxl import Workbook, load_workbook
import os
import pandas as pd

class ExcelUtils:

    def __init__(self,logger):
        self.logger = logger 

    def create_workbook_if_not_exists(self,excel_file_path):
        if not os.path.exists(excel_file_path):
            wb = Workbook()
            
            wb.save(excel_file_path)
            self.logger.info(f"Created new Excel workbook at {excel_file_path}")

    def create_sheet_if_not_exists(self,excel_file_path, sheet_name):
        wb = load_workbook(excel_file_path)

        if "Sheet" in wb.sheetnames and len(wb.sheetnames) == 1:
            wb.remove(wb["Sheet"])

        if sheet_name not in wb.sheetnames:
            wb.create_sheet(sheet_name)

        wb.save(excel_file_path)
        self.logger.info(f"Created new sheet '{sheet_name}' in workbook at {excel_file_path}")

    def clear_sheet(self,excel_file_path, sheet_name):
        wb = load_workbook(excel_file_path)
        sheet = wb[sheet_name]

        for row in sheet.iter_rows():
            for cell in row:
                cell.value = None

        wb.save(excel_file_path)
        self.logger.info(f"Cleared sheet '{sheet_name}' in workbook at {excel_file_path}")

    def write_data_row(self, excel_file_path, sheet_name, data: dict):
        wb = load_workbook(excel_file_path)
        sheet = wb[sheet_name]

        # Write header if empty
        if sheet.max_row == 1 and sheet.cell(1, 1).value is None:
            for col, key in enumerate(data.keys(), start=1):
                sheet.cell(row=1, column=col).value = key

        next_row = sheet.max_row + 1

        for col, value in enumerate(data.values(), start=1):
            sheet.cell(row=next_row, column=col).value = value

        wb.save(excel_file_path)
        self.logger.info(f"Data written to sheet '{sheet_name}' in workbook at {excel_file_path}")

    def write_cell(self,excel_file_path, sheet_name, row, col, value):
        wb = load_workbook(excel_file_path)
        sheet = wb[sheet_name]
        sheet.cell(row=row, column=col).value = value
        wb.save(excel_file_path)
        self.logger.info(f"Wrote value to cell ({row}, {col}) in sheet '{sheet_name}' at {excel_file_path}")

    
    def read_excel(self,excel_file_path,sheet_name):
        excel =  pd.read_excel(excel_file_path, sheet_name)

        self.logger.info(f"Sheet {sheet_name} at in {excel_file_path} readed")
        return excel
    
    def list_read_excel(self,excel_file_path,sheet_name,column):
        excel =  pd.read_excel(excel_file_path, sheet_name)

        self.logger.info(f"Sheet {sheet_name} at in {excel_file_path} readed")

        excel_list = excel[column].dropna().astype(str).tolist()
        self.logger.info(f"List generated for column:{column}")
        
        return excel_list