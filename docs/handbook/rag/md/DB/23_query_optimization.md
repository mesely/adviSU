---
course: DB
course_title: "Database Systems (CS 306)"
title: "Query Optimization"
language: tr
source: DB/23_query_optimization.md
covers:
  - "Bir SQL sorgusunun birden çok execution plan'ı olması ve \"hangisini seçelim?\" sorusu"
  - "Selectivity tahmini: $X = a$, $X > a$, $X = Y$, AND ve join'in çıktı boyutu"
  - "Plan uzayını küçülten heuristic'ler: selection/projection'ı aşağı it, left-deep plan, cross product'tan kaçın"
  - "System R (Selinger) optimizer'ının ilk pass'i: full scan vs index scan maliyeti"
  - "Clustered vs unclustered index ve Alternative 1 vs 2/3 maliyet formülleri"
  - "PostgreSQL'de `EXPLAIN`, `EXPLAIN ANALYZE` ve planner istatistikleri"
sections:
  - {line: 39, title: "Örnek sorgu"}
  - {line: 73, title: "Farklı execution plan'lar"}
  - {line: 86, title: "Heuristics ve estimation"}
  - {line: 99, title: "Selectivity formülleri"}
  - {line: 160, title: "Basic heuristics"}
  - {line: 202, title: "System R Query Optimizer"}
  - {line: 308, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 322, title: "Endüstride"}
  - {line: 457, title: "Kaynaklar"}
---

## Query Optimization

**Bu bölümde:**

- Bir SQL sorgusunun birden çok execution plan'ı olması ve "hangisini seçelim?" sorusu
- Selectivity tahmini: $X = a$, $X > a$, $X = Y$, AND ve join'in çıktı boyutu
- Plan uzayını küçülten heuristic'ler: selection/projection'ı aşağı it, left-deep plan, cross product'tan kaçın
- System R (Selinger) optimizer'ının ilk pass'i: full scan vs index scan maliyeti
- Clustered vs unclustered index ve Alternative 1 vs 2/3 maliyet formülleri
- PostgreSQL'de `EXPLAIN`, `EXPLAIN ANALYZE` ve planner istatistikleri

> Slaytlar Berkeley CS186 (2021) ders notlarına dayanıyor.

### Örnek sorgu

```sql
SELECT sname, sid
FROM Sailors S, Reserves R
WHERE S.sid = R.sid AND date = '28.05.2024'
```

> Not: bu sorgu ders slaytından alındı (dokümantasyondan değil). Gerçek bir DBMS'te `sid` iki
> tabloda da olduğu için `S.sid` diye nitelendirilmesi gerekir; yoksa "ambiguous column" hatası alırsın.

**Relational algebra karşılığı** (doğrudan çeviri):

$$
\pi_{\text{sname},\, \text{sid}}\big(\sigma_{\text{S.sid} = \text{R.sid} \,\wedge\, \text{date} = \text{'28.05.2024'}}(\text{Sailors} \times \text{Reserves})\big)
$$

Aynı sorgunun daha akıllı bir planı (selection'ı join'den önce uygula):

$$
\pi_{\text{sname},\, \text{sid}}\big(\text{Sailors} \bowtie_{\text{sid}} \sigma_{\text{date} = \text{'28.05.2024'}}(\text{Reserves})\big)
$$

```text
 Plan 1 (naif)                         Plan 2 (selection aşağıda)
      π sname,sid                            π sname,sid
          |                                      |
   σ sid=sid ∧ date=...                     ⋈ S.sid = R.sid
          |                                 /          \
          ×                            Sailors     σ date=...
        /   \                                          |
  Sailors  Reserves                                 Reserves
```

### Farklı execution plan'lar

- Bir sorgunun **çok sayıda** execution plan'ı var (join sırası, join algoritması, index kullanıp
  kullanmamak, operatörlerin sırası...).
- Sorular:
    - Hangisini seçeceğiz?
    - Seçim kriteri ne? → **Tahmini maliyet** (bu derste I/O sayısı).
    - Optimal planı bulmak mümkün mü? → Genelde **hayır** (plan sayısı join sayısıyla üstel büyür,
      maliyetler de sadece tahmin). Hedef: **kötü planlardan kaçınmak** ve iyi bir plan bulmak.
