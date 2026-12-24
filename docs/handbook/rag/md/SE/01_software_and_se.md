---
course: SE
course_title: "Software Engineering (CS 308)"
title: "1 — Software and Software Engineering"
language: tr
source: SE/01_software_and_se.md
covers:
  - "Yazılımın doğası: neden fiziksel üründen farklı (intangible, kopyalaması bedava, \"wear out\" olmaz ama bozulur)"
  - "Yazılım türleri: custom / generic (COTS) / embedded, real-time / data processing"
  - "Software Engineering tanımı ve tanımın dört parçası"
  - "Stakeholder'lar ve herkesin \"kalite\"den ne anladığı; quality attribute'lar ve aralarındaki çatışmalar"
  - "Proje türleri (corrective, adaptive, enhancement, reengineering, green field, framework üzerine)"
  - "Her projede ortak aktiviteler + meşhur yazılım hataları"
sections:
  - {line: 42, title: "1.1 Nature of Software"}
  - {line: 84, title: "1.2 Types of Software"}
  - {line: 123, title: "1.3 Software Engineering Definition"}
  - {line: 156, title: "1.4 Stakeholders in Software Engineering"}
  - {line: 169, title: "1.5 Software Quality"}
  - {line: 211, title: "1.6 Software Engineering Projects"}
  - {line: 234, title: "1.7 Activities Common to Software Projects"}
  - {line: 257, title: "1.8 Derste anlatılan tarihçe / meşhur hatalar"}
  - {line: 275, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 289, title: "Endüstride"}
  - {line: 300, title: "Kaynaklar"}
---

## 1 — Software and Software Engineering

**Bu bölümde:**

- Yazılımın doğası: neden fiziksel üründen farklı (intangible, kopyalaması bedava, "wear out" olmaz ama bozulur)
- Yazılım türleri: custom / generic (COTS) / embedded, real-time / data processing
- Software Engineering tanımı ve tanımın dört parçası
- Stakeholder'lar ve herkesin "kalite"den ne anladığı; quality attribute'lar ve aralarındaki çatışmalar
- Proje türleri (corrective, adaptive, enhancement, reengineering, green field, framework üzerine)
- Her projede ortak aktiviteler + meşhur yazılım hataları

Ders, Lethbridge & Laganière'in *Object-Oriented Software Engineering: Practical Software Development using
UML and Java* kitabını izliyor (bu bölüm = kitabın 1. bölümü). Şekillerin çoğu da o kitaptan.

### 1.1 Nature of Software

- **Software is intangible**
  - Yazılım elle tutulmaz, gözle görülmez. Bir fiziksel ürün gibi "şunu aldım" diyemezsin; daha çok fikir ve
    koddan oluşur.
- **Hard to understand development effort**
  - Bir yazılımı yapmak ne kadar sürer, kaç kişi gerekir, zor mudur kolay mı? Bunu önceden kestirmek zor.
  - Mesela küçük bir özellik gibi görünen "dark mode" bile günler sürebilir, çünkü tüm uygulamanın temasına
    etki eder.
- **Software is easy to reproduce**
  - Yazılım bir kez yazıldı mı kopyalamak bedava. Örneğin WhatsApp bir kez yapıldıktan sonra milyonlarca
    kişiye dağıtılırken ekstra maliyet çıkmaz.
- **Cost is in its development**
  - Masraf işin yazımında, tasarımında, testinde. Yani parayı kodu yazanlara, test edenlere veriyorsun.
    Kopyalama aşamasında neredeyse hiç masraf yok.
- **In other engineering products, manufacturing is the costly stage**
  - Fiziksel ürünlerde (araba, telefon vs.) asıl masraf üretim sürecinde çıkar. Örneğin iPhone yaparken
    ekran, batarya, kasa gibi her şey paraya mal olur. Ama yazılımda bu yok.
- **The industry is labor-intensive**
  - Yazılım sektörü insan gücüne dayanır. Otomatik makine değil, kafasını kullanan mühendis lazım. Her kod
    parçasını biri yazmalı, test etmeli.
- **Hard to automate**
  - Kod yazmak, sorun çözmek kolay kolay makinelerle otomatikleştirilemez. Örneğin bir web sitesi yapmak
    için hâlâ birinin HTML, CSS, JavaScript yazması gerekiyor. Otomatik araçlar var ama %100 insanı devre
    dışı bırakmak zor.
