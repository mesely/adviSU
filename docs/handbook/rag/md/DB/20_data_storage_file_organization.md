---
course: DB
course_title: "Database Systems (CS 306)"
title: "Data Storage, File Organization ve Index'e Giriş"
language: tr
source: DB/20_data_storage_file_organization.md
covers:
  - "DBMS veriyi neden disk'te tutar, RAM ile HDD/SSD farkı ve storage hierarchy"
  - "Disk'in yapısı (platter, track, sector, cylinder) ve bir disk block'a erişim maliyeti"
  - "Relation → file → page (disk block) zinciri, disk space manager ve buffer pool"
  - "Heap file, sorted file, hashed file ve bunların I/O maliyet tablosu ($B$, $R$, $D$ modeli)"
  - "Nested loop join'in I/O maliyeti (join'lere giriş)"
  - "Index nedir, search key nedir, data entry $k^*$ için üç alternatif"
sections:
  - {line: 45, title: "Neden secondary storage?"}
  - {line: 74, title: "HDD'nin yapısı"}
  - {line: 123, title: "Relation'dan file'a, file'dan disk block'a"}
  - {line: 152, title: "Buffer Management"}
  - {line: 179, title: "Heap file (list olarak implementasyon)"}
  - {line: 198, title: "Join'lerin implementasyonu — Part I (Nested Loop Join)"}
  - {line: 245, title: "Alternatif file organizasyonları"}
  - {line: 262, title: "Performans analizi için cost model"}
  - {line: 325, title: "Index: genel fikir"}
  - {line: 360, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 370, title: "Endüstride"}
  - {line: 407, title: "Quiz soruları ve çözümleri"}
  - {line: 444, title: "Kaynaklar"}
---

## Data Storage, File Organization ve Index'e Giriş

**Bu bölümde:**

- DBMS veriyi neden disk'te tutar, RAM ile HDD/SSD farkı ve storage hierarchy
- Disk'in yapısı (platter, track, sector, cylinder) ve bir disk block'a erişim maliyeti
- Relation → file → page (disk block) zinciri, disk space manager ve buffer pool
- Heap file, sorted file, hashed file ve bunların I/O maliyet tablosu ($B$, $R$, $D$ modeli)
- Nested loop join'in I/O maliyeti (join'lere giriş)
- Index nedir, search key nedir, data entry $k^*$ için üç alternatif

> Bu bölümden itibaren ders, Ramakrishnan & Gehrke'nin "Database Management Systems" kitabını izliyor
> (storage/index slaytları kitabın slaytlarının uyarlaması; hash slaytının başlığında "Chapter 10",
> recovery slaytının başında "These are mostly the slides of your textbook!" yazıyor).

### Neden secondary storage?

- DBMS bilgiyi **secondary storage**'da tutar: HDD (Hard Disk Drive) ya da SSD (Solid State Drive).
- Performansı belirleyen iki temel operasyon var:
    - **READ:** veriyi disk'ten main memory'ye (RAM) taşımak.
    - **WRITE:** veriyi RAM'den disk'e taşımak.
- İkisi de in-memory işlemlere göre çok pahalı (high-cost). O yüzden bütün DBMS tasarımı "disk'e
  mümkün olduğunca az git" fikri üzerine kurulu.
- Bunu şöyle düşün: RAM masanın üstü, disk ise binanın bodrumundaki arşiv. Masada duran kâğıda
  anında bakarsın; arşivden dosya getirmek için aşağı inip çıkman gerekir. İyi bir çalışan
  arşive kaç kere indiğini sayar ve bunu azaltmaya çalışır. DBMS de I/O sayısını sayar.

#### RAM vs HDD/SSD

| | RAM (primary storage) | HDD / SSD (secondary storage) |
|---|---|---|
| Maliyet | Byte başına pahalı | Ucuz |
| Kapasite | Order of magnitude daha az | Çok daha fazla |
| Kalıcılık | **Volatile** (elektrik gidince veri gider) | Kalıcı (permanent) |
| Erişim hızı | Çok hızlı | Yavaş (özellikle HDD) |

- Biz kalıcı depolama istiyoruz; o yüzden veritabanının asıl kopyası disk'te durur.

#### Storage hierarchy

- **Main memory (RAM):** şu anda kullanılan veri.
- **HDD/SSD:** asıl veritabanı (secondary storage).
- **Tape:** verinin eski versiyonlarını arşivlemek için (tertiary storage).

### HDD'nin yapısı

