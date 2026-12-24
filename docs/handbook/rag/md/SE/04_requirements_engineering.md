---
course: SE
course_title: "Software Engineering (CS 308)"
title: "4 — Requirements Engineering"
language: tr
source: SE/04_requirements_engineering.md
covers:
  - "Problemi ve scope'u tanımlamak; requirement nedir, neden \"negotiated agreement\"tır"
  - "User vs system, functional vs non-functional vs domain requirements; goal vs verifiable requirement"
  - "Requirement yazma: doğal dilin sorunları, structured / form-based / tabular / grafik spesifikasyon,"
  - "RE süreci: feasibility, elicitation (interview, ethnography, scenarios), analysis, validation, management"
  - "Requirements change, traceability ve change management"
sections:
  - {line: 47, title: "4.1 Defining the Problem"}
  - {line: 63, title: "4.2 Defining the Scope"}
  - {line: 89, title: "4.3 Software Requirements — Hedefler ve Konular"}
  - {line: 111, title: "4.4 What is a Requirement?"}
  - {line: 140, title: "4.5 Types of Requirement: User vs System"}
  - {line: 163, title: "4.6 Functional, Non-Functional ve Domain Requirements"}
  - {line: 291, title: "4.7 Writing User Requirements"}
  - {line: 322, title: "4.8 System Requirements"}
  - {line: 453, title: "4.9 Interface Specification"}
  - {line: 465, title: "4.10 Requirements Document (SRS)"}
  - {line: 495, title: "4.11 Requirements Engineering Process"}
  - {line: 560, title: "4.12 Requirements Elicitation (Discovery) Teknikleri"}
  - {line: 635, title: "4.13 Requirements Validation"}
  - {line: 673, title: "4.14 Requirements Management"}
  - {line: 740, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 754, title: "Endüstride"}
  - {line: 766, title: "Kaynaklar"}
---

## 4 — Requirements Engineering

**Bu bölümde:**

- Problemi ve scope'u tanımlamak; requirement nedir, neden "negotiated agreement"tır
- User vs system, functional vs non-functional vs domain requirements; goal vs verifiable requirement
- Requirement yazma: doğal dilin sorunları, structured / form-based / tabular / grafik spesifikasyon,
  interface specification, requirements document (SRS)
- RE süreci: feasibility, elicitation (interview, ethnography, scenarios), analysis, validation, management
- Requirements change, traceability ve change management

Bu bölüm büyük ölçüde Sommerville'in requirements bölümlerine (LIBSYS ve insulin pump örnekleri oradan) ve
Lethbridge & Laganière'in 4. bölümüne dayanıyor.

### 4.1 Defining the Problem

Bir **problem** şunlardan biridir:

- Kullanıcıların veya müşterilerin yaşadığı bir **zorluk** (*difficulty*),
- Ya da performansı, verimliliği veya satışları artırmak için bir **fırsat** (*opportunity*).

Yazılım çoğu zaman böyle bir probleme çözüm olarak geliştirilir.

- İyi bir **problem statement** kısa, kesin ve odaklıdır.
- Örnek: *"The system will allow students to register for courses, and change their registrations, as simply and
  rapidly as possible."*
- Türkçe not: buradaki "problem" sadece bir sıkıntı değil, bazen bir gelişim fırsatıdır. "Satışları artırmak
  istiyoruz" da bir problem tanımıdır. Problem statement fazla ayrıntıya girmez; **çözümü değil ihtiyacı**
  tarif eder.

### 4.2 Defining the Scope

**Scope**, çözeceğin problemin sınırlarını çizmektir:

- Çok geniş → odaksız (*unfocused*).
- Çok dar → işe yaramaz (*not useful*).

Scope belirleme adımları:

1. Sistemin neler yapabileceğini brainstorm et.
2. Ana problem için merkezi olmayan özellikleri çıkar.
3. Yüksek seviyeli hedeflere odaklanacak şekilde ayarla.

Örnek — üniversite kayıt sistemi:

| Feature | Scope kararı |
|---|---|
| Course registration | In scope |
| Browsing courses | In scope |
| Exam scheduling | Out of scope |
| Room allocation | Out of scope |
| Fee payment | Out of scope |

Türkçe not: kapsamı daraltmak işin özünü kaçırmak değil, kontrol altına almak demektir. "Her şeyi yapalım"
demek projeyi batırır; "sadece kayıt işlemi yapacak sistem" gibi net hedefler başarıya götürür.

### 4.3 Software Requirements — Hedefler ve Konular

Bu kısmın anahtar fikirleri:

- User ve system requirement nedir,
- Functional ve non-functional requirement farkı,
- Bu gereksinimlerin düzgün bir **requirements document** içinde nasıl organize edileceği.

Çalışılan konular:

| Konu | Ne |
|---|---|
| **Functional requirements** | Sistem ne yapmalı |
| **Non-functional requirements** | Sistem nasıl davranmalı |
| **User requirements** | Kullanıcı ne bekliyor |
| **System requirements** | Detaylı teknik beklentiler |
| **Interface specification** | Sistemler/bileşenler nasıl etkileşir |
| **Requirements document** | Gereksinimlerin tam, resmî yazımı |

Türkçe not: "Requirement" sadece ne yapılacağını değil, performans ve güvenlik gibi sistemin davranış
biçimini de içerir. Bu başlıklar yazılım dokümanlarında ve sınavlarda birebir karşına çıkar.

### 4.4 What is a Requirement?

Bir **requirement**:

