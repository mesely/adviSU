---
course: DB
course_title: "Database Systems (CS 306)"
title: "1. Giriş — Neden DBMS?"
language: tr
source: DB/01_giris_dbms.md
covers:
  - "Dersin (CS 306 Database Systems) haritası: tasarım tarafı (ER → relational → normal forms → SQL) ve sistem tarafı (index, transaction, recovery)"
  - "Veriyi düz dosyada (`Students.txt`) tutmanın neden patladığı"
  - "DBMS'in ne yaptığı: create / populate / query / concurrency / recovery"
  - "İlk `CREATE TABLE`, `INSERT`, `SELECT` (PostgreSQL ile çalışır hâli)"
  - "Dönem boyunca kullanılan örnek uygulama: Company database (Elmasri & Navathe)"
sections:
  - {line: 34, title: "1.1 Dersin haritası"}
  - {line: 54, title: "1.2 Neden DBMS'e ihtiyacımız var?"}
  - {line: 112, title: "1.3 İlk örnek: kütüphane"}
  - {line: 192, title: "1.4 Dönem boyu kullanılan örnek: Company database"}
  - {line: 219, title: "1.5 Günün esprileri (slayttan)"}
  - {line: 226, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 234, title: "Endüstride"}
  - {line: 244, title: "Kaynaklar"}
---

## 1. Giriş — Neden DBMS?

**Bu bölümde:**

- Dersin (CS 306 Database Systems) haritası: tasarım tarafı (ER → relational → normal forms → SQL) ve sistem tarafı (index, transaction, recovery)
- Veriyi düz dosyada (`Students.txt`) tutmanın neden patladığı
- DBMS'in ne yaptığı: create / populate / query / concurrency / recovery
- İlk `CREATE TABLE`, `INSERT`, `SELECT` (PostgreSQL ile çalışır hâli)
- Dönem boyunca kullanılan örnek uygulama: Company database (Elmasri & Navathe)

### 1.1 Dersin haritası

- Ders kitabı: Ramakrishnan & Gehrke, *Database Management Systems*, 3rd edition ("inek kitabı"). Slaytların çoğu
  bu kitabın slaytlarından uyarlanmış; Sailors–Boats–Reserves örnekleri ve Figure 4.15–4.17 doğrudan kitaptan.
- Ders iki büyük parçadan oluşuyor:

| Parça | Konular | Bu handbook'ta |
|---|---|---|
| Database application tasarlamak | Conceptual design (ER model), Relational Model, ER → Relational mapping, Relational Algebra, SQL, Functional Dependencies, Normal Forms | Bölüm 1–19 (bu yarı) |
| Database system kavramları | Data Storage & Indexing, Transaction Management, Concurrency Control, Crash Recovery | İkinci yarı |
| Yeni nesil depolama | Document databases, key-value stores | Sadece tanıtım düzeyinde anıldı |

- Hocanın vurgusu: yeni nesil (NoSQL) sistemleri öğrenirken "conventional SQL databases are not obsolete" — yani
  klasik relational DB'ler hâlâ işin omurgası.
- Proje akışı (dersin kendi sırası, tasarım sürecinin de özeti):
    1. Gerçek hayattan bir uygulama seç, bir sayfalık gereksinim (requirements) yaz.
    2. Entity listesini çıkar, ER diagram çiz, constraint'leri (key, participation vb.) yaz.
    3. ER'ı relational model'e çevir, tabloları oluştur, sorguları yaz.
- Quizler "birlikte öğrenme" amaçlı kısa alıştırmalar; bu handbook'ta her quiz ilgili bölümün sonunda çözümlü.

### 1.2 Neden DBMS'e ihtiyacımız var?

- Bilgisayarlar başta **number crunching** (sayısal hesap) için geliştirildi. Zamanla veri saklamak ve işlemek,
  bilimsel hesap kadar önemli hâle geldi.
- Senaryo: öğrenciler, dersler ve öğrencilerin derslere kaydı (enrollment) hakkında bilgi tutacağız.

#### İlk akla gelen çözüm: dosyalarda tutmak

