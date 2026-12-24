---
course: DB
course_title: "Database Systems (CS 306)"
title: "6. Logical DB Design: ER'dan Relational'a"
language: tr
source: DB/06_er_to_relational.md
covers:
  - "Entity set → tablo; relationship set → tablo (katılan key'ler FK + descriptive attribute'lar)"
  - "Key constraint'li relationship'i entity tablosuna gömmek (`Dept_Mgr`), participation → `NOT NULL`"
  - "Weak entity → tek tablo + `ON DELETE CASCADE`"
  - "ISA hierarchy için iki yaklaşım; unary relationship; binary vs. ternary'nin tablolara yansıması"
  - "Vaka: süpermarket (ISA + ternary Purchase) ve futbol ligi alıştırması"
  - "Quiz 2 (2. sayfa) ve Quiz 5 Q4 çözümleri"
sections:
  - {line: 43, title: "6.1 Entity set → tablo"}
  - {line: 56, title: "6.2 Relationship set → tablo (key constraint yoksa)"}
  - {line: 80, title: "6.3 Key constraint'li relationship (one-to-many)"}
  - {line: 119, title: "6.4 Participation constraint → NOT NULL"}
  - {line: 146, title: "6.5 Weak entity → tek tablo"}
  - {line: 169, title: "6.6 ISA hierarchy → tablolar"}
  - {line: 211, title: "6.7 Vaka: süpermarket ER'ını relational'a çevirmek (Bölüm 4.6'nın devamı)"}
  - {line: 286, title: "6.8 Unary relationship → tablolar"}
  - {line: 309, title: "6.9 Binary vs. ternary relationship'in tablolara yansıması"}
  - {line: 341, title: "6.10 Alıştırma: futbol ligi"}
  - {line: 392, title: "6.11 Relational model özeti"}
  - {line: 413, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 425, title: "Endüstride"}
  - {line: 434, title: "Quiz soruları ve çözümleri"}
  - {line: 525, title: "Kaynaklar"}
---

## 6. Logical DB Design: ER'dan Relational'a

**Bu bölümde:**

- Entity set → tablo; relationship set → tablo (katılan key'ler FK + descriptive attribute'lar)
- Key constraint'li relationship'i entity tablosuna gömmek (`Dept_Mgr`), participation → `NOT NULL`
- Weak entity → tek tablo + `ON DELETE CASCADE`
- ISA hierarchy için iki yaklaşım; unary relationship; binary vs. ternary'nin tablolara yansıması
- Vaka: süpermarket (ISA + ternary Purchase) ve futbol ligi alıştırması
- Quiz 2 (2. sayfa) ve Quiz 5 Q4 çözümleri

### 6.1 Entity set → tablo

- Entity set'in her attribute'u tablonun bir kolonu olur; entity set'in key'i tablonun **primary key**'i olur.

```sql
CREATE TABLE Employees (
    ssn  CHAR(11),
    name CHAR(20),
    lot  INTEGER,
    PRIMARY KEY (ssn)
);
```

### 6.2 Relationship set → tablo (key constraint yoksa)

- Relationship set'i relation'a çevirirken attribute'lar şunları içermelidir:
    - Katılan **her entity set'in key'i** (foreign key olarak).
    - **Tüm descriptive attribute'lar.**
- `Works_In` many-to-many olduğu için PK = katılan key'lerin birleşimi `(ssn, did)`.

```sql
CREATE TABLE Works_In (
    ssn   CHAR(11),
    did   INTEGER,
    since DATE,
    PRIMARY KEY (ssn, did),
    FOREIGN KEY (ssn) REFERENCES Employees,
    FOREIGN KEY (did) REFERENCES Departments
);
```

- Slaytta `ssn CHAR(1)` yazıyor; `Employees.ssn` ile aynı tip olmalı → `CHAR(11)`.
- Slayttaki soru: "Bu ne tür bir relationship?" → **many-to-many** (bir çalışan birçok department'ta, bir department'ta
  birçok çalışan). Bunu tablodan da okuyabilirsin: PK iki kolonun birleşimi → her iki taraf da tekrar edebilir.
