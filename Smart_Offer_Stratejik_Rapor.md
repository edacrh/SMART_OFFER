# Smart Offer Stratejik Urun ve Gelisim Raporu

## 1. Yonetici Ozeti

Bu toolun ana amaci bankadaki her bir musteri icin **next best product** onermek, bu oneriyi hem portfoy yoneticisinin aksiyonuna hem de dijital kampanya hedeflemesine cevirmek ve bunu yaparken risk ile veri kalitesi guardrail'lerinden taviz vermemektir.

Mevcut veri ve proje tanimi birlikte incelendiginde Smart Offer'in en dogru konumlanmasi su sekildedir:

- Musteri seviyesinde calisan bir **karar destek ve onceliklendirme motoru**
- Portfoy yoneticisi icin **gorusme hazirlik ekranı**
- Pazarlama ekibi icin **kampanya hedefleme ve segmentasyon araci**
- Veri ekipleri icin **veri kalitesi erken uyari katmani**

Bu rapor mevcut veri seti, proje brief'i ve mevcut kod tabani uzerinden su sorulari cevaplar:

- Tool kesinlikle ne yapabilmeli?
- Hangi musterisel davranislari yorumlayabiliriz?
- Banka bu tool ile ne elde edebilir, neyi on gorebilir?
- Mevcut urunde hangi kritik bosluklar var?
- Adim adim hangi gelisim backlog'u ile ilerlemeliyiz?

---

## 2. Veri Bazli Ozet

Analiz kaynagi:

- `Database/Odev.xlsx`
- `Database/Odev_Details.docx`
- `ROADMAP.MD`
- mevcut rule-based motorun pipeline ciktisi

### 2.1 Veri Profili

- Toplam musteri: `922`
- Segment dagilimi:
  - `YENI_BASE`: `571`
  - `INAKTIF`: `351`
- Ortalama kriter sayisi: `1.59`
- `KRITER_SAYISI >= 4` olan musteri: `13`
- `KRITER_SAYISI` ile 15 urun kolon toplami eslesmesi: `922 / 922`

### 2.2 Urun Penetrasyonu

- `GIDEN_PARA`: `69.5%`
- `GELEN_PARA`: `67.1%`
- `POS`: `8.8%`
- `KK_HARCAMA`: `3.7%`
- `DK_AKTIF`: `3.4%`
- `PAKET`: `3.4%`
- `OFO`: `0.9%`
- `KANALDAN_KREDI`: `0.8%`
- `SGK`: `0.7%`
- `DIS_TICARET_AKTIF`: `0.2%`
- `VADELI`: `0.2%`
- `DB_CEK`: `0.1%`
- `FB_CEK`: `0.0%`
- `MAAS`: `0.0%`
- `E_DEFTER`: `0.0%`

### 2.3 Segment Farklari

`YENI_BASE`:

- Daha yuksek para transfer aktivitesi var
- `GELEN_PARA`: `84.1%`
- `GIDEN_PARA`: `82.5%`
- `POS`: `3.3%`
- `KK_HARCAMA`: `0.2%`
- `DK_AKTIF`: `0.0%`

`INAKTIF`:

- Daha derin iliski sinyalleri ve daha fazla urun cesitliligi var
- `POS`: `17.7%`
- `KK_HARCAMA`: `9.4%`
- `DK_AKTIF`: `8.8%`
- `KANALDAN_KREDI`: `1.7%`
- `GELEN_PARA`: `39.6%`
- `GIDEN_PARA`: `48.4%`

### 2.4 Veri Kalitesi ve Risk Uyarilari

- Rating eksik: `234`
- Placeholder / supheli rating: `22` degeri goruluyor
- `A11`: `103`
- `A12`: `77`
- `O13`: `1`
- `O14`: `1`
- Kredi limiti eksik: `786`
- Kredi riski eksik: `786`
- Pozitif limit boslugu olan musteri: `105`
- `KREDI_RISK > KREDI_LIMIT`: `0`

### 2.5 Mevcut Motorun Top-1 Oneri Dagilimi

- `POS`: `349`
- `PAKET`: `349`
- `MAAS`: `78`
- `KK_HARCAMA`: `33`
- `DB_CEK`: `19`
- `E_DEFTER`: `14`
- `KANALDAN_KREDI`: `11`
- `OFO`: `4`
- Oneri uretilmeyen musteri: `65`

Segment bazli Top-1 sinyali:

- `YENI_BASE` tarafinda `PAKET` ve `POS` baskin
- `INAKTIF` tarafinda `POS`, `MAAS`, `KK_HARCAMA`, `E_DEFTER`, `KANALDAN_KREDI` daha anlamli

Bu bulgu cok degerli cunku iki segmentin tek bir kampanya mantigi ile yonetilmemesi gerektigini gosteren net bir isaret var.

---

## 3. Bu Toolun Kesinlikle Yapabilmesi Gerekenler

Next best product odaginda bu toolun olmazsa olmaz yetenekleri su sekilde olmalidir:

### 3.1 Veri Alma ve Hazirlama

1. CSV/XLSX/XLSM dosyasi okuyabilmeli.
2. `SIRA` kolonunu zorunlu olarak `CUSTOMER_ID` kabul etmeli.
3. Kolon esleme farkliliklarini otomatik normalize etmeli.
4. Sheet secimi, delimiter algilama ve mapping preview gostermeli.
5. Veri kalitesi sorunlarini musteri seviyesinde raporlamali.

### 3.2 Next Best Product Motoru

6. Her musteri icin en az `Top 1`, tercihen `Top 3` urun cikarabilmeli.
7. Musterinin zaten sahip oldugu urunu asla onermemeli.
8. Risk ve rating kurallarini zorunlu guardrail olarak uygulamali.
9. Oneri skoru, guven seviyesi, nedenler ve blokajlari ayri ayri gostermeli.
10. Oneri mantigi rule-based ve explainable olmali.

### 3.3 Portfoy Yonetici Kullanim Senaryosu

11. Tek musteri ekrani uzerinde manuel what-if simulasyonu sunmali.
12. "Bu urunu neden simdi onermeliyim?" sorusuna net cevap vermeli.
13. Portfoy yoneticisine konusma noktasi ve sonraki aksiyonu gostermeli.
14. Musteri bazli aciklama raporu export edebilmeli.

### 3.4 Kampanya ve Portfoy Yonetimi

15. Urun bazli hedef liste cikarabilmeli.
16. Segment bazli firsat havuzu gostermeli.
17. Batch tabloda filtreleme, siralama ve export yapabilmeli.
18. Riskli ve veri kalitesi dusuk musterileri ayri isaretleyebilmeli.

### 3.5 Yonetilebilirlik

19. Rule agirliklari config dosyasindan degistirilebilmeli.
20. Is kurallari admin ekranindan yonetilebilir hale gelmeli.
21. Tool offline calismali ve .exe olarak paketlenebilmeli.

---

## 4. Mevcut Veriden Hangi Musteri Davranislari Yorumlanabilir?

Bu veri seti bir transaction history degil; bir **urun sahipligi ve davranis sinyali katmani**. Bu nedenle yorumlayabilecegimiz davranislar asagidaki kategorilerde guclu:

### 4.1 Iliski Derinligi

Asagidaki sinyaller iliski derinligini yorumlamamizi saglar:

- `KRITER_SAYISI`
- aktif urun sayisi
- `POS`
- `MAAS`
- `PAKET`
- `KK_HARCAMA`

Yorum:

- Yuksek kriter sayisi olan ama temel baglayici urunleri eksik olan musteri "derinlesmeye acik" olarak yorumlanabilir.
- `POS` ve `MAAS` bankaya baglayici cekirdek urunlerdir.

### 4.2 Nakit Akisi Yogunlugu

Sinyaller:

- `NA_ADET`
- `GELEN_PARA`
- `GIDEN_PARA`
- `MAAS`
- `POS`

Yorum:

- Bu musteri bankadan para geciriyor mu?
- Ucret/komisyon avantajli paketlere veya POS/maas capraz satisa uygun mu?

### 4.3 Dijital Yatkınlik

Sinyaller:

- `DK_AKTIF`
- `KANALDAN_KREDI`
- `E_DEFTER`
- `OFO`

Yorum:

- Musteri dijital kanaldan urun aktive etmeye daha yatkin mi?
- Push notification / mobil teklif kabul etme olasiligi gorece daha yuksek bir grup mu?

### 4.4 Krediye Uygunluk ve Risk Hassasiyeti

Sinyaller:

- `RATING`
- `KREDI_LIMIT`
- `KREDI_RISK`
- `LIMIT_BOSLUGU`

Yorum:

- Hangi musteriye krediye yakin urunler teklif edilebilir?
- Hangi musteriye agresif capraz satis yapilmamali?

