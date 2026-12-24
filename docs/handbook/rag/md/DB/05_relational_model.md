---
course: DB
course_title: "Database Systems (CS 306)"
title: "5. The Relational Model"
language: tr
source: DB/05_relational_model.md
covers:
  - "Relation = schema + instance; cardinality, degree/arity; relation bir **set** of tuples"
  - "SQL'in kısa tarihi ve ilk sorgular (`SELECT ... FROM ... WHERE`)"
  - "`CREATE TABLE`, `DROP TABLE`, `ALTER TABLE`, `INSERT`, `DELETE`"
  - "Integrity constraints: key, superkey, candidate key, primary key, `UNIQUE`, foreign key, referential integrity"
  - "FK ihlallerinde ne olur: `NO ACTION`, `RESTRICT`, `CASCADE`, `SET NULL`, `SET DEFAULT`"
  - "Views"
sections:
  - {line: 40, title: "5.1 Neden relational model?"}
  - {line: 52, title: "5.2 Tanımlar"}
  - {line: 77, title: "5.3 Relational query languages ve SQL"}
  - {line: 145, title: "5.4 Relation oluşturmak, silmek, değiştirmek"}
  - {line: 215, title: "5.5 Integrity Constraints (ICs)"}
  - {line: 303, title: "5.6 Foreign keys ve referential integrity"}
  - {line: 433, title: "5.7 IC'ler nereden gelir?"}
  - {line: 444, title: "5.8 Views"}
  - {line: 482, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 492, title: "Endüstride"}
  - {line: 504, title: "Quiz soruları ve çözümleri"}
  - {line: 604, title: "Kaynaklar"}
---

## 5. The Relational Model

**Bu bölümde:**

- Relation = schema + instance; cardinality, degree/arity; relation bir **set** of tuples
- SQL'in kısa tarihi ve ilk sorgular (`SELECT ... FROM ... WHERE`)
- `CREATE TABLE`, `DROP TABLE`, `ALTER TABLE`, `INSERT`, `DELETE`
- Integrity constraints: key, superkey, candidate key, primary key, `UNIQUE`, foreign key, referential integrity
- FK ihlallerinde ne olur: `NO ACTION`, `RESTRICT`, `CASCADE`, `SET NULL`, `SET DEFAULT`
- Views

### 5.1 Neden relational model?

- **E. F. Codd, 1970** — "A Relational Model of Data for Large Shared Data Banks". Veriyi matematiksel
  **relation** (tablo) olarak modelle; nasıl saklandığını (pointer'lar, dosya yapısı) kullanıcıdan gizle.
- İlk büyük implementasyon: IBM'in **System R**'ı (Chamberlin, Astrahan vd., 1970'ler). Sorgu dili **SEQUEL**
  (sonradan trademark yüzünden adı **SQL** oldu).
- En yaygın kullanılan model. Vendor'lar: IBM, Informix, Microsoft, Oracle, Sybase vb. (bugün: PostgreSQL, MySQL,
  SQL Server, Oracle, SQLite, Snowflake, BigQuery...).
- Rakip: **object-oriented model** (ObjectStore, Versant, Ontos).
- Sentez: **object-relational model** (Informix Universal Server, UniSQL, O2, Oracle, DB2). PostgreSQL de
  kendini "object-relational database" diye tanımlar (user-defined type, inheritance, array, `jsonb`).

### 5.2 Tanımlar

- **Relational database:** relation'ların bir kümesi (a set of relations).
- **Relation** iki parçadan oluşur:
    - **Instance:** satırları (rows) ve sütunları (columns) olan bir tablo.
        - #rows = **cardinality**, #fields = **degree / arity**.
    - **Schema:** relation'ın adını ve her sütunun adını ve tipini belirtir.
        - Ör. `Students(sid: string, name: string, login: string, age: integer, gpa: real)`.

Students instance'ı (dönem boyu kullanılacak):

| sid | name | login | age | gpa |
|---|---|---|---|---|
| 53666 | Jones | jones@cs | 18 | 3.4 |
| 53688 | Shero | shero@cs | 18 | 3.2 |
| 53650 | Shero | shero@math | 19 | 3.8 |

- Bu instance'ın cardinality'si 3, degree'si 5.
- Relation'ı bir **set of rows (tuples)** olarak düşünebilirsin → tüm satırlar birbirinden farklıdır (distinct).
    - Set olduğu için satırların **sırası yok**; sütunlar da isimle anılır.
    - Dikkat: SQL tabloları aslında **multiset (bag)**'tir — primary key yoksa aynı satır iki kez girilebilir;
      `SELECT` de duplicate'leri otomatik silmez (`DISTINCT` gerekir). Teori set, pratik bag (Bölüm 9).
- Bunu şöyle düşün: schema, bir Excel sayfasının başlık satırı + her sütunun "veri doğrulama" kuralı; instance,
  o anki satırların fotoğrafı. Schema nadiren değişir, instance sürekli değişir.

### 5.3 Relational query languages ve SQL

- Relational modelin en büyük gücü: veriyi **basit ve güçlü** şekilde sorgulamayı desteklemesi.
    - Sorgular sezgisel yazılabilir; **verimli çalıştırmak DBMS'in sorumluluğu** (declarative: "ne" istediğini
      söylersin, "nasıl"ı optimizer bulur).