- **Untrained people can hack something together**
  - Kod bilmeyen biri hazır kodla çalışır bir şey yapabilir ama altyapı genelde sorunlu olur.
- **Quality problems are hard to notice**
  - Kod düzgün çalışıyor gibi görünse de kalite sorunları fark edilmez; uzun vadede patlar.
- **Software is easy to modify**
  - Kodda değişiklik kolay; birkaç satırla yeni özellik eklenebilir.
- **People make changes without fully understanding it**
  - Sistemi tam anlamadan değişiklik yapılırsa beklenmeyen hatalar oluşur.
- **Software does not "wear out"**
  - Yazılım zamanla eskimez (aşınmaz); aynı kod 10 yıl sonra da çalışır — yeter ki ortam uyumlu olsun
    (örn. işletim sistemi, kütüphaneler).
- **It deteriorates by having its design changed erroneously or in unanticipated ways, making it complex**
  - Plansız veya hatalı değişiklikler sistemi karmaşıklaştırır, zamanla yönetilemez hale gelir.

Toparlarsak (kitabın çıkardığı sonuç): yazılımın büyük kısmı kötü tasarlanmış ve gittikçe bozuluyor, iyi
yazılıma talep çok → bu yüzden **"mühendislik" gibi** yapılması lazım.

### 1.2 Types of Software

Kime/nasıl satıldığına göre:

- **Custom**
  - Belirli bir müşteri için özel yazılım. Örn: bir bankaya özel finans takip sistemi.
- **Generic**
  - Herkese satılan genel yazılım. Örn: Microsoft Word.
  - Often called **COTS (Commercial Off The Shelf)** — hazır ticari bileşenler. Piyasadan direkt alınabilen
    yazılımlar; başka deyişle "shrink-wrapped", yani kutulu, hazır ürün.
- **Embedded**
  - Donanımın içine gömülü yazılım. Örn: mikrodalga fırının saat göstergesi.
  - **Hard to change**: gömülü yazılımı değiştirmesi zor, çünkü donanımla bütünleşmiş.

| | Custom | Generic | Embedded |
|---|---|---|---|
| Number of *copies* in use | low | medium | high |
| Total *processing power* devoted to running this type of software | low | high | medium |
| Worldwide annual *development effort* | high | medium | low |