- Sistemin sağlaması gereken bir **servisin** tanımı,
- Ya da sistemin nasıl çalışacağına dair bir **kısıt** (*constraint*; örn. zaman limitleri, uyum kuralları).

- Orijinal problemin çözümüne doğrudan katkı sağlamalıdır.
- Tüm requirement'lar birlikte stakeholder'lar arasında bir **negotiated agreement** oluşturur.
  - "Negotiated" = tartışma, ödünleşim (trade-off) ve onaylardan sonra yazılmış.
  - Bu, **requirements specification document** (çoğu zaman **SRS** — Software Requirements Specification) olur.
- Türkçe not: "requirement" demek "istemek" değildir; mutabakata varılmış net beklentidir. Bu belge yazılımın
  "ne yapacağı"nın anayasasıdır.

**Requirements may serve a dual function** — bir requirement:

- İhaleye (contract bidding) çıkarken esneklik bırakmak için **açık ve genel**,
- Ya da birebir implementasyonu yönlendirmek için **spesifik ve detaylı** olabilir.
- İkisi de geçerli requirement'tır; sadece farklı aşamalarda kullanılır.
- Türkçe not: ihaleden önce "öğrenci işleri otomasyonu yapılacak" yeterli; iş alındıktan sonra "ders ekle →
  bölüm kontrolü yap → kapasite doluysa uyarı ver" gibi detay gerekir.

**Requirements abstraction (Davis, 1993)**