- SQL:
    - IBM (System R) tarafından 1970'lerde geliştirildi.
    - Birçok vendor kullandığı için standarda ihtiyaç doğdu. Standartlar: SQL-86, SQL-89 (küçük revizyon),
      SQL-92 (büyük revizyon), SQL:1999 (büyük eklemeler: recursive query, trigger, OO özellikler).
    - Slayt SQL-92'yi "current standard" diyor; bu eski bilgi. Sonraki sürümler: SQL:2003 (window functions, XML),
      SQL:2006, SQL:2008, SQL:2011 (temporal), SQL:2016 (JSON, row pattern recognition), **SQL:2023** (property graph
      queries, JSON geliştirmeleri) — güncel standart ISO/IEC 9075:2023.

#### İlk sorgular

"Find all students with age 18":

```sql
SELECT *
FROM   Students S
WHERE  S.age = 18;
```

| sid | name | login | age | gpa |
|---|---|---|---|---|
| 53666 | Jones | jones@cs | 18 | 3.4 |
| 53688 | Shero | shero@cs | 18 | 3.2 |

"Names and logins of all students with age 18":

```sql
SELECT S.name, S.login
FROM   Students S
WHERE  S.age = 18;
```

| name | login |
|---|---|
| Jones | jones@cs |
| Shero | shero@cs |

#### Birden fazla relation'ı sorgulamak

Enrolled instance'ı:

| sid | cid | grade |
|---|---|---|
| 53831 | Carnatic101 | C |
| 53831 | Reggae203 | B |
| 53650 | Topology112 | A |
| 53666 | History105 | B |

"Names and cids of students who got an A from the course they are enrolled in":

```sql
SELECT S.name, E.cid
FROM   Students S, Enrolled E
WHERE  S.sid = E.sid AND E.grade = 'A';
```

| name | cid |
|---|---|
| Shero | Topology112 |

- SQL'de string sabitleri **tek tırnak** (`'A'`) ile yazılır. Slayttaki `“A”` (çift/kıvrık tırnak) PostgreSQL'de
  sütun adı (identifier) sayılır ve hata verir.
- `53831` Students'ta yok! Bu instance'ta FK tanımlı olsaydı bu satırlar girilemezdi (Bölüm 5.6).

### 5.4 Relation oluşturmak, silmek, değiştirmek

- `CREATE TABLE`: her sütunun **tipi (domain)** belirtilir; DBMS her insert/update'te bu tipi zorlar
  (**domain constraint**).