Tablonun okunuşu: en çok **kopya** embedded'da (her cihazda bir tane), en çok **işlem gücü** generic'te
(herkesin PC'si/telefonu), en çok **geliştirme emeği** custom'da (her kuruma ayrı ayrı yazılıyor).

Ne yaptığına göre:

- **Real-time software**
  - Örnek: kontrol ve izleme sistemleri (hava trafik kontrolü, asansör yazılımı).
  - Anında tepki vermeli; gecikme kabul edilmez.
  - Güvenlik (safety) kritik, hata insan hayatına mal olabilir.
  - Bilindik örnekler: Google Maps canlı trafik, Uber sürücü uygulaması, Apple Watch nabız takibi, Tesla
    Otopilot.
- **Data processing software**
  - İşletmeleri yönetmek için kullanılır (örn. muhasebe yazılımı).
  - Verinin doğruluğu (accuracy) ve güvenliği (security) çok önemlidir.
  - Bilindik örnekler: SAP, Akbank internet şubesi, e-Devlet, Turkcell müşteri hizmet sistemi.
- **Some software has both aspects**
  - Hem anlık tepki hem veri işleme. Örnek: banka işlem sistemleri, Akbank mobil uygulama, Amazon sipariş
    sistemi, Spotify canlı şarkı geçmişi.

### 1.3 Software Engineering Definition

> The process of solving customers' problems by the systematic development and evolution of large,
> high-quality software systems within cost, time and other constraints.

Tanımı dört parçaya bölüp okuyoruz:

- **Solving customers' problems**
  - Amaç problemi çözmek; gerekirse hazır çözüm alınır (*buy, don't build*). Bazen çözüm hiç yazılım
    yazmamaktır.
  - Gereksiz özellik eklemek fayda etmez.
  - Sorunu anlamak için iletişim şart.
- **Systematic development and evolution**
  - Mühendislik süreci = bilinen tekniklerin düzenli, disiplinli uygulanması.
  - IEEE, ISO gibi standartlar bu teknikleri belirler.
  - Geliştirmenin çoğu kısmı mevcut yazılımın evrimidir (*evolution*).
- **Large, high quality software systems**
  - Tek kişi tüm sistemi anlayamaz; software engineering techniques bu yüzden lazım.
  - Takım çalışması ve koordinasyon şart.
  - Zorluk: işi bölmek ve parçaların uyumlu çalışmasını sağlamak.
  - Son ürün yeterli kaliteye sahip olmalı.
- **Cost, time and other constraints**
  - Kaynaklar sınırlı.
  - Fayda, maliyetten fazla olmalı.
  - Rakipler işi daha ucuz ve hızlı yapmaya çalışır.
  - Hatalı maliyet/zaman tahmini projeyi batırabilir.

**Software Engineering and the Engineering Profession**

- Mühendislik prensipleri yazılıma uygulanmalı.
- Mühendislik lisanslı meslek, amacı toplumu korumak (etik kurallar, sorumluluk).
- Bilinçli tasarım = bilim, matematik, ekonomi kullanılır.

### 1.4 Stakeholders in Software Engineering

1. **Users** → Yazılımı kullanan kişiler. Örn: Instagram kullanıcıları.
2. **Customers** → Yazılımı sipariş eden ve **parasını ödeyen** kişi/kurum (karar verici). Örn: şubeleri
   için yazılım yaptıran bir banka. Kullanıcıyla aynı kişi olmak zorunda değil: bankada kullanıcı gişe
   memuru, müşteri ise banka yönetimi.
3. **Developers** → Yazılımı geliştiren ekip. Örn: Meta yazılım mühendisleri (requirements, database,
   programmer, configuration management rolleri).
4. **Development Managers** → Yazılım sürecini yönetenler. Proje müdürü, takım lideri.

Tüm roller bazen tek kişide olabilir: kendi kullanacağı mobil uygulamayı yazan freelancer hem user, hem
customer, hem developer, hem manager.

### 1.5 Software Quality

Beş temel dış kalite özelliği:

| Attribute | Ne demek | Örnek |
|---|---|---|
| **Usability** | Kullanıcı hızlı öğrenir, kolayca işini yapar | WhatsApp arayüzü sade, mesaj atmak kolay |
| **Efficiency** | Kaynakları boşa harcamaz (CPU, RAM) | Chrome düşük sistem modunda az bellek kullanır |
| **Reliability** | Hatasız çalışır, gerekeni yapar | ATM yazılımı para çekerken asla çökmez |
| **Maintainability** | Kolayca değiştirilebilir | Web sitesine buton eklemek basit olmalı |
| **Reusability** | Parçaları başka projede kullanılabilir, yeniden yazmaya gerek yok | Hazır login kütüphanesi başka uygulamada da çalışır |

Her stakeholder "kaliteli yazılım"dan başka şey anlar:

![Quality software: her stakeholder'ın beklentisi](../../../SE/fig/se_quality_stakeholders.png)

- **Customer**: sorunu kabul edilebilir maliyetle çözsün.
- **User**: kolay öğrenilsin, verimli kullanılsın, işimi gördürsün.
- **Developer**: tasarlaması, bakımı ve parçalarını yeniden kullanması kolay olsun.
- **Development manager**: çok satsın, müşteriyi memnun etsin, geliştirmesi ve bakımı ucuz olsun.

**Software quality: conflicts and objectives** — bazı kalite özellikleri çakışır:

- **Efficiency ↔ Maintainability/Reusability**: verim artarsa kod karmaşıklaşır, bakım zorlaşır.
- **Reliability ↔ Efficiency**: güvenilirlik artarsa (ekstra kontrol, yedeklilik) sistem yavaşlayabilir.
- **Quality objectives**: kalite hedefi belirlemek şart, ona göre tasarım yapılır.
- **Over-engineering**: gereğinden fazla uğraşmak para kaybıdır.
- **Optimization**: bazen eldeki bütçeyle en iyi kaliteyi çıkarmak gerekir. Örn: sınırlı bütçeyle maksimum
  güvenilirlik hedeflemek.

**Internal quality criteria** — yazılımın tasarımına dair ölçütler; dış kaliteyi etkiler.

- Kod yorum miktarı, kod karmaşıklığı. Az yorum = zor bakım, fazla karmaşıklık = hata riski.

**Short term vs long term quality**

- **Short term quality**: yazılım şu anki ihtiyacı karşılıyor mu? Mevcut veri için yeterince hızlı mı?
  Örn: WhatsApp 2025'te saniyede 10k mesajı rahat işliyor.
- **Long term quality**: ileride kolay değiştirilebilir mi (maintainability)? Yeni ihtiyaçlara uyumlu mu?
  Büyük veriyi kaldırabilir mi? Örn: Netflix altyapısı milyonlarca kullanıcıyı kaldıracak şekilde
  ölçeklenebilir (scalable).

### 1.6 Software Engineering Projects

Çoğu proje eski sisteme ekleme veya düzeltmedir (**legacy system** = eski ama hâlâ kullanılan sistem;
değiştirmesi riskli veya pahalı). Bu tür projelere **evolutionary / maintenance** projeleri denir:

| Proje türü | Ne yapılır | Örnek |
|---|---|---|
| **Corrective** | Hata düzeltme | Instagram crash fix |
| **Adaptive** | Ortam değişikliğine uyum (OS, veritabanı, yasa) | iOS 18 için güncelleme; KVKK/GDPR gibi veri gizliliği yasası çıkınca kullanıcıdan açık izin alma özelliği eklenir |
| **Enhancement** | Yeni özellik ekleme | WhatsApp'a anket özelliği gelmesi |
| **Reengineering / Perfective** | İç yapıyı (internal structure) iyileştirme, daha maintainable yapma | Kodun sadeleştirilmesi, modüler hale getirilmesi; kullanıcı fark görmez |

- **Green field projects**
  - Sıfırdan yeni yazılım geliştirme.
  - Evolution projelerine göre çok daha az görülür.
  - Örn: sıfırdan e-ticaret sitesi yapmak, yepyeni mobil uygulama çıkarmak.
- **Projects that involve building on a framework or a set of existing components**
  - **Framework** = eksik detayları olan uygulama iskeleti (örneğin organizasyona özel kurallar eksik).
  - Hazır bileşenler birleştirilir, çoğu işlev önceden vardır.
  - Güvenilir kod tekrar kullanılır, hata riski düşer.
  - Green field projelerin sunduğu özgürlüğün çoğunu sunar.
  - Örn: Django ile admin paneli oluşturmak, Unity ile oyun geliştirmek, Next.js ile web geliştirme.

### 1.7 Activities Common to Software Projects

- **Requirements and specification** — projenin ne yapacağı netleşir.
  - **Domain analysis** → alanı tanıma; örn. sağlık yazılımı için sağlık sektörünü analiz.
  - **Defining the problem** → ne çözülüyor?
  - **Requirements gathering** → farklı kaynaklardan bilgi toplama; kullanıcı görüşleri, müşteri talepleri.
  - **Requirements analysis** → bilgiyi düzenleme, gruplama.
  - **Requirements specification** (Specs, SRS, Req. Doc.) → yazılımın nasıl davranacağını detaylı yazmak.
    Örn: kullanıcı "şifremi unuttum" derse yeni şifre ekranı açılmalı.
- **Design** — gereksinimlerin *nasıl* gerçekleneceğine karar verme (mimari, alt sistemler, arayüzler,
  veritabanı).
- **Modeling** — alanı veya yazılımı temsil eden çizim/şema. Örn: sipariş süreci şeması.
  - **Use case modeling** → kullanıcı ne yapar? Sepete ekle, ödeme yap.
  - **Structural modeling** → sistem bileşenleri nasıl? Ürün tablosu, kullanıcı tablosu.
  - **Dynamic/behavioral modeling** → sistem nasıl davranır? Sipariş durumu: beklemede → onaylandı →
    gönderildi.
- **Programming** — kod yazma.
- **Quality assurance** — kalite kontrol.
  - **Reviews/inspections** → ekip içi kontrol; hatalı kod bulunur.
  - **Testing** → yazılımı çalıştır, hataları bul.
- **Deployment** — sistemi canlıya alma. Uygulamayı mağazaya yükleme.
- **Managing the process** — tüm süreci planla, takip et. Proje yöneticisi kontrolü.

### 1.8 Derste anlatılan tarihçe / meşhur hatalar

- **Ada Lovelace** ilk programcı kabul edilir (1843, Babbage'ın Analytical Engine'i için yazdığı notlar).
- **İlk "bug"**: 9 Eylül 1947'de Harvard'da Mark II bilgisayarının rölesine bir güve sıkışmış; kayıt
  defterine "first actual case of bug being found" diye yapıştırılmış. (Kelime olarak "bug" mühendislikte
  daha eskiden de kullanılıyordu; bu, *gerçek* böceğin bulunduğu ilk kayıt.)
- **Mars Climate Orbiter**: Aralık 1998'de fırlatıldı, **23 Eylül 1999**'da kayboldu. Yer yazılımı English
  (imperial) birim, araç üstü yazılım metrik birim kullanıyordu; dönüşüm yapılmayınca araç Mars'a fazla
  yaklaştı.
- **1990 AT&T**: 15 Ocak 1990'da switch yazılımındaki tek satırlık bir hata (yanlış yere konmuş bir `break`)
  uzun mesafe ağını saatlerce çökertti.
- **1983 Sovyet erken uyarı sistemi**: 26 Eylül 1983'te yazılım, bulutlardan yansıyan güneş ışığını füze
  fırlatması sandı, yanlış alarm verdi (nöbetçi subay Stanislav Petrov alarmı yanlış kabul edip
  raporlamadı).

Hepsinin dersi aynı: küçük bir yazılım hatası çok büyük maliyete yol açabilir → sistematik süreç, test ve
review şart.

### Sık yapılan hatalar / sınav tuzakları

- **User ≠ Customer.** Customer parayı ödeyen/sipariş edendir; user kullanan. Aynı kişi olabilir ama
  kavram farklı.
- "Software doesn't wear out" ≠ "software bozulmaz". Aşınmaz ama **deteriorate** eder: kötü değişiklikler
  tasarımı bozar.
- Tablodaki sıralamalar karıştırılır: kopya sayısı en yüksek **embedded**, işlem gücü en yüksek **generic**,
  geliştirme emeği en yüksek **custom**.
- **Adaptive** (ortam değişti) ile **enhancement** (yeni özellik) karışır. Yasa değişti → adaptive; kullanıcı
  yeni bir şey istedi → enhancement.
- **Reengineering/perfective** projede kullanıcıya görünen davranış değişmez; sadece iç yapı iyileşir.
- Kalite özellikleri aynı anda maksimize edilemez; soru "hangi ikisi çakışır" diye gelir: efficiency ↔
  maintainability, reliability ↔ efficiency.

### Endüstride

- Kalite özellikleri bugün [ISO/IEC 25010](https://www.iso.org/standard/78176.html) product quality
  modeliyle konuşulur (functional suitability, performance efficiency, compatibility, usability/interaction
  capability, reliability, security, maintainability, portability/flexibility, safety).
- "Buy vs build" kararı gerçekten ilk sorudur: CRM, muhasebe, auth gibi şeyler çoğunlukla SaaS/COTS alınır
  (Salesforce, SAP, Auth0/Keycloak); sadece rekabet avantajı sağlayan kısım custom yazılır.
- İşlerin çoğu green field değil, maintenance'tır — o yüzden okunabilirlik, test ve dokümantasyon
  "long term quality" yatırımıdır. Data engineering'de de aynı: yeni pipeline yazmaktan çok mevcut
  pipeline'ı bozmadan değiştirirsin.

### Kaynaklar

- Lethbridge, T. C. & Laganière, R. *Object-Oriented Software Engineering: Practical Software Development
  using UML and Java*, 2nd ed., McGraw-Hill, 2005 (ISBN 0-07-710908-2), Chapter 1. Kitap sitesi:
  [site.uottawa.ca/school/research/lloseng](https://www.site.uottawa.ca/school/research/lloseng/)
- Sommerville, I. *Software Engineering*, 10th ed., Pearson, 2015, Chapter 1. Kitap sitesi:
  [software-engineering-book.com](https://software-engineering-book.com/)
- Brooks, F. P. *The Mythical Man-Month: Essays on Software Engineering*, Anniversary ed., Addison-Wesley,
  1995 ("No Silver Bullet" makalesi dahil — yazılımın neden zor olduğu üzerine klasik).
- NASA Science, [Mars Climate Orbiter](https://science.nasa.gov/mission/mars-climate-orbiter/) — fırlatma
  ve kayıp tarihleri, birim hatası.