- Erken aşamada requirement'ları **soyut** yaz → farklı firmalar (vendor) farklı çözümler önerebilsin.
- Firma seçildikten sonra geliştirme ve doğrulama için **detaylı** requirement yaz.
- Türkçe not: önce ihtiyacını anlatırsın ("derse kayıt sistemi lazım"), sonra ayrıntıya inersin ("kayıt
  olunduğunda SMS gidecek"). Aynı requirement iki farklı seviyede yazılır.

### 4.5 Types of Requirement: User vs System

| | User requirements | System requirements |
|---|---|---|
| Biçim | Sade doğal dil, belki diyagramlar | Detaylı teknik doküman |
| Odak | Kullanıcı sistemden **ne** bekliyor | Tam olarak ne implement edilecek: davranış, fonksiyonlar, kısıtlar |
| Hedef kitle | Müşteriler, iş tarafı (business stakeholders) | Developer, architect, tester |
| Sözleşme | Genelde değil | Formal sözleşmenin parçası olabilir |
| Yazan | Business analyst + requirements engineer | Software analyst + architect |

Örnek — online bankacılık:

- **User requirement**: *"The system must allow users to securely log in and manage their bank accounts..."*
  → doğal dil, yüksek seviyeli hedefler.
- **System requirements**:
  1. *"The system shall require username and password..."*
  2. *"OTP via SMS or email for MFA..."*
  3. *"Support IBAN validation for fund transfers..."*
  → yapılandırılmış, test edilebilir, implementasyona hazır.

Türkçe not: "user requirement" istek düzeyinde, "system requirement" uygulama düzeyindedir. "Shall" ile
yazılmış ifadeler test edilebilir gereksinimdir; uygulama aşamasında system requirement'lar esas alınır.

### 4.6 Functional, Non-Functional ve Domain Requirements

- **Functional requirements** → sistem **ne yapar**: girdilere tepkiler, sağlanan servisler, belirli koşullar
  altındaki davranış.
- **Non-functional requirements** → sistem **nasıl davranır**: performans, zamanlama, kullanılabilirlik,
  standartlar, kısıtlar.
- **Domain requirements** → uygulamanın ait olduğu iş alanından gelir: yasal, regülasyon, sektöre özgü kurallar.
- Türkçe not: functional = işlev, non-functional = kalite, domain = alana özel kısıt. Üçü bir araya gelmeden
  eksiksiz sistem olmaz.

#### Functional requirements — neleri kapsar

- Girdiler, çıktılar, iç veri saklama
- Hesaplamalar ve mantık
- Zamanlama ve senkronizasyon kuralları
- User seviyesinde (soyut) veya system seviyesinde (detaylı) yazılabilir

**LIBSYS örneği — dijital kütüphane sistemi**

- Ne yapar: birden çok veritabanında arama yapar, indirme ve yazdırmaya izin verir, akademik dokümanlara erişim
  sağlar.
- Örnek functional requirement'lar:
  1. The user shall be able to search either all of the initial set of databases or select a subset from it.
  2. The system shall provide appropriate viewers for the user to read documents in the document store.
  3. Every order shall be allocated a unique identifier, which the user shall be able to copy to the account's
     permanent storage area.
- Türkçe not: "shall" ifadeleri kullanıcı eylemlerini net tanımlar; her biri test edilebilir bir işlevdir.

**Requirements imprecision**

- Requirement belirsizse (*ambiguous*) sorun çıkar.
- Örnek: "appropriate viewer" → kullanıcı PDF, resim, DOC görüntüleyici bekler; developer sadece bir text viewer
  yapabilir (yine de "appropriate" dediğine inanır).
- Türkçe not: belirsizlik projeyi raydan çıkarır. Requirement açık, ölçülebilir ve yoruma kapalı olmalı.

**Completeness and consistency**

- **Complete**: gerekli tüm özellikler tanımlanmış.
- **Consistent**: çelişki, iç çatışma yok.
- Gerçek: erken aşamada ikisini birden tam sağlamak neredeyse imkânsız → bu yüzden review, iterasyon ve
  validation kritik.
- Türkçe not: hiçbir requirement dokümanı %100 eksiksiz ve çelişkisiz değildir; hedef bu hataları minimumda
  tutmak.

#### Non-functional requirements

- Sistemin **emergent properties**'ini tanımlar: tek bir özelliğe bağlı değil, sistemin bütün davranışına dair.
- **Çoğu zaman functional requirement'lardan daha kritiktir.** Örn: real-time bir kontrol sistemi zamanlama
  kısıtlarını karşılamıyorsa kullanılamaz.
- Türkçe not: sistemin işlevi var ama yavaşsa, o sistem çalışıyor sayılmaz.

Sınıflandırma:

| Sınıf | Ne tanımlar | Örnek (LIBSYS) |
|---|---|---|
| **Product requirements** | Son ürün nasıl davranmalı (performans, bellek…) | "The user interface for LIBSYS shall be implemented as simple HTML without frames or Java applets." |
| **Organisational requirements** | Müşterinin/geliştiricinin organizasyonundan gelen kurallar (şirket politikaları) | "The system development process and deliverable documents shall conform to the process and deliverables defined in XYZCo-SP-STAN-95." |
| **External requirements** | Yasa, etik veya dış sistemlerden gelenler | "The system shall not disclose any personal information about customers apart from their name and reference number to the operators of the system." |

Non-functional requirement türleri:

| Tür | Örnek / ilgi alanı |
|---|---|
| Performance | Hız, latency, saniyedeki transaction |
| Reliability | Uptime, mean time to failure |
| Security / Privacy | Erişim kontrolü, veri koruma |
| Portability | Farklı platformlarda çalışabiliyor mu? |
| Usability | Öğrenme ve kullanım kolaylığı |
| Legal / Ethical | GDPR/KVKK uyumu, telif kuralları |
| Implementation | "Java ile yazılmalı", belirli framework zorunlu |

Türkçe not: bu tip gereksinimler genelde testle ölçülür: performans = kaç işlem/saniye, kullanılabilirlik =
öğrenme süresi gibi metriklerle.

**Goals vs verifiable non-functional requirements**

- **Goal**: geniş niyet, ölçmesi zor. Örn: *"The system should be easy to use."*
- **Verifiable requirement**: ölçülebilir, test edilebilir. Örn: *"Experienced users shall be able to use all
  the system functions after a total of two hours training. After this training, the average number of errors
  made by experienced users shall not exceed two per day."*
- Türkçe not: "kolay kullanılmalı" demek yetmez. Kaç saat eğitim? Kaç hata? Net ölçülmeli.

**Measurable properties**

| Property | Örnek metrik |
|---|---|
| Speed | Transactions/sec, response time, ekran yenileme süresi |
| Size | Bellek kullanımı (MB), dosya sayısı |
| Ease of use | Eğitim süresi, yardım ekranı sayısı |
| Reliability | Mean time to failure, unavailability %, failure rate |
| Robustness | Çöküşten sonra toparlanma süresi, çöküşe yol açan olayların yüzdesi |
| Portability | Sisteme (platforma) özgü kodun yüzdesi, hedef sistem sayısı |

Örnek: availability'yi formülle bağlamak istersen

$$
\text{Availability} = \frac{\text{MTTF}}{\text{MTTF} + \text{MTTR}}
$$

- $\text{MTTF}$: mean time to failure (ortalama arızasız çalışma süresi), $\text{MTTR}$: mean time to repair
  (ortalama onarım süresi). "Unavailability %" = $1 - \text{Availability}$.

**Requirements interaction** — non-functional requirement'lar sık sık çatışır:

- Uzay aracı örneği: ağırlığı azaltmak için **az sayıda çip** kullanılmalı; ama güç tüketimini azaltmak için
  **düşük güçlü çip** gerekir ve bunlardan daha çok lazım → sistem ağırlaşır.
- Öncelik vermen gerekir: hangi kısıt daha önemli?
- Türkçe not: performansı artırmak isterken güvenliği düşürebilirsin; tüm requirement'lar aynı anda
  sağlanamayabilir.

#### Domain requirements

- Uygulama alanının kendisinden gelir (kütüphane, tıp, finans…).
- Şunlar olabilir: yeni functional requirement'lar, mevcut özelliklere kısıtlar, zorunlu hesaplamalar.
- Örnek (LIBSYS):
  - *"There shall be a standard user interface to all databases which shall be based on the Z39.50 standard."*
    (Z39.50 = kütüphane veritabanlarında arama/erişim için kullanılan standart protokol.)
  - *"Because of copyright restrictions, some documents must be deleted immediately on arrival. Depending on the
    user's requirements, these documents will either be printed locally on the system server for manually
    forwarding to the user or routed to a network printer."*
- Türkçe not: her alan kendi özel kurallarını getirir; karşılanmazsa sistem işe yaramaz.

**Domain requirement problemleri**

- **Understandability**: alanın dili yazılımcıya yabancı olabilir (kütüphanecilik jargonu gibi).
- **Implicitness**: alan uzmanları bazı şeyleri "herkes zaten biliyor" diye söylemez.
- Türkçe not: yazılıma dökülmeyen bilgi, yazılamaz.

### 4.7 Writing User Requirements

- Hem functional hem non-functional beklentileri anlatmalı.
- Teknik olmayan kullanıcıların anlayabileceği dilde olmalı.
- Biçimler: doğal dil, tablolar, diyagramlar.

**Problems with natural language (NL)**

| Sorun | Açıklama |
|---|---|
| **Lack of clarity** | Metni okunmaz hale getirmeden kesin olmak zor |
| **Requirements confusion** | Functional ve non-functional karışıyor |
| **Requirements amalgamation** | Birden çok ayrı requirement tek cümleye sıkıştırılmış |

**Guidelines for writing requirements**

- Tüm requirement'lar için **standart bir format** kullan.
- Terimlerde tutarlı ol: zorunlu için **"shall"**, istenen/opsiyonel için **"should"**.
- Önemli kısımları vurgula (kalın/italik).
- Kullanıcıya dönük dokümanlarda teknik jargondan kaçın.
- Türkçe not: "shall" = kesin yapılmalı, "should" = olsa iyi olur; bu ayrım test edilebilirlik için önemli.

**Örnek — structured requirement** (editör için grid özelliği):

- **Requirement**: *"The editor shall provide a grid facility where a matrix of horizontal and vertical lines
  provides a background to the editor window…"*
- **Rationale**: kullanıcının elemanları düzgün hizalamasına yardım eder.
- **Specification**: spesifikasyon kodu ve yazar/kaynak verilir (örn. ECLIPSE/WS/Tools/DE/FS Section 5.6).
- Bu yapı şunları iyileştirir: 1) **clarity** (açıklık), 2) **justification** (neden gerekli), 3) **traceability**
  (nerede tanımlandığı).

