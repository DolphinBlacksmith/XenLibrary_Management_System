-- 1. Kullanıcılar Tablosu (Admin ve Üyeler)
CREATE TABLE Kullanicilar (
    KullaniciID INT            IDENTITY (1, 1) PRIMARY KEY,
    Ad          NVARCHAR (50)  NOT NULL,
    Soyad       NVARCHAR (50)  NOT NULL,
    Email       NVARCHAR (100) UNIQUE NOT NULL,
    Sifre       NVARCHAR (100) NOT NULL,
    Rol         NVARCHAR (20)  DEFAULT 'user' -- 'admin' veya 'user'
);


GO
-- 2. Kitaplar Tablosu
CREATE TABLE Kitaplar (
    KitapID    INT            IDENTITY (1, 1) PRIMARY KEY,
    KitapAdi   NVARCHAR (150) NOT NULL,
    Yazar      NVARCHAR (100) NOT NULL,
    Kategori   NVARCHAR (50) ,
    ToplamStok INT            DEFAULT 1 NOT NULL,
    MevcutStok INT            DEFAULT 1 NOT NULL
);


GO
-- 3. Ödünç İşlemleri ve Ceza Takip Tablosu
CREATE TABLE OduncIslemleri (
    IslemID         INT             IDENTITY (1, 1) PRIMARY KEY,
    KullaniciID     INT             FOREIGN KEY REFERENCES Kullanicilar (KullaniciID),
    KitapID         INT             FOREIGN KEY REFERENCES Kitaplar (KitapID),
    OduncTarihi     DATETIME        DEFAULT GETDATE(),
    SecilenSureGun  INT             NOT NULL, -- Örn: 7, 15, 30, 90 (3 ay)
    SonTeslimTarihi DATETIME        NOT NULL,
    IadeTarihi      DATETIME        NULL,
    TeslimEdildi    BIT             DEFAULT 0, -- 0: Kullanıcıda, 1: İade Edildi
    CezaTutari      DECIMAL (10, 2) DEFAULT 0.00
);


GO
-- Varsayılan Admin Hesabı (Giriş için Email: admin, Şifre: 123)
INSERT  INTO Kullanicilar (
    Ad,
    Soyad,
    Email,
    Sifre,
    Rol
)
VALUES                    (N'Sistem', N'Yöneticisi', 'admin', '123', 'admin');

-- Örnek Başlangıç Kitapları
INSERT  INTO Kitaplar (
    KitapAdi,
    Yazar,
    Kategori,
    ToplamStok,
    MevcutStok
)
VALUES                (N'Suç ve Ceza', N'Fyodor Dostoyevski', N'Klasik', 5, 5),
                      (N'1984', N'George Orwell', N'Distopya', 3, 3),
                      (N'Dune', N'Frank Herbert', N'Bilim Kurgu', 4, 4),
                      (N'Veri Bilimine Giriş', N'Joel Grus', N'Yazılım', 2, 2);