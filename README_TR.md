# Smart Offer

Smart Offer, ticari bankacılık ekipleri için geliştirilmiş masaüstü bir karar destek ve öneri platformudur. Uygulamanın temel amacı, müşteri portföy verisini yapısal biçimde analiz ederek her müşteri için en uygun sonraki ürünü, yani **next best product** kararını daha sistematik, daha açıklanabilir ve daha uygulanabilir hale getirmektir.

Bu doküman, aracın **mevcut son durumunu** esas alır. Özellikle arka planda çalışan:

- veri yükleme ve kolon eşleme mantığını,
- veri kalitesi kontrollerini,
- feature engineering hesaplamalarını,
- rating ve risk guardrail yapısını,
- tier tabanlı öneri motorunu,
- açıklanabilirlik katmanını,
- dışa aktarma davranışını

en ayrıntılı biçimde açıklar.

## 1. Ürünün Temel İş Amacı

Smart Offer'in merkezindeki iş hedefi, bankanın müşteriye sunacağı bir sonraki en uygun ürünü belirlemesini desteklemektir.

Bu hedef doğrultusunda sistem:

- müşterinin mevcut ürün sahipliğini,
- müşterinin işlem davranışlarını,
- segment bilgisini,
- rating verisini,
- kredi limiti ve kredi riskini,
- veri kalitesi durumunu,
- ürün bazlı iş kurallarını

birlikte değerlendirir.

Sonuç olarak sistem her müşteri için aşağıdaki sıralı öneri yapısını üretir:

- `TOP_1_PRODUCT` / `TOP_1_TIER`
- `TOP_2_PRODUCT` / `TOP_2_TIER`
- `TOP_3_PRODUCT` / `TOP_3_TIER`

## 2. Uygulamanın Güncel Kapsamı

Uygulamanın mevcut sürümünde aşağıdaki ekranlar bulunmaktadır:

- Yönetici Gösterge Paneli
- Veri Yükleme
- Veri Kalitesi
- Toplu Öneriler
- Müşteri Danışmanı
- Fırsat Havuzu
- Dışa Aktarma Merkezi
- Manuel Müşteri Girişi
- Yardım

Ek olarak uygulamada:

- İngilizce / Türkçe dil seçimi vardır,
- varsayılan dil İngilizce'dir,
- Türkçe seçildiğinde görünür arayüz etiketleri Türkçeye döner,
- sayfalar lazy loading mantığıyla açılarak gereksiz yük azaltılır,
- pencere kapatıldığında uygulama süreci sonlandırılacak şekilde kapanış akışı tanımlanmıştır.

## 3. Uçtan Uca İş Akışı

Sistem, dosya yüklendikten sonra aşağıdaki işlem zincirini çalıştırır:

1. Kaynak dosya okunur.
2. Gelen kolonlar iç şemaya eşlenir.
3. Veri kalitesi kontrolleri çalıştırılır.
4. Türetilmiş alanlar hesaplanır (feature engineering).
5. Kural tabanlı tier sistemiyle ürün önerileri üretilir.
6. Her müşteri için TOP_1, TOP_2 ve TOP_3 önerileri belirlenir.
7. Sonuçlar tüm ekranlara ve dışa aktarma katmanına yansıtılır.

Bu akışın kod seviyesindeki merkez fonksiyonu `run_pipeline(...)` mantığıdır. Fonksiyonun çıktısında temel olarak şunlar yer alır:

- skorlanmış nihai veri çerçevesi (`df`),
- validation issue listesi (`issues`),
- yükleme ve mapping uyarıları,
- işlenen satır sayısı,
- hata varsa hata mesajı.

## 4. Veri Girişi ve Kolon Eşleme Mantığı

Sistem farklı başlık varyasyonlarıyla gelen kolonları normalize ederek kendi iç yapısına dönüştürür. Bu işlem özellikle Türkçe karakter, boşluk, büyük-küçük harf ve aksan farklılıklarını tolere eder.

### 4.1. İç şemadaki temel alanlar

