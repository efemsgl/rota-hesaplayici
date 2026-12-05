#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Unit testleri: rota_hesaplayici modülü matematiksel ve mantıksal doğrulama.
"""

import unittest
from rota_hesaplayici import (
    haversine_mesafe,
    km_to_nautical_miles,
    baslangic_rotasi_hesapla,
    ucus_suresi_hesapla,
    rota_ozeti_olustur,
    HAVALIMANLARI,
    DNYA_YARICAPI_KM,
    KM_PER_NAUTICAL_MILE
)


class TestRotaHesaplayici(unittest.TestCase):

    def test_ayni_nokta_mesafesi_sifir_olmali(self):
        """Aynı iki koordinat arasındaki mesafe tam 0 km olmalıdır."""
        mesafe = haversine_mesafe(41.0, 29.0, 41.0, 29.0)
        self.assertAlmostEqual(mesafe, 0.0, places=4)

    def test_ist_esb_mesafe(self):
        """İstanbul - Ankara arası kuş uçuşu mesafe yaklaşık 350-380 km aralığında olmalıdır."""
        ist = HAVALIMANLARI["IST"]
        esb = HAVALIMANLARI["ESB"]
        mesafe = haversine_mesafe(ist.enlem, ist.boylam, esb.enlem, esb.boylam)
        self.assertTrue(340.0 < mesafe < 390.0, f"Hesaplanan mesafe: {mesafe}")

    def test_ist_jfk_mesafe(self):
        """İstanbul - New York JFK arası kuş uçuşu mesafe yaklaşık 8000 - 8200 km aralığında olmalıdır."""
        ist = HAVALIMANLARI["IST"]
        jfk = HAVALIMANLARI["JFK"]
        mesafe = haversine_mesafe(ist.enlem, ist.boylam, jfk.enlem, jfk.boylam)
        self.assertTrue(7900.0 < mesafe < 8300.0, f"Hesaplanan mesafe: {mesafe}")

    def test_deniz_mili_donusumu(self):
        """1 Deniz Mili = 1.852 km olmalıdır."""
        self.assertAlmostEqual(km_to_nautical_miles(1.852), 1.0, places=5)
        self.assertAlmostEqual(km_to_nautical_miles(185.2), 100.0, places=5)

    def test_baslangic_rotasi(self):
        """Başlangıç rotası açısı 0 ile 360 derece arasında ve geçerli bir pusula yönü dönmelidir."""
        ist = HAVALIMANLARI["IST"]
        esb = HAVALIMANLARI["ESB"]
        aci, yon = baslangic_rotasi_hesapla(ist.enlem, ist.boylam, esb.enlem, esb.boylam)
        self.assertTrue(0.0 <= aci <= 360.0)
        self.assertIsInstance(yon, str)
        # İstanbul'dan Ankara'ya yön Güneydoğu / Doğu yönünde olmalıdır (~100-120 derece)
        self.assertTrue(90.0 <= aci <= 130.0, f"Beklenmeyen açı: {aci}")

    def test_ucus_suresi_hesapla(self):
        """850 km mesafeyi 850 km/s hızla giden uçak tam 1 saatte (60 dk) uçmalıdır."""
        sure = ucus_suresi_hesapla(850.0, seyir_hizi_kmh=850.0, inis_kalkis_tamponu_dk=30.0)
        self.assertEqual(sure["hava_saat"], 1)
        self.assertEqual(sure["hava_dakika"], 0)
        self.assertEqual(sure["hava_suresi_toplam_dk"], 60)
        # 30 dk tampon ile blok süre 1 saat 30 dk olmalı
        self.assertEqual(sure["blok_saat"], 1)
        self.assertEqual(sure["blok_dakika"], 30)

    def test_gecersiz_hiz_istisnasi(self):
        """Sıfır veya negatif hız değerinde ValueError fırlatılmalıdır."""
        with self.assertRaises(ValueError):
            ucus_suresi_hesapla(500.0, seyir_hizi_kmh=0)

    def test_rota_ozeti_yapisi(self):
        """Rota özeti sözlüğü beklenen tüm alanları içermelidir."""
        ist = HAVALIMANLARI["IST"]
        adb = HAVALIMANLARI["ADB"]
        ozet = rota_ozeti_olustur(ist.ad, ist.enlem, ist.boylam, adb.ad, adb.enlem, adb.boylam)
        self.assertIn("kalkis", ozet)
        self.assertIn("varis", ozet)
        self.assertIn("mesafe_km", ozet)
        self.assertIn("mesafe_nm", ozet)
        self.assertIn("baslangic_rotasi_deg", ozet)
        self.assertIn("baslangic_yonu", ozet)
        self.assertIn("sure", ozet)


if __name__ == "__main__":
    unittest.main()
