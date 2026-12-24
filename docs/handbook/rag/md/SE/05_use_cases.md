---
course: SE
course_title: "Software Engineering (CS 308)"
title: "5 — Use Cases (Requirements Elicitation)"
language: tr
source: SE/05_use_cases.md
covers:
  - "Use case ve actor nedir; use case'leri nasıl çıkarırız"
  - "UML use case diagram"
  - "Use case açıklama formatı (A–H alanları) ve \"Check out an item\" örneği"
  - "Use case'ler arası ilişkiler: generalization, include, extend"
  - "Open File örnekleri (browse, typing, dosya yok extension'ı)"
sections:
  - {line: 34, title: "5.1 Use Case Nedir?"}
  - {line: 45, title: "5.2 Use Case Nasıl Oluşturulur?"}
  - {line: 54, title: "5.3 UML Use Case Diyagramı"}
  - {line: 100, title: "5.4 Use Case Açıklama Formatı"}
  - {line: 139, title: "5.5 Use Case'ler Arası İlişkiler"}
  - {line: 206, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 217, title: "Endüstride"}
  - {line: 226, title: "Kaynaklar"}
---

## 5 — Use Cases (Requirements Elicitation)

**Bu bölümde:**

- Use case ve actor nedir; use case'leri nasıl çıkarırız
- UML use case diagram
- Use case açıklama formatı (A–H alanları) ve "Check out an item" örneği
- Use case'ler arası ilişkiler: generalization, include, extend
- Open File örnekleri (browse, typing, dosya yok extension'ı)

### 5.1 Use Case Nedir?

- **Use case**: kullanıcının bir hedefe ulaşmak için sistemle yaptığı tipik bir etkileşim (*a typical sequence
  of actions that a user performs in order to complete a given task*).
- Sistemi **kullanıcının bakış açısından** modellemeye yardım eder.
- Requirements analysis sırasında kullanıcıların sistemle nasıl etkileşeceğini yakalamak için önemlidir.
- **Amaç**: bir sistemin kullanıcılarıyla (**actors**) nasıl etkileşime girdiğini tanımlar.
- Her görev = bir use case (örn. kitap arama, kitap ödünç alma).
- **Actor**: sistemi kullanan bir kullanıcı **rolü** ya da başka bir **sistem** (örn. Borrower, Librarian,
  Accounting System). Actor bir kişi değil, roldür: aynı kişi hem Borrower hem Librarian olabilir.

### 5.2 Use Case Nasıl Oluşturulur?

1. **Actor'lar belirlenir**: sistemi kimler (hangi roller/sistemler) kullanıyor?
   - Kütüphane sistemi için: Borrower, Checkout Clerk, Librarian, Accounting System.
2. **Use case'ler belirlenir**: her actor ne tür işler yapacak?
   - Borrower → kitap ara, kitap rezerve et.
   - Checkout Clerk → kitap ödünç ver (check out), süre yenile (renew).
   - Librarian → koleksiyona kitap ekle, kayıt güncelle.

### 5.3 UML Use Case Diyagramı

- Actor'lar (çöp adam) ile sistem sınırı (dikdörtgen) içindeki use case'ler (elips) arasındaki etkileşimi
  gösterir.
- Örnek (ders kayıt sistemi):
  - Student → "Register in Course"
  - Professor → "Enter Grade"
  - Registrar → "Add Course"

PlantUML ile use case diyagramı (include ve extends ilişkileri dahil):

```text
@startuml
left to right direction
skinparam packageStyle rectangle
actor customer
actor clerk
rectangle checkout {
  customer -- (checkout)
  (checkout) .> (payment) : include
  (help) .> (checkout) : extends
  (checkout) -- clerk
}
@enduml
```

> Kaynak: [Use Case Diagram — Complete example](https://plantuml.com/use-case-diagram) — PlantUML documentation.

Dersteki kayıt örneğinin PlantUML karşılığı:

```text
@startuml
left to right direction
actor Student
actor Professor
actor Registrar
rectangle "Course Registration System" {
  Student -- (Register in Course)
  Professor -- (Enter Grade)
  Registrar -- (Add Course)
}
@enduml
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (PlantUML sözdizimiyle).

### 5.4 Use Case Açıklama Formatı

| Alan | Açıklama |
|---|---|
| **A. Name** | Use case'in kısa adı (fiil ile başlar: "Check out an item") |
| **B. Actors** | Katılan actor'lar |
| **C. Goals** | Actor'ın amacı |
| **D. Preconditions** | Başlamadan önce sistemin durumu |
| **E. Summary** | Kısa açıklama |
| **F. Related use cases** | Bağlantılı diğer use case'ler (generalization, include, extend) |
| **G. Steps** | Adımlar: iki sütun — *Actor actions* ve *System responses* |
| **H. Postconditions** | Use case tamamlandığında sistemin durumu |

- **A (Name) ve G (Steps) en önemli alanlardır**; diğerleri opsiyoneldir.

**Örnek — Check out an item (kitap ödünç verme)**

- **Use case**: Check out an item for a borrower
- **Actors**: Checkout Clerk (doğrudan), Borrower (dolaylı)
- **Goals**: kitabı ödünç vermek ve kaydı sisteme girmek
- **Preconditions**: kütüphane kartı geçerli, kullanıcının ödenmemiş cezası yok, kitabın geçerli bir barkodu var
- **Steps**:

| Actor actions | System responses |
|---|---|
| 1. Kullanıcının kartını ve kitabın barkodunu tarar | 2. Kullanıcının ödünç alma izni olup olmadığını kontrol eder, onay verir |
| 3. Ödünç vermeyi onaylar | 4. Kaydı girer, ödünç verildiğini (ve iade tarihini) gösterir |

- **Postcondition**: kitabın bu kullanıcıya ödünç verildiği sistemde kayıtlıdır.

**Önemli kurallar**

- Use case **kullanıcı–sistem etkileşimine** odaklanır; sistemin içindeki hesaplamaları (algoritmayı) anlatmaz.
- **UI'dan bağımsız** yazılmalıdır ("Kaydet butonuna tıklar" yerine "kaydı onaylar"). (İstisna: aşağıdaki Open
  File örnekleri bilerek GUI seviyesinde yazılmıştır.)
- Gerçek dünyadaki kullanıcı davranışları ("kahvesini alır, kasaya gider") değil, sadece **sistemle olan
  etkileşim** yazılır.
- Bir use case'i **tek bir kullanıcı hedefi** etrafında tut; çok büyükse böl, çok küçükse (tek tık) birleştir.

### 5.5 Use Case'ler Arası İlişkiler

#### Generalization (Genelleme)

- Superclass gibi: **ortak bir use case**, birden fazla benzer alt use case tarafından özelleştirilir.
- Örnek: **Open File** (genel) ← **Open File by Typing Name**, **Open File by Browsing** (özel).
- UML'de alt use case'ten genel use case'e içi boş üçgen uçlu okla gösterilir.

#### Include (Dahil etme)

- **Ortak alt adımlar** birden fazla use case tarafından dahil edilir (**«include»**).
- Detay tekrarını önler; alt görevleri modüler olarak tanımlar.
- Ok, include **eden** use case'ten include **edilene** doğrudur.

**Use Case: Browse for File** (inclusion) — başka use case'lere eklenen tekrar kullanılabilir parça:

| Actor actions | System responses |
|---|---|
| 1. Dosya listede görünmüyorsa bir dizin seçer | 2. Dizinin içeriğini gösterir |
| 3. Dosya görünür olana kadar 1–2 tekrarlanır | |
| 4. Dosyayı seçer | |

- "Open file" gibi daha büyük akışların içinde kullanılan, yeniden kullanılabilir bir alt dizi.

**Use Case: Open File by Browsing** — Browse for File'ı include eden use case:

- **Related use cases**: specialization of *Open File*; includes *Browse for File*.
- **Steps**:

| Actor actions | System responses |
|---|---|
| 1. 'Open…' komutunu seçer | 2. File open dialog'u gösterir |
| 3. Dosyaya göz atar (**Browse for File** use case'i) | |
| 4. Seçimi onaylar | 5. Dialog kaybolur (dosya açılır) |

- GUI üzerinden dosya açmanın tipik etkileşimi.

#### Extend (Genişletme)

- **Opsiyonel veya istisnai** davranışı ana akışa eklemek için kullanılır (**«extend»**).
- Ok, extend **eden** (istisna) use case'ten ana use case'e doğrudur.
- **Extension point**: ana akışta istisnanın devreye girdiği adım.

**Use Case: Attempt to Open a File That Does Not Exist** (extension)

- **Extension of**: Open File by Typing Name
- **Extension point**: Step 4 ("Choose 'Open'")

| Actor actions | System responses |
|---|---|
| 1. 'Open…' komutunu seçer | 2. File open dialog'u gösterir |
| 3a. Dosya adı alanına tıklar | |
| 3b. Dosya adını yazar | |
| 3c. 'Open'a tıklar | 4. "Dosya mevcut değil" uyarısı verir |
| 5. Adı düzeltir | |
| 6. 'Open'a tıklar | 7. Dialog kaybolur |

- Extension'lar istisnaları veya opsiyonel akışları ana akışı kirletmeden, net biçimde modellemeni sağlar.

**Anahtar terimler**

| İlişki | Ne zaman | Örnek | Ok yönü |
|---|---|---|---|
| **Generalization** | Bir use case'in özel türleri var | Open File ← Open File by Typing / by Browsing | Özel → genel |
| **Include** | Ortak bir alt dizi birden çok use case'te **her zaman** çalışır | Browse for File | Ana → dahil edilen |
| **Extend** | Opsiyonel/istisnai davranış, sadece **koşul oluşursa** | "File doesn't exist" | İstisna → ana |

### Sık yapılan hatalar / sınav tuzakları

- **Include vs extend**: include her seferinde çalışan ortak parça; extend sadece özel koşulda devreye giren
  istisna/opsiyon. Ok yönleri de terstir (include: ana → parça; extend: istisna → ana).
- **Actor bir rol veya dış sistemdir**, kişi değil. "Ahmet" actor olmaz; "Checkout Clerk" olur. Accounting
  System gibi dış sistemler de actor'dır.
- Use case'e sistem içi algoritma, veritabanı sorgusu, UI detayı yazmak hata (ders örneklerindeki GUI'li Open
  File istisnası hariç).
- A (Name) ve G (Steps) zorunlu kabul edilir; steps iki sütunlu (actor actions / system responses) yazılır.
- Use case diyagramı akış/sıra göstermez; sırayı göstermek için activity veya sequence diagram kullanılır.

### Endüstride

- Agile ekiplerde use case'in yerini çoğu zaman **user story + acceptance criteria** alır; ama karmaşık iş
  akışlarında (bankacılık, sigorta) "fully dressed" use case'ler hâlâ yazılır.
- Use case adımları test senaryolarına (manuel test case, Gherkin feature dosyası) doğrudan dönüşür:
  main success scenario = happy path testi, her extension = negatif test.
- Diyagramlar için PlantUML, draw.io, Enterprise Architect, Lucidchart yaygın; PlantUML metin olduğu için Git'te
  versiyonlanabilir.

### Kaynaklar

- Lethbridge, T. C. & Laganière, R. (2005). *Object-Oriented Software Engineering*, 2nd ed., Chapter 4,
  Section 4.6 (Use cases: describing how the user will use the system). Open File ve Check out an item
  örnekleri bu kitaptan.
- Jacobson, I. et al. (1992). *Object-Oriented Software Engineering: A Use Case Driven Approach*.
  Addison-Wesley. (Use case kavramının kaynağı.)
- Cockburn, A. (2000). *Writing Effective Use Cases*. Addison-Wesley.
- [PlantUML — Use Case Diagram](https://plantuml.com/use-case-diagram)
