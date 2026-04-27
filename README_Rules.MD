# README_Rules

## Amaç

Bu doküman, Smart Offer içinde ürün önerisi üretilirken uygulanan **kural tabanlı tier sistemini** özetler.
Sayısal skorlama (base_weight, rule_boost, final_score, confidence) tamamen kaldırılmış; yerine her kuralın doğrudan T1 / T2 / T3 tier'ı döndürdüğü deterministik bir yapı getirilmiştir.

## Tier Sistemi

| Tier | Anlamı                          | Öncelik  |
|------|---------------------------------|----------|
| T1   | Zorunlu / Yüksek öncelikli öneri | En yüksek |
| T2   | Güçlü sinyal, önerilmesi gerekli | Orta      |
| T3   | Tamamlayıcı / Keşif amaçlı       | En düşük  |

- Sistem her müşteri için en fazla 3 öneri üretir (TOP_1, TOP_2, TOP_3).
- Aynı tier içindeki ürünler alfabetik sıraya göre dizilir.
- `TOP_1_SCORE` ve `TOP_1_CONFIDENCE` sütunları kaldırılmıştır; yerine `TOP_1_TIER`, `TOP_2_TIER`, `TOP_3_TIER` sütunları eklenmiştir.

---

## 1. Rating ve Risk Sınıflama Kuralları

1. Geçerli rating formatı yalnızca `A1–A14` ve `O1–O14` aralığıdır.
2. `A1–A4` ve `O1–O4` ratingleri: düşük risk (`Low`), kredi ürünleri önerilebilir.
3. `A5–A6` ve `O5–O6` ratingleri: orta risk (`Medium`), kredi ürünleri önerilmez, yeni ürün çalışması devam eder.
4. `A7–A14` ve `O7–O14` ratingleri: yüksek risk (`High`), `Manual Review` etiketi yalnızca bu band için verilir.
5. Eksik, bozuk veya placeholder rating değerleri: `Manual Review` etiketi almaz, risk `Unknown`.

---

## 2. Kredi Ürünü Blokaj Kuralları

1. `KANALDAN_KREDI` yalnızca `A1–A4` / `O1–O4` bandında önerilebilir.
2. `KK_HARCAMA` yalnızca `A1–A4` bandında önerilir.
3. `A5–A6` / `O5–O6` bandında kredi verilmez; öneri üretimi sürer.

---

## 3. İş Kuralları (R-01 — R-08)

### R-01 — Dijital Hazırlık Kuralı
**Koşul:** `DK_AKTIF = 1`
**Etki:**
- `KANALDAN_KREDI` → **T2** (kredi limiti ve limit boşluğu da sağlanmalıdır)
- `E_DEFTER` → **T2**

**Gerekçe:** Dijital köprüyü kullanan müşteri dijital ürünlere hazır demektir.

---

### R-02 — Yoğun İlişki Derinliği Kuralı
**Koşul:** `KRITER_SAYISI >= 5`
**Etki:** `PAKET` → **T1**

**Gerekçe:** 5+ ürünü olan müşterinin komisyon yükü yüksektir; paket kesin avantaj sağlar.

---

### R-03 — Maaş+SGK Çapraz Kural
**Koşul:** `MAAS = 1` ve `SGK = 0`
**Etki:** `SGK` → **T2**

**Gerekçe:** Maaş ödeyen işletme için SGK zorunlu ödeme kalemidir.

---

### R-04 — Transfer Yoğunluğu + POS Yokluğu
**Koşul:** `GELEN_PARA = 1` ve `GIDEN_PARA = 1` ve `POS = 0` ve `rating >= A5`
**Etki:**
- `POS` → **önerilmez** (bu profil için POS bloke edilir)
- `OFO` → **T1** (operasyonel derinleştirme ürünü olarak öne alınır)

**Koşul (A1–A4 için):** `GELEN_PARA = 1` ve `GIDEN_PARA = 1` ve `POS = 0` ve `rating <= A4`
**Etki:** `KK_HARCAMA` → **T1** (daha güvenli derinleştirme ürünü)

**Gerekçe:** Halihazırda güçlü ilişkisi olmayan müşteriye doğrudan POS önermek mantıklı değildir. İlişki derinleştikten sonra POS değerlendirilmelidir.

---

### R-05 — Sıfır Kriter + Orta Risk
**Koşul:** `KRITER_SAYISI = 0` ve `rating A5–A6`
**Etki:**
- `GELEN_PARA` → **T1**
- `GIDEN_PARA` → **T2**

**Gerekçe:** Kredi verilemeyen ama boşta bırakılmaması gereken müşteri için en güvenli başlangıç ürünleri.

---

### R-06 — Vadeli Mevduat Fırsatı
**Koşul:** `GELEN_PARA = 1` ve `KRITER_SAYISI >= 3` ve `VADELI = 0`
**Etki:** `VADELI` → **T2**

**Gerekçe:** Düzenli gelen para + ilişki derinliği = birikim kapasitesi.

---

### R-07 — Dış Ticaret Tamamlayıcı
**Koşul:** `KK_HARCAMA = 1` ve (`FB_CEK = 1` veya `DB_CEK = 1`) ve `DIS_TICARET_AKTIF = 0`
**Etki:** `DIS_TICARET_AKTIF` → **T3**

**Gerekçe:** Döviz hareketi ve kart kullanan müşteri için dış ticaret doğal genişleme ürünüdür.

---

### R-08 — Çek Yönlendirme Kuralı
**Koşul A:** `GIDEN_PARA = 1` ve `VADELI = 0`
**Etki:** `DB_CEK` → **T3** (ödeme ağırlıklı müşteri)

