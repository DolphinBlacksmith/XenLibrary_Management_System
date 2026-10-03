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

st.set_page_config(page_title="Xen Library Management System", layout="wide", page_icon="📚")
st.title("📚 Kütüphane Yönetim Sistemi (Xen Library)")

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
    st.subheader("🔑 Sisteme Giriş Yapın")
    
    col_login1, col_login2 = st.columns([1, 2])
    with col_login1:
        giris_turu = st.radio("Giriş Türü Seçin:", ["Kütüphaneci (Yönetici)", "Üye Girişi"])
        
        if giris_turu == "Kütüphaneci (Yönetici)":
            with st.form("kutuphaneci_login"):
                sifre = st.text_input("Yönetici Şifresi:", type="password")
                btn_login = st.form_submit_button("Giriş Yap", type="primary")
                if btn_login:
                    # Varsayılan Kütüphaneci Şifresi: admin123
                    if sifre == "admin123":
                        st.session_state['logged_in'] = True
                        st.session_state['user_role'] = "Kütüphaneci"
                        st.session_state['user_name'] = "Kütüphane Yöneticisi"
                        st.rerun()
                    else:
                        st.error("❌ Hatalı yönetici şifresi! (Varsayılan: admin123)")

        else:
            with st.form("uye_login"):
                eposta = st.text_input("E-posta Adresi:")
                uye_sifre = st.text_input("Şifre:", type="password")
                btn_uye_login = st.form_submit_button("Üye Girişi Yap", type="primary")
                if btn_uye_login:
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        # Varsayılan şifre yoksa 1234 olarak kabul et
                        cursor.execute("""
                            SELECT UyeID, Ad, Soyad, ISNULL(Durum, 'Aktif') FROM Uyeler 
                            WHERE Eposta = ? AND (Sifre = ? OR (Sifre IS NULL AND ? = '1234'))
                        """, (eposta, uye_sifre, uye_sifre))
                        row = cursor.fetchone()
                        conn.close()

                        if row:
                            if row[3] == "Pasif":
                                st.error("❌ Hesabınız pasif durumdadır. Lütfen kütüphaneci ile iletişime geçin.")
                            else:
                                st.session_state['logged_in'] = True
                                st.session_state['user_role'] = "Üye"
                                st.session_state['user_id'] = row[0]
                                st.session_state['user_name'] = f"{row[1]} {row[2]}"
                                st.rerun()
                        else:
                            st.error("❌ Hatalı E-posta veya Şifre! (Varsayılan Şifre: 1234)")
                    except Exception as e:
                        st.error(f"Giriş yapılırken hata oluştu: {e}")
    st.stop()

# Üst Barda Kullanıcı Bilgisi ve Çıkış Yap Butonu
st.sidebar.markdown(f"**Hoşgeldiniz, {st.session_state['user_name']}** ({st.session_state['user_role']})")
if st.sidebar.button("🚪 Çıkış Yap"):
    st.session_state['logged_in'] = False
    st.session_state['user_role'] = None
    st.session_state['user_id'] = None
    st.session_state['user_name'] = ""
    st.rerun()

st.sidebar.markdown("---")

