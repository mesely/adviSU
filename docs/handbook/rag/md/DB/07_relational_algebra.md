---
course: DB
course_title: "Database Systems (CS 306)"
title: "7. Relational Algebra — Operatörler"
language: tr
source: DB/07_relational_algebra.md
covers:
  - "Query language nedir; relational algebra (RA) vs. relational calculus"
  - "Temel operatörler: selection $\\sigma$, projection $\\pi$, cross-product $\\times$, set-difference $-$, union $\\cup$"
  - "Ek operatörler: intersection $\\cap$, renaming $\\rho$, join'ler ($\\bowtie_c$, equi-join, natural join), division $/$"
  - "Her operatör için instance üzerinde sonuç tablosu ve PostgreSQL karşılığı"
  - "RA ↔ SQL eşleme tablosu"
sections:
  - {line: 41, title: "7.1 Query languages"}
  - {line: 48, title: "7.2 Relational Algebra nedir?"}
  - {line: 65, title: "7.3 Örnek instance'lar"}
  - {line: 106, title: "7.4 Operatör listesi"}
  - {line: 126, title: "7.5 Projection $\\pi$"}
  - {line: 166, title: "7.6 Selection $\\sigma$"}
  - {line: 206, title: "7.7 Union, intersection, set-difference"}
  - {line: 265, title: "7.8 Cross-product $\\times$"}
  - {line: 293, title: "7.9 Renaming $\\rho$"}
  - {line: 318, title: "7.10 Joins"}
  - {line: 387, title: "7.11 Division $/$"}
  - {line: 456, title: "7.12 RA ↔ SQL eşleme tablosu"}
  - {line: 477, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 489, title: "Endüstride"}
  - {line: 499, title: "Kaynaklar"}
---

## 7. Relational Algebra — Operatörler

**Bu bölümde:**

- Query language nedir; relational algebra (RA) vs. relational calculus
- Temel operatörler: selection $\sigma$, projection $\pi$, cross-product $\times$, set-difference $-$, union $\cup$
- Ek operatörler: intersection $\cap$, renaming $\rho$, join'ler ($\bowtie_c$, equi-join, natural join), division $/$
- Her operatör için instance üzerinde sonuç tablosu ve PostgreSQL karşılığı
- RA ↔ SQL eşleme tablosu

### 7.1 Query languages

- Saklanan veriyi değiştirmek (manipulation) ve geri getirmek (retrieval) için kullanılan diller.
- Relational model basit ama güçlü query language'leri destekler.
- Query language'ler programlama dilleri kadar karmaşık değildir (Turing-complete değiller); veri işleme ve
  getirme için **özelleşmişlerdir**.

### 7.2 Relational Algebra nedir?

- **Operand**'ları (relation'lar) ve **operator**'leri olan **matematiksel bir query language**.
- **SQL'in temelini** oluşturur: DBMS, SQL sorgusunu önce RA benzeri bir ifadeye (query plan) çevirir, optimizer bu
  ifade üzerinde çalışır.