**Koşul B:** `GELEN_PARA = 1` ve `VADELI = 0`
**Etki:** `FB_CEK` → **T3** (tahsilat ağırlıklı müşteri)

**Gerekçe:** Vadeli mevduatı olmayan para akışlı müşterilere çek ürünü tamamlayıcı olarak sunulur.

---

## 4. Zorunlu Geçersiz Kılma Kuralları (Business Overrides)

### 4.1 A1–A4 + KRITER_SAYISI = 0 → Zorunlu KK_HARCAMA
1. Müşterinin ratingi `A1–A4` ise ve `KRITER_SAYISI = 0` ise
2. Sistem `KK_HARCAMA` ürününü **T1** olarak zorunlu önerir.
3. Ardından eksikse `GELEN_PARA` (T1), `GIDEN_PARA` (T1), `OFO` (T1) değerlendirilir.

### 4.2 R-05 Override — Sıfır Kriter + A5–A6
1. `KRITER_SAYISI = 0` ve `rating A5–A6` ise
2. `GELEN_PARA` → T1, `GIDEN_PARA` → T2 olarak enjekte edilir.

### 4.3 Yüksek Risk Bandı (A7+ / O7+)
1. `POS` önerilmez.
2. `MAAS` önerilmez.
3. `GELEN_PARA`, `GIDEN_PARA`, `OFO` → **T1** olarak önceliklendirilir (eksikse).

---

## 5. Ürün Bazlı Katı Kurallar

### POS
- `POS = 1` ise tekrar önerilmez.
- Rating `A7+ / O7+` ise önerilmez.
- R-04: `GELEN + GIDEN + rating A5+` kombinasyonunda önerilmez.

### MAAS
- `MAAS = 1` ise tekrar önerilmez.
- Rating `A7+ / O7+` ise önerilmez.

### KK_HARCAMA
- `KK_HARCAMA = 1` ise tekrar önerilmez.
- Rating `A4` veya `O4`'ten büyükse önerilmez.
- A1–A4 + KRITER_SAYISI = 0 senaryosunda zorunlu T1.

### KANALDAN_KREDI
- `KANALDAN_KREDI = 1` ise tekrar önerilmez.
- Rating `A4` / `O4`'ten büyükse önerilmez.
- `KREDI_LIMIT` boş veya `<= 0` ise önerilmez.
- `LIMIT_BOSLUGU` boş veya `<= 0` ise önerilmez.
- R-01: `DK_AKTIF = 1` → T2; aksi halde T3.

### OFO
- `OFO = 1` ise tekrar önerilmez.
- R-04: GELEN+GIDEN+POS yok+rating A5+ → T1.
- `KK_HARCAMA = 1` → T1.
- `GELEN + GIDEN = 1` → T2.

### PAKET
- `PAKET = 1` ise tekrar önerilmez.
- R-02: `KRITER_SAYISI >= 5` → T1.
- `GELEN + GIDEN = 1` veya `KRITER >= 4` → T2.

### SGK
- `SGK = 1` ise tekrar önerilmez.
- R-03: `MAAS = 1` → T2.
- `POS = 1` → T3.

### VADELI
- `VADELI = 1` ise tekrar önerilmez.
- R-06: `GELEN = 1` ve `KRITER >= 3` → T2.
- `GELEN + GIDEN = 1` → T2.
- `GELEN = 1` veya `GIDEN = 1` → T3.

### E_DEFTER
- `E_DEFTER = 1` ise tekrar önerilmez.
- R-01: `DK_AKTIF = 1` → T2.
- `KANALDAN_KREDI = 1` → T3.

### DB_CEK
- `DB_CEK = 1` ise tekrar önerilmez.
- R-08: `GIDEN = 1` ve `VADELI = 0` → T3.

### FB_CEK
- `FB_CEK = 1` ise tekrar önerilmez.
- R-08: `GELEN = 1` ve `VADELI = 0` → T3.

### DIS_TICARET_AKTIF
- `DIS_TICARET_AKTIF = 1` ise tekrar önerilmez.
- R-07: `KK = 1` ve (`FB_CEK = 1` veya `DB_CEK = 1`) → T3.
- Genel: `KK = 1` veya `GELEN = 1` → T3.

---

## 6. Veri Kalitesi KPI Kuralı

1. `Impacted Customers / Etkilenen Müşteri` metriği, warning ve error içeren benzersiz müşteri sayısını gösterir.
2. Aynı müşteride birden fazla warning/error olsa bile müşteri 1 kez sayılır.
3. `INFO` seviyesindeki bulgular bu KPI'ye dahil edilmez.

---

## 7. Export Klasörü

1. Tüm export dosyaları zaman damgalı, ASCII-güvenli dosya adlarıyla `outputs/` klasörüne kaydedilir.
2. Klasör seçme dialogu kaldırılmıştır; hedef klasör sabittir.

---

## 8. Kaldırılan Özellikler

| Özellik | Durum |
|---------|-------|
| `TOP_1_SCORE`, `TOP_2_SCORE`, `TOP_3_SCORE` | **Kaldırıldı** |
| `TOP_1_CONFIDENCE`, `TOP_2_CONFIDENCE`, `TOP_3_CONFIDENCE` | **Kaldırıldı** |
| `scoring_engine.DEFAULT_WEIGHTS` | **Kaldırıldı** |
| `scoring_engine.load_weights()` | Stub olarak bırakıldı (compat) |
| `ScoringWeightsPage` slider'ları | **Kaldırıldı** |
| Risk penalty / DQ penalty | **Kaldırıldı** |
| `scoring_weights.yaml` | **Kaldırıldı** |
