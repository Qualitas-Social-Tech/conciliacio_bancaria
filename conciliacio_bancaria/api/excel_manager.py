import base64
import json
from io import BytesIO

import frappe
import pandas as pd
from frappe import _


@frappe.whitelist(methods=["POST"])
def extract_excel_data():
    try:
        # Parse JSON data from request body
        body_str = frappe.request.get_data().decode("utf-8")
        body = json.loads(body_str)

        # Get file content from JSON data
        file_content = body.get('file') # File must be encoded in BASE64!!!
        selected_bank = body.get('bank')

        if not file_content:
            return {"message": _("No file content provided"), "error": "No file content"}

        # Convert base64 file content to BytesIO object
        file_data = BytesIO(base64.b64decode(file_content))

        header_position = 0
        columns = ""

        if (selected_bank == "BANC DE SABADELL"):
            columns = "A,B,C,D"
            header_position = 0
        elif (selected_bank == "CAIXABANK"):
            columns = "A,B,C,D"
            header_position = 2
        elif (selected_bank == "BANC DE SANTANDER"):
            columns = "A,B,C,D"
            header_position = 7
        elif (selected_bank == "BBVA"):
            columns = "B,C,D,E"
            header_position = 4

        # Read the Excel file into a DataFrame, using the BytesIO object
        df = pd.read_excel(file_data, header=header_position, usecols=columns)

        # Insert a unique ID column (first position)
        df.insert(0, "ID", range(len(df)))

        # Insert CONCEPT column (second position)
        df.insert(1, "CONCEPT", "...")

        # Rename columns
        if (selected_bank == "BANC DE SABADELL"):
            df = df.rename(columns={"F. Operativa": "OPDATE", "Concepto": "DESCRIPTION", "Importe": "AMOUNT", "Saldo": "FINALBALANCE"})
        elif (selected_bank == "CAIXABANK"):
            df = df.rename(columns={"Fecha": "OPDATE", "Movimiento": "DESCRIPTION", "Importe": "AMOUNT", "Saldo": "FINALBALANCE"})
        elif (selected_bank == "BANC DE SANTANDER"):
            df = df.rename(columns={"FECHA OPERACIÓN": "OPDATE", "CONCEPTO": "DESCRIPTION", "IMPORTE EUR": "AMOUNT", "SALDO": "FINALBALANCE"})
        elif (selected_bank == "BBVA"):
            df = df.rename(columns={"Data": "OPDATE", "Concepte": "DESCRIPTION", "Import": "AMOUNT", "Disponible": "FINALBALANCE"})

        # Convert OPDATE to datetime and then format to DD/MM/YYYY
        df['OPDATE'] = pd.to_datetime(df['OPDATE'], format='%d/%m/%Y').dt.strftime('%d/%m/%Y')

        # Format AMOUNT and FINALBALANCE to include commas and two decimal places
        df['AMOUNT'] = df['AMOUNT'].apply(lambda x: f"{x:,.2f}")
        df['FINALBALANCE'] = df['FINALBALANCE'].apply(lambda x: f"{x:,.2f}")

        # Rearrange the order of columns to match the excel file of the standard export layout
        df = df[['ID', 'CONCEPT', 'OPDATE', 'DESCRIPTION', 'AMOUNT', 'FINALBALANCE']]

        # Sort the DataFrame following the (arithmetically) correct balance sequence
        df = sort_balance_sequence(df)

        return {
            "operation_result": "success",
            "extracted_table": df.to_dict(orient='records'),
            "selected_bank": selected_bank
        }
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), _("Python: Error processing uploaded file"))
        return {"message": _("Error processing file"), "error": str(e)}

@frappe.whitelist(methods=["POST"])
def export_to_excel():
    try:
        # Parse JSON data from request body
        body_str = frappe.request.get_data().decode("utf-8")
        bodyjson = json.loads(body_str)

        df = pd.DataFrame(bodyjson.get("updated_data"))

        if df is None or df.empty:
            return {"message": _("No data available for export"), "error": "No data"}

        # Replace 'discrepancy' with 'acció requerida' in the CONCEPT column
        df['CONCEPT'] = df['CONCEPT'].replace('discrepancy', 'acció requerida')

        # Ensure the columns are in the correct order
        df = df[['CONCEPT', 'OPDATE', 'DESCRIPTION', 'AMOUNT', 'FINALBALANCE']]

        # Convert OPDATE to datetime and then format to DD/MM/YYYY
        df['OPDATE'] = pd.to_datetime(df['OPDATE'], format='%d/%m/%Y').dt.strftime('%d/%m/%Y')

        # Ensure AMOUNT and FINALBALANCE are numeric
        df['AMOUNT'] = pd.to_numeric(df['AMOUNT'].replace(',', '', regex=True), errors='coerce')
        df['FINALBALANCE'] = pd.to_numeric(df['FINALBALANCE'].replace(',', '', regex=True), errors='coerce')

        # Sort the DataFrame following the (arithmetically) correct balance sequence
        df = sort_balance_sequence(df)

        # Create a BytesIO object
        excel_file = BytesIO()

        # Use a context manager to handle the ExcelWriter
        with pd.ExcelWriter(excel_file, engine='xlsxwriter') as writer:
            # Write dataframe to excel
            df.to_excel(writer, index=False, sheet_name='Transactions')

            # Get the xlsxwriter workbook and worksheet objects
            workbook = writer.book
            worksheet = writer.sheets['Transactions']

            # Add a number format for the AMOUNT and FINALBALANCE columns
            number_format = workbook.add_format({'num_format': '#,##0.00'})

            # Apply the number format to the AMOUNT and FINALBALANCE columns
            worksheet.set_column('D:E', None, number_format)  # Assuming AMOUNT is column D and FINALBALANCE is column E

        # Seek to the beginning of the BytesIO object
        excel_file.seek(0)

        # Create a response with the excel file
        frappe.response['filecontent'] = excel_file.getvalue()
        frappe.response['type'] = 'binary'
        frappe.response['filename'] = 'bank_transactions.xlsx'

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), _("Error exporting to Excel"))
        return {"message": _("Error exporting to Excel"), "error": str(e)}

def sort_balance_sequence(df):
    # Convert 'OPDATE' to datetime
    df['OPDATE'] = pd.to_datetime(df['OPDATE'], format='%d/%m/%Y')

    # Sort the DataFrame by 'OPDATE' column
    df = df.sort_values(by='OPDATE')

    # Convert 'OPDATE' back to string in the DD/MM/YYYY format
    df['OPDATE'] = df['OPDATE'].dt.strftime('%d/%m/%Y')

    n = len(df)

    for start in range(n):
        ordered_idxs = [start]
        current_balance = float(str(df.iloc[start]['FINALBALANCE']).replace(',', ''))
        remaining_idxs = set(range(n)) - {start}

        while remaining_idxs:
            found = False

            for idx in remaining_idxs:
                amount = float(str(df.iloc[idx]['AMOUNT']).replace(',', ''))
                final_balance = float(str(df.iloc[idx]['FINALBALANCE']).replace(',', ''))
                if abs(current_balance + amount - final_balance) < 1e-2:
                    current_balance = final_balance
                    ordered_idxs.append(idx)
                    remaining_idxs.remove(idx)
                    found = True
                    break

            if not found:
                break

        if len(ordered_idxs) == n:
            return df.iloc[ordered_idxs].reset_index(drop=True)

    return pd.DataFrame()  # If no correct order is found
