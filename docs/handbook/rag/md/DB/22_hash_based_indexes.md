---
course: DB
course_title: "Database Systems (CS 306)"
title: "Hash-Based Index'ler"
language: tr
source: DB/22_hash_based_indexes.md
covers:
  - "Static hashing ve uzun overflow chain problemi"
  - "Extendible hashing: directory, global depth, local depth, directory doubling (adım adım)"
  - "Neden least significant bit kullanılıyor (doubling = kopyalama)"
  - "Linear hashing: hash function ailesi $h_0, h_1, \\dots$, Next pointer'ı, round'lar (adım adım)"
  - "Extendible vs linear hashing karşılaştırması; PostgreSQL hash index ve hash join"
sections:
  - {line: 36, title: "Giriş"}
  - {line: 45, title: "Static Hashing"}
  - {line: 84, title: "Hash join (kısa not)"}
  - {line: 99, title: "Extendible Hashing"}
  - {line: 243, title: "Linear Hashing"}
  - {line: 386, title: "Özet"}
  - {line: 414, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 429, title: "Endüstride"}
  - {line: 456, title: "Quiz soruları ve çözümleri"}
  - {line: 565, title: "Kaynaklar"}
---

## Hash-Based Index'ler

**Bu bölümde:**

- Static hashing ve uzun overflow chain problemi
- Extendible hashing: directory, global depth, local depth, directory doubling (adım adım)
- Neden least significant bit kullanılıyor (doubling = kopyalama)
- Linear hashing: hash function ailesi $h_0, h_1, \dots$, Next pointer'ı, round'lar (adım adım)
- Extendible vs linear hashing karşılaştırması; PostgreSQL hash index ve hash join

### Giriş

- Her index'te olduğu gibi data entry $k^*$ için 3 alternatif var (data record / $\langle k, \text{rid} \rangle$
  / $\langle k, \text{rid listesi} \rangle$); seçim indexing tekniğinden bağımsız.
- Hash-based index'ler **equality selection** için en iyisi. **Range search desteklemez.**
    - Neden? Hash fonksiyonu sırayı bozar: 41 ile 42 birbirinden çok uzak bucket'lara düşebilir.
- Static ve dynamic hashing teknikleri var; aralarındaki trade-off, **ISAM vs B+ tree**'ye benzer
  (static = basit ama büyümeye uymuyor; dynamic = büyüdükçe kendini ayarlıyor).

### Static Hashing

- **Primary page sayısı sabit**, ardışık allocate edilir, asla de-allocate edilmez; gerekirse
  **overflow page** eklenir.
- Key'i $k$ olan data entry'nin bucket'ı:

$$
\text{bucket}(k) = h(k) \bmod N
$$

- $N$: bucket sayısı, $h$: hash function.

```text
             h(key) mod N
 key --> h --------------->  0   [primary page] -> [overflow] -> ...
                             1   [primary page]
                             2   [primary page] -> [overflow]
                            ...
                            N-1  [primary page]
```

- Bucket'lar data entry tutar.
- Hash function, record $r$'nin **search key** field'ı üzerinde çalışır ve değerleri
  $0 \dots N-1$ aralığına (düzgün) dağıtmalıdır.
- Genelde iyi çalışan basit bir aile:

$$
h(\text{key}) = a \cdot \text{key} + b
$$

- $a$ ve $b$ sabit; $h$'yi nasıl tune edeceğimiz hakkında çok şey biliniyor.
- Sorun: veri büyüdükçe **uzun overflow chain**'ler oluşur ve performans düşer (equality search
  artık 1 I/O değil, zincir uzunluğu kadar I/O).
- Çözüm: **dynamic** teknikler → **Extendible Hashing** ve **Linear Hashing**.

Bunu şöyle düşün: static hashing, sabit sayıda çekmecesi olan bir dosya dolabı. Evrak çoğaldıkça
çekmecelerin arkasına kutular (overflow) eklersin; bir evrakı bulmak için önce çekmeceyi, sonra
kutuları tek tek açarsın.

### Hash join (kısa not)

- Slaytta MySQL'in hash join implementasyonuna link var (MySQL 8.0.18'den itibaren equi-join'lerde
  hash join kullanır).
- Fikir: küçük tabloyu join key üzerinden RAM'de bir hash table'a koy (**build**), büyük tabloyu
  tarayıp her tuple'ın key'ini hash'leyip eşleşeni bul (**probe**). Nested loop join'deki
  "her tuple için tüm tabloyu tara" maliyeti, kabaca "iki tabloyu birer kez oku"ya iner.

