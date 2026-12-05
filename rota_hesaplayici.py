#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
=============================================================================
Havacılık Rota ve Tahmini Uçuş Süresi Hesaplayıcı
=============================================================================
Bu modül, iki coğrafi koordinat (enlem/boylam) veya kayıtlı havalimanları
arasındaki büyük daire (great-circle) mesafesini Haversine formülü kullanarak
hesaplar. Ayrıca havacılık standartlarında deniz mili (NM) dönüşümü,
başlangıç rota açısı (initial bearing / heading) ve tahmini uçuş süresi sunar.

Standart Kütüphane: Yalnızca Python yerleşik 'math' kütüphanesi kullanılır.
Herhangi bir harici kütüphane bağımlılığı (pip dependency) gerektirmez.
=============================================================================
"""

import math
from typing import Dict, Tuple, Optional
from dataclasses import dataclass

# =============================================================================
# SABİTLER (CONSTANTS)
# =============================================================================

# Dünya'nın ortalama yarıçapı (WGS84 küresel yaklaşımı)
DNYA_YARICAPI_KM: float = 6371.0

# 1 Deniz Mili'nin (Nautical Mile) Kilometre karşılığı (Uluslararası Havacılık Standardı)
KM_PER_NAUTICAL_MILE: float = 1.852

# Tipik ticari yolcu uçağı ortalama seyir hızı (Cruise Speed - km/s)
# Örneğin Boeing 737 / Airbus A320 ailesi için yaklaşık 800 - 850 km/s (Mach 0.78)
VARSAYILAN_SEYIR_HIZI_KMH: float = 850.0

# Uçuş süresi tamponu (Dakika cinsinden taksi, tırmanış, yaklaşma ve alçalma süresi)
# Havacılıkta "Block Time" (Kapıdan Kapıya süre) tahmini için eklenir.
INIS_KALKIS_TAMPONU_DK: float = 30.0


# =============================================================================
# VERİ MODELLERİ
# =============================================================================

@dataclass
class Havalimani:
    """Havalimanı bilgilerini tutan veri modeli."""
    iata: str
    ad: str
    sehir: str
    ulke: str
    enlem: float
    boylam: float

    def __str__(self) -> str:
        return f"[{self.iata}] {self.ad} ({self.sehir}, {self.ulke})"


# =============================================================================
# ÖRNEK HAVALİMANI VERİ TABANI
# =============================================================================

HAVALIMANLARI: Dict[str, Havalimani] = {
    # Türkiye - İç Hat & Uluslararası
    "IST": Havalimani("IST", "İstanbul Havalimanı", "İstanbul", "Türkiye", 41.2753, 28.7519),
    "SAW": Havalimani("SAW", "Sabiha Gökçen Havalimanı", "İstanbul", "Türkiye", 40.8986, 29.3092),
    "ESB": Havalimani("ESB", "Esenboğa Havalimanı", "Ankara", "Türkiye", 40.1281, 32.9951),
    "ADB": Havalimani("ADB", "Adnan Menderes Havalimanı", "İzmir", "Türkiye", 38.2924, 27.1570),
    "AYT": Havalimani("AYT", "Antalya Havalimanı", "Antalya", "Türkiye", 36.8987, 30.8005),
    "DLM": Havalimani("DLM", "Dalaman Havalimanı", "Muğla", "Türkiye", 36.7131, 28.7925),
    "BJV": Havalimani("BJV", "Milas-Bodrum Havalimanı", "Muğla", "Türkiye", 37.2506, 27.6643),
    "TZX": Havalimani("TZX", "Trabzon Havalimanı", "Trabzon", "Türkiye", 40.9951, 39.7897),
    "GZT": Havalimani("GZT", "Gaziantep Havalimanı", "Gaziantep", "Türkiye", 36.9472, 37.4786),
    "COV": Havalimani("COV", "Çukurova Uluslararası Havalimanı", "Mersin/Adana", "Türkiye", 36.8992, 35.0644),

    # Uluslararası Popüler Merkezler
    "LHR": Havalimani("LHR", "Heathrow Havalimanı", "Londra", "Birleşik Krallık", 51.4700, -0.4543),
    "CDG": Havalimani("CDG", "Charles de Gaulle Havalimanı", "Paris", "Fransa", 49.0097, 2.5479),
    "FRA": Havalimani("FRA", "Frankfurt Havalimanı", "Frankfurt", "Almanya", 50.0379, 8.5622),
    "AMS": Havalimani("AMS", "Schiphol Havalimanı", "Amsterdam", "Hollanda", 52.3105, 4.7683),
    "JFK": Havalimani("JFK", "John F. Kennedy Havalimanı", "New York", "ABD", 40.6413, -73.7781),
    "LAX": Havalimani("LAX", "Los Angeles Uluslararası Havalimanı", "Los Angeles", "ABD", 33.9416, -118.4085),
    "DXB": Havalimani("DXB", "Dubai Uluslararası Havalimanı", "Dubai", "BAE", 25.2532, 55.3657),
    "DOH": Havalimani("DOH", "Hamad Uluslararası Havalimanı", "Doha", "Katar", 25.2731, 51.6081),
    "HND": Havalimani("HND", "Haneda Havalimanı", "Tokyo", "Japonya", 35.5494, 139.7798),
    "SIN": Havalimani("SIN", "Changi Havalimanı", "Singapur", "Singapur", 1.3644, 103.9915),
}


# =============================================================================
# HAVERSINE VE HESAPLAMA ÇEKİRDEĞİ (CORE ALGORITHMS)
# =============================================================================

def haversine_mesafe(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
    yaricap: float = DNYA_YARICAPI_KM
) -> float:
    """
    İki coğrafi koordinat arasındaki küresel kuş uçuşu (Büyük Daire / Great Circle)
    mesafesini Haversine formülü ile hesaplar.

    Formül:
        a = sin²(Δφ / 2) + cos(φ1) * cos(φ2) * sin²(Δλ / 2)
        c = 2 * atan2(√a, √(1−a))
        d = R * c

    Burada:
        - φ (phi): Radyan cinsinden enlem
        - λ (lambda): Radyan cinsinden boylam
        - R: Dünya'nın yarıçapı (varsayılan: 6371.0 km)

    Parametreler:
        lat1 (float): 1. noktanın enlemi (-90 ile +90 derece arası)
        lon1 (float): 1. noktanın boylamı (-180 ile +180 derece arası)
        lat2 (float): 2. noktanın enlemi (-90 ile +90 derece arası)
        lon2 (float): 2. noktanın boylamı (-180 ile +180 derece arası)
        yaricap (float): Gezegen yarıçapı (varsayılan: 6371.0 km)

    Dönen Değer:
        float: İki nokta arasındaki mesafe (kilometre cinsinden).
    """
    # 1. Derece açılarını radyana çevir
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    # 2. Haversine formülünün karekök içi terimini hesapla
    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * (math.sin(delta_lambda / 2.0) ** 2))

    # Kayan nokta hassasiyet hatalarını (1.0'dan büyük çıkma ihtimalini) sınırla
    a = min(1.0, max(0.0, a))

    # 3. Açısal mesafeyi (radyan cinsinden c) hesapla
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))

    # 4. Yarıçap ile çarparak nihai mesafeyi bul
    return yaricap * c


def km_to_nautical_miles(km: float) -> float:
    """Kilometreyi havacılık standart birimi olan Deniz Mili'ne (NM) dönüştürür."""
    return km / KM_PER_NAUTICAL_MILE