Sistemin kullandığı ana alanlar şunlardır:

- `CUSTOMER_ID`
- `KAZANIM_TURU`
- `RATING`
- `KITLE`
- `NA_ADET`
- `KREDI_LIMIT`
- `KREDI_RISK`
- `KRITER_SAYISI`

Ürün sahipliğini gösteren ikili sütunlar:

- `DB_CEK`
- `FB_CEK`
- `POS`
- `DK_AKTIF`
- `DIS_TICARET_AKTIF`
- `GELEN_PARA`
- `GIDEN_PARA`
- `KANALDAN_KREDI`
- `KK_HARCAMA`
- `MAAS`
- `OFO`
- `SGK`
- `VADELI`
- `PAKET`
- `E_DEFTER`

### 4.2. Zorunlu kolonlar

Mevcut sistemde aşağıdaki kolonlar zorunlu kabul edilir:

- `CUSTOMER_ID` (eşlenemezse pipeline durur)
- `RATING`
- `KITLE`
- `KRITER_SAYISI`
- `KREDI_LIMIT`
- `KREDI_RISK`
- tüm ürün kolonları

### 4.3. Kolon eşleme örnekleri

Örneğin aşağıdaki varyasyonlar aynı iç kolona eşlenebilir:

- `SIRA`, `NO`, `ID` → `CUSTOMER_ID`
- `REYTING` → `RATING`
- `KİTLE`, `SEGMENT` → `KITLE`
- `KREDİ LİMİT`, `KREDI LIMIT` → `KREDI_LIMIT`
- `KRİTER SAYISI`, `KRITER SAYISI`, `KRITERSAYISI` → `KRITER_SAYISI`
- `DB ÇEK`, `DB CEK` → `DB_CEK`
- `E-DEFTER`, `E DEFTER` → `E_DEFTER`

Normalize etme mantığında:

- metin trim edilir,
- büyük harfe çevrilir,
- Unicode decomposition uygulanır,
- aksan ve birleşik işaretler kaldırılır.

## 5. Veri Kalitesi Kontrolleri

Validation katmanı, veri seti hakkında yapısal kalite değerlendirmesi üretir. Çıktılar üç önem seviyesinde sınıflanır:

- `ERROR`
- `WARNING`
- `INFO`

Her validation bulgusu şu yapıda tutulur:

- `severity`
- `category`
- `message`
- `affected_rows`
- `count`

### 5.1. Customer ID kontrolleri

- `CUSTOMER_ID` kolonu yoksa → `ERROR`
- `CUSTOMER_ID` boşsa → `ERROR`
- `CUSTOMER_ID` tekrar ediyorsa → `ERROR`

### 5.2. Rating kontrolleri

- Rating kolonu yoksa → `ERROR`
- Rating boşsa → `WARNING`
- Placeholder değer (`22`, `27`, `0`, `99`) ise → `WARNING`
- Tanınmayan format ise → `WARNING`
- Otomatik politika aralığı (`A1–A10`, `O1–O10`) dışında ise → `WARNING`

### 5.3. Ürün kolonları kontrolleri

Her ürün kolonu için:

- Kolon eksik mi?
- 0/1 dışında değer içeriyor mu?

### 5.4. Kredi alanları kontrolleri

- `KREDI_LIMIT` eksik mi → `WARNING`
- `KREDI_RISK` eksik mi → `WARNING`
- Her ikisi birden boş mu → `WARNING`
- `KREDI_RISK > KREDI_LIMIT` → `ERROR`

### 5.5. Kriter sayısı kontrolü

Sistemin hesapladığı ürün toplamı ile `KRITER_SAYISI` uyuşmuyorsa `INFO` seviyesinde not oluşturulur (hata değildir; araçta modellenmeyen başka ürünler olabilir).

### 5.6. Segment kontrolü

`KITLE` kolonu yoksa veya boşsa → `WARNING`

### 5.7. Sıfır aktif ürün kontrolü

Herhangi bir ürün kolonu tüm veri setinde sıfırsa → `INFO`

