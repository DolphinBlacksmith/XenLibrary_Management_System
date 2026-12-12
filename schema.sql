-- ============================================================
-- XenLibrary - Kütüphane Yönetim Sistemi Veritabanı Şeması
-- Microsoft SQL Server 2022
-- ============================================================

-- 1. Veritabanını Oluşturma
IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'XenLibrary')
BEGIN
    CREATE DATABASE XenLibrary;
END
GO

USE XenLibrary;
GO

-- 2. Kullanıcılar Tablosu
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Kullanicilar')
BEGIN
    CREATE TABLE Kullanicilar (
        KullaniciID INT IDENTITY(1,1) PRIMARY KEY,
        Ad NVARCHAR(50) NOT NULL,
        Soyad NVARCHAR(50) NOT NULL,
        Email NVARCHAR(100) NOT NULL UNIQUE,
        Sifre NVARCHAR(100) NOT NULL,
        Rol NVARCHAR(20) NOT NULL DEFAULT 'user', -- 'admin' veya 'user'
        KayitTarihi DATETIME DEFAULT GETDATE()
    );
END
GO

-- 3. Kitaplar Tablosu
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'Kitaplar')
BEGIN
    CREATE TABLE Kitaplar (
        KitapID INT IDENTITY(1,1) PRIMARY KEY,
        KitapAdi NVARCHAR(150) NOT NULL,
        Yazar NVARCHAR(100) NOT NULL,
        Kategori NVARCHAR(50) NOT NULL DEFAULT 'Genel',
        ToplamStok INT NOT NULL DEFAULT 1,
        MevcutStok INT NOT NULL DEFAULT 1,
        EklenmeTarihi DATETIME DEFAULT GETDATE(),
        CONSTRAINT CK_Kitaplar_Stok CHECK (MevcutStok >= 0 AND MevcutStok <= ToplamStok)
    );
END
GO

-- 4. Ödünç İşlemleri Tablosu
IF NOT EXISTS (SELECT * FROM sys.tables WHERE name = 'OduncIslemleri')
BEGIN
    CREATE TABLE OduncIslemleri (
        IslemID INT IDENTITY(1,1) PRIMARY KEY,
        KullaniciID INT NOT NULL,
        KitapID INT NOT NULL,
        OduncTarihi DATETIME NOT NULL DEFAULT GETDATE(),
        SecilenSureGun INT NOT NULL DEFAULT 15,
        SonTeslimTarihi DATETIME NOT NULL,
        IadeTarihi DATETIME NULL,
        TeslimEdildi BIT NOT NULL DEFAULT 0,
        CezaTutari DECIMAL(10,2) NOT NULL DEFAULT 0.00,
        CONSTRAINT FK_Odunc_Kullanici FOREIGN KEY (KullaniciID) REFERENCES Kullanicilar(KullaniciID) ON DELETE CASCADE,
        CONSTRAINT FK_Odunc_Kitap FOREIGN KEY (KitapID) REFERENCES Kitaplar(KitapID) ON DELETE CASCADE
    );
END
GO

-- 5. Başlangıç / Varsayılan Verileri Ekleme

-- Admin kullanıcısı (admin / 123)
IF NOT EXISTS (SELECT 1 FROM Kullanicilar WHERE Email = 'admin')
BEGIN
    INSERT INTO Kullanicilar (Ad, Soyad, Email, Sifre, Rol)
    VALUES (N'Sistem', N'Yöneticisi', N'admin', N'123', N'admin');
END
GO

-- Örnek Normal Kullanıcı
IF NOT EXISTS (SELECT 1 FROM Kullanicilar WHERE Email = 'ogrenci@xenlibrary.com')
BEGIN
    INSERT INTO Kullanicilar (Ad, Soyad, Email, Sifre, Rol)
    VALUES (N'Ahmet', N'Yılmaz', N'ogrenci@xenlibrary.com', N'123456', N'user');
END
GO

