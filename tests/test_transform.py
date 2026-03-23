import pandas as pd
import pytest
from unittest.mock import patch
from utils.transform import (
    transform_to_dataframe, clean_invalid_values, transform_price,
    transform_rating, transform_colors, transform_size_and_gender, transform_data
)

def test_transform_to_dataframe():
    """Test konversi list dict ke DataFrame."""
    data = [{'Title': 'Test', 'Price': '$100'}]
    df = transform_to_dataframe(data)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 1
    assert df.iloc[0]['Title'] == 'Test'

def test_clean_invalid_values():
    """Test pembersihan nilai invalid."""
    df = pd.DataFrame({
        'Title': ['Unknown Product', 'Valid Product'],
        'Rating': ['Invalid Rating', '4.5']
    })
    df_clean = clean_invalid_values(df)
    assert pd.isna(df_clean.iloc[0]['Title'])
    assert df_clean.iloc[1]['Title'] == 'Valid Product'

def test_transform_price():
    """Test transformasi harga."""
    df = pd.DataFrame({'Price': ['$100', '$200.50']})
    df_transformed = transform_price(df, 16000)
    assert df_transformed['Price'].iloc[0] == 1600000.0
    assert df_transformed['Price'].iloc[1] == 3208000.0

def test_transform_rating():
    """Test transformasi rating."""
    df = pd.DataFrame({'Rating': ['Rating: ⭐ 4.5 / 5', 'Rating: ⭐ 3.8 / 5']})
    df_transformed = transform_rating(df)
    assert df_transformed['Rating'].iloc[0] == 4.5
    assert df_transformed['Rating'].iloc[1] == 3.8

def test_transform_colors():
    """Test transformasi colors."""
    df = pd.DataFrame({'Colors': ['3 Colors', '1 Color']})
    df_transformed = transform_colors(df)
    assert df_transformed['Colors'].iloc[0] == 3
    assert df_transformed['Colors'].iloc[1] == 1

def test_transform_size_and_gender():
    """Test transformasi size dan gender."""
    df = pd.DataFrame({
        'Size': ['Size: M', 'Size: L'],
        'Gender': ['Gender: Men', 'Gender: Women']
    })
    df_transformed = transform_size_and_gender(df)
    assert df_transformed['Size'].iloc[0] == 'M'
    assert df_transformed['Gender'].iloc[0] == 'Men'

def test_transform_to_dataframe_error():
    """Test error handling di transform_to_dataframe."""
    # Data yang menyebabkan error saat membuat DataFrame
    data = "invalid"  # Bukan list
    df = transform_to_dataframe(data)
    assert df.empty  # Harus return DataFrame kosong karena exception

def test_clean_invalid_values_error():
    """Test error handling di clean_invalid_values."""
    df = pd.DataFrame({'Title': ['Test']})
    # Mock replace untuk raise exception
    with patch.object(df, 'replace', side_effect=Exception("Mock error")):
        df_clean = clean_invalid_values(df)
        assert df_clean.equals(df)  # Harus return df asli jika error

def test_transform_price_error():
    """Test error handling di transform_price."""
    df = pd.DataFrame({'Price': ['$100']})
    # Mock astype untuk raise exception
    with patch.object(df['Price'], 'astype', side_effect=Exception("Mock error")):
        df_transformed = transform_price(df, 16000)
        assert df_transformed.equals(df)  # Harus return df asli jika error

def test_transform_rating_error():
    """Test error handling di transform_rating."""
    df = pd.DataFrame({'Rating': ['Rating: ⭐ 4.5 / 5']})
    with patch.object(df['Rating'], 'astype', side_effect=Exception("Mock error")):
        df_transformed = transform_rating(df)
        assert df_transformed.equals(df)

def test_transform_colors_error():
    """Test error handling di transform_colors."""
    df = pd.DataFrame({'Colors': ['3 Colors']})
    with patch.object(df['Colors'], 'astype', side_effect=Exception("Mock error")):
        df_transformed = transform_colors(df)
        assert df_transformed.equals(df)

def test_transform_size_and_gender_error():
    """Test error handling di transform_size_and_gender."""
    df = pd.DataFrame({'Size': ['Size: M'], 'Gender': ['Gender: Men']})
    with patch.object(df['Size'], 'astype', side_effect=Exception("Mock error")):
        df_transformed = transform_size_and_gender(df)
        assert df_transformed.equals(df)

def test_transform_data_with_exception():
    """Test transform_data yang memicu exception."""
    # Data yang menyebabkan exception di transform_to_dataframe
    raw_data = "invalid_data"  # Bukan list
    df = transform_data(raw_data)
    assert df.empty  # Harus kosong karena exception

def test_transform_data_with_invalid_data():
    """Test transform_data dengan data yang menyebabkan error."""
    raw_data = [
        {'Title': 'Unknown Product', 'Price': 'Price Unavailable', 'Rating': 'Invalid Rating', 'Colors': '3 Colors', 'Size': 'Size: M', 'Gender': 'Gender: Men', 'timestamp': '2023-01-01'}
    ]
    df = transform_data(raw_data)
    assert df.empty  # Semua data invalid, harus kosong