## 6. Rating Ayrıştırma ve Risk Guardrail Yapısı

### 6.1. Geçerli format

- Harf + sayı formatı: `A1`, `A4`, `O3`, `O10`
- Geçerli harfler: `A`, `O`
- Desteklenen sayı aralığı: `1–14`
- Otomatik politika aralığı: `A1–A10`, `O1–O10` (A11+ manuel inceleme)

### 6.2. Rating Kuralları Tablosu

| Rating Bandı | RISK_LEVEL | Kredi Ürünleri | Açıklama |
|---|---|---|---|
| A1–A4 / O1–O4 | Low | Önerilebilir | `CREDIT_CUTOFF = 4`; kredi tam uygun |
| A5–A6 / O5–O6 | Medium | Engellendi | `NEW_PRODUCT_MAX = 6`; kredi kısıtlı, diğer ürünler devam |
| A7–A10 / O7–O10 | High | Engellendi | `HIGH_RISK_THRESHOLD = 7`; POS ve MAAS da engellenir |
| A11–A14 / O11–O14 | Unknown | Engellendi | Otomatik politika aralığı dışı; manuel inceleme |
| Eksik / placeholder / format hatası | Unknown | Engellendi | `is_valid = False` |

### 6.3. Şüpheli / placeholder değerler

`27`, `22`, `0`, `99`, boş string ve yalnızca rakamlardan oluşan değerler placeholder kabul edilir:

- `is_valid = False`
- `warning_code = "placeholder"`

### 6.4. RISK_LEVEL hesabı (feature_engineering.py)

| Koşul | RISK_LEVEL |
|---|---|
| `is_valid = False` | `Unknown` |
| `is_risk_alert = True` (A7+/O7+) | `High` |
| `is_credit_eligible = False` (A5–A6) | `Medium` |
| `is_credit_eligible = True` (A1–A4) | `Low` |

## 7. Feature Engineering Katmanı

`feature_engineering.py` tarafından üretilen türetilmiş alanlar:

### Feature Engineering Kuralları Tablosu

| Alan | Formül / Mantık | Notlar |
|---|---|---|
| `LIMIT_BOSLUGU` | `KREDI_LIMIT - KREDI_RISK` | Her ikisi de doluysa hesaplanır; aksi halde `None` |
| `PRODUCT_COUNT_CALCULATED` | Ürün kolonlarının sayısal toplamı (0/1) | Tüm `PRODUCT_COLUMNS` listesi kullanılır |
| `CRITERIA_COUNT_MATCH` | `PRODUCT_COUNT_CALCULATED == KRITER_SAYISI` | Boolean; uyumsuzluk `INFO` uyarısı üretir |
| `HAS_CASH_FLOW_ACTIVITY` | `GELEN_PARA`, `GIDEN_PARA`, `MAAS`, `POS`'tan en az biri >= 1 | Boolean |
| `HAS_DIGITAL_ACTIVITY` | `DK_AKTIF`, `KANALDAN_KREDI`, `E_DEFTER`, `OFO`'dan en az biri >= 1 | Boolean |
| `HAS_CREDIT_ACTIVITY` | `KK_HARCAMA`, `KANALDAN_KREDI`'dan en az biri >= 1 | Boolean |
| `RELATIONSHIP_DEPTH_LEVEL` | KRITER_SAYISI: ≥6→Deep, ≥4→Moderate, ≥2→Shallow, <2→Minimal, null→Unknown | String |
| `RISK_LEVEL` | Rating bandına göre (bkz. 6.4) | Low / Medium / High / Unknown |
| `DATA_QUALITY_LEVEL` | Rating/kredi alanı eksikliğine göre (bkz. 7.1) | Good / Fair / Poor |

### 7.1. DATA_QUALITY_LEVEL Hesabı

Her müşteri için sayaç:

- Rating boşsa → `+2`
- Rating manuel inceleme gerektiriyorsa (`is_manual_review_required`) → `+2`
- Rating geçersiz ama manuel inceleme değilse → `+1`
- `KREDI_LIMIT` boşsa → `+1`
- `KREDI_RISK` boşsa → `+1`

Sonuç eşikleri:

- `0` → `Good`
- `1` → `Fair`
- `>= 2` → `Poor`

## 8. Tier Tabanlı Öneri Motoru

Sayısal skorlama (base_weight, rule_boost, final_score, confidence) tamamen kaldırılmış; yerine her kuralın doğrudan T1 / T2 / T3 tier'ı döndürdüğü deterministik bir yapı getirilmiştir.

### 8.1. Tier Sistemi

| Tier | Anlamı | Öncelik |
|---|---|---|
| T1 | Zorunlu / Yüksek öncelikli öneri | En yüksek |
| T2 | Güçlü sinyal, önerilmesi gerekli | Orta |
| T3 | Tamamlayıcı / Keşif amaçlı | En düşük |

- Sistem her müşteri için en fazla 3 öneri üretir (TOP_1, TOP_2, TOP_3).
- Aynı tier içindeki ürünler alfabetik sıraya göre dizilir.
- Zaten aktif olan ürünler asla önerilmez.
- Uygun öneri üretilemeyen müşteriler "— Manuel İnceleme —" olarak gösterilir; sessizce düşürülmezler.

### 8.2. Kural Fonksiyonları (R-01 — R-08)

Her ürün için `rule_engine.py` içinde ayrı bir kural fonksiyonu tanımlıdır. Fonksiyon `(tier, reasons)` döndürür.

| Kural | Koşul | Etki |
|---|---|---|
| R-01 Dijital Hazırlık | `DK_AKTIF = 1` | `KANALDAN_KREDI` → T2, `E_DEFTER` → T2 |
| R-02 Yoğun İlişki | `KRITER_SAYISI >= 5` | `PAKET` → T1 |
| R-03 Maaş+SGK | `MAAS = 1` ve `SGK = 0` | `SGK` → T2 |
| R-04 Transfer+POS Yokluğu | `GELEN + GIDEN = 1`, `POS = 0`, `A5+` | `POS` engellenir, `OFO` → T1 |
| R-04 (A1–A4) | `GELEN + GIDEN = 1`, `POS = 0`, `A1–A4` | `KK_HARCAMA` → T1 |
| R-05 Sıfır Kriter + A5–A6 | `KRITER_SAYISI = 0` ve `A5–A6` | `GELEN_PARA` → T1, `GIDEN_PARA` → T2 |
| R-06 Vadeli Fırsatı | `GELEN = 1`, `KRITER >= 3`, `VADELI = 0` | `VADELI` → T2 |
| R-07 Dış Ticaret | `KK = 1`, (`FB_CEK = 1` veya `DB_CEK = 1`), `DIS_TICARET = 0` | `DIS_TICARET_AKTIF` → T3 |
| R-08 Çek Yönlendirme | `GIDEN = 1`, `VADELI = 0` | `DB_CEK` → T3 |
| R-08 | `GELEN = 1`, `VADELI = 0` | `FB_CEK` → T3 |

### 8.3. Zorunlu Geçersiz Kılma Kuralları (Business Overrides)

`scoring_engine.py` içinde kural fonksiyonlarından sonra çalışır:

1. **A1–A4 + KRITER_SAYISI = 0**: `KK_HARCAMA` zorunlu T1; ardından eksikse `GELEN_PARA` (T1), `GIDEN_PARA` (T1), `OFO` (T1).
2. **R-05 Override**: `KRITER_SAYISI = 0` ve `A5–A6` → `GELEN_PARA` T1, `GIDEN_PARA` T2 enjekte edilir.
3. **Yüksek Risk (A7+/O7+)**: `POS` ve `MAAS` öneri listesinden kaldırılır; `GELEN_PARA`, `GIDEN_PARA`, `OFO` → T1 olarak önceliklendirilir.

## 9. Öneri Evreni

Aktif skorlanan ürünler:

