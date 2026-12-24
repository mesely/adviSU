---
course: DB
course_title: "Database Systems (CS 306)"
title: "4. ER ile Conceptual Design — Tasarım Kararları ve Vaka Çalışmaları"
language: tr
source: DB/04_er_tasarim_ornekler.md
covers:
  - "Entity mi attribute mu, entity mi relationship mi, binary mi ternary mi? (design choices)"
  - "`Works_In2` vs `Works_In3` (Duration) ve `Covers` vs `Purchaser`/`Beneficiary` örnekleri"
  - "ER summary: hangi constraint'ler ER'da ifade edilebilir, hangileri edilemez"
  - "Sınıf örnekleri: banka, film–oyuncu–yönetmen–stüdyo, remake"
  - "Vaka çalışması: süpermarket ER diagram'ını cümle cümle kurmak (1_5 ER Model Example)"
  - "Quiz 1 (ER) soruları ve çözümleri"
sections:
  - {line: 38, title: "4.1 Conceptual design'da verilen kararlar"}
  - {line: 50, title: "4.2 Entity vs. attribute"}
  - {line: 104, title: "4.3 Binary vs. ternary relationship"}
  - {line: 142, title: "4.4 Sınıf içi örnekler"}
  - {line: 188, title: "4.5 ER özeti (Summary of Conceptual Design)"}
  - {line: 211, title: "4.6 Vaka çalışması: süpermarket (ER Model Example)"}
  - {line: 296, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 308, title: "Endüstride"}
  - {line: 319, title: "Quiz soruları ve çözümleri"}
  - {line: 366, title: "Kaynaklar"}
---

## 4. ER ile Conceptual Design — Tasarım Kararları ve Vaka Çalışmaları

**Bu bölümde:**

- Entity mi attribute mu, entity mi relationship mi, binary mi ternary mi? (design choices)
- `Works_In2` vs `Works_In3` (Duration) ve `Covers` vs `Purchaser`/`Beneficiary` örnekleri
- ER summary: hangi constraint'ler ER'da ifade edilebilir, hangileri edilemez
- Sınıf örnekleri: banka, film–oyuncu–yönetmen–stüdyo, remake
- Vaka çalışması: süpermarket ER diagram'ını cümle cümle kurmak (1_5 ER Model Example)
- Quiz 1 (ER) soruları ve çözümleri

### 4.1 Conceptual design'da verilen kararlar

- ER ile tasarım yaparken her seferinde şu sorularla karşılaşırız:
    - Bir kavram **entity** olarak mı, yoksa **attribute** olarak mı modellenmeli?
    - Bir kavram **entity** olarak mı, yoksa **relationship** olarak mı modellenmeli?
    - Relationship'ler **binary** mi, **ternary** mi olmalı? **Aggregation** gerekir mi?
