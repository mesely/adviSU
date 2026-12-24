---
course: DB
course_title: "Database Systems (CS 306)"
title: "3. ER Model — Constraint'ler ve İleri Yapılar"
language: tr
source: DB/03_er_kisitlar.md
covers:
  - "Mapping cardinality: one-to-one, one-to-many, many-to-one, many-to-many"
  - "Key constraint (ok) ve participation constraint (kalın çizgi)"
  - "Weak entity set, identifying relationship, partial key"
  - "ISA hierarchy: overlap ve covering constraint'leri"
  - "Aggregation: bir relationship'i entity gibi kullanmak"
sections:
  - {line: 35, title: "3.1 Mapping cardinalities"}
  - {line: 55, title: "3.2 Key constraint"}
  - {line: 71, title: "3.3 Participation constraint"}
  - {line: 91, title: "3.4 Weak entity set"}
  - {line: 125, title: "3.5 ISA (\"is a\") hierarchies"}
  - {line: 154, title: "3.6 Aggregation"}
  - {line: 175, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 188, title: "Endüstride"}
  - {line: 199, title: "Kaynaklar"}
---

## 3. ER Model — Constraint'ler ve İleri Yapılar

**Bu bölümde:**

- Mapping cardinality: one-to-one, one-to-many, many-to-one, many-to-many
- Key constraint (ok) ve participation constraint (kalın çizgi)
- Weak entity set, identifying relationship, partial key
- ISA hierarchy: overlap ve covering constraint'leri
- Aggregation: bir relationship'i entity gibi kullanmak

### 3.1 Mapping cardinalities

Binary bir relationship'te "bir taraftaki bir entity, karşı taraftan kaç entity ile eşleşebilir?" sorusunun cevabı.
Slaytlardaki `Manages` (Employees–Departments) örneğiyle:

| Tür | `Manages` için anlamı | `(e1,d1)` varken `(e1,d2)` olur mu? | `(e1,d1)` varken `(e2,d1)` olur mu? |
|---|---|---|---|
| **One-to-one** | Bir employee en fazla bir department yönetir, bir department'ın en fazla bir manager'ı var | Hayır | Hayır |
| **One-to-many** | Bir employee birden çok department yönetebilir; her department'ın en fazla bir manager'ı var | Evet | Hayır |
| **Many-to-one** | Bir department'ı birden çok employee yönetebilir ama bir employee en fazla bir department yönetir | Hayır | Evet |
| **Many-to-many** | Bir employee birden çok department yönetebilir, bir department'ı birden çok employee yönetebilir | Evet | Evet |

- "One-to-many" mi "many-to-one" mı dediğin, hangi taraftan okuduğuna bağlı. Sınavda her zaman cümleyle yaz:
  "one employee — many departments".
- `Works_In` örneği: bir employee birden çok department'ta çalışabilir, bir department'ın birden çok çalışanı
  olabilir → **many-to-many**. Diagram'da ok yok, düz çizgiler.

Bunu şöyle düşün: one-to-one = evlilik (kişi–eş), one-to-many = anne–çocuk (bir annenin çok çocuğu, her çocuğun
tek annesi), many-to-many = öğrenci–ders.

### 3.2 Key constraint

- `Manages`: "bir employee birden çok department yönetebilir ama **bir department'ın sadece bir manager'ı var**."
- Buna **key constraint** denir ve diagram'da **ok** ile gösterilir: ok, kısıtlanan entity set'ten
  (`Departments`) relationship'e (`Manages`) doğru çizilir.
- Neden "key" constraint? Çünkü `Manages` relationship set'inde `did` artık tek başına key'dir: bir `did` değeri
  en fazla bir `Manages` satırında görünebilir.
- İki tarafa da ok koyarsan (hem `Employees → Manages` hem `Departments → Manages`): bir employee en fazla bir
  department yönetir **ve** bir department'ın en fazla bir manager'ı vardır → **one-to-one**.

| Diagram | Okunuşu |
|---|---|
| `Employees — Works_In — Departments` (ok yok) | many-to-many |
| `Employees — Manages ← Departments` | Her department en fazla 1 employee tarafından yönetilir (one-to-many) |
| `Employees → Manages ← Departments` | one-to-one |

### 3.3 Participation constraint

- "Her department'ın **mutlaka** bir manager'ı olmalı" diyorsak, `Departments`'ın `Manages`'e katılımı **total**dir.
  Aksi hâlde **partial**.
- Gösterim: entity set ile relationship arasındaki çizgi **kalın (thick line)** çizilir.
- Key constraint ile birleşince: `Departments ⇒ Manages` (kalın ok) = "her department'ın **tam olarak bir**
  manager'ı var" (en az bir: participation; en fazla bir: key constraint).