Üç ayrı metin dosyası düşün:

| `Students.txt` | | `Courses.txt` | | `Enrollment.txt` | |
|---|---|---|---|---|---|
| 00009374 | Gence Özer | CS306 | Database Systems | 00009374 | CS306 |
| 00011749 | Francesco Verdoja | CS201 | Intro to Comp | 00011749 | CS306 |
| 00009054 | Umut Öztok | CS204 | Advanced Prog. | 00009054 | CS306 |
| 00010562 | Selen Başol | MS304 | Manuf Sys | 00010562 | CS999 |
| ... | ... | | | 12345678 | CS201 |
| 00009374 | Bence Gözer | | | | |

Slayttaki dosyalara bilerek "bozuk" satırlar konmuş; dosya sistemi bunların hiçbirine itiraz etmez:

- **Aynı id iki kişide:** `00009374` hem Gence Özer'de hem Bence Gözer'de. Dosyada "id unique olmalı" diye bir kural
  koyamazsın → DBMS'te bunun adı **primary key constraint**.
- **Olmayan derse kayıt:** `00010562 → CS999`. `Courses.txt`'te CS999 yok → DBMS'te **foreign key constraint**
  (referential integrity) bunu reddeder.
- **Olmayan öğrencinin kaydı:** `12345678 → CS201`. Aynı problem, diğer yönden (dangling reference).
- **Sorgu yazmak zor:** "Umut Öztok'un aldığı derslerin *adları* neler?" ya da "CS201'e kayıtlı öğrencilerin *adları*
  neler?" sorusu için üç dosyayı açıp, satır satır okuyup, id'leri elle eşleştiren bir program yazman gerekir.
  Her yeni soru = yeni program.

Bunu şöyle düşün: dosya çözümü, bütün evrakı tek bir çekmeceye atmak gibi. Kâğıtlar orada ama "şu kişinin tüm
faturaları" dediğinde çekmeceyi baştan sona karıştırırsın, kimse de yanlış evrak koymana engel olmaz. DBMS ise
arşiv memuru: evrakı kurala göre kabul eder, sorduğunu bulup getirir, iki kişi aynı anda gelirse sıraya sokar,
yangın çıkarsa kopyadan geri yükler.

#### DBMS ne kazandırıyor?

- **Data model ve storage'ı querying'den soyutlar (abstraction):** sen "ne istediğini" söylersin, veri diskte nasıl
  duruyor, hangi sırayla okunacak — onu DBMS düşünür.
- Veri miktarı ve çeşidi arttı: image/audio/video, genome data, customer transactions. Bunları yönetmek için
  Database Management System'ler geliştirildi.
- Mimari tek cümleyle: **User → DBMS → Database**. Kullanıcı (ya da uygulama) veritabanına doğrudan dokunmaz; araya
  DBMS girer.
- DBMS de işletim sistemi gibi bir **system program**'dır. Bize şunları sağlar:
    - Create a database (şema tanımı)
    - Populate the database (veri yükleme)
    - Query the database (sorgulama)
    - Birden fazla kullanıcının aynı anda kullanması (**concurrency**)
    - Bir şey ters gidince veriyi kurtarma (**recovery**)

#### Neden "database bilen insan" lazım?

- Yazılım projelerinin çoğunda bir database bileşeni var.
- Birinin database'i **tasarlaması** gerekir (ER, normal forms).
- Birinin **maintain / tune** etmesi gerekir (index, query optimization).
- Birinin veriyi çeken **query**'leri yazması gerekir (SQL).
- Sistem çöktüğünde **recovery** sürecini yönetecek biri gerekir (slayttaki örnek: gümrük sisteminin çökmesi).

### 1.3 İlk örnek: kütüphane

- Kütüphane için database: kitaplar ve kimin ödünç aldığı.
- Bir kitap hakkında ne bilmemiz gerekir? Name, Author, Publisher, Year.
- Her kitap için bu bilgiyi tutarız → relation schema: `Book(Name, Author, Publisher, Year)`.
- Bu fikir — veriyi satır ve sütunlardan oluşan **relation**'larda (tablolarda) tutmak — E. F. Codd'un 1970
  makalesinden geliyor: "A Relational Model of Data for Large Shared Data Banks", *Communications of the ACM*
  13(6), June 1970, pp. 377–387.

