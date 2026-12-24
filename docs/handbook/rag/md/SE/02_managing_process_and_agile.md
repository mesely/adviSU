---
course: SE
course_title: "Software Engineering (CS 308)"
title: "2 — Managing the Software Process: Project Management, Process Models, Agile"
language: tr
source: SE/02_managing_process_and_agile.md
covers:
  - "Project management neleri kapsar (10 madde + evrak işleri)"
  - "Software process model nedir, neden \"katı reçete\" değil \"düşünme aracı\"dır"
  - "Opportunistic, Waterfall, Phased-release, Spiral, Evolutionary, Concurrent Engineering modelleri"
  - "Plan-driven yaklaşımlar neden terk edildi, nerede hâlâ yaşıyor"
  - "Agile Manifesto (2001): 4 değer + agile principle tablosu, agile'ın uygun olduğu/zorlandığı yerler"
sections:
  - {line: 37, title: "2.1 What is Project Management"}
  - {line: 56, title: "2.2 Software Process Models"}
  - {line: 163, title: "2.3 Why Traditional (Plan-Driven) Approaches Were Abandoned"}
  - {line: 174, title: "2.4 Agile Manifesto — Temel Değerler (2001)"}
  - {line: 215, title: "2.5 Agile Methods — Nerelerde Kullanılır?"}
  - {line: 233, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 244, title: "Endüstride"}
  - {line: 253, title: "Kaynaklar"}
---

## 2 — Managing the Software Process: Project Management, Process Models, Agile

**Bu bölümde:**

- Project management neleri kapsar (10 madde + evrak işleri)
- Software process model nedir, neden "katı reçete" değil "düşünme aracı"dır
- Opportunistic, Waterfall, Phased-release, Spiral, Evolutionary, Concurrent Engineering modelleri
- Plan-driven yaklaşımlar neden terk edildi, nerede hâlâ yaşıyor
- Agile Manifesto (2001): 4 değer + agile principle tablosu, agile'ın uygun olduğu/zorlandığı yerler

Bu bölüm Lethbridge & Laganière'in 11. bölümüne (*Managing the Software Process*) ve Sommerville'in agile
bölümüne dayanıyor.

### 2.1 What is Project Management

> Project management encompasses all the activities needed to plan and execute a project.

| # | Aktivite | Ne demek | Örnek |
|---|---|---|---|
| 1 | **Deciding what needs to be done** | Müşteri ne istiyor? Teslim edilecek şey ne? | Mobil ödeme uygulaması |
| 2 | **Determining the problem and its scope** | Ne çözülüyor, nerede başlıyor/bitiyor? | Sadece ödeme mi, stok takibi de dahil mi? |
| 3 | **Estimating costs** | Kaç developer, kaç hafta, maaş, toplam maliyet? | 2 junior + 1 senior → 8 hafta = 300K TL |
| 4 | **Ensuring there are suitable people** | Ekip yeterli mi? Yazılımcı, tester, UI uzmanı hazır mı? | — |
| 5 | **Finding people and ensuring appropriate training** | Eksik varsa eleman bul, eğit | Yeni tester alındı → test senaryosu eğitimi |
| 6 | **Defining responsibilities** | Kim ne yapacak? | Ahmet backend, Elif UI, Zeynep test |
| 7 | **How people will work in teams, who is responsible for what** | Ekip içi iş dağılımı ve sorumluluk net | — |
| 8 | **Scheduling** | Hangi iş ne zaman olacak? | UI 1. hafta, backend 2–4. hafta, test 5. hafta |
| 9 | **Determining the sequence of tasks + setting deadlines** | Önce ne, sonra ne; teslim tarihi | Önce veritabanı, sonra UI → teslim: 15 Nisan |
| 10 | **Making arrangements for the work** | Ortam hazırlanır, araçlar belirlenir | Jira kurulumu, Git erişimi |

- **Includes all the paperwork**: sözleşme, dokümantasyon, müşteri onay belgeleri.