```sql
CREATE TABLE Students (
    sid   CHAR(20),
    name  CHAR(20),
    login CHAR(10),
    age   INTEGER,
    gpa   REAL
);

CREATE TABLE Enrolled (
    sid   CHAR(20),
    cid   CHAR(20),
    grade CHAR(2)
);
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (slayttaki tablo; slayttaki `sid: CHAR(20)`
> biçimindeki iki nokta üst üste SQL sözdizimi değil, kaldırıldı).

- `DROP TABLE Students;` → relation'ı yok eder; **hem schema bilgisi hem tuple'lar** silinir.
- `ALTER TABLE Students ADD COLUMN firstYear INTEGER;` → schema'ya yeni alan eklenir; mevcut instance'taki her
  tuple yeni alanda **NULL** değeriyle genişletilir.

PostgreSQL dokümanından aynı fikir:

```sql
ALTER TABLE products ADD COLUMN description text;
```

> Kaynak: [PostgreSQL Documentation — 5.8. Modifying Tables](https://www.postgresql.org/docs/current/ddl-alter.html)
> — PostgreSQL 19

- Dokümanın cümlesi: yeni kolon, verilen `DEFAULT` değeriyle doldurulur; `DEFAULT` yoksa **null**.

#### Tuple eklemek ve silmek

```sql
INSERT INTO Students (sid, name, login, age, gpa)
VALUES ('53688', 'Smith', 'smith@ee', 18, 3.2);
```

- Sütun listesi opsiyonel ama yazmak iyi alışkanlık (tabloya sütun eklenince sorgu bozulmaz).
- Koşulu sağlayan tüm tuple'ları silmek (ör. adı Shero olanlar):

```sql
DELETE FROM Students S
WHERE S.name = 'Shero';
```

- Dokümandan:

```sql
DELETE FROM products WHERE price = 10;
```

```sql
DELETE FROM products;
```

> Kaynak: [PostgreSQL Documentation — 6.3. Deleting Data](https://www.postgresql.org/docs/current/dml-delete.html)
> — PostgreSQL 19

- İkinci komut tablodaki **tüm** satırları siler (tablo durur, schema durur). Doküman "Caveat programmer" diye
  uyarıyor. `DROP TABLE` ile karıştırma: `DROP` tabloyu da yok eder.

### 5.5 Integrity Constraints (ICs)

- **IC:** veritabanının **her** instance'ı için doğru olması gereken koşul; ör. domain constraint'ler.
    - IC'ler schema tanımlanırken belirtilir.
    - IC'ler relation'lar değiştirilirken (insert/update/delete) kontrol edilir.
- **Legal instance:** belirtilen tüm IC'leri sağlayan instance. DBMS illegal instance'a izin vermemeli.
- DBMS IC'leri kontrol ederse saklanan veri gerçek dünyaya daha sadık olur; veri giriş hataları da önlenir.

#### Key, superkey, primary key

- Bir alan kümesi, şu iki koşul sağlanırsa relation için bir **key**'dir:
    1. İki farklı tuple, key alanlarının **hepsinde** aynı değerlere sahip olamaz (uniqueness), ve
    2. Bu, key'in hiçbir **alt kümesi** için doğru değildir (minimality).
- 2. koşul sağlanmıyorsa (sadece 1. sağlanıyorsa) → **superkey**.
- Birden fazla key varsa (bunlara **candidate key** denir) biri DBA tarafından **primary key** seçilir.
- Örnek: `sid`, Students için key. `name`? Değil — iki Shero var. `{sid, gpa}` bir **superkey** (unique ama minimal
  değil; `gpa`'yı atınca hâlâ unique).
- Bunu şöyle düşün: superkey "beni tanımlayan bilgiler" listesi (TC no + ad + doğum yeri); key bunun gereksiz
  kısımları atılmış hâli (sadece TC no). Her key superkey'dir, her superkey key değildir.

#### Primary ve candidate key'ler SQL'de

```sql
CREATE TABLE Enrolled (
    sid   CHAR(20),
    cid   CHAR(20),
    grade CHAR(2),
    PRIMARY KEY (sid, cid)
);
```

- Anlamı: "For a given student and course, there is a single grade."
- Birden çok candidate key `UNIQUE` ile belirtilir, biri `PRIMARY KEY` seçilir.
- **Dikkatsiz kullanılan IC, pratikte ortaya çıkan instance'ları saklamayı engelleyebilir!**

```sql
CREATE TABLE Enrolled (
    sid   CHAR(20),
    cid   CHAR(20),
    grade CHAR(2),
    PRIMARY KEY (sid),
    UNIQUE (cid, grade)
);
```

> Not: bu iki örnek dokümantasyondan değil, slayttan alınıp PostgreSQL sözdizimine düzeltildi (slaytta
> `sid CHAR(20)`'den sonra virgül eksikti).

- Anlamı: "Students can take only one course, and receive a single grade for that course; further, no two
  students in a course receive the same grade." — Gerçek hayatta saçma: ikinci dersi alan öğrenci eklenemez, aynı
  derste iki kişi A alamaz.
- `PRIMARY KEY` = `UNIQUE` + `NOT NULL` (ve tabloda tek tane olabilir). `UNIQUE` kolon NULL alabilir; PostgreSQL'de
  varsayılan olarak NULL'lar birbirine eşit sayılmaz, yani birden fazla NULL girebilir (`NULLS NOT DISTINCT` ile
  değiştirilebilir).

PostgreSQL dokümanından:

```sql
CREATE TABLE products (
    product_no integer PRIMARY KEY,
    name text,
    price numeric
);
```

```sql
CREATE TABLE example (
    a integer,
    b integer,
    c integer,
    UNIQUE (a, c)
);
```

```sql
CREATE TABLE products (
    product_no integer,
    name text,
    price numeric CHECK (price > 0)
);
```

> Kaynak: [PostgreSQL Documentation — 5.5. Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)
> — PostgreSQL 19

- Son örnek **CHECK constraint**: domain constraint'ten daha genel, her satır için doğru olması gereken bir boolean
  ifade.

### 5.6 Foreign keys ve referential integrity

- **Foreign key:** bir relation'daki, başka bir relation'daki bir tuple'a **"refer" etmek** için kullanılan alan
  kümesi. İkinci relation'ın primary key'ine karşılık gelmelidir. Bir **"logical pointer"** gibi.
    - SQL'de tam olarak: referans verilen kolonlar primary key **ya da** `UNIQUE` constraint'i olan kolonlar
      olmalı.
- Ör. `Enrolled.sid`, `Students`'a refer eden bir foreign key.
- Tüm FK constraint'leri zorlanırsa **referential integrity** sağlanır → **dangling reference** yok (olmayan
  öğrenciye işaret eden kayıt yok).

```sql
CREATE TABLE Enrolled (
    sid   CHAR(20),
    cid   CHAR(20),
    grade CHAR(2),
    PRIMARY KEY (sid, cid),
    FOREIGN KEY (sid) REFERENCES Students
);
```

- Anlamı: "Only students listed in the Students relation should be allowed to enroll for courses."
- `REFERENCES Students` kolon belirtmeden yazılırsa referans verilen tablonun **primary key**'i kullanılır
  (Students'ın PK'si olmalı).

#### Referential integrity'yi zorlamak

`sid`, Enrolled'da Students'a refer eden FK olsun:

| Olay | Seçenekler |
|---|---|
| Enrolled'a var olmayan sid ile tuple insert | **Reject it!** |
| Students tuple'ı (ör. 53650) silinirse | (1) Ona refer eden tüm Enrolled tuple'larını da sil; (2) Refer edilen Students tuple'ının silinmesine izin verme; (3) Refer eden Enrolled tuple'larında sid'i **default** sid'e çek; (4) SQL'de ayrıca: sid'i **NULL** yap ("unknown / inapplicable") |
| Students tuple'ının primary key'i update edilirse | Silmeyle aynı seçenekler |

#### SQL/92'de referential integrity

- SQL/92, delete ve update için 4 seçeneğin hepsini destekler:
    - **NO ACTION** (default): delete/update reddedilir.
    - **CASCADE**: silinen tuple'a refer eden tüm tuple'ları da sil (update'te FK'yi yeni değere güncelle).
    - **SET NULL / SET DEFAULT**: refer eden tuple'ın FK değerini NULL'a / default'a çek.

```sql
CREATE TABLE Enrolled (
    sid   CHAR(20),
    cid   CHAR(20),
    grade CHAR(2),
    PRIMARY KEY (sid, cid),
    FOREIGN KEY (sid) REFERENCES Students
        ON DELETE CASCADE
        ON UPDATE SET DEFAULT
);
```

- Dikkat: `sid` burada primary key'in parçası. `ON UPDATE SET DEFAULT` default değer tanımlanmamışsa sid'i NULL'a
  çekmeye çalışır → PK NOT NULL olduğu için **hata**. Ayrıca default değer Students'ta yoksa FK ihlali → hata.
  Dokümanın cümlesi: "these do not excuse you from observing any constraints".
- PostgreSQL'de bir de **RESTRICT** var: `NO ACTION`'dan daha katı; kontrol transaction sonuna ertelenemez
  (deferrable olamaz). `NO ACTION` ise deferred constraint'lerde, aynı transaction içinde başka komutların durumu
  "düzeltmesine" izin verir.

PostgreSQL dokümanının many-to-many örneği (ürün–sipariş):

```sql
CREATE TABLE products (
    product_no integer PRIMARY KEY,
    name text,
    price numeric
);

