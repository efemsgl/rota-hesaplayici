# ✈️ Havacılık Rota ve Tahmini Uçuş Süresi Hesaplayıcı
### *Aviation Route & Flight Duration Calculator with Haversine Formula*

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)](test_rota_hesaplayici.py)
[![Code Style](https://img.shields.io/badge/code%20style-PEP%208-orange.svg)](https://peps.python.org/pep-0008/)
[![Dependencies](https://img.shields.io/badge/dependencies-none%20(standard%20library)-lightgrey.svg)](#)

Havacılık navigasyonunda küresel Dünya eğriliğini dikkate alarak iki coğrafi koordinat veya havalimanı arasındaki **Büyük Daire (Great Circle)** mesafesini, **başlangıç rota istikametini (Heading/Bearing)** ve **tahmini uçuş süresini (Airborne & Block Time)** hesaplayan profesyonel bir Python projesidir.

---

## 📌 İçindekiler
- [Özellikler](#-özellikler)
- [Matematiksel Arka Plan (Haversine Formülü)](#-matematiksel-arka-plan-haversine-formülü)
- [Kurulum ve Çalıştırma](#-kurulum-ve-çalıştırma)
- [Örnek Konsol Çıktısı](#-örnek-konsol-çıktısı)
- [Modüler Python API Kullanımı](#-modüler-python-api-kullanımı)
- [Proje Mimarisi](#-proje-mimarisi)
- [Birim Testler (Unit Tests)](#-birim-testler-unit-tests)
- [Lisans](#-lisans)

---

## ✨ Özellikler

- 📐 **Haversine Algoritması ile Hassas Ölçüm:** İki koordinat arasındaki küresel yay mesafesini santimetre hassasiyetinde hesaplar.
- 🛫 **Havacılık Standartları Desteği:**
  - **Kilometre (km)** ve uluslararası havacılık birimi olan **Deniz Mili (NM - Nautical Miles)** çıktıları.
  - Hız birimleri: Hem **km/s** hem de **knot (KTAS)** gösterimi.
- 🧭 **Başlangıç Rota İstikameti (Initial Bearing / Heading):** Kalkış anında uçağın yönelmesi gereken pusula açısı ($0^\circ - 360^\circ$) ve 16 ana/ara pusula yönü (örn: *Kuzeybatı*, *Doğu-Güneydoğu*).
- ⏱️ **İkili Uçuş Süresi Analizi:**
  - **Net Seyir Süresi (Airborne Time):** Yalnızca havadaki seyir sürati üzerinden hesaplanan uçuş süresi.
  - **Blok Süre (Block-to-Block Time):** Taksi, pist sırası, kalkış tırmanışı, alçalma ve iniş yaklaşması tamponlarını içeren gerçekçi kapıdan kapıya süre.
- 🗺️ **Zengin Havalimanı Veritabanı:** Türkiye (IST, SAW, ESB, ADB, AYT vb.) ve dünyanın (JFK, LHR, CDG, DXB, HND vb.) önemli meydanlarının koordinatlarını içerir.
- 📍 **Özel Koordinat Desteği:** Sistemde kayıtlı olmayan herhangi bir enlem/boylam çifti girilerek serbest hesaplama yapılabilir.
- ⚡ **Sıfır Dış Bağımlılık (Zero-Dependency):** Ekstra bir `pip install` paketine ihtiyaç duymaz, yalnızca yerleşik Python standart kütüphanesini (`math`, `dataclasses`, `typing`) kullanır.

---

## 📐 Matematiksel Arka Plan (Haversine Formülü)

Dünya tam bir düzlem olmadığından, iki coğrafi nokta arasındaki en kısa yol Öklid mesafesi ile değil, küresel yüzey üzerindeki **büyük daire yayı (great-circle path)** ile hesaplanır.

### Haversine Denklemi:
$$\operatorname{haversin}\left(\frac{d}{R}\right) = \operatorname{haversin}(\Delta\phi) + \cos(\phi_1)\cos(\phi_2)\operatorname{haversin}(\Delta\lambda)$$

Burada:
- $\phi_1, \phi_2$: Radyan cinsinden 1. ve 2. noktaların enlemleri (Latitude)
- $\lambda_1, \lambda_2$: Radyan cinsinden 1. ve 2. noktaların boylamları (Longitude)
- $\Delta\phi = \phi_2 - \phi_1$, $\Delta\lambda = \lambda_2 - \lambda_1$
- $R$: Dünya'nın ortalama yarıçapı ($\approx 6,371.0\text{ km}$ / $3,440.065\text{ NM}$)
- $d$: İki nokta arasındaki küresel mesafe

Açısal mesafe $c$ aşağıdaki gibi hesaplanır:
$$a = \sin^2\left(\frac{\Delta\phi}{2}\right) + \cos(\phi_1) \cdot \cos(\phi_2) \cdot \sin^2\left(\frac{\Delta\lambda}{2}\right)$$
$$c = 2 \cdot \operatorname{atan2}\left(\sqrt{a}, \sqrt{1 - a}\right)$$
$$d = R \cdot c$$

### Başlangıç Rota İstikameti (Initial Bearing):
$$\theta = \operatorname{atan2}\left(\sin(\Delta\lambda)\cos(\phi_2),\; \cos(\phi_1)\sin(\phi_2) - \sin(\phi_1)\cos(\phi_2)\cos(\Delta\lambda)\right)$$

---

## 🚀 Kurulum ve Çalıştırma

Projeyi bilgisayarınızda çalıştırmak için ek bir paket yüklemenize gerek yoktur. Bilgisayarınızda Python 3.8 veya üzeri bir sürümün yüklü olması yeterlidir.

### 1. Depoyu Klonlayın
```bash
git clone https://github.com/KULLANICI_ADINIZ/rota-hesaplayici.git
cd rota-hesaplayici
```

### 2. Uygulamayı Başlatın
```bash
python rota_hesaplayici.py
```

---

## 🖥️ Örnek Konsol Çıktısı

```text
========================================================================
✈️   HAVACILIK ROTA VE TAHMİNİ UÇUŞ SÜRESİ HESAPLAYICI
     Haversine Formülü ile Küresel Büyük Daire Navigasyonu
========================================================================

🔹 İŞLEM SEÇİNİZ:
  [1] Örnek Havalimanları Arası Rota Hesapla (IATA / Şehir)
  [2] Özel Koordinatlar (Enlem / Boylam) Arası Rota Hesapla
  [3] Kayıtlı Havalimanları Listesini Görüntüle
  [4] Çıkış

👉 Seçiminiz (1-4): 1

🛫 Kalkış Havalimanını Belirleyin (Örn: IST, ESB, JFK, LHR):
Kalkış IATA Kodu veya Şehir: IST

🛬 Varış Havalimanını Belirleyin:
Varış IATA Kodu veya Şehir: JFK

────────────────────────────────────────────────────────────────────────
📊 UÇUŞ ROTASI VE NAVİGASYON RAPORU
────────────────────────────────────────────────────────────────────────
🛫 Kalkış Noktası : [IST] İstanbul Havalimanı (İstanbul, Türkiye)
   Koordinat      : 41.2753° N/S, 28.7519° E/W
🛬 Varış Noktası  : [JFK] John F. Kennedy Havalimanı (New York, ABD)
   Koordinat      : 40.6413° N/S, -73.7781° E/W
────────────────────────────────────────────────────────────────────────
📏 Kuş Uçuşu Mesafe : 8,026.63 km  |  4,334.04 NM (Deniz Mili)
🧭 Başlangıç Rotası : 308.9° ➔ KB (Kuzeybatı)
⚡ Ortalama Hız     : 850 km/s (459 knot / KTAS)
────────────────────────────────────────────────────────────────────────
⏱️  TAHMİNİ SÜRE HESAPLAMALARI:
   • Net Seyir Süresi (Havada) : 9 saat 27 dakika (567 dk)
   • Blok Süre (Kapıdan Kapıya): 9 saat 57 dakika (Taksi ve manevralar dahil)
────────────────────────────────────────────────────────────────────────
```

---

## 📦 Modüler Python API Kullanımı

Bu script yalnızca bir komut satırı aracı değil, aynı zamanda diğer projelerinizde içe aktarabileceğiniz modüler bir Python kütüphanesidir:

```python
from rota_hesaplayici import (
    haversine_mesafe,
    km_to_nautical_miles,
    baslangic_rotasi_hesapla,
    ucus_suresi_hesapla,
    rota_ozeti_olustur
)

# 1. İki koordinat arası direkt mesafe (İstanbul -> Londra)
mesafe_km = haversine_mesafe(41.2753, 28.7519, 51.4700, -0.4543)
mesafe_nm = km_to_nautical_miles(mesafe_km)
print(f"Mesafe: {mesafe_km:.2f} km ({mesafe_nm:.2f} NM)")

# 2. Başlangıç pusula açısı
aci, yon = baslangic_rotasi_hesapla(41.2753, 28.7519, 51.4700, -0.4543)
print(f"Başlangıç Baş Açısı (Heading): {aci}° ({yon})")

# 3. Kapsamlı rota özeti
ozet = rota_ozeti_olustur("İstanbul", 41.2753, 28.7519, "Londra", 51.4700, -0.4543)
print(f"Tahmini Uçuş Süresi: {ozet['sure']['hava_saat']} saat {ozet['sure']['hava_dakika']} dk")
```

---

## 📂 Proje Mimarisi

```
rota-hesaplayici/
├── rota_hesaplayici.py       # Ana uygulama, Haversine çekirdeği ve CLI arayüzü
├── test_rota_hesaplayici.py  # Matematiksel doğruluk ve mantıksal birim testleri
├── README.md                 # Detaylı proje dokümantasyonu
└── LICENSE                   # MIT Açık Kaynak Lisansı
```

---

## 🧪 Birim Testler (Unit Tests)

Matematiksel fonksiyonlar, köşe durumlar ve birim dönüşümleri Python'ın standart `unittest` kütüphanesi ile kapsamlı şekilde test edilmiştir:

```bash
python -m unittest test_rota_hesaplayici.py -v
```

Test Kapsamı:
- Sıfır mesafe kontrolü (aynı koordinat testi)
- Bilinen referans rotalar (IST - ESB ve IST - JFK tolerans testleri)
- Deniz Mili dönüşüm çarpanı hassasiyeti
- Rota açısı (0-360 derece) ve pusula kardinal yön çıktısı
- Uçuş süresi ve blok süre tampon mantığı
- Geçersiz veri / istisna yönetimi (negatif hız kontrolü)

---

## 📄 Lisans

Bu proje [MIT Lisansı](LICENSE) kapsamında açık kaynak olarak sunulmaktadır. Dilediğiniz gibi geliştirebilir, kişisel veya ticari projelerinizde kullanabilirsiniz.