```text
build:  for each tuple i in ITEMS (küçük tablo): H[hash(i.id)].append(i)
probe:  for each tuple p in PURCHASES: for i in H[hash(p.id)]: if i.id == p.id: yield <i, p>
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### Extendible Hashing

**Durum:** bir bucket (primary page) doldu. Neden bütün file'ı bucket sayısını ikiye katlayarak
yeniden organize etmiyoruz?

- Çünkü bütün page'leri okuyup yazmak **çok pahalı**.

**Fikir:**

- Bucket'lara pointer tutan bir **directory** kullan.
- Bucket sayısını **directory'yi ikiye katlayarak** iki katına çıkar; ama sadece **taşan bucket'ı
  split et**.
- Directory, file'dan çok daha küçük → onu ikiye katlamak çok daha ucuz. Sadece **bir** data
  entry page'i split olur. **Overflow page yok!** (Duplicate'ler hariç, aşağıya bak.)
- İşin hilesi hash function'ın nasıl ayarlandığında: kaç bit'e baktığımızı değiştiriyoruz.

Bunu şöyle düşün: bir apartmanın girişinde posta kutusu panosu (directory) var. Bir daire (bucket)
dolunca bütün binayı yıkıp yeniden yapmıyorsun; sadece o daireyi ikiye bölüyorsun ve gerekirse
panodaki etiket sayısını ikiye katlıyorsun (pano küçük, çoğaltmak ucuz).

#### Tanımlar

- **Global depth** (directory'nin): bir entry'nin hangi bucket'a ait olduğunu söylemek için gereken
  **maksimum** bit sayısı. Directory boyutu $= 2^{\text{global depth}}$.
- **Local depth** (bir bucket'ın): bir entry'nin **bu** bucket'a ait olup olmadığına karar vermek
  için kullanılan bit sayısı. Her zaman $\text{local depth} \leq \text{global depth}$.
- Bir bucket'ı gösteren directory slot sayısı $= 2^{\text{global depth} - \text{local depth}}$.
- Bucket bulmak: $h(r)$'nin **son global depth kadar bit**'ine bak (least significant bits).
  Notasyon: $r$'yi $h(r)$ ile gösteriyoruz.

#### Örnek (bucket kapasitesi 4)

Directory 4 elemanlı (global depth 2):

| Directory | Local depth | Bucket | İçerik |
|---|---|---|---|
| 00 | 2 | A | 4\*, 12\*, 32\*, 16\* |
| 01 | 2 | B | 1\*, 5\*, 21\*, 13\* |
| 10 | 2 | C | 10\* |
| 11 | 2 | D | 15\*, 7\*, 19\* |

- $h(r) = 5 = 101_2$ → son 2 bit **01** → bucket B.

**Insert kuralı:**

1. Bucket'ı bul (son global depth bit).
2. Yer varsa koy, bitti.
3. Bucket doluysa **split** et (yeni page allocate et, entry'leri bir bit daha fazlasına bakarak
   yeniden dağıt; local depth 1 artar).
4. **Gerekirse** directory'yi ikiye katla. Split her zaman doubling gerektirmez; karar,
   split olan bucket'ın local depth'i ile global depth karşılaştırılarak verilir:
    - $\text{local depth} < \text{global depth}$ → directory'ye dokunma, sadece bucket'ı böl ve o
      bucket'ı gösteren slot'ların yarısını yeni bucket'a yönlendir.
    - $\text{local depth} = \text{global depth}$ → split sonrası local depth > global depth olur →
      **directory doubling** gerekir.

```text
EXT-INSERT(r):
    b = dir[ h(r) & (2^GD - 1) ]                # son GD bit
    if b not full: add r to b; return
    if b.LD == GD:                              # doubling gerekiyor
        dir = dir + copy(dir); GD = GD + 1      # LSB sayesinde sadece kopyala
    b.LD = b.LD + 1
    b2 = new bucket with LD = b.LD              # "split image"
    move entries of b whose bit (b.LD-1) is 1 into b2
    redirect half of the dir slots pointing to b (those with that bit = 1) to b2
    EXT-INSERT(r)                               # hâlâ doluysa tekrar split
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (R&G Ch. 11 algoritmasının özeti).