CREATE TABLE orders (
    order_id integer PRIMARY KEY,
    shipping_address text,
    ...
);

CREATE TABLE order_items (
    product_no integer REFERENCES products ON DELETE RESTRICT,
    order_id integer REFERENCES orders ON DELETE CASCADE,
    quantity integer,
    PRIMARY KEY (product_no, order_id)
);
```

> Kaynak: [PostgreSQL Documentation — 5.5. Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)
> — PostgreSQL 19 (`...` dokümanda da var; çalıştırmadan önce sil)

- Yorum: sipariş silinirse kalemleri de gider (`CASCADE`, kalem siparişsiz anlamsız → weak entity!). Ürün ise bir
  siparişte geçiyorsa silinemez (`RESTRICT`).

#### Uçtan uca çalışan örnek

```sql
CREATE TABLE Students (
    sid   CHAR(5) PRIMARY KEY,
    name  VARCHAR(20),
    login VARCHAR(20) UNIQUE,
    age   INTEGER,
    gpa   REAL CHECK (gpa BETWEEN 0 AND 4)
);

CREATE TABLE Enrolled (
    sid   CHAR(5) REFERENCES Students ON DELETE CASCADE,
    cid   VARCHAR(20),
    grade CHAR(2),
    PRIMARY KEY (sid, cid)
);

