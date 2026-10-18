import streamlit as st
import pyodbc
import pandas as pd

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

st.set_page_config(page_title="Xen Library - Vintage Archive", layout="wide", page_icon="🏛️")

# ==========================================
# 🏛️ VINTAGE & KÜLT KÜTÜPHANE ÖZEL CSS STİLİ
# ==========================================
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Archivo:ital,wght@0,300;0,400;0,600;0,700;1,400&family=Playfair+Display:ital,wght@0,600;0,700;1,400&display=swap');

    /* Genel Arka Plan ve Antika Kağıt Tonları */
    .stApp {
        background-color: #1c1815; /* Derin ahşap/kahve tonu */
        color: #e6dfd5; /* Eski parşömen metin rengi */
        font-family: 'Archivo', sans-serif;
    }

    /* Başlıklar İçin Klasik Serif Font */
    h1, h2, h3 {
        font-family: 'Playfair Display', serif !important;
        color: #d4af37 !important; /* Antika Altın Sarısı */
        letter-spacing: 0.5px;
    }

    /* Sidebar (Kenar Çubuğu) - Klasik Kütüphane Odası Havası */
    [data-testid="stSidebar"] {
        background-color: #14110f;
        border-right: 1px solid #3a3229;
    }
    
    [data-testid="stSidebar"] .stMarkdown {
        color: #c2b8a3;
    }

    [data-testid="stSidebar"] hr {
        border-color: #3a3229;
    }

    /* Vintage Deri & Ahşap Tonlarında Butonlar */
    .stButton > button {
        background: linear-gradient(135deg, #4a3525 0%, #2c1f14 100%);
        color: #f4ebd0;
        border: 1px solid #d4af37;
        border-radius: 4px;
        font-family: 'Archivo', sans-serif;
        font-weight: 600;
        letter-spacing: 0.5px;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #d4af37 0%, #aa8c2c 100%);
        color: #1c1815;
        border-color: #f4ebd0;
        transform: translateY(-1px);
    }

    /* Metrik Kartları (Antika Çerçeve Havası) */
    [data-testid="stMetric"] {
        background-color: #241f1b;
        border: 1px solid #3a3229;
        padding: 16px;
        border-radius: 6px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    
    [data-testid="stMetricLabel"] {
        font-family: 'Archivo', sans-serif;
        font-size: 14px !important;
        color: #a89f91;
    }
    
    [data-testid="stMetricValue"] {
        font-family: 'Playfair Display', serif;
        font-size: 26px !important;
        color: #d4af37 !important;
    }

    /* Tablo ve Veri Alanları */
    [data-testid="stDataFrame"] {
        border-radius: 6px;
        border: 1px solid #3a3229;
        background-color: #241f1b;
    }

    /* Form Giriş Alanları */
    input, select, textarea {
        background-color: #241f1b !important;
        color: #f4ebd0 !important;
        border: 1px solid #4a3d30 !important;
        border-radius: 4px !important;
        font-family: 'Archivo', sans-serif !important;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🏛️ XEN LİBRARY // VINTAGE ARCHIVE")

# Session State ile Oturum Kontrolü (Authentication)
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'user_role' not in st.session_state:
    st.session_state['user_role'] = None
if 'user_id' not in st.session_state:
    st.session_state['user_id'] = None
if 'user_name' not in st.session_state:
    st.session_state['user_name'] = ""

# ==========================================
# 🔑 OTURUM AÇMA / GİRİŞ SİSTEMİ (AUTHENTICATION)
# ==========================================
if not st.session_state['logged_in']:
    st.subheader("📜 Kütüphane Kapısı // Giriş")
    
    col_login1, col_login2 = st.columns([1, 2])
    with col_login1:
        giris_turu = st.radio("Ziyaretçi Statüsü:", ["Kütüphaneci (Yönetici)", "Üye Girişi"])
        
        if giris_turu == "Kütüphaneci (Yönetici)":
            with st.form("kutuphaneci_login"):
                sifre = st.text_input("Yönetici Anahtarı:", type="password")
                btn_login = st.form_submit_button("Kapıyı Aç", type="primary", width='stretch')
                if btn_login:
                    if sifre == "admin123":
                        st.session_state['logged_in'] = True
                        st.session_state['user_role'] = "Kütüphaneci"
                        st.session_state['user_name'] = "Baş Kütüphaneci"
                        st.rerun()
                    else:
                        st.error("❌ Hatalı yönetici anahtarı! (Varsayılan: admin123)")

        else:
            with st.form("uye_login"):
                eposta = st.text_input("E-posta Adresi:")
                uye_sifre = st.text_input("Şifre:", type="password")
                btn_uye_login = st.form_submit_button("Üye Girişi Yap", type="primary", width='stretch')
                if btn_uye_login:
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("""
                            SELECT UyeID, Ad, Soyad, ISNULL(Durum, 'Aktif') FROM Uyeler 
                            WHERE Eposta = ? AND (Sifre = ? OR (Sifre IS NULL AND ? = '1234'))
                        """, (eposta, uye_sifre, uye_sifre))
                        row = cursor.fetchone()
                        conn.close()

                        if row:
                            if row[3] == "Pasif":
                                st.error("❌ Üyeliğiniz pasif duruma getirilmiştir.")
                            else:
                                st.session_state['logged_in'] = True
                                st.session_state['user_role'] = "Üye"
                                st.session_state['user_id'] = row[0]
                                st.session_state['user_name'] = f"{row[1]} {row[2]}"
                                st.rerun()
                        else:
                            st.error("❌ Hatalı E-posta veya Şifre! (Varsayılan Şifre: 1234)")
                    except Exception as e:
                        st.error(f"Giriş hatası: {e}")
    st.stop()

# Sidebar Kullanıcı Bilgisi ve Çıkış
st.sidebar.markdown(f"**📚 Ziyaretçi:** `{st.session_state['user_name']}`")
st.sidebar.caption(f"Rol: [{st.session_state['user_role']}]")
if st.sidebar.button("🚪 Kütüphaneden Ayrıl", width='stretch'):
    st.session_state['logged_in'] = False
    st.session_state['user_role'] = None
    st.session_state['user_id'] = None
    st.session_state['user_name'] = ""
    st.rerun()

st.sidebar.markdown("---")

# ==========================================
# 1. KÜTÜPHANECİ PANELİ (YÖNETİM)
# ==========================================
if st.session_state['user_role'] == "Kütüphaneci":
    st.sidebar.subheader("🗂️ Arşiv Masası")
    islem = st.sidebar.selectbox("İşlem Seçin:", [
        "Ödünç Kitap Verme",
        "Kitap İade Alma", 
        "Kitap & Kopya Yönetimi (Pasife Alma Dahi)", 
        "Üye Yönetimi & Cezalar",
        "Raporlar ve Analizler"
    ])

    # A. ÖDÜNÇ VERME İŞLEMİ
    if islem == "Ödünç Kitap Verme":
        st.header("📖 Kitap Ödünç Verme İşlemi")
        st.info("Kural: Cezası bulunan veya pasif üyeler kitap ödünç alamaz.")

        try:
            conn = get_connection()
            uyeler_df = pd.read_sql("""
                SELECT UyeID, Ad + ' ' + Soyad + ' (Ceza: ' + CAST(CezaMiktari AS NVARCHAR) + ' TL)' AS Bilgi 
                FROM Uyeler WHERE ISNULL(Durum, 'Aktif') = 'Aktif'
            """, conn)
            kopyalar_df = pd.read_sql("""
                SELECT k.KopyaID, kt.Baslik + ' (Kopya ID: ' + CAST(k.KopyaID AS NVARCHAR) + ')' AS Bilgi 
                FROM Kopyalar k 
                JOIN Kitaplar kt ON k.KitapID = kt.KitapID 
                WHERE k.Durum = 'Musait' AND ISNULL(kt.Durum, 'Aktif') = 'Aktif'
            """, conn)
            conn.close()

            if uyeler_df.empty or kopyalar_df.empty:
                st.warning("Veritabanında müsait kopya veya aktif üye bulunamadı.")
            else:
                col1, col2 = st.columns(2)
                with col1:
                    secilen_uye = st.selectbox("Ödünç Alacak Üye:", uyeler_df['Bilgi'])
                with col2:
                    secilen_kopya = st.selectbox("Müsait Kitap Kopyası:", kopyalar_df['Bilgi'])

                if st.button("Ödünç İşlemini Onayla", type="primary"):
                    uye_id = int(uyeler_df[uyeler_df['Bilgi'] == secilen_uye]['UyeID'].values[0])
                    kopya_id = int(kopyalar_df[kopyalar_df['Bilgi'] == secilen_kopya]['KopyaID'].values[0])

                    conn = get_connection()
                    cursor = conn.cursor()
                    try:
                        cursor.execute("EXEC sp_OduncVer @UyeID=?, @KopyaID=?", (uye_id, kopya_id))
                        conn.commit()
                        st.success("✅ Kitap başarıyla üyeye emanet verildi.")
                    except Exception as ex:
                        st.error(f"❌ İşlem Reddedildi: {ex}")
                    finally:
                        conn.close()

        except Exception as e:
            st.error(f"Bağlantı hatası: {e}")

    # B. KİTAP İADE ALMA İŞLEMİ
    elif islem == "Kitap İade Alma":
        st.header("📥 Kitap İade Alma İşlemi")
        st.info("Okuyucunun getirdiği kitapları arşive geri teslim alın.")

        try:
            conn = get_connection()
            aktif_odunc_query = """
                SELECT 
                    o.OduncID,
                    u.Ad + ' ' + u.Soyad + ' - Kitap: ' + k.Baslik + ' (Kopya ID: ' + CAST(o.KopyaID AS NVARCHAR) + ')' AS Bilgi
                FROM OduncIslemleri o
                JOIN Uyeler u ON o.UyeID = u.UyeID
                JOIN Kopyalar kop ON o.KopyaID = kop.KopyaID
                JOIN Kitaplar k ON kop.KitapID = k.KitapID
                WHERE o.TeslimTarihi IS NULL
            """
            aktif_odunc_df = pd.read_sql(aktif_odunc_query, conn)
            conn.close()

            if aktif_odunc_df.empty:
                st.success("🎉 Dışarıda teslim edilmemiş kitap bulunmuyor.")
            else:
                secilen_iade = st.selectbox("İade Alınacak Kitap:", aktif_odunc_df['Bilgi'])

                if st.button("İadeyi Onayla ve Stoğa Ekle", type="primary"):
                    odunc_id = int(aktif_odunc_df[aktif_odunc_df['Bilgi'] == secilen_iade]['OduncID'].values[0])

                    conn = get_connection()
                    cursor = conn.cursor()
                    try:
                        cursor.execute("EXEC sp_IadeAl @OduncID=?", (odunc_id,))
                        conn.commit()
                        st.success("✅ Kitap arşive geri alındı.")
                    except Exception as ex:
                        st.error(f"❌ Hata oluştu: {ex}")
                    finally:
                        conn.close()

        except Exception as e:
            st.error(f"Bağlantı hatası: {e}")

    # C. KİTAP & KOPYA YÖNETİMİ
    elif islem == "Kitap & Kopya Yönetimi (Pasife Alma Dahi)":
        st.header("📚 Katalog ve Kopya Yönetimi")
        tab1, tab2, tab3 = st.tabs(["Yeni Kitap Ekle", "Fiziksel Kopya Ekle", "🗑️ Durum / Pasife Al"])

        with tab1:
            st.subheader("Yeni Kitap Künyesi")
            isbn = st.text_input("ISBN:")
            baslik = st.text_input("Kitap Başlığı:")

            conn = get_connection()
            yazarlar = pd.read_sql("SELECT YazarID, Ad + ' ' + Soyad AS YazarAd FROM Yazarlar", conn)
            kategoriler = pd.read_sql("SELECT KategoriID, KategoriAdi FROM Kategoriler", conn)
            conn.close()

            if not yazarlar.empty and not kategoriler.empty:
                yazar_secim = st.selectbox("Yazar:", yazarlar['YazarAd'])
                kat_secim = st.selectbox("Kategori:", kategoriler['KategoriAdi'])

                if st.button("Arşife Kaydet"):
                    y_id = int(yazarlar[yazarlar['YazarAd'] == yazar_secim]['YazarID'].values[0])
                    k_id = int(kategoriler[kategoriler['KategoriAdi'] == kat_secim]['KategoriID'].values[0])

                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("INSERT INTO Kitaplar (ISBN, Baslik, YazarID, KategoriID, Durum) VALUES (?, ?, ?, ?, 'Aktif')", (isbn, baslik, y_id, k_id))
                    conn.commit()
                    conn.close()
                    st.success(f"'{baslik}' kataloğa eklendi!")

        with tab2:
            st.subheader("Fiziksel Kopya Tanımla")
            conn = get_connection()
            kitaplar = pd.read_sql("SELECT KitapID, Baslik FROM Kitaplar WHERE ISNULL(Durum, 'Aktif') = 'Aktif'", conn)
            conn.close()

            if not kitaplar.empty:
                secilen_k_baslik = st.selectbox("Kitap Seçin:", kitaplar['Baslik'])
                if st.button("Kopya Oluştur"):
                    k_id = int(kitaplar[kitaplar['Baslik'] == secilen_k_baslik]['KitapID'].values[0])
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("INSERT INTO Kopyalar (KitapID, Durum) VALUES (?, 'Musait')", (k_id,))
                    conn.commit()
                    conn.close()
                    st.success("Yeni fiziksel kopya stoka eklendi!")

        with tab3:
            st.subheader("Kitap Durum Kontrolü")
            conn = get_connection()
            tum_kitaplar = pd.read_sql("SELECT KitapID, Baslik, ISNULL(Durum, 'Aktif') AS Durum FROM Kitaplar", conn)
            conn.close()

            if not tum_kitaplar.empty:
                secilen_pasif_k = st.selectbox("İşlem Yapılacak Kitap:", tum_kitaplar['Baslik'] + ' [' + tum_kitaplar['Durum'] + ']')
                sec_k_id = int(tum_kitaplar[tum_kitaplar['Baslik'] + ' [' + tum_kitaplar['Durum'] + ']' == secilen_pasif_k]['KitapID'].values[0])

                col_k1, col_k2 = st.columns(2)
                with col_k1:
                    if st.button("🚫 Kitabı Pasife Al", width='stretch'):
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE Kitaplar SET Durum = 'Pasif' WHERE KitapID = ?", (sec_k_id,))
                        conn.commit()
                        conn.close()
                        st.warning("Kitap pasif duruma alındı.")
                        st.rerun()
                with col_k2:
                    if st.button("✅ Kitabı Aktif Yap", width='stretch'):
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE Kitaplar SET Durum = 'Aktif' WHERE KitapID = ?", (sec_k_id,))
                        conn.commit()
                        conn.close()
                        st.success("Kitap aktif yapıldı!")
                        st.rerun()

    # D. ÜYE YÖNETİMİ & CEZALAR
    elif islem == "Üye Yönetimi & Cezalar":
        st.header("👥 Üye ve Ceza Yönetimi")
        
        tab_uye1, tab_uye2, tab_uye3, tab_uye4, tab_uye5 = st.tabs([
            "Kayıtlı Üyeler", 
            "➕ Yeni Üye", 
            "✏️ Bilgi Güncelle", 
            "🗑️ Üye Pasif Et",
            "💳 Ceza Tahsilatı"
        ])

        with tab_uye1:
            st.subheader("Kütüphane Üyeleri Listesi")
            conn = get_connection()
            uyeler = pd.read_sql("SELECT UyeID, Ad, Soyad, Eposta, Telefon, CezaMiktari, ISNULL(Durum, 'Aktif') AS Durum FROM Uyeler ORDER BY UyeID DESC", conn)
            conn.close()
            st.dataframe(uyeler, width='stretch')

        with tab_uye2:
            st.subheader("Yeni Üye Kayıt Formu")
            with st.form("yeni_uye_formu", clear_on_submit=True):
                col_u1, col_u2 = st.columns(2)
                with col_u1:
                    yeni_ad = st.text_input("Ad:")
                    yeni_eposta = st.text_input("E-posta:")
                    yeni_sifre = st.text_input("Şifre (Varsayılan 1234):", value="1234")
                with col_u2:
                    yeni_soyad = st.text_input("Soyad:")
                    yeni_telefon = st.text_input("Telefon:")

                kaydet_buton = st.form_submit_button("Üyeyi Kaydet", type="primary")

                if kaydet_buton:
                    if yeni_ad.strip() == "" or yeni_soyad.strip() == "":
                        st.warning("Ad ve Soyad zorunludur!")
                    else:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute("""
                                INSERT INTO Uyeler (Ad, Soyad, Eposta, Telefon, CezaMiktari, Durum, Sifre) 
                                VALUES (?, ?, ?, ?, 0.00, 'Aktif', ?)
                            """, (yeni_ad, yeni_soyad, yeni_eposta, yeni_telefon, yeni_sifre))
                            conn.commit()
                            conn.close()
                            st.success(f"🎉 **{yeni_ad} {yeni_soyad}** kaydedildi!")
                        except Exception as e:
                            st.error(f"Hata: {e}")

        with tab_uye3:
            st.subheader("Üye Bilgilerini Düzenle")
            conn = get_connection()
            uyeler_guncel = pd.read_sql("SELECT UyeID, Ad, Soyad, Eposta, Telefon, ISNULL(Sifre, '1234') AS Sifre FROM Uyeler ORDER BY Ad, Soyad", conn)
            conn.close()

            if not uyeler_guncel.empty:
                uye_listesi = [f"{row['Ad']} {row['Soyad']} (ID: {row['UyeID']})" for _, row in uyeler_guncel.iterrows()]
                secilen_uye_str = st.selectbox("Düzenlenecek Üye:", uye_listesi)

                secilen_id = int(secilen_uye_str.split("ID: ")[1].replace(")", ""))
                secilen_row = uyeler_guncel[uyeler_guncel['UyeID'] == secilen_id].iloc[0]

                with st.form("uye_guncelle_formu"):
                    col_g1, col_g2 = st.columns(2)
                    with col_g1:
                        guncel_ad = st.text_input("Ad:", value=secilen_row['Ad'])
                        guncel_eposta = st.text_input("E-posta:", value=secilen_row['Eposta'] if secilen_row['Eposta'] else "")
                        guncel_sifre = st.text_input("Şifre:", value=secilen_row['Sifre'])
                    with col_g2:
                        guncel_soyad = st.text_input("Soyad:", value=secilen_row['Soyad'])
                        guncel_telefon = st.text_input("Telefon:", value=secilen_row['Telefon'] if secilen_row['Telefon'] else "")

                    guncelle_buton = st.form_submit_button("Güncelle", type="primary")

                    if guncelle_buton:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute("""
                                UPDATE Uyeler 
                                SET Ad = ?, Soyad = ?, Eposta = ?, Telefon = ?, Sifre = ?
                                WHERE UyeID = ?
                            """, (guncel_ad, guncel_soyad, guncel_eposta, guncel_telefon, guncel_sifre, secilen_id))
                            conn.commit()
                            conn.close()
                            st.success("✅ Bilgiler güncellendi!")
                        except Exception as e:
                            st.error(f"Hata: {e}")

        with tab_uye4:
            st.subheader("Üye Durum Yönetimi")
            conn = get_connection()
            tum_uyeler_durum = pd.read_sql("SELECT UyeID, Ad + ' ' + Soyad AS AdSoyad, ISNULL(Durum, 'Aktif') AS Durum FROM Uyeler", conn)
            conn.close()

            if not tum_uyeler_durum.empty:
                sec_u_str = st.selectbox("Üye Seçin:", tum_uyeler_durum['AdSoyad'] + ' [' + tum_uyeler_durum['Durum'] + ']')
                sec_u_id = int(tum_uyeler_durum[tum_uyeler_durum['AdSoyad'] + ' [' + tum_uyeler_durum['Durum'] + ']' == sec_u_str]['UyeID'].values[0])

                col_u_p1, col_u_p2 = st.columns(2)
                with col_u_p1:
                    if st.button("🚫 Üyeyi Pasif Yap", width='stretch'):
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE Uyeler SET Durum = 'Pasif' WHERE UyeID = ?", (sec_u_id,))
                        conn.commit()
                        conn.close()
                        st.warning("Üye pasifleştirildi.")
                        st.rerun()
                with col_u_p2:
                    if st.button("✅ Üyeyi Aktif Yap", width='stretch'):
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE Uyeler SET Durum = 'Aktif' WHERE UyeID = ?", (sec_u_id,))
                        conn.commit()
                        conn.close()
                        st.success("Üye aktifleştirildi!")
                        st.rerun()

        with tab_uye5:
            st.subheader("Ceza Tahsilat")
            conn = get_connection()
            uyeler_ceza = pd.read_sql("SELECT UyeID, Ad, Soyad, CezaMiktari FROM Uyeler WHERE CezaMiktari > 0", conn)
            
            if not uyeler_ceza.empty:
                secilen_cezali = st.selectbox("Cezalı Üye:", uyeler_ceza['Ad'] + ' ' + uyeler_ceza['Soyad'])
                if st.button("Cezayı Sıfırla (0 TL)"):
                    sec_id = int(uyeler_ceza[uyeler_ceza['Ad'] + ' ' + uyeler_ceza['Soyad'] == secilen_cezali]['UyeID'].values[0])
                    cursor = conn.cursor()
                    cursor.execute("UPDATE Uyeler SET CezaMiktari = 0.00 WHERE UyeID = ?", (sec_id,))
                    conn.commit()
                    st.success("Cezası sıfırlandı!")
            else:
                st.info("Ödenmemiş cezası bulunan üye yok.")
            conn.close()

    # E. RAPORLAR
    elif islem == "Raporlar ve Analizler":
        st.header("📊 Kütüphane İstatistikleri ve Raporlar")
        conn = get_connection()

        st.subheader("📋 Tüm Ödünç Verilen Kitaplar")
        odunc_detay_query = """
            SELECT 
                o.OduncID,
                u.Ad + ' ' + u.Soyad AS [Üye],
                k.Baslik AS [Kitap Adı],
                kop.KopyaID AS [Kopya No],
                o.OduncTarihi AS [Ödünç Tarihi],
                o.SonTeslimTarihi AS [Son Teslim],
                ISNULL(CONVERT(VARCHAR, o.TeslimTarihi, 120), 'Teslim Edilmedi') AS [Teslim Durumu]
            FROM OduncIslemleri o
            JOIN Uyeler u ON o.UyeID = u.UyeID
            JOIN Kopyalar kop ON o.KopyaID = kop.KopyaID
            JOIN Kitaplar k ON kop.KitapID = k.KitapID
            ORDER BY o.OduncTarihi DESC
        """
        odunc_detay_df = pd.read_sql(odunc_detay_query, conn)
        st.dataframe(odunc_detay_df, width='stretch')

        st.divider()

        st.subheader("📈 Kategori Dağılım Grafiği")
        kat_rapor = pd.read_sql("""
            SELECT kat.KategoriAdi, COUNT(o.OduncID) AS [Toplam Odunc Sayisi]
            FROM OduncIslemleri o
            JOIN Kopyalar kp ON o.KopyaID = kp.KopyaID
            JOIN Kitaplar k ON kp.KitapID = k.KitapID
            JOIN Kategoriler kat ON k.KategoriID = kat.KategoriID
            GROUP BY kat.KategoriAdi
            ORDER BY [Toplam Odunc Sayisi] DESC
        """, conn)
        if not kat_rapor.empty:
            st.bar_chart(kat_rapor.set_index("KategoriAdi"))
        else:
            st.info("Yeterli veri bulunmuyor.")

        conn.close()

# ==========================================
# 2. ÜYE PANELİ (KATALOG & PROFİL)
# ==========================================
else:
    tab_m1, tab_m2 = st.tabs(["🔎 Kütüphane Kataloğu", "👤 Üye Profilim"])

    with tab_m1:
        st.header("🔎 Kütüphane Kataloğu")
        conn = get_connection()
        
        kategoriler_df = pd.read_sql("SELECT KategoriAdi FROM Kategoriler", conn)
        yazarlar_df = pd.read_sql("SELECT Ad + ' ' + Soyad AS YazarAd FROM Yazarlar", conn)
        
        katalog = pd.read_sql("""
            SELECT 
                k.Baslik AS [Kitap Adı], 
                y.Ad + ' ' + y.Soyad AS [Yazar], 
                kat.KategoriAdi AS [Kategori],
                COUNT(kp.KopyaID) AS [Toplam Kopya],
                SUM(CASE WHEN kp.Durum = 'Musait' THEN 1 ELSE 0 END) AS [Müsait Kopya]
            FROM Kitaplar k
            JOIN Yazarlar y ON k.YazarID = y.YazarID
            JOIN Kategoriler kat ON k.KategoriID = kat.KategoriID
            LEFT JOIN Kopyalar kp ON k.KitapID = kp.KitapID
            WHERE ISNULL(k.Durum, 'Aktif') = 'Aktif'
            GROUP BY k.Baslik, y.Ad, y.Soyad, kat.KategoriAdi
        """, conn)
        conn.close()

        st.subheader("🏷️ Akıllı Filtreleme")
        col_f1, col_f2, col_f3, col_f4 = st.columns(4)
        
        with col_f1:
            arama_metin = st.text_input("Kitap veya Yazar Ara:")
        with col_f2:
            kat_listesi = ["Tümü"] + list(kategoriler_df['KategoriAdi'].unique())
            secilen_kat = st.selectbox("Kategori:", kat_listesi)
        with col_f3:
            yazar_listesi = ["Tümü"] + list(yazarlar_df['YazarAd'].unique())
            secilen_yazar = st.selectbox("Yazar:", yazar_listesi)
        with col_f4:
            sadece_musait = st.checkbox("Sadece Müsait Olanlar", value=False)

        if arama_metin:
            katalog = katalog[katalog['Kitap Adı'].str.contains(arama_metin, case=False) | katalog['Yazar'].str.contains(arama_metin, case=False)]
        
        if secilen_kat != "Tümü":
            katalog = katalog[katalog['Kategori'] == secilen_kat]

        if secilen_yazar != "Tümü":
            katalog = katalog[katalog['Yazar'] == secilen_yazar]

        if sadece_musait:
            katalog = katalog[katalog['Müsait Kopya'] > 0]

        st.dataframe(katalog, width='stretch')

    with tab_m2:
        st.header(f"👤 {st.session_state['user_name']} - Okuyucu Profili")
        conn = get_connection()
        
        uye_id = st.session_state['user_id']
        df_uye = pd.read_sql("SELECT Eposta, Telefon, CezaMiktari FROM Uyeler WHERE UyeID = ?", conn, params=[uye_id])

        if not df_uye.empty:
            uye_bilgi = df_uye.iloc[0]
            col_p1, col_p2 = st.columns(2)
            with col_p1:
                st.metric(label="E-posta", value=str(uye_bilgi['Eposta']))
                st.metric(label="Telefon", value=str(uye_bilgi['Telefon']))
            with col_p2:
                st.metric(label="Mevcut Ceza Borcu", value=f"{uye_bilgi['CezaMiktari']} TL")
        else:
            st.error("Profil bilgileri okunamadı.")

        st.divider()
        st.subheader("📖 Üzerinizdeki Kitaplar")
        
        benim_kitaplar = pd.read_sql("""
            SELECT 
                k.Baslik AS [Kitap Adı],
                o.OduncTarihi AS [Ödünç Alma Tarihi],
                o.SonTeslimTarihi AS [Son Teslim Tarihi]
            FROM OduncIslemleri o
            JOIN Kopyalar kop ON o.KopyaID = kop.KopyaID
            JOIN Kitaplar k ON kop.KitapID = k.KitapID
            WHERE o.UyeID = ? AND o.TeslimTarihi IS NULL
        """, conn, params=[uye_id])
        conn.close()

        if benim_kitaplar.empty:
            st.info("Şu anda üzerinizde emanet kitap bulunmuyor.")
        else:
            st.dataframe(benim_kitaplar, width='stretch')