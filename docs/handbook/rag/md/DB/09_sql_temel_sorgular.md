---
course: DB
course_title: "Database Systems (CS 306)"
title: "9. SQL — Temel Sorgu Yapısı ve Set Operasyonları"
language: tr
source: DB/09_sql_temel_sorgular.md
covers:
  - "`SELECT [DISTINCT] ... FROM ... WHERE ...` ve **conceptual evaluation strategy**"
  - "Range variable'lar (alias) ve self-join (supervisor örneği)"
  - "Aritmetik ifadeler, `AS`, `LIKE` ile string pattern matching"
  - "`UNION`, `EXCEPT`, `INTERSECT`; \"red **and** green\" sorgusunun cross-product üzerinden anlaşılması"
sections:
  - {line: 32, title: "9.1 Temel sorgu yapısı"}
  - {line: 50, title: "9.2 Conceptual evaluation strategy"}
  - {line: 91, title: "9.3 Range variables"}
  - {line: 133, title: "9.4 Expressions ve strings"}
  - {line: 174, title: "9.5 Set operasyonları: UNION, EXCEPT, INTERSECT"}
  - {line: 260, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 270, title: "Endüstride"}
  - {line: 279, title: "Kaynaklar"}
---

## 9. SQL — Temel Sorgu Yapısı ve Set Operasyonları

**Bu bölümde:**

- `SELECT [DISTINCT] ... FROM ... WHERE ...` ve **conceptual evaluation strategy**
- Range variable'lar (alias) ve self-join (supervisor örneği)
- Aritmetik ifadeler, `AS`, `LIKE` ile string pattern matching
- `UNION`, `EXCEPT`, `INTERSECT`; "red **and** green" sorgusunun cross-product üzerinden anlaşılması

### 9.1 Temel sorgu yapısı

- SQL, relational veriyi sorgulamak için bir **standart**.

```sql
SELECT [DISTINCT] attribute-list
FROM   relation-list
WHERE  condition
```

- `relation-list`: relation adları listesi (her birine opsiyonel bir **range variable** verilebilir).
- `attribute-list`: `relation-list`'teki relation'ların attribute'larından bir liste ($\pi$'deki liste).
- `condition`: karşılaştırmalar (`Attr op const` ya da `Attr1 op Attr2`; `op` şunlardan biri:
  $<, >, =, \le, \ge, \ne$ — SQL'de `<`, `>`, `=`, `<=`, `>=`, `<>`), `AND`, `OR`, `NOT` ile birleştirilir ($\sigma$'daki
  koşul).
