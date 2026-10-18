import pyodbc

# MSSQL Bağlantı Fonksiyonu
def get_connection():
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=. ;"  # Local sunucu
        "DATABASE=XenLibraryDB;"  # Veritabanı adı
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)

# Toplu Kitap Veri Listesi: (Kitap Başlığı, ISBN, Yazar Adı, Yazar Soyadı, Kategori Adı)
kitaplar_veri = [
    # 📚 ROMAN (10 Kitap)
    ("Suç ve Ceza", "9789750719387", "Fyodor", "Dostoyevski", "Roman"),
    ("Sefiller", "9789750504128", "Victor", "Hugo", "Roman"),
    ("Şeker Portakalı", "9789750738600", "Jose Mauro de", "Vasconcelos", "Roman"),
    ("Simyacı", "9789750726439", "Paulo", "Coelho", "Roman"),
    ("Bülbülü Öldürmek", "9789750737030", "Harper", "Lee", "Roman"),
    ("Gurur ve Önyargı", "9789750719394", "Jane", "Austen", "Roman"),
    ("Kürk Mantolu Madonna", "9789753638029", "Sabahattin", "Ali", "Roman"),
    ("İnce Memed 1", "9789750807220", "Yaşar", "Kemal", "Roman"),
    ("Tutunamayanlar", "9789754700114", "Oğuz", "Atay", "Roman"),
    ("Yüzyıllık Yalnızlık", "9789750719400", "Gabriel Garcia", "Marquez", "Roman"),

    # 🚀 BİLİM KURGU (10 Kitap)
    ("1984", "9789750718533", "George", "Orwell", "Bilim Kurgu"),
    ("Cesur Yeni Dünya", "9789756902165", "Aldous", "Huxley", "Bilim Kurgu"),
    ("Dune", "9786053755319", "Frank", "Herbert", "Bilim Kurgu"),
    ("Fahrenheit 451", "9786053757825", "Ray", "Bradbury", "Bilim Kurgu"),
    ("Vakıf", "9786053756286", "Isaac", "Asimov", "Bilim Kurgu"),
    ("Neuromancer", "9786053759000", "William", "Gibson", "Bilim Kurgu"),
    ("Otostopçunun Galaksi Rehberi", "9789755702209", "Douglas", "Adams", "Bilim Kurgu"),
    ("Android'ler Elektrikli Koyun Düşler Mi?", "9786053758000", "Philip K.", "Dick", "Bilim Kurgu"),
    ("Mülksüzler", "9789753421234", "Ursula K.", "Le Guin", "Bilim Kurgu"),
    ("Zaman Makinesi", "9786053758500", "H.G.", "Wells", "Bilim Kurgu"),

    # 📜 TARİH (10 Kitap)
    ("Sapiens: İnsan Türünün Kısa Bir Tarihi", "9786054729074", "Yuval Noah", "Harari", "Tarih"),
    ("Devlet-i Aliyye Cilt 1", "9786053603412", "Halil", "İnalcık", "Tarih"),
    ("İber Ortaylı ile Yakın Tarihin Gerçekleri", "9786050803500", "İlber", "Ortaylı", "Tarih"),
    ("Tüfek, Mikrop ve Çelik", "9789755990262", "Jared", "Diamond", "Tarih"),
    ("Ortadoğu Tarihi", "9789750500000", "Bernard", "Lewis", "Tarih"),
    ("Savaş Tarihi", "9786053600000", "John", "Keegan", "Tarih"),
    ("Gazi Mustafa Kemal Atatürk", "9786050827285", "İlber", "Ortaylı", "Tarih"),
    ("Osmanlı İmparatorluğu Klasik Çağ", "9789750800000", "Halil", "İnalcık", "Tarih"),
    ("Uygarlıkların Grameri", "9789750801111", "Fernand", "Braudel", "Tarih"),
    ("Dünya Tarihi", "9789750502222", "William H.", "McNeill", "Tarih"),

    # 🧠 FELSEFE (10 Kitap)
    ("Devlet", "9789754582345", "Platon", "(Eflatun)", "Felsefe"),
    ("Böyle Buyurdu Zerdüşt", "9789754580000", "Friedrich", "Nietzsche", "Felsefe"),
    ("Bölüm Büyüklüğü ve Metod Üzerine Söylem", "9789754581111", "Rene", "Descartes", "Felsefe"),
    ("Toplum Sözleşmesi", "9789754582222", "Jean-Jacques", "Rousseau", "Felsefe"),
    ("Sofie'nin Dünyası", "9789755106000", "Jostein", "Gaarder", "Felsefe"),
    ("Etika", "9789753420000", "Baruch", "Spinoza", "Felsefe"),
    ("Varoluşçuluk", "9789751000000", "Jean-Paul", "Sartre", "Felsefe"),
    ("Yabancı", "9789750720000", "Albert", "Camus", "Felsefe"),
    ("Nikomakhos'a Etik", "9789754583333", "Aristoteles", "", "Felsefe"),
    ("Saf Aklın Eleştirisi", "9789753424444", "Immanuel", "Kant", "Felsefe"),

    # 🧘 PSİKOLOJİ (10 Kitap)
    ("İnsanın Anlam Arayışı", "9786053753000", "Viktor E.", "Frankl", "Psikoloji"),
    ("Bilinçaltının Gücü", "9789752750000", "Joseph", "Murphy", "Psikoloji"),
    ("Psikanaliz Üzerine", "9789755330000", "Sigmund", "Freud", "Psikoloji"),
    ("Köpek Gibi Büyütülmüş Çocuk", "9786050000000", "Bruce D.", "Perry", "Psikoloji"),
    ("Sevme Sanatı", "9789754585555", "Erich", "Fromm", "Psikoloji"),
    ("Beden Kayıt Tutarak Yaşar", "9786050001111", "Bessel A.", "van der Kolk", "Psikoloji"),
    ("Akış (Flow)", "9786050002222", "Mihaly", "Csikszentmihalyi", "Psikoloji"),
    ("İnsan Olmak", "9789751003333", "Engin", "Geçtan", "Psikoloji"),
    ("Hızlı ve Yavaş Düşünme", "9786053604444", "Daniel", "Kahneman", "Psikoloji"),
    ("Dürtme (Nudge)", "9786053605555", "Richard H.", "Thaler", "Psikoloji")
]