- ER modelindeki constraint'ler:
    - Verinin anlamının (data semantics) büyük kısmı ER'da yakalanabilir ve yakalanmalıdır.
    - Ama **bazı constraint'ler ER diagram'larında ifade edilemez** (ör. "bir çalışanın maaşı manager'ının
      maaşını geçemez" gibi değer karşılaştırmaları, functional dependency'ler). Bunlar sonra relational
      tarafta `CHECK`, trigger ya da uygulama koduyla yazılır; FD'leri Bölüm 15'te göreceğiz.

### 4.2 Entity vs. attribute

- Soru: `address`, `Employees`'in bir attribute'u mu olmalı, yoksa `Employees`'e bir relationship ile bağlanan
  ayrı bir entity mi?
- Cevap: address bilgisini **nasıl kullanacağımıza** ve verinin anlamına bağlı:
    - Bir çalışanın **birden fazla adresi** olabiliyorsa, address bir **entity** olmalıdır; çünkü attribute'lar
      **set-valued olamaz** (bir attribute tek bir değer taşır).
    - Adresin **yapısı** önemliyse (city, street vb.) — ör. "belli bir şehirdeki çalışanları getir" diyeceksek —
      address yine **entity** olmalıdır; çünkü attribute değerleri **atomic**'tir.
- Bunu şöyle düşün: attribute, kişinin üzerindeki tek bir etiket gibidir ("doğum yılı: 1999"). Bir kişinin üç adresi
  varsa üç etiket yapıştıramazsın; adresleri ayrı kartlara yazıp kişiye iple bağlarsın — o kartlar entity'dir.

#### Relationship'in descriptive attribute'larında aynı problem

- `Works_In2(ssn, did, from, to)`: çalışan–department ilişkisinde `from` ve `to` relationship'in attribute'ları.
- Problem: `Works_In2`, bir çalışanın aynı department'ta **iki ya da daha fazla dönem** çalışmasına izin vermez.
    - Neden? Bir relationship instance'ı, katılan entity'lerin key'leriyle, yani `(ssn, did)` ile belirlenir.
      `(e1, d1)` çifti relationship set'te en fazla **bir kez** bulunabilir → tek bir `(from, to)` çifti.
- Bu, bir çalışan için birden fazla adres kaydetmek istemekle aynı problem: relationship'in her instance'ı için
  descriptive attribute'un **birden fazla değerini** kaydetmek istiyoruz.
- Çözüm `Works_In3`: `Duration(from, to)` diye ayrı bir entity set oluşturup relationship'i ternary yapmak:
  `Employees — Works_In3 — Departments`, `Works_In3 — Duration`.
    - Artık instance `(ssn, did, from, to)` ile belirlenir; aynı `(e1, d1)` farklı `Duration`'larla tekrar edebilir.

```mermaid
erDiagram
    EMPLOYEES {
        string ssn PK
        string name
        int lot
    }
    DEPARTMENTS {
        int did PK
        string dname
        int budget
    }
    DURATION {
        date from_ PK
        date to_ PK
    }
    WORKS_IN3 {
        string ssn FK
        int did FK
        date from_ FK
        date to_ FK
    }
    EMPLOYEES ||--o{ WORKS_IN3 : ""
    DEPARTMENTS ||--o{ WORKS_IN3 : ""
    DURATION ||--o{ WORKS_IN3 : ""
```

> Not: Mermaid `erDiagram`'da baklava (relationship) şekli yok; ternary relationship'i ortadaki `WORKS_IN3`
> kutusuyla gösterdim. `from`/`to` SQL'de reserved word olduğu için `from_`/`to_` yazdım.

### 4.3 Binary vs. ternary relationship

- Slayttaki "bad design": `Employees — Covers — Policies — Dependents` tek bir ternary relationship.
    - İstek: her policy **yalnızca bir** çalışana ait olsun (policy'nin tek sahibi var).
    - Ternary'de bunu sağlamak için `Policies` üzerinde key constraint koyarsak: her policy relationship set'te en
      fazla **bir kez** geçer → bir policy sadece **tek bir dependent'ı** kapsayabilir! İstemediğimiz bir kısıt.
    - Ayrıca "her policy en az bir dependent'ı kapsamalı", "dependent weak entity'dir ve policy ile tanımlanır" gibi
      istekler ternary ile ifade edilemez.
- "Better design": iki ayrı binary relationship.
    - `Purchaser: Employees — Policies` → `Policies`'te key constraint + total participation (her policy'nin tam bir
      sahibi var).
    - `Beneficiary: Policies — Dependents` → `Dependents` artık **weak entity**, owner'ı `Policies`; identifying
      relationship `Beneficiary` (key constraint + total participation).
    - Bir policy birden çok dependent'ı kapsayabilir; her dependent tam olarak bir policy ile tanımlanır.

```mermaid
erDiagram
    EMPLOYEES {
        string ssn PK
        string name
        int lot
    }
    POLICIES {
        int policyid PK
        int cost
    }
    DEPENDENTS {
        string pname "partial key"
        int age
    }
    EMPLOYEES ||--o{ POLICIES : "Purchaser"
    POLICIES ||--|{ DEPENDENTS : "Beneficiary (identifying)"
```

- Genel kural: ternary relationship'i iki binary'ye bölmek her zaman doğru değildir, her zaman yanlış da değildir.
  `Contracts(supplier, part, department)` gibi gerçekten üç tarafın aynı anda anlamlı olduğu durumlarda ternary
  gerekir (Ramakrishnan & Gehrke 2.5.3). Karar, hangi constraint'leri ifade etmek istediğine bağlı.

### 4.4 Sınıf içi örnekler

#### Örnek 1 — Banka

- Spesifikasyon: Banks, branches, accounts ve customers var. Attribute, relationship ve constraint düşün, sonra
  ER diagram çiz.
- Bir olası çözüm (ER design subjective, tek doğru cevap yok):
    - `Banks(code, name, addr)`.
    - `Branches(branch_no, addr)` → **weak entity**, owner `Banks` (şube numarası "Şube 5" tek başına bir şey ifade
      etmez, "X Bankası Şube 5" deyince belirlenir). Identifying relationship `Has_Branch`.
    - `Accounts(acc_no, type, balance)` → `Held_At` ile `Branches`'e bağlı: her hesap tam olarak bir şubede
      (key constraint + total participation).
    - `Customers(ssn, name, addr)` → `Owns` ile `Accounts`'a bağlı: many-to-many (ortak hesap olabilir), her hesabın en
      az bir sahibi olmalı (Accounts tarafında total participation).

```mermaid
erDiagram
    BANKS ||--|{ BRANCHES : "Has_Branch (identifying)"
    BRANCHES ||--o{ ACCOUNTS : "Held_At"
    CUSTOMERS }o--|{ ACCOUNTS : "Owns"
```

#### Örnek 2 — Film, oyuncu, yönetmen, stüdyo (Quiz 1 Q15 ile aynı)

- Spesifikasyon: movies, actors, directors var. Directors direct movies, actors play in movies. Studios own movies.
- Bir olası çözüm:
    - Entity set'ler: `Movies(mid, title, year)`, `Actors(aid, name)`, `Directors(did, name)`, `Studios(sid, name)`.
    - `Directs: Directors — Movies`: her filmin bir yönetmeni olduğunu varsayarsak `Movies` tarafında key + total
      participation (one-to-many). Birden fazla yönetmenli filmler varsa many-to-many yapılır.
    - `Plays_In: Actors — Movies`: many-to-many, descriptive attribute `role` (karakter adı).
    - `Owns: Studios — Movies`: her film tam olarak bir stüdyoya ait → `Movies` tarafında key + total.

```mermaid
erDiagram
    DIRECTORS ||--o{ MOVIES : "Directs"
    STUDIOS ||--o{ MOVIES : "Owns"
    ACTORS }o--o{ MOVIES : "Plays_In (role)"
```

#### Örnek 3 — "Bir filmin remake'i olursa?"

- Remake de bir film. Yani iki film arasında bir ilişki: **unary (recursive) relationship** `Remake_Of: Movies — Movies`.
- Role'leri yaz: `original` ve `remake`. Bir remake'in tek bir original'i olduğunu varsayarsak `remake` rolü
  tarafında key constraint vardır (bir original'in birden çok remake'i olabilir).
- Bölüm 2.5'teki `Reports_To(supervisor, subordinate)` ile aynı kalıp.

### 4.5 ER özeti (Summary of Conceptual Design)

- Conceptual design, **requirements analysis**'ten sonra gelir.
    - Saklanacak verinin **high-level** bir tanımını verir.
- ER model conceptual design için popülerdir:
    - Yapıları ifade gücü yüksektir ve insanların uygulamaları hakkında düşünme biçimine yakındır.
    - Temel yapılar: **entities, relationships, attributes** (entity'lerin ve relationship'lerin).
    - Ek yapılar: **weak entities, ISA hierarchies, aggregation**.
    - Not: ER modelinin birçok varyasyonu var (Chen gösterimi, crow's-foot, UML class diagram).
- ER'da ifade edilebilen integrity constraint'ler: **key constraints, participation constraints, ISA için
  overlap/covering constraints**. Bazı **foreign key** constraint'leri de relationship set tanımında örtük olarak var
  (relationship, katılan entity'lerin key'lerine referans verir).
- Bazı constraint'ler ER'da **ifade edilemez**. Constraint'ler, bir kurum için en iyi tasarımı belirlemede önemli rol
  oynar.
- **ER design subjective**'dir. Bir senaryoyu modellemenin çoğu zaman birçok yolu vardır; büyük bir kurumda
  alternatifleri analiz etmek zor olabilir. Sık verilen kararlar:
    - entity vs. attribute, entity vs. relationship, binary vs. n-ary relationship, ISA kullanıp kullanmamak,
      aggregation kullanıp kullanmamak.
- İyi tasarımı garanti etmek için ortaya çıkan relational schema **analiz edilip refine edilmelidir** →
  schema refinement ve normal forms (Bölüm 15–18).
- Projenin ikinci adımı: kendi uygulamanın gereksinimlerine göre entity listesini yaz, attribute'lar ve
  relationship'lerle birlikte ER diagram'ı çiz.

### 4.6 Vaka çalışması: süpermarket (ER Model Example)

- Öğrenme planı: şimdiye kadar öğrendiğimiz kavramları tekrar edip bir case study üzerinde uygulamak.
- Gereksinim metni (slayttan, olduğu gibi):

> We need to design a database application for a supermarket where there are products which can be either food or
> electronics. Products have id, name, and price. Product id uniquely identifies a product. Food products have weight
> while electronics products have current type which can be AC or DC. Customer information also needs to be stored
> where customers have name, age, and they are also assigned a unique id. Customers purchase products at a certain
> date. A customer may purchase multiple products and a product can be purchased by multiple customers. A customer
> may purchase the same product at different dates.

- Yöntem: ER diagram'ı **her seferinde bir cümle (ya da ifade)** alarak kurmak. İsimler (noun) → entity/attribute
  adayı, fiiller (verb) → relationship adayı.

#### Adım adım

1. "...there are **products**" → `Product` entity set.
2. "...which can be either **food or electronics**" → ilk akla gelen: `Product`'a bir `type` attribute'u eklemek.
3. "Products have **id, name, and price**" → `pid`, `name`, `price` attribute'ları.
4. "Product id uniquely identifies a product" → `pid`'in altı çizilir (**key**).
5. "Food products have **weight** while electronics products have **current type** (AC or DC)" → Sorun: `weight`'i
   nereye koyacağız? `Product`'a koyarsak electronics için anlamsız (NULL) kalır; `ctype` da food için anlamsız.
    - Çözüm: `type` attribute'unu kaldır, **ISA hierarchy** kur: `Food ISA Product`, `Electronics ISA Product`.
    - `Food(weight)`, `Electronics(ctype)` — subclass'a özel descriptive attribute; ISA kullanmanın birinci sebebi.
6. "Customer ... name, age, ... unique id" → `Customer(cid, name, age)`, `cid` key.
7. "Customers **purchase** products at a certain **date**" → `Purchase` relationship'i, descriptive attribute `date`.
8. "Purchase ne tür bir relationship?" → "A customer may purchase multiple products and a product can be purchased by
   multiple customers" → **many-to-many**.
9. "Participation constraint var mı?" → Metin "her müşteri en az bir ürün almış olmalı" ya da "her ürün en az bir
   kez satılmış olmalı" demiyor → **yok** (yeni kayıt olan müşteri henüz alışveriş yapmamış olabilir).
10. Purchase'ı instance düzeyinde inceleyelim:
    - `(C1, P1)` 11 Oct 2023, `(C2, P2)` 11 Oct 2023, `(C4, P5)` 12 Oct 2023.
    - "A customer may purchase the same product at different dates" → `(C1, P1)` 12 Nov 2023 de eklenmeli.
    - Ama relationship instance `(cid, pid)` ile belirlenir; `(C1, P1)` ikinci kez giremez! (`Works_In2` ile aynı
      problem.)
11. Çözüm: **Purchase'ı ternary relationship yap**. `Date(year, month, day, time)` entity set'i ekle; instance artık
    `(cid, pid, date)` ile belirlenir.

#### Final ER diagram

```mermaid
erDiagram
    PRODUCT {
        int pid PK
        string name
        numeric price
    }
    FOOD {
        int pid PK "ISA Product"
        numeric weight
    }
    ELECTRONICS {
        int pid PK "ISA Product"
        string ctype "AC or DC"
    }
    CUSTOMER {
        int cid PK
        string name
        int age
    }
    DATE {
        int year PK
        int month PK
        int day PK
        time time PK
    }
    PURCHASE {
        int cid FK
        int pid FK
        timestamp date FK
    }
    PRODUCT ||--o| FOOD : "ISA"
    PRODUCT ||--o| ELECTRONICS : "ISA"
    CUSTOMER ||--o{ PURCHASE : ""
    PRODUCT ||--o{ PURCHASE : ""
    DATE ||--o{ PURCHASE : ""
```

- Bunu şöyle düşün: market fişi. Fişte "kim, ne, ne zaman" var; aynı kişi aynı sütü her hafta alabilir, her hafta
  yeni bir fiş kesilir. Fişin kimliği sadece "kim + ne" olsaydı ikinci haftanın fişini kesemezdin.
- Pratikte `Date`'i ayrı tabloya dönüştürmek gerekmez; ternary relationship'in tabloya çevrilmiş hâlinde
  `purchase_date` key'in parçası olur (Bölüm 6.7'de Purchase tablosu).
- Relational'a çevirme (ISA için kaç tablo? overlap/covering soruları) → Bölüm 6.7.

### Sık yapılan hatalar / sınav tuzakları

- Çok değerli (set-valued) ya da yapılı (city, street) bir bilgiyi attribute yapmak. Attribute'lar atomic ve tek
  değerli.
- Relationship'in aynı entity çifti için birden fazla kez kaydedilebileceğini sanmak: `(e1, d1)` relationship set'te
  bir kez bulunur. Tekrar gerekiyorsa (farklı tarih/dönem) relationship'i ternary yap ya da tarihi key'e kat.
- Ternary relationship'te bir tarafa key constraint koyunca diğer tarafların da kısıtlandığını unutmak (`Covers`
  örneği: policy tek dependent'a düşer).
- "Food veya electronics" görünce `type` attribute'unda takılı kalmak; alt tiplere özel attribute varsa ISA.
- Metinde olmayan participation constraint'i uydurmak. Constraint ancak spesifikasyon "must / every / at least" diyorsa
  konur.

### Endüstride

- "Entity mi attribute mu" sorusu bugün "ayrı tablo mu, JSON kolonu mu, array kolonu mu" sorusu olarak çıkar.
  PostgreSQL `text[]` ya da `jsonb` ile set-valued attribute'u saklayabilirsin, ama "şehre göre çalışanlar"
  sorgusu, FK ve constraint için yine ayrı tablo daha sağlıklıdır.
- Sipariş sistemlerinde `Purchase`'ın karşılığı `orders` + `order_items`: her siparişe surrogate `order_id` verilir,
  böylece aynı müşteri aynı ürünü istediği kadar alabilir. Ternary relationship'teki "tarihi key'e kat" fikrinin
  pratik hâli bu.
- Product ISA hierarchy'si e-ticarette çok yaygın; bazı ekipler alt tipe özel attribute'ları `jsonb` "attributes"
  kolonunda tutar (esneklik), bazıları ayrı tablo kullanır (constraint gücü).

### Quiz soruları ve çözümleri

#### Quiz 1 — ER Model

Kâğıttaki öğrenci cevapları fotoğrafta kapatılmış; aşağıdaki çözümler slaytlara göre yazıldı.

- **Q1.** Quizler için make-up var mı? → İdari soru, ders içeriği değil.
- **Q2.** Aynı özellikleri paylaşan entity kümesine ne denir? → **Entity Set**.
- **Q3.** Entity set'ler ... olabilir → **overlap** (aynı kişi hem `Employees` hem `Students`'ta olabilir).
- **Q4.** ... iki ya da daha fazla entity'yi ilişkilendirir → **Relationship** (relationship set ise aynı türden
  relationship'lerin kümesi).