- Bunu şöyle düşün: İstanbul'da A'dan B'ye gitmek için yüzlerce rota var. Navigasyon "en iyi"yi
  bulmaz, trafik **tahminine** göre makul olanı seçer. Tahmin kötüyse (istatistik eskiyse) rota da
  kötü olur.

### Heuristics ve estimation

- Bir plan için **maliyet tahmini** yapmamız lazım.
- Bir operatörün **selectivity**'si: çıktı olarak döndüreceği (bir sonraki operatöre geçireceği)
  page/tuple oranının yaklaşık değeri.

$$
\text{output size} \approx \text{selectivity} \times \text{input size}
$$

- Neden önemli? Bir operatörün çıktı boyutu, ondan **sonraki** operatörün girdisi. Join sırasını
  ve hangi algoritmanın seçileceğini bu tahminler belirler. Yanlış selectivity → yanlış plan.

### Selectivity formülleri

Varsayım: değerler **uniform** dağılmış ve koşullar **birbirinden bağımsız**.

#### Equality: $X = a$

- Örnek: `rating = 5`, rating 1 ile 10 arasında → selectivity $= 1/10$.
- Genel:

$$
\text{sel}(X = a) = \frac{1}{\text{distinct}(X)}
$$

- $\text{distinct}(X)$: $X$ kolonundaki farklı değer sayısı.

#### Range: $X > a$

- Örnek: `rating > 5` (rating 1..10) → $\{6,7,8,9,10\}$ → $5/10 = 0.5$.
- Genel (integer değerler için):

$$
\text{sel}(X > a) = \frac{\max(X) - a}{\max(X) - \min(X) + 1}
$$

- Kontrol: $(10 - 5)/(10 - 1 + 1) = 5/10$. Benzer şekilde $\text{sel}(X < a) = \dfrac{a - \min(X)}{\max(X) - \min(X) + 1}$.

#### Join koşulu: $X = Y$

- Örnek: `Sailors.sid = Reserves.sid`.
- Genel:

$$
\text{sel}(X = Y) = \frac{1}{\max\big(\text{distinct}(X),\, \text{distinct}(Y)\big)}
$$

- Sezgi: daha az farklı değeri olan taraftaki her değerin diğer tarafta bir eşi olduğunu varsayıyoruz
  ("containment of value sets"); bir tuple çiftinin eşleşme olasılığı $1/\max$.

#### Konjonksiyon: cond1 AND cond2

- Örnek: `rating = 5 AND age = 20`, age 0..99 → $\frac{1}{10} \times \frac{1}{100} = \frac{1}{1000}$.
- Genel (bağımsızlık varsayımıyla):

$$
\text{sel}(c_1 \wedge c_2) = \text{sel}(c_1) \times \text{sel}(c_2)
$$

#### Join'in çıktı boyutu

$A$ ve $B$ tablolarını `A.id = B.id` koşuluyla join edersek:

$$
|A \bowtie B| = \frac{|A| \cdot |B|}{\max\big(\text{distinct}(A.\text{id}),\, \text{distinct}(B.\text{id})\big)}
$$

- $|A|$, $|B|$: tuple sayıları. Bu, cross product boyutu $|A| \cdot |B|$ çarpı join selectivity'si.
- Örnek: Sailors 10.000 tuple (sid unique → 10.000 distinct), Reserves 100.000 tuple (sid'de
  8.000 distinct) → $10^4 \cdot 10^5 / 10^4 = 100.000$: her reservation tam bir sailor ile eşleşir.

> Not: bu sayısal örnek slaytta yok, açıklama amaçlı eklendi.

### Basic heuristics

Makul karmaşıklıktaki bir sorgu için olası plan sayısı çok büyük; **gerçekten değerlendirdiğimiz**
plan sayısını azaltmanın yoluna ihtiyacımız var:

1. **Projection ($\pi$) ve selection ($\sigma$)'ı gidebildikleri kadar aşağı it** (push down).
2. **Sadece left-deep plan'ları** değerlendir.
3. Tek seçenek olmadıkça **cross product** değerlendirme.

#### Selection ve projection'ı aşağı itmenin faydası