| name | author | publisher | year |
|---|---|---|---|
| Kyle's Mom | Eric McCarthy | Chef | 2001 |
| Death becomes him | Kenny Grave | Mr. Garrison | 2000 |

Slayttaki ifadelerin PostgreSQL'de çalışan hâli (tablo oluştur → satır ekle → sorgula):

```sql
CREATE TABLE book (
    name      varchar(20),
    author    varchar(20),
    publisher varchar(20),
    year      integer
);

INSERT INTO book VALUES ('Kyle''s Mom', 'Eric McCarthy', 'Chef', 2001);
INSERT INTO book VALUES ('Death becomes him', 'Kenny Grave', 'Mr. Garrison', 2000);

SELECT name
FROM book
WHERE publisher = 'Chef';
```

```
    name
------------
 Kyle's Mom
(1 row)
```

> Not: bu örnek dokümantasyondan değil, slayttaki örneğin düzeltilmiş hâlidir (açıklama amaçlı yazıldı).

- Dikkat edilecek iki şey:
    - `INSERT INTO book (...)` yetmez, **`VALUES`** anahtar kelimesi gerekir.
    - String içindeki tek tırnak iki tırnakla kaçırılır: `'Kyle''s Mom'`. Slayttaki "kıvrık" tırnaklar (‘ ’) SQL'de
      geçerli değil; düz tek tırnak `'` kullanılır.

PostgreSQL dokümanının kendi "ilk tablo" örneği de aynı üç adımı izler:

```sql
CREATE TABLE weather (
    city            varchar(80),
    temp_lo         int,           -- low temperature
    temp_hi         int,           -- high temperature
    prcp            real,          -- precipitation
    date            date
);
```

