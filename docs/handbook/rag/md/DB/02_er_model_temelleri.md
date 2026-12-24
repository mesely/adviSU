---
course: DB
course_title: "Database Systems (CS 306)"
title: "2. Entity-Relationship (ER) Model — Temel Kavramlar"
language: tr
source: DB/02_er_model_temelleri.md
covers:
  - "Conceptual design nedir, neden kod yazmadan önce ER çizilir"
  - "Entity, entity set, attribute, domain, key"
  - "Relationship, relationship set, relationship attribute'ları"
  - "Degree: unary (role'lerle), binary, ternary relationship set'ler"
  - "ER diagram gösterimi (dikdörtgen / elips / baklava) ve Mermaid karşılığı"
sections:
  - {line: 34, title: "2.1 Think before doing it"}
  - {line: 52, title: "2.2 Entity ve entity set"}
  - {line: 69, title: "2.3 Relationship ve relationship set"}
  - {line: 82, title: "2.4 ER diagram gösterimi"}
  - {line: 118, title: "2.5 Degree: relationship'e kaç entity set katılıyor?"}
  - {line: 146, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 155, title: "Endüstride"}
  - {line: 164, title: "Kaynaklar"}
---

## 2. Entity-Relationship (ER) Model — Temel Kavramlar

**Bu bölümde:**