- `Works_In` üzerinde:
    - "Her employee mutlaka bir department'ta çalışmalı" → `Employees`–`Works_In` çizgisi kalın.
    - "Ayrıca her department'ta mutlaka çalışan(lar) olmalı" → `Departments`–`Works_In` çizgisi de kalın.

| Kısıt | Soru | Gösterim | "En az / en fazla" dili |
|---|---|---|---|
| Key constraint | En fazla kaç relationship'e katılabilir? | Ok | en fazla 1 |
| Participation constraint | Katılmak zorunda mı? | Kalın çizgi | en az 1 |
| İkisi birden | | Kalın ok | tam olarak 1 |

Bunu şöyle düşün: key constraint "birden fazla olamaz" der (tek eşlilik), participation constraint "hiç olmayamaz"
der (zorunlu askerlik). İkisi bağımsız kurallardır; biri diğerini gerektirmez.

### 3.4 Weak entity set

- **Weak entity:** sadece başka bir (**owner**) entity'nin primary key'i de hesaba katılarak unique biçimde
  belirlenebilen entity.
- Örnek: `Dependents(pname, age)` — çalışanın bakmakla yükümlü olduğu kişiler. İki farklı çalışanın "Ayşe" adında
  çocuğu olabilir; `pname` tek başına key değil. `(ssn, pname)` birlikte belirler.
- Gösterim:
    - Weak entity set **kalın çizgili dikdörtgen** ile,
    - weak entity ile owner arasındaki **identifying relationship** (`Policy`) **kalın çizgili baklava** ile,
    - weak entity'nin kendi içindeki ayırt edici attribute'u (**partial key**, burada `pname`) **kesikli alt çizgi**
      ile gösterilir.
- Slayttaki soru: "Identifying relationship üzerindeki constraint'ler için ne söyleyebilirsin?" Cevap:
    - Owner entity set ile weak entity set **one-to-many** bir relationship set'e katılmalıdır (bir owner, çok
      weak entity) → weak entity tarafında **key constraint**.
    - Weak entity set'in identifying relationship'e katılımı **total** olmalıdır (sahipsiz dependent olmaz).
- `Policy` üzerindeki `cost` descriptive attribute'tur.

```mermaid
erDiagram
    EMPLOYEES {
        string ssn PK
        string name
        int lot
    }
    DEPENDENTS {
        string pname "partial key"
        int age
    }
    EMPLOYEES ||--o{ DEPENDENTS : "Policy (cost)"
```

Bunu şöyle düşün: apartman dairesi weak entity'dir. "Daire 5" tek başına hiçbir şey ifade etmez; "Gül Apartmanı,
Daire 5" deyince belirlenir. Apartman yıkılırsa (owner silinirse) daireler de gider (`ON DELETE CASCADE`).

### 3.5 ISA ("is a") hierarchies

- `Hourly_Emps ISA Employees`, `Contract_Emps ISA Employees`.
    - `Employees(ssn, name, lot)`
    - `Hourly_Emps(hourly_wages, hours_worked)`
    - `Contract_Emps(contractid)`
- C++ ya da diğer programlama dillerindeki gibi attribute'lar **inherit** edilir: `A ISA B` dersek her A entity'si
  aynı zamanda bir B entity'sidir.
- İki constraint sorulur:
    - **Overlap constraint:** Şerafettin (kitaptaki "Joe") hem `Hourly_Emps` hem `Contract_Emps` olabilir mi?
      (allowed / disallowed)
    - **Covering constraint:** Her `Employees` entity'si mutlaka `Hourly_Emps` ya da `Contract_Emps` olmak zorunda
      mı? (yes / no)
- ISA kullanma sebepleri:
    - Bir subclass'a özel **descriptive attribute** eklemek (`hourly_wages` sadece saatlik çalışanlarda anlamlı).
    - Bir relationship'e katılan entity'leri belirlemek (ör. sadece `Contract_Emps` bir `Contract` relationship'ine
      katılabilir).
- **Specialization vs. generalization:**
    - Specialization: üstten alta — `Employees`'i alt sınıflara bölmek (top-down).
    - Generalization: alttan üste — `Hourly_Emps` ve `Contract_Emps`'in ortak özelliklerini görüp `Employees`
      üst sınıfını çıkarmak (bottom-up).