-- Örnek Kitaplar
INSERT INTO Kitaplar (KitapAdi, Yazar, Kategori, ToplamStok, MevcutStok)
SELECT v.KitapAdi, v.Yazar, v.Kategori, v.ToplamStok, v.MevcutStok
FROM (VALUES
    (N'Suç ve Ceza', N'Fyodor Dostoyevski', N'Klasik', 5, 5),
    (N'1984', N'George Orwell', N'Distopya', 4, 4),
    (N'Dune', N'Frank Herbert', N'Bilim Kurgu', 4, 4),
    (N'Veri Bilimine Giriş', N'Joel Grus', N'Yazılım', 2, 2),
    (N'Bitki Sistematiği', N'Michael G. Simpson', N'Diğer', 5, 5),
    (N'Sefiller', N'Victor Hugo', N'Klasik', 5, 5),
    (N'Dönüşüm', N'Franz Kafka', N'Klasik', 6, 6),
    (N'Kürk Mantolu Madonna', N'Sabahattin Ali', N'Roman', 8, 8),
    (N'Tutunamayanlar', N'Oğuz Atay', N'Roman', 4, 4),
    (N'İnce Memed', N'Yaşar Kemal', N'Roman', 5, 5),
    (N'Yüzyıllık Yalnızlık', N'Gabriel García Márquez', N'Edebiyat', 4, 4),
    (N'Kırmızı Pazartesi', N'Gabriel García Márquez', N'Edebiyat', 5, 5),
    (N'Cesur Yeni Dünya', N'Aldous Huxley', N'Bilim Kurgu', 5, 5),
    (N'Fahrenheit 451', N'Ray Bradbury', N'Bilim Kurgu', 6, 6),
    (N'Otostopçunun Galaksi Rehberi', N'Douglas Adams', N'Bilim Kurgu', 4, 4),
    (N'Vakıf', N'Isaac Asimov', N'Bilim Kurgu', 3, 3),
    (N'Ben, Robot', N'Isaac Asimov', N'Bilim Kurgu', 4, 4),
    (N'Simyacı', N'Paulo Coelho', N'Felsefe', 7, 7),
    (N'Körlük', N'José Saramago', N'Edebiyat', 5, 5),
    (N'Görmek', N'José Saramago', N'Edebiyat', 3, 3),
    (N'Yabancı', N'Albert Camus', N'Felsefe', 6, 6),
    (N'Veba', N'Albert Camus', N'Klasik', 4, 4),
    (N'Satranç', N'Stefan Zweig', N'Klasik', 8, 8),
    (N'Olağanüstü Bir Gece', N'Stefan Zweig', N'Klasik', 5, 5),
    (N'Bilinmeyen Bir Kadının Mektubu', N'Stefan Zweig', N'Klasik', 6, 6),
    (N'Hayvan Çiftliği', N'George Orwell', N'Klasik', 8, 8),
    (N'Kumarbaz', N'Fyodor Dostoyevski', N'Klasik', 4, 4),
    (N'Karamazov Kardeşler', N'Fyodor Dostoyevski', N'Klasik', 4, 4),
    (N'Yeraltından Notlar', N'Fyodor Dostoyevski', N'Klasik', 5, 5),
    (N'Savaş ve Barış', N'Lev Tolstoy', N'Klasik', 3, 3),
    (N'Anna Karenina', N'Lev Tolstoy', N'Klasik', 4, 4),
    (N'İnsan Neyle Yaşar?', N'Lev Tolstoy', N'Klasik', 7, 7),
    (N'Nutuk', N'Mustafa Kemal Atatürk', N'Tarih', 7, 7),
    (N'Sapiens: Hayvanlardan Tanrılara', N'Yuval Noah Harari', N'Tarih', 6, 6),
    (N'Homo Deus', N'Yuval Noah Harari', N'Tarih', 4, 4),
    (N'Tüfek, Mikrop ve Çelik', N'Jared Diamond', N'Tarih', 4, 4),
    (N'Kısa Türkiye Tarihi', N'Sina Akşin', N'Tarih', 3, 3),
    (N'İlber Ortaylı Seyahatnamesi', N'İlber Ortaylı', N'Tarih', 5, 5),
    (N'Bir Ömür Nasıl Yaşanır?', N'İlber Ortaylı', N'Kişisel Gelişim', 6, 6),
    (N'Temiz Kod (Clean Code)', N'Robert C. Martin', N'Yazılım', 5, 5),
    (N'The Pragmatic Programmer', N'David Thomas, Andrew Hunt', N'Yazılım', 4, 4),
    (N'Refactoring', N'Martin Fowler', N'Yazılım', 3, 3),
    (N'Design Patterns (Gang of GoF)', N'Erich Gamma vd.', N'Yazılım', 3, 3),
    (N'Designing Data-Intensive Applications', N'Martin Kleppmann', N'Yazılım', 4, 4),
    (N'Introduction to Algorithms (CLRS)', N'Thomas H. Cormen vd.', N'Yazılım', 3, 3),
    (N'Python Crash Course', N'Eric Matthes', N'Yazılım', 5, 5),
    (N'Clean Architecture', N'Robert C. Martin', N'Yazılım', 4, 4),
    (N'Böyle Söyledi Zerdüşt', N'Friedrich Nietzsche', N'Felsefe', 5, 5),
    (N'Devlet', N'Platon', N'Felsefe', 5, 5),
    (N'Sofie''nin Dünyası', N'Jostein Gaarder', N'Felsefe', 6, 6),
    (N'Kendime Düşünceler', N'Marcus Aurelius', N'Felsefe', 7, 7),
    (N'Atomik Alışkanlıklar', N'James Clear', N'Kişisel Gelişim', 7, 7),
    (N'İnsanın Anlam Arayışı', N'Viktor E. Frankl', N'Felsefe', 6, 6),
    (N'Sanatın Öyküsü', N'E. H. Gombrich', N'Sanat', 3, 3),
    (N'Görme Biçimleri', N'John Berger', N'Sanat', 5, 5),
    (N'Bütün Şiirleri', N'Orhan Veli Kanık', N'Şiir', 6, 6),
    (N'Henüz Vakit Varken Gülüm', N'Nâzım Hikmet', N'Şiir', 5, 5),
    (N'Göğe Bakma Durağı', N'Turgut Uyar', N'Şiir', 5, 5),
    (N'Sevda Sözleri', N'Cemal Süreya', N'Şiir', 6, 6),
    (N'Saatleri Ayarlama Enstitüsü', N'Ahmet Hamdi Tanpınar', N'Roman', 5, 5),
    (N'Puslu Kıtalar Atlası', N'İhsan Oktay Anar', N'Roman', 5, 5),
    (N'Beyaz Kale', N'Orhan Pamuk', N'Roman', 4, 4),
    (N'Kara Kitap', N'Orhan Pamuk', N'Roman', 4, 4),
    (N'Kuyucaklı Yusuf', N'Sabahattin Ali', N'Roman', 6, 6),
    (N'Küçük Prens', N'Antoine de Saint-Exupéry', N'Klasik', 8, 8)
) AS v(KitapAdi, Yazar, Kategori, ToplamStok, MevcutStok)
WHERE NOT EXISTS (SELECT 1 FROM Kitaplar k WHERE k.KitapAdi = v.KitapAdi);
GO