| Ürün | Öneri Evreninde | Notlar |
|---|---|---|
| POS | Evet | A7+/O7+ ve R-04 koşulunda engellenir |
| MAAS | Evet | A7+/O7+ koşulunda engellenir |
| KK_HARCAMA | Evet | Yalnızca A1–A4 bandında |
| KANALDAN_KREDI | Evet | Yalnızca A1–A4; LIMIT_BOSLUGU > 0 gerekli |
| OFO | Evet | — |
| PAKET | Evet | — |
| SGK | Evet | — |
| VADELI | Evet | — |
| E_DEFTER | Evet | — |
| DB_CEK | Evet | — |
| FB_CEK | Evet | — |
| DIS_TICARET_AKTIF | Evet | — |
| GELEN_PARA | Kısmen | Business override kapsamında önerilebilir |
| GIDEN_PARA | Kısmen | Business override kapsamında önerilebilir |
| DK_AKTIF | Hayır | Kural sinyali olarak kullanılır, öneri üretilmez |

## 10. Çıktı Alanları

Skorlama sonrası DataFrame'e eklenen alanlar:

| Alan | Açıklama |
|---|---|
| `TOP_1_PRODUCT` | En yüksek öncelikli ürün kodu |
| `TOP_1_TIER` | T1 / T2 / T3 |
| `TOP_2_PRODUCT` | İkinci öneri |
| `TOP_2_TIER` | T1 / T2 / T3 |
| `TOP_3_PRODUCT` | Üçüncü öneri |
| `TOP_3_TIER` | T1 / T2 / T3 |
| `RISK_WARNING` | Rating parser'dan gelen uyarı metni |
| `DATA_QUALITY_WARNING` | `DATA_QUALITY_LEVEL` değeri |
| `RISK_LEVEL` | Feature engineering tarafından üretilir (Low/Medium/High/Unknown) |

## 11. Dışa Aktarma Mantığı

Sistem dört temel dışa aktarma üretir:

### 11.1. Tam öneri tablosu

Tüm müşteriler; TOP_1/2/3 ürünler, tier'lar, risk seviyesi, risk uyarısı ile birlikte. Toplu Öneriler ve Dışa Aktarma Merkezi'nden erişilebilir.

### 11.2. Ürün hedef listesi

Seçili ürünün TOP_1, TOP_2 veya TOP_3'te yer aldığı tüm müşteriler. `MATCHED_RANKS` kolonu dahildir. Fırsat Havuzu'ndan erişilebilir.

### 11.3. Veri kalitesi raporu

Tüm validation bulguları: önem, kategori, mesaj, etkilenen satır sayısı, örnek müşteri kimlikleri. Veri Kalitesi ekranından erişilebilir.

### 11.4. Müşteri açıklama sayfası

Tekil müşteri için danışman özeti: öneri kartları, konuşma noktaları, önerilen aksiyonlar. Müşteri Danışmanı ekranından dışa aktarılır.

Tüm dosyalar zaman damgalı, ASCII-güvenli dosya adlarıyla `outputs/` klasörüne kaydedilir.

## 12. Kaldırılan Özellikler

| Özellik | Durum |
|---|---|
| `TOP_1_SCORE`, `TOP_2_SCORE`, `TOP_3_SCORE` | **Kaldırıldı** |
| `TOP_1_CONFIDENCE`, `TOP_2_CONFIDENCE`, `TOP_3_CONFIDENCE` | **Kaldırıldı** |
| Base weight / rule boost / risk penalty / DQ penalty | **Kaldırıldı** |
| `scoring_weights.yaml` | **Kaldırıldı** |
| `scoring_engine.DEFAULT_WEIGHTS` | **Kaldırıldı** |
| `ScoringWeightsPage` (Skorlama Ağırlıkları ekranı) | **Kaldırıldı** |
| Confidence eşikleri (High/Medium/Low/Requires Review) | **Kaldırıldı** |
| Klasör seçme dialogu (ask_output_dir) | **Kaldırıldı** |
