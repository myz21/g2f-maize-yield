# Veriyi 10 Dakikada Anlamak

Bu rehber veri setini **tek bir örnek üzerinden** anlatır. Her sütunu öğrenmeye gerek yok. Sonunda şunları bileceksiniz:

- Neyi tahmin ediyoruz?
- Hangi dosya ne işe yarıyor?
- Dosyalar birbirine nasıl bağlanıyor?

Bir sütunun tam anlamına bakmak gerekirse ayrıntılar [DATA_DICTIONARY.md](DATA_DICTIONARY.md) dosyasında.

---

## 1. Ne yapıyoruz? (tek cümle)

**Bir mısır çeşidini bir tarlaya eksek, hektar başına kaç ton mısır alırız?** Bunu tahmin ediyoruz.

## 2. Bilmeniz gereken üç kelime

| Kelime | Anlamı | Örnek |
|---|---|---|
| **Hibrit** | Mısır çeşidi. İki ebeveyn bitkinin çaprazı, adı `anne/baba` diye yazılır. | `B73/MO17` |
| **Ortam (Env)** | Bir tarla + bir yıl. Aynı tarla başka bir yılda başka bir ortamdır, çünkü hava değişir. | `IAH1_2015` = Iowa'daki 1 numaralı tarla, 2015 |
| **Verim** | Hektar başına alınan mısır, ton cinsinden. **Tahmin ettiğimiz şey bu.** | `17.2` |

Bütün veri seti, aslında şu sorunun cevaplarından oluşuyor: **"Bu hibrit, bu ortamda, kaç ton verdi?"**

---

## 3. Bir örneği baştan sona takip edelim

Örneğimiz: **`B73/MO17` hibriti, `IAH1_2015` ortamında** (Ames şehri, Iowa, 2015 yazı).

### Adım 1. Verim ne kadar? → Trait dosyası

`1_Training_Trait_Data_2014_2025.csv` dosyasında bu hibrit için **iki satır** var:

| Env | Hybrid | Replicate | Plot | Yield_Mg_ha |
|---|---|---|---|---|
| IAH1_2015 | B73/MO17 | 1 | 45 | 17.2 |
| IAH1_2015 | B73/MO17 | 2 | 608 | 19.5 |

**Neden iki satır?** Araştırmacılar aynı hibriti tarlanın iki farklı köşesine ekmiş (parsel 45 ve 608). Toprak her yerde aynı olmadığı için iki parselden farklı verim çıkmış.

**Biz ne yapıyoruz?** İkisinin ortalamasını alıyoruz: **18.4 ton/hektar**. Bu, "B73/MO17 IAH1_2015'te 18.4 verdi" demek. Tablomuzdaki tek bir satır bu.

Bu tarlada toplam 610 farklı hibrit denenmiş, ortalama verim 11.75. Yani B73/MO17 burada ortalamanın çok üstünde.

Bu dosyada bitki boyu, çiçeklenme günü gibi başka ölçümler de var. **Onları kullanmıyoruz**, sebebi Bölüm 5'te.

### Adım 2. Tarla nerede, nasıl yönetilmiş? → Metadata dosyası

`2_Training_Meta_Data_2014_2025.csv` dosyasında `IAH1_2015` için **bir satır** var:

| Env | City | Previous_Crop |
|---|---|---|
| IAH1_2015 | Ames | soybean |

Yani tarla Ames'te ve bir önceki yıl orada soya ekilmiş. Bu dosyada GPS koordinatları, sulama, notlar gibi bilgiler de var, ama çoğu eksik.

### Adım 3. Toprak nasıl? → Toprak dosyası

`3_Training_Soil_Data_2015_2025.csv` dosyasında `IAH1_2015` için **bir satır** var:

| Env | 1:1 Soil pH | Organic Matter LOI % |
|---|---|---|
| IAH1_2015 | 5.3 | 3.2 |

Toprak biraz asidik (pH 5.3), organik madde %3.2. Dosyada potasyum, fosfor gibi başka değerler de var.

### Adım 4. Hava nasıldı? → Hava dosyası

`4_Training_Weather_Data_2014_2025_seasons_only.csv` dosyasında `IAH1_2015` için **189 satır** var: ekimden hasada kadar **her gün için bir satır**. İlk üç gün:

| Env | Date | T2M (ort. sıcaklık °C) | T2M_MAX (en yüksek °C) | PRECTOTCORR (yağış mm) |
|---|---|---|---|---|
| IAH1_2015 | 20150418 | 16.3 | 21.2 | 10.8 |
| IAH1_2015 | 20150419 | 12.9 | 19.6 | 20.0 |
| IAH1_2015 | 20150420 | 7.4 | 12.4 | 0.1 |

189 satırı modele tek tek veremeyiz. **Ortam başına özetliyoruz:**

- Ortalama sıcaklık: **18.6 °C**
- Toplam yağış: **765 mm**
- 32 °C'yi geçen gün sayısı: **3**

### Adım 5. Hazır hesaplanmış çevre özetleri → EC dosyası

`6_Training_EC_Data_2014_2025.csv` dosyasında `IAH1_2015` için **bir satır, 203 sayı** var.