- Büyük hacimli depolama için tercih edilen secondary storage cihazı.
- Tape'e göre ana avantajı: **random access** (tape'te sadece sequential access var).
- Veri **disk block** ya da **page** denen birimler hâlinde okunur/yazılır.
- RAM'den farklı olarak bir page'i getirme süresi, o page'in disk üzerindeki **konumuna** bağlıdır.
  Bu yüzden page'lerin disk'teki göreli yerleşimi DBMS performansını ciddi etkiler.

Parçalar:

- **Platter:** dönen plaklar (örn. 7200 rpm).
- **Arm + head:** kol ileri geri hareket eder, head istenen konuma gelir ve oradaki veriyi okur.
  Aynı anda sadece **bir** head okur/yazar.
- **Track:** kol ayrık adımlarla (discrete steps) hareket eder; kol durduğunda her head'in altında
  kalan dairesel bölgeye track denir. (Slayttaki örnek: 3 track'li bir yüzey.)
- **Sector:** bir track, manyetik işaretle ve ID numarasıyla tanımlanan sector'lerden oluşur.
- **Disk block:** birden fazla sector'den oluşur.
- **Cylinder:** aynı yarıçapa sahip bütün track'lerin (bütün platter yüzeylerindeki) kümesi.

Bunu bir pikap (plak çalar) gibi düşün: plak dönüyor, iğne (head) doğru çizgiye (track) gidiyor,
sonra istediğin şarkının (sector) iğnenin altına gelmesini bekliyorsun.

#### Bir disk block'a erişim süresi

Bir block'u okuma/yazma süresi üç parçadan oluşur:

$$
T_{\text{access}} = T_{\text{seek}} + T_{\text{rotation}} + T_{\text{transfer}}
$$

- $T_{\text{seek}}$: **seek time**, kolun head'i doğru track'e getirmesi.
- $T_{\text{rotation}}$: **rotational delay**, block'un dönerek head'in altına gelmesini beklemek.
- $T_{\text{transfer}}$: **transfer time**, verinin disk yüzeyinden/yüzeyine fiilen aktarılması.
- Seek time ve rotational delay **baskındır**. Transfer rate yüzlerce MB/s mertebesinde.
- I/O maliyetini düşürmenin anahtarı: seek/rotation gecikmelerini azaltmak (donanım ve yazılım
  çözümleriyle).

Küçük bir sayısal sezgi: 7200 rpm'de bir tam tur $60/7200 \approx 8.3$ ms sürer; ortalama rotational
delay yarım tur, yani yaklaşık $4.2$ ms.

> Not: bu sayısal örnek slaytta yok, açıklama amaçlı eklendi.

#### SSD vs HDD

- SSD farklı bir secondary storage teknolojisi.
- Hareketli parça yok → daha hızlı ve daha güvenilir.
- Daha pahalı → TL başına daha az kapasite.
- Veri yine **block**'lar hâlinde organize edilir (yani aşağıdaki page/block mantığı aynen geçerli).

### Relation'dan file'a, file'dan disk block'a

- Derste secondary storage olarak HDD varsayılıyor.
- Relational database'de relation'lar (tablolar) secondary storage'da **file**'lar içinde tutulur.
- File birden çok disk block'tan oluşur.
- Relation **page**'lere bölünür; her page bir **disk block**'a karşılık gelir.
- Örnek: Students relation'ı → bir sürü page → DB dosyasında bir sürü block.

#### "Next" block kavramı

Disk'te "bir sonraki block" şu sırayla tanımlanır:

1. Aynı track üzerindeki block'lar,
2. sonra aynı cylinder üzerindeki block'lar,
3. sonra komşu (adjacent) cylinder üzerindeki block'lar.

- Bir file'ın block'ları disk'te bu "next" sırasına göre **ardışık** yerleştirilmeli; böylece seek ve
  rotational delay minimize olur.
- Sequential scan'de birkaç page'i birden önceden getirmek (**pre-fetching**) performansı artırır.

#### Disk Space Management

- DBMS yazılımının **en alt katmanı** disk'teki alanı yönetir.
- Üst katmanlar bu katmandan şunları ister:
    - page allocate / de-allocate et,
    - page read / write et.
- Ardışık bir page dizisi isteği, page'ler disk'te **ardışık** ayrılarak karşılanmalı. Üst katmanlar
  bunun nasıl yapıldığını ya da boş alanın nasıl yönetildiğini bilmek zorunda değil.

### Buffer Management

- DBMS'in veri üzerinde çalışabilmesi için verinin **RAM'de** olması şart.
- RAM'de page'ler için ayrılan bölgeye **buffer pool** denir; her bir yuvası bir **frame**.
- Bir `<frame#, pageid>` çiftleri tablosu tutulur (hangi frame'de hangi page var).
- Bunu bir kütüphanedeki çalışma masası gibi düşün: masada sınırlı yer (frame) var, raflardan
  (disk) kitap (page) getirirsin. Masa dolunca bir kitabı rafa geri koyman gerekir; hangisini
  koyacağına **replacement policy** karar verir.

#### Page request geldiğinde

İstenen page pool'da **değilse**:

1. Replacement için bir frame seç (replacement policy'ye göre).
2. O frame **dirty** ise (yani içindeki page değiştirilmiş ama disk'e yazılmamışsa) önce disk'e yaz.
3. İstenen page'i seçilen frame'e oku.

Sonra (her durumda): page'i **pin** et ve adresini döndür.

- **Pin:** "bu page şu an kullanılıyor, yerinden oynatma" işareti.
- **Dirty:** page RAM'de değişti, disk'teki kopyası eski.
- Bu iki kavram ileride Recovery bölümünde (steal / force politikaları) tekrar karşımıza çıkacak.

#### Prefetching

- İstekler tahmin edilebiliyorsa (örn. sequential scan), page'ler birkaçı birden önceden getirilebilir.

### Heap file (list olarak implementasyon)

- En basit file organizasyonu: kayıtlar belli bir sıra olmadan durur.
- Linked list implementasyonu:
    - Bir **header page** var; header page id'si ve heap file'ın adı bir yerde saklanmalı.
    - Header'dan iki liste çıkar: **full page**'ler listesi ve **free space'i olan page**'ler listesi.
    - Her page 2 "pointer" (önceki/sonraki) + veri içerir.

```text
                 +-----------+     +-----------+     +-----------+
            +--> | Data Page | <-> | Data Page | <-> | Data Page |   Full pages
+--------+  |    +-----------+     +-----------+     +-----------+
| Header |--+
|  Page  |--+
+--------+  |    +-----------+     +-----------+     +-----------+
            +--> | Data Page | <-> | Data Page | <-> | Data Page |   Pages with free space
                 +-----------+     +-----------+     +-----------+
```

### Join'lerin implementasyonu — Part I (Nested Loop Join)

Örnek şema ve sorgu:

- `CUSTOMER (cid, cname, address)`
- `PURCHASES (cid, id, date)`
- `ITEMS (id, type, price)`
- Soru: food alışverişlerine harcanan toplam tutarı göster.

```sql
SELECT SUM(price)
FROM ITEMS I, PURCHASES P
WHERE I.id = P.id AND type = 'food'
```

> Not: bu sorgu ders slaytından alındı (dokümantasyondan değil).

- Join programı **RAM'de** çalışır; ITEMS ve PURCHASES'ın page'leri disk'ten buffer'a getirilir.

**Nested Loop Join algoritması:**

```text
for each tuple ti in ITEMS do
    for each tuple pi in PURCHASES do
        if ti and pi satisfy the join condition then
            yield tuple <ti, pi>
```

**Complexity analizi** (ITEMS'ta 1.000 tuple, PURCHASES'ta 1.000.000 tuple, page başına 100 tuple):

- ITEMS = $1000/100 = 10$ page, PURCHASES = $1.000.000/100 = 10.000$ page.
- Buffer küçükse, ITEMS'taki **her tuple** için PURCHASES baştan sona taranır:

$$
\text{Cost} = 1000 \times \frac{1.000.000}{100} + \frac{1000}{100} = 10.000.000 + 10 = 10.000.010 \text{ I/O}
$$

- ITEMS'ın tamamı buffer'a sığıyorsa, PURCHASES bir kere taranır:

$$
\text{Cost} = \frac{1.000.000}{100} + \frac{1000}{100} = 10.000 + 10 = 10.010 \text{ I/O}
$$

- Sezgi: aradaki fark 1000 kat. Yani aynı algoritma, sadece küçük tablonun RAM'e sığıp
  sığmamasına göre "saniyeler" ile "saatler" arasında değişebiliyor. Query optimizer'ın neden var
  olduğunun en güzel örneği bu.

### Alternatif file organizasyonları

Birçok alternatif var; her biri bazı durumlar için ideal, bazıları için kötü:

- **Heap file:** tipik erişim bütün kayıtları getiren bir **file scan** ise uygun.
- **Sorted file:** kayıtlar belli bir sırada isteniyorsa ya da sadece bir **range** isteniyorsa en iyisi.
- **Hashed file:** **equality selection** için iyi.
    - File bir **bucket** koleksiyonudur. Bucket = 1 primary page + sıfır ya da daha fazla overflow page.
    - Hashing function $h$: $h(r)$ = kayıt $r$'nin ait olduğu bucket. $h$, $r$'nin sadece bazı
      field'larına bakar; bunlara **search field** denir.

$$
\text{bucket}(k) = h(k) \bmod N
$$

- $k$: search key değeri, $N$: bucket sayısı.

### Performans analizi için cost model

CPU maliyetini basitlik için yok sayıyoruz; sadece **page I/O** sayıyoruz:

- $B$: data page sayısı
- $R$: page başına kayıt sayısı
- $D$: bir disk page'ini okuma ya da yazma (ortalama) süresi
- Page I/O saymak, pre-fetching kazancını yok sayar; yani I/O maliyeti bile sadece yaklaşık.
- Average-case analiz; birkaç basitleştirici varsayıma dayanıyor.

**Varsayımlar:**

- Tek kayıt insert ve delete.
- **Heap file:** equality selection key üzerinde, tam olarak **bir** eşleşme var. Insert her zaman
  file'ın sonuna.
- **Sorted file:** silmelerden sonra file sıkıştırılır (compact). Selection'lar sort field üzerinde.
- **Hashed file:** overflow bucket yok, **%80 page occupancy** (yani file $1.25B$ page yer kaplar).

#### Cost of Operations tablosu

| Operasyon | Heap File | Sorted File | Hashed File |
|---|---|---|---|
| Scan all recs | $BD$ | $BD$ | $1.25\,BD$ |
| Equality Search | $0.5\,BD$ | $D\log_2 B$ | $D$ |
| Range Search | $BD$ | $D(\log_2 B + \text{eşleşen page sayısı})$ | $1.25\,BD$ |
| Insert | $2D$ | $\text{Search} + BD$ | $2D$ |
| Delete | $\text{Search} + D$ | $\text{Search} + BD$ | $2D$ |

Her hücrenin **nedenini** bilmek lazım (slaytta tablo hücre hücre açılıyor):

- **Scan:** heap ve sorted'da $B$ page okunur → $BD$. Hashed file %80 dolu olduğu için
  $B/0.8 = 1.25B$ page var → $1.25\,BD$.
- **Equality search:**
    - Heap: key üzerinde tek eşleşme var; ortalamada file'ın yarısını tararsın → $0.5\,BD$.
    - Sorted: binary search → $D\log_2 B$.
    - Hashed: hash'le, doğrudan bucket'a git → $D$ (tek I/O).
- **Range search:**
    - Heap: sıra yok, hepsini taramak zorundasın → $BD$.
    - Sorted: binary search ile ilk eşleşeni bul, sonra ardışık page'leri oku.
    - Hashed: hash sırayı korumaz, range'e yardım etmez → bütün file taranır → $1.25\,BD$.
- **Insert:**
    - Heap: son page'i oku + geri yaz → $2D$.
    - Sorted: yerini bul (Search), sonra arkadaki kayıtları kaydır; ortalamada file'ın yarısını oku
      + yarısını yaz → $2 \times 0.5\,BD = BD$.
    - Hashed: bucket'ı oku + yaz → $2D$.
- **Delete:**
    - Heap: kaydı bul (Search) + page'i geri yaz ($D$).
    - Sorted: bul + arkadakileri öne kaydır (compact) → $\text{Search} + BD$.
    - Hashed: bucket'ı oku + yaz → $2D$.

Sayısal örnek: $B = 10.000$ page, $D = 10$ ms olsun.

| Operasyon | Heap | Sorted | Hashed |
|---|---|---|---|
| Scan | 100 sn | 100 sn | 125 sn |
| Equality search | 50 sn | $10 \times \log_2 10000 \approx 133$ ms | 10 ms |
| Insert | 20 ms | arama + 100 sn | 20 ms |

> Not: bu sayısal örnek slaytta yok, açıklama amaçlı eklendi.

- Özet: **file organizasyonu, read/write operasyonlarının performansını değiştirir.** Hiçbiri her işte
  en iyi değil; o yüzden veriyi bir şekilde saklayıp üstüne **index** kuruyoruz.

### Index: genel fikir

- Bir file üzerindeki **index**, index'in **search key** field'ları üzerindeki selection'ları hızlandırır.
- Bir relation'ın field'larının **herhangi bir alt kümesi** bir index'in search key'i olabilir.
- **Search key ≠ key.** Key, bir kaydı unique olarak tanımlayan minimal field kümesidir; search key
  ise sadece "neye göre arıyorum" demek (unique olmak zorunda değil, örn. `gpa` üzerinde index).
- Index, **data entry**'lerden oluşan bir koleksiyon içerir ve verilen bir $k$ key değerine sahip
  bütün $k^*$ data entry'lerini verimli şekilde getirir.
- Bunu kitabın arkasındaki dizin (index) gibi düşün: kitabı baştan sona taramak yerine dizinde
  kelimeyi bulur, yazan sayfa numarasına (rid) gidersin.

#### Data entry $k^*$ için üç alternatif

| Alternatif | $k^*$ ne içerir? | Yorum |
|---|---|---|
| **Alternative 1** | Key değeri $k$ olan **data record'un kendisi** | Index aynı zamanda file organizasyonudur; ayrı data file yok |
| **Alternative 2** | $\langle k, \text{rid} \rangle$: key + eşleşen kaydın record id'si | Her eşleşen kayıt için ayrı entry |
| **Alternative 3** | $\langle k, \text{rid listesi} \rangle$: key + eşleşen bütün kayıtların rid'leri | Aynı key tekrar etmez; entry boyu değişken |

- Data entry alternatifinin seçimi, $k$ değerine sahip entry'leri bulmak için kullanılan **indexing
  tekniğinden bağımsızdır** (orthogonal). Yani B+ tree ile de hash ile de üçü de kullanılabilir.
- Indexing tekniklerine örnek: **B+ tree**, **hash-based** yapılar.
- Tipik olarak index, aramayı istenen data entry'lere yönlendiren **yardımcı bilgi** (auxiliary
  information) içerir (ağaçta üst seviye node'lar, hash'te directory gibi).

#### Static Hashing (kısa giriş)

- Primary page sayısı **sabit**, ardışık allocate edilir, asla de-allocate edilmez; gerekirse
  overflow page eklenir.
- $h(k) \bmod N$ = key'i $k$ olan data entry'nin ait olduğu bucket ($N$ = bucket sayısı).
- Bucket'lar data entry içerir.
- Uzun **overflow chain**'ler oluşup performansı düşürebilir; bunu çözen dinamik teknikler
  **Extendible Hashing** ve **Linear Hashing**. Ayrıntısı [Hash-Based Index'ler](#hash-based-indexler)
  bölümünde.

### Sık yapılan hatalar / sınav tuzakları

- **Search key ile key'i karıştırmak.** Search key unique olmak zorunda değil.
- Hashed file'da scan'i $BD$ sanmak: %80 occupancy yüzünden $1.25\,BD$.
- Heap'te equality search'ü $BD$ yazmak: varsayım "key üzerinde, tek eşleşme" olduğu için ortalama
  $0.5\,BD$. (Key olmayan bir field üzerinde arasaydın hepsini taraman gerekirdi: $BD$.)
- Sorted file'da insert/delete'i $\log_2 B$ sanmak: yeri bulmak ucuz, ama **kaydırma** $BD$ tutar.
- Nested loop join'de dış döngüdeki tablonun page sayısını eklemeyi unutmak ($+\,1000/100$).
- "Hash her şeyde en hızlı" demek: range search'te hiçbir işe yaramaz.

### Endüstride

- PostgreSQL'de tablolar **heap file** olarak saklanır; page boyutu varsayılan 8 kB. Buffer pool'un
  karşılığı `shared_buffers`.
- Tabloyu bir index sırasına göre fiziksel olarak yeniden dizmek (sorted file etkisi) için `CLUSTER`
  komutu var; ama sıra sonraki insert/update'lerde **korunmaz**, tekrar çalıştırmak gerekir.

```sql
CLUSTER employees USING employees_ind;
```

> Kaynak: [CLUSTER](https://www.postgresql.org/docs/current/sql-cluster.html) — PostgreSQL 19 Documentation, Examples

- Bir tablonun kaç page ve kaç tuple tuttuğunu (yani bizim $B$ ve $B \cdot R$ değerlerini) planner
  `pg_class` içinde saklar:

```sql
SELECT relname, relkind, reltuples, relpages
FROM pg_class
WHERE relname LIKE 'tenk1%';

       relname        | relkind | reltuples | relpages
----------------------+---------+-----------+----------
 tenk1                | r       |     10000 |      345
 tenk1_hundred        | i       |     10000 |       11
 tenk1_thous_tenthous | i       |     10000 |       30
 tenk1_unique1        | i       |     10000 |       30
 tenk1_unique2        | i       |     10000 |       30
(5 rows)
```

> Kaynak: [14.2. Statistics Used by the Planner](https://www.postgresql.org/docs/current/planner-stats.html) — PostgreSQL 19 Documentation

- Burada `tenk1` tablosu için $B = 345$ page, $B \cdot R = 10000$ tuple; yani $R \approx 29$ tuple/page.
- SSD'lerde seek/rotation yok; o yüzden random I/O ile sequential I/O arasındaki fark HDD'ye göre
  çok daha küçük. PostgreSQL'de bu `random_page_cost` parametresiyle planner'a söylenir.

### Quiz soruları ve çözümleri

Aşağıdakiler Quiz 15'in storage ile ilgili ilk üç sorusu (devamı
[Tree-Structured Index'ler](#tree-structured-indexler-isam-ve-b-tree) bölümünün sonunda).

**Quiz 15 — Q1.** `CUSTOMER(CID, CNAME, ADDRESS, INCOME)` relation'ında CID 4 byte, CNAME 24 byte,
ADDRESS 32 byte, INCOME 4 byte. 100 milyon customer varsa ve disk block'lar 4 KB ise bu file için
kaç disk block gerekir?

- Bir kayıt: $4 + 24 + 32 + 4 = 64$ byte.
- Bir block'a sığan kayıt: $4096 / 64 = 64$ kayıt ($4\text{ KB} = 4 \times 2^{10}$ byte).
- Gereken block sayısı:

$$
\frac{100 \times 10^6 \times 64}{4 \times 2^{10}} = \frac{100 \times 10^6}{64} = 1.562.500 \text{ block} \approx 1.56 \text{ milyon}
$$

- Quiz kâğıdında aynı kesir kurulup sonuç "1.6 million" diye yuvarlanmış; kesin değer 1.562.500.
  (4 KB = 4000 byte alınırsa tam 1.6 milyon çıkar.) Toplam boyut yaklaşık 6.4 GB.

**Quiz 15 — Q2.** INCOME üzerinde sık sık range query atıyorsan (örn.
`WHERE INCOME > 10000 AND INCOME < 20000`), index olmadan file'ı nasıl organize edersin?

- File'ı INCOME'a göre **sorted file** olarak tut.
- Binary search ile `INCOME > 10000` olan ilk kaydı bul ($\log_2 B$ I/O), sonra `INCOME < 20000`
  bozulana kadar ardışık page'leri oku.
- Maliyet: $D(\log_2 B + \text{eşleşen page sayısı})$. Burada $B = 1.562.500$ için
  $\log_2 B \approx 20.6$, yani yaklaşık 21 I/O ile başlangıç noktası bulunur.

**Quiz 15 — Q3.** Range query'leri RAM'deki buffer'ı kullanarak nasıl daha hızlı yaparsın?

- Sorted file'ın üstüne küçük bir **index file** kur: her data page için o page'in ilk key'i + page
  pointer'ı (`key1 | ptr | key2 | ptr | ...`).
- Index file data file'dan çok daha küçük olduğu için **buffer'da (RAM'de) tutulabilir**; binary
  search disk yerine RAM'de yapılır, sonra doğru data page'e tek I/O ile gidilir.
- Bu fikrin tekrar tekrar uygulanmış (index'in üstüne index) hâli ISAM tree'dir (Q4 bunu soruyor).

### Kaynaklar

- Ramakrishnan, R. & Gehrke, J. (2003). *Database Management Systems* (3rd ed.). McGraw-Hill.
  Ch. 8 (Overview of Storage and Indexing), Ch. 9 (Storing Data: Disks and Files).
  [Kitabın resmî sayfası](https://pages.cs.wisc.edu/~dbbook/) ·
  [resmî slaytlar](https://pages.cs.wisc.edu/~dbbook/openAccess/thirdEdition/slides/slides3ed.html)
- PostgreSQL Global Development Group. *PostgreSQL 19 Documentation*:
  [CLUSTER](https://www.postgresql.org/docs/current/sql-cluster.html),
  [Statistics Used by the Planner](https://www.postgresql.org/docs/current/planner-stats.html).