def baslangic_rotasi_hesapla(lat1: float, lon1: float, lat2: float, lon2: float) -> Tuple[float, str]:
    """
    Başlangıç noktasından varış noktasına doğru büyük daire rotasındaki
    başlangıç yön açısını (Initial Bearing / Heading) hesaplar.

    Formül:
        θ = atan2(sin(Δλ) * cos(φ2), cos(φ1) * sin(φ2) − sin(φ1) * cos(φ2) * cos(Δλ))

    Dönen Değer:
        Tuple[float, str]: Rota açısı (0°-360° arası) ve pusula yönü kodu (örn: "KKB", "GD").
    """
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_lambda = math.radians(lon2 - lon1)

    y = math.sin(delta_lambda) * math.cos(phi2)
    x = (math.cos(phi1) * math.sin(phi2) -
         math.sin(phi1) * math.cos(phi2) * math.cos(delta_lambda))

    aci_radyan = math.atan2(y, x)
    aci_derece = (math.degrees(aci_radyan) + 360.0) % 360.0

    # Pusula kardinal/interkardinal yön karşılıkları (16 yön)
    pusula_yonleri = [
        "K (Kuzey)", "KKD (Kuzey-Kuzeydoğu)", "KD (Kuzeydoğu)", "DKD (Doğu-Kuzeydoğu)",
        "D (Doğu)", "DGD (Doğu-Güneydoğu)", "GD (Güneydoğu)", "GGD (Güney-Güneydoğu)",
        "G (Güney)", "GGB (Güney-Güneybatı)", "GB (Güneybatı)", "BGB (Batı-Güneybatı)",
        "B (Batı)", "BKB (Batı-Kuzeybatı)", "KB (Kuzeybatı)", "KKB (Kuzey-Kuzeybatı)"
    ]
    indeks = int((aci_derece + 11.25) / 22.5) % 16

    return round(aci_derece, 1), pusula_yonleri[indeks]