INSERT INTO Students VALUES
    ('53666', 'Jones', 'jones@cs', 18, 3.4),
    ('53688', 'Shero', 'shero@cs', 18, 3.2),
    ('53650', 'Shero', 'shero@math', 19, 3.8);

INSERT INTO Enrolled VALUES
    ('53650', 'Topology112', 'A'),
    ('53666', 'History105', 'B');

INSERT INTO Enrolled VALUES ('53831', 'Carnatic101', 'C');
-- ERROR:  insert or update on table "enrolled" violates foreign key constraint "enrolled_sid_fkey"
-- DETAIL:  Key (sid)=(53831) is not present in table "students".

DELETE FROM Students WHERE sid = '53650';   -- CASCADE: Topology112 kaydı da silinir
SELECT * FROM Enrolled;
--   sid  |    cid     | grade
-- -------+------------+-------
--  53666 | History105 | B
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (hata mesajı biçimi PostgreSQL'in standart FK
> hata mesajıdır).

### 5.7 IC'ler nereden gelir?

- IC'ler, veritabanının anlattığı gerçek dünya kurumunun **semantiğine** dayanır.
- Bir instance'a bakıp bir IC'nin **ihlal edildiğini** görebiliriz, ama bir instance'a bakıp bir IC'nin **doğru
  olduğunu ASLA çıkaramayız**. IC, **tüm olası** instance'lar hakkında bir ifadedir!
    - Örnekten `name`'in key olmadığını biliyoruz (iki Shero). Ama `sid`'in key olduğu bize **verilen** bir
      bilgidir; instance'ta tekrar etmemesi bunu kanıtlamaz.