# ==========================================
# 1. KÜTÜPHANECİ PANELİ (GÜVENLİK & YÖNETİM)
# ==========================================
if st.session_state['user_role'] == "Kütüphaneci":
    st.sidebar.subheader("Kütüphaneci İşlemleri")
    islem = st.sidebar.selectbox("Sayfa Seçin:", [
        "Ödünç Kitap Verme",
        "Kitap İade Alma", 
        "Kitap & Kopya Yönetimi (Pasife Alma Dahi)", 
        "Üye Yönetimi & Cezalar",
        "Raporlar ve Analizler"
    ])

    # A. ÖDÜNÇ VERME İŞLEMİ
    if islem == "Ödünç Kitap Verme":
        st.header("📖 Ödünç Kitap Verme İşlemi")
        st.info("Kısıt Kuralı: Ödenmemiş cezası (CezaMiktari > 0) olan veya Pasif olan üyeler ödünç kitap alamaz.")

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
                st.warning("İşlem yapmak için veritabanında aktif durumda müsait kitap kopyası veya üye bulunmalıdır.")
            else:
                col1, col2 = st.columns(2)
                with col1:
                    secilen_uye = st.selectbox("Ödünç Alacak Üye:", uyeler_df['Bilgi'])
                with col2:
                    secilen_kopya = st.selectbox("Müsait Kitap Kopyası:", kopyalar_df['Bilgi'])

                if st.button("Ödünç Ver İşlemini Onayla", type="primary"):
                    uye_id = int(uyeler_df[uyeler_df['Bilgi'] == secilen_uye]['UyeID'].values[0])
                    kopya_id = int(kopyalar_df[kopyalar_df['Bilgi'] == secilen_kopya]['KopyaID'].values[0])

                    conn = get_connection()
                    cursor = conn.cursor()
                    try:
                        cursor.execute("EXEC sp_OduncVer @UyeID=?, @KopyaID=?", (uye_id, kopya_id))
                        conn.commit()
                        st.success("✅ İşlem Başarılı! Kitap üyeye ödünç verildi.")
                    except Exception as ex:
                        st.error(f"❌ Ödünç Verme Engellendi! {ex}")
                    finally:
                        conn.close()

        except Exception as e:
            st.error(f"Veritabanı bağlantı hatası: {e}")

    # B. KİTAP İADE ALMA İŞLEMİ
    elif islem == "Kitap İade Alma":
        st.header("📥 Kitap İade Alma İşlemi")
        st.info("Üye tarafından kütüphaneye geri getirilen kitapları onaylayıp stoğa geri aktarabilirsiniz.")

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
                st.success("🎉 Şu anda dışarıda teslim edilmemiş hiç kitap yok, tüm kitaplar kütüphanede.")
            else:
                secilen_iade = st.selectbox("İade Alınacak Kitap ve Üye Seçin:", aktif_odunc_df['Bilgi'])

                if st.button("Kitabı İade Al ve Stoğu Güncelle", type="primary"):
                    odunc_id = int(aktif_odunc_df[aktif_odunc_df['Bilgi'] == secilen_iade]['OduncID'].values[0])

                    conn = get_connection()
                    cursor = conn.cursor()
                    try:
                        cursor.execute("EXEC sp_IadeAl @OduncID=?", (odunc_id,))
                        conn.commit()
                        st.success("✅ Kitap başarıyla teslim alındı ve stok güncellendi.")
                    except Exception as ex:
                        st.error(f"❌ İade işlemi sırasında hata oluştu: {ex}")
                    finally:
                        conn.close()

        except Exception as e:
            st.error(f"Veritabanı bağlantı hatası: {e}")

    # C. KİTAP & KOPYA YÖNETİMİ (PasiFE ALMA/SİLME EKLENDİ)
    elif islem == "Kitap & Kopya Yönetimi (Pasife Alma Dahi)":
        st.header("📚 Kitap ve Kopya Yönetimi")
        tab1, tab2, tab3 = st.tabs(["Yeni Kitap Ekle", "Fiziksel Kopya Ekle", "🗑️ Kitap Durumu / Pasife Al"])

        with tab1:
            st.subheader("Yeni Kitap Künyesi Ekle")
            isbn = st.text_input("ISBN:")
            baslik = st.text_input("Kitap Başlığı:")

            conn = get_connection()
            yazarlar = pd.read_sql("SELECT YazarID, Ad + ' ' + Soyad AS YazarAd FROM Yazarlar", conn)
            kategoriler = pd.read_sql("SELECT KategoriID, KategoriAdi FROM Kategoriler", conn)
            conn.close()

            if not yazarlar.empty and not kategoriler.empty:
                yazar_secim = st.selectbox("Yazar Seçin:", yazarlar['YazarAd'])
                kat_secim = st.selectbox("Kategori Seçin:", kategoriler['KategoriAdi'])

                if st.button("Kitabı Kaydet"):
                    y_id = int(yazarlar[yazarlar['YazarAd'] == yazar_secim]['YazarID'].values[0])
                    k_id = int(kategoriler[kategoriler['KategoriAdi'] == kat_secim]['KategoriID'].values[0])

                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("INSERT INTO Kitaplar (ISBN, Baslik, YazarID, KategoriID, Durum) VALUES (?, ?, ?, ?, 'Aktif')", (isbn, baslik, y_id, k_id))
                    conn.commit()
                    conn.close()
                    st.success(f"'{baslik}' veritabanına eklendi!")

        with tab2:
            st.subheader("Var Olan Kitaba Yeni Fiziksel Kopya Tanımla")
            conn = get_connection()
            kitaplar = pd.read_sql("SELECT KitapID, Baslik FROM Kitaplar WHERE ISNULL(Durum, 'Aktif') = 'Aktif'", conn)
            conn.close()

            if not kitaplar.empty:
                secilen_k_baslik = st.selectbox("Kitap Seçin:", kitaplar['Baslik'])
                if st.button("Kopya Oluştur (Stoka Ekle)"):
                    k_id = int(kitaplar[kitaplar['Baslik'] == secilen_k_baslik]['KitapID'].values[0])
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("INSERT INTO Kopyalar (KitapID, Durum) VALUES (?, 'Musait')", (k_id,))
                    conn.commit()
                    conn.close()
                    st.success("Müsait durumda yeni bir fiziksel kopya stoka eklendi!")

        # 🗑️ KİTAP SİLME / PASİFE ALMA TAB'I
        with tab3:
            st.subheader("Kitabı Pasife Al (Silme Mantığı)")
            st.caption("Veritabanı bütünlüğünün bozulmaması için kitap silinmez, 'Pasif' duruma getirilir. Böylece katalogda ve ödünç vermede görünmez.")
            
            conn = get_connection()
            tum_kitaplar = pd.read_sql("SELECT KitapID, Baslik, ISNULL(Durum, 'Aktif') AS Durum FROM Kitaplar", conn)
            conn.close()

            if not tum_kitaplar.empty:
                secilen_pasif_k = st.selectbox("İşlem Yapılacak Kitap:", tum_kitaplar['Baslik'] + ' [' + tum_kitaplar['Durum'] + ']')
                sec_k_id = int(tum_kitaplar[tum_kitaplar['Baslik'] + ' [' + tum_kitaplar['Durum'] + ']' == secilen_pasif_k]['KitapID'].values[0])
                mevcut_k_durum = tum_kitaplar[tum_kitaplar['KitapID'] == sec_k_id]['Durum'].values[0]

                col_k1, col_k2 = st.columns(2)
                with col_k1:
                    if st.button("🚫 Kitabı Pasife Al", use_container_width=True):
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE Kitaplar SET Durum = 'Pasif' WHERE KitapID = ?", (sec_k_id,))
                        conn.commit()
                        conn.close()
                        st.warning("Kitap Pasif duruma getirildi, artık ödünç verilemez ve katalogda gözükmez.")
                        st.rerun()
                with col_k2:
                    if st.button("✅ Kitabı Tekrar Aktif Yap", use_container_width=True):
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE Kitaplar SET Durum = 'Aktif' WHERE KitapID = ?", (sec_k_id,))
                        conn.commit()
                        conn.close()
                        st.success("Kitap tekrar Aktif yapıldı!")
                        st.rerun()

    # D. ÜYE YÖNETİMİ, DÜZENLEME, PASİFE ALMA & CEZA
    elif islem == "Üye Yönetimi & Cezalar":
        st.header("👥 Üye Yönetimi ve Kayıt İşlemleri")
        
        tab_uye1, tab_uye2, tab_uye3, tab_uye4, tab_uye5 = st.tabs([
            "Mevcut Üyeler", 
            "➕ Yeni Üye Ekle", 
            "✏️ Üye Bilgilerini Güncelle", 
            "🗑️ Üye Pasife Al / Sil",
            "💳 Ceza Tahsilatı"
        ])

        # TAB 1: MEVCUT ÜYELER
        with tab_uye1:
            st.subheader("Sistemdeki Üyeler Listesi")
            conn = get_connection()
            uyeler = pd.read_sql("SELECT UyeID, Ad, Soyad, Eposta, Telefon, CezaMiktari, ISNULL(Durum, 'Aktif') AS Durum FROM Uyeler ORDER BY UyeID DESC", conn)
            conn.close()
            st.dataframe(uyeler, use_container_width=True)

        # TAB 2: YENİ ÜYE EKLEME
        with tab_uye2:
            st.subheader("Yeni Öğrenci / Üye Kaydı Formu")
            with st.form("yeni_uye_formu", clear_on_submit=True):
                col_u1, col_u2 = st.columns(2)
                with col_u1:
                    yeni_ad = st.text_input("Üye Adı:")
                    yeni_eposta = st.text_input("E-posta Adresi:")
                    yeni_sifre = st.text_input("Şifre (Varsayılan 1234):", value="1234")
                with col_u2:
                    yeni_soyad = st.text_input("Üye Soyadı:")
                    yeni_telefon = st.text_input("Telefon Numarası:")

                kaydet_buton = st.form_submit_button("Üyeyi Kaydet", type="primary")

                if kaydet_buton:
                    if yeni_ad.strip() == "" or yeni_soyad.strip() == "":
                        st.warning("Lütfen Üye Adı ve Soyadı alanlarını doldurun!")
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
                            st.success(f"🎉 **{yeni_ad} {yeni_soyad}** sisteme kaydedildi!")
                        except Exception as e:
                            st.error(f"Kayıt eklenirken bir hata oluştu: {e}")

        # TAB 3: ÜYE BİLGİLERİNİ GÜNCELLEME
        with tab_uye3:
            st.subheader("Mevcut Üye Bilgilerini Düzenle")
            conn = get_connection()
            uyeler_guncel = pd.read_sql("SELECT UyeID, Ad, Soyad, Eposta, Telefon, ISNULL(Sifre, '1234') AS Sifre FROM Uyeler ORDER BY Ad, Soyad", conn)
            conn.close()

            if not uyeler_guncel.empty:
                uye_listesi = [f"{row['Ad']} {row['Soyad']} (ID: {row['UyeID']})" for _, row in uyeler_guncel.iterrows()]
                secilen_uye_str = st.selectbox("Düzenlemek İstediğiniz Üyeyi Seçin:", uye_listesi)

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

                    guncelle_buton = st.form_submit_button("Bilgileri Güncelle", type="primary")

                    if guncelle_buton:
                        if guncel_ad.strip() == "" or guncel_soyad.strip() == "":
                            st.warning("Ad ve Soyad alanları boş bırakılamaz!")
                        else:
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
                                st.success(f"✅ **{guncel_ad} {guncel_soyad}** bilgileri güncellendi!")
                            except Exception as e:
                                st.error(f"Güncelleme hatası: {e}")

        # 🗑️ TAB 4: ÜYE PASİFE ALMA / SİLME
        with tab_uye4:
            st.subheader("Üye Durumunu Yönet (Pasif / Aktif)")
            st.caption("Üyenin geçmiş ödünç kayıtlarını saklamak için silmek yerine 'Pasif' duruma alabilirsiniz.")
            
            conn = get_connection()
            tum_uyeler_durum = pd.read_sql("SELECT UyeID, Ad + ' ' + Soyad AS AdSoyad, ISNULL(Durum, 'Aktif') AS Durum FROM Uyeler", conn)
            conn.close()

            if not tum_uyeler_durum.empty:
                sec_u_str = st.selectbox("İşlem Yapılacak Üye:", tum_uyeler_durum['AdSoyad'] + ' [' + tum_uyeler_durum['Durum'] + ']')
                sec_u_id = int(tum_uyeler_durum[tum_uyeler_durum['AdSoyad'] + ' [' + tum_uyeler_durum['Durum'] + ']' == sec_u_str]['UyeID'].values[0])

                col_u_p1, col_u_p2 = st.columns(2)
                with col_u_p1:
                    if st.button("🚫 Üyeyi Pasife Al (Sisteme Girişini Engelle)", use_container_width=True):
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE Uyeler SET Durum = 'Pasif' WHERE UyeID = ?", (sec_u_id,))
                        conn.commit()
                        conn.close()
                        st.warning("Üye Pasife alındı. Artık sisteme giriş yapamaz ve kitap alamaz.")
                        st.rerun()
                with col_u_p2:
                    if st.button("✅ Üyeyi Yeniden Aktif Et", use_container_width=True):
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("UPDATE Uyeler SET Durum = 'Aktif' WHERE UyeID = ?", (sec_u_id,))
                        conn.commit()
                        conn.close()
                        st.success("Üye yeniden Aktif yapıldı!")
                        st.rerun()

        # TAB 5: CEZA TAHSİLAT
        with tab_uye4:
            st.subheader("Ceza Tahsil Et / Sıfırla")
            conn = get_connection()
            uyeler_ceza = pd.read_sql("SELECT UyeID, Ad, Soyad, CezaMiktari FROM Uyeler WHERE CezaMiktari > 0", conn)
            
            if not uyeler_ceza.empty:
                secilen_cezali = st.selectbox("Cezasız Duruma Getirilecek Üye:", uyeler_ceza['Ad'] + ' ' + uyeler_ceza['Soyad'])
                if st.button("Cezayı Ödendi Olarak İşaretle (0 TL)"):
                    sec_id = int(uyeler_ceza[uyeler_ceza['Ad'] + ' ' + uyeler_ceza['Soyad'] == secilen_cezali]['UyeID'].values[0])
                    cursor = conn.cursor()
                    cursor.execute("UPDATE Uyeler SET CezaMiktari = 0.00 WHERE UyeID = ?", (sec_id,))
                    conn.commit()
                    st.success("Üyenin cezası sıfırlandı!")
            else:
                st.info("Sistemde ödenmemiş cezası bulunan üye yok.")
            conn.close()

    # E. RAPORLAR
    elif islem == "Raporlar ve Analizler":
        st.header("📊 Kütüphane İstatistiki Raporları")
        conn = get_connection()

        st.subheader("📋 Tüm Ödünç Alınan Kitaplar ve Durumları")
        odunc_detay_query = """
            SELECT 
                o.OduncID,
                u.Ad + ' ' + u.Soyad AS [Üye Ad Soyad],
                k.Baslik AS [Kitap Adı],
                kop.KopyaID AS [Kopya No],
                o.OduncTarihi AS [Ödünç Tarihi],
                o.SonTeslimTarihi AS [Son Teslim Tarihi],
                ISNULL(CONVERT(VARCHAR, o.TeslimTarihi, 120), 'Teslim Edilmedi') AS [Teslim Tarihi]
            FROM OduncIslemleri o
            JOIN Uyeler u ON o.UyeID = u.UyeID
            JOIN Kopyalar kop ON o.KopyaID = kop.KopyaID
            JOIN Kitaplar k ON kop.KitapID = k.KitapID
            ORDER BY o.OduncTarihi DESC
        """
        odunc_detay_df = pd.read_sql(odunc_detay_query, conn)
        st.dataframe(odunc_detay_df, use_container_width=True)

        st.divider()

        st.subheader("📈 En Çok Ödünç Alınan Kategoriler")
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
            st.info("Henüz ödünç alma verisi oluşmadığından grafik boş.")

        conn.close()

