from utils.extract import extract_data
from utils.transform import transform_data
from utils.load import load_data
import os
import subprocess
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def run_tests():
    """Menjalankan unit tests dan menampilkan hasil."""
    print("Menjalankan unit tests...")
    result = subprocess.run(['python', '-m', 'pytest', '--cov=utils', '--cov-report=term-missing', '--tb=short', '--quiet'], capture_output=True, text=True)
    print(result.stdout)
    if result.returncode == 0:
        print("Semua unit tests berhasil.")
    else:
        print("Beberapa unit tests gagal.")
        print(result.stderr)
    return result.returncode == 0

def validate_postgresql():
    """Validasi data di PostgreSQL."""
    try:
        db_url = f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
        engine = create_engine(db_url)
        query = "SELECT COUNT(*) FROM competitor_data;"
        df = pd.read_sql(query, engine)
        count = df.iloc[0, 0]
        if count > 0:
            print(f"Validasi PostgreSQL: Data tersimpan, {count} baris.")
            return True
        else:
            print("Validasi PostgreSQL: Tidak ada data.")
            return False
    except Exception as e:
        print(f"Validasi PostgreSQL gagal: {e}")
        return False

def validate_google_sheets():
    """Validasi data di Google Sheets."""
    try:
        from google.oauth2.service_account import Credentials
        from googleapiclient.discovery import build
        
        spreadsheet_id = os.getenv('SPREADSHEET_ID')
        service_account_file = os.getenv('GOOGLE_SERVICE_ACCOUNT', 'google-sheets-api.json')
        
        scopes = ['https://www.googleapis.com/auth/spreadsheets.readonly']
        credentials = Credentials.from_service_account_file(service_account_file, scopes=scopes)
        service = build('sheets', 'v4', credentials=credentials)
        
        result = service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id,
            range='Sheet1!A1:B2'
        ).execute()
        
        values = result.get('values', [])
        if values:
            print("Validasi Google Sheets: Data tersimpan.")
            return True
        else:
            print("Validasi Google Sheets: Tidak ada data.")
            return False
    except Exception as e:
        print(f"Validasi Google Sheets gagal: {e}")
        return False

def main():
    """Fungsi utama untuk menjalankan ETL pipeline."""
    try:
        print("=== ETL Pipeline untuk Data Kompetitor Fashion Studio ===\n")
        
        # Jalankan unit tests
        tests_passed = run_tests()
        if not tests_passed:
            print("Unit tests gagal, menghentikan pipeline.")
            return
        
        # Extract
        raw_data = extract_data()
        if not raw_data:
            print("Tidak ada data yang diekstrak, menghentikan pipeline.")
            return
        
        # Transform
        clean_df = transform_data(raw_data)
        if clean_df.empty:
            print("Tidak ada data bersih setelah transformasi, menghentikan pipeline.")
            return
        
        # Load
        csv_path = 'products.csv'
        db_url = f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
        spreadsheet_id = os.getenv('SPREADSHEET_ID')
        service_account_file = os.getenv('GOOGLE_SERVICE_ACCOUNT', 'google-sheets-api.json')
        
        load_data(clean_df, csv_path, db_url, spreadsheet_id, service_account_file)
        
        # Validasi upload
        pg_valid = validate_postgresql()
        gs_valid = validate_google_sheets()
        
        if pg_valid and gs_valid:
            print("Pipeline selesai dengan sukses.")
        else:
            print("Pipeline selesai, tetapi validasi gagal.")
    
    except Exception as e:
        print(f"Terjadi kesalahan fatal dalam pipeline: {e}")

if __name__ == "__main__":
    main()