Bu sayılar ölçülmedi, **bir bilgisayar simülasyonuyla hesaplandı**. Simülasyon hava ve toprak verisini alıp "tipik bir mısır bu tarlada nasıl büyürdü" sorusunu cevaplıyor. Örneğin:

- Çiçeklenme döneminde 32 °C üstü gün sayısı: 1
- Simülasyonun tahmin ettiği verim: 11.1 ton/hektar

Kısacası: hava ve toprağın, bitkinin gözünden özetlenmiş hali.

### Adım 6. Hibritin genleri → Genotip dosyası

`5_Genotype_Data_..._numeric.txt` dosyasında `B73/MO17` için **bir satır, 2,425 sayı** var. Her sayı genomun bir noktasını gösteriyor:

```text
B73/MO17   0.5   1   1   1   1   0.5   ...   (2,425 sayı)
```

| Sayı | Anlamı |
|---|---|
| `1` | Bu noktada iki ebeveyn de aynı, yaygın geni taşıyor |
| `0.5` | Ebeveynler farklı genler taşıyor |
| `0` | İki ebeveyn de aynı, nadir geni taşıyor |

**Bu dosya neden önemli?** 2026'da tahmin edeceğimiz hibritlerin çoğu daha önce hiç ekilmemiş. Verimlerini bilmiyoruz, ama genlerini biliyoruz. Genleri benzeyen hibritlerin verimi de benzer olur, diye düşünüyoruz.

### Adım 7. 2026'da ne isteniyor? → Gönderim şablonu

`1_Submission_Template_2026.csv` dosyasında `B73/MO17` için **27 satır** var, 2026'daki her tarla için bir tane:

| Env | Hybrid | Yield_Mg_ha |
|---|---|---|
| COH1_2026 | B73/MO17 | *(boş, biz dolduracağız)* |
| DEH1_2026 | B73/MO17 | *(boş, biz dolduracağız)* |
| ... | ... | ... |

Toplam 9,489 satır var. Hepsinin verim sütununu doldurup EvalAI'ye yükleyeceğiz.

---

## 4. Dosyalar nasıl bağlanıyor?

Sadece **iki anahtar** var:

```mermaid
flowchart LR
    subgraph ENV_ANAHTARI["Env ile bağlananlar (tarla + yıl)"]
        M["Metadata<br/>tarla bilgisi"]
        S["Toprak"]
        W["Hava<br/>(günlük)"]
        E["EC<br/>(simülasyon)"]
    end
    T["Trait<br/>VERİM BURADA"]
    G["Genotip<br/>(hibritin genleri)"]
    ENV_ANAHTARI -- "Env" --> T
    G -- "Hybrid" --> T
```

- **`Env`** sütunu: tarla ve yılla ilgili her şeyi bağlar (metadata, toprak, hava, EC).
- **`Hybrid`** sütunu: hibritin genlerini bağlar.

Excel'deki DÜŞEYARA (VLOOKUP) gibi düşünün: trait tablosundaki her satır için `Env` değerine bakıp hava ve toprak bilgisini, `Hybrid` değerine bakıp genotipi getiriyoruz.

**Önemli:** Her ortamın her bilgisi yok. Örneğin 2014'te hiç toprak örneği alınmamış. Böyle durumlarda o hücreler boş kalıyor ve modelden önce dolduruluyor.

---

## 5. Hangi sütunları kullanmıyoruz ve neden?

Kural basit: **2026 hasadından önce bilmediğimiz hiçbir şeyi kullanamayız.**

| Kullanmadığımız | Neden |
|---|---|
| Bitki boyu, çiçeklenme günü, tane nemi, yatan bitki sayısı, hasat tarihi | Bunlar sezon içinde veya hasatta ölçülüyor. 2026 için bilinmiyor. Kullanırsak model "kopya çeker": eğitimde harika görünür ama 2026'da işe yaramaz. Buna **veri sızıntısı** denir. |
| Parsel no, blok, tekrar, range, pass | Tarladaki yerleşim bilgisi. Yeni bir yıl hakkında hiçbir şey söylemiyor. |
| Serbest metin notlar | Herkes farklı yazmış ("hail damage", "planter jammed"...). Sayıya çevrilemiyor. |

**Kullandıklarımız:** hibritin genleri, ebeveynleri, tarlanın yeri, hava, toprak ve EC.

---

## 6. En zor kısım ne?

2026'da tahmin edeceğimiz **489 hibritin 373'ü (%76) daha önce hiç ekilmemiş.** B73/MO17 kolay bir örnek, çünkü 299 ortamda denenmiş, geçmişi biliniyor. Ama çoğu hibrit için geçmiş yok, elimizde sadece genleri ve ebeveynleri var.

Bu yüzden projenin asıl sorusu şu: **Hiç görmediğimiz bir hibritin verimini genlerinden tahmin edebilir miyiz?**

---

## Özet

```mermaid
flowchart TD
    A["Trait dosyası<br/>parsel verimleri"] --> B["Aynı hibrit + aynı ortam<br/>parsellerinin ortalaması"]
    B --> C["Tablo: her satır bir<br/>hibrit + ortam + verim"]
    D["Hava, toprak, EC<br/>(Env ile)"] --> C
    F["Genotip<br/>(Hybrid ile)"] --> C
    C --> M["Model"]
    M --> P["2026 şablonundaki<br/>9,489 satırın verimi"]
```
