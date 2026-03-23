import pandas as pd

def transform_to_dataframe(data):
    """Mengubah list of dictionary menjadi Pandas DataFrame."""
    try:
        df = pd.DataFrame(data)
        return df
    except Exception as e:
        print(f"Error saat mengubah data ke DataFrame: {e}")
        return pd.DataFrame()

def clean_invalid_values(df):
    """Mengganti nilai yang tidak valid menjadi NaN agar mudah dihapus."""
    try:
        invalid_texts = ["Unknown Product", "Invalid Rating", "Price Unavailable"]
        df.replace(invalid_texts, pd.NA, inplace=True)
        return df
    except Exception as e:
        print(f"Error saat membersihkan invalid values: {e}")
        return df

def transform_price(df, exchange_rate):
    """Membersihkan simbol '$', mengubah ke numerik, dan mengonversi ke Rupiah."""
    try:
        df['Price'] = df['Price'].astype(str).str.replace('$', '', regex=False)
        # errors='coerce' akan mengubah teks yang gagal dikonversi menjadi NaN (null)
        df['Price'] = pd.to_numeric(df['Price'], errors='coerce') * exchange_rate
        return df
    except Exception as e:
        print(f"Error saat transformasi harga: {e}")
        return df

def transform_rating(df):
    """Membersihkan teks pada kolom Rating menjadi float."""
    try:
        # Menghapus "Rating: ⭐ " dan " / 5"
        df['Rating'] = df['Rating'].astype(str).str.replace('Rating: ⭐ ', '', regex=False)
        df['Rating'] = df['Rating'].str.replace(' / 5', '', regex=False)
        df['Rating'] = pd.to_numeric(df['Rating'], errors='coerce')
        return df
    except Exception as e:
        print(f"Error saat transformasi rating: {e}")
        return df

def transform_colors(df):
    """Membersihkan teks pada kolom Colors menjadi angka."""
    try:
        df['Colors'] = df['Colors'].astype(str).str.replace(' Colors', '', regex=False)
        df['Colors'] = df['Colors'].str.replace(' Color', '', regex=False)
        df['Colors'] = pd.to_numeric(df['Colors'], errors='coerce')
        return df
    except Exception as e:
        print(f"Error saat transformasi colors: {e}")
        return df

def transform_size_and_gender(df):
    """Membersihkan awalan teks pada kolom Size dan Gender."""
    try:
        df['Size'] = df['Size'].astype(str).str.replace('Size: ', '', regex=False)
        df['Gender'] = df['Gender'].astype(str).str.replace('Gender: ', '', regex=False)
        return df
    except Exception as e:
        print(f"Error saat transformasi size dan gender: {e}")
        return df

def transform_data(raw_data, exchange_rate=16000):
    """Fungsi utama untuk mengeksekusi seluruh pipeline transformasi."""
    try:
        print("Memulai proses transformasi data...")
        df = transform_to_dataframe(raw_data)
        
        if df.empty:
            print("DataFrame kosong, transformasi dibatalkan.")
            return df
            
        # 1. Bersihkan nilai invalid yang diketahui
        df = clean_invalid_values(df)
        
        # 2. Transformasi tiap kolom
        df = transform_price(df, exchange_rate)
        df = transform_rating(df)
        df = transform_colors(df)
        df = transform_size_and_gender(df)
        
        # 3. Hapus data yang duplikat
        df = df.drop_duplicates()
        
        # 4. Hapus data kosong (Missing Values / NaN)
        df = df.dropna()
        
        # 5. Konversi tipe data akhir (Colors menjadi integer setelah NaN dihapus)
        df['Colors'] = df['Colors'].astype('int64')
        
        print(f"Transformasi selesai! Sisa data bersih: {len(df)} baris.")
        return df
        
    except Exception as e:
        print(f"Terjadi kesalahan fatal pada fungsi transform_data: {e}")
        return pd.DataFrame()