#### Örnek: $h(r) = 20$ insert (doubling'e yol açar)

- $20 = 10100_2$ → son 2 bit **00** → bucket A. A dolu (4\*, 12\*, 32\*, 16\*).
- A'nın local depth'i 2 = global depth 2 → **doubling gerekli**.

**Adım 1 — A'yı son 3 bite göre böl:**

| Entry | Binary | Son 3 bit | Gider |
|---|---|---|---|
| 32 | 100000 | 000 | A |
| 16 | 10000 | 000 | A |
| 4 | 100 | 100 | A2 |
| 12 | 1100 | 100 | A2 |
| 20 | 10100 | 100 | A2 |

- A: [32\*, 16\*], local depth 3. A2 (**split image** of A): [4\*, 12\*, 20\*], local depth 3.

**Adım 2 — directory doubling:** global depth 3, 8 slot. Eski directory kopyalanır, sonra 100
slot'u A2'ye düzeltilir.

| Directory | Bucket | Local depth | İçerik |
|---|---|---|---|
| 000 | A | 3 | 32\*, 16\* |
| 001 | B | 2 | 1\*, 5\*, 21\*, 13\* |
| 010 | C | 2 | 10\* |
| 011 | D | 2 | 15\*, 7\*, 19\* |
| 100 | A2 | 3 | 4\*, 12\*, 20\* |
| 101 | B | 2 | (001 ile aynı bucket) |
| 110 | C | 2 | (010 ile aynı bucket) |
| 111 | D | 2 | (011 ile aynı bucket) |

**Dikkat edilecek noktalar:**

- $20 = 10100_2$: son 2 bit (00), r'nin A ya da A2'de olduğunu söyler; **hangisi** olduğunu
  söylemek için son 3 bit gerekir.
- Bucket split ne zaman directory doubling'e yol açar?
    - Insert'ten önce bucket'ın local depth'i = global depth ise. Insert, local depth'i global
      depth'ten büyük yapar; directory **kopyalanarak** ikiye katlanır ve split image page'ine
      giden pointer "düzeltilir".

#### Neden least significant bit?

- Directory'yi ikiye katlamayı **kopyalama** ile yapabilmek için.
- Örnek: $6 = 110_2$.
    - Global depth 2'de 6 → slot **10**.
    - Global depth 3'e çıkınca 6 → slot **110**. Yeni directory = eski directory'nin iki kopyası
      alt alta: 010 ve 110 aynı bucket'ı gösterir (yeni yarı, eski yarının birebir kopyası).
- Most significant bit kullansaydın: eski slot 1 (`1`), yeni slot'lar `10` ve `11` olurdu; yani
  slot'lar **araya serpiştirilmiş** (interleave) olur, basit kopyalama yetmez.

```text
GD=2 (LSB)        GD=3 (LSB): eski directory + kopyası
00 -> A           000 -> A    100 -> A
01 -> B           001 -> B    101 -> B
10 -> C (6*)      010 -> C    110 -> C (6*)
11 -> D           011 -> D    111 -> D
```

#### Extendible hashing hakkında yorumlar

- Directory memory'ye sığıyorsa equality search **1 disk access**; sığmıyorsa **2**.
- Örnek: 100 MB file, kayıt başına 100 byte, 4 KB page:
    - $100\text{ MB} / 100\text{ B} = 1{,}000{,}000$ kayıt (data entry olarak).
    - Page başına $\approx 4000/100 = 40$ kayıt → $1{,}000{,}000 / 40 = 25{,}000$ page →
      **25,000 directory elemanı**. Directory'nin memory'ye sığma ihtimali yüksek.
- Directory **sıçramalarla** (spurts) büyür; hash değerlerinin dağılımı **skewed** ise directory
  çok büyüyebilir (tek bir yoğun bucket yüzünden bütün directory defalarca ikiye katlanır).
- **Aynı hash değerine sahip çok sayıda entry sorun çıkarır:** split ne kadar bit eklerse eklesin
  onları ayıramaz → bu durumda **overflow page gerekir**.
- **Delete:** bir data entry'nin silinmesi bucket'ı boşaltırsa, bucket split image'ı ile
  **merge** edilebilir. Her directory elemanı, split image'ı ile aynı bucket'ı gösteriyorsa
  directory **yarıya** indirilebilir.

### Linear Hashing