- **Q5.** Aşağıdaki `Works_In` bir ...-to-... relationship → **many-to-many** (ok ya da kalın çizgi yok).
- **Q6.** Diagram'daki küçük hata ne? → Fotoğraf çözünürlüğünde tam seçilemiyor; diagram'da relationship ve entity'ler
  doğru bağlı, `since` doğru yerde (relationship'te). En olası hata: key attribute'ların (`ssn`, `did`)
  **altının çizilmemiş** olması. Düzeltme: `ssn` ve `did`'in altını çiz.
- **Q7.** Şablon: "An Employee may work in **many** Departments and a Department may have **many** Employees working
  in that department. For example if (e1, d1) represents the relationship and means that e1 works in d1, then we may
  have (e1, d2) and (e1, d3) as well as (e2, d1) and (e3, d1)."
- **Q8.** `Manages` (Departments'tan ok var) → **one-to-many** (bir employee birçok department yönetebilir, her
  department'ın en fazla bir manager'ı var).
    - (e1, d1) varsa (e1, d2) mümkün mü? → **Evet** (e1 iki department yönetebilir).
    - (e1, d1) varsa (e2, d1) mümkün mü? → **Hayır** (d1'in ikinci manager'ı olamaz; key constraint).
- **Q9.** One-to-one yapmak: `Employees`'ten `Manages`'e de **ok** çiz. Artık (e1, d1) varken (e1, d2) **mümkün
  değil**.
- **Q10.** Departments tarafında participation constraint: `Departments` ile `Manages` arasındaki çizgi **kalın ok**
  olur (key + total). İngilizce cümle: "Every department must have a manager" — key constraint de olduğu için
  "every department has exactly one manager".
- **Q11.** `Works_In`'de iki tarafta da participation: iki çizgi de **kalın** (ok yok). Cümle: "Every employee must
  work in at least one department, and every department must have at least one employee working in it."
- **Q12.** Weak entity diagram'ını düzelt:
    - `Dependents` → **kalın çizgili dikdörtgen**.
    - `Policy` → **kalın çizgili baklava**.
    - `pname` → **kesikli alt çizgi** (partial key).
    - `Dependents` ile `Policy` arası → **kalın ok** (key constraint + total participation).
- **Q13.** Eklenen constraint'ler: `Dependents` tarafında **key constraint** (her dependent tek bir employee'ye bağlı)
  ve **total participation** (her dependent'ın bir owner'ı olmalı).