### 4.5 Odeme ve Rutin Islem Olgunlugu

Sinyaller:

- `KK_HARCAMA`
- `OFO`
- `SGK`
- `PAKET`

Yorum:

- Musteri rutin bankacilik akisini bankaya tasimis mi?
- Paket ve otomatik odeme urunleriyle iliski kolayca derinlestirilebilir mi?

### 4.6 Ticari / Operasyonel Olgunluk

Sinyaller:

- `POS`
- `DIS_TICARET_AKTIF`
- `DB_CEK`
- `FB_CEK`
- `SGK`

Yorum:

- Musteri yalnizca fiyat icin gelen bir musteri mi, yoksa bankayi operasyonel omurgaya cevirme potansiyeli tasiyor mu?

### 4.7 Segment Davranisi

Sinyaller:

- `KITLE = YENI_BASE / INAKTIF`

Yorum:

- `YENI_BASE` daha cok para transfer davranisi gosteriyor.
- `INAKTIF` daha cok urun derinligi ve dijital/kk davranisi gosteriyor.
- Bu da segment bazli farkli next best product stratejileri gerektigini gosteriyor.

---

## 5. Bu Tool Ile Banka Neleri Elde Edebilir / On Gorebilir?

### 5.1 Dogrudan Elde Edecekleri

1. Her musteri icin bir sonraki en mantikli urun.
2. Portfoy yoneticisi icin hazir capraz satis konusma plani.
3. Urun bazli hedef musteri listeleri.
4. Segment bazli kampanya hedefleme.
5. Risk guardrail'li capraz satis disiplini.
6. Veri kalitesi kaynakli hatali teklifleri azaltma.

### 5.2 On Gorebilecekleri

1. Hangi urunlerde en buyuk beyaz alan oldugu.
2. Hangi segmentin hangi urune daha yatkin oldugu.
3. Hangi musterilerin dijital aktivasyona daha uygun oldugu.
4. Hangi musterilerde once iliski derinlestirme, sonra kredi benzeri urun yaklasimi gerektigi.
5. Hangi urunler portfoy bazinda hizli kazanım uretebilir.

### 5.3 Henuz Dogrudan Ongorulemeyecek Alanlar

Su anki veri ile asagidakiler dogrudan ve guvenilir sekilde tahmin edilemez:

- gercek conversion olasiligi
- churn / terk etme riski
- musteri yasam boyu deger artisi
- kampanya kanal bazli cevap olasiligi
- gelir / komisyon uplift tahmini

Bunlar icin outcome tracking ve zaman serili davranis verisi gerekir.

---

## 6. Mevcut Toolda Gordugum Kritik Bosluklar

Proje brief'ine gore mevcut urun guclu bir MVP ama halen kritik eksikleri var:

### 6.1 Rating ve Risk Katmani

- `A11`, `A12`, `O13`, `O14` degerleri mevcut projede is kurali bazli "outlier / review required" olarak ayrismali.
- Bugunku parser bu degerleri sentaktik olarak kabul ediyor; bu is ihtiyacina gore daha sert ele alinmali.

### 6.2 Upload ve Mapping Deneyimi

- Drag-and-drop yok
- Sheet selector yok
- delimiter detection yok
- mapping preview yok
- auto repair suggestion yok

### 6.3 Data Quality Sayfasi

- kolon bazli eksik oran analizi yok
- placeholder deger dagilimi detayli verilmiyor
- duplicate / impossible state detaylari ozet kartlarla daha guclu sunulmuyor
- "oneri: ne yapmaliyim?" katmani eksik

### 6.4 Batch Recommendation

- rating filtresi yok
- kriter sayisi filtresi yok
- confidence filtresi yok
- data quality filtresi yok
- top-1 reason ve suggested action kolonlari yok

### 6.5 Customer Advisor

- manuel not alani yok
- onerilen dijital kanal yok
- blocker / eligibility / data quality ayrimi daha net degil
- oneri karsilastirma simulasyonu daha ileri seviyede degil

### 6.6 Product Opportunity Layer

- urun bazli potansiyel deger skoru yok
- segment x urun x confidence kesisim matrisi yok
- kampanya onceliklendirme puani yok

### 6.7 Feedback Loop

- manager accepted/rejected yok
- contacted / offered / converted takibi yok
- neden reddedildi bilgisi yok

Bu alan olmadan sistem karar destek kalir; ogrenebilen karar motoruna donusemez.

---

## 7. Onerdigim Iyilestirmeler

