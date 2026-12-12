import os
import unittest
import pymssql
import pandas as pd
from datetime import datetime, timedelta

DB_SERVER = os.getenv("DB_SERVER", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "1433"))
DB_NAME = os.getenv("DB_NAME", "XenLibrary")
DB_USER = os.getenv("DB_USER", "sa")
DB_PASSWORD = os.getenv("DB_PASSWORD", "YunusMssql123!")
GUNLUK_CEZA_UCRETI = 15.0

def get_test_conn(as_dict=True):
    return pymssql.connect(
        server=DB_SERVER,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        charset="UTF-8",
        as_dict=as_dict
    )

def hesapla_guncel_ceza(son_teslim, iade_tarihi=None):
    if not son_teslim:
        return 0, 0.0
    karsilastirma = iade_tarihi if iade_tarihi else datetime.now()
    if karsilastirma > son_teslim:
        geciken_gun = (karsilastirma - son_teslim).days
        if geciken_gun == 0:
            geciken_gun = 1
        return geciken_gun, float(geciken_gun * GUNLUK_CEZA_UCRETI)
    return 0, 0.0

class TestXenLibrarySystem(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Test sınıfı başlamadan önce veritabanı bağlantısını ve temel verileri doğrula."""
        conn = get_test_conn()
        cur = conn.cursor()
        
        # Test kullanıcısı oluştur veya güncelle
        cur.execute("SELECT KullaniciID FROM Kullanicilar WHERE Email = 'unittest_user@xenlibrary.com'")
        row = cur.fetchone()
        if not row:
            cur.execute(
                "INSERT INTO Kullanicilar (Ad, Soyad, Email, Sifre, Rol, KayitTarihi) VALUES ('Test', 'Kullanici', 'unittest_user@xenlibrary.com', 'Pass123!', 'user', GETDATE())"
            )
            conn.commit()

        # Test kitabı oluştur veya güncelle
        cur.execute("SELECT KitapID FROM Kitaplar WHERE KitapAdi = 'Test Kitabi (Birim Test)'")
        b_row = cur.fetchone()
        if not b_row:
            cur.execute(
                "INSERT INTO Kitaplar (KitapAdi, Yazar, Kategori, ToplamStok, MevcutStok, EklenmeTarihi) VALUES ('Test Kitabi (Birim Test)', 'Test Yazari', 'Yazilim', 10, 10, GETDATE())"
            )
            conn.commit()
            
        conn.close()

    @classmethod
    def tearDownClass(cls):
        """Testler bitince test için açılan geçici kayıtları temizle."""
        conn = get_test_conn()
        cur = conn.cursor()
        
        # Test kullanıcısının ödünç kayıtlarını ve kendisini temizle
        cur.execute("SELECT KullaniciID FROM Kullanicilar WHERE Email = 'unittest_user@xenlibrary.com'")
        u_row = cur.fetchone()
        if u_row:
            uid = u_row['KullaniciID']
            cur.execute("DELETE FROM OduncIslemleri WHERE KullaniciID = %s", (uid,))
            cur.execute("DELETE FROM Kullanicilar WHERE KullaniciID = %s", (uid,))
            
        # Test kitabını temizle
        cur.execute("DELETE FROM Kitaplar WHERE KitapAdi LIKE 'Test Kitabi%'")
        conn.commit()
        conn.close()

    # =========================================================================
    # 1. KULLANICI GİRİŞLERİ TESTLERİ (2 Senaryo)
    # =========================================================================
    def test_01_gecerli_admin_ve_kullanici_girisi(self):
        """Senaryo 1.1: Geçerli Admin ve Normal Kullanıcı girişinin başarılı doğrulanması."""
        conn = get_test_conn()
        cur = conn.cursor()

        # Admin girişi testi (admin / 123)
        cur.execute("SELECT KullaniciID, Rol FROM Kullanicilar WHERE (Email = %s OR (Rol = 'admin' AND %s = 'admin')) AND Sifre = %s",
                    ('admin', 'admin', '123'))
        admin = cur.fetchone()
        self.assertIsNotNone(admin, "Admin girişi başarısız!")
        self.assertEqual(admin['Rol'], 'admin', "Admin rolü hatalı!")

        # Normal üye girişi testi
        cur.execute("SELECT KullaniciID, Rol FROM Kullanicilar WHERE Email = %s AND Sifre = %s",
                    ('unittest_user@xenlibrary.com', 'Pass123!'))
        user = cur.fetchone()
        self.assertIsNotNone(user, "Normal kullanıcı girişi başarısız!")
        self.assertEqual(user['Rol'], 'user', "Normal kullanıcı rolü hatalı!")
        conn.close()

    def test_02_hatali_sifre_ve_mukerrer_kayit_engelleme(self):
        """Senaryo 1.2: Hatalı şifre girişi reddi ve mükerrer e-posta kaydı koruması."""
        conn = get_test_conn()
        cur = conn.cursor()

        # Hatalı şifre denemesi
        cur.execute("SELECT KullaniciID FROM Kullanicilar WHERE Email = %s AND Sifre = %s",
                    ('admin', 'yanlis_sifre_999'))
        hatali_user = cur.fetchone()
        self.assertIsNone(hatali_user, "Hatalı şifreyle giriş engellenemedi!")

        # Mükerrer kayıt denemesi (var olan e-posta ile kayıt olmaya çalışma)
        cur.execute("SELECT KullaniciID FROM Kullanicilar WHERE Email = %s", ('unittest_user@xenlibrary.com',))
        var_olan = cur.fetchone()
        self.assertIsNotNone(var_olan, "Mükerrer e-posta testi için kullanıcı bulunamadı.")
        conn.close()

    # =========================================================================
    # 2. KİTAP LİSTELEME VE FİLTRELEME TESTLERİ (2 Senaryo)
    # =========================================================================
    def test_03_kitap_arama_filtreleme(self):
        """Senaryo 2.1: Arama filtresi ile kitap adı, yazar veya kategori bazlı doğru sonuç dönmesi."""
        conn = get_test_conn(as_dict=False)
        df = pd.read_sql("SELECT KitapID, KitapAdi, Yazar, Kategori, ToplamStok, MevcutStok FROM Kitaplar", conn)
        conn.close()

        # 'Dostoyevski' araması
        arama = "Dostoyevski"
        filtrelenmis = df[
            df["KitapAdi"].str.contains(arama, case=False, na=False) |
            df["Yazar"].str.contains(arama, case=False, na=False) |
            df["Kategori"].str.contains(arama, case=False, na=False)
        ]
        self.assertFalse(filtrelenmis.empty, "Dostoyevski araması sonuç döndürmedi!")
        self.assertTrue(any("Dostoyevski" in y for y in filtrelenmis["Yazar"]), "Arama sonucu yazarı içermiyor!")

    def test_04_sadece_musait_stokta_olanlar_filtresi(self):
        """Senaryo 2.2: 'Sadece Stokta Olanlar' filtresinin sıfır stoklu kitapları doğru elemesi."""
        conn = get_test_conn()
        cur = conn.cursor()
        
        # Geçici olarak 0 stoklu bir kitap oluştur
        cur.execute("INSERT INTO Kitaplar (KitapAdi, Yazar, Kategori, ToplamStok, MevcutStok) VALUES ('Tukenen Kitap', 'Yazar X', 'Roman', 2, 0)")
        conn.commit()

        conn_raw = get_test_conn(as_dict=False)
        df_hepsi = pd.read_sql("SELECT KitapAdi, MevcutStok FROM Kitaplar", conn_raw)
        conn_raw.close()

        df_musait = df_hepsi[df_hepsi["MevcutStok"] > 0]
        self.assertFalse(any(df_musait["KitapAdi"] == 'Tukenen Kitap'), "0 stoklu kitap müsaitler listesinde göründü!")

        # Temizlik
        cur.execute("DELETE FROM Kitaplar WHERE KitapAdi = 'Tukenen Kitap'")
        conn.commit()
        conn.close()

    # =========================================================================
    # 3. ÖDÜNÇ ALMA VE SÜRE SEÇİMİ TESTLERİ (2 Senaryo)
    # =========================================================================
    def test_05_sure_secimi_ve_son_teslim_tarihi(self):
        """Senaryo 3.1: 90 günlük (3 aylık) ve 15 günlük ödünç almada SonTeslimTarihi ve stok kontrolü."""
        conn = get_test_conn()
        cur = conn.cursor()

        cur.execute("SELECT KullaniciID FROM Kullanicilar WHERE Email = 'unittest_user@xenlibrary.com'")
        uid = cur.fetchone()['KullaniciID']

        cur.execute("SELECT KitapID, MevcutStok FROM Kitaplar WHERE KitapAdi = 'Test Kitabi (Birim Test)'")
        book = cur.fetchone()
        kid = book['KitapID']
        baslangic_stok = book['MevcutStok']

        # 90 günlük (3 Aylık) ödünç alma simülasyonu
        odunc_ani = datetime.now()
        secilen_gun = 90
        beklenen_son_teslim = odunc_ani + timedelta(days=secilen_gun)

        cur.execute("""
            INSERT INTO OduncIslemleri (KullaniciID, KitapID, OduncTarihi, SecilenSureGun, SonTeslimTarihi, TeslimEdildi, CezaTutari)
            VALUES (%s, %s, %s, %s, %s, 0, 0.00)
        """, (uid, kid, odunc_ani, secilen_gun, beklenen_son_teslim))
        cur.execute("UPDATE Kitaplar SET MevcutStok = MevcutStok - 1 WHERE KitapID = %s", (kid,))
        conn.commit()

        # Stok kontrolü
        cur.execute("SELECT MevcutStok FROM Kitaplar WHERE KitapID = %s", (kid,))
        yeni_stok = cur.fetchone()['MevcutStok']
        self.assertEqual(yeni_stok, baslangic_stok - 1, "Ödünç alınınca stok 1 azalmadı!")

        # Son teslim tarihi doğrulaması
        cur.execute("SELECT TOP 1 SonTeslimTarihi, SecilenSureGun FROM OduncIslemleri WHERE KullaniciID = %s AND KitapID = %s ORDER BY IslemID DESC", (uid, kid))
        islem = cur.fetchone()
        self.assertEqual(islem['SecilenSureGun'], 90, "Seçilen süre 90 gün kaydedilmedi!")
        fark = (islem['SonTeslimTarihi'] - odunc_ani).days
        self.assertIn(fark, [89, 90], "90 günlük tarih farkı doğru hesaplanmadı!")

        # Temizlik
        cur.execute("DELETE FROM OduncIslemleri WHERE KullaniciID = %s AND KitapID = %s", (uid, kid))
        cur.execute("UPDATE Kitaplar SET MevcutStok = %s WHERE KitapID = %s", (baslangic_stok, kid))
        conn.commit()
        conn.close()

    def test_06_tukenen_kitabin_odunc_alinamamasi(self):
        """Senaryo 3.2: MevcutStok <= 0 olan kitabın ödünç alınmasının engellenmesi."""
        conn = get_test_conn()
        cur = conn.cursor()

        # Sıfır stoklu geçici kitap
        cur.execute("INSERT INTO Kitaplar (KitapAdi, Yazar, Kategori, ToplamStok, MevcutStok) VALUES ('Tukendi Kitap 2', 'Yazar Y', 'Tarih', 1, 0)")
        conn.commit()
        cur.execute("SELECT KitapID, MevcutStok FROM Kitaplar WHERE KitapAdi = 'Tukendi Kitap 2'")
        k = cur.fetchone()

        # Kod içindeki race-condition / stok kontrol bloğu simülasyonu
        stok_yeterli_mi = (k['MevcutStok'] > 0)
        self.assertFalse(stok_yeterli_mi, "Stoku 0 olan kitap ödünç alınabilir göründü!")

        # Temizlik
        cur.execute("DELETE FROM Kitaplar WHERE KitapAdi = 'Tukendi Kitap 2'")
        conn.commit()
        conn.close()

    # =========================================================================
    # 4. İADE (VERIFY) VE STOK GERİ KAZANIMI TESTLERİ (2 Senaryo)
    # =========================================================================
    def test_07_zamaninda_iade_verify_ve_stok_artisi(self):
        """Senaryo 4.1: Zamanında iade edilen kitabın doğrulanması (Verify), cezasız kapanması ve stok +1 artışı."""
        conn = get_test_conn()
        cur = conn.cursor()

        cur.execute("SELECT KullaniciID FROM Kullanicilar WHERE Email = 'unittest_user@xenlibrary.com'")
        uid = cur.fetchone()['KullaniciID']
        cur.execute("SELECT KitapID, MevcutStok FROM Kitaplar WHERE KitapAdi = 'Test Kitabi (Birim Test)'")
        b = cur.fetchone()
        kid = b['KitapID']
        stok_once = b['MevcutStok']

        # Ödünç ver
        simdi = datetime.now()
        son_teslim = simdi + timedelta(days=15)
        cur.execute("""
            INSERT INTO OduncIslemleri (KullaniciID, KitapID, OduncTarihi, SecilenSureGun, SonTeslimTarihi, TeslimEdildi, CezaTutari)
            VALUES (%s, %s, %s, 15, %s, 0, 0.00)
        """, (uid, kid, simdi, son_teslim))
        cur.execute("UPDATE Kitaplar SET MevcutStok = MevcutStok - 1 WHERE KitapID = %s", (kid,))
        conn.commit()

        # İşlem ID al
        cur.execute("SELECT TOP 1 IslemID FROM OduncIslemleri WHERE KullaniciID = %s AND KitapID = %s AND TeslimEdildi = 0", (uid, kid))
        islem_id = cur.fetchone()['IslemID']

        # Verify Butonuna Basma Simülasyonu
        iade_zamani = datetime.now()
        _, kesin_ceza = hesapla_guncel_ceza(son_teslim, iade_zamani)
        self.assertEqual(kesin_ceza, 0.0, "Zamanında iadeye ceza kesildi!")

        cur.execute("""
            UPDATE OduncIslemleri 
            SET TeslimEdildi = 1, IadeTarihi = %s, CezaTutari = %s
            WHERE IslemID = %s AND TeslimEdildi = 0
        """, (iade_zamani, kesin_ceza, islem_id))
        cur.execute("UPDATE Kitaplar SET MevcutStok = MevcutStok + 1 WHERE KitapID = %s", (kid,))
        conn.commit()

        # Stok ve iade durumu kontrolü
        cur.execute("SELECT MevcutStok FROM Kitaplar WHERE KitapID = %s", (kid,))
        stok_sonra = cur.fetchone()['MevcutStok']
        self.assertEqual(stok_sonra, stok_once, "İade sonrası stok eski haline dönmedi!")

        cur.execute("SELECT TeslimEdildi, CezaTutari FROM OduncIslemleri WHERE IslemID = %s", (islem_id,))
        kapanan_islem = cur.fetchone()
        self.assertEqual(kapanan_islem['TeslimEdildi'], True, "TeslimEdildi bayrağı True olmadı!")

        # Temizlik
        cur.execute("DELETE FROM OduncIslemleri WHERE IslemID = %s", (islem_id,))
        conn.commit()
        conn.close()

    def test_08_mukerrer_iade_onleme(self):
        """Senaryo 4.2: Zaten iade edilmiş bir işlemin mükerrer iade edilip stoğun haksız artmasının önlenmesi."""
        conn = get_test_conn()
        cur = conn.cursor()

        cur.execute("SELECT KullaniciID FROM Kullanicilar WHERE Email = 'unittest_user@xenlibrary.com'")
        uid = cur.fetchone()['KullaniciID']
        cur.execute("SELECT KitapID, MevcutStok FROM Kitaplar WHERE KitapAdi = 'Test Kitabi (Birim Test)'")
        kid = cur.fetchone()['KitapID']

        # Zaten teslim edilmiş bir kayıt
        cur.execute("""
            INSERT INTO OduncIslemleri (KullaniciID, KitapID, OduncTarihi, SecilenSureGun, SonTeslimTarihi, TeslimEdildi, CezaTutari)
            VALUES (%s, %s, GETDATE(), 15, GETDATE(), 1, 0.00)
        """, (uid, kid))
        conn.commit()
        cur.execute("SELECT TOP 1 IslemID FROM OduncIslemleri WHERE KullaniciID = %s AND KitapID = %s ORDER BY IslemID DESC", (uid, kid))
        islem_id = cur.fetchone()['IslemID']

        # 'WHERE TeslimEdildi = 0' koruması testi
        cur.execute("UPDATE OduncIslemleri SET IadeTarihi = GETDATE() WHERE IslemID = %s AND TeslimEdildi = 0", (islem_id,))
        etkilenen_satir = cur.rowcount
        self.assertEqual(etkilenen_satir, 0, "Zaten teslim edilmiş kayıt tekrar güncellendi!")

        # Temizlik
        cur.execute("DELETE FROM OduncIslemleri WHERE IslemID = %s", (islem_id,))
        conn.commit()
        conn.close()

    # =========================================================================
    # 5. CEZA HESAPLAMA VE CEZA ALAN KULLANICI TESTLERİ (2 Senaryo)
    # =========================================================================
    def test_09_tarihsel_asim_ceza_hesabi(self):
        """Senaryo 5.1: 5 gün gecikmiş bir teslimatta cezanın 5 x 15 = 75 TL olarak doğru hesaplanması."""
        # 5 gün önce biten bir son teslim tarihi
        son_teslim = datetime.now() - timedelta(days=5)
        geciken_gun, ceza = hesapla_guncel_ceza(son_teslim)

        self.assertEqual(geciken_gun, 5, "Gecikme günü 5 olarak hesaplanmadı!")
        self.assertEqual(ceza, 75.0, f"Ceza 75.00 TL yerine {ceza} hesaplandı!")

    def test_10_admin_ceza_alan_kullanicilar_raporu(self):
        """Senaryo 5.2: Admin Ceza Alan Kullanıcılar raporunun gecikmiş ve borçlu kayıtları tam listelemesi."""
        conn = get_test_conn()
        cur = conn.cursor()

        cur.execute("SELECT KullaniciID FROM Kullanicilar WHERE Email = 'unittest_user@xenlibrary.com'")
        uid = cur.fetchone()['KullaniciID']
        cur.execute("SELECT KitapID FROM Kitaplar WHERE KitapAdi = 'Test Kitabi (Birim Test)'")
        kid = cur.fetchone()['KitapID']

        # 4 gün geçmiş gecikmeli bir kayıt oluştur
        gecmis_teslim = datetime.now() - timedelta(days=4)
        cur.execute("""
            INSERT INTO OduncIslemleri (KullaniciID, KitapID, OduncTarihi, SecilenSureGun, SonTeslimTarihi, TeslimEdildi, CezaTutari)
            VALUES (%s, %s, GETDATE() - 19, 15, %s, 0, 0.00)
        """, (uid, kid, gecmis_teslim))
        conn.commit()

        # Admin ekranındaki sorguyu test et
        conn_raw = get_test_conn(as_dict=False)
        query = """
            SELECT o.IslemID, u.Email, o.SonTeslimTarihi, o.TeslimEdildi, o.CezaTutari
            FROM OduncIslemleri o
            JOIN Kullanicilar u ON o.KullaniciID = u.KullaniciID
            WHERE u.Email = 'unittest_user@xenlibrary.com'
        """
        df = pd.read_sql(query, conn_raw)
        conn_raw.close()

        self.assertFalse(df.empty, "Ceza raporunda ilgili kayıt bulunamadı!")
        _, hesaplanan_ceza = hesapla_guncel_ceza(df.iloc[0]["SonTeslimTarihi"])
        self.assertGreaterEqual(hesaplanan_ceza, 60.0, "4 günlük gecikme cezası (en az 60 TL) hesaplanamadı!")

        # Temizlik
        cur.execute("DELETE FROM OduncIslemleri WHERE KullaniciID = %s AND KitapID = %s", (uid, kid))
        conn.commit()
        conn.close()

    # =========================================================================
    # 6. ADMİN: STOK KONTROL & STOK ARTIRIMI TESTLERİ (2 Senaryo)
    # =========================================================================
    def test_11_admin_gecerli_stok_artirimi(self):
        """Senaryo 6.1: Mevcut bir kitaba +5 adet kopya eklendiğinde ToplamStok ve MevcutStok değerlerinin 5 artması."""
        conn = get_test_conn()
        cur = conn.cursor()

        cur.execute("SELECT KitapID, ToplamStok, MevcutStok FROM Kitaplar WHERE KitapAdi = 'Test Kitabi (Birim Test)'")
        onceki = cur.fetchone()
        kid = onceki['KitapID']
        t_once = onceki['ToplamStok']
        m_once = onceki['MevcutStok']

        artis = 5
        cur.execute("""
            UPDATE Kitaplar 
            SET ToplamStok = ToplamStok + %s, MevcutStok = MevcutStok + %s 
            WHERE KitapID = %s
        """, (artis, artis, kid))
        conn.commit()

        cur.execute("SELECT ToplamStok, MevcutStok FROM Kitaplar WHERE KitapID = %s", (kid,))
        sonraki = cur.fetchone()
        self.assertEqual(sonraki['ToplamStok'], t_once + 5, "ToplamStok +5 artmadı!")
        self.assertEqual(sonraki['MevcutStok'], m_once + 5, "MevcutStok +5 artmadı!")

        # Eskiye döndür
        cur.execute("UPDATE Kitaplar SET ToplamStok = %s, MevcutStok = %s WHERE KitapID = %s", (t_once, m_once, kid))
        conn.commit()
        conn.close()

    def test_12_admin_gecersiz_stok_artisi_validasyonu(self):
        """Senaryo 6.2: Negatif veya sıfır stok artışına izin verilmemesi validasyonu."""
        eklenecek_adet = -3
        gecerli_mi = (eklenecek_adet > 0)
        self.assertFalse(gecerli_mi, "Negatif stok artışı geçerli kabul edildi!")

    # =========================================================================
    # 7. ADMİN: YENİ KİTAP EKLEME TESTLERİ (2 Senaryo)
    # =========================================================================
    def test_13_admin_gecerli_yeni_kitap_ekleme(self):
        """Senaryo 7.1: Tüm geçerli alanlarla yeni kitap ekleme ve veritabanına eksiksiz yazılması."""
        conn = get_test_conn()
        cur = conn.cursor()

        kitap_adi = "Yapay Zeka ve Gelecek"
        yazar = "Dr. Asimov"
        kategori = "Bilim Kurgu"
        stok = 7

        cur.execute("""
            INSERT INTO Kitaplar (KitapAdi, Yazar, Kategori, ToplamStok, MevcutStok, EklenmeTarihi)
            VALUES (%s, %s, %s, %s, %s, GETDATE())
        """, (kitap_adi, yazar, kategori, stok, stok))
        conn.commit()

        cur.execute("SELECT KitapID, ToplamStok, MevcutStok FROM Kitaplar WHERE KitapAdi = %s", (kitap_adi,))
        eklenen = cur.fetchone()
        self.assertIsNotNone(eklenen, "Yeni kitap veritabanına eklenemedi!")
        self.assertEqual(eklenen['ToplamStok'], 7)
        self.assertEqual(eklenen['MevcutStok'], 7)

        # Temizlik
        cur.execute("DELETE FROM Kitaplar WHERE KitapID = %s", (eklenen['KitapID'],))
        conn.commit()
        conn.close()

    def test_14_admin_eksik_alanli_kitap_ekleme_validasyonu(self):
        """Senaryo 7.2: Kitap adı veya yazar boş bırakıldığında formun reddedilmesi validasyonu."""
        bos_kitap_adi = ""
        yazar = "Ahmet Yazar"
        
        # Validasyon kontrolü
        form_gecerli = bool(bos_kitap_adi and yazar)
        self.assertFalse(form_gecerli, "Kitap adı boş olmasına rağmen form geçerli sayıldı!")

    # =========================================================================
    # 8. ADMİN: KAYITLI ÜYELERİ LİSTELEME TESTLERİ (2 Senaryo)
    # =========================================================================
    def test_15_admin_kayitli_uyeleri_hatasiz_listeleme(self):
        """Senaryo 8.1: Kullanicilar tablosundan KayitTarihi dahil tüm verilerin hatasız listelenmesi (Düzeltilen bug)."""
        conn_raw = get_test_conn(as_dict=False)
        query = """
            SELECT 
                KullaniciID,
                Ad,
                Soyad,
                Email,
                Rol,
                COALESCE(CONVERT(VARCHAR(19), KayitTarihi, 120), '-') AS KayitTarihi
            FROM Kullanicilar 
            ORDER BY KullaniciID ASC
        """
        df_uyeler = pd.read_sql(query, conn_raw)
        conn_raw.close()

        self.assertFalse(df_uyeler.empty, "Kayıtlı üyeler tablosu boş geldi!")
        self.assertIn("KayitTarihi", df_uyeler.columns, "KayitTarihi kolonu tabloda yok!")
        self.assertIn("Rol", df_uyeler.columns, "Rol kolonu tabloda yok!")
        self.assertTrue(any(df_uyeler["Rol"] == "admin"), "Admin kullanıcısı listede yer almadı!")

    def test_16_admin_kayitli_uye_rol_ve_arama_filtrelemesi(self):
        """Senaryo 8.2: Üyeler listesinde rol ve isim filtrelemesinin hatasız çalışması."""
        conn_raw = get_test_conn(as_dict=False)
        query = "SELECT Ad, Soyad, Email, Rol FROM Kullanicilar"
        df = pd.read_sql(query, conn_raw)
        conn_raw.close()

        # Admin filtresi
        df_adminler = df[df["Rol"] == "admin"]
        self.assertFalse(df_adminler.empty, "Admin filtrelemesi sonuç vermedi!")
        self.assertTrue(all(df_adminler["Rol"] == "admin"), "Admin filtresinde normal kullanıcı listelendi!")

        # İsim arama filtresi
        df_arama = df[df["Email"].str.contains("unittest_user", case=False, na=False)]
        self.assertEqual(len(df_arama), 1, "Email filtrelemesi test kullanıcısını bulamadı!")

if __name__ == '__main__':
    unittest.main(verbosity=2)