- `DISTINCT` opsiyonel bir keyword; duplicate'lerin silineceğini belirtir. **Yazılmazsa duplicate elimination
  yapılmaz** (RA'dan farkı: SQL bag semantiği).

### 9.2 Conceptual evaluation strategy

- Bir SQL sorgusunun anlamı (semantiği) şu kavramsal değerlendirme stratejisiyle tanımlanır:
    1. `relation-list`'in **cross-product**'ını hesapla.
    2. Koşulları (`WHERE`) sağlamayan tuple'ları **at**.
    3. `attribute-list`'teki attribute'ları **göster** (diğerlerini sil).
    4. `DISTINCT` belirtilmişse duplicate satırları sil.
- RA karşılığı:

$$
\text{SELECT DISTINCT } L \text{ FROM } R_1, \ldots, R_n \text{ WHERE } C \;\equiv\; \pi_L\big(\sigma_C(R_1 \times \cdots \times R_n)\big)
$$

- Bu strateji muhtemelen bir sorguyu hesaplamanın **en verimsiz yolu**! Optimizer aynı cevabı veren daha verimli
  stratejiler bulur. Ama sorgunun **ne döndüreceğini** düşünürken hep bu adımları kafanda çalıştır.
- Bunu şöyle düşün: conceptual evaluation, matematik sınavındaki "tanım"dır; optimizer ise kısayol. Kısayol ne kadar
  akıllı olursa olsun tanımla aynı sonucu vermek zorunda.

#### Örnek: boat #103'ü rezerve edenlerin adları

```sql
SELECT sname
FROM   Sailors, Reserves
WHERE  Sailors.sid = Reserves.sid AND bid = 103;
```

Küçük instance ($S1$ ve $R1$) üzerinde adım adım:

| (sid) | sname | rating | age | (sid) | bid | day |
|---|---|---|---|---|---|---|
| 22 | dustin | 7 | 45.0 | 22 | 101 | 10/10/96 |
| 22 | dustin | 7 | 45.0 | 58 | 103 | 11/12/96 |
| 31 | lubber | 8 | 55.5 | 22 | 101 | 10/10/96 |
| 31 | lubber | 8 | 55.5 | 58 | 103 | 11/12/96 |
| 58 | rusty | 10 | 35.0 | 22 | 101 | 10/10/96 |
| **58** | **rusty** | **10** | **35.0** | **58** | **103** | **11/12/96** |

1. Cross-product: 6 satır.
2. `Sailors.sid = Reserves.sid AND bid = 103`: sadece son satır kalır.
3. `sname`: **rusty**.

### 9.3 Range variables

```sql
SELECT S.sname
FROM   Sailors S, Reserves R
WHERE  S.sid = R.sid AND bid = 103;
```

- `S` ve `R` **range variable** (alias). İlk yazımla (tablo adlarıyla) aynı sonuç.
- Sadece bir alan adı belirsizse gerekir, ama **iyi stil**: her zaman kullan.
- **Bir tabloyu kendisiyle join'lerken range variable zorunludur!** (RA'daki $\rho$'nun karşılığı.)

#### Self-join örneği: supervisor'lar (ER flashback)

- Bölüm 6.8 / Quiz 5 Q4'teki ER: `Student(sid, sname, gpa)`, unary `supervise` relationship (roller supervisor /
  supervisee). Tek tabloya çevrilmiş hâli:
- `STUDENTS(SID, SNAME, GPA, SUPERID)` — `SUPERID`, `STUDENTS.SID`'e refer eden FK.
- Sorgu: "Find names of students who are a supervisor of some student."