- **Q14.** `pname`, `Dependents` için key mi? → **Hayır**. `pname` bir **partial key**'dir; owner entity set'in
  (`Employees`) **primary key**'i (`ssn`) ile birleşince bir dependent'ı tekil olarak belirler. Yani
  `(ssn, pname)` weak entity set'in key'idir.
- **Q15.** Movies–actors–directors–studios ER diagram → Bölüm 4.4 Örnek 2.
- **Q16.** `Works_In2(from, to)` ile e1'in d1'de farklı dönemlerde çalışması mümkün mü? → **Hayır**; relationship
  instance `(ssn, did)` ile belirlenir, tek bir `(from, to)` kaydedilebilir.
- **Q17.** Düzeltme: `Duration(from, to)` entity set'i ekleyip ternary `Works_In3` kur (Bölüm 4.2).
- **Q18.** `Covers` ternary'sini "her policy tek bir employee'ye ait, ama birden çok dependent'ı kapsayabilir"
  kısıtına göre yeniden çiz → `Purchaser` (Employees–Policies, Policies tarafında kalın ok) + `Beneficiary`
  (Policies–Dependents, Dependents weak entity, kalın ok) — Bölüm 4.3 "better design".

### Kaynaklar

- Ramakrishnan & Gehrke, *Database Management Systems*, 3rd ed. — Section 2.5 (Conceptual Design With the ER Model:
  entity vs. attribute, entity vs. relationship, binary vs. ternary, aggregation vs. ternary).
  [Kitap sayfası](https://pages.cs.wisc.edu/~dbbook/)
- Silberschatz, Korth, Sudarshan, *Database System Concepts*, 7th ed. — Section 6.6–6.7 (Entity-Relationship Design
  Issues). [db-book.com](https://db-book.com/)
- P. P. Chen (1976). "The Entity-Relationship Model — Toward a Unified View of Data." *ACM TODS* 1(1): 9–36.
  [doi:10.1145/320434.320440](https://doi.org/10.1145/320434.320440)
- Mermaid ER diagram sözdizimi: [Entity Relationship Diagrams](https://mermaid.js.org/syntax/entityRelationshipDiagram.html)