> Kaynak: [2.3. Creating a New Table](https://www.postgresql.org/docs/current/tutorial-table.html) — PostgreSQL 19 documentation

```sql
INSERT INTO weather VALUES ('San Francisco', 46, 50, 0.25, '1994-11-27');
```

> Kaynak: [2.4. Populating a Table With Rows](https://www.postgresql.org/docs/current/tutorial-populate.html) — PostgreSQL 19 documentation

```sql
SELECT * FROM weather
    WHERE city = 'San Francisco' AND prcp > 0.0;
```

```
     city      | temp_lo | temp_hi | prcp |    date
---------------+---------+---------+------+------------
 San Francisco |      46 |      50 | 0.25 | 1994-11-27
(1 row)
```

> Kaynak: [2.5. Querying a Table](https://www.postgresql.org/docs/current/tutorial-select.html) — PostgreSQL 19 documentation

### 1.4 Dönem boyu kullanılan örnek: Company database

Elmasri & Navathe'nin *Fundamentals of Database Systems* kitabından alınan gereksinim metni. ER ve SQL
alıştırmalarının (EMPLOYEE, DEPARTMENT, PROJECT, WORKSON, DEPENDENT tabloları) kaynağı bu:

1. Şirket department'lara ayrılmış. Her department'ın unique bir adı, unique bir numarası ve onu yöneten belirli
   bir employee'si var. O employee'nin department'ı yönetmeye başladığı tarihi (start date) tutuyoruz. Bir
   department'ın birden fazla location'ı olabilir.
2. Bir department birkaç project'i kontrol eder; her project'in unique adı, unique numarası ve tek bir location'ı var.
3. Her employee için name, Social Security number, address, salary, sex ve birth date tutulur. Bir employee tek bir
   department'a atanır ama birden fazla project'te çalışabilir (bu project'ler aynı department'a ait olmak zorunda
   değil). Employee'nin her project'te haftada kaç saat çalıştığını ve her employee'nin doğrudan supervisor'ını
   tutuyoruz.
4. Sigorta için her employee'nin dependent'larını tutuyoruz: first name, sex, birth date ve employee ile relationship.

Bu metni okurken şimdiden şunları işaretle (Bölüm 2–4'te hepsi birer ER kavramına dönüşecek):

| Metindeki ifade | ER karşılığı |
|---|---|
| "unique name, unique number" | key (candidate key'ler) |
| "a particular employee who manages" + "start date" | Manages relationship'i + relationship attribute |
| "may have several locations" | multi-valued attribute → ayrı tablo (`DEPT_LOCATIONS`) |
| "assigned to one department" | key constraint (many-to-one) |
| "may work on several projects" + "hours per week" | many-to-many relationship + attribute (`WORKSON.HOURS`) |
| "direct supervisor of each employee" | aynı entity set üzerinde (unary/recursive) relationship, role'ler |
| "dependents of each employee" | weak entity set |

### 1.5 Günün esprileri (slayttan)

- "Two MySQL DB admins walk into a NoSQL restaurant... but they had to leave. Why?" — Slaytta cevap verilmemiş
  ("to be continued"); bilinen cevap: **çünkü hiç table bulamadılar** (NoSQL'de table yok).
- SQL slaytlarındaki bonus soru: "10 database uzmanı restorana girer; 5'lik boş bir masa ve yanında 6'lık boş bir
  masa var. Ne yaparlar?" — Quiz 7'de 5'lik + 5'lik masa versiyonu soruluyor. Cevap: **masaları JOIN ederler**.

### Sık yapılan hatalar / sınav tuzakları

- "Database" ile "DBMS"i karıştırmak: database veridir, DBMS onu yöneten yazılımdır (PostgreSQL, MySQL, Oracle...).
- Dosya çözümünün problemini sadece "yavaş" diye açıklamak. Asıl problemler: constraint koyamamak (duplicate id,
  dangling reference), her sorgu için program yazmak, concurrency ve recovery'nin olmaması.
- `INSERT`'te `VALUES`'u unutmak; string'i çift tırnakla yazmak (PostgreSQL'de çift tırnak identifier içindir:
  `"Chef"` bir kolon adı olarak yorumlanır).

### Endüstride

- Data engineer olarak her gün dokunduğun şeylerin (PostgreSQL, warehouse'lar, dbt modelleri) hepsi bu dersin
  birinci yarısındaki fikirlerle konuşur: şema = `CREATE TABLE`, kalite kuralları = constraint'ler, dönüşüm = SQL.
- "Dosyada tutmak" bugün de var (CSV/Parquet data lake). Farkı kapatmak için üstüne tekrar DBMS özellikleri
  ekleniyor: schema enforcement, ACID table format'lar, SQL engine'ler. Yani dosya → DBMS hikâyesi kendini
  tekrar ediyor.
- Constraint'leri uygulama koduna bırakmak yerine veritabanına yazmak (PK/FK/CHECK) hâlâ en ucuz veri kalitesi
  aracıdır.

### Kaynaklar

- E. F. Codd (1970). "A Relational Model of Data for Large Shared Data Banks." *Communications of the ACM* 13(6):
  377–387. [doi:10.1145/362384.362685](https://doi.org/10.1145/362384.362685) — açık PDF kopyası:
  [UPenn ders sayfası](https://www.seas.upenn.edu/~zives/03f/cis550/codd.pdf)
- R. Ramakrishnan, J. Gehrke. *Database Management Systems*, 3rd ed., McGraw-Hill, 2003 — Chapter 1.
  [Kitabın resmî sayfası](https://pages.cs.wisc.edu/~dbbook/)
- A. Silberschatz, H. F. Korth, S. Sudarshan. *Database System Concepts*, 7th ed., McGraw-Hill, 2019 — Chapter 1.
  [db-book.com](https://db-book.com/)
- R. Elmasri, S. Navathe. *Fundamentals of Database Systems* — Company database örneğinin kaynağı (slaytta böyle anılıyor).
- PostgreSQL Tutorial: [Chapter 2. The SQL Language](https://www.postgresql.org/docs/current/tutorial-sql.html)