```sql
CREATE TABLE STUDENTS (
    SID     INTEGER PRIMARY KEY,
    SNAME   VARCHAR(20),
    GPA     REAL,
    SUPERID INTEGER REFERENCES STUDENTS (SID)
);
INSERT INTO STUDENTS VALUES (2, 'Ayse', 4.0, NULL);   -- önce supervisor (FK)
INSERT INTO STUDENTS VALUES (1, 'Ali', 2.0, 2), (3, 'Veli', 3.0, 2);

SELECT DISTINCT S2.SNAME
FROM   STUDENTS S1, STUDENTS S2
WHERE  S1.SUPERID = S2.SID;
--  sname
-- -------
--  Ayse
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (instance Quiz 4'teki tablo).

- `S1` = supervisee rolü, `S2` = supervisor rolü. `DISTINCT` olmazsa Ayse iki kez çıkar (iki kişiyi supervise
  ediyor).

### 9.4 Expressions ve strings

- Sorgu: Adı **B ile başlayıp B ile biten** ve **en az üç karakter** içeren sailor'lar için (yaş, yaş − 5, 2 × yaş)
  üçlülerini bul.

```sql
SELECT S.age, S.age - 5 AS age1, 2 * S.age AS age2
FROM   Sailors S
WHERE  S.sname LIKE 'B_%B';
```

- Alan adlandırmanın iki yolu: `AS` ve `=`. Slayttaki `age1 = S.age - 5` biçimi SQL Server'a özgü; PostgreSQL'de
  çalışmaz (`age1 = ...` bir boolean karşılaştırma olarak okunur ve `age1` kolonu bulunamaz). Standart yol `AS`.
- `LIKE` string matching için:
    - `_` herhangi **bir** karakter,
    - `%` **0 ya da daha fazla** keyfi karakter.
    - `'B_%B'` = B + (tam bir karakter) + (herhangi sayıda) + B → en az 3 karakter.
- Tuzak: `LIKE` **case-sensitive**. Sailors'taki `Bob` 'b' ile bitiyor → `'B_%B'` ile eşleşmez; sonuç **boş**.
  Büyük/küçük harf duyarsız için PostgreSQL'de `ILIKE` ya da `upper(S.sname) LIKE 'B_%B'`.

PostgreSQL dokümanından:

```
string LIKE pattern [ESCAPE escape-character]
string NOT LIKE pattern [ESCAPE escape-character]
```

```
'abc' LIKE 'abc'    true
'abc' LIKE 'a%'     true
'abc' LIKE '_b_'    true
'abc' LIKE 'c'      false
```

> Kaynak: [PostgreSQL Documentation — 9.7. Pattern Matching](https://www.postgresql.org/docs/current/functions-matching.html)
> — PostgreSQL 19, 9.7.1 LIKE

- Doküman: `_` tek bir karakterle, `%` sıfır ya da daha fazla karakter dizisiyle eşleşir. `ILIKE` standart değil,
  PostgreSQL extension'ı; aktif locale'e göre case-insensitive eşleşme yapar.
- `LIKE` pattern'i tüm string'i kapsamalı: `'abc' LIKE 'c'` false, çünkü `%` yok.

### 9.5 Set operasyonları: UNION, EXCEPT, INTERSECT

#### Red **or** green boat rezerve edenler

- İki yol:

```sql
SELECT R.sid
FROM   Boats B, Reserves R
WHERE  R.bid = B.bid AND (B.color = 'red' OR B.color = 'green');
```

```sql
SELECT R.sid
FROM   Boats B, Reserves R
WHERE  R.bid = B.bid AND B.color = 'red'
UNION
SELECT R.sid
FROM   Boats B, Reserves R
WHERE  R.bid = B.bid AND B.color = 'green';
```

- `UNION`: union-compatible iki tuple kümesinin (kendileri SQL sorgularının sonucu) birleşimini hesaplar.
- Fark: ilk sorgu duplicate döndürür (22 numara dört kez), `UNION` duplicate'leri siler → {22, 31, 64, 74}.

#### UNION yerine EXCEPT koyarsak?

```sql
SELECT R.sid
FROM   Boats B, Reserves R
WHERE  R.bid = B.bid AND B.color = 'red'
EXCEPT
SELECT R.sid
FROM   Boats B, Reserves R
WHERE  R.bid = B.bid AND B.color = 'green';
```

- `EXCEPT`: union-compatible iki kümenin **set difference**'ı.
- Anlamı: red boat rezerve etmiş ama **hiç green boat rezerve etmemiş** sailor'lar. $S3/R2/B1$ ile:
  {22, 31, 64} − {22, 31, 74} = **{64}**.

#### Red **and** green boat rezerve edenler

- OR'u AND'e çevirmek (`B.color = 'red' AND B.color = 'green'`) **boş küme** verir: tek bir boat satırının rengi
  aynı anda iki şey olamaz. İki **ayrı** boat'a ve iki **ayrı** rezervasyona ihtiyaç var.
- Küçük instance ile anlayalım: $B1$ = {(b1, red), (b2, grn)}, $R1$ = {(s1, b1), (s1, b2), (s2, b1)}.
    - $B1 \times R1$ = 6 satır. Bir boat ile bir rezervasyonu eşleştirir, ama "iki farklı rezervasyon" yok.
    - İkinci kopyalar: $B2 \times R2 \times B1 \times R1$ = $2 \cdot 3 \cdot 2 \cdot 3 = 36$ satır. Artık her satır
      "(rezervasyon 2, boat 2, rezervasyon 1, boat 1)" dörtlüsü.
    - Koşul: aynı sailor (`R1.sid = R2.sid`), rezervasyon–boat eşleşmeleri (`R1.bid = B1.bid`, `R2.bid = B2.bid`),
      biri red, öteki green.
    - Kalan satır: R1 = (s1, b1), B1 = (b1, red), R2 = (s1, b2), B2 = (b2, grn) → **s1**. s2'nin sadece red
      rezervasyonu var.

```sql
SELECT R1.sid
FROM   Boats B1, Reserves R1, Boats B2, Reserves R2
WHERE  R1.sid = R2.sid AND R1.bid = B1.bid AND R2.bid = B2.bid
  AND  (B1.color = 'red' AND B2.color = 'green');
