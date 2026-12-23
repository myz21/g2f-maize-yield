# G2F 2026 Veri Sözlüğü

> **Veriyi ilk kez inceliyorsanız önce [VERI_REHBERI.md](VERI_REHBERI.md) dosyasını okuyun.** Kısa ve tek bir örnek üzerinden anlatıyor. Bu doküman ise ayrıntılar için başvuru kaynağı.

Bu doküman, `data/` klasöründeki yarışma dosyalarının her sütununun **ne anlama geldiğini**, **hangi tipte değer taşıdığını** ve dosyaların **birbirine nasıl bağlandığını** açıklar.

Kaynaklar:
- Organizatörlerin açıklamaları: [data/COMPETITION_DATA_README.md](../data/COMPETITION_DATA_README.md).
- Sayılar (satır sayısı, eksik oranı, değer aralığı): dosyaların kendisinden, pandas ile okunarak hesaplandı.

README'de açıklaması olmayan veya belirsiz olan yerler "**Not:**" ile işaretlendi.

---

## İçindekiler

1. [Dosyalar bir bakışta](#1-dosyalar-bir-bakışta)
2. [Temel kavramlar](#2-temel-kavramlar)
3. [Dosyalar birbirine bağlanıyor mu?](#3-dosyalar-birbirine-bağlanıyor-mu)
4. [Sütun sözlüğü](#4-sütun-sözlüğü)
   - [4.1 Trait (fenotip) verisi](#41-trait-fenotip-verisi)
   - [4.2 Metadata](#42-metadata)
   - [4.3 Toprak verisi](#43-toprak-verisi)
   - [4.4 Hava verisi](#44-hava-verisi)
   - [4.5 Genotip verisi](#45-genotip-verisi)
   - [4.6 Çevresel kovaryatlar (EC)](#46-çevresel-kovaryatlar-ec)
   - [4.7 Gönderim şablonu](#47-gönderim-şablonu)
5. [Hangi sütunlar 2026 tahmininde kullanılabilir?](#5-hangi-sütunlar-2026-tahmininde-kullanılabilir)
6. [Birleştirme tarifleri](#6-birleştirme-tarifleri)
7. [Dikkat edilmesi gerekenler](#7-dikkat-edilmesi-gerekenler)

---

## 1. Dosyalar bir bakışta

| Dosya | Ne içerir | Bir satır = | Satır × Sütun | Anahtar |
|---|---|---|---|---|
| `Training_Data/1_Training_Trait_Data_2014_2025.csv` | Tarla denemelerinde ölçülen özellikler (verim dahil) | Bir **parsel** | 203,185 × 26 | `Env` + `Hybrid` + `Replicate` + `Block` + `Plot` |
| `Training_Data/2_Training_Meta_Data_2014_2025.csv` | Denemenin yeri, yönetimi, notlar | Bir **ortam** | 320 × 38 | `Env` |
| `Training_Data/3_Training_Soil_Data_2015_2025.csv` | Toprak analizi | Bir **ortam** | 224 × 36 | `Env` |
| `Training_Data/4_Training_Weather_Data_2014_2025_full_year.csv` | Günlük hava (tüm yıl) | Bir **ortam-gün** | 115,780 × 18 | `Env` + `Date` |
| `Training_Data/4_Training_Weather_Data_2014_2025_seasons_only.csv` | Günlük hava (sadece sezon) | Bir **ortam-gün** | 60,092 × 18 | `Env` + `Date` |
| `Training_Data/5_Genotype_Data_All_2014_2027_hybrids_2kSites_numeric.txt` | SNP genotipleri (sayısal) | Bir **hibrit** | 6,277 × 2,425 SNP | `Hybrid` (ilk sütun) |
| `Training_Data/6_Training_EC_Data_2014_2025.csv` | Simülasyonla türetilmiş çevresel kovaryatlar | Bir **ortam** | 285 × 204 | `Env` |
| `Testing_Data/1_Submission_Template_2026.csv` | Tahmin edilecek ortam-hibrit çiftleri | Bir **ortam-hibrit** | 9,489 × 3 | `Env` + `Hybrid` |
| `Testing_Data/2_Testing_Meta_Data_2026.csv` | 2026 metadata | Bir **ortam** | 27 × 40 | `Env` |
| `Testing_Data/3_Testing_Soil_Data_2026.csv` | 2026 toprak analizi | Bir **ortam** | 14 × 36 | `Env` |
| `Testing_Data/4_Testing_Weather_Data_2026_full_year.csv` | 2026 günlük hava (1 Ocak - 9 Kasım) | Bir **ortam-gün** | 8,451 × 18 | `Env` + `Date` |
| `Testing_Data/4_Testing_Weather_Data_2026_seasons_only.csv` | 2026 günlük hava (sadece sezon) | Bir **ortam-gün** | 5,373 × 18 | `Env` + `Date` |
| `Testing_Data/6_Testing_EC_Data_2026.csv` | 2026 çevresel kovaryatlar | Bir **ortam** | 26 × 204 | `Env` |

Repoda olmayan iki dosya da var: `..._2kSites.vcf` ve `..._400kSites.vcf.gz`. İkisi aynı genotip verisinin VCF formatındaki halleri, ikincisi 437,214 SNP ile çok daha yoğun. Boyutları büyük olduğu için repoya koymadık. Bu projede yalnızca sayısal 2k dosyasını kullanıyoruz.

Genotip dosyası, eğitim ve test için **ortak**: test klasöründe ayrıca bir genotip dosyası yok.

---

## 2. Temel kavramlar

Sütunları anlamak için önce şu kavramlar gerekli:

| Kavram | Açıklama | Örnek |
|---|---|---|
| **Lokasyon** | Denemenin yapıldığı yer. Kod genellikle eyalet veya ülke kısaltması ile bir numaradan oluşur. | `DEH1`, `IAH4`, `ONH3` |
| **Yıl** | Denemenin yapıldığı sezon | `2014` |
| **Ortam (Env)** | Lokasyon + yıl. Aynı tarla farklı yılda farklı bir ortamdır, çünkü hava değişir. Bütün dosyaları birbirine bağlayan anahtar budur. | `DEH1_2014` |
| **İnbred hat** | Kendileme ile elde edilmiş, genetik olarak homojen hat. Hibritlerin ebeveynleri bunlardır. | `M0088`, `LH185` |
| **Tester** | Çok sayıda hibritte ortak kullanılan ikinci ebeveyn. Bu veride ebeveyn 2 genellikle testerdır. | `LH244`, `LH195`, `PHP02` |
| **Hibrit** | İki inbred hattın çaprazı, `P1/P2` şeklinde yazılır. Çiftçinin ektiği tohum budur. | `M0088/LH185` |
| **Parsel (plot)** | Tarlada bir hibritin ekildiği küçük alan (yaklaşık 3 - 19 m²). Trait dosyasında her satır bir parseldir. | |
| **Tekrar (replicate)** | Aynı denemenin tarlada tekrarlanan büyük bloğu. Aynı hibrit her tekrarda bir kez ekilir. | 1 - 4 |
| **Blok (block)** | Tekrarın içindeki daha küçük blok | 1 - 50 |
| **Local check / commercial** | Ticari veya yerel kontrol hibritleri. Adları `P1/P2` formatında değil, genotipleri yok ve çoğunun özellik değerleri NA. | `LOCAL_CHECK`, `COMMERCIAL3` |

### Tarladaki hiyerarşi

```mermaid
flowchart TD
    L["Lokasyon<br/>ör. DEH1"] --> E1["Ortam DEH1_2014"]
    L --> E2["Ortam DEH1_2015"]
    L --> E3["..."]
    E1 --> R1["Tekrar 1"]
    E1 --> R2["Tekrar 2"]
    R1 --> B1["Blok 1"]
    R1 --> B2["Blok 2"]
    B1 --> P1["Parsel 1<br/>hibrit A"]
    B1 --> P2["Parsel 2<br/>hibrit B"]
    B2 --> P3["Parsel 3<br/>hibrit A"]
```

Parselin tarladaki konumu ayrıca `Range` (sıralara dik) ve `Pass` (sıralara paralel) koordinatlarıyla da verilir. İkisi birlikte bir ızgara oluşturur.

### Hibrit nasıl oluşur

```mermaid
flowchart LR
    A["İnbred hat 1<br/>Hybrid_Parent1<br/>ör. M0088"] -- "çapraz" --> H["Hibrit<br/>Hybrid = M0088/LH185"]
    B["İnbred hat 2 (tester)<br/>Hybrid_Parent2<br/>ör. LH185"] -- "çapraz" --> H
    H --> G["Genotip dosyasında bir satır<br/>(ebeveynlerin genotipinden hesaplandı)"]
    H --> T["Trait dosyasında birçok parsel<br/>(farklı ortamlarda)"]
```

Hibritlerin genotipleri doğrudan ölçülmedi. Önce ebeveyn inbred hatlar dizilendi, hibrit genotipi de TASSEL yazılımıyla iki ebeveynin genotipi birleştirilerek hesaplandı.

---

## 3. Dosyalar birbirine bağlanıyor mu?

**Evet, ilişkisel bir veritabanı gibi bağlanıyorlar.** İki anahtar var:

- **`Env`**: trait, metadata, toprak, hava, EC ve gönderim şablonunu birbirine bağlar.
- **`Hybrid`**: trait dosyasını ve gönderim şablonunu genotip dosyasına bağlar.

Gerçek bir veritabanından iki farkı var:

1. **Yabancı anahtar kısıtı yok.** Bir dosyadaki her `Env` diğer dosyada bulunmak zorunda değil. Bazı ortamların toprak, hava veya EC verisi yok (aşağıdaki kapsama tablosuna bakın). README de bunu açıkça söylüyor: eşleşmeyen durumları nasıl ele alacağımız bize bırakılmış.
2. **Dosyalar farklı ayrıntı düzeyinde.** Trait dosyası parsel düzeyinde, hava gün düzeyinde, metadata, toprak ve EC ortam düzeyinde. Birleştirmeden önce hava gibi günlük veriyi ortam düzeyine özetlemek gerekiyor.

### Varlık-ilişki diyagramı

```mermaid
erDiagram
    ENVIRONMENT ||--o{ PLOT : "içinde ekilir"
    ENVIRONMENT ||--o| SOIL : "toprak analizi (varsa)"
    ENVIRONMENT ||--o| EC : "kovaryatlar (varsa)"
    ENVIRONMENT ||--o{ WEATHER_DAY : "günlük hava"
    ENVIRONMENT ||--o{ SUBMISSION_ROW : "2026 tahmin satırı"
    HYBRID ||--o{ PLOT : "parselde ekilir"
    HYBRID ||--o{ SUBMISSION_ROW : "tahmin edilir"
    HYBRID ||--o| GENOTYPE : "SNP profili (varsa)"
    INBRED ||--o{ HYBRID : "ebeveyn 1"
    INBRED ||--o{ HYBRID : "ebeveyn 2 (tester)"
    LOCATION ||--o{ ENVIRONMENT : "her yıl bir ortam"

    LOCATION {
        string Field_Location "ör. DEH1"
    }
    ENVIRONMENT {
        string Env PK "ör. DEH1_2014 (metadata dosyası)"
        int Year
        string Treatment
        string City
    }
    PLOT {
        string Env FK
        string Hybrid FK
        int Replicate
        int Block
        int Plot
        float Yield_Mg_ha "HEDEF"
    }
    HYBRID {
        string Hybrid PK "P1/P2"
        string Hybrid_Parent1
        string Hybrid_Parent2
    }
    INBRED {
        string name PK "ör. LH244"
    }
    GENOTYPE {
        string Hybrid PK
        float SNP_1_to_2425 "0, 0.5, 1"
    }
    SOIL {
        string Env PK
        float pH
        float organic_matter
    }
    EC {
        string Env PK
        float covariate_1_to_203
    }
    WEATHER_DAY {
        string Env FK
        int Date
        float T2M
        float PRECTOTCORR
    }
    SUBMISSION_ROW {
        string Env FK
        string Hybrid FK
        float Yield_Mg_ha "tahmin edilecek"
    }
```

`LOCATION`, `HYBRID` ve `INBRED` ayrı birer dosya değil. Mantıksal varlıklar olarak trait dosyasının içinde duruyorlar (`Field_Location`, `Hybrid`, `Hybrid_Parent1`, `Hybrid_Parent2`). Diyagramda ilişkiyi göstermek için ayrı çizildiler.

### İlişkilerin kardinalitesi

| İlişki | Tür | Açıklama |
|---|---|---|
| Ortam → Parsel | 1 → çok | Ortam başına medyan 514 parsel, 401 farklı hibrit |
| Hibrit → Parsel | 1 → çok | Bir hibrit medyan 18 ortamda denenmiş (en çok 310) |
| Ortam → Hava günü | 1 → çok | `seasons_only` dosyasında ortam başına yaklaşık 190 gün |
| Ortam → Toprak | 1 → 0 veya 1 | Ortam başına en fazla bir analiz |
| Ortam → EC | 1 → 0 veya 1 | Ortam başına en fazla bir satır |
| Ortam → Metadata | 1 → 0 veya 1 | Bir eğitim ortamı (`TXH4_2024`) metadata'da yok |
| Hibrit → Genotip | 1 → 0 veya 1 | Ticari ve local check hibritlerinin genotipi yok |
| İnbred → Hibrit | 1 → çok | 2,695 farklı ebeveyn 1, sadece 81 farklı ebeveyn 2 (tester) |

### Kapsama: hangi ortamın hangi verisi var

```mermaid
flowchart LR
    subgraph TRAIN["Eğitim ortamları (trait dosyası): 321"]
        direction TB
        TM["Metadata: 320<br/>(eksik: TXH4_2024)"]
        TW["Hava: 317<br/>(eksik: TXH2_2015, TXH2_2016,<br/>TXH2_2017, TXH4_2024)"]
        TE["EC: 285<br/>(36 eksik, her yıla dağılmış)"]
        TS["Toprak: 224<br/>(97 eksik, 2014'te hiç yok)"]
    end
    subgraph TEST["Test ortamları (şablon): 27"]
        direction TB
        SM["Metadata: 27"]
        SW["Hava: 27"]
        SE["EC: 26<br/>(eksik: ONH3_2026)"]
        SS["Toprak: 14<br/>(13 eksik)"]
    end
```

Hibrit kapsaması:

```mermaid
flowchart TB
    G["Genotip dosyası<br/>6,277 hibrit"]
    T["Trait dosyası<br/>6,203 hibrit"]
    S["2026 şablonu<br/>489 hibrit"]
    T -- "5,903 hibritin genotipi var (%95.2)<br/>300 hibritin yok (ticari, local check, QC'den geçemeyen)" --> G
    S -- "489 hibritin hepsinin genotipi var" --> G
    S -- "116 hibrit eğitimde de var<br/>373 hibrit hiç görülmemiş" --> T
```

Sayılar tutarlı: 5,903 (eğitimde genotipli) + 373 (sadece testte) + 1 (hiçbir yerde kullanılmayan) = 6,277.

### Anahtarlardaki tutarsızlıklar

- **`Env` ile `Field_Location` + `Year` her zaman aynı değil.** Satırların %98.5'inde `Env = Field_Location + "_" + Year`. İstisna, aynı lokasyonda aynı yıl iki ayrı deneme olan durumlar. Örneğin `MOH1_1_2018` ve `MOH1_2_2018`, ikisinin de `Field_Location` değeri `MOH1`. Bu yüzden `Env` dizgisinden çıkarılan lokasyon sayısı 48, `Field_Location` sayısı ise 46.
- **Metadata'daki `Experiment_Code` ile `Env` öneki farklı olabilir.** Örneğin `IAH1a_2014`, `IAH1b_2014` ve `IAH1c_2014` ortamlarının üçünün de `Experiment_Code` değeri `IAH1`.
- **`Env` dizgisinin son 4 karakteri her zaman `Year` ile aynı** (tüm satırlarda doğrulandı).
- **Test ortamlarından 26'sının lokasyonu eğitimde var.** Yeni olan tek lokasyon `SDH2` (`SDH2_2026`).

---

## 4. Sütun sözlüğü

Tablolardaki "Tip" sütunu değerin anlamsal tipini verir:

| Tip | Anlamı |
|---|---|
| metin (anahtar) | Dosyaları bağlamak için kullanılan kimlik |
| metin (kategorik) | Sınırlı sayıda farklı değeri olan metin |
| serbest metin | İnsanların elle yazdığı not, standart değil |
| tamsayı | Sayma veya sıra numarası |
| ondalık | Ölçüm değeri |
| tarih (metin) | `A/G/YY` formatında metin, ör. `5/17/14` = 17 Mayıs 2014. Tarih olarak kullanmak için dönüştürülmeli. |
| tarih (tamsayı) | `YYYYAAGG` formatında tamsayı, ör. `20150415` |

"Eksik" sütunu, değeri boş (NA) olan satırların oranıdır.

### 4.1 Trait (fenotip) verisi

**Dosya:** `Training_Data/1_Training_Trait_Data_2014_2025.csv`, 203,185 satır × 26 sütun. Her satır bir parsel.

"Trait" bitki ıslahında **ölçülen özellik** demek. Bu dosya projenin ana tablosu: hedef değişken (`Yield_Mg_ha`) burada.

README'ye göre organizatörler bazı kalite kontrolleri uyguladı: local check ve ticari hibritlerin özellik değerleri NA yapıldı, ortalaması mantıksız olan ortamların çiçeklenme ve hektolitre verileri silindi, aşırı uç bitki ve koçan boyları da kaldırıldı.

#### Kimlik ve deneme düzeni sütunları

| Sütun | Anlamı | Tip | Değerler | Eksik |
|---|---|---|---|---|
| `Env` | Ortam kimliği: lokasyon + yıl | metin (anahtar) | 321 farklı, ör. `DEH1_2014` | %0 |
| `Year` | Deneme yılı | tamsayı | 2014 - 2025 | %0 |
| `Field_Location` | G2F lokasyon kodu | metin (kategorik) | 46 farklı, ör. `DEH1` | %0 |
| `Experiment` | Deney adı. Genellikle `G2F_<yıllar>_<tester>` formatında | metin (kategorik) | 12 farklı: `G2F_2022_23_LH244`, `G2F_2016_17`, `YELLOW_STRIPE`, `HIP_Hybrid`... | %0 |
| `Replicate` | Büyük tarla bloğu (tekrar) | tamsayı | 1 - 4 | %0 |
| `Block` | Tekrarın içindeki küçük blok | tamsayı | 1 - 50 | %0 |
| `Plot` | Parsel numarası | tamsayı | 1 - 2588 | %0 |
| `Range` | Parselin sıralara dik koordinatı | ondalık (aslında tamsayı) | 0 - 128 | %9.5 |
| `Pass` | Parselin sıralara paralel koordinatı | ondalık (aslında tamsayı) | 1 - 397 | %9.6 |
| `Hybrid` | Hibrit adı. Genotip dosyasındaki adla eşleşir (genotipliyse). | metin (anahtar) | 6,203 farklı. `P1/P2` formatında, istisnalar: `LOCAL_CHECK`, `COMMERCIAL1`...`COMMERCIAL6` ve ticari ürün adları | %0 |
| `Hybrid_orig_name` | Hibritin orijinal yayındaki (DOI) adı | metin | 6,488 farklı. Bir `Hybrid` değerine en çok 4 orijinal ad karşılık geliyor | %0 |
| `Hybrid_Parent1` | Ebeveyn inbred hat 1 | metin (kategorik) | 2,695 farklı | %1.3 |
| `Hybrid_Parent2` | Ebeveyn inbred hat 2, genellikle tester | metin (kategorik) | 81 farklı. En sık: `LH244`, `LH195`, `PHP02`, `PHZ51`, `PHT69` | %1.3 |
| `Plot_Area_ha` | Parsel alanı (hektar) | ondalık | 0.00032 - 0.00186 ha (yaklaşık 3 - 19 m²) | %0 |
| `Date_Planted` | Ekim tarihi | tarih (metin) | ör. `5/5/14` | %0.2 |
| `Date_Harvested` | Hasat tarihi | tarih (metin) | ör. `9/29/14` | %0.7 |

**Not:** `Hybrid_Parent1` ve `Hybrid_Parent2` boş olan satırlar, adında `/` olmayan ticari ve local check hibritleri. Ebeveyn bilgisi olan satırların %99'unda `Hybrid` değeri tam olarak `Hybrid_Parent1 + "/" + Hybrid_Parent2`.

#### Ölçülen özellikler

| Sütun | Anlamı | Tip | Birim | Değer aralığı | Eksik |
|---|---|---|---|---|---|
| `Stand_Count_plants` | Hasatta parseldeki bitki sayısı | ondalık (sayım) | adet | 1 - 133 | %11.1 |
| `Pollen_DAP_days` | Ekimden, bitkilerin %50'sinin polen saçmaya başlamasına kadar geçen gün | ondalık (sayım) | gün | 44 - 104 | %22.3 |
| `Silk_DAP_days` | Ekimden, bitkilerin %50'sinde koçan püskülü (silk) görünene kadar geçen gün | ondalık (sayım) | gün | 30 - 105 | %23.5 |
| `Plant_Height_cm` | Bitki boyu: bitki tabanından bayrak yaprağın kulakçığına kadar | ondalık | cm | 80 - 370 | %13.2 |
| `Ear_Height_cm` | Koçan yüksekliği: yerden ana koçanın bağlı olduğu boğuma kadar | ondalık | cm | 20 - 260 | %12.4 |
| `Root_Lodging_plants` | Kökten yatan bitki sayısı | ondalık (sayım) | adet | 0 - 84 | %35.1 |
| `Stalk_Lodging_plants` | Hasatta toprak ile üst koçan boğumu arasında sapı kırılmış bitki sayısı | ondalık (sayım) | adet | 0 - 93 | %28.1 |
| **`Yield_Mg_ha`** | **Tane verimi, %15.5 tane nemine göre düzeltilmiş (HEDEF DEĞİŞKEN)** | ondalık | Mg/ha (= ton/ha) | 0.43 - 23.27 | %5.0 |
| `Grain_Moisture` | Hasatta tanenin su içeriği | ondalık | % | 0.08 - 45 | %5.2 |
| `Twt_kg_m3` | Hektolitre ağırlığı (tane yoğunluğu) | ondalık | kg/m³ | 33.9 - 2188 | %19.4 |

**Not:** Sayım sütunları pandas'ta ondalık (`float64`) okunur, çünkü içlerinde NA var. Değerler aslında tamsayı.

**Not:** `Twt_kg_m3` sütununda fiziksel olarak mantıksız değerler var: 44 değer 1000'in üstünde, 103 değer 500'ün altında. Mısırın hektolitre ağırlığı tipik olarak 700 - 770 kg/m³ civarındadır. `Grain_Moisture` sütununda da 5 değer %5'in altında.

**Not:** Yield dışındaki bütün ölçülen özellikler sezon içinde veya hasatta ölçülüyor. 2026 için bilinmiyorlar, bu yüzden model girdisi olarak kullanılamazlar (bkz. [bölüm 5](#5-hangi-sütunlar-2026-tahmininde-kullanılabilir)).

### 4.2 Metadata

**Dosyalar:** `Training_Data/2_Training_Meta_Data_2014_2025.csv` (320 × 38) ve `Testing_Data/2_Testing_Meta_Data_2026.csv` (27 × 40). Her satır bir ortam.

Test dosyasında iki sütun fazla: `Date_Planted` ve `Plot_Area_ha`. Eğitim verisinde bu bilgiler trait dosyasında parsel düzeyinde var, test için parsel verisi olmadığından metadata'ya ortam düzeyinde konmuş.

Sütun adlarının bazıları uzun ve içinde boşluk, parantez veya `#` var. Kodda bu sütunlara tam adlarıyla erişmek gerekiyor.

#### Kimlik ve yer

| Sütun | Anlamı | Tip | Değerler (eğitim) | Eksik (eğitim / test) |
|---|---|---|---|---|
| `Year` | Deneme yılı | tamsayı | 2014 - 2025 | %0 / %0 |
| `Env` | Ortam kimliği | metin (anahtar) | 320 farklı | %0 / %0 |
| `Experiment_Code` | Deneyin lokasyon kodu (`Env` önekiyle her zaman aynı değil, bkz. bölüm 3) | metin (kategorik) | 45 farklı | %0 / %0 |
| `Treatment` | Agronomik uygulama | metin (kategorik) | `Standard` (238), `Drought` (8), `Disease trial` (4), `Low N` (2), çeşitli ekim zamanı ve sulama varyantları. 2026'da sadece `Standard` ve `Low N` | %17.5 / %0 |
| `City` | Denemeye en yakın şehir | metin | 48 farklı | %1.6 / %0 |
| `Farm` | Araştırma çiftliğinin adı | serbest metin | 81 farklı | %19.7 / %40.7 |
| `Field` | Çiftlik içindeki tarla | serbest metin | 140 farklı | %32.5 / %29.6 |
| `Trial_ID (Assigned by collaborator for internal reference)` | İşbirlikçinin kendi iç kullanımı için verdiği ad | serbest metin | 99 farklı | %44.1 / %63.0 |
| `Soil_Taxonomic_ID and horizon description, if known` | Toprak tipi veya horizon açıklaması | serbest metin | ör. `Tifton loamy sand` | %70.0 / %74.1 |

#### Hava istasyonu

| Sütun | Anlamı | Tip | Değerler | Eksik (eğitim / test) |
|---|---|---|---|---|
| `Weather_Station_Serial_Number (Last four digits, e.g. m2700s#####)` | Tarladaki hava istasyonunun seri numarası (son dört hane) | metin (eğitimde), ondalık (testte) | ör. `9079` | %15.6 / %66.7 |
| `Weather_Station_Latitude (in decimal numbers NOT DMS)` | İstasyonun enlemi | ondalık (derece) | 30.5 - 51.5 | %11.9 / %22.2 |
| `Weather_Station_Longitude (in decimal numbers NOT DMS)` | İstasyonun boylamı | ondalık (derece) | -105.0 - 9.9 | %11.9 / %22.2 |
| `Date_weather_station_placed` | İstasyonun tarlaya kurulduğu tarih | tarih (metin) | | %31.9 / %70.4 |
| `Date_weather_station_removed` | İstasyonun kaldırıldığı tarih | tarih (metin) | | %35.6 / %77.8 |

**Not:** Bu istasyonların kendi ölçümleri yarışma verisinde yok. Hava dosyaları NASA POWER'dan geliyor (bkz. [4.4](#44-hava-verisi)). Pozitif boylamlar (9.9'a kadar) Almanya'daki `GEH1` lokasyonuna (Göttingen, 2019 - 2022) ait.

#### Tarla yönetimi

| Sütun | Anlamı | Tip | Değerler | Eksik (eğitim / test) |
|---|---|---|---|---|
| `Previous_Crop` | Tarlada bir önceki sezon yetiştirilen ürün | metin (kategorik, standart değil) | `soybean`, `cotton`, `wheat/double crop soybean`... (büyük/küçük harf karışık) | %11.2 / %40.7 |
| `Pre-plant_tillage_method(s)` | Ekim öncesi toprak işleme | serbest metin | `Conventional`, `conventional`, `field cultivator`... | %21.9 / %40.7 |
| `In-season_tillage_method(s)` | Ekimden sonraki toprak işleme | serbest metin | `none`, `plow`... | %67.8 / %51.9 |
| `Type_of_planter (fluted cone; belt cone; air planter)` | Ekim makinesinin tipi | metin (kategorik, standart değil) | `Air planter`, `air planter`, `fluted cone`... | %8.1 / %40.7 |
| `System_Determining_Moisture` | Tane nemini ölçen cihaz | serbest metin | ör. `Almaco` | %25.0 / %48.1 |
| `Pounds_Needed_Grain_Moisture` | Nem ölçümü için gereken tane miktarı (pound) | metin (eğitimde), ondalık (testte) | çoğu sayı, ama `~10 lbs` gibi serbest metinler de var | %31.2 / %55.6 |
| `Irrigated` | Deneme sulandı mı? | metin (kategorik) | `yes` (34), `no` (57) | %71.6 / %11.1 |

#### Tarla köşe koordinatları ve yön

| Sütun | Anlamı | Tip | Eksik (eğitim) |
|---|---|---|---|
| `Latitude_of_Field_Corner_#1 (lower left)` | Sol alt köşenin enlemi | ondalık (derece) | %16.9 |
| `Longitude_of_Field_Corner_#1 (lower left)` | Sol alt köşenin boylamı | ondalık (derece) | %16.9 |
| `Latitude_of_Field_Corner_#2 (lower right)` | Sağ alt köşenin enlemi | ondalık (derece) | %17.8 |
| `Longitude_of_Field_Corner_#2 (lower right)` | Sağ alt köşenin boylamı | ondalık (derece) | %17.5 |
| `Latitude_of_Field_Corner_#3 (upper right)` | Sağ üst köşenin enlemi | ondalık (derece) | %17.5 |
| `Longitude_of_Field_Corner_#3 (upper right)` | Sağ üst köşenin boylamı | ondalık (derece) | %17.5 |
| `Latitude_of_Field_Corner_#4 (upper left)` | Sol üst köşenin enlemi | ondalık (derece) | %17.2 |
| `Longitude_of_Field_Corner_#4 (upper left)` | Sol üst köşenin boylamı | ondalık (derece) | %17.2 |
| `Cardinal_Heading_Pass_1` | Birinci pass'in yönü, kuzeyden saat yönünde derece (K = 0, G = 180) | metin (eğitimde), ondalık (testte) | %39.4 |

**Not:** `Cardinal_Heading_Pass_1` eğitimde sayı olarak okunamıyor, çünkü içinde `north-south`, `east-west` gibi metinler var. Test dosyasındaki bir koordinat (`-105.9947`) diğer köşelerden 1 derece uzakta, büyük olasılıkla yazım hatası.

#### Test dosyasına özel sütunlar

| Sütun | Anlamı | Tip | Değerler | Eksik (test) |
|---|---|---|---|---|
| `Date_Planted` | Ortamın ekim tarihi | tarih (metin) | ör. `5/27/26` | %0 |
| `Plot_Area_ha` | Parsel alanı (hektar) | ondalık | 0.0007 - 0.0012 | %33.3 |

#### Notlar

| Sütun | Anlamı | Tip | Eksik (eğitim) |
|---|---|---|---|
| `Issue/comment_#1` ... `Issue/comment_#8` | Sezonla ilgili sorunlar ve notlar: dolu, sel, hayvan zararı, ekim makinesi arızası, istasyon pil bitmesi... | serbest metin | %59.4 (#1) ile %99.7 (#8) arası |

**Not:** Bu notlar bazen önemli bilgi taşıyor, ör. "planter jammed and failed to plant 2 passes" veya hangi parsellerin etkilendiği. Ama standart olmadıkları için doğrudan öznitelik olarak kullanılamazlar. Testte #4 - #8 sütunları tamamen boş.

### 4.3 Toprak verisi

**Dosyalar:** `Training_Data/3_Training_Soil_Data_2015_2025.csv` (224 × 36) ve `Testing_Data/3_Testing_Soil_Data_2026.csv` (14 × 36). Her satır bir ortamın toprak analizi.

2014'te hiç toprak örneği alınmadı. Testte 27 ortamın sadece 14'ünün toprak verisi var.

| Sütun | Anlamı | Tip | Birim | Değer aralığı (eğitim) | Eksik (eğitim / test) |
|---|---|---|---|---|---|
| `Year` | Yıl | tamsayı | | 2015 - 2025 | %0 / %0 |
| `Env` | Ortam kimliği | metin (anahtar) | | 224 farklı | %0 / %0 |
| `LabID` | Analizi yapan laboratuvar | metin (kategorik) | | 4 farklı. Testte sadece `Ward Laboratories Inc` | %0 / %0 |
| `Date Received` | Laboratuvarın örneği teslim aldığı tarih | tarih (metin) | | | %7.6 / %0 |
| `Date Reported` | Laboratuvarın sonucu raporladığı tarih | tarih (metin) | | | %0 / %0 |
| `E Depth` | Örnek alma derinliği | ondalık | belirtilmemiş (büyük olasılıkla inç) | 6, 8, 12 (testte 5 de var) | %6.7 / %0 |
| `1:1 Soil pH` | Toprak pH'ı (1 birim toprak, 1 birim saf su karışımında) | ondalık | pH | 5.3 - 8.4 | %0.9 / %0 |
| `WDRF Buffer pH` | Woodruff tampon pH'ı: toplam toprak asitliğinin ölçüsü, kireç ihtiyacını hesaplamak için kullanılır | ondalık | pH | 6.0 - 7.2 | %9.4 / %7.1 |
| `1:1 S Salts mmho/cm` | Çözünebilir tuz konsantrasyonu (elektriksel iletkenlik) | ondalık | mmho/cm | 0.06 - 0.83 | %8.5 / %0 |
| `Texture No` | Parçacık boyutu analizi kodu | ondalık (kategorik) | | 1 veya 2 | %11.6 / %100 |
| `Organic Matter LOI %` | Organik madde oranı (yakma kaybı yöntemiyle) | ondalık | % | 0.6 - 7.1 | %3.6 / %0 |
| `Nitrate-N ppm N` | Bitkinin alabileceği nitrat azotu | ondalık | ppm | 1.4 - 108.7 | %7.6 / %0 |
| `lbs N/A` | Azot miktarı | ondalık | pound/acre | 4 - 261 | %8.5 / %0 |
| `Potassium ppm K` | Alınabilir potasyum | ondalık | ppm | 10 - 702 | %0 / %0 |
| `Sulfate-S ppm S` | Alınabilir sülfat kükürdü | ondalık | ppm | 3 - 143 | %8.5 / %0 |
| `Calcium ppm Ca` | Alınabilir kalsiyum | ondalık | ppm | 91.5 - 7251 | %6.7 / %0 |
| `Magnesium ppm Mg` | Alınabilir magnezyum | ondalık | ppm | 17 - 1082 | %6.7 / %0 |
| `Sodium ppm Na` | Alınabilir sodyum | ondalık | ppm | 2.5 - 143 | %7.6 / %0 |
| `CEC/Sum of Cations me/100g` | Katyon değişim kapasitesi: toprağın besin tutma kapasitesi | ondalık | me/100 g | 2.0 - 42.1 | %8.5 / %0 |
| `%H Sat` | Katyon değişim kapasitesinde hidrojenin payı | metin (eğitimde), tamsayı (testte) | % | 0 - 59 | %8.5 / %0 |
| `%K Sat` | Potasyumun payı | ondalık | % | 1 - 16 | %7.6 / %0 |
| `%Ca Sat` | Kalsiyumun payı | ondalık | % | 19 - 93 | %7.6 / %0 |
| `%Mg Sat` | Magnezyumun payı | ondalık | % | 6 - 36 | %7.6 / %0 |
| `%Na Sat` | Sodyumun payı | metin (eğitimde), tamsayı (testte) | % | 0 - 1 civarı | %7.6 / %0 |
| `Mehlich P-III ppm P` | Fosfor (Mehlich-3 yöntemiyle, seyreltik asit florür ekstraksiyonu) | ondalık | ppm | 4 - 232.7 | %0 / %0 |
| `% Sand` | Kum oranı | ondalık | % | 0 - 92 | %11.6 / %0 |
| `% Silt` | Silt oranı | ondalık | % | 0 - 67 | %11.6 / %0 |
| `% Clay` | Kil oranı | ondalık | % | 5 - 66 | %11.6 / %0 |
| `Texture` | Kum, silt ve kil oranından belirlenen toprak sınıfı | metin (kategorik) | | `Silt Loam`, `Sandy Loam`, `Loamy Sand`... (11 farklı) | %10.7 / %0 |
| `BpH` | Sikora tampon pH'ı (başka bir asitlik ölçüm yöntemi) | ondalık | pH | 6.0 - 6.9 | %94.6 / %100 |
| `Zinc ppm Zn` | Alınabilir çinko | ondalık | ppm | | %98.2 / %100 |
| `Iron ppm Fe` | Alınabilir demir | ondalık | ppm | | %98.2 / %100 |
| `Manganese ppm Mn` | Alınabilir mangan | ondalık | ppm | | %98.2 / %100 |
| `Copper ppm Cu` | Alınabilir bakır | ondalık | ppm | | %98.2 / %100 |
| `Boron ppm B` | Alınabilir bor | ondalık | ppm | | %98.7 / %100 |
| `Comments` | İşbirlikçinin notları | serbest metin | | ör. `Soil sampled post-season` | %97.3 / %100 |

**Not:** `%H Sat` ve `%Na Sat` eğitim dosyasında metin olarak okunuyor, çünkü içlerinde `< 0.01` gibi değerler var. Sayıya çevirmek için bu değerler 0 veya küçük bir sayı yapılmalı.

**Not:** `ppm` = milyonda bir (mg/kg). `me/100g` = 100 gram toprakta miliekivalan.

**Not:** Mikro besin sütunları (çinko, demir, mangan, bakır, bor) ve `BpH` neredeyse tamamen boş. Kullanılabilir değiller.

### 4.4 Hava verisi

**Dosyalar:**
- `Training_Data/4_Training_Weather_Data_2014_2025_full_year.csv` (115,780 × 18)
- `Training_Data/4_Training_Weather_Data_2014_2025_seasons_only.csv` (60,092 × 18)
- `Testing_Data/4_Testing_Weather_Data_2026_full_year.csv` (8,451 × 18)
- `Testing_Data/4_Testing_Weather_Data_2026_seasons_only.csv` (5,373 × 18)

Her satır bir ortamın bir günü. Veriler NASA POWER uydu ve model tahminlerinden, tarlanın koordinatları için indirilmiş. Koordinatı bilinmeyen tarlalar için tahmini bir konum kullanılmış.

- **`full_year`**: yılın tamamı (eğitim: 1 Ocak - 31 Aralık, test: 1 Ocak - 9 Kasım 2026).
- **`seasons_only`**: ekimden 14 gün önce ile hasattan 14 gün sonra arası. Sütunlar ve değerler aynı, sadece günler daha az.

```mermaid
gantt
    title Bir ortamın hava kayıtları (ör. ekim 1 Mayıs, hasat 1 Ekim)
    dateFormat YYYY-MM-DD
    axisFormat %b
    section full_year
    Yılın tamamı          :2015-01-01, 2015-12-31
    section seasons_only
    Ekimden 14 gün önce   :2015-04-17, 14d
    Sezon (ekim - hasat)  :2015-05-01, 2015-10-01
    Hasattan 14 gün sonra :2015-10-01, 14d
```

| Sütun | Anlamı | Tip | Birim | Değer aralığı (eğitim, seasons_only) | Eksik (eğitim / test seasons_only) |
|---|---|---|---|---|---|
| `Env` | Ortam kimliği | metin (anahtar) | | 317 farklı | %0 / %0 |
| `Date` | Gün | tarih (tamsayı) | YYYYAAGG | 20140215 - 20251207 | %0 / %0 |
| `T2M` | 2 m yükseklikte günlük ortalama sıcaklık | ondalık | °C | -11.9 - 36.2 | %0 / %0 |
| `T2M_MIN` | 2 m yükseklikte günlük en düşük sıcaklık | ondalık | °C | -17.6 - 29.0 | %0 / %0 |
| `T2M_MAX` | 2 m yükseklikte günlük en yüksek sıcaklık | ondalık | °C | -9.1 - 45.0 | %0 / %0 |
| `ALLSKY_SFC_SW_DWN` | Yüzeye ulaşan toplam kısa dalga güneş ışınımı (bulutlar dahil) | ondalık | MJ/m²/gün | 0.63 - 32.5 | %0 / %3.5 |
| `PS` | Yüzey basıncı | ondalık | kPa | 80.4 - 103.1 | %0 / %0 |
| `RH2M` | 2 m yükseklikte bağıl nem | ondalık | % | 11.1 - 99.4 | %0 / %0 |
| `T2MDEW` | Çiğ noktası sıcaklığı | ondalık | °C | -20.5 - 26.2 | %0 / %0 |
| `T2MWET` | Yaş termometre sıcaklığı | ondalık | °C | -15.8 - 28.3 | %0 / %0 |
| `WS2M` | 2 m yükseklikte rüzgar hızı | ondalık | m/s | 0.03 - 10.4 | %0 / %0 |
| `ALLSKY_SFC_PAR_TOT` | Fotosentetik aktif radyasyon (bitkinin kullanabildiği ışık) | ondalık | README'ye göre W/m² | 0.32 - 14.4 | %0 / %35.7 |
| `QV2M` | 2 m yükseklikte özgül nem (havadaki su buharı miktarı) | ondalık | g/kg | 0.68 - 22.2 | %0 / %0 |
| `GWETTOP` | Yüzey toprağının ıslaklığı (0 = kuru, 1 = doygun) | ondalık | 0 - 1 oranı | 0.13 - 0.95 | %0 / %0 |
| `GWETROOT` | Kök bölgesindeki toprağın ıslaklığı | ondalık | 0 - 1 oranı | 0.22 - 0.97 | %0 / %0 |
| `GWETPROF` | Toprak profilinin tamamının nemi | ondalık | 0 - 1 oranı | 0.25 - 0.94 | %0 / %0 |
| `ALLSKY_SFC_SW_DNI` | Doğrudan gelen güneş ışınımı (güneşe dik yüzeyde) | ondalık | MJ/m²/gün | 0 - 45.9 | %0 / %35.7 |
| `PRECTOTCORR` | Düzeltilmiş günlük yağış | ondalık | mm/gün | 0 - 93.6 | %0 / %0 |

**Not (radyasyon boşluğu):** NASA POWER bazı radyasyon değişkenlerini gecikmeyle yayınlıyor. 2026 test verisinde `ALLSKY_SFC_SW_DWN` sadece 6 Eylül'e, `ALLSKY_SFC_PAR_TOT` ve `ALLSKY_SFC_SW_DNI` sadece 30 Ağustos'a kadar dolu. Sonrası boş. Bu değişkenlerden sezon toplamı hesaplanırsa 2026 değerleri yapay olarak düşük çıkar. Eğitim yıllarında bu sorun yok.

**Not (PAR birimi):** README `ALLSKY_SFC_PAR_TOT` için birimi W/m² olarak veriyor. Ama değer aralığı (0.3 - 14.4), diğer radyasyon sütunlarındaki gibi MJ/m²/gün ile daha uyumlu. Bu sütunu fiziksel bir hesapta kullanmadan önce birim kontrol edilmeli.

### 4.5 Genotip verisi

**Dosya:** `Training_Data/5_Genotype_Data_All_2014_2027_hybrids_2kSites_numeric.txt`. Sekmeyle ayrılmış metin dosyası (CSV değil), eğitim ve test için ortak.

#### Dosyanın yapısı

```text
<Numeric>                                         <- 1. satır: format etiketi (atlanmalı)
<Marker>   S1_1007742  S1_1020677  ...            <- 2. satır: başlık, SNP adları
01CSI6/LH287   0.5   1   1   ...                  <- 3. satırdan itibaren: her satır bir hibrit
```

Okumak için: `pd.read_csv(yol, sep="\t", skiprows=1, index_col=0)`. Projede bunu `src/data.py` içindeki `load_genotypes()` yapıyor.

| Öğe | Anlamı | Tip | Değerler |
|---|---|---|---|
| İlk sütun (`<Marker>`) | Hibrit adı. Trait dosyası ve şablondaki `Hybrid` sütunuyla eşleşir. | metin (anahtar) | 6,277 hibrit |
| Diğer 2,425 sütun | Her biri bir SNP (tek nükleotid polimorfizmi), yani genomda bireyler arasında farklılık gösteren bir nokta | ondalık | 0, 0.5, 1 veya NA |

#### SNP adları

Ad formatı `S<kromozom>_<pozisyon>`. Örneğin `S1_1007742`, mısırın B73 v5 referans genomunda 1. kromozomun 1,007,742. bazı.

Kromozom başına SNP sayısı:

| Kromozom | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| SNP | 370 | 341 | 249 | 220 | 319 | 159 | 203 | 264 | 172 | 128 |

#### Değerlerin anlamı

| Değer | Anlamı | Oran |
|---|---|---|
| `1` | Sık görülen (major) alel için homozigot: iki ebeveyn de aynı, sık görülen aleli taşıyor | %49.7 |
| `0.5` | Heterozigot: ebeveynler farklı aleller taşıyor | %41.8 |
| `0` | Nadir (minor) alel için homozigot | %8.5 |
| `NA` | Genotip okunamadı | %3.2 |

**Not:** `1` = major alel yorumu TASSEL'in sayısal kodlamasına dayanıyor. Veriyle de tutarlı: SNP'lerin %99.96'sında `1` değeri `0`'dan daha sık.

**Not:** README, genotip verisinde hatalar olduğunu ve verinin çok az filtrelendiğini, kendi kalite kontrolümüzü yapmamız gerektiğini söylüyor. Ayrıca 2,425 SNP < 6,277 hibrit olduğu için matris tam ranklı değil.

### 4.6 Çevresel kovaryatlar (EC)

**Dosyalar:** `Training_Data/6_Training_EC_Data_2014_2025.csv` (285 × 204) ve `Testing_Data/6_Testing_EC_Data_2026.csv` (26 × 204). Her satır bir ortam. İki dosyanın sütunları birebir aynı. Hiç eksik değer yok.

Bu değerler ölçülmedi, **APSIM bitki büyüme simülasyonuyla hesaplandı** (Lopez-Cruz ve ark. 2023 yöntemi). Simülasyon her ortamın hava ve toprak verisini kullanarak "tipik bir mısır bitkisi bu tarlada nasıl büyürdü" sorusunu cevaplıyor. Varsayımları:
- Bütün lokasyonlarda 200 kg/ha nitrat gübresi.
- Fenolojik dönemler eğitim verisinin ortalamasından tahmin edildi. Belirli bir hibrite özgü değil.
- Toprakla ilgili değişkenler toprak katmanları boyunca toplandı.
- Aksi belirtilmedikçe değerler o dönem boyunca ortalandı.

#### Sütun adlarının yapısı

İlk sütun `Env`. Diğer 203 sütunun adı `<değişken>_<dönem>` şeklinde:

```mermaid
flowchart LR
    A["SDR_GerEme"] --> B["SDR<br/>değişken:<br/>su arz-talep oranı"]
    A --> C["GerEme<br/>dönem:<br/>çimlenmeden çıkışa"]
```

23 değişken × 9 dönem. `yield` değişkeni sadece son 5 dönemde var, bu yüzden toplam 22 × 9 + 5 = 203 sütun.

#### Fenolojik dönemler (bitkinin gelişim evreleri)

```mermaid
flowchart LR
    S(["Ekim"]) --> GerEme["GerEme<br/>çimlenme → çıkış"]
    GerEme --> EmeEnJ["EmeEnJ<br/>çıkış → gençlik sonu"]
    EmeEnJ --> EnJFlo["EnJFlo<br/>gençlik sonu → çiçek başlangıcı"]
    EnJFlo --> FloFla["FloFla<br/>çiçek başlangıcı → bayrak yaprak"]
    FloFla --> FlaFlw["FlaFlw<br/>bayrak yaprak → çiçeklenme"]
    FlaFlw --> FlwStG["FlwStG<br/>çiçeklenme → tane dolum başı"]
    FlwStG --> StGEnG["StGEnG<br/>tane dolumu"]
    StGEnG --> EnGMat["EnGMat<br/>tane dolum sonu → olgunluk"]
    EnGMat --> MatHar["MatHar<br/>olgunluk → hasat"]
    MatHar --> H(["Hasat"])
```

| Kısaltma | Dönem |
|---|---|
| `GerEme` | Çimlenmeden toprak yüzeyine çıkışa |
| `EmeEnJ` | Çıkıştan gençlik döneminin sonuna |
| `EnJFlo` | Gençlik sonundan çiçek taslağının oluşmasına |
| `FloFla` | Çiçek taslağından bayrak yaprağa |
| `FlaFlw` | Bayrak yapraktan çiçeklenmeye |
| `FlwStG` | Çiçeklenmeden tane doluma başlamaya |
| `StGEnG` | Tane dolumunun başından sonuna |
| `EnGMat` | Tane dolumu sonundan fizyolojik olgunluğa |
| `MatHar` | Olgunluktan hasada |

#### Değişkenler

| Değişken | Anlamı | Tip | Birim | Grup |
|---|---|---|---|---|
| `TT` | Günlük ortalama ısıl zaman (bitkinin gelişimini süren sıcaklık birikimi) | ondalık | °C·gün | Sıcaklık |
| `CumTT` | Kümülatif ısıl zaman | ondalık | °C·gün | Sıcaklık |
| `HI32` | Maksimum sıcaklığın 32 °C'yi aştığı gün sayısı | tamsayı | gün | Sıcaklık stresi |
| `CumHI32` | 32 °C üstü günlerin kümülatif sayısı | tamsayı | gün | Sıcaklık stresi |
| `Eo` | Toprak-bitki sisteminin potansiyel evapotranspirasyonu | ondalık | mm | Su dengesi |
| `Eos` | Toprak yüzeyinden potansiyel buharlaşma | ondalık | mm | Su dengesi |
| `Es` | Topraktan gerçekleşen buharlaşma | ondalık | mm | Su dengesi |
| `ESW` | Bitkinin çekebileceği toprak suyu (solma noktasının üstündeki su) | ondalık | mm | Toprak suyu |
| `SW` | Topraktaki su miktarı | ondalık | mm/mm | Toprak suyu |
| `SDR` | Su arz-talep oranı (1'in altı su stresi demek) | ondalık | oran | Su stresi |
| `Flow` | Katmanlar arası doymamış su hareketi (pozitif = yukarı) | ondalık | mm | Toprak suyu |
| `Flux` | Bir katmandan alttakine doymuş su akışı | ondalık | mm | Toprak suyu |
| `Infiltration` | Toprağa sızan su | ondalık | mm | Toprak suyu |
| `PotInf` | Bitki örtüsü ve artıklarda tutulan kısım çıkarıldıktan sonra kalan yağış | ondalık | mm | Toprak suyu |
| `PotRunoff` | Potansiyel yüzey akışı | ondalık | mm | Toprak suyu |
| `Runoff` | Gerçekleşen yüzey akışı | ondalık | mm | Toprak suyu |
| `T` | İkinci aşama buharlaşmanın başlangıcından beri geçen süre | ondalık | gün | Toprak suyu |
| `WaterTable` | Taban suyu seviyesi | ondalık | belirtilmemiş | Toprak suyu |
| `CoverGreen` | Bitkinin yeşil örtü oranı | ondalık | oran | Bitki gelişimi |
| `CoverTotal` | Bitkinin toplam örtü oranı | ondalık | oran | Bitki gelişimi |
| `LAI` | Yaprak alan indeksi (birim toprak alanı başına yaprak alanı) | ondalık | m²/m² | Bitki gelişimi |
| `biomass` | Toprak üstü biyokütle | ondalık | belirtilmemiş | Bitki gelişimi |
| `yield` | **Simüle edilmiş** tane verimi (sadece `FlaFlw`, `FlwStG`, `StGEnG`, `EnGMat`, `MatHar`) | ondalık | ton/ha | Bitki gelişimi |

**Not:** EC'deki `yield` gerçek verim değil, simülasyonun tahmini. Ortamın iklim ve toprak koşullarından hesaplandığı için sızıntı değil ve 2026 için de mevcut.

**Not:** Bazı değerler uç: `SDR_FlaFlw` en çok 173,374'e, `WaterTable_FlaFlw` 1,800'e çıkıyor (medyanları 0.65 ve 0). Bu sütunlar ölçeklenmeden veya log dönüşümü yapılmadan doğrusal modellerde kullanılmamalı.

### 4.7 Gönderim şablonu

**Dosya:** `Testing_Data/1_Submission_Template_2026.csv`, 9,489 satır × 3 sütun. Her satır, tahmin etmemiz gereken bir ortam-hibrit çifti.

| Sütun | Anlamı | Tip | Değerler | Eksik |
|---|---|---|---|---|
| `Env` | 2026 ortamı | metin (anahtar) | 27 farklı, ör. `COH1_2026` | %0 |
| `Hybrid` | Hibrit adı, genotip dosyasıyla eşleşir | metin (anahtar) | 489 farklı | %0 |
| `Yield_Mg_ha` | Tahmin edilecek verim | ondalık (şu an boş) | Mg/ha | %100 |

Kurallar (README'den):
- Tahminler `Yield_Mg_ha` sütununa yazılır, diğer sütunlar değiştirilmez.
- Bütün ortamlar, hibritler ve başlıklar bulunmalı, hiç boş değer olmamalı. Aksi halde EvalAI dosyayı reddeder.
- Gönderim dönemi 15 Aralık 2026 - 15 Ocak 2027.

---

## 5. Hangi sütunlar 2026 tahmininde kullanılabilir?

Bir sütunu model girdisi yapmadan önce sorulacak soru: **"Bu bilgi, 2026 hasadından önce elimde olur mu?"** Olmayacaksa, sütun hedefi sızdırır (target leakage).

```mermaid
flowchart TD
    Q1{"Bu bilgi 2026 test<br/>dosyalarında var mı?"}
    Q1 -- "Hayır" --> X1["Kullanılamaz<br/>(ör. bitki boyu, çiçeklenme günü,<br/>tane nemi, hasat tarihi)"]
    Q1 -- "Evet" --> Q2{"Yeni bir yıl için<br/>anlamlı mı?"}
    Q2 -- "Hayır" --> X2["Atılır<br/>(ör. parsel no, blok, range, pass)"]
    Q2 -- "Evet" --> Q3{"Yeterince dolu ve<br/>standart mı?"}
    Q3 -- "Hayır" --> X3["Şimdilik kullanılmaz<br/>(ör. serbest metin notlar,<br/>mikro besinler)"]
    Q3 -- "Evet" --> OK["Model girdisi olabilir<br/>(genotip, hava, EC, toprak,<br/>lokasyon, ebeveynler)"]
```

| Grup | Sütunlar | Karar | Neden |
|---|---|---|---|
| Hedef | `Yield_Mg_ha` | Hedef | Tahmin edilen değer |
| Sezon içi ve hasat ölçümleri | `Stand_Count_plants`, `Pollen_DAP_days`, `Silk_DAP_days`, `Plant_Height_cm`, `Ear_Height_cm`, `Root_Lodging_plants`, `Stalk_Lodging_plants`, `Grain_Moisture`, `Twt_kg_m3`, `Date_Harvested` | **Sızıntı, atılır** | 2026 için bilinmiyor, verimle birlikte ölçülüyor |
| Deneme düzeni | `Replicate`, `Block`, `Plot`, `Range`, `Pass`, `Experiment`, `Plot_Area_ha`, `Hybrid_orig_name` | Atılır | Yeni bir yıl için bilgi taşımıyor |
| Anahtarlar | `Env`, `Hybrid`, `Year` | Birleştirme ve doğrulama bölmesi için | |
| Lokasyon ve ebeveynler | `Field_Location` (veya `Env`'den çıkarılan lokasyon), `Hybrid_Parent1`, `Hybrid_Parent2` | Kullanılabilir | 2026 için biliniyor |
| Genotip | 2,425 SNP | Kullanılabilir | Bütün test hibritleri için var |
| Hava | 16 hava değişkeni (ortam düzeyine özetlenerek) | Kullanılabilir | 2026 için var. Radyasyon boşluğuna dikkat |
| EC | 203 kovaryat | Kullanılabilir | 26 test ortamı için var |
| Toprak | Dolu olan toprak sütunları | Dikkatli kullanılabilir | Testte 27 ortamın sadece 14'ünde var |
| Metadata | `Treatment`, `Irrigated`, koordinatlar, ekim tarihi | Dikkatli kullanılabilir | Çok eksik ve standart değil |

---

## 6. Birleştirme tarifleri

### Projede kullandığımız akış

```mermaid
flowchart TD
    TR["Trait dosyası<br/>203,185 parsel"] --> D["Sızıntı ve düzen<br/>sütunlarını at"]
    D --> AVG["Tekrar parsellerin ortalamasını al<br/>(Env, Hybrid) başına bir satır"]
    AVG --> TAB["Modelleme tablosu<br/>128,597 satır"]
    WX["Hava (seasons_only)<br/>günlük"] --> SUM["Ortam başına özetle<br/>(ort. sıcaklık, toplam yağış,<br/>32 °C üstü gün sayısı...)"]
    SUM -- "Env ile birleştir" --> TAB
    EC["EC<br/>ortam başına 203 sütun"] -- "Env ile birleştir" --> TAB
    SO["Toprak<br/>ortam başına"] -- "Env ile birleştir (sol birleştirme)" --> TAB
    GE["Genotip<br/>hibrit başına 2,425 SNP"] --> PCA["Ortalama ile doldur → PCA<br/>(her fold'da sadece eğitim<br/>hibritleriyle fit edilir)"]
    PCA -- "Hybrid ile birleştir" --> TAB
    TAB --> M["Model"]
```

M2 baseline'larında sadece trait ve genotip kullanıldı. Hava, EC ve toprak M3'te eklenecek.

### pandas ile örnek

Aşağıdaki kod `data/` klasörünün bulunduğu proje kökünden çalıştırılmalı.

```python
import pandas as pd

D = "data/Training_Data/"
trait = pd.read_csv(D + "1_Training_Trait_Data_2014_2025.csv", low_memory=False)
meta = pd.read_csv(D + "2_Training_Meta_Data_2014_2025.csv")
soil = pd.read_csv(D + "3_Training_Soil_Data_2015_2025.csv")
wx = pd.read_csv(D + "4_Training_Weather_Data_2014_2025_seasons_only.csv")
ec = pd.read_csv(D + "6_Training_EC_Data_2014_2025.csv")
geno = pd.read_csv(D + "5_Genotype_Data_All_2014_2027_hybrids_2kSites_numeric.txt",
                   sep="\t", skiprows=1, index_col=0)

# 1) Parsel düzeyinden ortam-hibrit düzeyine: tekrarların ortalaması
eh = (trait.dropna(subset=["Yield_Mg_ha"])
           .groupby(["Env", "Hybrid"], as_index=False)["Yield_Mg_ha"].mean())

# 2) Günlük havayı ortam düzeyine özetle
wx_env = wx.groupby("Env").agg(T_mean=("T2M", "mean"),
                               precip_total=("PRECTOTCORR", "sum"),
                               hot_days=("T2M_MAX", lambda s: (s > 32).sum()))

# 3) Ortam düzeyindeki tabloları Env ile, genotipi Hybrid ile bağla
table = (eh.merge(wx_env, on="Env", how="left")
           .merge(ec, on="Env", how="left")
           .merge(soil[["Env", "1:1 Soil pH", "Organic Matter LOI %"]], on="Env", how="left")
           .merge(geno, left_on="Hybrid", right_index=True, how="left"))
```

`how="left"` kullanmak önemli: eşleşmeyen ortamlar ve hibritler tablodan düşmez, ilgili sütunları NA olur. Bu NA'lar daha sonra pipeline içinde doldurulmalı.

Not: Genotipi her satıra doğrudan eklemek 128,597 × 2,425 boyutunda büyük bir tablo yaratır. Pratikte önce genotipi PCA ile birkaç bileşene indirmek daha verimli.

---

## 7. Dikkat edilmesi gerekenler

| # | Konu | Ne yapmalı |
|---|---|---|
| 1 | **Tarih formatları farklı.** Trait, metadata ve toprakta `A/G/YY` metni (`5/17/14`), hava dosyasında `YYYYAAGG` tamsayısı (`20150415`). | `pd.to_datetime(s, format="%m/%d/%y")` ve `pd.to_datetime(s.astype(str), format="%Y%m%d")` |
| 2 | **Sayısal görünen bazı sütunlar metin okunuyor.** `%H Sat`, `%Na Sat` (`< 0.01`), `Pounds_Needed_Grain_Moisture` (`~10 lbs`), `Cardinal_Heading_Pass_1` (`north-south`). | `pd.to_numeric(..., errors="coerce")` ile çevir, metin değerleri ayrıca ele al |
| 3 | **Aynı kategori farklı yazılmış.** `Air planter` / `air planter`, `Conventional` / `conventional`, `Dry Land` / `Dryland`. | Kategorik metinleri küçük harfe çevirip normalize et |
| 4 | **Local check ve ticari hibritler.** Adları `P1/P2` formatında değil, genotipleri yok. Adında `/` olmayan hibritlerin parsellerinde verimin %74'ü NA. | Ebeveyn ve genotip öznitelikleri için ayrıca ele al veya çıkar |
| 5 | **Aynı hibrit birden fazla parselde.** Ortam-hibrit çiftlerinin %41'inde tekrar parseller var. | Yarışma ortam-hibrit başına tek değer istediği için ortalamasını al |
| 6 | **Mantıksız değerler.** `Twt_kg_m3` 1000'in üstünde veya 500'ün altında, `Grain_Moisture` %5'in altında, EC'de `SDR` ve `WaterTable` uç değerleri. | Sızıntı sütunları zaten atılıyor. EC için ölçekleme veya log dönüşümü |
| 7 | **Eksik ortamlar.** Toprak 97 eğitim ve 13 test ortamında, EC 36 eğitim ortamında ve `ONH3_2026`'da, hava 4 eğitim ortamında yok. Metadata'da `TXH4_2024` yok. | Sol birleştirme + pipeline içinde doldurma, gerekirse "veri yok" göstergesi |
| 8 | **2026 radyasyon boşluğu.** Üç radyasyon sütunu Ağustos sonu veya Eylül başından sonra boş. | Bu sütunları kullanma veya sadece Ağustos sonuna kadarki dönemi özetle |
| 9 | **`Env` her zaman `Field_Location_Year` değil.** `MOH1_1_2018` gibi istisnalar var. | Lokasyonu `Env`'in son `_` işaretinden önceki kısmı olarak al (`src/data.py` içindeki `location()` böyle yapıyor) |
| 10 | **Test hibritlerinin %76'sı eğitimde yok.** 489 test hibritinden 373'ü hiç görülmemiş. | Genotip ve ebeveyn bilgisi zorunlu. Doğrulamada görülmüş ve görülmemiş hibritleri ayrı raporla |
| 11 | **Veri lisansı.** 2026 paketinde lisans belirtilmemiş. | Repoyu gizli tut, ham veriyi teslim arşivine koyma |