| Overlap | Covering | Anlamı | Örnek |
|---|---|---|---|
| Disallowed | Yes | Her entity tam olarak bir subclass'ta (disjoint + total) | Ürün ya food ya electronics |
| Disallowed | No | En fazla bir subclass'ta | Generic ürün de olabilir |
| Allowed | Yes | En az bir subclass'ta | Kişi: öğrenci ve/veya çalışan |
| Allowed | No | Sıfır, bir ya da iki subclass'ta | En serbest durum |

### 3.6 Aggregation

- Bir relationship set'i, (entity set'ler ve) **başka bir relationship set** ile ilişkilendirmemiz gerektiğinde
  kullanılır.
- Aggregation, bir relationship set'i başka relationship'lere katılım amacıyla **entity set gibi** ele almamızı
  sağlar. Gösterim: relationship ve katılan entity set'ler **kesikli bir kutu** içine alınır.
- Örnek:
    - `Projects(pid, started_on, pbudget)` —`Sponsors(since)`— `Departments(did, dname, budget)`
    - `Employees(ssn, name, lot)` —`Monitors(until)`— **[Sponsors]**
    - Anlamı: bir department bir project'e sponsor olur; bu **sponsorluğu** (project'i ya da department'ı değil,
      ikisinin ilişkisini) bir employee izler.
- **Aggregation vs. ternary relationship:**
    - `Monitors` ayrı bir relationship'tir ve kendi descriptive attribute'u (`until`) vardır.
    - Ayrıca "her sponsorship en fazla bir employee tarafından monitor edilir" diyebiliriz (key constraint).
      Bunu `Projects–Departments–Employees` ternary relationship'i ile ifade edemezdin.
    - Ternary yapsaydık monitor'u olmayan sponsorluğu da kaydedemezdik (ternary relationship üç entity'yi birden
      ister).

Bunu şöyle düşün: "Ali ile Ayşe evli" bir relationship. "Bu evliliğe nikâh memuru Mehmet şahitlik etti" dediğinde
Mehmet, Ali'ye ya da Ayşe'ye değil **evliliğin kendisine** bağlanır. Aggregation tam olarak bu.

### Sık yapılan hatalar / sınav tuzakları

- Okun yönünü ters çizmek: ok, "en fazla bir" kısıtı olan entity set'ten relationship'e gider. "Her department'ın
  en fazla bir manager'ı var" → ok `Departments`'tan çıkar.
- Key constraint ile participation constraint'i aynı şey sanmak. `(e1,d1)` ve `(e1,d2)` testi key constraint
  içindir; "hiç manager'ı olmayan department olur mu?" testi participation içindir.
- Weak entity'yi normal dikdörtgenle çizmek, identifying relationship'i normal baklavayla çizmek, partial key'i
  düz çizgiyle çizmek (Quiz 1 Q12 tam olarak bunu soruyor).
- Weak entity'de total participation + key constraint'i unutmak.
- ISA'da overlap ve covering'i birbirine karıştırmak: overlap "ikisi birden olabilir mi?", covering "hiçbiri
  olmayabilir mi?" sorusudur.
- Aggregation gereken yerde ternary çizmek ve "her sponsorship en fazla bir monitor" kısıtını kaybetmek.

### Endüstride

- Crow's-foot gösteriminde aynı iki kısıt çizginin ucundaki iki işaretle verilir: iç işaret (O ya da |) =
  participation (optional / mandatory), dış işaret (| ya da kaz ayağı) = cardinality (one / many).
- Weak entity gerçek hayatta "detail" tablolarıdır: `order_items` (owner: `orders`), `invoice_lines`,
  `address` satırları. Tipik işareti composite primary key + `ON DELETE CASCADE`.
- ISA hierarchy'ler ORM'lerde üç stratejiyle karşına çıkar: single-table (tek tablo + `type` kolonu),
  joined-table (üst + alt tablolar), table-per-class (sadece alt tablolar). Bölüm 6.6'daki seçeneklerin aynısı.
- Aggregation çoğu zaman "ilişki tablosuna kendi surrogate id'sini ver ve ona foreign key bağla" şeklinde uygulanır
  (ör. `sponsorship_id`).

### Kaynaklar

- Ramakrishnan & Gehrke, *Database Management Systems*, 3rd ed. — Sections 2.4 (Additional Features of the ER
  Model: key constraints, participation constraints, weak entities, class hierarchies, aggregation).
  [Kitap sayfası](https://pages.cs.wisc.edu/~dbbook/)
- P. P. Chen (1976). "The Entity-Relationship Model — Toward a Unified View of Data." *ACM TODS* 1(1): 9–36.
  [doi:10.1145/320434.320440](https://doi.org/10.1145/320434.320440)
- Silberschatz, Korth, Sudarshan, *Database System Concepts*, 7th ed. — Chapter 6. [db-book.com](https://db-book.com/)