- Conceptual design nedir, neden kod yazmadan önce ER çizilir
- Entity, entity set, attribute, domain, key
- Relationship, relationship set, relationship attribute'ları
- Degree: unary (role'lerle), binary, ternary relationship set'ler
- ER diagram gösterimi (dikdörtgen / elips / baklava) ve Mermaid karşılığı

### 2.1 Think before doing it

- Çoğu yazılım projesinde olduğu gibi, bir şey yapmadan önce düşünmen gerekir.
- Database uygulamasını geliştirmeden önce **requirements**'ı toplar, sonra bir **conceptual model** kurarsın.
- **ER model**, conceptual DB design için yaygın kabul görmüş standarttır (Chen, 1976).
- Tasarım hattı:

| Adım | Çıktı | Bu handbook'ta |
|---|---|---|
| Requirements analysis | Metin (ör. Company database paragrafı) | Bölüm 1 |
| Conceptual design | ER diagram | Bölüm 2–4 |
| Logical design | Relational schema (`CREATE TABLE`'lar) | Bölüm 5–6 |
| Schema refinement | Normal form'lara decomposition | Bölüm 15–18 |
| Physical design | Index'ler, tuning | İkinci yarı |

Bunu şöyle düşün: ER diagram bir evin mimari krokisi. Kroki üzerinde bir duvarı kaydırmak silgiyle 5 saniye;
beton döküldükten (tablolar dolduktan, uygulama yazıldıktan) sonra aynı değişiklik haftalar sürer.

### 2.2 Entity ve entity set

- **Entity:** var olan ve diğer nesnelerden ayırt edilebilen bir nesne. Örnek: bir öğrenci, bir ders, bir hoca.
- Entity'nin kendisini tarif eden **attribute**'ları vardır: `name`, `address`, `id`.
- **Entity set:** aynı özellikleri (aynı attribute'ları) paylaşan entity'lerin kümesi.
    - `Instructors = {Y. Saygın, H. Yenigün, A. Levi, E. Savaş}`
    - `Courses = {CS306, CS308, MATH204}`
- **Entity set'ler overlap edebilir (kesişebilir).** Slayttaki "Example?" sorusunun cevabı: `Instructors` ve
  `Students` — doktora öğrencisi olup aynı zamanda ders veren biri iki kümenin de elemanıdır (TA / PhD student).
- Her attribute'un bir **domain**'i vardır: alabileceği değerlerin kümesi (ör. `sid` için 8 haneli sayılar,
  `name` için 20 karaktere kadar string).
- Her entity set'in bir **key**'i vardır: entity'yi tek başına belirleyen (minimal) attribute kümesi.
  ER diagram'da key, attribute adının **altı çizilerek** gösterilir.

Bunu şöyle düşün: entity set bir sınıf listesi, entity listedeki tek bir satır, attribute'lar sütun başlıkları,
key de "öğrenci numarası" sütunu — iki kişinin adı aynı olabilir ama numarası olamaz.

### 2.3 Relationship ve relationship set

- **Relationship:** iki ya da daha fazla entity'yi ilişkilendirir. Örnek: "Ali is enrolled in CS306",
  "Mert is enrolled in CS306".
- **Relationship set:** aynı türden relationship'lerin kümesi (ör. bütün öğrenci kayıtları = `Enrolled`).
    - Slaytta "collection of all relationship sets" yazıyor; doğrusu "collection of all **relationships**
      with the same properties".
- **Relationship set'lerin de attribute'u olabilir** (descriptive attribute). Örnek: `Enrolled` üzerinde
  `semester`; `Works_In` üzerinde `since`. Bu bilgi ne öğrenciye ne derse aittir — ikisinin *birlikteliğine* aittir.
- Önemli incelik: bir relationship, katılan entity'lerin key'leriyle belirlenir. Yani `Enrolled` içinde aynı
  `(sid, cid)` çifti **bir kez** bulunabilir; descriptive attribute relationship'i ayırt etmeye yetmez.
  (Bu, Bölüm 4'teki "aynı ürünü farklı tarihlerde almak" probleminin kaynağı.)

### 2.4 ER diagram gösterimi

| Şekil | Anlamı |
|---|---|
| Dikdörtgen (rectangle) | Entity set |
| Elips (ellipse) | Attribute |
| Altı çizili attribute | Key |
| Baklava (diamond) | Relationship set |
| Çizgi | Entity set'in relationship'e katılımı |
| Ok (arrow) | Key constraint (Bölüm 3) |
| Kalın çizgi (thick line) | Total participation (Bölüm 3) |
| Kalın dikdörtgen / kalın baklava | Weak entity set / identifying relationship (Bölüm 3) |
| Üçgen "ISA" | ISA hierarchy (Bölüm 3) |
| Kesikli kutu | Aggregation (Bölüm 3) |

Slayttaki ilk diagram: `Student(sid, name)` —`Enrolled(semester)`— `Course(cid, cname)`.

```mermaid
erDiagram
    STUDENT {
        string sid PK
        string name
    }
    COURSE {
        string cid PK
        string cname
    }
    ENROLLED {
        string semester
    }
    STUDENT }o--o{ COURSE : "Enrolled (semester)"
```

> Not: Mermaid `erDiagram` crow's-foot gösterimi kullanır, slaytlar ise Chen / Ramakrishnan gösterimini (baklava +
> ok + kalın çizgi). Mermaid'de relationship'in kendi attribute'u çizilemediği için etikette parantez içinde yazıldı.

### 2.5 Degree: relationship'e kaç entity set katılıyor?

- **Degree** of a relationship set = relationship'e katılan entity set sayısı.

| Degree | Ad | Örnek |
|---|---|---|
| 1 | Unary (recursive) | `Student` —helps— `Student` (tutor / tutee) |
| 2 | Binary | `Student` —Enrolled— `Course` |
| 3 | Ternary | `Customer` —borrows— `Loan` — `Branch` |

#### Unary relationship ve role'ler

- Aynı entity set'e ait entity'ler arasında relationship olabilir.
- Bu durumda her entity ilişkide bir **role** oynar; role adları çizgilerin üstüne yazılır:
    - `Student` —helps—: role'ler **tutor** ve **tutee**.
    - `Employees` —Reports_to—: role'ler **supervisor** ve **subordinate**. (Slaytta kutunun adı "employer"
      yazılmış; attribute'lar `eid`, `ename`.)
- Role adları relational model'e çevirirken kolon adı olur: `Reports_To(supervisor_eid, subordinate_eid)`.

Bunu şöyle düşün: bir futbol maçında iki takım da `Teams` kümesinden gelir ama biri "ev sahibi", diğeri "deplasman"
rolündedir. Role adı olmadan `(GS, FB)` ile `(FB, GS)` arasındaki farkı anlatamazsın.

#### Ternary relationship

- `Customer`, `Loan`, `Branch` üç entity set'i ve aralarında `borrows` relationship'i: "müşteri C, şube B'den
  L kredisini aldı" bilgisi **üçlü** olarak tutulur: `(c, l, b)`.
- Ternary'yi üç ayrı binary'ye bölmek her zaman aynı bilgiyi vermez (Bölüm 4.3'te ayrıntı).

### Sık yapılan hatalar / sınav tuzakları

- Entity ile entity set'i karıştırmak: dikdörtgen **küme**dir (`Students`), tek öğrenci değil.
- Relationship attribute'unu (ör. `since`) entity'lerden birine yazmak. Test: "Bu bilgi tek başına çalışana mı
  ait, departmana mı, yoksa ikisinin birlikteliğine mi?"
- Key'in altını çizmeyi unutmak (Quiz 1 ve Quiz 3'te "diagramdaki hatayı bul" sorusu bu tür şeylerden çıkıyor).
- Unary relationship'te role adlarını yazmamak.
- Relationship set'in kendi key'i varmış gibi düşünmek: relationship, katılan entity'lerin key'leriyle belirlenir.

### Endüstride

- ER diagram'lar bugün çoğunlukla crow's-foot gösterimiyle ve araçla çizilir: dbdiagram.io, draw.io, Lucidchart,
  DBeaver'ın ER görünümü, Mermaid `erDiagram` (README / dokümantasyon içinde).
- Data warehouse tarafında aynı düşünce "conceptual → logical → physical model" adıyla yaşar; fact tablosu çoğu
  zaman bir relationship set'tir (müşteri–ürün–tarih), dimension'lar entity set'lerdir.
- Gerçek projede ER'ı kimse "bir kere çizip bırakmaz"; migration'larla birlikte evrilir. Ama ilk kroki yanlışsa
  (ör. many-to-many'yi one-to-many sanmak) düzeltmesi en pahalı hata odur.

### Kaynaklar

- P. P. Chen (1976). "The Entity-Relationship Model — Toward a Unified View of Data." *ACM Transactions on Database
  Systems* 1(1): 9–36. [doi:10.1145/320434.320440](https://doi.org/10.1145/320434.320440)
- Ramakrishnan & Gehrke, *Database Management Systems*, 3rd ed. — Chapter 2 (Introduction to Database Design).
  [Kitap sayfası](https://pages.cs.wisc.edu/~dbbook/)
- Silberschatz, Korth, Sudarshan, *Database System Concepts*, 7th ed. — Chapter 6 (Database Design Using the E-R
  Model). [db-book.com](https://db-book.com/)