def ucus_suresi_hesapla(
    mesafe_km: float,
    seyir_hizi_kmh: float = VARSAYILAN_SEYIR_HIZI_KMH,
    inis_kalkis_tamponu_dk: float = INIS_KALKIS_TAMPONU_DK
) -> Dict[str, any]:
    """
    Mesafe ve seyir hızına göre tahmini uçuş süresini hesaplar.

    Havacılıkta iki süre kavramı vardır:
    1. Seyir Uçuş Süresi (Airborne Time): Yalnızca havadaki net uçuş süresi (Mesafe / Hız).
    2. Blok Süre (Block-to-Block Time): Kapı kapanışından kapı açılışına kadar olan,
       taksi, kalkış tırmanışı ve iniş yaklaşmasını içeren gerçekçi yolcu uçuş süresi.

    Parametreler:
        mesafe_km (float): Mesafe (km)
        seyir_hizi_kmh (float): Uçağın ortalama yer/seyir hızı (km/s)
        inis_kalkis_tamponu_dk (float): Taksi ve manevra tamponu (dakika)

    Dönen Değer:
        Dict: Saat ve dakika formatında ayrıştırılmış süre sözlüğü.
    """
    if seyir_hizi_kmh <= 0:
        raise ValueError("Seyir hızı sıfır veya negatif olamaz.")

    # Net havada kalış süresi (saat)
    hava_suresi_saat = mesafe_km / seyir_hizi_kmh
    hava_toplam_dakika = round(hava_suresi_saat * 60)

    hava_saat = hava_toplam_dakika // 60
    hava_dakika = hava_toplam_dakika % 60

    # Blok süre (taksi + kalkış + iniş tamponu dahil)
    blok_toplam_dakika = hava_toplam_dakika + int(inis_kalkis_tamponu_dk)
    blok_saat = blok_toplam_dakika // 60
    blok_dakika = blok_toplam_dakika % 60

    return {
        "hava_suresi_toplam_dk": hava_toplam_dakika,
        "hava_saat": hava_saat,
        "hava_dakika": hava_dakika,
        "blok_suresi_toplam_dk": blok_toplam_dakika,
        "blok_saat": blok_saat,
        "blok_dakika": blok_dakika,
        "seyir_hizi_kmh": seyir_hizi_kmh,
        "seyir_hizi_knot": round(seyir_hizi_kmh / KM_PER_NAUTICAL_MILE, 1)
    }


def rota_ozeti_olustur(
    kalkis_ad: str,
    kalkis_lat: float,
    kalkis_lon: float,
    varis_ad: str,
    varis_lat: float,
    varis_lon: float,
    seyir_hizi_kmh: float = VARSAYILAN_SEYIR_HIZI_KMH
) -> Dict[str, any]:
    """
    İki nokta arasındaki tüm havacılık metriklerini (mesafe, NM, rota açısı, süre)
    kapsamlı bir özet raporu olarak döndürür.
    """
    mesafe_km = haversine_mesafe(kalkis_lat, kalkis_lon, varis_lat, varis_lon)
    mesafe_nm = km_to_nautical_miles(mesafe_km)
    bearing_derece, bearing_yon = baslangic_rotasi_hesapla(kalkis_lat, kalkis_lon, varis_lat, varis_lon)
    sure_bilgisi = ucus_suresi_hesapla(mesafe_km, seyir_hizi_kmh)

    return {
        "kalkis": {
            "ad": kalkis_ad,
            "enlem": kalkis_lat,
            "boylam": kalkis_lon
        },
        "varis": {
            "ad": varis_ad,
            "enlem": varis_lat,
            "boylam": varis_lon
        },
        "mesafe_km": round(mesafe_km, 2),
        "mesafe_nm": round(mesafe_nm, 2),
        "baslangic_rotasi_deg": bearing_derece,
        "baslangic_yonu": bearing_yon,
        "sure": sure_bilgisi
    }


