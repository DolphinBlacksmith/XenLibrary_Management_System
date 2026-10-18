# 📚 Xen Library Management System

**Xen Library Management System**, Python (Streamlit) ve Microsoft SQL Server (MSSQL) kullanılarak geliştirilmiş, gelişmiş bir kütüphane yönetim otomasyonudur. Proje; kütüphane görevlileri ve üyeler için rol tabanlı yetkilendirme, akıllı arama/filtreleme, dinamik stok yönetimi ve veritabanı seviyesinde kontrol edilen ceza/ödünç takip mekanizmaları sunar.

---

## ✨ Öne Çıkan Özellikler

### 👤 Kütüphaneci (Yönetici) Modülü
* **Kitap & Stok Yönetimi:** Sisteme yeni kitaplar, yazarlar, kategoriler ekleme ve kitap bazlı barkodlu fiziksel kopya yönetimi.
* **Ödünç Verme İşlemleri:** Üyelerin mevcut ödünç limitlerini ve gecikmiş cezalarını otomatik kontrol ederek kitap teslim etme (`sp_OduncVer`).
* **İade Alma & Otomatik Ceza Hesaplama:** Teslim tarihi geçen kitaplar için gün başına otomatik ceza tutarı hesaplama ve iade alma (`sp_IadeAl`).
* **Sistem Analitiği & İstatistikler:** Toplam kitap sayısı, aktif üyeler, dışarıdaki kitaplar ve toplam gecikme cezalarını gösteren dinamik özet paneli.

### 👥 Üye (Kullanıcı) Modülü
* **Gelişmiş Katalog Arama:** Kitap adı, yazar veya kategoriye göre anlık filtreleme ve stok/kopya durum kontrolü.
* **Kişisel Profil & Geçmiş:** Üyenin elindeki mevcut kitaplar, teslim tarihleri, geçmiş ödünç hareketleri ve varsa birikmiş ceza puanı/tutarı takibi.

---

## 🛠️ Teknolojiler ve Mimari

* **Arayüz (Frontend):** Python 3.x, Streamlit
* **Veritabanı (Backend):** Microsoft SQL Server (MSSQL)
* **Veri Bağlantısı:** `pyodbc`, `pandas`
* **İş Mantığı (Business Logic):** SQL Stored Procedures (`dbo.sp_OduncVer`, `dbo.sp_IadeAl`), Foreign Key ilişkileri ve View yapıları.

---

## 📁 Proje Dosya Yapısı

```text
Xen_Library/
├── Database/
│   └── XenLibraryDB.sql     # Veritabanı şema, saklı yordam ve örnek veri betiği
├── Xen_Interface/
│   └── Xen_Interface.py     # Streamlit ana uygulama arayüzü
├── agatha_ekle.py           # Otomatik toplu veri ekleme betikleri
├── kitap_ekle.py
└── README.md                # Proje dokümantasyonu