- Extendible hashing'e alternatif başka bir dynamic hashing yöntemi (Litwin, 1980).
- Uzun overflow chain problemini **directory kullanmadan** çözer ve **duplicate'leri** rahatça
  idare eder.
- **Fikir:** bir hash function **ailesi** kullan: $h_0, h_1, h_2, \dots$

$$
h_i(\text{key}) = h(\text{key}) \bmod (2^i N)
$$

- $N$: başlangıçtaki bucket sayısı, $h$: herhangi bir hash function.
- $N = 2^{d_0}$ ise $h_i$, $h$'yi uygulayıp **son $d_i$ bit**'e bakmak demek; $d_i = d_0 + i$.
- $h_{i+1}$, $h_i$'nin aralığını ikiye katlar (directory doubling'e benzer).

#### Nasıl çalışıyor?

- Directory yerine **overflow page** kullanılır ve split edilecek bucket **round-robin** seçilir.
- Split işlemi **round**'lar hâlinde ilerler.
    - $N_R$: round $R$'nin başında var olan bucket sayısı ($N_R = 2^{\text{Level}} N$).
    - Round, $N_R$ bucket'ın hepsi split olunca biter.
    - **Next**: sıradaki split edilecek bucket. 0'dan Next−1'e kadar olan bucket'lar bu round'da
      split oldu; Next'ten $N_R - 1$'e kadar olanlar henüz split olmadı.
    - Bu round'da split ile oluşturulan bucket'lar: **split image** bucket'ları ($N_R$ ve sonrası).
- Şu anki round numarası: **Level**.

```text
 bucket 0       \
   ...           >  bu round'da split edilmiş: h_{Level+1} ile karar ver
 bucket Next-1  /
 bucket Next    <-  sıradaki split edilecek
   ...           >  henüz split edilmemiş: h_Level yeterli
 bucket N_R - 1 /
 bucket N_R     \
   ...           >  "split image" bucket'ları (bu round'da oluştu)
```

**Search:** data entry $r$'nin bucket'ını bulmak için $h_{\text{Level}}(r)$'yi hesapla:

- $h_{\text{Level}}(r)$, **Next ile $N_R - 1$** aralığındaysa → $r$ oradadır.
- Değilse (yani $< \text{Next}$, bucket zaten split olmuş) → $r$ ya $h_{\text{Level}}(r)$ bucket'ında
  ya da $h_{\text{Level}}(r) + N_R$ bucket'ında; hangisi olduğunu bulmak için
  $h_{\text{Level}+1}(r)$'yi uygula.

**Insert:**

1. Bucket'ı $h_{\text{Level}}$ / $h_{\text{Level}+1}$ ile bul.
2. Bucket **doluysa**:
    - Overflow page ekle ve data entry'yi koy.
    - (Belki) **Next** bucket'ını split et ve Next'i 1 artır.
3. Split'i tetiklemek için herhangi bir kriter seçilebilir (en yaygını: **bir overflow page
   oluştuğunda**; derste ve quizlerde bu kriter kullanılıyor).
4. Next $= N_R$ olunca round biter: $\text{Level} \leftarrow \text{Level} + 1$, $\text{Next} \leftarrow 0$.

- Bucket'lar round-robin split edildiği için **uzun overflow chain'ler oluşmaz**: taşan bucket'ın
  sırası er geç gelir.
- Extendible hashing'deki directory doubling'e benziyor; hash function değiştirme işi, bakılan
  bit sayısının artmasında **örtük** olarak var.