# =============================================================================
# KONSOL VE KULLANICI ARAYÜZÜ (CLI)
# =============================================================================

def afis_yazdir() -> None:
    """Uygulama başlığını ve estetik havacılık afişini ekrana basar."""
    print("=" * 72)
    print("✈️   HAVACILIK ROTA VE TAHMİNİ UÇUŞ SÜRESİ HESAPLAYICI")
    print("     Haversine Formülü ile Küresel Büyük Daire Navigasyonu")
    print("=" * 72)


def rapor_yazdir(ozet: Dict[str, any]) -> None:
    """Hesaplanan rota analizini düzenli ve okunabilir bir kartvizit formatında ekrana yazar."""
    print("\n" + "─" * 72)
    print("📊 UÇUŞ ROTASI VE NAVİGASYON RAPORU")
    print("─" * 72)
    print(f"🛫 Kalkış Noktası : {ozet['kalkis']['ad']}")
    print(f"   Koordinat      : {ozet['kalkis']['enlem']:.4f}° N/S, {ozet['kalkis']['boylam']:.4f}° E/W")
    print(f"🛬 Varış Noktası  : {ozet['varis']['ad']}")
    print(f"   Koordinat      : {ozet['varis']['enlem']:.4f}° N/S, {ozet['varis']['boylam']:.4f}° E/W")
    print("─" * 72)
    print(f"📏 Kuş Uçuşu Mesafe : {ozet['mesafe_km']:,.2f} km  |  {ozet['mesafe_nm']:,.2f} NM (Deniz Mili)")
    print(f"🧭 Başlangıç Rotası : {ozet['baslangic_rotasi_deg']}° ➔ {ozet['baslangic_yonu']}")
    print(f"⚡ Ortalama Hız     : {ozet['sure']['seyir_hizi_kmh']:.0f} km/s ({ozet['sure']['seyir_hizi_knot']:.0f} knot / KTAS)")
    print("─" * 72)
    print("⏱️  TAHMİNİ SÜRE HESAPLAMALARI:")
    print(f"   • Net Seyir Süresi (Havada) : {ozet['sure']['hava_saat']} saat {ozet['sure']['hava_dakika']} dakika ({ozet['sure']['hava_suresi_toplam_dk']} dk)")
    print(f"   • Blok Süre (Kapıdan Kapıya): {ozet['sure']['blok_saat']} saat {ozet['sure']['blok_dakika']} dakika (Taksi ve manevralar dahil)")
    print("─" * 72 + "\n")


def havalimanlarini_listele() -> None:
    """Sistemde kayıtlı havalimanlarını liste şeklinde görüntüler."""
    print("\n" + "=" * 72)
    print("📋 KAYITLI HAVALİMANLARI KATALOĞU")
    print("=" * 72)
    print(f"{'KOD':<6} {'ŞEHİR / ÜLKE':<24} {'HAVALİMANI ADI':<30} {'KOORDİNAT':<12}")
    print("-" * 72)
    for kod, h in HAVALIMANLARI.items():
        lokasyon = f"{h.sehir}, {h.ulke}"
        koord = f"{h.enlem:.2f}, {h.boylam:.2f}"
        print(f"{kod:<6} {lokasyon:<24} {h.ad[:28]:<30} {koord:<12}")
    print("=" * 72)


def havalimani_al(mesaj: str) -> Optional[Havalimani]:
    """Kullanıcıdan geçerli bir IATA kodu alır veya arama yapmasını sağlar."""
    while True:
        girdi = input(mesaj).strip().upper()
        if not girdi:
            return None
        if girdi in HAVALIMANLARI:
            return HAVALIMANLARI[girdi]

        # Kod bulunamadıysa şehir veya isim araması dene
        eslesenler = [
            h for h in HAVALIMANLARI.values()
            if girdi in h.iata or girdi in h.sehir.upper() or girdi in h.ad.upper()
        ]
        if len(eslesenler) == 1:
            print(f"💡 Eşleşen Havalimanı Bulundu: {eslesenler[0]}")
            return eslesenler[0]
        elif len(eslesenler) > 1:
            print("⚠️ Birden fazla eşleşme bulundu, lütfen IATA kodunu girin:")
            for e in eslesenler:
                print(f"   - [{e.iata}] {e.ad} ({e.sehir})")
        else:
            print(f"❌ '{girdi}' koduna veya adına sahip havalimanı bulunamadı. Tekrar deneyin (Listeyi görmek için 'L' yazabilirsiniz).")
            if girdi == "L":
                havalimanlarini_listele()