# ==========================================
# 2. ÜYE PANELİ (AKILLI FİLTRELEME & KİŞİSEL PROFİL)
# ==========================================
else:
    tab_m1, tab_m2 = st.tabs(["🔎 Akıllı Katalog & Kitap Arama", "👤 Profilim & Üzerimdeki Kitaplar"])

    # 🏷️ TAB 1: AKILLI FİLTRELEME VE KATALOG
    with tab_m1:
        st.header("🔎 Kütüphane Kataloğu")
        conn = get_connection()
        
        # Filtre seçenekleri için kategorileri ve yazarları çekme
        kategoriler_df = pd.read_sql("SELECT KategoriAdi FROM Kategoriler", conn)
        yazarlar_df = pd.read_sql("SELECT Ad + ' ' + Soyad AS YazarAd FROM Yazarlar", conn)
        
        katalog = pd.read_sql("""
            SELECT 
                k.Baslik AS [Kitap Adı], 
                y.Ad + ' ' + y.Soyad AS [Yazar], 
                kat.KategoriAdi AS [Kategori],
                COUNT(kp.KopyaID) AS [Toplam Kopya],
                SUM(CASE WHEN kp.Durum = 'Musait' THEN 1 ELSE 0 END) AS [Müsait Kopya Sayısı]
            FROM Kitaplar k
            JOIN Yazarlar y ON k.YazarID = y.YazarID
            JOIN Kategoriler kat ON k.KategoriID = kat.KategoriID
            LEFT JOIN Kopyalar kp ON k.KitapID = kp.KitapID
            WHERE ISNULL(k.Durum, 'Aktif') = 'Aktif'
            GROUP BY k.Baslik, y.Ad, y.Soyad, kat.KategoriAdi
        """, conn)
        conn.close()

        # Akıllı Filtre Alanları (Filtreleme Bölgesi)
        st.subheader("🏷️ Akıllı Filtreleme")
        col_f1, col_f2, col_f3, col_f4 = st.columns(4)
        
        with col_f1:
            arama_metin = st.text_input("Kitap veya Yazar Ara:")
        with col_f2:
            kat_listesi = ["Tümü"] + list(kategoriler_df['KategoriAdi'].unique())
            secilen_kat = st.selectbox("Kategoriye Göre Filtrele:", kat_listesi)
        with col_f3:
            yazar_listesi = ["Tümü"] + list(yazarlar_df['YazarAd'].unique())
            secilen_yazar = st.selectbox("Yazara Göre Filtrele:", yazar_listesi)
        with col_f4:
            sadece_musait = st.checkbox("Sadece Müsait Olanları Göster", value=False)

        # Filtre Mantığının Uygulanması
        if arama_metin:
            katalog = katalog[katalog['Kitap Adı'].str.contains(arama_metin, case=False) | katalog['Yazar'].str.contains(arama_metin, case=False)]
        
        if secilen_kat != "Tümü":
            katalog = katalog[katalog['Kategori'] == secilen_kat]

        if secilen_yazar != "Tümü":
            katalog = katalog[katalog['Yazar'] == secilen_yazar]

        if sadece_musait:
            katalog = katalog[katalog['Müsait Kopya Sayısı'] > 0]

        st.dataframe(katalog, use_container_width=True)

    # 👤 TAB 2: ÜYENİN KENDİ PROFİLİ
    with tab_m2:
        st.header(f"👤 {st.session_state['user_name']} - Kullanıcı Profili")
        conn = get_connection()
        
        uye_id = st.session_state['user_id']
        uye_bilgi = pd.read_sql("SELECT Eposta, Telefon, CezaMiktari FROM Uyeler WHERE UyeID = ?", conn, params=[uye_id]).iloc[0]

        col_p1, col_p2 = st.columns(2)
        with col_p1:
            st.metric(label="E-posta", value=str(uye_bilgi['Eposta']))
            st.metric(label="Telefon", value=str(uye_bilgi['Telefon']))
        with col_p2:
            st.metric(label="Mevcut Ceza Borcu", value=f"{uye_bilgi['CezaMiktari']} TL")

        st.divider()
        st.subheader("📖 Üzerinizde Bulunan (Teslim Edilmemiş) Kitaplar")
        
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
            st.info("Şu anda üzerinizde teslim edilmemiş hiç kitap yok.")
        else:
            st.dataframe(benim_kitaplar, use_container_width=True)