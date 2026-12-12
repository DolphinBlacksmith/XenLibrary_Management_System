import os
import streamlit as st
import pymssql
import pandas as pd
from datetime import datetime, timedelta

# ============================================================
# SAYFA VE VINTAGE / COSY TEMA AYARLARI
# ============================================================
st.set_page_config(
    page_title="XenLibrary - Sahaf & Kütüphane",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Cozy, Sıcak Kahverengi & Vintage Tipografi Stilleri
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,600;0,700;1,400&family=Lora:ital,wght@0,400;0,500;0,600;1,400&family=Cinzel:wght@600;700&display=swap');

    /* Ana Arka Plan ve Genel Metin (Eski Kitap / Parşömen Havası) */
    .stApp {
        background-color: #FAF6F0 !important;
        color: #382A22 !important;
        font-family: 'Lora', Georgia, serif !important;
    }

    /* Başlıklar - Zarif Vintage Tipografi */
    h1, h2, h3, h4, .vintage-title, .vintage-header {
        font-family: 'Playfair Display', 'Cinzel', serif !important;
        color: #361F14 !important;
        letter-spacing: 0.5px;
    }

    /* Başlıkların yanındaki bağlantı/köprü (anchor link) ikonlarını gizle */
    [data-testid="stHeaderActionElements"],
    a.stHeadingAnchor,
    .stHeading a,
    h1 a, h2 a, h3 a, h4 a, h5 a, h6 a {
        display: none !important;
        visibility: hidden !important;
    }

    .main-title {
        font-family: 'Playfair Display', serif;
        font-size: 2.6rem;
        font-weight: 700;
        color: #2D1A10;
        margin-bottom: 0.2rem;
        letter-spacing: 1px;
        text-shadow: 1px 1px 2px rgba(90, 58, 41, 0.1);
        text-align: center;
        display: block;
        width: 100%;
    }
    .sub-title {
        color: #7A5F4E;
        font-size: 1.05rem;
        font-style: italic;
        margin-bottom: 0.6rem;
        text-align: center;
        display: block;
        width: 100%;
    }

    /* Sol Sidebar - Ahşap & Kütüphane Rafı Dokusu */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #F3EBE1 0%, #EFE4D6 100%) !important;
        border-right: 1px solid #DFD1BF !important;
    }
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] li,
    section[data-testid="stSidebar"] a,
    section[data-testid="stSidebar"] .stMarkdown {
        color: #382A22 !important;
        font-family: 'Lora', serif !important;
    }
    section[data-testid="stSidebar"] h1, 
    section[data-testid="stSidebar"] h2, 
    section[data-testid="stSidebar"] h3 {
        font-family: 'Playfair Display', serif !important;
        color: #2D1A10 !important;
    }

    /* Streamlit ve Material İkonlarını Koruma (keyboard_double_arrow yazısını ikon haline getirir) */
    [data-testid="stIconMaterial"],
    [class*="material-symbols"],
    [data-testid="stSidebarCollapseButton"] *,
    [data-testid="collapsedControl"] *,
    button[data-testid="baseButton-headerNoPadding"] * {
        font-family: 'Material Symbols Rounded', 'Material Icons', sans-serif !important;
        font-style: normal !important;
        letter-spacing: normal !important;
        text-transform: none !important;
    }

    /* Kartlar ve Konteynerler */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E5D8C8 !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 14px rgba(74, 46, 27, 0.05) !important;
        padding: 0.5rem;
    }

    /* Özel Vintage Butonlar (Deri Cilt Havası) */
    .stButton>button {
        background: linear-gradient(135deg, #5C3A28 0%, #44291B 100%) !important;
        color: #FAF6F0 !important;
        border: 1px solid #361F14 !important;
        border-radius: 8px !important;
        font-family: 'Playfair Display', serif !important;
        font-weight: 600 !important;
        letter-spacing: 0.3px;
        box-shadow: 0 3px 8px rgba(54, 31, 20, 0.18) !important;
        transition: all 0.25s ease-in-out !important;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #784C35 0%, #5C3A28 100%) !important;
        color: #FFFFFF !important;
        transform: translateY(-2px);
        box-shadow: 0 6px 14px rgba(54, 31, 20, 0.25) !important;
    }

    /* Sekmeler (Tabs) */
    button[data-baseweb="tab"] {
        font-family: 'Playfair Display', serif !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
        color: #7A5F4E !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #2D1A10 !important;
        border-bottom: 2px solid #5C3A28 !important;
    }

    /* Metrik Kartları */
    div[data-testid="stMetric"] {
        background: #F5EDE3;
        border: 1px solid #E2D4C3;
        border-left: 5px solid #8C5938;
        border-radius: 10px;
        padding: 12px 18px;
        box-shadow: 0 2px 6px rgba(74, 46, 27, 0.04);
    }
    div[data-testid="stMetric"] label {
        color: #694F3E !important;
        font-family: 'Playfair Display', serif !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #2D1A10 !important;
        font-family: 'Playfair Display', serif !important;
    }

    /* Input ve Select Kutuları */
    .stTextInput input, .stNumberInput input, div[data-baseweb="select"] {
        background-color: #FFFEFC !important;
        border: 1px solid #D8C7B5 !important;
        border-radius: 8px !important;
        color: #382A22 !important;
        font-family: 'Lora', serif !important;
    }
    .stTextInput input:focus, .stNumberInput input:focus {
        border-color: #8C5938 !important;
        box-shadow: 0 0 0 2px rgba(140, 89, 56, 0.15) !important;
    }

    /* Bilgi ve Uyarı Kutuları */
    .stAlert {
        border-radius: 8px !important;
        font-family: 'Lora', serif !important;
    }

    /* Ayraç Süsü */
    .vintage-divider {
        text-align: center;
        margin: 1.5rem 0;
        color: #A0836E;
        font-size: 1.1rem;
        letter-spacing: 4px;
    }
    .quote-box {
        background: #F4EBE0;
        border: 1px dashed #C8B6A2;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
        font-style: italic;
        color: #553E31;
        font-size: 0.9rem;
        line-height: 1.4;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# VERİTABANI BAĞLANTI AYARLARI
# ============================================================
DB_SERVER = os.getenv("DB_SERVER", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "1433"))
DB_NAME = os.getenv("DB_NAME", "XenLibrary")
DB_USER = os.getenv("DB_USER", "sa")
DB_PASSWORD = os.getenv("DB_PASSWORD", "YunusMssql123!")

# Geciken her takvim günü için ceza tarifesi (TL)
GUNLUK_CEZA_UCRETI = 15.0

def get_connection():
    """MSSQL Docker container'ına doğrudan sözlük (dict) dönen bağlantı kurar."""
    try:
        conn = pymssql.connect(
            server=DB_SERVER,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            charset="UTF-8",
            as_dict=True
        )
        return conn
    except Exception as e:
        st.error(f"⚠️ Veritabanına bağlanılamadı: {e}")
        st.info("Lütfen Docker MSSQL konteynerinin çalıştığından emin olun (`docker ps`).")
        st.stop()

def get_raw_connection():
    """Pandas read_sql sorguları için standart bağlantı."""
    try:
        return pymssql.connect(
            server=DB_SERVER,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            charset="UTF-8"
        )
    except Exception as e:
        st.error(f"⚠️ Veritabanı bağlantı hatası: {e}")
        st.stop()

def hesapla_guncel_ceza(son_teslim, iade_tarihi=None):
    """
    Son teslim tarihine göre gecikme gününü ve ceza tutarını hesaplar.
    Eğer iade edildiyse iade_tarihi kullanılır, edilmediyse anlık zaman kullanılır.
    """
    if not son_teslim:
        return 0, 0.0
    karsilastirma_tarihi = iade_tarihi if iade_tarihi else datetime.now()
    if karsilastirma_tarihi > son_teslim:
        geciken_gun = (karsilastirma_tarihi - son_teslim).days
        if geciken_gun == 0:
            geciken_gun = 1
        return geciken_gun, float(geciken_gun * GUNLUK_CEZA_UCRETI)
    return 0, 0.0

# ============================================================
# SESSION STATE YÖNETİMİ
# ============================================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.user_name = ""
    st.session_state.user_email = ""
    st.session_state.role = ""

# Sidebar'a Cosy Alıntı ve Atmosfer Ekle
with st.sidebar:
    st.markdown("### 📜 𝒳𝑒𝓃𝐿𝒾𝒷𝓇𝒶𝓇𝓎")
    st.caption("Kadim Sayfalar & Modern Kütüphane")
    st.markdown("""
    <div class="quote-box">
        ☕ <i>"Bir kitap, içimizdeki donmuş denizi parçalayacak bir balta olmalıdır."</i><br>
        <div style="text-align: right; margin-top: 4px; font-weight: 600;">— Franz Kafka</div>
    </div>
    """, unsafe_allow_html=True)

    # ERD Modeli PDF İndirme / Görüntüleme Butonu
    erd_pdf_dosya = os.path.join(os.path.dirname(__file__), "XenLibrary_ERD_Modeli.pdf")
    if os.path.exists(erd_pdf_dosya):
        with open(erd_pdf_dosya, "rb") as f:
            pdf_bytes = f.read()
        st.download_button(
            label="📑 ERD Şemasını İndir (PDF)",
            data=pdf_bytes,
            file_name="XenLibrary_ERD_Modeli.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    st.markdown("<div class='vintage-divider'>❦ ━━━━━━━ ❧</div>", unsafe_allow_html=True)

# ============================================================
# 1. GİRİŞ VE KAYIT EKRANI
# ============================================================
if not st.session_state.logged_in:
    st.markdown("<div style='text-align: center;'><h1 class='main-title'>📖 Xen Library</h1><div class='sub-title'>Tozlu sayfaların kokusu, sıcacık bir kahve ve binlerce hikaye...</div></div>", unsafe_allow_html=True)
    st.markdown("<div class='vintage-divider'>✦ ━━━━━━━━━━━━━━━━━━━━━━━━ ✦</div>", unsafe_allow_html=True)

    tab_giris, tab_kayit = st.tabs(["🔐 Üye & Yönetici Girişi", "📜 Yeni Okur Kaydı"])

    # --- GİRİŞ SEKMESİ ---
    with tab_giris:
        col_g1, col_g2 = st.columns([1.1, 0.9])
        with col_g1:
            st.markdown("#### 🕯️ Okur Girişi")
            st.caption("Kütüphane yöneticisi için Kullanıcı Adı: `admin` | Şifre: `123`")
            
            with st.form("login_form"):
                email_input = st.text_input("E-posta veya Kullanıcı Adı", placeholder="admin veya okur@mail.com").strip()
                sifre_input = st.text_input("Şifre", type="password", placeholder="••••••••").strip()
                submit_login = st.form_submit_button("🗝️ Kütüphaneye Giriş Yap", use_container_width=True)

                if submit_login:
                    if not email_input or not sifre_input:
                        st.warning("⚠️ Lütfen kullanıcı adı / e-posta ve şifrenizi girin.")
                    else:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute(
                                "SELECT KullaniciID, Ad, Soyad, Email, Rol FROM Kullanicilar WHERE (Email = %s OR (Rol = 'admin' AND %s = 'admin')) AND Sifre = %s",
                                (email_input, email_input, sifre_input)
                            )
                            user = cursor.fetchone()
                            conn.close()

                            if user:
                                st.session_state.logged_in = True
                                st.session_state.user_id = user["KullaniciID"]
                                st.session_state.user_name = f"{user['Ad']} {user['Soyad']}"
                                st.session_state.user_email = user["Email"]
                                st.session_state.role = user["Rol"]
                                st.success(f"Giriş başarılı! Hoş geldiniz, Sn. {st.session_state.user_name}")
                                st.rerun()
                            else:
                                st.error("❌ Hatalı kullanıcı adı/e-posta veya şifre!")
                        except Exception as err:
                            st.error(f"Giriş hatası: {err}")

        with col_g2:
            st.markdown("""
            <div style="background: #F6EEE3; border: 1px solid #DFCEBB; border-radius: 10px; padding: 1.5rem; margin-top: 1rem;">
                <h4 style="margin-top:0; color: #43281C;">🕯️ Kütüphane Kuralları</h4>
                <ul style="font-size: 0.95rem; color: #50392C; line-height: 1.7;">
                    <li>Kitaplar özenle korunmalı, sayfaları kıvrılmamalıdır.</li>
                    <li>Süre aşımlarında günlük <b>15.00 TL</b> gecikme bedeli uygulanır.</li>
                    <li>Teslim edilen eserler anında raflardaki yerini alır.</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

    # --- KAYIT SEKMESİ ---
    with tab_kayit:
        col_k1, col_k2 = st.columns([1.1, 0.9])
        with col_k1:
            st.markdown("#### 📜 Kütüphanemize Kayıt Olun")
            st.caption("Kaydınızı tamamladıktan sonra giriş yaparak eserleri ödünç alabilirsiniz.")

            with st.form("register_form"):
                yeni_ad = st.text_input("Adınız *").strip()
                yeni_soyad = st.text_input("Soyadınız *").strip()
                yeni_email = st.text_input("E-posta Adresiniz *").strip()
                yeni_sifre = st.text_input("Belirleyeceğiniz Şifre *", type="password").strip()
                submit_register = st.form_submit_button("✍️ Üyelik Başvurusunu Tamamla", use_container_width=True)

                if submit_register:
                    if not (yeni_ad and yeni_soyad and yeni_email and yeni_sifre):
                        st.warning("⚠️ Lütfen tüm alanları doldurun.")
                    elif "@" not in yeni_email or "." not in yeni_email:
                        st.warning("⚠️ Lütfen geçerli bir e-posta adresi girin.")
                    elif len(yeni_sifre) < 3:
                        st.warning("⚠️ Şifre en az 3 karakter olmalıdır.")
                    else:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute("SELECT KullaniciID FROM Kullanicilar WHERE Email = %s", (yeni_email,))
                            existing = cursor.fetchone()
                            if existing:
                                st.error("⚠️ Bu e-posta adresiyle kayıtlı bir hesap zaten var!")
                                conn.close()
                            else:
                                cursor.execute(
                                    "INSERT INTO Kullanicilar (Ad, Soyad, Email, Sifre, Rol, KayitTarihi) VALUES (%s, %s, %s, %s, 'user', GETDATE())",
                                    (yeni_ad, yeni_soyad, yeni_email, yeni_sifre)
                                )
                                conn.commit()
                                conn.close()
                                st.success("🎉 Üyeliğiniz oluşturuldu! 'Giriş Yap' sekmesinden kütüphaneye girebilirsiniz.")
                        except Exception as err:
                            st.error(f"Kayıt sırasında hata: {err}")

# ============================================================
# 2. OTURUM AÇILDIKTAN SONRAKİ EKRANLAR
# ============================================================
else:
    # Ortalanmış Başlık ve Altındaki Vintage Çizgi
    st.markdown("<div style='text-align: center;'><h1 class='main-title' style='font-size: 2.3rem;'>📖 Xen Library</h1><div class='sub-title' style='margin-bottom: 0.2rem;'>Kadim Sayfalar & Modern Kütüphane Portalı</div></div>", unsafe_allow_html=True)
    st.markdown("<div class='vintage-divider'>❦ ━━━━━━━ ✦ ━━━━━━━ ❧</div>", unsafe_allow_html=True)

    # Üst Bilgi Barı
    c_user_info, c_logout = st.columns([8, 2])
    with c_user_info:
        rol_badge = "🛡️ Kütüphane Yöneticisi" if st.session_state.role == "admin" else "☕ Kütüphane Okuru"
        st.markdown(f"Hoş geldiniz, Sayın **{st.session_state.user_name}** (`{rol_badge}`)")
    with c_logout:
        if st.button("🚪 Masadan Ayrıl (Çıkış)", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_id = None
            st.session_state.user_name = ""
            st.session_state.user_email = ""
            st.session_state.role = ""
            st.rerun()

    st.divider()

    # ========================================================
    # KULLANICI (OKUR) PANELİ
    # ========================================================
    if st.session_state.role == "user":
        user_menu = st.sidebar.radio(
            "🧭 Okur Menüsü",
            [
                "📖 Kitap Rafları & Ödünç Al",
                "🔄 Okumakta Olduklarım & İade (Verify)",
                "💸 Cezai Ücret Sayfası"
            ]
        )

        # ----------------------------------------------------
        # 1. KİTAP LİSTELEME VE ÖDÜNÇ ALMA
        # ----------------------------------------------------
        if user_menu == "📖 Kitap Rafları & Ödünç Al":
            st.markdown("### 📖 Kütüphane Rafları & Kitap Kataloğu")
            st.caption("Raflardaki eserleri inceleyebilir, arama yapabilir ve dilediğiniz sürede ödünç alabilirsiniz.")

            col_search1, col_search2 = st.columns([3, 1])
            with col_search1:
                arama_terimi = st.text_input("🔍 Kitap Adı, Yazar veya Tür Ara...", placeholder="Örn: Suç ve Ceza, Dostoyevski, Felsefe...").strip()
            with col_search2:
                sadece_musait = st.checkbox("Sadece Rafta Kalanlar", value=False)

            conn = get_raw_connection()
            query = "SELECT KitapID, KitapAdi, Yazar, Kategori, ToplamStok, MevcutStok FROM Kitaplar ORDER BY KitapAdi ASC"
            df_kitaplar = pd.read_sql(query, conn)
            conn.close()

            if arama_terimi:
                mask = (
                    df_kitaplar["KitapAdi"].str.contains(arama_terimi, case=False, na=False) |
                    df_kitaplar["Yazar"].str.contains(arama_terimi, case=False, na=False) |
                    df_kitaplar["Kategori"].str.contains(arama_terimi, case=False, na=False)
                )
                df_kitaplar = df_kitaplar[mask]

            if sadece_musait:
                df_kitaplar = df_kitaplar[df_kitaplar["MevcutStok"] > 0]

            st.dataframe(
                df_kitaplar.rename(columns={
                    "KitapID": "No",
                    "KitapAdi": "Eser Adı",
                    "Yazar": "Yazar",
                    "Kategori": "Tür / Kategori",
                    "ToplamStok": "Toplam Baskı",
                    "MevcutStok": "Raftaki Stok"
                }),
                use_container_width=True,
                hide_index=True
            )

            st.markdown("<div class='vintage-divider'>✦ ━━━━━━━ ✦</div>", unsafe_allow_html=True)
            st.markdown("### 📥 Bir Eser Ödünç Alın")

            musait_liste = df_kitaplar[df_kitaplar["MevcutStok"] > 0]

            if musait_liste.empty:
                st.warning("⚠️ Aradığınız kriterlere uygun rafta ödünç verilebilir kitap kalmadı.")
            else:
                col_o1, col_o2 = st.columns(2)
                with col_o1:
                    kitap_secenekleri = {
                        f"#{row['KitapID']} - {row['KitapAdi']} ({row['Yazar']}) [Rafta: {row['MevcutStok']} Adet]": row['KitapID']
                        for _, row in musait_liste.iterrows()
                    }
                    secilen_kitap_etiket = st.selectbox("Seçeceğiniz Eser:", list(kitap_secenekleri.keys()))
                    secilen_kitap_id = kitap_secenekleri[secilen_kitap_etiket]

                with col_o2:
                    sure_secenekleri = {
                        "7 Gün (1 Hafta - Hızlı Okuma)": 7,
                        "15 Gün (2 Hafta - Standart)": 15,
                        "30 Gün (1 Aylık Süre)": 30,
                        "90 Gün (3 Aylık Dönem)": 90
                    }
                    secilen_sure_etiket = st.selectbox("Ödünç Alma Süresi:", list(sure_secenekleri.keys()))
                    secilen_gun_sayisi = sure_secenekleri[secilen_sure_etiket]

                tahmini_son_teslim = datetime.now() + timedelta(days=secilen_gun_sayisi)
                st.info(f"🕰️ Bu eseri bugün alırsanız son teslim tarihiniz: **{tahmini_son_teslim.strftime('%d.%m.%Y %H:%M')}** olacaktır.")

                if st.button("📚 Eseri Ödünç Al", use_container_width=True):
                    try:
                        conn = get_connection()
                        cursor = conn.cursor()
                        cursor.execute("SELECT MevcutStok FROM Kitaplar WHERE KitapID = %s", (secilen_kitap_id,))
                        stok_row = cursor.fetchone()

                        if not stok_row or stok_row["MevcutStok"] <= 0:
                            st.error("⚠️ Üzgünüz, bu eserin raftaki son kopyası az önce ödünç alındı!")
                            conn.close()
                        else:
                            simdi = datetime.now()
                            son_teslim = simdi + timedelta(days=secilen_gun_sayisi)

                            cursor.execute(
                                """INSERT INTO OduncIslemleri 
                                   (KullaniciID, KitapID, OduncTarihi, SecilenSureGun, SonTeslimTarihi, TeslimEdildi, CezaTutari)
                                   VALUES (%s, %s, %s, %s, %s, 0, 0.00)""",
                                (st.session_state.user_id, secilen_kitap_id, simdi, secilen_gun_sayisi, son_teslim)
                            )
                            cursor.execute(
                                "UPDATE Kitaplar SET MevcutStok = MevcutStok - 1 WHERE KitapID = %s",
                                (secilen_kitap_id,)
                            )
                            conn.commit()
                            conn.close()
                            st.success(f"✅ Kitap başarıyla zimmetinize kaydedildi! Keyifli okumalar dileriz. (Son Teslim: {son_teslim.strftime('%d.%m.%Y')})")
                            st.rerun()
                    except Exception as ex:
                        st.error(f"Ödünç alma hatası: {ex}")

        # ----------------------------------------------------
        # 2. ÖDÜNÇ ALDIKLARIM VE İADE (VERIFY)
        # ----------------------------------------------------
        elif user_menu == "🔄 Okumakta Olduklarım & İade (Verify)":
            st.markdown("### 🔄 Okumakta Olduğunuz Kitaplar & Teslim Doğrulama (Verify)")
            st.caption("Aldığınız kitapları buradan takip edebilir, kütüphaneye getirdiğinizde 'Teslim Ettim (Verify)' ile onaylayabilirsiniz.")

            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    o.IslemID,
                    k.KitapID,
                    k.KitapAdi,
                    k.Yazar,
                    k.Kategori,
                    o.OduncTarihi,
                    o.SecilenSureGun,
                    o.SonTeslimTarihi
                FROM OduncIslemleri o
                JOIN Kitaplar k ON o.KitapID = k.KitapID
                WHERE o.KullaniciID = %s AND o.TeslimEdildi = 0
                ORDER BY o.SonTeslimTarihi ASC
            """, (st.session_state.user_id,))
            aktif_oduncler = cursor.fetchall()
            conn.close()

            if not aktif_oduncler:
                st.success("🎉 Şu anda üzerinizde teslim edilmemiş herhangi bir eser bulunmuyor. Raflardan yeni bir kitap seçebilirsiniz!")
            else:
                for row in aktif_oduncler:
                    islem_id = row["IslemID"]
                    kitap_id = row["KitapID"]
                    kitap_adi = row["KitapAdi"]
                    yazar = row["Yazar"]
                    odunc_tarihi = row["OduncTarihi"]
                    secilen_gun = row["SecilenSureGun"]
                    son_teslim = row["SonTeslimTarihi"]

                    geciken_gun, anlik_ceza = hesapla_guncel_ceza(son_teslim)

                    with st.container(border=True):
                        col1, col2, col3 = st.columns([4, 3, 3])
                        with col1:
                            st.markdown(f"#### 📖 {kitap_adi}")
                            st.write(f"✍️ **Yazar:** {yazar} | 🏷️ **Tür:** {row['Kategori']}")
                            sure_metni = "3 Aylık" if secilen_gun == 90 else ("1 Aylık" if secilen_gun == 30 else f"{secilen_gun} Günlük")
                            st.caption(f"📅 Ödünç Alınma: {odunc_tarihi.strftime('%d.%m.%Y')} ({sure_metni})")

                        with col2:
                            st.write(f"⏰ **Son Teslim:** {son_teslim.strftime('%d.%m.%Y %H:%M')}")
                            if anlik_ceza > 0:
                                st.error(f"🚨 **GECİKTİ!** ({geciken_gun} Gün Aşım)\n\nTahakkuk Eden Ceza: **{anlik_ceza:.2f} TL**")
                            else:
                                kalan_sure = son_teslim - datetime.now()
                                st.success(f"✅ Süresi İçinde (Kalan: {kalan_sure.days} gün {kalan_sure.seconds//3600} saat)")

                        with col3:
                            st.write("")
                            if st.button("✅ Teslim Ettim (Verify)", key=f"btn_verify_{islem_id}", use_container_width=True):
                                try:
                                    iade_zamani = datetime.now()
                                    _, kesin_ceza = hesapla_guncel_ceza(son_teslim, iade_zamani)

                                    conn_up = get_connection()
                                    cur_up = conn_up.cursor()
                                    cur_up.execute("""
                                        UPDATE OduncIslemleri 
                                        SET TeslimEdildi = 1, IadeTarihi = %s, CezaTutari = %s
                                        WHERE IslemID = %s AND TeslimEdildi = 0
                                    """, (iade_zamani, kesin_ceza, islem_id))
                                    cur_up.execute(
                                        "UPDATE Kitaplar SET MevcutStok = MevcutStok + 1 WHERE KitapID = %s",
                                        (kitap_id,)
                                    )
                                    conn_up.commit()
                                    conn_up.close()

                                    if kesin_ceza > 0:
                                        st.warning(f"Kitap teslim alındı; ancak süre aşımı nedeniyle {kesin_ceza:.2f} TL gecikme bedeli tahakkuk etti.")
                                    else:
                                        st.success("Kitap başarıyla teslim edildi ve raflara geri eklendi!")
                                    st.rerun()
                                except Exception as err:
                                    st.error(f"İade işlemi sırasında hata: {err}")

        # ----------------------------------------------------
        # 3. CEZAİ ÜCRET SAYFASI
        # ----------------------------------------------------
        elif user_menu == "💸 Cezai Ücret Sayfası":
            st.markdown("### 💸 Cezai Ücret ve Gecikme Hesap Özeti")
            st.info(f"📌 **Kütüphane Tüzüğü:** Son teslim tarihini aşan her takvim günü için kütüphane fonuna **{GUNLUK_CEZA_UCRETI:.2f} TL** gecikme bedeli yansıtılır.")

            conn = get_raw_connection()
            query = """
                SELECT 
                    o.IslemID,
                    k.KitapAdi,
                    k.Yazar,
                    o.OduncTarihi,
                    o.SecilenSureGun,
                    o.SonTeslimTarihi,
                    o.IadeTarihi,
                    o.TeslimEdildi,
                    o.CezaTutari
                FROM OduncIslemleri o
                JOIN Kitaplar k ON o.KitapID = k.KitapID
                WHERE o.KullaniciID = %s
                ORDER BY o.OduncTarihi DESC
            """
            df_kullanici_ceza = pd.read_sql(query, conn, params=[st.session_state.user_id])
            conn.close()

            if df_kullanici_ceza.empty:
                st.info("Kütüphanemizde henüz bir ödünç alma geçmişiniz bulunmamaktadır.")
            else:
                def hesapla_satir_ceza(r):
                    if r["TeslimEdildi"] == 1:
                        return float(r["CezaTutari"])
                    _, c_tutar = hesapla_guncel_ceza(r["SonTeslimTarihi"])
                    return float(c_tutar)

                def durum_metni(r):
                    if r["TeslimEdildi"] == 1:
                        if pd.notnull(r["IadeTarihi"]):
                            return f"İade Edildi ({r['IadeTarihi'].strftime('%d.%m.%Y')})"
                        return "İade Edildi"
                    if datetime.now() > r["SonTeslimTarihi"]:
                        return "🚨 Gecikmede (Teslim Edilmedi)"
                    return "Devam Ediyor (Süresinde)"

                df_kullanici_ceza["HesaplananCeza"] = df_kullanici_ceza.apply(hesapla_satir_ceza, axis=1)
                df_kullanici_ceza["Durum"] = df_kullanici_ceza.apply(durum_metni, axis=1)

                toplam_borc = df_kullanici_ceza["HesaplananCeza"].sum()
                cezali_islem_sayisi = len(df_kullanici_ceza[df_kullanici_ceza["HesaplananCeza"] > 0])

                m1, m2, m3 = st.columns(3)
                m1.metric("Toplam Ceza Borcu", f"{toplam_borc:.2f} TL")
                m2.metric("Gecikmeli Eser Sayısı", f"{cezali_islem_sayisi} Adet")
                m3.metric("Günlük Tarife", f"{GUNLUK_CEZA_UCRETI:.2f} TL / Gün")

                st.markdown("<div class='vintage-divider'>✦ ━━━━━━━ ✦</div>", unsafe_allow_html=True)
                st.markdown("#### 📜 İşlem ve Ceza Dökümü")
                gosterim_df = df_kullanici_ceza[[
                    "KitapAdi", "Yazar", "OduncTarihi", "SecilenSureGun", "SonTeslimTarihi", "Durum", "HesaplananCeza"
                ]].rename(columns={
                    "KitapAdi": "Eser Adı",
                    "Yazar": "Yazar",
                    "OduncTarihi": "Ödünç Tarihi",
                    "SecilenSureGun": "Süre (Gün)",
                    "SonTeslimTarihi": "Son Teslim",
                    "Durum": "Teslim Durumu",
                    "HesaplananCeza": "Ceza Tutarı (TL)"
                })
                st.dataframe(gosterim_df, use_container_width=True, hide_index=True)

    # ========================================================
    # ADMİN (KÜTÜPHANE YÖNETİCİSİ) PANELİ
    # ========================================================
    elif st.session_state.role == "admin":
        admin_menu = st.sidebar.radio(
            "🛡️ Yönetici Menüsü",
            [
                "📊 Ödünç & İade Takip Defteri",
                "🚨 Ceza Alan Okurlar",
                "📦 Stok Takip & Artırma",
                "➕ Yeni Eser Tanımla",
                "👥 Kayıtlı Okurlar & Üyeler"
            ]
        )

        # ----------------------------------------------------
        # 1. ÖDÜNÇ & İADE TAKİP DEFTERİ
        # ----------------------------------------------------
        if admin_menu == "📊 Ödünç & İade Takip Defteri":
            st.markdown("### 📊 Kütüphane Ödünç & İade Kayıt Defteri")
            st.caption("Kimin hangi eseri ne zaman, kaç günlük (örn: 3 aylık) aldığını ve teslim durumunu takip edin.")

            conn = get_raw_connection()
            query = """
                SELECT 
                    o.IslemID,
                    u.Ad + ' ' + u.Soyad AS KullaniciAdi,
                    u.Email,
                    k.KitapAdi,
                    k.Yazar,
                    o.OduncTarihi,
                    o.SecilenSureGun,
                    o.SonTeslimTarihi,
                    o.TeslimEdildi,
                    o.IadeTarihi,
                    o.CezaTutari
                FROM OduncIslemleri o
                JOIN Kullanicilar u ON o.KullaniciID = u.KullaniciID
                JOIN Kitaplar k ON o.KitapID = k.KitapID
                ORDER BY o.OduncTarihi DESC
            """
            df_admin_odunc = pd.read_sql(query, conn)
            conn.close()

            if df_admin_odunc.empty:
                st.info("Kayıt defterinde henüz ödünç alma kaydı bulunmuyor.")
            else:
                col_f1, col_f2 = st.columns([3, 1])
                with col_f1:
                    filtre_kullanici = st.text_input("🔍 Okur Adı, E-posta veya Kitap Ara:").strip()
                with col_f2:
                    filtre_durum = st.selectbox("Durum:", ["Tümü", "Teslim Edilmiş", "Halen Okurda / Gecikmede"])

                if filtre_kullanici:
                    df_admin_odunc = df_admin_odunc[
                        df_admin_odunc["KullaniciAdi"].str.contains(filtre_kullanici, case=False, na=False) |
                        df_admin_odunc["Email"].str.contains(filtre_kullanici, case=False, na=False) |
                        df_admin_odunc["KitapAdi"].str.contains(filtre_kullanici, case=False, na=False)
                    ]

                if filtre_durum == "Teslim Edilmiş":
                    df_admin_odunc = df_admin_odunc[df_admin_odunc["TeslimEdildi"] == 1]
                elif filtre_durum == "Halen Okurda / Gecikmede":
                    df_admin_odunc = df_admin_odunc[df_admin_odunc["TeslimEdildi"] == 0]

                df_admin_odunc["Süre Açıklaması"] = df_admin_odunc["SecilenSureGun"].apply(
                    lambda g: f"{g} Gün (3 Aylık)" if g == 90 else (f"{g} Gün (1 Aylık)" if g == 30 else f"{g} Gün")
                )
                df_admin_odunc["Durum"] = df_admin_odunc.apply(
                    lambda r: "✅ Teslim Edildi" if r["TeslimEdildi"] == 1 else ("🚨 GECİKTİ" if datetime.now() > r["SonTeslimTarihi"] else "⏳ Okurda"),
                    axis=1
                )

                st.dataframe(
                    df_admin_odunc[[
                        "IslemID", "KullaniciAdi", "Email", "KitapAdi", "OduncTarihi", "Süre Açıklaması", "SonTeslimTarihi", "Durum", "IadeTarihi", "CezaTutari"
                    ]].rename(columns={
                        "IslemID": "Kayıt No",
                        "KullaniciAdi": "Okur Adı Soyadı",
                        "Email": "E-posta",
                        "KitapAdi": "Eser Adı",
                        "OduncTarihi": "Ödünç Alma Tarihi",
                        "Süre Açıklaması": "Kaç Günlük Aldı?",
                        "SonTeslimTarihi": "Son Teslim Tarihi",
                        "Durum": "Durum",
                        "IadeTarihi": "İade Tarihi",
                        "CezaTutari": "Ceza (TL)"
                    }),
                    use_container_width=True,
                    hide_index=True
                )

        # ----------------------------------------------------
        # 2. CEZA ALAN KULLANICILAR
        # ----------------------------------------------------
        elif admin_menu == "🚨 Ceza Alan Okurlar":
            st.markdown("### 🚨 Gecikme Cezası Olan Okurlar ve Borç Dökümü")
            st.caption("Hem teslim edilmiş borcu olan hem de teslim etmeyip tarihi aşmış tüm kayıtlar.")

            conn = get_raw_connection()
            query = """
                SELECT 
                    o.IslemID,
                    u.Ad + ' ' + u.Soyad AS KullaniciAdi,
                    u.Email,
                    k.KitapAdi,
                    o.OduncTarihi,
                    o.SonTeslimTarihi,
                    o.TeslimEdildi,
                    o.IadeTarihi,
                    o.CezaTutari
                FROM OduncIslemleri o
                JOIN Kullanicilar u ON o.KullaniciID = u.KullaniciID
                JOIN Kitaplar k ON o.KitapID = k.KitapID
            """
            df_cezalilar = pd.read_sql(query, conn)
            conn.close()

            if not df_cezalilar.empty:
                def admin_ceza_hesapla(r):
                    if r["TeslimEdildi"] == 1:
                        return float(r["CezaTutari"])
                    _, c_tutar = hesapla_guncel_ceza(r["SonTeslimTarihi"])
                    return float(c_tutar)

                df_cezalilar["ToplamCeza"] = df_cezalilar.apply(admin_ceza_hesapla, axis=1)
                df_aktif_cezalilar = df_cezalilar[df_cezalilar["ToplamCeza"] > 0]

                if df_aktif_cezalilar.empty:
                    st.success("🎉 Harika! Şu anda kütüphanemizde gecikme cezası bulunan hiçbir okur yok.")
                else:
                    toplam_kutuphane_alacagi = df_aktif_cezalilar["ToplamCeza"].sum()
                    st.metric("Kütüphanenin Toplam Ceza Alacağı", f"{toplam_kutuphane_alacagi:.2f} TL")

                    st.dataframe(
                        df_aktif_cezalilar[[
                            "KullaniciAdi", "Email", "KitapAdi", "SonTeslimTarihi", "ToplamCeza"
                        ]].rename(columns={
                            "KullaniciAdi": "Borçlu Okur",
                            "Email": "E-posta",
                            "KitapAdi": "İlgili Eser",
                            "SonTeslimTarihi": "Son Teslim Tarihi",
                            "ToplamCeza": "Hesaplanan Ceza (TL)"
                        }),
                        use_container_width=True,
                        hide_index=True
                    )
            else:
                st.info("Kayıt bulunamadı.")

        # ----------------------------------------------------
        # 3. STOK TAKİP VE ARTIRMA
        # ----------------------------------------------------
        elif admin_menu == "📦 Stok Takip & Artırma":
            st.markdown("### 📦 Kitap Stok Sayımı & Stok Artırma")
            st.caption("Raflardaki mevcut baskı sayılarını kontrol edin ve yeni kopyalar ekleyin.")
            
            conn = get_raw_connection()
            df_stoklar = pd.read_sql(
                "SELECT KitapID, KitapAdi, Yazar, Kategori, ToplamStok, MevcutStok FROM Kitaplar ORDER BY KitapID ASC",
                conn
            )
            conn.close()

            df_stoklar["Ödünçteki Adet"] = df_stoklar["ToplamStok"] - df_stoklar["MevcutStok"]

            st.dataframe(
                df_stoklar.rename(columns={
                    "KitapID": "Eser No",
                    "KitapAdi": "Eser Adı",
                    "Yazar": "Yazar",
                    "Kategori": "Tür",
                    "ToplamStok": "Toplam Stok",
                    "MevcutStok": "Raftaki Stok"
                }),
                use_container_width=True,
                hide_index=True
            )

            st.markdown("<div class='vintage-divider'>✦ ━━━━━━━ ✦</div>", unsafe_allow_html=True)
            st.markdown("#### 🔼 Bir Eserin Baskı / Kopya Stoğunu Artırın")
            col_s1, col_s2 = st.columns(2)
            with col_s1:
                kitap_stok_secenekleri = {
                    f"#{row['KitapID']} - {row['KitapAdi']} (Rafta: {row['MevcutStok']} / Toplam: {row['ToplamStok']})": row['KitapID']
                    for _, row in df_stoklar.iterrows()
                }
                secilen_stok_kitap_etiket = st.selectbox("Stoğu Artırılacak Eser:", list(kitap_stok_secenekleri.keys()))
                secilen_stok_kitap_id = kitap_stok_secenekleri[secilen_stok_kitap_etiket]

            with col_s2:
                eklenecek_stok_adet = st.number_input("Eklenecek Kopya Adedi:", min_value=1, max_value=500, value=1)

            if st.button("➕ Stoğu Güncelle", use_container_width=True):
                try:
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("""
                        UPDATE Kitaplar 
                        SET ToplamStok = ToplamStok + %s, MevcutStok = MevcutStok + %s 
                        WHERE KitapID = %s
                    """, (eklenecek_stok_adet, eklenecek_stok_adet, secilen_stok_kitap_id))
                    conn.commit()
                    conn.close()
                    st.success(f"✅ Eser stoğuna başarıyla +{eklenecek_stok_adet} yeni kopya eklendi!")
                    st.rerun()
                except Exception as err:
                    st.error(f"Stok artırma hatası: {err}")

        # ----------------------------------------------------
        # 4. YENİ KİTAP EKLEME
        # ----------------------------------------------------
        elif admin_menu == "➕ Yeni Eser Tanımla":
            st.markdown("### ➕ Kütüphane Envanterine Yeni Eser Kaydı")
            st.caption("Koleksiyonunuza yeni bir kitap kazandırmak için formu doldurun.")

            with st.form("form_yeni_kitap"):
                col_y1, col_y2 = st.columns(2)
                with col_y1:
                    yeni_kitap_adi = st.text_input("Kitap / Eser Adı *").strip()
                    yeni_yazar = st.text_input("Yazar Adı *").strip()
                with col_y2:
                    yeni_kategori = st.selectbox(
                        "Edebiyat Türü / Kategori",
                        ["Edebiyat", "Klasik", "Roman", "Bilim Kurgu", "Tarih", "Yazılım", "Felsefe", "Kişisel Gelişim", "Sanat", "Şiir", "Diğer"]
                    )
                    yeni_adet = st.number_input("Başlangıç Kopya Adedi", min_value=1, max_value=500, value=3)

                btn_kitap_kaydet = st.form_submit_button("📖 Eseri Kütüphaneye Kazandır", use_container_width=True)

                if btn_kitap_kaydet:
                    if not yeni_kitap_adi or not yeni_yazar:
                        st.warning("⚠️ Kitap adı ve yazar alanları zorunludur!")
                    else:
                        try:
                            conn = get_connection()
                            cursor = conn.cursor()
                            cursor.execute(
                                """INSERT INTO Kitaplar (KitapAdi, Yazar, Kategori, ToplamStok, MevcutStok, EklenmeTarihi)
                                   VALUES (%s, %s, %s, %s, %s, GETDATE())""",
                                (yeni_kitap_adi, yeni_yazar, yeni_kategori, yeni_adet, yeni_adet)
                            )
                            conn.commit()
                            conn.close()
                            st.success(f"🎉 '{yeni_kitap_adi}' ({yeni_adet} adet) başarıyla kütüphane raflarına eklendi!")
                        except Exception as err:
                            st.error(f"Kitap eklenirken hata: {err}")

        # ----------------------------------------------------
        # 5. KAYITLI OKURLAR & ÜYELER
        # ----------------------------------------------------
        elif admin_menu == "👥 Kayıtlı Okurlar & Üyeler":
            st.markdown("### 👥 Kütüphane Kayıtlı Okur & Yönetici Kütüğü")
            st.caption("Kütüphanemize üye olmuş tüm okurlar ve sistem yöneticileri.")

            try:
                conn = get_raw_connection()
                query_uyeler = """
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
                df_uyeler = pd.read_sql(query_uyeler, conn)
                conn.close()

                col_u1, col_u2 = st.columns([3, 1])
                with col_u1:
                    filtre_uye = st.text_input("🔍 Okur Adı, Soyadı veya E-posta İle Ara:").strip()
                with col_u2:
                    filtre_rol = st.selectbox("Yetki Rolü:", ["Tümü", "admin", "user"])

                if filtre_uye:
                    df_uyeler = df_uyeler[
                        df_uyeler["Ad"].str.contains(filtre_uye, case=False, na=False) |
                        df_uyeler["Soyad"].str.contains(filtre_uye, case=False, na=False) |
                        df_uyeler["Email"].str.contains(filtre_uye, case=False, na=False)
                    ]

                if filtre_rol != "Tümü":
                    df_uyeler = df_uyeler[df_uyeler["Rol"] == filtre_rol]

                df_uyeler["Rol"] = df_uyeler["Rol"].apply(
                    lambda r: "🛡️ Yönetici (Admin)" if r == "admin" else "👤 Okur (User)"
                )

                st.dataframe(
                    df_uyeler.rename(columns={
                        "KullaniciID": "Üye No",
                        "Ad": "Ad",
                        "Soyad": "Soyad",
                        "Email": "E-posta",
                        "Rol": "Yetki Rolü",
                        "KayitTarihi": "Kayıt Tarihi"
                    }),
                    use_container_width=True,
                    hide_index=True
                )
                st.caption(f"Kütükte listelenen toplam üye sayısı: **{len(df_uyeler)}**")
            except Exception as err:
                st.error(f"Okurlar listelenirken veritabanı hatası oluştu: {err}")