def koordinat_al(nokta_adi: str) -> Tuple[float, float]:
    """Kullanıcıdan güvenli bir şekilde geçerli enlem ve boylam değerlerini alır."""
    print(f"\n📍 {nokta_adi} Koordinatlarını Giriniz:")
    while True:
        try:
            enlem = float(input("   Enlem (Latitude)  [-90.0 ile 90.0]: ").strip())
            if not (-90.0 <= enlem <= 90.0):
                print("   ❌ Enlem -90 ile +90 derece arasında olmalıdır.")
                continue
            break
        except ValueError:
            print("   ❌ Geçersiz sayısal değer! Örnek: 41.2753")

    while True:
        try:
            boylam = float(input("   Boylam (Longitude) [-180.0 ile 180.0]: ").strip())
            if not (-180.0 <= boylam <= 180.0):
                print("   ❌ Boylam -180 ile +180 derece arasında olmalıdır.")
                continue
            break
        except ValueError:
            print("   ❌ Geçersiz sayısal değer! Örnek: 28.7519")

    return enlem, boylam


def menu_dongusu() -> None:
    """Ana menü etkileşim döngüsü."""
    afis_yazdir()

    while True:
        print("\n🔹 İŞLEM SEÇİNİZ:")
        print("  [1] Örnek Havalimanları Arası Rota Hesapla (IATA / Şehir)")
        print("  [2] Özel Koordinatlar (Enlem / Boylam) Arası Rota Hesapla")
        print("  [3] Kayıtlı Havalimanları Listesini Görüntüle")
        print("  [4] Çıkış")

        secim = input("\n👉 Seçiminiz (1-4): ").strip()

        if secim == "1":
            print("\n🛫 Kalkış Havalimanını Belirleyin (Örn: IST, ESB, JFK, LHR):")
            kalkis = havalimani_al("Kalkış IATA Kodu veya Şehir: ")
            if not kalkis:
                continue

            print("\n🛬 Varış Havalimanını Belirleyin:")
            varis = havalimani_al("Varış IATA Kodu veya Şehir: ")
            if not varis:
                continue

            if kalkis.iata == varis.iata:
                print("⚠️ Kalkış ve varış noktaları aynı olamaz!")
                continue

            ozet = rota_ozeti_olustur(
                kalkis_ad=str(kalkis),
                kalkis_lat=kalkis.enlem,
                kalkis_lon=kalkis.boylam,
                varis_ad=str(varis),
                varis_lat=varis.enlem,
                varis_lon=varis.boylam
            )
            rapor_yazdir(ozet)

        elif secim == "2":
            kalkis_ad = input("\n🛫 Kalkış Noktası Adı / Başlığı (Örn: Ankara Kızılay): ").strip() or "Kalkış Noktası"
            kalkis_lat, kalkis_lon = koordinat_al(kalkis_ad)

            varis_ad = input("\n🛬 Varış Noktası Adı / Başlığı (Örn: İzmir Alsancak): ").strip() or "Varış Noktası"
            varis_lat, varis_lon = koordinat_al(varis_ad)

            ozet = rota_ozeti_olustur(
                kalkis_ad=kalkis_ad,
                kalkis_lat=kalkis_lat,
                kalkis_lon=kalkis_lon,
                varis_ad=varis_ad,
                varis_lat=varis_lat,
                varis_lon=varis_lon
            )
            rapor_yazdir(ozet)

        elif secim == "3":
            havalimanlarini_listele()

        elif secim == "4":
            print("\n✈️  Uçuş hesaplayıcı kapatılıyor. Emniyetli uçuşlar dileriz!\n")
            break
        else:
            print("❌ Geçersiz seçim! Lütfen 1, 2, 3 veya 4 değerini giriniz.")


if __name__ == "__main__":
    menu_dongusu()
