# 📚 XenLibrary - Kütüphane Yönetim Sistemi

Bu proje; **Python (Streamlit)** ve **Docker üzerinde çalışan Microsoft SQL Server 2022** kullanılarak geliştirilmiş, hem web hem de **yerel Linux Masaüstü Uygulaması (Desktop App)** olarak çalışabilen kapsamlı bir Sahaf & Kütüphane Yönetim Sistemidir.

---

## 🖥️ Linux Masaüstü Uygulaması (Tek Tıkla Kurulum)

Uygulamayı masaüstüne ve uygulama menüsüne **çerçevesiz vintage açılış ekranı (GTK3 + WebKit2 splash)**, **otomatik MSSQL Docker konteyneri başlatma**, **adres çubuksuz Chrome App penceresi** ve **kapanışta otomatik Streamlit temizliği** ile yerel bir masaüstü uygulaması olarak kurabilirsiniz:

```bash
chmod +x desktop/install_desktop_app.sh desktop/launch_xenlibrary.sh
./desktop/install_desktop_app.sh
```

Doğrudan terminalden başlatıcı seçenekleriyle çalıştırmak için:
```bash
./desktop/launch_xenlibrary.sh --app       # Çerçevesiz splash + Chrome App penceresi (Port 8502)
./desktop/launch_xenlibrary.sh --browser   # Sunucuyu başlatıp varsayılan tarayıcıda açar
./desktop/launch_xenlibrary.sh --stop      # Arka plandaki Streamlit sunucusunu durdurur
```

> Masaüstü uygulaması varsayılan olarak **8502** portunda çalışır (8501 portundaki diğer uygulamalarla çakışmaz) ve MSSQL konteyneri (`mssql-server` veya `xenlibrary-mssql`) kapalıysa otomatik başlatıp şemayı doğrular.

---

## 🐳 Docker ile Tek Komutta Kurulum (Önerilen)

Bilgisayarınızda yalnızca **Docker** (Windows/macOS için Docker Desktop, Linux için Docker Engine + Compose) kurulu olması yeterlidir. Python veya SQL Server kurmanız gerekmez; veritabanı, tablolar ve 65 başlangıç kitabı ilk açılışta otomatik olarak oluşturulur.

```bash
git clone https://github.com/DolphinBlacksmith/XenLibrary_Management_System.git
cd XenLibrary_Management_System
docker compose up -d --build
```

Kurulum tamamlandıktan sonra (ilk açılışta MSSQL'in hazır olması 20-30 saniye sürebilir) tarayıcınızdan şu adresi açın:

- **Uygulama:** http://localhost:8501

Durdurmak için:
```bash
docker compose down
```

*(Port çakışması yaşarsanız `APP_HOST_PORT=8502 MSSQL_HOST_PORT=11433 docker compose up -d --build` şeklinde farklı portlarla başlatabilirsiniz.)*

---

## 💻 Yerel (Docker Olmadan Uygulama Çalıştırma)

MSSQL sunucusu `127.0.0.1:1433` adresinde zaten çalışıyorsa:

```bash
pip install -r requirements.txt
python3 init_db.py
streamlit run app.py
```

---

## 🔑 Giriş Bilgileri

* **Kütüphane Yöneticisi (Admin):**
  * **Kullanıcı Adı / E-posta:** `admin`
  * **Şifre:** `123`
* **Örnek Okur Hesabı:**
  * **E-posta:** `ogrenci@xenlibrary.com`
  * **Şifre:** `123456`
* **Yeni Kullanıcılar:**
  * Giriş ekranındaki **"📜 Yeni Okur Kaydı"** sekmesinden ad, soyad, e-posta ve şifre ile anında üye olabilirler.

---

## 🛠️ Veritabanı ve Ortam Değişkenleri

Varsayılan değerler (gerekirse ortam değişkeni ile değiştirilebilir):

| Değişken | Varsayılan (Yerel) | Docker Compose |
| --- | --- | --- |
| `DB_SERVER` | `127.0.0.1` | `mssql` |
| `DB_PORT` | `1433` | `1433` |
| `DB_NAME` | `XenLibrary` | `XenLibrary` |
| `DB_USER` | `sa` | `sa` |
| `DB_PASSWORD` | `YunusMssql123!` | `YunusMssql123!` |

* **SQL Şema Dosyası:** `schema.sql`
* **Otomatik Kurulum Betiği:** `init_db.py`
* **Masaüstü Uygulaması Paketi:** `desktop/` (`icon.png`, `splash.html`, `splash_window.py`, `launch_xenlibrary.sh`, `install_desktop_app.sh`)
* **Birim Testleri:** `python3 tests.py` (Docker içinde: `docker compose exec app python tests.py`)

---

## ✨ Fonksiyonel Özellikler

### 👤 Kullanıcı (Üye) Paneli:
1. **Kitap Kataloğu ve Arama:**
   * Tüm kitapları listeleme, arama çubuğuyla Kitap Adı, Yazar veya Kategoriye göre anlık filtreleme.
   * Toplam kopya sayısı ve rafta kalan (mevcut) kopya sayısını görüntüleme.
2. **Esnek Süreli Ödünç Alma:**
   * Sadece rafta kopyası olan kitapları seçebilme.
   * Menüden süre seçimi: **7 Gün**, **15 Gün**, **30 Gün (1 Ay)** ve **90 Gün (3 Ay)**.
   * Ödünç alındığında stok otomatik olarak 1 düşer.
3. **Ödünç Takibi & İade (Verify Butonu):**
   * Üzerindeki aktif kitapları ve son teslim tarihini görme.
   * **`✅ Teslim Ettim (Verify)`** butonuyla iade doğrulama.
   * İade edildiğinde kitap otomatik olarak kütüphane stoğuna geri eklenir.
4. **Cezai Ücret Sayfası:**
   * Son teslim tarihi geçmiş kitaplar için günlük 15.00 TL gecikme bedeli tahakkuk eder.
   * Anlık ceza hesaplaması, toplam borç ve gecikme detayları dökümü.

### 🛡️ Admin (Yönetici) Paneli:
1. **Ödünç & İade Takip Defteri:**
   * Kimin hangi kitabı, ne zaman, kaç günlük aldığını ve teslim durumunu listeleme.
2. **Ceza Alan Okurlar:**
   * Gecikmesi olan ve ceza borcu bulunan tüm kullanıcılar ile ceza tutarlarını görüntüleme.
3. **Stok Takip & Artırma:**
   * Mevcut kitapların raftaki ve ödünçteki stok sayılarını izleme ve tek tıkla kopya ekleme.
4. **Yeni Eser Tanımla:**
   * Kütüphaneye yeni kitap adı, yazar, kategori ve başlangıç stok adediyle eser ekleme.
5. **Kayıtlı Okurlar & Üyeler:**
   * Tüm kütüphane üyelerini, rollerini ve kayıt tarihlerini inceleme.