```

- Slaytta `SELECT R.sid` yazıyor ama FROM'da `R` adlı bir range variable yok; `R1.sid` (ya da `R2.sid`) olmalı.
- Alternatif, `INTERSECT` ile (RA'daki $\cap$):

```sql
SELECT R.sid
FROM   Boats B, Reserves R
WHERE  R.bid = B.bid AND B.color = 'red'
INTERSECT
SELECT R.sid
FROM   Boats B, Reserves R
WHERE  R.bid = B.bid AND B.color = 'green';
--  sid
-- -----
--   22
--   31
```

- `INTERSECT`: union-compatible iki kümenin kesişimi. SQL/92 standardında var ama slayta göre "bazı sistemler
  desteklemiyor" — bu artık büyük ölçüde geçmişte kaldı: MySQL `INTERSECT` ve `EXCEPT`'i **8.0.31** (2022) sürümünde
  ekledi; PostgreSQL, Oracle (`MINUS`), SQL Server destekliyor.
- Sınavda dikkat: `SELECT S.sname` ile `INTERSECT` yaparsan Bölüm 8.4'teki iki-Horatio tuzağına düşersin; key
  (`sid`) üzerinden kesiştir, sonra isimleri join'le.

PostgreSQL set operasyonu sözdizimi ve öncelik kuralları Bölüm 7.7'de (dokümandan alıntı).

### Sık yapılan hatalar / sınav tuzakları

- `DISTINCT` yazmadan sonucun set olduğunu sanmak.
- Conceptual evaluation sırasını karıştırmak: önce FROM (cross-product), sonra WHERE, en son SELECT. Bu yüzden
  SELECT'te verdiğin alias'ı (`AS age1`) WHERE'de kullanamazsın.
- String'i çift tırnakla yazmak; `LIKE`'ın case-sensitive olduğunu unutmak.
- "Red and green"i tek satırda AND ile yazmak.
- Self-join'de range variable kullanmamak ya da hangi kopyanın hangi rolü oynadığını karıştırmak.
- `UNION` (duplicate siler) ile `UNION ALL` (silmez) farkı; `UNION ALL` daha hızlıdır.

### Endüstride

- `UNION ALL` ETL'de en sık kullanılan set operasyonu (farklı kaynaklardan gelen aynı şemalı tabloları alt alta
  eklemek). Gereksiz `UNION` (sort/hash ile dedup) büyük tablolarda pahalıdır.
- `EXCEPT` data quality testlerinde çok kullanışlı: "kaynakta olup hedefte olmayan satırlar" =
  `SELECT ... FROM source EXCEPT SELECT ... FROM target`.
- Pattern matching için büyük veride `LIKE '%abc%'` index kullanamaz; PostgreSQL'de `pg_trgm` extension'ı ile
  trigram GIN index çözümü var.

### Kaynaklar

- Ramakrishnan & Gehrke, *Database Management Systems*, 3rd ed. — Sections 5.2–5.3 (The Form of a Basic SQL
  Query; UNION, INTERSECT, and EXCEPT). [Kitap sayfası](https://pages.cs.wisc.edu/~dbbook/)
- Silberschatz, Korth, Sudarshan, *Database System Concepts*, 7th ed. — Chapter 3 (Introduction to SQL).
  [db-book.com](https://db-book.com/)
- PostgreSQL Docs: [9.7 Pattern Matching](https://www.postgresql.org/docs/current/functions-matching.html),
  [7.4 Combining Queries](https://www.postgresql.org/docs/current/queries-union.html)
- MySQL 8.0 Release Notes, 8.0.31 (INTERSECT ve EXCEPT desteği):
  [dev.mysql.com](https://dev.mysql.com/doc/relnotes/mysql/8.0/en/news-8-0-31.html)
