import gspread
from google.oauth2.service_account import Credentials


class RowEditor:
    def __init__(self, sheet, row_number):
        self.sheet = sheet
        self.row_number = row_number

    def __setitem__(self, col_index, value):
        self.sheet.update_cell(self.row_number, col_index, value)

    def __getitem__(self, col_index):
        return self.sheet.cell(self.row_number, col_index).value


class GoogleSheet:
    def __init__(self, creds_file: str, sheet_id: str, worksheet_name: str = "Лист1"):
        try:
            scopes = ["https://www.googleapis.com/auth/spreadsheets"]
            creds = Credentials.from_service_account_file(creds_file, scopes=scopes)
            client = gspread.authorize(creds)
        except PermissionError:
            raise 'Нет доступа к таблице'
        except Exception as e:
            raise e

        self.sheet = client.open_by_key(sheet_id).worksheet(worksheet_name)

    def add_row(self, values: list = None) -> int:
        try:
            if values is None:
                values = []

            existing_ids = self.sheet.col_values(1)
            
            numbers = [int(x) for x in existing_ids if x.isdigit()]
            max_id = max(numbers) if numbers else 0

            new_id = str(max_id + 1)

            self.sheet.append_row([new_id] + values)
            return new_id
        
        except gspread.exceptions.APIError:
            raise 'Нет доступа к правке таблицы'
        except Exception as e:
            raise e

    def edit_cell(self, row_id: int) -> RowEditor:
        try:
            ids = self.sheet.col_values(1)
            if str(row_id) not in ids:
                raise ValueError(f"ID {row_id} не найден в таблице")

            row_number = ids.index(str(row_id)) + 1  # индексация с 1
            return RowEditor(self.sheet, row_number)
        
        except gspread.exceptions.APIError:
            raise 'Нет доступа к правке таблицы'
        except Exception as e:
            raise e