- En yaygın IC'ler key ve foreign key; daha genel IC'ler de desteklenir (`CHECK`, assertion, trigger).
- Bunu şöyle düşün: "Bu sınıfta herkesin adı farklı" gözlemi bugünkü yoklamadan çıkar; "adlar her zaman farklı
  olacak" kuralı yoklamadan çıkmaz, yarın ikinci bir Ayşe gelebilir. Aynı mantık Bölüm 15'te FD'ler için de geçerli.

### 5.8 Views

- **View**, bir relation'dır; ama tuple kümesini değil **tanımını** (sorguyu) saklarız.

```sql
CREATE VIEW YoungActiveStudents (name, grade) AS
    SELECT S.name, E.grade
    FROM   Students S, Enrolled E
    WHERE  S.sid = E.sid AND S.age < 21;
```

- View'lar `DROP VIEW` ile silinir.
- Kullanım amaçları:
    - Veri erişimini **kısıtlamak** ve/veya **basitleştirmek**.
    - Altta yatan relation'ların detaylarını gizleyip gerekli bilgiyi (ya da bir özeti) sunmak.
    - Örnek: bir kullanıcıya Students ve Enrolled'a değil sadece `YoungActiveStudents`'a erişim verirsek, kayıtlı
      öğrencilerin adlarını ve notlarını görebilir, ama hangi derse (`cid`) kayıtlı olduklarını göremez.

PostgreSQL tutorial'ından:

```sql
CREATE VIEW myview AS
    SELECT name, temp_lo, temp_hi, prcp, date, location
        FROM weather, cities
        WHERE city = name;

SELECT * FROM myview;
```

> Kaynak: [PostgreSQL Documentation — 3.2. Views](https://www.postgresql.org/docs/current/tutorial-views.html)
> — PostgreSQL 19

- Doküman: view'ları bolca kullanmak iyi SQL tasarımının anahtarıdır; tablo yapısı değişse bile uygulamaya sabit bir
  arayüz sunar. View'lar gerçek tablonun kullanılabildiği hemen her yerde kullanılabilir; view üstüne view kurmak
  olağandır.
- Normal view her sorguda yeniden hesaplanır. Sonucu diske yazmak istersen `CREATE MATERIALIZED VIEW` +
  `REFRESH MATERIALIZED VIEW`.

### Sık yapılan hatalar / sınav tuzakları

- Superkey ile key'i karıştırmak: key **minimal** superkey. `{sid, gpa}` superkey, key değil.
- Instance'a bakıp "bu kolon key" demek. Instance sadece ihlali gösterebilir.
- String'i çift tırnakla yazmak (`"A"`): PostgreSQL'de identifier olur.
- `DELETE FROM T` ile `DROP TABLE T`'yi karıştırmak.
- PK'nin parçası olan FK'ye `ON DELETE/UPDATE SET NULL` koymak — PK NULL olamaz, işlem hata verir.
- `ALTER TABLE ... ADD COLUMN` sonrası eski satırların yeni kolonda **NULL** (default yoksa) olduğunu unutmak.
- View'ın veriyi kopyaladığını sanmak; normal view sadece sorgu tanımıdır.

### Endüstride

- OLTP sistemlerde PK/FK/UNIQUE/CHECK neredeyse her zaman açık. Analitik warehouse'larda (Snowflake, BigQuery,
  Redshift) PK/FK çoğu zaman **tanımlanır ama zorlanmaz** (informational); veri kalitesini dbt testleri
  (`unique`, `not_null`, `relationships`) ya da Great Expectations kontrol eder.