### 4.8 System Requirements

- User requirement'lardan daha detaylı.
- İç servisler, kısıtlar, teknik sınırlamalar dahil.
- Çoğu zaman hukuki sözleşmenin parçası.

**Requirements vs design**

- İdealde: requirement = sistem **ne** yapar; design = **nasıl** yapar.
- Pratikte:
  - Requirement'lar çoğu zaman mimari seçimleri ima eder.
  - Dış sistemler veya alan standartları tasarım kararlarını zorlayabilir.
- Türkçe not: "sadece ne yapılacağını" yazmak zordur; "sistem şu yazılımla çalışmalı" demek tasarımı doğrudan
  etkiler.

**Problems with NL in system requirements**

| Sorun | Açıklama |
|---|---|
| Ambiguity | Aynı kelime farklı kişilere farklı şey ifade eder |
| Over-flexibility | Aynı şeyi söylemenin çok fazla yolu var |
| Lack of modularisation | Sadece düz metinle requirement'ları yapılandırmak zor |

**Alternatives to NL specification**

| Notasyon | Açıklama |
|---|---|
| **Structured natural language** | Şablon kullanır; NL esnekliğinin bir kısmını korur ama tutarlılık ekler |
| **Design description languages** | Davranışı kod benzeri notasyonla anlatır (bugün nadir; PDL) |
| **Graphical notations** | Use case, sequence diagram gibi diyagramlar |
| **Mathematical specifications** | Formal mantık, kümeler, otomatlar (kesin ama uzman olmayana zor; örn. Z, B) |

#### Structured language specifications

- Yazar sabit bir formatı izler; tüm requirement'lar tek tip yapıdadır.
- Dil özgürlüğü azalır, ama anlaşılırlık ve tutarlılık artar.
- Türkçe not: şablon belirsizliği azaltır; her requirement aynı formatta olunca yanlış yorum azalır.