def toplu_kitap_ekle():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        stok_toplam = 0

        print("🚀 Kitap yükleme işlemi başladı...\n")

        for baslik, isbn, yazar_ad, yazar_soyad, kategori_adi in kitaplar_veri:
            # 1. Kategori kontrolü/ekleme
            cursor.execute("SELECT KategoriID FROM Kategoriler WHERE KategoriAdi = ?", (kategori_adi,))
            row_kat = cursor.fetchone()
            if row_kat:
                kategori_id = row_kat[0]
            else:
                cursor.execute("INSERT INTO Kategoriler (KategoriAdi) OUTPUT INSERTED.KategoriID VALUES (?)", (kategori_adi,))
                kategori_id = cursor.fetchone()[0]

            # 2. Yazar kontrolü/ekleme
            cursor.execute("SELECT YazarID FROM Yazarlar WHERE Ad = ? AND Soyad = ?", (yazar_ad, yazar_soyad))
            row_yazar = cursor.fetchone()
            if row_yazar:
                yazar_id = row_yazar[0]
            else:
                cursor.execute("INSERT INTO Yazarlar (Ad, Soyad) OUTPUT INSERTED.YazarID VALUES (?, ?)", (yazar_ad, yazar_soyad))
                yazar_id = cursor.fetchone()[0]

            # 3. Kitap kontrolü/ekleme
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

            # 4. Her kitaba otomatik 2 adet fiziksel Müsait Kopya (stok) oluşturma
            cursor.execute("INSERT INTO Kopyalar (KitapID, Durum) VALUES (?, 'Musait')", (kitap_id,))
            cursor.execute("INSERT INTO Kopyalar (KitapID, Durum) VALUES (?, 'Musait')", (kitap_id,))
            stok_toplam += 2

            print(f"✅ Eklendi: [{kategori_adi}] {baslik} - {yazar_ad} {yazar_soyad}")

        conn.commit()
        conn.close()
        print(f"\n🎉 İşlem Başarıyla Tamamlandı!")
        print(f"Totalde 50 Kitap ve {stok_toplam} adet fiziksel stok (Kopya) veritabanına işlendi.")

    except Exception as e:
        print(f"❌ Hata Oluştu: {e}")

if __name__ == "__main__":
    toplu_kitap_ekle()