- Toplu yüklemelerde FK kontrolü yavaşlatır; ETL'de sık görülen kalıp: FK'leri `DEFERRABLE INITIALLY DEFERRED`
  yapmak ya da yüklemeden sonra doğrulamak.
- `ON DELETE CASCADE` kullanışlı ama tehlikeli: yanlış bir `DELETE` zincirleme bütün geçmişi silebilir. Çoğu ekip
  ana tablolarda soft delete (`deleted_at` kolonu) tercih eder.
- View'lar BI katmanında "semantic layer" olarak kullanılır; yetki yönetimi (sadece view'a `GRANT`) de view'larla
  yapılır.

### Quiz soruları ve çözümleri

#### Quiz 2 (1. sayfa) — Relational model ve SQL DDL

Vaka: Okul veritabanında üç tablo var: Student, Course, Enroll. Her öğrenci `sid` ile tekil olarak tanımlanır,
`name` ve `address` attribute'ları var. Course tablosunda `cid`, `cname`, `instructor_name`; her iki isim de unique.
Enroll'da `sid`, `cid` ve `term` (date tipi) var; `sid` Student'a, `cid` Course'a refer eden FK.

- **Q1.** Student ve Course için `CREATE TABLE`:

```sql
CREATE TABLE Student (
    sid     CHAR(64),
    name    CHAR(64),
    address CHAR(64),
    PRIMARY KEY (sid)
);

CREATE TABLE Course (
    cid             CHAR(64),
    cname           CHAR(64) UNIQUE,
    instructor_name CHAR(64) UNIQUE,
    PRIMARY KEY (cid)
);
```