### 2.2 Software Process Models

- **Software process model** = projeyi aktivitelere ayırmak için genel yaklaşım. Yazılım süreci nasıl
  yönetilecek, proje neye göre organize edilecek, onu belirler.
- Project manager ve ekibine şunlarda yardım eder:
  - **What work should be done** → örn. önce gereksinim analizi, sonra tasarım.
  - **In what sequence to perform the work** → analiz → tasarım → kodlama → test.
- *The models should be seen as aids to thinking, not rigid prescriptions of the way to do things.*
  Model düşünmeye yardım eder, sabit kural değildir; duruma göre esneklik olur.
- *Each project ends up with its own unique plan.* Aynı model seçilse bile uygulanışı her projede farklıdır.

#### 2.2.1 The Opportunistic Approach

- Süreç: **First prototype → Modify until satisfied → Think of idea for improvement → tekrar modify** döngüsü.
- Gereksinim ve tasarım baştan yok, plansız ilerlenir.
- Test ve kalite kontrol (sistematik olarak) yapılmaz.
- Kod çabuk bozulur, bakım zorlaşır.
- Bunu şöyle düşün: hackathon'da "çalışsın yeter" diye yazılan kod. Küçük deneme için olur, büyük sistem için
  felaket.

#### 2.2.2 The Waterfall Model

![Waterfall model: her aşamanın sonunda V&V](../../../SE/fig/se_waterfall.png)

- Klasik model; süreç aşama aşama işler.
- Her aşama bitmeden önce kalite kontrol yapılır (**Verification & Validation**).
- Gerektiğinde önceki aşamalara dönülebilir (sınırlı düzeyde).
- Aşamalar:
  - **Requirements** → yazılım ne yapmalı, müşteri ne istiyor belirlenir.
  - **Specification** → ne yapılacak netleştirilir, yazılı dokümana dökülür.
  - **Design** → nasıl yapılacağı planlanır (arayüz, veritabanı, yapı).
  - **Implementation** → kod yazılır.
  - **Integration / Deployment** → parçalar birleştirilir, sistem çalıştırılır.
  - **Maintenance** → yazılım kullanılırken hatalar düzeltilir, güncellenir.
- Her aşamada V&V yapılır:
  - **Verification** = "doğru yaptık mı?" (*are we building the product right?* — bir önceki aşamanın çıktısına
    uygun mu?)
  - **Validation** = "doğru şeyi mi yaptık?" (*are we building the right product?* — müşterinin gerçek ihtiyacını
    karşılıyor mu?). Bu ayrım Boehm'e (1979) aittir.

**Limitations of the Waterfall Model**

- Her aşama tamamlanmadan sonraki aşamaya geçilemez.
- Gereksinimlerin değişebileceği göz önüne alınmaz.
- Ara teslim yok, prototip yok, deneme yok. Gereksinimlerin sadece yazılıp gözden geçirilerek doğru olacağı
  varsayılır.
