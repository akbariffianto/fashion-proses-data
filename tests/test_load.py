import pandas as pd
import pytest
from unittest.mock import Mock, patch, mock_open
from utils.load import load_to_csv, load_to_postgre, load_to_google_sheets, load_data

def test_load_to_csv():
    """Test penyimpanan ke CSV."""
    df = pd.DataFrame({'Title': ['Test'], 'Price': [100]})
    
    with patch('pandas.DataFrame.to_csv') as mock_to_csv:
        load_to_csv(df, 'test.csv')
        mock_to_csv.assert_called_once_with('test.csv', index=False)

def test_load_to_postgre():
    """Test penyimpanan ke PostgreSQL."""
    df = pd.DataFrame({'Title': ['Test']})
    
    with patch('pandas.DataFrame.to_sql') as mock_to_sql:
        load_to_postgre(df, 'postgresql://test')
        mock_to_sql.assert_called_once_with('competitor_data', con=mock_to_sql.call_args[1]['con'], if_exists='replace', index=False)

def test_load_to_google_sheets():
    """Test penyimpanan ke Google Sheets."""
    df = pd.DataFrame({'Title': ['Test'], 'timestamp': pd.Timestamp('2023-01-01')})
    
    with patch('utils.load.Credentials') as mock_creds_class, \
         patch('utils.load.build') as mock_build:
        
        mock_creds = Mock()
        mock_creds_class.from_service_account_file.return_value = mock_creds
        mock_creds.universe_domain = 'googleapis.com'
        
        mock_service = Mock()
        mock_build.return_value = mock_service
        mock_sheet = Mock()
        mock_values = Mock()
        mock_update = Mock()
        mock_service.spreadsheets.return_value = mock_sheet
        mock_sheet.values.return_value = mock_values
        mock_values.update = mock_update
        
        load_to_google_sheets(df, 'sheet_id', 'service.json')
        
        mock_update.assert_called_once()

def test_load_data_empty_df():
    """Test load dengan DataFrame kosong."""
    df = pd.DataFrame()
    
    with patch('utils.load.load_to_csv') as mock_csv, \
         patch('utils.load.load_to_postgre') as mock_pg, \
         patch('utils.load.load_to_google_sheets') as mock_gs:
        
        load_data(df, 'test.csv', 'db_url', 'sheet_id', 'service.json')
        
        # Tidak ada yang dipanggil karena df kosong
        mock_csv.assert_not_called()
        mock_pg.assert_not_called()
        mock_gs.assert_not_called()

def test_load_data_success():
    """Test load data berhasil."""
    df = pd.DataFrame({'Title': ['Test']})
    
    with patch('utils.load.load_to_csv') as mock_csv, \
         patch('utils.load.load_to_postgre') as mock_pg, \
         patch('utils.load.load_to_google_sheets') as mock_gs:
        
        load_data(df, 'test.csv', 'db_url', 'sheet_id', 'service.json')
        
        mock_csv.assert_called_once()
        mock_pg.assert_called_once()
        mock_gs.assert_called_once()