- Vaka "both names of the courses are unique" diyor → `cname` ve `instructor_name` üzerine `UNIQUE` (candidate
  key'ler).
- **Q2.** Enroll'daki `cid`, Course'un **primary key**'ine refer eder; `sid` de Student'ın **primary key**'ine.
  Başka bir relation'daki tuple'lara "refer" eden attribute'lara **foreign key** denir.
- **Q3.** Tüm FK constraint'leri zorlanırsa **referential** integrity sağlanır, yani dangling reference yok.
- **Q4.** İstek: Student'tan tuple silinirse ona refer eden tüm Enroll tuple'ları da silinsin; Student tuple'ı
  update edilirse Enroll'daki `sid` NULL olsun.

```sql
CREATE TABLE Enroll (
    sid  CHAR(64),
    cid  CHAR(64),
    term DATE,
    PRIMARY KEY (sid, cid, term),
    FOREIGN KEY (sid) REFERENCES Student
        ON DELETE CASCADE
        ON UPDATE SET NULL,
    FOREIGN KEY (cid) REFERENCES Course
);
```

- Tuzak: `sid` primary key'in parçası olduğu için NOT NULL'dır; `ON UPDATE SET NULL` tetiklenirse PostgreSQL
  `null value in column "sid" ... violates not-null constraint` hatası verir ve update reddedilir. Gereksinimi
  gerçekten karşılamak için Enroll'a surrogate key (`enroll_id SERIAL PRIMARY KEY`) verip `(sid, cid, term)`'ü
  `UNIQUE` yapmak gerekir (UNIQUE kolon NULL alabilir).
- PK'ye `term`'ü kattım: öğrenci aynı dersi farklı dönemde tekrar alabilir (Bölüm 4.6'daki "aynı ürünü farklı
  tarihte alma" problemiyle aynı).
- **Q5.** Students instance'ı için `CREATE TABLE`; `sid` primary key, `login` unique:

```sql
CREATE TABLE Student (
    sid   CHAR(20),
    name  CHAR(20),
    login CHAR(20),
    age   INTEGER,
    gpa   REAL,
    PRIMARY KEY (sid),
    UNIQUE (login)
);
```

- **Q6.** Bir tuple'ı tekil olarak hangi attribute belirler? → `sid`. Diğerlerinden `PRIMARY KEY (sid)` ile
  ayırırız (`login` da unique ama `UNIQUE` ile tanımlı candidate key).
- **Q7.** "**Key** of a relation uniquely identifies a tuple."
- **Q8.** Student'ta `login` de her öğrenci için tekil. Böyle attribute'lar **candidate keys** olarak tanımlanır;
  bunlardan biri relation'ın **primary key**'i seçilir.
- **Q9.** Yeni tuple: sid 53688, name Smith, login smith@ee, age 18, gpa 3.2.

```sql
INSERT INTO Student (sid, name, login, age, gpa)
VALUES ('53688', 'Smith', 'smith@ee', 18, 3.2);
```

- Tuzak: instance'ta `53688` zaten var (Shero)! PK ihlali → `duplicate key value violates unique constraint`
  hatası; tuple **eklenmez**. (Slayttaki INSERT örneği de 53688 kullanıyor ama orada instance farklı.)
- **Q10.** Sınıf bilgisini yeni attribute olarak eklemek:

```sql
ALTER TABLE Student
    ADD COLUMN class CHAR(64);
```

- **Q11.** Schema değişince mevcut instance'taki her tuple yeni alanda **null** değeriyle genişletilir.
- **Q12.** Q9 reddedildiği için (PK ihlali) instance'ta 3 tuple kalır, hepsinde `class` NULL:

| sid | name | login | age | gpa | class |
|---|---|---|---|---|---|
| 53666 | Jones | jones@cs | 18 | 3.4 | NULL |
| 53688 | Shero | shero@cs | 18 | 3.2 | NULL |
| 53650 | Shero | shero@math | 19 | 3.8 | NULL |

- Eğer sorunun niyeti yeni tuple'ın eklendiği hâlse (farklı bir sid ile, ör. 53700), dördüncü satır
  `53700 | Smith | smith@ee | 18 | 3.2 | NULL` olur.

### Kaynaklar

- E. F. Codd (1970). "A Relational Model of Data for Large Shared Data Banks." *CACM* 13(6): 377–387.
  [doi:10.1145/362384.362685](https://doi.org/10.1145/362384.362685)
- D. D. Chamberlin, R. F. Boyce (1974). "SEQUEL: A Structured English Query Language." *Proc. ACM SIGFIDET Workshop*.
  [doi:10.1145/800296.811515](https://doi.org/10.1145/800296.811515)
- M. M. Astrahan et al. (1976). "System R: Relational Approach to Database Management." *ACM TODS* 1(2): 97–137.
  [doi:10.1145/320455.320457](https://doi.org/10.1145/320455.320457)
- Ramakrishnan & Gehrke, *Database Management Systems*, 3rd ed. — Chapter 3 (The Relational Model).
  [Kitap sayfası](https://pages.cs.wisc.edu/~dbbook/)
- Silberschatz, Korth, Sudarshan, *Database System Concepts*, 7th ed. — Chapter 2 ve 4.4 (Integrity Constraints).
  [db-book.com](https://db-book.com/)
- PostgreSQL Docs: [5.5 Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html),
  [5.8 Modifying Tables](https://www.postgresql.org/docs/current/ddl-alter.html),
  [6.3 Deleting Data](https://www.postgresql.org/docs/current/dml-delete.html),
  [3.2 Views](https://www.postgresql.org/docs/current/tutorial-views.html)
- ISO/IEC 9075-1:2023 SQL standardı: [iso.org](https://www.iso.org/standard/76583.html)