```text
LH-INSERT(r):
    b = h_Level(r)
    if b < Next: b = h_{Level+1}(r)             # bucket zaten split olmuş
    if bucket b full:
        add r to an overflow page of b
        SPLIT(Next)                              # trigger: overflow page oluştu
        Next = Next + 1
        if Next == N * 2^Level: Level = Level + 1; Next = 0
    else: add r to b

SPLIT(s):  # bucket s ve overflow'larındaki entry'leri h_{Level+1} ile s ve s + N*2^Level'e dağıt
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (R&G Ch. 11 algoritmasının özeti).

Bunu şöyle düşün: bir lokantada masalar sırayla genişletiliyor. Hangi masa kalabalıklaşırsa
kalabalıklaşsın, garson sıradaki masayı (Next) ikiye bölüyor; kalabalık masa da kendi sırası gelene
kadar yanına sandalye (overflow) ekliyor. Herkesin sırası geldiği için hiçbir masada sandalye kuyruğu
sonsuza uzamıyor.

#### Örnek: Level = 0, N = 4 (bucket kapasitesi 4)

Başlangıç ($h_1$ sütunu sadece açıklama için; dosyada saklanmıyor):

| $h_1$ | $h_0$ | Primary page | Overflow |
|---|---|---|---|
| 000 | 00 | 32\*, 44\*, 36\* | |
| 001 | 01 | 9\*, 25\*, 5\* | |
| 010 | 10 | 14\*, 18\*, 10\*, 30\* | |
| 011 | 11 | 31\*, 35\*, 7\*, 11\* | |

Next = 0.

**Insert 43\*:** $43 = 101011_2$ → $h_0(43) = 11$ → bucket 11 dolu → overflow page [43\*] →
split tetiklenir → **Next = 0** bucket'ı (00) $h_1$ ile dağıtılır:

- $32 \bmod 8 = 0$ → 000; $44 \bmod 8 = 4$ → 100; $36 \bmod 8 = 4$ → 100.

| $h_1$ | $h_0$ | Primary page | Overflow |
|---|---|---|---|
| 000 | 00 | 32\* | |
| 001 | 01 | 9\*, 25\*, 5\* | |
| 010 | 10 | 14\*, 18\*, 10\*, 30\* | |
| 011 | 11 | 31\*, 35\*, 7\*, 11\* | 43\* |
| 100 | 00 | 44\*, 36\* | |

Next = 1, Level = 0.

- Dikkat: taşan bucket 11 olduğu hâlde split edilen bucket **00** (Next'in gösterdiği). 11'in
  overflow'u, sırası gelince temizlenecek.

#### Örnek: round sonu

37, 29, 22, 66, 34 eklendikten sonra durum (Level = 0, Next = 3):

| $h_1$ | Primary page | Overflow |
|---|---|---|
| 000 | 32\* | |
| 001 | 9\*, 25\* | |
| 010 | 66\*, 18\*, 10\*, 34\* | |
| 011 | 31\*, 35\*, 7\*, 11\* | 43\* |
| 100 | 44\*, 36\* | |
| 101 | 5\*, 37\*, 29\* | |
| 110 | 14\*, 30\*, 22\* | |

**Insert 50\*:** $50 = 110010_2$ → $h_0(50) = 10 = 2 < \text{Next} = 3$ → $h_1(50) = 010$ →
bucket 010 dolu → overflow [50\*] → split **Next = 3** (bucket 011, overflow'uyla birlikte):

- $31 \bmod 8 = 7$, $35 \bmod 8 = 3$, $7 \bmod 8 = 7$, $11 \bmod 8 = 3$, $43 \bmod 8 = 3$.
- 011: [35\*, 11\*, 43\*], 111: [31\*, 7\*]. 43\*'ün overflow'u da böylece eridi.
- Next = 4 = $N_R$ → **round bitti**: Level = 1, Next = 0.

| $h_1$ | Primary page | Overflow |
|---|---|---|
| 000 | 32\* | |
| 001 | 9\*, 25\* | |
| 010 | 66\*, 18\*, 10\*, 34\* | 50\* |
| 011 | 43\*, 35\*, 11\* | |
| 100 | 44\*, 36\* | |
| 101 | 5\*, 37\*, 29\* | |
| 110 | 14\*, 30\*, 22\* | |
| 111 | 31\*, 7\* | |

### Özet

- Hash-based index'ler: equality search için en iyisi, range search desteklemez.
- Static hashing uzun overflow chain'lere yol açabilir.
- **Extendible hashing**, yeni bir data entry eklenecek bucket dolunca o bucket'ı split ederek
  overflow page'den kaçınır (duplicate'ler overflow page gerektirebilir).
    - Bucket'ları takip eden directory periyodik olarak ikiye katlanır.
    - Skewed veride büyüyebilir; memory'ye sığmazsa ek I/O.
- **Linear hashing**, bucket'ları round-robin split ederek ve overflow page kullanarak directory'den
  kaçınır.
    - Overflow chain'lerin uzun olma ihtimali düşük.
    - Duplicate'ler kolayca idare edilir.
    - Space utilization extendible hashing'den düşük olabilir, çünkü split'ler "yoğun" veri
      bölgelerine odaklanmıyor.
    - Split tetikleme kriteri tune edilerek biraz daha uzun zincir ↔ daha iyi space utilization
      arasında denge kurulabilir.
- Hash-based index'ler için **skewed** dağılım: data entry'lerin **hash değerlerinin** düzgün
  dağılmadığı durum (key değerlerinin değil).

| | Static | Extendible | Linear |
|---|---|---|---|
| Bucket sayısı | Sabit | Dinamik (taşan bucket split) | Dinamik (round-robin split) |
| Directory | Yok | Var ($2^{GD}$) | Yok |
| Overflow page | Uzun zincirler | Sadece duplicate/aynı hash | Var ama kısa |
| Equality search I/O | 1 + zincir | 1 (directory RAM'de) / 2 | ≈ 1 + kısa zincir |
| Skewed veri | Zincir uzar | Directory şişer | Split yanlış bucket'a düşebilir, zincir oluşur |
| Range search | Yok | Yok | Yok |

### Sık yapılan hatalar / sınav tuzakları

- Extendible hashing'de **her** split'te directory'yi ikiye katlamak. Sadece
  $\text{local depth} = \text{global depth}$ iken katlanır.
- "Extendible hashing'de asla overflow page olmaz" demek: aynı hash değerine sahip entry'ler bir
  page'e sığmıyorsa olur.
- Most significant bit'e bakmak. Bu derste (ve R&G'de) **least significant bit** kullanılıyor.
- Doubling'den sonra split image'a giden pointer dışındaki slot'ları değiştirmek: diğer slot'lar
  eski bucket'larını göstermeye devam eder.
- Linear hashing'de **taşan** bucket'ı split etmek. Split edilen bucket **Next**'in gösterdiği
  bucket'tır; taşan bucket overflow page alır.
- Linear hashing'de $h_{\text{Level}}(r) < \text{Next}$ olduğunda $h_{\text{Level}+1}$'e geçmeyi
  unutmak.
- Round sonunda Level'ı artırıp Next'i 0'a çekmeyi unutmak.

### Endüstride

- PostgreSQL'de hash index:

```sql
CREATE INDEX name ON table USING HASH (column);
```

> Kaynak: [11.2. Index Types](https://www.postgresql.org/docs/current/indexes-types.html) — PostgreSQL 19 Documentation (sözdizimi şablonu; `name`, `table`, `column` yer tutucu)

- Dokümana göre PostgreSQL hash index'leri kolonun değerinden türetilen **32-bit hash kodu** saklar,
  bu yüzden sadece basit **eşitlik** karşılaştırmasını (`=`) destekler; range içeren `WHERE`
  koşulları hash index'ten yararlanamaz.
- PostgreSQL hash index'inde dört tip page var: meta page (page 0), **primary bucket page**'ler,
  **overflow page**'ler ve boşalan overflow page'leri izleyen bitmap page'ler. Index büyüdükçe
  bucket sayısı **artımlı** (incremental) genişler: yeni bir bucket eklendiğinde **tam olarak bir**
  mevcut bucket split edilir. Bu, linear hashing'in "her seferinde bir bucket" fikrine çok yakın.
  ([Hash Indexes](https://www.postgresql.org/docs/current/hash-index.html))
- Pratikte çoğu zaman B-tree tercih edilir (hem `=` hem range, hem `ORDER BY`); hash index ancak
  çok uzun key'lerde (ör. URL) eşitlik araması için ve sadece `=` gerekiyorsa anlamlı.
- **Hash join** her büyük DBMS'te (PostgreSQL, MySQL 8.0.18+, Oracle, SQL Server, Spark) equi-join
  için temel algoritma; build tarafı `work_mem`'e sığmazsa partition'lara bölünerek disk'e taşar
  (grace hash join).
- Dağıtık sistemlerde (Kafka partition'ları, Spark shuffle, sharding) "hash(key) mod N" kalıbı
  aynen kullanılır; N değişince her şeyin yer değiştirmemesi için consistent hashing gibi
  teknikler var, ki bunlar extendible/linear hashing'le aynı derdi çözüyor.

### Quiz soruları ve çözümleri

**Quiz 17 — Q1.** Static hashing ne zaman uygun, ne zaman dynamic hash index gerekir?

- **Static:** veri boyutu yaklaşık **sabit** ve biliniyorsa (az insert/delete), bucket sayısı baştan
  doğru seçilebilir; directory ya da split yükü yok, equality search 1 I/O.
- **Dynamic:** veri büyüyor/küçülüyorsa. Static'te uzun overflow chain'ler oluşur ve arama
  yavaşlar; dynamic yöntemler bucket sayısını veriye göre ayarlar. (Kâğıttaki "dynamic index'lerin
  overhead'i var" notu doğru; bedeli directory/split maliyeti.)

**Quiz 17 — Q2.** Yukarıdaki extendible hashing örneği (global depth 2; A: 4\*,12\*,32\*,16\*;
B: 1\*,5\*,21\*,13\*; C: 10\*; D: 15\*,7\*,19\*).

- (a) Global depth ne işe yarar? Bir entry'nin bucket'ını bulmak için hash değerinin **kaç
  son bit**'ine bakılacağını söyler.
- (b) Global depth ile directory boyutu ilişkisi: $\text{directory boyutu} = 2^{\text{global depth}}$.
- (c) Hash değeri 6 insert: $6 = 110_2$ → son 2 bit **10** → bucket C → yer var → C: [10\*, 6\*].
- (d) Extendible hashing'de overflow bucket olabilir mi?
    - Normalde hayır: dolan bucket split edilir.
    - **Ama** aynı hash değerine sahip entry'ler bir bucket'a sığmayacak kadar çoksa, ne kadar bit
      eklenirse eklensin ayrılamaz → **overflow page gerekir**. (Kâğıttaki düz "No" eksik.)
- (e) Bucket doluysa ve entry eklenecekse?
    - Bucket'ın local depth'i < global depth ise: **sadece bucket'ı split et** (directory aynı).
    - Local depth = global depth ise: önce **directory'yi ikiye katla**, sonra bucket'ı split et.
    - (Kâğıttaki "önce double, sonra split" sadece ikinci durum için doğru.)

**Quiz 17 — Q3.** Q2'deki yapıya hash değeri 20 insert. Yukarıdaki "$h(r) = 20$ insert" örneğinin
aynısı:

- 20 → son 2 bit 00 → A dolu, LD = GD = 2 → directory doubling (GD = 3).
- A: [32\*, 16\*] (000), A2: [4\*, 12\*, 20\*] (100), ikisi de local depth 3.
- B, C, D local depth 2'de kalır; her biri iki slot tarafından gösterilir.
- Kâğıttaki çizimde split edilen bucket boş bırakılmış; **32\* ve 16\* orada kalmalı** (son 3
  bitleri 000).

**Quiz 17 — Q4.** Linear hashing (Level = 0, N = 4, Next = 0, bucket kapasitesi 4; 00: 32,44,36;
01: 9,25,5; 10: 14,18,10,30; 11: 31,35,7,11), hash değeri 15 insert:

- $h_0(15) = 15 \bmod 4 = 3$ → bucket 11 → dolu → overflow page [15\*].
- Overflow oluştu → **Next = 0** bucket'ı split: $h_1$: 32 → 000, 44 → 100, 36 → 100.
- Sonuç: 000: [32\*], 001: [9\*, 25\*, 5\*], 010: [14\*, 18\*, 10\*, 30\*],
  011: [31\*, 35\*, 7\*, 11\*] → [15\*], 100: [44\*, 36\*]. Next = 1.
- Kâğıttaki çözüm doğru ([44 | 36] split image, 15 overflow'da).

**Quiz 17 — Q5.** Linear hashing'de split ne zaman tetiklenir ve hangi bucket split edilir?

- (Derste kullanılan kriterle) bir insert **overflow page oluşturduğunda** split tetiklenir.
- Split edilen bucket **Next**'in gösterdiği bucket'tır (taşan bucket değil). Sonra Next++.

**Quiz 17 — Q6.** Extendible vs linear hashing avantaj/dezavantaj:

| | Extendible | Linear |
|---|---|---|
| Avantaj | Overflow page (neredeyse) yok; directory RAM'deyse equality search 1 I/O; split tam taşan bucket'ta → iyi space utilization | Directory yok (directory overhead'i ve doubling yok); duplicate'leri kolay idare eder; büyüme düzgün, adım adım |
| Dezavantaj | Directory overhead'i; skewed veride directory çok büyür, RAM'e sığmazsa ek I/O; duplicate'ler yine overflow ister | Overflow page'ler (kısa da olsa) var; split taşan bucket'ta olmadığı için space utilization daha düşük olabilir |

**Quiz 16 — Q3.** Key'ler ve binary gösterimleri: $255 = 1111\,1111$, $200 = 1100\,1000$,
$205 = 1100\,1101$, $132 = 1000\,0100$, $1 = 0000\,0001$. Bucket kapasitesi 2, hash = identity,
yapı boş başlıyor; extendible hashing ile sırayla ekle.

Başlangıç: global depth 0, tek bucket A (local depth 0).

1. **255:** A: [255].
2. **200:** A: [255, 200].
3. **205:** A dolu, LD = GD = 0 → doubling, GD = 1. A'yı son 1 bite göre böl:
    - 255 → 1, 200 → 0, 205 → 1.
    - Slot 0 → A: [200] (LD 1); slot 1 → B: [255, 205] (LD 1).
4. **132:** son bit 0 → A: [200, 132].
5. **1:** son bit 1 → B dolu, LD = GD = 1 → doubling, GD = 2. B'yi son 2 bite göre böl:
    - 255 → **11**, 205 → **01**, 1 → **01**.
    - B: [205, 1] (slot 01, LD 2); B2: [255] (slot 11, LD 2).

Son durum:

| Directory (GD = 2) | Bucket | Local depth | İçerik |
|---|---|---|---|
| 00 | A | 1 | 200, 132 |
| 01 | B | 2 | 205, 1 |
| 10 | A | 1 | (00 ile aynı bucket) |
| 11 | B2 | 2 | 255 |

- Kontrol: $200 = \dots 00$, $132 = \dots 00$ → ikisi de A'da; 10 slot'u da A'yı gösteriyor
  (A'nın local depth'i 1).

> Not: başlangıçta global depth 1 ve iki boş bucket ile başlanırsa da aynı son yapıya ulaşılır.

**Quiz 16 — Q4.** Linear hashing (Level = 0, N = 4, Next = 0, bucket kapasitesi 4;
00: 32,44,36; 01: 9,25,5; 10: 14,18,10,30; 11: 31,35,7,11). Hash değerleri 4, 8, 3'ü ekle.

1. **Insert 4:** $h_0(4) = 0$ → bucket 00: [32\*, 44\*, 36\*, 4\*] → sığdı (kapasite 4), split yok.
2. **Insert 8:** $h_0(8) = 0$ → bucket 00 dolu → overflow [8\*] → split **Next = 0**:
    - $h_1$: $32 \bmod 8 = 0$, $44 \bmod 8 = 4$, $36 \bmod 8 = 4$, $4 \bmod 8 = 4$, $8 \bmod 8 = 0$.
    - 000: [32\*, 8\*] (overflow eridi), 100: [44\*, 36\*, 4\*]. Next = 1.
3. **Insert 3:** $h_0(3) = 3 \geq \text{Next}$ → bucket 11 → dolu → overflow [3\*] → split
   **Next = 1** (bucket 01):
    - $h_1$: $9 \bmod 8 = 1$, $25 \bmod 8 = 1$, $5 \bmod 8 = 5$.
    - 001: [9\*, 25\*], 101: [5\*]. Next = 2.

Son durum (Level = 0, Next = 2):

| $h_1$ | Primary page | Overflow |
|---|---|---|
| 000 | 32\*, 8\* | |
| 001 | 9\*, 25\* | |
| 010 | 14\*, 18\*, 10\*, 30\* | |
| 011 | 31\*, 35\*, 7\*, 11\* | 3\* |
| 100 | 44\*, 36\*, 4\* | |
| 101 | 5\* | |

### Kaynaklar

- Ramakrishnan, R. & Gehrke, J. (2003). *Database Management Systems* (3rd ed.). McGraw-Hill.
  Ch. 11 (Hash-Based Indexing). [Kitabın resmî sayfası](https://pages.cs.wisc.edu/~dbbook/)
- Fagin, R., Nievergelt, J., Pippenger, N. & Strong, H. R. (1979). Extendible Hashing — A Fast
  Access Method for Dynamic Files. *ACM TODS*, 4(3), 315–344.
  [doi:10.1145/320083.320092](https://doi.org/10.1145/320083.320092)
- Litwin, W. (1980). Linear Hashing: A New Tool for File and Table Addressing. *Proc. VLDB 1980*,
  212–223. [VLDB arşivi](https://www.vldb.org/conf/1980/P212.PDF)
- PostgreSQL Global Development Group. *PostgreSQL 19 Documentation*:
  [Index Types](https://www.postgresql.org/docs/current/indexes-types.html),
  [Hash Indexes](https://www.postgresql.org/docs/current/hash-index.html).