- **Selection'ı aşağı itmek** bariz: join'e giren tuple sayısı azalır → join ucuzlar.
- **Projection'ı aşağı itmek** de tuple'ları daraltır (page başına daha çok tuple sığar → daha az I/O).
- **Bütün projection'ları aşağı itebilir misin?** Hayır.
    - Yukarıda hâlâ ihtiyaç duyulan kolonları atamazsın: **join kolonları** (ör. `sid`) ve
      henüz uygulanmamış **selection kolonları** (ör. `date`), join bitene kadar taşınmalı.
    - Örneğimizde Reserves'ten join'den önce sadece `sid`'i tutabilirsin (`date` selection'dan
      hemen sonra atılabilir); Sailors'tan `sid`, `sname` tutulur.

#### Left-deep plan'lar

![Left-deep plan (solda) kabul edilir; sağdaki iki plan (biri right-deep, diğeri bushy) System R heuristic'inde elenir.](../../../DB/fig/B_qo_left_deep_plans.png)

- **Left-deep plan:** her join'in **sağ** (inner) girdisi bir **base table**; sol girdisi bir önceki
  join'in sonucu. Şekil: $((A \bowtie B) \bowtie C) \bowtie D$.
- Amaç:
    - **Search space'i küçültmek:** $n$ tablo için left-deep plan sayısı $n!$ (join sıraları); bushy
      plan'lar çok daha fazla.
    - **Pipelining:** Hangisi pipelining'e izin veriyor? **Left-deep olan.** Bir join'in çıktısı
      disk'e yazılmadan (materialize edilmeden) doğrudan bir sonraki join'in **outer** girdisi olarak
      akar; inner taraf her zaman base table olduğu için onun üzerindeki index'ler de kullanılabilir.
      Bushy/right-deep plan'larda ara sonuçların bir kısmı inner tarafa düşer ve tekrar tekrar
      taranabilmesi için materialize edilmesi gerekir.
- Bunu şöyle düşün: bir montaj hattı. Ürün (ara sonuç) banttan akıyor, her istasyonda raftan
  (base table) bir parça eklenip bir sonraki istasyona geçiyor; bant hiç durmuyor. Bushy plan'da
  iki ayrı hattın ürünlerini birleştirmek için birini depoya koyup beklemen gerekir.

#### Cross product'lardan kaçınmak

- Cross product'lar **en kötüsü**: $|A| \times |B|$ tuple üretir.
- Sadece başka seçenek yoksa (ör. sorguda iki tablo arasında hiç join koşulu yoksa) değerlendirilir.

### System R Query Optimizer

- System R (IBM, 1970'ler; Selinger et al., 1979) yukarıdaki **bütün heuristic'leri** kullanır.
- Optimizasyon pass'ler hâlinde, **dynamic programming** ile ilerler:
    - **Pass 1:** her tablo için en iyi (ve "interesting") **access path**'i bul.
    - **Pass 2:** her 2 tabloluk left-deep join için en iyi planı bul (Pass 1'in sonuçları üstüne).
    - **Pass $i$:** $i-1$ tabloluk en iyi planlara bir tablo daha join et...
- **Interesting order:** çıktısı daha sonra işe yarayacak bir sıralamada olan plan
  (ör. `ORDER BY`, `GROUP BY` ya da sonraki bir join'in kolonuna göre sıralı). Böyle bir plan, en
  ucuz plan olmasa bile **saklanır**, çünkü sonradan bir sort maliyetini ortadan kaldırabilir.
  (Slayt "interesting"i sonra tanımlayacağını söylüyor; tanım Selinger 1979 ve CS186 notlarından.)

#### Pass 1: bir tabloya nasıl erişilir?

İki seçenek:

1. **Full scan**
2. **Index scan** (tablo üzerindeki **her** index için ayrı ayrı)

**Full scan maliyeti:** tablo $A$'nın $[A]$ page'i varsa, her page okunur:

$$
\text{Cost}_{\text{full scan}} = [A] \text{ I/O}
$$

- Notasyon: $[A]$ = page sayısı, $|A|$ = tuple sayısı.

**Index scan maliyeti:** kayıtların nasıl saklandığına (Alternative 1/2/3) ve index'in
**clustered** olup olmadığına bağlı.

#### Alternative 1 index (data entry = data record)

$$
\text{Cost} = (\text{leaf'in bir üst seviyesine ulaşma maliyeti}) + (\text{okunan leaf sayısı})
$$

**Örnek:**

- Tablo $A$'nın $[A]$ page'i var.
- $C_1$ üzerinde **Alternative 1** index, height 2.
- Sorguda 2 koşul var: $C_1 > 5$ ve $C_2 < 6$. $C_1$ ve $C_2$ 1–10 aralığında.
- Selectivity:

$$
\text{sel}(C_1 > 5) = \frac{10 - 5}{10} = 0.5, \qquad
\text{sel}(C_2 < 6) = \frac{6 - 1}{10} = 0.5, \qquad
\text{sel}(C_1 > 5 \wedge C_2 < 6) = 0.25
$$

- $C_1$ üzerinde index scan: internal node'ları okumak için **2 I/O** (height 2), sonra leaf
  page'lerin **yarısı** okunur (Alternative 1'de leaf'ler zaten data page'ler, $\approx [A]$ tane):

$$
\text{Cost} = 2 + 0.5\,[A]
$$

- $C_2 < 6$ koşulu index'le ilgili değil; okunan tuple'lar üzerinde **on the fly** filtre olarak
  uygulanır (I/O'yu azaltmaz, sadece çıktıyı azaltır).

#### Alternative 2 ve 3 index

$$
\text{Cost} = (\text{leaf'in üstüne ulaşma}) + (\text{okunan leaf sayısı}) + (\text{okunan data page sayısı})
$$

- Bu alternatiflerde index **clustered** ya da **unclustered** olabilir:
    - **Clustered:** data file'daki kayıtlar, data entry'lerle (aşağı yukarı) **aynı sırada**.
      Ardışık data entry'ler aynı/ardışık data page'leri gösterir → eşleşen kayıtlar az sayıda page'te.
    - **Unclustered:** data kayıtları index sırasından bağımsız dağılmış. Her data entry farklı bir
      page'e gidebilir → **eşleşen her kayıt için bir I/O**.

```text
          CLUSTERED                              UNCLUSTERED
   Index entries (direct search)          Index entries (direct search)
             |                                      |
   [Data entries, sıralı]  (index file)   [Data entries, sıralı]  (index file)
     |  |  |  |  |                           \  /  \/  \  /
   [Data records, aynı sırada] (data file) [Data records, karışık] (data file)
```

**Örnek:**

- Tablo $B$: $[B]$ data page, $|B|$ kayıt.
- $C_1$ üzerinde **Alternative 2** index, height 2, $[L]$ leaf page.
- Koşullar: $C_1 > 5$ ve $C_2 < 6$, ikisi de 1–10 aralığında.
- **Clustered** index: leaf'in üstüne ulaşmak 2 I/O, sonra $0.5[L]$ leaf page, sonra $0.5[B]$ data page:

$$
\text{Cost}_{\text{clustered}} = 2 + 0.5\,[L] + 0.5\,[B]
$$

- **Unclustered** index: formül aynı, ama data page yerine **eşleşen kayıt sayısı** kadar I/O:

$$
\text{Cost}_{\text{unclustered}} = 2 + 0.5\,[L] + 0.5\,|B|
$$

- Sayısal sezgi: $[B] = 1000$ page, $|B| = 100.000$ kayıt, $[L] = 200$ olsun.
    - Full scan: 1000 I/O.
    - Clustered index scan: $2 + 100 + 500 = 602$ I/O → index kazanır.
    - Unclustered index scan: $2 + 100 + 50.000 = 50.102$ I/O → **full scan 50 kat daha iyi!**
    - Ders: düşük selectivity'li (çok satır döndüren) koşulda unclustered index kullanmak felaket.
      Optimizer'ın işi tam olarak bunu fark etmek.

> Not: bu sayısal örnek slaytta yok, açıklama amaçlı eklendi.

### Sık yapılan hatalar / sınav tuzakları

- $X > a$ selectivity'sinde paydadaki $+1$'i unutmak (integer aralık: 1..10 → 10 değer).
- `cond1 AND cond2` için selectivity'leri **toplamak**: çarpılır (bağımsızlık varsayımı). OR için
  $s_1 + s_2 - s_1 s_2$.
- Join selectivity'sinde $\min$ kullanmak: **max** distinct değer sayısı.
- "Join selectivity" ile "join çıktı boyutu"nu karıştırmak: selectivity $1/\max(\cdot)$,
  çıktı boyutu $|A||B|/\max(\cdot)$.
- Unclustered index'te data page sayısı $[B]$ yazmak: her eşleşen kayıt ayrı I/O → $|B|$ ile çarp.
- Alternative 1'de ayrıca data page maliyeti eklemek: leaf'ler zaten data page.
- "Bütün projection'ları en alta itebiliriz" demek: join/selection kolonları gerektiği yere kadar
  taşınmalı.
- Left-deep plan'ın tanımını ters hatırlamak: **inner (sağ)** girdi her zaman base table.

### Endüstride

- PostgreSQL'de bir sorgunun planını görmek için `EXPLAIN`:

```sql
EXPLAIN SELECT * FROM tenk1;

                         QUERY PLAN
-------------------------------------------------------------
 Seq Scan on tenk1  (cost=0.00..445.00 rows=10000 width=244)
```

> Kaynak: [14.1. Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html) — PostgreSQL 19 Documentation

- Dokümandaki formül, bizim full scan maliyetimizin aynısı (artı CPU payı):
  $\text{cost} = (\text{disk pages read} \times \texttt{seq\_page\_cost}) + (\text{rows scanned} \times \texttt{cpu\_tuple\_cost})$.
  `tenk1` için $345 \times 1.0 + 10000 \times 0.01 = 445$. Yani $[A] = 345$, $|A| = 10000$.
- Selection eklenince plan **aynı** kalır (çok satır döner, index kârsız), sadece filtre eklenir:

```sql
EXPLAIN SELECT * FROM tenk1 WHERE unique1 < 7000;

                         QUERY PLAN
------------------------------------------------------------
 Seq Scan on tenk1  (cost=0.00..470.00 rows=7000 width=244)
   Filter: (unique1 < 7000)
```

- Selectivity düşünce (az satır) optimizer index'e geçer. PostgreSQL burada **bitmap index scan**
  kullanır: önce index'ten eşleşen rid'leri toplayıp page sırasına dizer, sonra heap'i sırayla okur
  (unclustered index'in "her kayıt için random I/O" sorununu hafifletir):

```sql
EXPLAIN SELECT * FROM tenk1 WHERE unique1 < 100;

                                  QUERY PLAN
-------------------------------------------------------------------------------
 Bitmap Heap Scan on tenk1  (cost=5.06..224.98 rows=100 width=244)
   Recheck Cond: (unique1 < 100)
   ->  Bitmap Index Scan on tenk1_unique1  (cost=0.00..5.04 rows=100 width=0)
         Index Cond: (unique1 < 100)
```

> Kaynak: [14.1. Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html) — PostgreSQL 19 Documentation

- `EXPLAIN ANALYZE` sorguyu **gerçekten çalıştırır** ve tahmini (`rows=`) değerleri gerçekleşenlerle
  (`actual ... rows=`) yan yana gösterir; tahmin ile gerçek arasındaki büyük fark = kötü
  selectivity tahmini. Aşağıdaki plan, inner tarafı base table (index scan) olan bir **left-deep
  nested loop**:

```sql
EXPLAIN ANALYZE SELECT *
FROM tenk1 t1, tenk2 t2
WHERE t1.unique1 < 10 AND t1.unique2 = t2.unique2;

                                                           QUERY PLAN
-------------------------------------------------------------------------------------------------------------------------------
 Nested Loop  (cost=4.65..118.50 rows=10 width=488) (actual time=0.017..0.051 rows=10.00 loops=1)
   Buffers: shared hit=36 read=6
   ->  Bitmap Heap Scan on tenk1 t1  (cost=4.36..39.38 rows=10 width=244) (actual time=0.009..0.017 rows=10.00 loops=1)
         Recheck Cond: (unique1 < 10)
         Heap Blocks: exact=10
         Buffers: shared hit=3 read=5 written=4
         ->  Bitmap Index Scan on tenk1_unique1  (cost=0.00..4.36 rows=10 width=0) (actual time=0.004..0.004 rows=10.00 loops=1)
               Index Cond: (unique1 < 10)
               Index Searches: 1
               Buffers: shared hit=2
   ->  Index Scan using tenk2_unique2 on tenk2 t2  (cost=0.29..7.90 rows=1 width=244) (actual time=0.003..0.003 rows=1.00 loops=10)
         Index Cond: (unique2 = t1.unique2)
         Index Searches: 10
         Buffers: shared hit=24 read=6
 Planning:
   Buffers: shared hit=15 dirtied=9
 Planning Time: 0.485 ms
 Execution Time: 0.073 ms
```

> Kaynak: [14.1. Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html) — PostgreSQL 19 Documentation (plan çıktısı satırları 100 karakteri aşıyor; dokümandaki gibi bırakıldı)

#### Planner istatistikleri: derste gördüğümüz formüllerin gerçek hâli

- PostgreSQL uniform dağılım yerine `ANALYZE` ile toplanan **histogram** ve **most common values
  (MCV)** listesini kullanır (`pg_stats` view'ı). Formüller derstekilerin gelişmiş hâli:
- **Range** (`unique1 < 1000`): histogram bucket'ları üzerinden lineer interpolasyon.

```text
selectivity = (1 + (1000 - bucket[2].min)/(bucket[2].max - bucket[2].min))/num_buckets
            = (1 + (1000 - 993)/(1997 - 993))/10
            = 0.100697

rows = rel_cardinality * selectivity
     = 10000 * 0.100697
     = 1007  (rounding off)
```

- **Equality, MCV listesinde olmayan değer** (`stringu1 = 'xxx'`): bizim $1/\text{distinct}(X)$
  formülümüzün MCV'ler çıkarılmış hâli.

```text
selectivity = (1 - sum(mcv_freqs))/(num_distinct - num_mcv)
            = (1 - (0.00333333 + 0.003 + 0.003 + 0.003 + 0.003 + 0.003 +
                    0.003 + 0.003 + 0.003 + 0.003))/(676 - 10)
            = 0.0014559

rows = 10000 * 0.0014559
     = 15  (rounding off)
```

- **Join** (`t1.unique2 = t2.unique2`): bizim $1/\max(\cdot)$ formülümüz, NULL oranlarıyla.
  (Burada kolonlar unique olduğu için distinct sayısı = satır sayısı; dokümanda `num_rows` yazıyor.)

```text
selectivity = (1 - null_frac1) * (1 - null_frac2) / max(num_rows1, num_rows2)
            = (1 - 0) * (1 - 0) / max(10000, 10000)
            = 0.0001

rows = (outer_cardinality * inner_cardinality) * selectivity
     = (50 * 10000) * 0.0001
     = 50
```

> Kaynak: [Row Estimation Examples](https://www.postgresql.org/docs/current/row-estimation-examples.html) — PostgreSQL 19 Documentation

- Pratik tavsiyeler:
    - Büyük veri yüklemesinden sonra `ANALYZE` çalıştır; istatistik eskiyse selectivity yanlış
      olur, optimizer yanlış plan seçer.
    - Korelasyonlu kolonlarda (ör. şehir ve posta kodu) bağımsızlık varsayımı çöker; PostgreSQL'de
      bunun için `CREATE STATISTICS` (extended statistics) var.
    - PostgreSQL çok sayıda tabloyu join ederken dynamic programming yerine **GEQO** (genetic query
      optimizer) kullanır (`geqo_threshold`, varsayılan 12); System R tarzı tam arama join sayısıyla
      üstel büyüdüğü için.
    - Spark SQL (Catalyst), Presto/Trino gibi motorlar da aynı fikirleri (predicate pushdown,
      projection pruning, cost-based join reordering) kullanır; data engineering'de "predicate
      pushdown" Parquet dosyalarına kadar iner.

### Kaynaklar

- Selinger, P. G., Astrahan, M. M., Chamberlin, D. D., Lorie, R. A. & Price, T. G. (1979).
  Access Path Selection in a Relational Database Management System. *Proc. ACM SIGMOD 1979*, 23–34.
  [doi:10.1145/582095.582099](https://doi.org/10.1145/582095.582099)
- Ramakrishnan, R. & Gehrke, J. (2003). *Database Management Systems* (3rd ed.). McGraw-Hill.
  Ch. 12 (Overview of Query Evaluation), Ch. 15 (A Typical Relational Query Optimizer).
  [Kitabın resmî sayfası](https://pages.cs.wisc.edu/~dbbook/)
- UC Berkeley CS186, *Introduction to Database Systems* ders notları (Query Optimization).
  [cs186berkeley.net](https://cs186berkeley.net/)
- PostgreSQL Global Development Group. *PostgreSQL 19 Documentation*:
  [Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html),
  [Statistics Used by the Planner](https://www.postgresql.org/docs/current/planner-stats.html),
  [Row Estimation Examples](https://www.postgresql.org/docs/current/row-estimation-examples.html).