- **Relational Calculus** başka bir matematiksel query language'dir, ama **declarative**'dir (ne istediğini
  söylersin); RA ise **operational / procedural**'dır (nasıl hesaplanacağını adım adım söylersin). Bu derste RA'ya
  odaklanıyoruz. (Codd'un teoremi: ikisi ifade gücü bakımından eşdeğer — "relational completeness".)
- Bunu şöyle düşün: RA bir yemek tarifi ("önce soğanı doğra, sonra kavur"), calculus ise siparişin kendisi
  ("bana karamelize soğanlı bir şey getir"). SQL ikisinin arasında: yazım calculus'a benzer, içeride RA'ya çevrilir.

#### Sorgulamanın temeli

- Bir sorgu **relation instance**'larına uygulanır ve sorgunun sonucu **da bir relation instance**'ıdır.
- Bu yüzden operatörler **compose** edilebilir: bir operatörün çıktısı diğerinin girdisi olur
  (closure property).

### 7.3 Örnek instance'lar

Sailors $S1$:

| sid | sname | rating | age |
|---|---|---|---|
| 22 | dustin | 7 | 45.0 |
| 31 | lubber | 8 | 55.5 |
| 58 | rusty | 10 | 35.0 |

Sailors $S2$:

| sid | sname | rating | age |
|---|---|---|---|
| 28 | yuppy | 9 | 35.0 |
| 31 | lubber | 8 | 55.5 |
| 44 | guppy | 5 | 35.0 |
| 58 | rusty | 10 | 35.0 |

Reserves $R1$:

| sid | bid | day |
|---|---|---|
| 22 | 101 | 10/10/96 |
| 58 | 103 | 11/12/96 |

PostgreSQL'de kurulum (bölüm boyunca SQL karşılıkları bunun üstünde çalışır):

```sql
CREATE TABLE S1 (sid INTEGER PRIMARY KEY, sname VARCHAR(20), rating INTEGER, age REAL);
CREATE TABLE S2 (LIKE S1 INCLUDING ALL);
CREATE TABLE R1 (sid INTEGER, bid INTEGER, day DATE, PRIMARY KEY (sid, bid, day));

INSERT INTO S1 VALUES (22, 'dustin', 7, 45.0), (31, 'lubber', 8, 55.5), (58, 'rusty', 10, 35.0);
INSERT INTO S2 VALUES (28, 'yuppy', 9, 35.0), (31, 'lubber', 8, 55.5),
                      (44, 'guppy', 5, 35.0), (58, 'rusty', 10, 35.0);
INSERT INTO R1 VALUES (22, 101, '1996-10-10'), (58, 103, '1996-11-12');
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (veri Ramakrishnan & Gehrke Fig. 4.1–4.3).

### 7.4 Operatör listesi

| Tür | Operatör | Sembol | Ne yapar |
|---|---|---|---|
| Temel | Selection | $\sigma$ | Relation'dan **satırların** bir alt kümesini seçer |
| Temel | Projection | $\pi$ | İstenmeyen **sütunları** siler |
| Temel | Cross-product | $\times$ | İki relation'ı birleştirir (her satır her satırla) |
| Temel | Set-difference | $-$ | 1. relation'da olup 2.'de olmayan tuple'lar |
| Temel | Union | $\cup$ | 1. relation'da **veya** 2.'de olan tuple'lar |
| Ek | Intersection | $\cap$ | Her ikisinde de olan tuple'lar |
| Ek | Join | $\bowtie$ | Cross-product + selection (+ projection) |
| Ek | Division | $/$ | "hepsi" (for all) sorguları |
| Ek | Renaming | $\rho$ | Relation'a / sütunlara yeni ad |

- Ek operatörler temel operatörlerle ifade edilebilir (kısaltmadır) ama çok kullanışlıdır:
    - $R \cap S = R - (R - S)$
    - $R \bowtie_c S = \sigma_c(R \times S)$
    - Division: Bölüm 7.11.
- Her operasyon bir relation döndürdüğü için operasyonlar **iç içe yazılabilir**.

### 7.5 Projection $\pi$

- Girdi **tek bir** relation instance.
- Projection listesinde olmayan attribute'ları siler.
- Sonucun schema'sı tam olarak projection listesindeki alanları, girdideki **aynı adlarıyla** içerir.

$$
\pi_{sname, rating}(S2)
$$

| sname | rating |
|---|---|
| yuppy | 9 |
| lubber | 8 |
| guppy | 5 |
| rusty | 10 |

$$
\pi_{age}(S2)
$$

| age |
|---|
| 35.0 |
| 55.5 |

- Projection operatörü **duplicate'leri silmek zorunda** (Neden?) → Çünkü sonuç bir **relation**, yani bir **set**;
  set'te aynı eleman iki kez olamaz. $S2$'de üç kişi 35.0 yaşında ama sonuçta 35.0 bir kez var.
- Not: gerçek sistemler kullanıcı açıkça istemedikçe duplicate elimination **yapmaz** (Neden yapmaz?) →
  Duplicate silmek **pahalıdır** (sort ya da hash gerekir) ve çoğu zaman kullanıcı duplicate'leri görmek ister
  (ör. `AVG(age)` hesaplarken 35.0'ın üç kez sayılması gerekir).

```sql
SELECT sname, rating FROM S2;        -- duplicate yok zaten
SELECT age FROM S2;                  -- 35, 55.5, 35, 35  (bag!)
SELECT DISTINCT age FROM S2;         -- 35, 55.5          (RA'daki π)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 7.6 Selection $\sigma$

- Girdi **tek bir** relation instance.
- **Selection condition**'ı sağlayan satırları seçer. Koşul: attribute'lar ve sabitler arasında $<, \le, =, \ne,
  \ge, >$ karşılaştırmaları, $\land$ (and), $\lor$ (or), $\neg$ (not) ile birleştirilmiş.
- Sonuçta **duplicate yok!** (Neden?) → Girdi zaten bir set; set'in alt kümesi de set'tir. Selection yeni satır
  üretmez, sadece eler.
- Sonucun schema'sı girdinin schema'sıyla **aynı**.

$$
\sigma_{rating > 8}(S2)
$$

| sid | sname | rating | age |
|---|---|---|---|
| 28 | yuppy | 9 | 35.0 |
| 58 | rusty | 10 | 35.0 |

- Sonuç relation'ı başka bir RA operasyonunun **girdisi** olabilir:

$$
\pi_{sname, rating}(\sigma_{rating > 8}(S2))
$$

| sname | rating |
|---|---|
| yuppy | 9 |
| rusty | 10 |

```sql
SELECT sname, rating
FROM   S2
WHERE  rating > 8;
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

- Dikkat: SQL'deki `SELECT` = RA'daki **projection** $\pi$; RA'daki **selection** $\sigma$ = SQL'deki `WHERE`.
  İsim benzerliği sınavda en çok karıştırılan şey.

### 7.7 Union, intersection, set-difference

- Üçü de iki girdi relation alır ve girdiler **union-compatible** olmalıdır:
    - Aynı sayıda alan (field).
    - "Karşılık gelen" alanlar aynı tipte (sırayla, soldan sağa).
- Sonucun schema'sı? → Konvansiyon olarak **ilk relation'ın** schema'sı (alan adları birinciden gelir).

$S1 \cup S2$:

| sid | sname | rating | age |
|---|---|---|---|
| 22 | dustin | 7 | 45.0 |
| 31 | lubber | 8 | 55.5 |
| 58 | rusty | 10 | 35.0 |
| 44 | guppy | 5 | 35.0 |
| 28 | yuppy | 9 | 35.0 |

$S1 \cap S2$:

| sid | sname | rating | age |
|---|---|---|---|
| 31 | lubber | 8 | 55.5 |
| 58 | rusty | 10 | 35.0 |

$S1 - S2$:

| sid | sname | rating | age |
|---|---|---|---|
| 22 | dustin | 7 | 45.0 |

- $S1 \cup S2$'de lubber ve rusty iki relation'da da var ama sonuçta bir kez (set).
- Set-difference **değişmeli değil**: $S2 - S1$ = {yuppy, guppy}.

PostgreSQL'de set operasyonları:

```sql
query1 UNION [ALL] query2
query1 INTERSECT [ALL] query2
query1 EXCEPT [ALL] query2
```

> Kaynak: [PostgreSQL Documentation — 7.4. Combining Queries (UNION, INTERSECT, EXCEPT)](https://www.postgresql.org/docs/current/queries-union.html)
> — PostgreSQL 19

- Doküman: `UNION`, `DISTINCT` gibi duplicate'leri siler, `UNION ALL` kullanılmadıkça. `INTERSECT` ve `EXCEPT`
  için de aynı (`ALL` yoksa duplicate yok). İki sorgu "union compatible" olmalı: aynı sayıda kolon döndürmeli ve
  karşılık gelen kolonların tipleri uyumlu olmalı.
- Öncelik: parantez yoksa `UNION` ve `EXCEPT` soldan sağa, **`INTERSECT` daha sıkı bağlar**:
  `q1 UNION q2 INTERSECT q3` = `q1 UNION (q2 INTERSECT q3)`.
- RA'daki $-$ operatörünün SQL adı `EXCEPT` (Oracle'da `MINUS`).

```sql
SELECT * FROM S1 UNION     SELECT * FROM S2;   -- 5 satır
SELECT * FROM S1 INTERSECT SELECT * FROM S2;   -- lubber, rusty
SELECT * FROM S1 EXCEPT    SELECT * FROM S2;   -- dustin
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 7.8 Cross-product $\times$

- $S1 \times R1$: $S1$'in her satırı $R1$'in her satırıyla eşleştirilir.
- Sonucun schema'sı: $S1$ ve $R1$'in her alanı için bir alan; alan adları mümkünse "inherit" edilir.
- $|S1 \times R1| = |S1| \cdot |R1| = 3 \cdot 2 = 6$ satır; degree $4 + 3 = 7$.

| (sid) | sname | rating | age | (sid) | bid | day |
|---|---|---|---|---|---|---|
| 22 | dustin | 7 | 45.0 | 22 | 101 | 10/10/96 |
| 22 | dustin | 7 | 45.0 | 58 | 103 | 11/12/96 |
| 31 | lubber | 8 | 55.5 | 22 | 101 | 10/10/96 |
| 31 | lubber | 8 | 55.5 | 58 | 103 | 11/12/96 |
| 58 | rusty | 10 | 35.0 | 22 | 101 | 10/10/96 |
| 58 | rusty | 10 | 35.0 | 58 | 103 | 11/12/96 |

- Hem $S1$'de hem $R1$'de `sid` adında bir alan var → sütunlara isimle atıf yaparken **conflict** çıkar. Sonuçta bu
  iki alanın adı yok (tabloda parantezle gösterdim); sadece pozisyonla (1. ve 5. alan) anılabilir.
- Bunu şöyle düşün: cross-product, iki destenin her kartını her kartla yan yana koymak. Çoğu eşleşme anlamsız
  (dustin'in yanına rusty'nin rezervasyonu); anlamlı olanları seçmek için arkasından $\sigma$ gelir → join.

```sql
SELECT * FROM S1 CROSS JOIN R1;   -- ya da: SELECT * FROM S1, R1;
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. PostgreSQL dokümanı: `FROM T1 CROSS JOIN T2`,
> `FROM T1 INNER JOIN T2 ON TRUE` ve `FROM T1, T2` ile eşdeğerdir; N ve M satırlı tablolardan N * M satır çıkar
> ([7.2. Table Expressions](https://www.postgresql.org/docs/current/queries-table-expressions.html)).

### 7.9 Renaming $\rho$

- Bir relation schema'sını alır; **relation'a ve sütunlara** yeni ad verir.

$$
\rho\big(C(1 \to sid1,\ 5 \to sid2),\ S1 \times R1\big)
$$

- Okunuşu: $S1 \times R1$'in sonucuna $C$ adını ver; 1. alanın adı `sid1`, 5. alanın adı `sid2` olsun.
- Genel biçim: $\rho(R(\bar{F}), E)$ — $E$ ifadesinin sonucu $R$ adını alır, $\bar{F}$ "eski ad/pozisyon $\to$ yeni ad"
  listesi.
- SQL karşılığı: tablo için alias (`FROM Sailors S`), sütun için `AS` (`S1.sid AS sid1`), ara sonuç için
  `WITH C AS (...)`.

```sql
WITH C AS (
    SELECT S1.sid AS sid1, S1.sname, S1.rating, S1.age,
           R1.sid AS sid2, R1.bid, R1.day
    FROM   S1 CROSS JOIN R1
)
SELECT * FROM C WHERE sid1 = sid2;
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 7.10 Joins

#### Condition join (theta-join)

$$
R \bowtie_c S = \sigma_c(R \times S)
$$

- Sonucun schema'sı cross-product'ınkiyle **aynı**.
- Cross-product'tan **daha az tuple**; çoğu zaman daha verimli hesaplanabilir (bütün çarpımı üretmeden).
- Bazen **theta-join** denir ($\theta$ herhangi bir karşılaştırma).

$$
S1 \bowtie_{S1.sid < R1.sid} R1
$$

| (sid) | sname | rating | age | (sid) | bid | day |
|---|---|---|---|---|---|---|
| 22 | dustin | 7 | 45.0 | 58 | 103 | 11/12/96 |
| 31 | lubber | 8 | 55.5 | 58 | 103 | 11/12/96 |

- Nasıl bulduk: cross-product'ın 6 satırından $S1.sid < R1.sid$ olanları seçtik: (22 < 58), (31 < 58). (22 < 22)
  yanlış, (58 < ...) hiçbiri doğru değil.

#### Equi-join

- Condition join'in özel hâli: koşul $c$ **sadece eşitliklerden** oluşur.
- Sonucun schema'sı cross-product'a benzer, ama eşitlik belirtilen alanlardan **sadece bir kopya** kalır.

$$
S1 \bowtie_{sid} R1
$$

| sid | sname | rating | age | bid | day |
|---|---|---|---|---|---|
| 22 | dustin | 7 | 45.0 | 101 | 10/10/96 |
| 58 | rusty | 10 | 35.0 | 103 | 11/12/96 |

#### Natural join

- **Tüm ortak alanlar** üzerinde equi-join. Gösterim: $S1 \bowtie R1$ (alt indis yok).
- $S1$ ile $R1$'in tek ortak alanı `sid` olduğu için burada natural join = $S1 \bowtie_{sid} R1$.

```sql
-- condition (theta) join
SELECT * FROM S1 JOIN R1 ON S1.sid < R1.sid;

-- equi-join, ortak kolon tek kopya
SELECT * FROM S1 JOIN R1 USING (sid);

-- natural join (tüm aynı adlı kolonlar)
SELECT * FROM S1 NATURAL JOIN R1;
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. Join sözdizimi dokümandaki genel biçimle
> uyumludur:

```
T1 { [INNER] | { LEFT | RIGHT | FULL } [OUTER] } JOIN T2 ON boolean_expression
T1 { [INNER] | { LEFT | RIGHT | FULL } [OUTER] } JOIN T2 USING ( join column list )
T1 NATURAL { [INNER] | { LEFT | RIGHT | FULL } [OUTER] } JOIN T2
```

> Kaynak: [PostgreSQL Documentation — 7.2. Table Expressions](https://www.postgresql.org/docs/current/queries-table-expressions.html)
> — PostgreSQL 19, 7.2.1.1 Joined Tables

- Tuzak: `NATURAL JOIN` adı aynı olan **her** kolonu eşitler. Yarın iki tabloya da `updated_at` eklenirse sorgu
  sessizce bozulur. Pratikte `USING` ya da `ON` tercih edilir.

### 7.11 Division $/$

- Primitive (temel) operatör olarak desteklenmez, ama şu tip sorgular için kullanışlıdır:
  **"Find sailors who have reserved all boats."**
- $A$'nın iki alanı olsun, $x$ ve $y$; $B$'nin sadece $y$ alanı olsun:

$$
A / B = \{\ \langle x \rangle \mid \forall \langle y \rangle \in B:\ \langle x, y \rangle \in A\ \}
$$

- Yani $A/B$, $B$'deki **her** $y$ tuple'ı (boat) için $A$'da bir $\langle x, y\rangle$ tuple'ı bulunan **tüm** $x$
  tuple'larını (sailors) içerir.
- Ya da: $A$'da bir $x$ değeriyle (sailor) ilişkili $y$ değerlerinin (boats) kümesi $B$'deki tüm $y$ değerlerini
  **içeriyorsa**, o $x$ değeri $A/B$'dedir.
- Genelde $x$ ve $y$ herhangi alan listeleri olabilir; $y$ = $B$'nin alanları, $x \cup y$ = $A$'nın alanları.
- Bunu şöyle düşün: $A$ "kim hangi pul koleksiyonundan hangi pulu topladı" listesi, $B$ "serinin tüm pulları".
  $A/B$, seriyi **tamamlamış** koleksiyonerler.

#### Division örnekleri

$A$ (sno, pno): (s1,p1), (s1,p2), (s1,p3), (s1,p4), (s2,p1), (s2,p2), (s3,p2), (s4,p2), (s4,p4)

| $B$ | $B$'nin içeriği | $A/B$ | Neden |
|---|---|---|---|
| $B1$ | {p2} | {s1, s2, s3, s4} | Herkeste p2 var |
| $B2$ | {p2, p4} | {s1, s4} | s2 ve s3'te p4 yok |
| $B3$ | {p1, p2, p4} | {s1} | s4'te p1 yok, s2'de p4 yok |

#### Division'ı temel operatörlerle ifade etmek

- Fikir: "Diskalifiye edilen" $x$'leri bul. Bir $x$, $B$'deki bir $y$ ile $A$'da eşleşmiyorsa diskalifiye.

$$
\text{Disqualified} = \pi_x\big((\pi_x(A) \times B) - A\big)
$$

$$
A / B = \pi_x(A) - \text{Disqualified}
$$

- Adımlar:
    1. $\pi_x(A) \times B$: "herkes her şeyi yapmış olsaydı" tablosu.
    2. $- A$: bu hayali tablodan gerçekte olanları çıkar → kalanlar "eksik" çiftler.
    3. $\pi_x$: eksiği olan $x$'ler = diskalifiye.
    4. Tüm $x$'lerden diskalifiyeleri çıkar.
- Bu yöntem Quiz 3 Q9 ve Quiz 5 Q5'in ta kendisi (Bölüm 8).

SQL'de division yok; iki klasik yazım (Bölüm 11'de ayrıntılı):

```sql
-- "NOT EXISTS ... EXCEPT": hiç eksiği olmayan x
SELECT DISTINCT a.x
FROM   A a
WHERE  NOT EXISTS (
         SELECT y FROM B
         EXCEPT
         SELECT a2.y FROM A a2 WHERE a2.x = a.x
       );

-- sayma yöntemi
SELECT x
FROM   A
WHERE  y IN (SELECT y FROM B)
GROUP  BY x
HAVING COUNT(DISTINCT y) = (SELECT COUNT(*) FROM B);
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 7.12 RA ↔ SQL eşleme tablosu

| RA | Anlamı | SQL (PostgreSQL) |
|---|---|---|
| $\sigma_{c}(R)$ | Satır seç | `SELECT * FROM R WHERE c` |
| $\pi_{a,b}(R)$ | Sütun seç (set) | `SELECT DISTINCT a, b FROM R` |
| $R \times S$ | Cross-product | `SELECT * FROM R CROSS JOIN S` / `FROM R, S` |
| $R \bowtie_{c} S$ | Condition join | `SELECT * FROM R JOIN S ON c` |
| $R \bowtie_{a} S$ | Equi-join | `SELECT * FROM R JOIN S USING (a)` |
| $R \bowtie S$ | Natural join | `SELECT * FROM R NATURAL JOIN S` |
| $R \cup S$ | Union | `SELECT * FROM R UNION SELECT * FROM S` |
| $R \cap S$ | Intersection | `... INTERSECT ...` |
| $R - S$ | Set-difference | `... EXCEPT ...` |
| $\rho(T(a \to b), R)$ | Renaming | `FROM R AS T`, `a AS b`, `WITH T AS (...)` |
| $A / B$ | Division | `NOT EXISTS (... EXCEPT ...)` ya da `GROUP BY ... HAVING COUNT(...) = (...)` |

- Fark: RA set semantiği kullanır, SQL bag (multiset). SQL `SELECT` duplicate silmez (`DISTINCT` gerekir);
  `UNION`/`INTERSECT`/`EXCEPT` ise varsayılan olarak siler (`ALL` ile silmez).
- SQL'in RA'da olmayan şeyleri: aggregation (`COUNT`, `SUM`, `MAX`...), `GROUP BY`, `ORDER BY`, NULL ve
  three-valued logic, outer join'ler. (Genişletilmiş RA'da $\gamma$ (grouping) ve outer join operatörleri var.)

### Sık yapılan hatalar / sınav tuzakları

- $\sigma$ ile $\pi$'yi karıştırmak: $\sigma$ satır (rows) eler, $\pi$ sütun (columns) eler. SQL'in `SELECT`'i
  $\pi$'dir.
- $\pi$'nin duplicate sildiğini unutmak ($\pi_{age}(S2)$ iki satır, dört değil).
- Union-compatible olmayan relation'ları birleştirmeye çalışmak ($\pi_{sid}(S) \cup \pi_{sname}(S)$ tip uyumsuz).
- Cross-product sonrası iki `sid` alanına isimle atıf yapmak; önce $\rho$ ile yeniden adlandır.
- Equi-join'de ortak alanın iki kopya kaldığını sanmak (tek kopya kalır); condition join'de ise iki kopya kalır.
- Division'da $B$'nin şemasını yanlış seçmek: $A$'dan önce $\pi_{sid,bid}$ al, $B$'den $\pi_{bid}$ al; aksi hâlde
  (ör. Reserves'teki `day` da kalırsa) sonuç yanlış olur.
- Union'ın tanımını "1. relation'da **ve** 2.'de" diye ezberlemek; bu intersection'ın tanımı. Union = "**veya**".

### Endüstride

- `EXPLAIN` çıktısı aslında bir RA ağacıdır: `Seq Scan` + `Filter` = $\sigma$, `Hash Join` / `Merge Join` /
  `Nested Loop` = $\bowtie$, `Unique` / `HashAggregate` = duplicate elimination. Optimizer, RA eşdeğerlik
  kurallarıyla (ör. selection'ı join'den önce itmek — "selection pushdown") planı yeniden yazar.
- Spark DataFrame API'si RA'nın kendisi gibidir: `filter` = $\sigma$, `select` = $\pi$, `join`, `union`,
  `crossJoin`, `exceptAll`, `intersect`.
- Pandas karşılıkları: `df[df.rating > 8]` = $\sigma$, `df[["sname"]].drop_duplicates()` = $\pi$, `merge` = join,
  `pd.concat(...).drop_duplicates()` = $\cup$.

### Kaynaklar

- E. F. Codd (1970). "A Relational Model of Data for Large Shared Data Banks." *CACM* 13(6): 377–387.
  [doi:10.1145/362384.362685](https://doi.org/10.1145/362384.362685)
- E. F. Codd (1972). "Relational Completeness of Data Base Sublanguages." *Database Systems*, Courant Computer
  Science Symposia 6, Prentice-Hall, 65–98. (IBM Research Report RJ987.)
- Ramakrishnan & Gehrke, *Database Management Systems*, 3rd ed. — Chapter 4 (Relational Algebra and Calculus),
  Section 4.2. [Kitap sayfası](https://pages.cs.wisc.edu/~dbbook/)
- Silberschatz, Korth, Sudarshan, *Database System Concepts*, 7th ed. — Section 2.6 ve Chapter 2 (The Relational
  Algebra). [db-book.com](https://db-book.com/)
- PostgreSQL Docs: [7.2 Table Expressions](https://www.postgresql.org/docs/current/queries-table-expressions.html),
  [7.4 Combining Queries](https://www.postgresql.org/docs/current/queries-union.html)