**Form-based specification — Insulin Pump Control System** (Sommerville'in klasik örneği)

| Bölüm | Açıklama |
|---|---|
| **Function** | Compute insulin dose: safe sugar level |
| **Description** | Kan şekeri güvenli bölgedeyse (3–7 birim arası) verilecek insülin dozunu hesaplar |
| **Inputs** | Current sugar reading ($r_2$), the previous two readings ($r_0$ ve $r_1$) |
| **Source** | Sensörden gelen güncel okuma; önceki okumalar bellekten |
| **Outputs** | CompDose — verilecek insülin dozu |
| **Destination** | Main control loop |
| **Action** | Şeker seviyesi sabit/düşüyorsa **veya** artıyor ama artış hızı azalıyorsa CompDose = 0. Seviye artıyor ve artış hızı sabit/artıyorsa CompDose, güncel ve önceki seviyenin farkının 4'e bölünüp yuvarlanmasıyla bulunur. Sonuç 0'a yuvarlanırsa CompDose = MinimumDose. |
| **Requires** | Son iki okuma ($r_0$, $r_1$) |
| **Pre-condition** | Rezervuarda en az izin verilen maksimum tek doz kadar insülin var |
| **Post-condition** | $r_0 \leftarrow r_1$, sonra $r_1 \leftarrow r_2$ |
| **Side effects** | None |

- Türkçe not: bu tür form, gereksinimi sadece "ne yapılacak" değil, "nasıl hesaplanacak" detayına kadar
  belirler.

#### Tabular specification

- Doğal dili tamamlar; koşullu davranışlar (if-else mantığı) varken en iyisidir.

| Condition | Action |
|---|---|
| Sugar level falling ($r_2 < r_1$) | CompDose = 0 |
| Sugar level stable ($r_2 = r_1$) | CompDose = 0 |
| Sugar level increasing and rate of increase decreasing ($(r_2 - r_1) < (r_1 - r_0)$) | CompDose = 0 |
| Sugar level increasing and rate of increase stable or increasing ($(r_2 - r_1) \ge (r_1 - r_0)$) | CompDose = round$((r_2 - r_1)/4)$; sonuç 0 ise CompDose = MinimumDose |

Son satırın formülü:

$$
\text{CompDose} =
\begin{cases}
\operatorname{round}\!\left(\dfrac{r_2 - r_1}{4}\right) & \text{eğer bu değer } > 0 \\
\text{MinimumDose} & \text{eğer yuvarlanmış değer } = 0
\end{cases}
$$

- $r_2$: güncel okuma, $r_1$: bir önceki, $r_0$: ondan önceki okuma. $r_2 - r_1$ artış miktarı, $(r_2-r_1)-(r_1-r_0)$
  artış hızının değişimi.

Aynı tabloyu koda dökmek (tablonun her satırı bir `if` dalı):

```python
def comp_dose(r0: float, r1: float, r2: float, minimum_dose: int = 1) -> int:
    if r2 <= r1:                      # falling or stable
        return 0
    if (r2 - r1) < (r1 - r0):         # increasing, rate of increase decreasing
        return 0
    dose = round((r2 - r1) / 4)       # increasing, rate stable or increasing
    return dose if dose > 0 else minimum_dose
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (Sommerville'in tablosunun birebir koda
> çevrilmiş hali).

- Türkçe not: tablo, çok sayıda duruma göre karar alınıyorsa gereksinimi net, kısa ve karşılaştırmalı yazmak
  için kullanılır. Her satır aynı zamanda bir test case'tir.

#### Graphical models

- En iyi kullanım: durum değişikliklerini (state) ve işlem sırasını (sequence) göstermek.
- **Sequence diagram**: bir etkileşimdeki olayların sırasını gösterir; yukarıdan aşağı okunur.
- ATM para çekme akışı:
  1. Insert card
  2. Enter PIN
  3. Select amount
  4. Withdraw cash
  5. Remove card and take receipt

```mermaid
sequenceDiagram
    actor Customer
    participant ATM
    participant Bank
    Customer->>ATM: Insert card
    Customer->>ATM: Enter PIN
    ATM->>Bank: Validate card + PIN
    Bank-->>ATM: OK
    Customer->>ATM: Select amount
    ATM->>Bank: Debit account
    Bank-->>ATM: Approved
    ATM-->>Customer: Return card
    ATM-->>Customer: Dispense cash + receipt
```

> Not: bu diyagram dokümantasyondan değil, açıklama amaçlı yazıldı; sözdizimi
> [Mermaid sequence diagram](https://mermaid.js.org/syntax/sequenceDiagram.html) belgesine göre.

- Türkçe not: sequence diagram adım adım işlem akışını görselleştirir; test ve tasarımda çok kullanılır.

### 4.9 Interface Specification

- Sistemler başka sistemlere bağlanmak zorunda → verinin nasıl paylaşılacağı tanımlanmalı.
- Tanımlanacak üç tür interface:
  1. **Procedural interfaces** → fonksiyonlar/servisler nasıl çağrılır (API).
  2. **Data structures** → hangi tür veri alınıp verilir.
  3. **Data representations** → format, encoding, bit düzeni (örn. JSON, XML).
- Açıklık için çoğu zaman formal yöntemler (matematiksel/mantıksal notasyon) kullanılır. Bugünün karşılığı:
  OpenAPI (REST), Protocol Buffers (gRPC), JSON Schema / Avro (event'ler).
- Türkçe not: sistem dış sistemlere veri gönderiyorsa bu iletişimin her detayı açıkça tarif edilmeli; yoksa
  entegrasyon başarısız olur.

### 4.10 Requirements Document (SRS)

- Sistemin **ne** yapması gerektiğinin (nasıl değil) resmî tanımı.
- İçerir: user requirements (müşteri için, yüksek seviye) + system requirements (developer için, detaylı).
- **Kim kullanır?** Developers, testers, project managers, customers, system architects (ve bakım ekipleri).

Tipik yapı (IEEE 830 / Sommerville):

| Bölüm | İçerik |
|---|---|
| Preface | Dokümanın amacı, hedef okuyucu, versiyon geçmişi |
| Introduction | Sistem genel bakışı, neden gerekli |
| Glossary | Terimler sözlüğü |
| User requirements definition | Yüksek seviye, teknik olmayan dil |
| System architecture | Üst seviye mimari, alt sistemler |
| System requirements specification | Detaylı functional + non-functional |
| System models | UML, diyagramlar |
| System evolution | Beklenen değişiklikler, gelecek güncellemeler |
| Appendices, Index | Ekler, dizin |

Önemli noktalar:

- Odak "what to build".
- User requirement'lar teknik olmayan kişilerce anlaşılabilir olmalı; system requirement'lar kesin ve
  developer-friendly.
- Tüm stakeholder'lar üzerinde uzlaşmalı.
- Türkçe ek not: finalde "belge neden önemli?" gelirse kısa cevap: **communication** (herkes aynı şeyi anlar),
  **agreement** (sözleşme/mutabakat), **planning** (maliyet ve takvim tahmini), **validation** (test ve kabulün
  referansı).

### 4.11 Requirements Engineering Process

- **Tanım**: Requirements Engineering (RE), müşterinin sistemden **neye ihtiyaç duyduğunu** (örn. online ödeme,
  kullanıcı girişi) ve sistemin hangi **kısıtlar** altında çalışacağını (yasal limitler, zaman, bütçe) belirleme
  sürecidir. Bu ihtiyaçlar requirement olarak yazıya dökülür.

Alan ne olursa olsun ortak adımlar:

1. **Feasibility analysis** — yapabilir miyiz, değer mi?
2. **Requirements elicitation** — kullanıcılardan, alan uzmanlarından bilgi toplama.
3. **Requirements analysis** — çatışmaları bulma, belirsiz girdileri netleştirme.
4. **Requirements specification** — net, yapılandırılmış requirement'ları yazma.
5. **Requirements validation** — doğru ve eksiksiz olduklarından emin olma.
6. **Requirements management** — zaman içindeki değişiklikleri izleme.

Üç katman requirement:

| Katman | Örnek |
|---|---|
| Business requirements | Satışları artırmak, mobil kullanıcıları desteklemek |
| User requirements | Müşteriler kayıt olabilmeli |
| System requirements | Veritabanı 1000 istek/saniye desteklemeli |

Teknikler: prototyping, feasibility study, reviews.

#### Feasibility Studies

- **Amaç**: projeye devam edilip edilmeyeceğine karar vermek.
- Kontroller:
  - Organizasyonun hedeflerine katkı sağlıyor mu?
  - Bütçemiz yetiyor mu (mevcut teknoloji ve bütçeyle yapılabilir mi)?
  - Mevcut sistemlerle entegre olur mu?
- Sorulan anahtar sorular:
  - Bu sistemi yapmazsak ne olur?
  - Şu anki sıkıntılar (pain points) neler?
  - Hangi teknik beceri/araçlar gerekiyor?
- Türkçesi: feasibility study, sistemin teknik, finansal ve organizasyonel olarak yapılabilir olup olmadığını
  kontrol eder.

#### Requirements Elicitation & Analysis

- **Amaç**: stakeholder'larla konuşup şunları anlamak: alan (bankacılık, lojistik…), istenen servisler,
  operasyonel kısıtlar (yasal uyum, uptime…).
- **Katılımcılar**: müşteriler, son kullanıcılar, developer'lar, alan uzmanları, yöneticiler…

Analizde sık görülen sorunlar:

- Kullanıcılar ne istediklerini bilmeyebilir.
- Herkes farklı terimler kullanır.
- Requirement'lar çatışabilir.
- Politik veya organizasyonel baskılar ihtiyaçları çarpıtabilir.
- Requirement'lar süreç sırasında evrilir.
- Yeni stakeholder'lar ortaya çıkabilir.
- Türkçesi: analiz sürecinde istekler net olmayabilir, değişebilir veya birbiriyle çelişebilir.

Süreç aktiviteleri (detaylı):

1. **Requirements discovery** — stakeholder görüşmeleri, gözlemler.
2. **Classification & organisation** — ilişkili ihtiyaçları grupla (örn. UI ile ilgili vs DB ile ilgili).
3. **Prioritisation & negotiation** — çatışmaları çöz, en önemliyi öne al.
4. **Documentation** — bir sonraki tasarım aşamasında kullanılacak spesifikasyonu oluştur.

**Requirements spiral model**: bu dört aktivite spiral gibi tekrar tekrar döner — discovery → organisation →
negotiation → documentation → tekrar discovery… Her tur bir öncekini iyileştirir.

### 4.12 Requirements Elicitation (Discovery) Teknikleri

- **Tanım**: mevcut ya da yapılacak bir sistem hakkında bilgi toplayıp user ve system requirement'larını
  belirleme süreci.
- Kaynaklar: mevcut dokümantasyon, stakeholder'lar (kullanıcı, yönetici…), benzer sistemlerin spesifikasyonları.

#### Interviewing

İki tür:

- **Closed interviews**: önceden belirlenmiş sorular (anket, checklist).
- **Open interviews**: serbest akan konuşma; daha geniş fikir ve konular keşfedilir.
- Not: uygulamada çoğunlukla ikisinin karışımı kullanılır.

| | |
|---|---|
| **Faydası** | Kullanıcıların ne yaptığını ve sistemle nasıl etkileşeceğini anlamak için iyi |
| **Sınırları** | Alana özgü bilgiyi (domain knowledge) yakalamada zayıf; mühendisler alan terminolojisini anlamayabilir; kullanıcılar yaptıkları "bariz" şeyleri anlatmakta zorlanır |

**Effective interviewing** — iyi bir mülakatçı:

- Açık fikirlidir; sistemin ne yapması gerektiğini varsaymaz.
- Net ve yönlendirici (*prompting*) sorular sorar.
- Yanlış soru: *"What do you want?"*
- Doğru yaklaşım: *"Can you walk me through how you complete a task today?"*

**Joint Application Development (JAD)**: kullanıcılar ve developer'ların bir araya gelip requirement'ları
birlikte belirlediği grup tabanlı teknik (yönetilen workshop'lar).

#### Ethnography / Observation

- Bir sosyal bilimci kullanıcıları iş yaparken gözlemler:
  - Gerçek iş akışlarını anlamak,
  - Gizli sosyal veya organizasyonel davranışları keşfetmek için.
- Neden işe yarar?
  - İnsanlar yaptıklarını her zaman açıklayamaz.
  - Gerçek iş akışları kılavuzlarda yazandan daha karmaşıktır.
- Türkçe not: insanlar rutin işleri sözlü ifade etmekte zorlanır; gözlem bu boşluğu kapatır.

Ethnography'nin ortaya çıkardıkları:

- **Resmî prosedürden farklı gerçek davranışlar**: örn. hava trafik kontrolörleri, dikkat dağıttığı için
  çarpışma uyarı alarmlarını kapatabiliyor — prosedür aksini söylese bile.
- **Sosyal koordinasyon ve farkındalık**: örn. kontrolörler komşu sektörlerin ekranlarına bakarak gelecek iş
  yükünü öngörüp buna göre ayarlama yapıyor.

#### Scenarios

**Scenario**'lar, gerçek hayattan etkileşim örnekleridir ve şunları anlatır:

- Başlangıç koşulları (starting situation)
- Normal akış (normal flow of events)
- Neler ters gidebilir (what can go wrong)
- Eş zamanlı diğer aktiviteler (concurrent activities)
- Senaryo bittiğinde sistemin durumu (system state on completion)

**LIBSYS scenario (1): normal kullanım**

- Kullanıcı LIBSYS'e giriş yapar ve bir dergi makalesi bulur.
- Makaleyi seçer → sistem ödeme/abonelik bilgisi ister.
- Kullanıcı telif (copyright) formunu doldurur.
- Form geçerliyse → sistem PDF'i indirir → kullanıcı yazdırır.
- Makale "print-only" olarak işaretliyse, yazdırıldıktan sonra dosya silinir.

**LIBSYS scenario (2): what can go wrong**

- **Yanlış copyright formu**: düzeltilmesi için kullanıcıya geri döner; yine yanlışsa makale talebi reddedilir.
- **Ödeme başarısız**: makale teslim edilmez.
- **İndirme başarısız**: tekrar denenir ya da kullanıcı oturumu sonlandırır.
- **Yazdırma başarısız**:
  - Print-only değilse → makale sistemde kalır.
  - Print-only ise → silinir, kullanıcıya ücret iadesi yapılır.
- **Concurrent activity**: aynı anda başka indirmeler sürüyor olabilir.
- **End state**: kullanıcı oturumda kalır; işaretliyse makale silinmiştir.

### 4.13 Requirements Validation

- **Amaç**: requirement'ların developer'ların varsaydığı şeyi değil, **müşterinin gerçekten ihtiyaç duyduğu**
  şeyi tanımladığından emin olmak.
- **Neden önemli?** Requirement hataları geç fark edilirse çok pahalıdır: teslimden sonra düzeltilen bir
  requirement hatası, requirements aşamasında düzeltilmesine göre **100 kata kadar** daha pahalıya mal olabilir
  (Boehm, 1981).

Anahtar kontroller:

| Kontrol | Soru | Örnek |
|---|---|---|
| **Validity** | Özellikler gerçek problemi çözüyor mu? | Arama çubuğu kullanıcılara gerçekten lazım mı? |
| **Consistency** | Çelişki var mı? | Biri "sadece admin kullanıcı silebilir", diğeri "tüm kullanıcılar hesap silebilir" diyor |
| **Completeness** | Önemli bir özellik eksik mi? | Şifre sıfırlama unutulmuş |
| **Realism** | Mevcut teknoloji/bütçeyle yapılabilir mi? | — |
| **Verifiability** | Test edilebilir mi? | "Fast UI" belirsiz; "sayfa 2 saniyenin altında yüklenir" test edilebilir |

Ek kontroller:

- Requirement maliyet-etkin mi (cost-effective)?
- Mevcut problemi çözmek için gerçekten gerekli mi?
- Açık mı, belirsizlikten uzak mı?
- Yeterli kalitede bir sistem sağlıyor mu?
- Benzersiz biçimde tanımlanabiliyor mu (uniquely identifiable — bir ID'si var mı)?
- Tasarımı aşırı kısıtlıyor mu (over-constrain)? Örn: "Java kullanılmalı" daha iyi çözümleri engelleyebilir.

**Requirements validation teknikleri**

1. **Requirements reviews**: ekip üyeleri spesifikasyonu birlikte okur ve analiz eder; müşteriler ve
   developer'lar implementasyondan önce tartışır. Formal (dokümanlı) ya da informal (brainstorm) olabilir.
2. **Prototyping**: geri bildirim için hızlı, basitleştirilmiş mockup.
   - **Paper prototype**: kullanıcılara gösterilen UI eskizleri.
   - **UI mockup**: kısmi, tıklanabilir UI (arkasında gerçek mantık yok).
   - Kullanıcıların ne istediklerini görselleştirip doğrulamalarına yardım eder.
3. **Test-case generation**: requirement'lardan test yazmak test edilebilirliği garanti eder. Bir requirement
   için test yazamıyorsan, o requirement muhtemelen belirsizdir.

### 4.14 Requirements Management

- **Tanım**: geliştirme boyunca değişen requirement'ları izleme ve yönetme süreci.
- **Neden gerekli?**
  - Requirement'lar başta asla mükemmel değildir.
  - Geliştirme ilerledikçe yeni requirement'lar çıkar (müşteri "şifre sıfırlama"yı unuttuğunu fark eder), mevcut
    olanlar geçersizleşebilir veya çatışabilir (performans vs güvenlik).
- **Tipik sorunlar**: farklı stakeholder'lar farklı şeyler ister (pazarlama vs IT); requirement'lar yeni iş
  ihtiyaçları ve sonradan keşfedilen teknik kısıtlar yüzünden evrilir.

**Requirements change**

- **Changing priorities**: iş tarafının (business users) ve son kullanıcıların requirement'ları çatışabilir;
  öncelikler geliştirme sırasında sık değişir.
- **System context evolves**: iş veya teknik ortam sistemin yaşam döngüsü boyunca değişebilir.

**Requirements evolution**

| Tür | Tanım | Örnek |
|---|---|---|
| **Enduring requirements** | Uzun vadeli, kararlı ihtiyaçlar (alanın özünden gelir) | "Hastanelerde her zaman doktor ve hemşire vardır" |
| **Volatile requirements** | Geliştirme sırasında veya kullanımda değişmesi muhtemel | Yeni sağlık yasaları yüzünden değişen politikalar |

**Requirements management planning** — şunları planlaman gerekir:

- **Requirements identification**: her requirement nasıl benzersiz etiketlenecek (ID şeması).
- **Change management process**: değişiklikler nasıl analiz edilip uygulanacak.
- **Traceability policies**: requirement'lar ile kaynakları/tasarım arasında hangi bağlantılar tutulacak.
- (Sommerville ayrıca **CASE tool support**'u sayar: requirement'ları saklayan, izleyen araçlar.)

**Traceability türleri**

| Tür | Neyi bağlar |
|---|---|
| **Source traceability** | Requirement ↔ onu isteyen kişi/stakeholder (ve gerekçesi) |
| **Requirements traceability** | Requirement'lar arası bağımlılıklar |
| **Design traceability** | Requirement ↔ onu gerçekleştiren tasarım bileşenleri |

**Örnek: traceability matrix** — her requirement hem satırda hem sütunda; kesişim hücresi ilişkiyi gösterir:

| Req. ID | 1.1 | 1.2 | 1.3 | 2.1 | 2.2 | 2.3 | 3.1 | 3.2 |
|---|---|---|---|---|---|---|---|---|
| **1.1** | | D | | | | | | |
| **1.2** | | | D | | D | | | D |
| **1.3** | R | | | R | | | | |
| **2.1** | | R | | | D | D | | |
| **2.2** | | | | | | | | D |
| **2.3** | | R | | D | | | | |
| **3.1** | R | | | | | | | |
| **3.2** | | | | | | | R | |

- **D** = strong dependency (satırdaki requirement, sütundakine güçlü biçimde bağlı; biri değişirse diğeri
  etkilenir).
- **R** = weaker relationship (örn. aynı alt sistemde, birbiriyle ilgili).
- Okuma: "2.1 değişirse 2.2 ve 2.3 mutlaka etkilenir (D), 1.2 belki etkilenir (R)" → **impact analysis**'in
  temeli.
- Not: kaynaktaki tablonun satır başına D/R sayıları korundu; hücrelerin hangi sütuna düştüğü PDF metninden
  çıkarılamadığı için yerleşim örnek amaçlıdır.

**Change management process**

1. **Problem analysis and change specification**: sorunu anla, değişiklik öner.
2. **Change analysis and costing**: değişikliğin diğer parçaları nasıl etkilediğini ve maliyetini kontrol et
   (traceability burada kullanılır).
3. **Change implementation**: requirement'ları ve dokümanları buna göre güncelle (önce doküman, sonra kod —
   tersi dokümanı eskitir).

### Sık yapılan hatalar / sınav tuzakları

- **User requirement ≠ system requirement**: biri müşteri için doğal dil, diğeri developer için kesin ve test
  edilebilir.
- **Non-functional ≠ önemsiz**: çoğu zaman functional'dan daha kritik (real-time sistemde zamanlama).
- **Goal vs verifiable**: "easy to use" bir goal'dür; requirement olması için ölçülebilir hale getir.
- **Organisational vs external**: şirket standardı (XYZCo-SP-STAN-95) organisational; yasa/gizlilik external.
- **Validation ≠ verification**: requirements validation "doğru şeyi mi tanımladık?" sorusudur.
- **Enduring vs volatile**: alanın özünden gelen kararlı ↔ politika/yasa ile değişen.
- **Source vs requirements vs design traceability** karıştırılır: kişi ↔ req, req ↔ req, req ↔ tasarım.
- **"Shall" = zorunlu, "should" = istenen.**
- Requirement hatası geç bulunursa maliyeti katlanır (Boehm: ~100x) — "kod hatasından 100 kat" değil,
  "requirements aşamasında bulunmasından 100 kat".

### Endüstride

- SRS'ler bugün çoğunlukla Confluence/Notion sayfaları, Jira epic/story'leri ve **acceptance criteria**
  (Gherkin) olarak yaşar; regüle sektörlerde (savunma, medikal) IBM DOORS, Jama, Polarion gibi araçlarla formal
  traceability tutulur.
- Non-functional requirement'lar **SLO/SLA** olarak yazılır: "p99 latency < 300 ms", "aylık availability
  %99.9".
- Interface specification'ın modern hali: OpenAPI/Swagger (REST), `.proto` dosyaları (gRPC), JSON Schema /
  Avro (Kafka event'leri) — "contract-first" tasarım.
- Data engineering'de requirement'lar "data contract" ve tazelik/kalite SLA'ları (örn. "tablo her gün 06:00'da
  güncel olmalı, null oranı < %1") olarak somutlaşır.

### Kaynaklar

- Sommerville, I. *Software Engineering*, 10th ed., Pearson, 2015, Chapter 4 (Requirements engineering).
  LIBSYS ve insulin pump örnekleri 8./9. baskılarda (Chapter 6–7) ayrıntılı geçer.
  [software-engineering-book.com](https://software-engineering-book.com/)
- Lethbridge, T. C. & Laganière, R. (2005). *Object-Oriented Software Engineering*, 2nd ed., Chapter 4
  (Developing requirements).
- Davis, A. M. (1993). *Software Requirements: Objects, Functions and States*. Prentice Hall.
- Boehm, B. W. (1981). *Software Engineering Economics*. Prentice Hall.
- IEEE Std 830-1998, *IEEE Recommended Practice for Software Requirements Specifications* (yerini ISO/IEC/IEEE
  29148 aldı). [ieeexplore.ieee.org/document/720574](https://ieeexplore.ieee.org/document/720574)
