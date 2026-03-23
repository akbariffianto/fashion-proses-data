import os
import pandas as pd
from sqlalchemy import create_engine
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

def load_to_csv(df, file_path):
    """Menyimpan DataFrame ke dalam file CSV."""
    try:
        df.to_csv(file_path, index=False)
        print(f"Berhasil menyimpan data ke CSV: {file_path}")
    except Exception as e:
        print(f"Error saat menyimpan ke CSV: {e}")

def load_to_postgre(df, db_url, table_name='competitor_data'):
    """Menyimpan DataFrame ke database PostgreSQL."""
    try:
        engine = create_engine(db_url)
        # Menggunakan parameter if_exists='replace' agar tabel diperbarui setiap kode dijalankan
        df.to_sql(table_name, con=engine, if_exists='replace', index=False)
        print(f"Berhasil menyimpan data ke tabel PostgreSQL: {table_name}")
    except Exception as e:
        print(f"Error saat menyimpan ke PostgreSQL: {e}")

def load_to_google_sheets(df, spreadsheet_id, service_account_file):
    """Menyimpan DataFrame ke Google Sheets API."""
    try:
        # Setup kredensial akses
        scopes = ['https://www.googleapis.com/auth/spreadsheets']
        credentials = Credentials.from_service_account_file(service_account_file, scopes=scopes)
        service = build('sheets', 'v4', credentials=credentials)
        
        # Ubah tipe data timestamp ke string karena Google Sheets tidak menerima format datetime objek
        df_copy = df.copy()
        if 'timestamp' in df_copy.columns:
            df_copy['timestamp'] = df_copy['timestamp'].astype(str)
            
        # Menggabungkan nama kolom (header) dan isi datanya (values)
        data = [df_copy.columns.values.tolist()] + df_copy.values.tolist()
        body = {'values': data}
        
        # Eksekusi penyimpanan ke Sheet1 mulai dari sel A1
        sheet = service.spreadsheets()
        result = sheet.values().update(
            spreadsheetId=spreadsheet_id,
            range='Sheet1!A1',
            valueInputOption='RAW',
            body=body
        ).execute()
        
        print(f"Berhasil mengupdate {result.get('updatedCells')} cell di Google Sheets.")
    except Exception as e:
        print(f"Error saat menyimpan ke Google Sheets: {e}")

def load_data(df, csv_path, db_url, spreadsheet_id, service_account_file):
    """Fungsi utama untuk mengeksekusi ketiga proses load sekaligus."""
    try:
        print("\nMemulai proses load data ke 3 repositori...")
        if df.empty:
            print("DataFrame kosong, proses load dibatalkan.")
            return
            
        load_to_csv(df, csv_path)
        load_to_postgre(df, db_url)
        load_to_google_sheets(df, spreadsheet_id, service_account_file)
        
        print("Seluruh proses Load Data selesai!")
    except Exception as e:
        print(f"Terjadi kesalahan fatal pada fungsi load_data: {e}")