- Ürün bitince her şey "bakım" aşamasına girer → modelde geliştirme orada bitmiş sayılır (oysa gerçekte çoğu iş
  evolution'dır, bkz. Bölüm 1).

#### 2.2.3 The Phased-Release Model

![Phased-release model: her phase ayrı bir mini-waterfall, hazır olan kısım erken teslim](../../../SE/fig/se_phased_release.png)

- Projeyi parçalara böler (**incremental development**).
- Her parça = bir **phase**; ayrı geliştirilir ve hazır olunca müşteriye sunulur.
- Sistemin bazı kısımları erken kullanılabilir → Waterfall'dan hızlı teslim.
- Ama: tüm gereksinimler başta netleşir, değişim yine zor.
- Örnek — alışveriş sitesi: Phase 1 = kullanıcı kaydı, Phase 2 = sipariş yönetimi, Phase 3 = mağaza yönetimi.

#### 2.2.4 The Spiral Model

![Spiral model: her turda risk analizi + prototip](../../../SE/fig/se_spiral.png)

- **Prototip + iteratif geliştirme + risk analizi** temelinde işler (Boehm, 1988).
- Adımlar (alışveriş sitesi üstünden):
  1. Prototip yapılır → örn. sadece ürün listeleme sayfası.
  2. Mini-waterfall ile gereksinim toplanır → "Ürün filtreleme, sepete ekleme olsun".
  3. Prototip review edilir → kullanıcı "filtre işe yaramıyor" der.
  4. Yeni döngü: gereksinim güncellenir → filtreyi geliştir, sepete geç → tasarım → kod → review.
  5. **Her döngü öncesi risk analizi** → örn. "Sepette ödeme güvenliği zor" → risk → ek önlem.
- Maintenance = sürekli geliştirme döngüsü → "Kargo takibi de eklensin" → yeni döngü başlatılır.
- Spiral'de dışa doğru her tur, projenin biriken maliyetini ve olgunluğunu temsil eder.

#### 2.2.5 The Evolutionary Model

- Yazılım geliştirme = birbirini izleyen, **üst üste binen** geliştirme döngüleri.
- Her döngü = grafikte bir tepe (*hill*) → yoğun çalışma → teslim.
- Döngüler üst üste biner → ekip bir fazı bitirirken diğerine başlar.
- Teslim süresi ve çaba her döngüde farklıdır.
- Örnek — alışveriş sitesi:
  1. Prototip = ürün listeleme (1 hafta)
  2. Sipariş sistemi (2 hafta, daha zor)
  3. Kargo takibi (1 hafta)
- Sipariş sistemi döngüsünde efor tavan yapar → teslim tarihi yaklaştıkça yoğunlaşır.
- Lethbridge'in vurgusu: bu model, gerçek hayattaki yazılımın aslında hiç "bitmediğini", sürekli evrildiğini
  kabul eder; Agile yöntemler de bu modelin bir uygulamasıdır.

#### 2.2.6 The Concurrent Engineering Model

- **Divide and conquer** prensibi → sistemi parçalara (subsystem) ayır, ekipler paralel çalışsın.
- Her ekip kendi parçasını geliştirir → genelde spiral veya evolutionary modelle.
- Başta planlama, sonra düzenli entegrasyon şart.
- Süreç: **Plan → Divide → Ekipler ayrı çalışır → Integrate**.
- Örnek — alışveriş sitesi: Ekip A ürün listeleme, Ekip B sipariş yönetimi, Ekip C kargo sistemi. Hepsi aynı
  anda çalışır, sonunda sistem entegre edilir.

**Modeller tek tabloda**

| Model | Ana fikir | Değişime açıklık | Erken teslim | Tipik kullanım |
|---|---|---|---|---|
| Opportunistic | Prototip yap, beğenene kadar değiştir | Yüksek ama kaotik | Var (prototip) | Küçük deneme, hackathon |
| Waterfall | Sıralı aşamalar + V&V | Düşük | Yok | Kritik, gereksinimi sabit sistemler |
| Phased-release | Parça parça (incremental) teslim | Düşük–orta | Var | Modüler büyük sistemler |
| Spiral | Prototip + iterasyon + risk analizi | Yüksek | Prototipler | Riskli, büyük projeler |
| Evolutionary | Üst üste binen geliştirme döngüleri | Yüksek | Var | Sürekli gelişen ürünler |
| Concurrent engineering | Böl, paralel geliştir, entegre et | Orta–yüksek | Parçaya bağlı | Çok ekipli büyük projeler |

### 2.3 Why Traditional (Plan-Driven) Approaches Were Abandoned

- 1980'ler–1990'lar → software quality = **strict planning + heavy documentation + formal QA**.
- Bu katı, "heavyweight" süreçler şu durumlarda iyi çalışıyordu:
  - Birden çok ekibin koordinasyonu gerekiyorsa,
  - Sistem kritikse (örn. sağlık, savunma),
  - Uzun süreli bakımı birçok developer yapacaksa.
- Ama küçük/orta ölçekli sistemlerde bu overhead çok büyüktü → geliştirme yavaşladı, verimsizleşti.
- Yine de plan-driven (örn. Waterfall) yaklaşım, formal verification ve stabilitenin anahtar olduğu kritik
  sistemlerde (savunma, havacılık, tıbbi cihaz) hâlâ kullanılıyor.

### 2.4 Agile Manifesto — Temel Değerler (2001)

Şubat 2001'de 17 yazılımcı Utah'ta (Snowbird) bir araya gelip
[Manifesto for Agile Software Development](https://agilemanifesto.org/)'i yayımladı.

- Amaç: yazılım geliştirmeyi daha iyi hale getirmek; yaparak ve başkalarına da yardım ederek öğrenmek.
- 4 temel değer:

| # | Değer (sol > sağ) | Yani | Örnek |
|---|---|---|---|
| 1 | **Individuals and interactions** over processes and tools | Takım içi iletişim, hazır süreçlerden daha önemli | Ekip içinde hızlı iletişim (örn. bir sohbet grubu), Jira'daki ticket trafiğinden daha etkili olabilir |
| 2 | **Working software** over comprehensive documentation | Çalışan bir sistem, yüzlerce sayfa dokümandan değerli | Müşteri PDF değil, çalışan e-ticaret sitesini görmek ister: kayıt ol, ürün ekle çalışıyor mu? |
| 3 | **Customer collaboration** over contract negotiation | Müşteriyle sürekli iletişim, sözleşme maddelerinden öncelikli | Sözleşmede "haftada 1 gün görüşme" yazsa bile müşteri "hemen konuşalım" dediğinde kaçamazsın — iş orada çözülür |
| 4 | **Responding to change** over following a plan | Plan değişebilir, önemli olan yeni duruma uyum | Müşteri "kartla ödeme yerine havale istiyoruz" derse planı bırakıp ona odaklanırsın; kod boşa gitse bile |

- Manifestonun kapanış cümlesi önemli (sınavda tuzak olur): *"That is, while there is value in the items on the
  right, we value the items on the left more."* — yani sağdakiler (süreç, doküman, sözleşme, plan) **değersiz
  değil**, sadece soldakiler daha öncelikli.

**Agile yaklaşımın özellikleri**

- **Yaklaşım: Incremental (artımlı)** → yazılım adım adım geliştirilir, her sürümde yeni özellik eklenir.
- **Süreç nasıl işler:** specification (gereksinimler), design (tasarım) ve implementation (kodlama) iç içe
  geçmiştir, ayrı ayrı fazlarda yapılmaz.
- **Versiyon mantığı:** sistem sürüm sürüm geliştirilir; her sürüm sonunda müşteri geri bildirimi alınır → bir
  sonraki sürüme yeni istekler eklenir.
- **Amaç:** fazla belge, plan ve gereksiz iş yükünü (*overhead*) azaltmak; gereksinimler değişince baştan yazmaya
  gerek kalmadan hızlıca uyarlamak.
- **En uygun olduğu yer:** uygulama geliştirme (*application development*) → gereksinimlerin sık ve hızlı
  değiştiği projeler.

**Agile principles** (Sommerville'in özet tablosu):

| Principle | Description |
|---|---|
| **Customer involvement** | Customers should be closely involved throughout the development process. Their role is to provide and prioritize new system requirements and to evaluate the iterations of the system. |
| **Incremental delivery** | The software is developed in increments with the customer specifying the requirements to be included in each increment. |
| **People not process** | The skills of the development team should be recognized and exploited. Team members should be left to develop their own ways of working without prescriptive processes. |
| **Embrace change** | Expect the system requirements to change and so design the system to accommodate these changes. |
| **Maintain simplicity** | Focus on simplicity in both the software being developed and in the development process. Wherever possible, actively work to eliminate complexity from the system. |

### 2.5 Agile Methods — Nerelerde Kullanılır?

- **Küçük/orta ölçekli ürün geliştirme**
  - Yazılım firması satış için küçük/orta boyutlu bir ürün geliştiriyorsa agile idealdir.
  - Örnek: bir startup not alma uygulaması geliştiriyor → hızlı teslim, sık güncelleme avantaj sağlar.
- **Kuruma özel (custom) yazılım geliştirme**
  - Şirket içi yazılım geliştiriliyor ve müşteri sürece dahil oluyor.
  - Müşteri geri bildirim verir, sık sık değişiklik ister, dış yasal zorunluluklar (regülasyon) azdır.
  - Örnek: bir şirket iç yazışmalar için özel mesajlaşma sistemi istiyor.

**Zorluklar**

- Müşterinin ilgisi zamanla azalabilir (sürekli katılım yorucu).
- Ekip üyeleri sürekli iletişimin yoğunluğuna uyum sağlayamayabilir.
- Çok paydaş varsa değişiklikleri önceliklendirmek zor.
- Yazılımı sade tutmak ekstra iş gerektirir (sadelik kendiliğinden gelmez, refactoring ister).
- Sabit fiyatlı/sabit kapsamlı sözleşme isteyen müşteriyle çelişebilir.

### Sık yapılan hatalar / sınav tuzakları

- **Verification ≠ Validation.** Verification: "ürünü doğru mu yapıyoruz?" (spesifikasyona uygunluk).
  Validation: "doğru ürünü mü yapıyoruz?" (müşteri ihtiyacına uygunluk).
- **Phased-release ≠ Spiral.** Phased-release'de gereksinimler başta donar, parçalar sırayla teslim edilir.
  Spiral'in ayırt edici özelliği her turdaki **risk analizi** ve prototip.
- **Evolutionary ≠ Concurrent.** Evolutionary zamanda üst üste binen döngüler; concurrent ise aynı anda paralel
  çalışan ekipler (divide and conquer).
- Agile Manifesto "doküman yazma" demiyor; "çalışan yazılımı **daha çok** önemsiyoruz" diyor.
- Plan-driven "tamamen öldü" demek yanlış: kritik/regüle sistemlerde hâlâ kullanılıyor.

### Endüstride

- Bugün çoğu ekip hibrit çalışır: üst seviyede yol haritası (roadmap) ve çeyreklik planlar, alt seviyede
  Scrum/Kanban sprintleri.
- Regüle sektörlerde (banka, sağlık, savunma) agile + zorunlu doküman/onay adımları birlikte yürür
  (örn. her release için değişiklik kaydı, audit izi).
- Jira / Azure Boards / Linear gibi araçlar backlog, sprint ve iş takibini; Confluence/Notion dokümantasyonu
  tutar. Data engineering ekiplerinde de pipeline işleri genelde sprint'lerle planlanır.

### Kaynaklar

- Lethbridge, T. C. & Laganière, R. *Object-Oriented Software Engineering: Practical Software Development using
  UML and Java*, 2nd ed., McGraw-Hill, 2005, Chapter 11 (Managing the Software Process). Kitap sitesi:
  [site.uottawa.ca/school/research/lloseng](https://www.site.uottawa.ca/school/research/lloseng/)
- Sommerville, I. *Software Engineering*, 10th ed., Pearson, 2015, Chapter 2 (Software processes) ve Chapter 3
  (Agile software development). [software-engineering-book.com](https://software-engineering-book.com/)
- Beck, K. et al. (2001). [Manifesto for Agile Software Development](https://agilemanifesto.org/).
- Boehm, B. W. (1988). A Spiral Model of Software Development and Enhancement. *IEEE Computer*, 21(5), 61–72.
  [doi:10.1109/2.59](https://doi.org/10.1109/2.59)
- Royce, W. W. (1970). Managing the Development of Large Software Systems. *Proceedings of IEEE WESCON*.
  (Waterfall'un kaynağı sayılan makale; Royce aslında saf sıralı modeli riskli bulup geri besleme önerir.)