### 7.1 Kisa Vadede Yapilmali

1. Rating parser'i business outlier mantigi ile guclendir.
2. Rule config yapisini urunlestir ve GUI'den yonetilebilir yap.
3. Upload ekranina mapping preview + sheet secimi ekle.
4. Data quality ekranina auto-repair suggestion katmani ekle.
5. Batch tabloda rating, kriter, confidence ve data quality filtrelerini ekle.
6. Top-1 reason, blocker ve suggested action kolonlarini batch tabloda goster.

### 7.2 Orta Vadede Yapilmali

7. Segment analyzer modulu ekle.
8. Product co-occurrence ve white-space analizi ekle.
9. Product opportunity dashboard'a beklenen etki / hacim skorunu ekle.
10. Customer advisor'a manual notes ve what-if preset senaryolari ekle.
11. Export center'a portfolio manager action list export'u ekle.

### 7.3 Sonraki Olgunluk Seviyesi

12. Action tracking katmani ekle.
13. Feedback loop verisini kaydet.
14. Kampanya outcome tablolarini olustur.
15. Sonrasinda explainable propensity model / uplift modeli planla.

---

## 8. Step-by-Step Gelisim Plani

Asagidaki siralama ile ilerlememizi oneriyorum.

### Adim 1 - Risk ve Rating Guardrail Sertlestirme

Amaç:

- next best product'in guvenilirligini arttirmak
- hatali krediye yakin onerileri azaltmak

Yapilacaklar:

- `A11`, `A12`, `O13`, `O14` gibi degerleri "business review required" sinifina almak
- placeholder rating'leri daha gorunur hale getirmek
- rating parse sonucunu UI'da product fit'ten ayirmak

### Adim 2 - Rule Configuration Page

Amaç:

- is biriminin agirlik ve threshold'lari kod degistirmeden yonetebilmesi

Yapilacaklar:

- `rule_config_page.py`
- urun agirliklari edit
- risk penalty edit
- confidence threshold edit
- top-n edit

### Adim 3 - Upload + Data Quality 2.0

Amaç:

- veri girisini kurumsal kullanima uygun hale getirmek

Yapilacaklar:

- drag-drop
- sheet selector
- delimiter detection
- mapping preview
- kolon bazli missing profile
- auto-repair suggestion

### Adim 4 - Batch Recommendation 2.0

Amaç:

- kampanya ve portfoy kullanimini hizlandirmak

Yapilacaklar:

- rating filtresi
- criteria filtresi
- confidence filtresi
- data quality filtresi
- top-1 reason
- suggested action
- suggested digital channel

### Adim 5 - Customer Advisor 2.0

Amaç:

- portfoy yoneticisinin aktif satis asistani haline gelmek

Yapilacaklar:

- manual notes
- blocker panel
- alternate offers
- what-if presets
- gorusme sonucunu kaydetme

### Adim 6 - Feedback Loop

Amaç:

- hangi onerilerin gercekte donustugunu olcmek

Yapilacaklar:

- accepted / rejected
- contacted / not contacted
- conversion date
- rejection reason
- manager note

---

## 9. En Dogru Ilk Sonraki Adim

Benim onerim:

**Ilk implement edilmesi gereken gelisim Adim 1: Rating ve Risk Guardrail Sertlestirme**.

Sebep:

- next best product motorunun guvenilirligini dogrudan etkiliyor
- mevcut veri setinde rating anomalileri ciddi seviyede
- krediye yakin urunlerde hatali exposure riskini azaltir
- sonraki tum UI ve campaign katmanlarini daha saglam bir zemine oturtur

---

## 10. Sonuc

Smart Offer mevcut haliyle iyi bir MVP olma yolunda, ancak asil ticari degerini su dort ekseni tamamladiginda uretir:

1. Guclu ve guvenli next best product motoru
2. Portfoy yoneticisi icin aksiyona donuk advisor deneyimi
3. Kampanya hedefleme ve segmentasyon katmani
4. Feedback ile ogrenebilen karar sistemi

Bu veri seti bize ozellikle sunu soyluyor:

- `YENI_BASE` ve `INAKTIF` tek bir davranis grubu degil
- `POS`, `PAKET` ve `MAAS` stratejik ciftler olarak one cikiyor
- veri kalitesi ve rating guardrail'i urunun ticari basarisi kadar kritik
- tool yalnizca "oneride bulunan bir ekran" degil, bankanin capraz satis orkestrasyon merkezi olabilir


