import pyodbc

# MSSQL Bağlantı Fonksiyonu
def get_connection():
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=. ;"                # Local sunucu
        "DATABASE=XenLibraryDB;"    # Veritabanı adı
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)

# Agatha Christie Kitap Listesi (Kitap Adı, ISBN)
agatha_kitaplari = [
    ("Doğu Ekspresinde Cinayet", "9789755700011"),
    ("On Küçük Zenci (Ve Sonra Hiçbiri Kalmadı)", "9789755700028"),
    ("Roger Ackroyd Cinayeti", "9789755700035"),
    ("Nil'de Ölüm", "9789755700042"),
    ("ABC Cinayetleri", "9789755700059"),
    ("Styles'taki Esrarengiz Olay", "9789755700066"),
    ("Gece Yarısı Cinayeti", "9789755700073"),
    ("Eski Malikanedeki Dehşet", "9789755700080"),
    ("Üç Yanlış Üç Ceset", "9789755700097"),
    ("Acı Kahve", "9789755700103"),
    ("Ölümle Randevu", "9789755700110"),
    ("Şeytan Dönemeci", "9789755700127"),
    ("Cinayet İlanı", "9789755700134"),
    ("Büyük Dörtler", "9789755700141"),
    ("Dersimiz Cinayet", "9789755700158"),
    ("Masadaki Ceset", "9789755700165"),
    ("Güneşin Altında", "9789755700172"),
    ("N Veya M?", "9789755700189"),
    ("Sıfıra Doğru", "9789755700196"),
    ("Yılanın Isırığı", "9789755700202"),
    ("Ayna Kırıldı", "9789755700219"),
    ("Cinayetler Kulübü", "9789755700226"),
    ("Ölüm Sessiz Geldi", "9789755700233"),
    ("Filçedeki Dehşet", "9789755700240"),
    ("Ateş Kanatlı Melek", "9789755700257"),
    ("Beş Küçük Domuz", "9789755700264"),
    ("Hallowe'en Partisi", "9789755700271"),
    ("Kayıp Arayan Çocuk", "9789755700288"),
    ("Perde: Poirot'nun Son Davası", "9789755700295"),
    ("Uyuyan Ölüm", "9789755700301")
]

def agatha_kitaplarini_yukle():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        kategori_adi = "Polisiye"
        yazar_ad = "Agatha"
        yazar_soyad = "Christie"
        stok_toplam = 0

        print("🔍 Kategori ve Yazar kontrol ediliyor...")

        # 1. Kategori Kontrolü / Ekleme
        cursor.execute("SELECT KategoriID FROM Kategoriler WHERE KategoriAdi = ?", (kategori_adi,))
        row_kat = cursor.fetchone()
        if row_kat:
            kategori_id = row_kat[0]
        else:
            cursor.execute("INSERT INTO Kategoriler (KategoriAdi) OUTPUT INSERTED.KategoriID VALUES (?)", (kategori_adi,))
            kategori_id = cursor.fetchone()[0]

        # 2. Yazar Kontrolü / Ekleme
        cursor.execute("SELECT YazarID FROM Yazarlar WHERE Ad = ? AND Soyad = ?", (yazar_ad, yazar_soyad))
        row_yazar = cursor.fetchone()
        if row_yazar:
            yazar_id = row_yazar[0]
        else:
            cursor.execute("INSERT INTO Yazarlar (Ad, Soyad) OUTPUT INSERTED.YazarID VALUES (?, ?)", (yazar_ad, yazar_soyad))
            yazar_id = cursor.fetchone()[0]

        print("🚀 Agatha Christie kitapları yükleniyor...\n")

        for baslik, isbn in agatha_kitaplari:
            # Kitap kontrolü
            cursor.execute("SELECT KitapID FROM Kitaplar WHERE ISBN = ?", (isbn,))
            row_kitap = cursor.fetchone()
            if row_kitap:
                kitap_id = row_kitap[0]
            else:
                cursor.execute("""
                    INSERT INTO Kitaplar (ISBN, Baslik, YazarID, KategoriID) 
                    OUTPUT INSERTED.KitapID 
                    VALUES (?, ?, ?, ?)
                """, (isbn, baslik, yazar_id, kategori_id))
                kitap_id = cursor.fetchone()[0]

                # Otomatik 2 adet fiziksel kopya oluşturma
                cursor.execute("INSERT INTO Kopyalar (KitapID, Durum) VALUES (?, 'Musait')", (kitap_id,))
                cursor.execute("INSERT INTO Kopyalar (KitapID, Durum) VALUES (?, 'Musait')", (kitap_id,))
                stok_toplam += 2

            print(f"🕵️‍♀️ Eklendi: {baslik}")

        conn.commit()
        conn.close()
        print(f"\n🎉 İşlem Tamamlandı! Agatha Christie'nin 30 kitabı ve {stok_toplam} adet kopya veritabanına işlendi.")

    except Exception as e:
        print(f"❌ Hata Oluştu: {e}")

if __name__ == "__main__":
    agatha_kitaplarini_yukle()