- Bunu şöyle düşün: relationship tablosu, iki listeyi birbirine bağlayan "eşleşme defteri". Her satırda "kim — nerede
  — ne zamandan beri" yazar; kim ve nerede kısmı diğer defterlere (Employees, Departments) referanstır.

### 6.3 Key constraint'li relationship (one-to-many)

- `Manages`: her department'ın **en fazla bir** manager'ı var (Departments'tan ok).
- Seçenek 1: ayrı tablo, ama PK sadece `did`:

```sql
CREATE TABLE Manages (
    ssn   CHAR(11),
    did   INTEGER,
    since DATE,
    PRIMARY KEY (did),
    FOREIGN KEY (ssn) REFERENCES Employees,
    FOREIGN KEY (did) REFERENCES Departments
);
```

- `did` PK olduğu için her department tabloda en fazla bir kez geçer = key constraint.
- Seçenek 2: her department'ın tek bir manager'ı olduğundan `Manages` ile `Departments`'ı **birleştirebiliriz**:

```sql
CREATE TABLE Dept_Mgr (
    did    INTEGER,
    dname  CHAR(20),
    budget REAL,
    ssn    CHAR(11),
    since  DATE,
    PRIMARY KEY (did),
    FOREIGN KEY (ssn) REFERENCES Employees
);
```

- Seçenek 2 bir tablo ve bir join'den tasarruf eder. Manager'ı olmayan department'ta `ssn` ve `since` NULL kalır.

| İlişki tipi | Tablo sayısı (2 entity + 1 relationship) | Nasıl |
|---|---|---|
| Many-to-many | 3 | Relationship ayrı tablo, PK = iki key |
| One-to-many / many-to-one | 3 ya da 2 | "Many" tarafına (key constraint olan) FK + descriptive attr gömülebilir |
| One-to-one | 3 ya da 2 | Herhangi bir tarafa gömülebilir; FK'ye `UNIQUE` eklenir |

### 6.4 Participation constraint → NOT NULL

- "Her department'ın bir manager'ı var mı?" Evet ise bu bir participation constraint: Departments'ın `Manages`'e
  katılımı **total**'dır (vs. partial).
- Anlamı: Departments tablosundaki her `did` değeri `Manages` tablosunun bir satırında (NULL olmayan `ssn` ile!)
  geçmelidir.
- Birleşik tabloda bunu `NOT NULL` ile yakalarız:

```sql
CREATE TABLE Dept_Mgr (
    did    INTEGER,
    dname  CHAR(20),
    budget REAL,
    ssn    CHAR(11) NOT NULL,
    since  DATE,
    PRIMARY KEY (did),
    FOREIGN KEY (ssn) REFERENCES Employees
        ON DELETE NO ACTION
);
```

- `ON DELETE NO ACTION`: bir department'ın manager'ı olan çalışan silinemez (önce manager değiştirilmeli).
- Sınır: binary relationship'te **tek bir entity set**'in participation'ını yakalayabiliriz, ama fazlasını
  (ör. `Works_In`'de "her department'ta en az bir çalışan olmalı") `CHECK` constraint / assertion / trigger olmadan
  yakalayamayız. (PostgreSQL `CHECK` içinde subquery'ye izin vermez; pratikte trigger ya da deferred constraint
  gerekir.)

### 6.5 Weak entity → tek tablo

- Hatırlatma: weak entity owner'ın PK'si ile tekil belirlenir; owner ile one-to-many relationship'e katılır; identifying
  relationship'e **total** katılır.
- Weak entity set ve identifying relationship set **tek bir tabloya** çevrilir.
- Owner entity silinince sahip olduğu tüm weak entity'ler de silinmelidir → `ON DELETE CASCADE`.

```sql
CREATE TABLE Dep_Policy (
    pname CHAR(20),
    age   INTEGER,
    cost  REAL,
    ssn   CHAR(11) NOT NULL,
    PRIMARY KEY (pname, ssn),
    FOREIGN KEY (ssn) REFERENCES Employees
        ON DELETE CASCADE
);
```

- PK = partial key + owner'ın key'i `(pname, ssn)`. `ssn` PK'nin parçası olduğundan zaten NOT NULL.
- Slayttaki `REFERENCES Employees, ON DELETE CASCADE` yazımında FK ile `ON DELETE` arasındaki virgül sözdizimi
  hatası; `ON DELETE`, FK tanımının parçasıdır, virgülsüz yazılır.

### 6.6 ISA hierarchy → tablolar

- Hatırlatma: attribute'lar inherit edilir; `A ISA B` ise her A aynı zamanda B'dir. Overlap (Joe hem Hourly hem
  Contract olabilir mi?) ve covering (her Employee bunlardan biri olmak zorunda mı?) sorularını cevaplaman gerekir.
- **Genel yaklaşım: 3 relation** — `Employees`, `Hourly_Emps`, `Contract_Emps`.
    - Her çalışan `Employees`'e kaydedilir. Hourly çalışanlar için ekstra bilgi `Hourly_Emps(hourly_wages,
      hours_worked, ssn)`'de; referans verilen `Employees` tuple'ı silinirse `Hourly_Emps` tuple'ı da silinmeli
      (`ON DELETE CASCADE`).
    - Tüm çalışanlarla ilgili sorgular kolay; sadece `Hourly_Emps` ile ilgili sorgular bazı attribute'lar için
      **join** gerektirir.
- **Alternatif: sadece `Hourly_Emps` ve `Contract_Emps`** (2 relation).
    - `Hourly_Emps(ssn, name, lot, hourly_wages, hours_worked)`.
    - Her çalışan bu iki subclass'tan birinde **olmak zorunda** (covering = yes). Overlap varsa aynı kişinin `name`,
      `lot` bilgisi iki tabloda tekrar eder (redundancy).

| Yaklaşım | Ne zaman uygun | Dezavantaj |
|---|---|---|
| 3 tablo (üst + alt) | Her durumda çalışır (generic employee de olabilir) | Alt sınıfa özel sorgu join ister |
| 2 tablo (sadece alt) | Covering = yes ve overlap = disallowed | Generic çalışan saklanamaz; overlap varsa tekrar; "tüm çalışanlar" sorgusu `UNION` ister |
| 1 tablo + `type` kolonu (slaytta yok) | Alt sınıflar az attribute farklıysa | Alt sınıf attribute'ları çoğu satırda NULL |

```sql
CREATE TABLE Employees (
    ssn  CHAR(11) PRIMARY KEY,
    name CHAR(20),
    lot  INTEGER
);

CREATE TABLE Hourly_Emps (
    ssn          CHAR(11) PRIMARY KEY REFERENCES Employees ON DELETE CASCADE,
    hourly_wages REAL,
    hours_worked INTEGER
);

CREATE TABLE Contract_Emps (
    ssn        CHAR(11) PRIMARY KEY REFERENCES Employees ON DELETE CASCADE,
    contractid INTEGER
);
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 6.7 Vaka: süpermarket ER'ını relational'a çevirmek (Bölüm 4.6'nın devamı)

- ISA hierarchy'den başla. Önce soruları cevapla:
    - Overlapping ve covering constraint'ler neler?
    - Her ürün food ya da electronics olmak **zorunda mı**? (covering)
    - Bir ürün hem food hem electronics olabilir mi? (overlap)
    - Generic (ne food ne electronics) bir ürünüm olabilir mi?
- Varsayım (slayttaki gibi): **generic ürünler var** (covering = no). Kaç tablo? → ISA için 3:
    - `Product(pid, name, price)`
    - `Food(pid, weight)`
    - `Electronics(pid, ctype)`
- "Anything else you want to add?" → evet:
    - `Food.pid` ve `Electronics.pid` hem PK hem `Product`'a FK; `ON DELETE CASCADE` (ürün silinirse alt kaydı da
      gitsin).
    - `ctype` sadece `'AC'` ya da `'DC'` olabilir → `CHECK`.
    - Overlap disallowed ise (ürün hem food hem electronics olamaz) bunu FK'lerle ifade edemeyiz; trigger ya da
      `Product`'a `type` kolonu + composite FK hilesi gerekir.
- Ternary `Purchase` relationship'i: katılan key'ler `cid`, `pid` ve `Date`'in key'i. `Date` entity'sinin
  `(year, month, day, time)` dışında attribute'u olmadığı için ayrı tablo yapmaya gerek yok; tek bir
  `TIMESTAMP` kolonu yeter.

```sql
CREATE TABLE Product (
    pid   INTEGER PRIMARY KEY,
    name  VARCHAR(50),
    price NUMERIC(10, 2)
);

CREATE TABLE Food (
    pid    INTEGER PRIMARY KEY REFERENCES Product ON DELETE CASCADE,
    weight NUMERIC(8, 3)
);

CREATE TABLE Electronics (
    pid   INTEGER PRIMARY KEY REFERENCES Product ON DELETE CASCADE,
    ctype CHAR(2) CHECK (ctype IN ('AC', 'DC'))
);

CREATE TABLE Customer (
    cid  INTEGER PRIMARY KEY,
    name VARCHAR(50),
    age  INTEGER
);

CREATE TABLE Purchase (
    cid        INTEGER REFERENCES Customer,
    pid        INTEGER REFERENCES Product,
    pdate      TIMESTAMP,
    PRIMARY KEY (cid, pid, pdate)
);

INSERT INTO Product VALUES (1, 'Milk', 1.50), (2, 'Toaster', 30.00), (3, 'Gift card', 25.00);
INSERT INTO Food VALUES (1, 1.000);
INSERT INTO Electronics VALUES (2, 'AC');
INSERT INTO Customer VALUES (10, 'Ayse', 30), (20, 'Ali', 25);
INSERT INTO Purchase VALUES
    (10, 1, '2023-10-11 10:00'),
    (20, 2, '2023-10-11 12:00'),
    (10, 1, '2023-11-12 09:30');   -- aynı müşteri, aynı ürün, farklı tarih: artık mümkün

SELECT c.name, p.name AS product, pu.pdate
FROM   Purchase pu
JOIN   Customer c ON c.cid = pu.cid
JOIN   Product  p ON p.pid = pu.pid
ORDER  BY pu.pdate;
--  name | product |        pdate
-- ------+---------+---------------------
--  Ayse | Milk    | 2023-10-11 10:00:00
--  Ali  | Toaster | 2023-10-11 12:00:00
--  Ayse | Milk    | 2023-11-12 09:30:00
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. `Gift card` generic ürün: ne Food'da ne
> Electronics'te.

### 6.8 Unary relationship → tablolar

- Slayttaki soru: `Supervise` unary relationship'i olan (ör. `Employees(ssn, name, surname, salary)` ve
  `Supervise(supervisor, subordinate)`) ER diagram'ı kaç relation'a dönüşür?
- Kural aynı: relationship tablosu, katılan entity'nin key'ini **her role için bir kez** içerir; kolonlara role
  adlarını ver.
    - Many-to-many ise (bir kişinin birden çok supervisor'ı olabilir) → **2 tablo**: `Employees` +
      `Supervise(supervisor_ssn, subordinate_ssn)`.
    - Subordinate tarafında key constraint varsa (her çalışanın en fazla bir supervisor'ı) → **1 tablo** da yeter:
      `Employees(ssn, ..., supervisor_ssn REFERENCES Employees)`. Supervisor'ı olmayanlarda NULL.

```sql
CREATE TABLE Employees (
    ssn            CHAR(11) PRIMARY KEY,
    name           VARCHAR(20),
    surname        VARCHAR(20),
    salary         NUMERIC,
    supervisor_ssn CHAR(11) REFERENCES Employees (ssn)
);
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 6.9 Binary vs. ternary relationship'in tablolara yansıması

- Bölüm 4.3'teki "better design": `Purchaser` (Employees–Policies) + `Beneficiary` (Policies–Dependents).
- 2. diagram'daki ek constraint'ler: her policy'nin **tam bir** sahibi var (key + total), her dependent tam bir policy
  ile tanımlanır (weak entity).
- Key constraint'ler sayesinde `Purchaser`'ı `Policies` ile, `Beneficiary`'yi `Dependents` ile birleştirebiliriz.
- Participation constraint'ler `NOT NULL` constraint'lerine dönüşür.

```sql
CREATE TABLE Policies (
    policyid INTEGER,
    cost     REAL,
    ssn      CHAR(11) NOT NULL,
    PRIMARY KEY (policyid),
    FOREIGN KEY (ssn) REFERENCES Employees
        ON DELETE CASCADE
);

CREATE TABLE Dependents (
    pname    CHAR(20),
    age      INTEGER,
    policyid INTEGER,
    PRIMARY KEY (pname, policyid),
    FOREIGN KEY (policyid) REFERENCES Policies
        ON DELETE CASCADE
);
```

- Slayttaki `PRIMARY KEY (policyid).` (nokta) ve `REFERENCES Employees, ON DELETE` (virgül) sözdizimi hataları
  düzeltildi.
- Zincir: çalışan silinir → policy'leri silinir → policy'lerin dependent'ları silinir.

### 6.10 Alıştırma: futbol ligi

Spesifikasyon (slayttan): Futbol takımları ve oyuncular var. Her oyuncunun name, surname, age ve role'ü var;
name-surname kombinasyonu tekil. Takımların name, coach ve sponsor'ları var; takım adları tekil. Oyuncular takımlara
başlangıç ve bitiş tarihiyle belirlenen bir dönem boyunca ait. Bir takımın çok oyuncusu olabilir, ama bir oyuncu
yalnızca bir takıma ait. Maçlar takımlar arasında, farklı şehirlerde ve tarihlerde oynanır. İki takım farklı
tarihlerde birden çok kez oynayabilir; ama iki takım + bir tarih bir maçı belirler.

- ER (bir olası çözüm):
    - `Players(name, surname, age, role)` — key `(name, surname)`.
    - `Teams(tname, coach, sponsor)` — key `tname`.
    - `Belongs_To: Players — Teams`, descriptive attribute'lar `start_date`, `end_date`; Players tarafında key
      constraint (oyuncu tek takıma ait).
    - `Plays: Teams (home) — Teams (away)` unary relationship + `Date`, descriptive attribute `city`. "İki takım + bir
      tarih bir maçı belirler" → `(home, away, game_date)` key.
- Relational:

```sql
CREATE TABLE Teams (
    tname   VARCHAR(40) PRIMARY KEY,
    coach   VARCHAR(40),
    sponsor VARCHAR(40)
);

CREATE TABLE Players (
    name       VARCHAR(30),
    surname    VARCHAR(30),
    age        INTEGER,
    role       VARCHAR(20),
    tname      VARCHAR(40) REFERENCES Teams,  -- Belongs_To gömüldü (key constraint)
    start_date DATE,
    end_date   DATE,
    PRIMARY KEY (name, surname),
    CHECK (end_date IS NULL OR end_date >= start_date)
);

CREATE TABLE Games (
    home_team VARCHAR(40) REFERENCES Teams,
    away_team VARCHAR(40) REFERENCES Teams,
    game_date DATE,
    city      VARCHAR(40),
    PRIMARY KEY (home_team, away_team, game_date),
    CHECK (home_team <> away_team)
);
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

- Tartışma: oyuncunun takım **geçmişini** (birden çok dönem) tutmak isteseydik `Belongs_To` ayrı tablo olur, PK
  `(name, surname, start_date)` — yine Bölüm 4.2'deki "aynı ilişki farklı dönemlerde" problemi.

### 6.11 Relational model özeti

- Verinin **tablo** hâlinde gösterimi.
- Basit ve sezgisel; şu anda en yaygın kullanılan model.
- Integrity constraint'ler DBA tarafından uygulama semantiğine göre belirtilir; DBMS ihlalleri kontrol eder.
    - İki önemli IC: **primary key** ve **foreign key**. Bunlara ek olarak her zaman **domain constraint**'ler var.
- Güçlü ve doğal sorgu dilleri var (RA, SQL).
- ER'ı relational model'e çevirmenin kuralları var (bu bölümün özeti aşağıda).
- (Slayt destesinin son karesi "beni ağlatan kitaplar" esprisi: cevap bir Data Structures and Algorithms kitabı.)

| ER yapısı | Relational karşılığı |
|---|---|
| Entity set | Tablo; key → PK |
| M:N relationship | Ayrı tablo; PK = katılan key'ler; FK'ler; descriptive attr'lar |
| 1:N relationship (key constraint) | "N" tarafının tablosuna FK + descriptive attr gömülür |
| Total participation | Gömülü FK'de `NOT NULL` |
| Weak entity + identifying relationship | Tek tablo; PK = partial key + owner key; `ON DELETE CASCADE` |
| ISA | Üst + alt tablolar (alt PK = FK → üst) ya da sadece alt tablolar |
| Unary relationship | Key'i rol başına bir kez içeren tablo/kolon |
| Aggregation | Aggregated relationship tablosunun PK'sine FK veren yeni tablo |

### Sık yapılan hatalar / sınav tuzakları

- M:N relationship'i iki tabloya sıkıştırmaya çalışmak. M:N → her zaman 3 tablo.
- 1:N'de FK'yi yanlış tarafa koymak: FK, **key constraint olan** (ok çıkan, "her biri en fazla bir") tarafın
  tablosuna gider. `Manages`'te `ssn` Departments'a gömülür, `did` Employees'e değil.
- Participation'ı `NOT NULL` ile ifade etmeyi unutmak ya da tersine partial participation'a `NOT NULL` koymak.
- Weak entity tablosunda PK'yi sadece partial key yapmak (`pname`); owner key de PK'de olmalı.
- `ON DELETE CASCADE`'i weak entity'de unutmak.
- ISA'da "sadece alt tablolar" yaklaşımını covering = no iken kullanmak (generic kayıtlar kaybolur).
- Relationship'in tipini kolon tipinden (CHAR(1) gibi) bağımsız düşünmek: FK kolon tipi referans verilen PK ile
  aynı olmalı.

### Endüstride

- ORM'ler (Django, SQLAlchemy, Hibernate) bu kuralları otomatik uygular: `ForeignKey` = 1:N, `ManyToManyField` =
  ara tablo, `OneToOneField` = `UNIQUE` FK. Model inheritance seçenekleri ISA'nın üç stratejisidir.
- Data warehouse'ta star schema: fact tablosu bir M:N (hatta n-ary) relationship tablosudur; dimension'lar entity
  tablolarıdır. Bridge tablolar M:N dimension ilişkilerini çözer.
- Self-referencing FK (`manager_id REFERENCES employees`) organizasyon şemalarında çok yaygın; sorgulamak için
  `WITH RECURSIVE` kullanılır.

### Quiz soruları ve çözümleri

#### Quiz 2 (2. sayfa) — Weak entity ve ER → relational

ER diagram: `Customer(Customer_id, Customer_name)` —`Borrows(Date)`→ `Loan(Loan_type, Loan_date)`. `Borrows`
kalın baklava, `Loan` kalın dikdörtgen.

- **Q13.** "A **weak entity** can be identified uniquely only by considering the primary key of another (owner)
  entity. In our example, **Loan** is a weak entity."
- **Q14.** Owner entity ve weak entity set **one-to-many** relationship set'e katılmalı (**one** owner, **many** weak
  entities).
- **Q15.** Weak entity set, identifying relationship set'e **total** participation ile katılmalı. (Öğrencinin
  cevabı "total" — doğru.)
- **Q16.** `CREATE TABLE`'lar (varsayım: `Loan_type` partial key; fotoğrafta kesikli alt çizgi seçilemiyor —
  diagram'da partial key `Loan_date` ise PK'de onu kullan):

```sql
CREATE TABLE Customer (
    Customer_id   INTEGER,
    Customer_name CHAR(64),
    PRIMARY KEY (Customer_id)
);

CREATE TABLE Borrow_Loan (
    Loan_type   CHAR(20),
    Loan_date   DATE,
    Date        DATE,
    Customer_id INTEGER NOT NULL,
    PRIMARY KEY (Loan_type, Customer_id),
    FOREIGN KEY (Customer_id) REFERENCES Customer
        ON DELETE CASCADE
);
```

- `Date` PostgreSQL'de bir tip adı ama kolon adı olarak kullanılabilir (non-reserved keyword); yine de
  `borrow_date` gibi bir ad daha temiz.
- **Q17.** İki entity set + bir relationship set'i neden iki tabloya çevirdik? → Weak entity, identifying
  relationship'e **key constraint** (tek owner) ve **total participation** ile katılıyor. Her loan tam olarak bir
  customer'a ait olduğundan relationship'in bilgisi (`Customer_id`, `Date`) loan satırına gömülebilir; ayrı
  `Borrows` tablosu gereksiz.
- **Q18.** One-to-many relationship'te ER'ı iki tabloya çevirebilir miyiz? → **Evet** ("many" tarafına FK gömülür;
  Bölüm 6.3 `Dept_Mgr`).
- **Q19.** Many-to-many'de iki tabloya çevirebilir miyiz? → **Hayır**; relationship için üçüncü tablo şart
  (her iki taraf da tekrar edebildiği için FK'yi hiçbir tarafa tek değer olarak gömemezsin).
- **Q20.** Süpermarket ER diagram'ı → Bölüm 4.6 final diagram.
- **Q21.** Purchase **many-to-many** (**many** customers, **many** products) — tarih eklenince ternary.
- **Q22.** Participation constraint var mı? → **Hayır** (metin "her müşteri en az bir ürün alır" demiyor).
- **Q23.** Purchase tablosu:

```sql
CREATE TABLE Purchase (
    cid   INTEGER,
    pid   INTEGER,
    pdate TIMESTAMP,
    PRIMARY KEY (cid, pid, pdate),
    FOREIGN KEY (cid) REFERENCES Customer,
    FOREIGN KEY (pid) REFERENCES Product
);
```

- PK'ye `pdate`'i katmazsan aynı müşteri aynı ürünü ikinci kez alamaz (Bölüm 4.6 adım 10).

#### Quiz 5 Q4 — Unary relationship'i çevirmek

ER: `Student(sid, sname, gpa)` ve rolleri `supervisor` / `supervisee` olan `supervise` unary relationship'i;
supervisee rolünden key constraint (ok) var.

- Boşluklar: "Consider the following ER model which has a **unary** type of relationship which means that there is a
  **key** constraint from the student with the role **supervisee** to the student with role **supervisor**. Converting
  this ER model to relational model can be done using **one** or **two** relations. Both options are OK since there is
  no **participation** constraint from the side of the supervisee."
- İki tablolu çözüm:

```sql
CREATE TABLE Student (
    sid   INTEGER PRIMARY KEY,
    sname VARCHAR(30),
    gpa   REAL
);

CREATE TABLE Supervise (
    supervisee INTEGER PRIMARY KEY REFERENCES Student (sid),  -- key constraint
    supervisor INTEGER NOT NULL REFERENCES Student (sid)
);
```

- Tek tablolu çözüm: `Student(sid, sname, gpa, supervisor_sid REFERENCES Student)`; supervisor'ı olmayanlarda NULL.
  Participation olmadığı için NULL'a izin vermek doğru; total participation olsaydı `NOT NULL` eklerdik.

> Not: bu iki quiz kodu dokümantasyondan değil, çözüm amaçlı yazıldı.

### Kaynaklar

- Ramakrishnan & Gehrke, *Database Management Systems*, 3rd ed. — Section 3.5 (Logical Database Design: ER to
  Relational). [Kitap sayfası](https://pages.cs.wisc.edu/~dbbook/)
- Silberschatz, Korth, Sudarshan, *Database System Concepts*, 7th ed. — Section 6.7 (Reduction to Relational
  Schemas). [db-book.com](https://db-book.com/)
- PostgreSQL Docs: [5.5 Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)
