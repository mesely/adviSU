---
course: SE
course_title: "Software Engineering (CS 308)"
title: "3 — Scrum and Agile Engineering Practices"
language: tr
source: SE/03_scrum_and_agile_practices.md
covers:
  - "Scrum nedir: framework, sprint, self-organizing team, product backlog"
  - "Roller (Product Owner, Scrum Master, Team), artifact'ler (product/sprint backlog, burndown, sprint goal)"
  - "Ceremonies: sprint planning, review, retrospective, daily scrum"
  - "Story point, velocity, Fibonacci ve planning poker"
  - "Agile mühendislik pratikleri: refactoring, TDD (red–green–refactor), pair programming, Scrum of Scrums"
sections:
  - {line: 39, title: "3.1 Scrum Nedir?"}
  - {line: 69, title: "3.2 Roller"}
  - {line: 124, title: "3.3 Artifacts"}
  - {line: 204, title: "3.4 Ceremonies (Events)"}
  - {line: 284, title: "3.5 Story Point, Story Size ve Velocity"}
  - {line: 313, title: "3.6 Refactoring — Kodun İç Yapısını Davranışı Değiştirmeden İyileştirme"}
  - {line: 339, title: "3.7 Test-Driven Development (TDD) — Önce Test, Sonra Kod"}
  - {line: 437, title: "3.8 Pair Programming"}
  - {line: 454, title: "3.9 Scrum of Scrums — Takımlar Arası Koordinasyon"}
  - {line: 467, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 479, title: "Endüstride"}
  - {line: 490, title: "Pratik"}
  - {line: 501, title: "Kaynaklar"}
---

## 3 — Scrum and Agile Engineering Practices

**Bu bölümde:**

- Scrum nedir: framework, sprint, self-organizing team, product backlog
- Roller (Product Owner, Scrum Master, Team), artifact'ler (product/sprint backlog, burndown, sprint goal)
- Ceremonies: sprint planning, review, retrospective, daily scrum
- Story point, velocity, Fibonacci ve planning poker
- Agile mühendislik pratikleri: refactoring, TDD (red–green–refactor), pair programming, Scrum of Scrums

### 3.1 Scrum Nedir?

- **Scrum**, agile prensiplerine göre çalışan bir **framework** (çatı yapı). Yani "nasıl çalışmalıyız"
  sorusuna cevap veren bir iskelet. Net kurallar verir ama detaylara karışmaz; esnekliği korur.
- **Nasıl işler?** Takım, 1–4 haftalık **sprint** adlı kısa döngülerde çalışır. Her sprint sonunda çalışan
  yazılım gösterilir. Yeni gereksinim varsa hemen sonraki sprint'e eklenir.
  - Örnek: bir alışveriş sitesinde "Sepet" özelliği ilk sprintte biter, "Favoriler" ikinci sprintte eklenir.
- **Kim ne yapar?** Müşteri (Product Owner üzerinden) öncelikleri belirler. Takım kendi içinde organize olur
  (*self-organize*). Yöneticiden emir almak yok; takım işi nasıl yapacağına kendisi karar verir.
- **Ne fayda sağlar?** Hızlı teslim → hızlı geri bildirim → hızlı değişim. Plan sapması düşük, gereksiz evrak
  yok. Odak: **çalışan yazılım**.

Temel kavramlar:

- **Self-organizing teams**: takım görev dağılımını ve iş yapış şeklini kendi belirler. Örn: back-end'i mi
  front-end'i mi kimin yapacağına takım karar verir.
- **Sprints**: yazılım kısa dönemli döngülerde geliştirilir (genelde 2 hafta, 1–4 hafta arası). Örn: 2 haftada
  sepet sistemi tamamlanır, sonra ödeme sistemi sprinti başlar.
- **Product backlog**: tüm gereksinimler tek listede tutulur, öncelik sırasına göre sprintlere alınır.
  Örn: "Kullanıcı kayıt" yüksek öncelikte, "renk teması" düşük öncelikte backlog'da durur.
- **No strict rules for engineering practices**: Scrum "nasıl kod yaz" demez, sadece iş yönetimine odaklanır.
  Kod pratikleri (TDD, pair programming…) genelde XP'den (Extreme Programming) gelir.
- Amaç: esnek ortamda ürün teslimini hızlandırmak.

![Scrum döngüsü: product backlog → sprint backlog → sprint (daily scrum) → potentially shippable increment](../../../SE/fig/se_scrum_cycle.png)

- **Sprint sırasında değişim yok**: yeni ihtiyaç sonraki sprintte ele alınır.
- **Overlapping** bir geliştirme var: Requirements → Design → Implementation → Test birlikte ilerler; her
  sprintte hepsinden azar azar yapılır (Waterfall'daki gibi ayrı fazlar yok).

### 3.2 Roller

#### Product Owner (PO)

- **Vizyon sahibi**: ürünün ne olacağına karar verir.
- **Müşteri ve iş temsilcisi**: müşteri ne istiyor → PO bilir.
- **Kâr odaklıdır**: ROI (Return on Investment) takibi yapar.
- **Özellikleri tanımlar, öncelik sıralar**: en önemli neyse önce o.
- **Release (yayın) tarihini belirler**: ne zaman, ne çıkacak karar verir.
- **Sprint başında öncelikleri günceller**: gerektiğinde değiştirir.
- **Ekibe rehberlik eder**: soruları yanıtlar, iş sonucunu kabul/reddeder.

#### Scrum Master

- Takımın verimini artırır, ortamı yönetir → ürün değil, **verimli takım** çıkarır.
- **Engel kaldırır (impediment remover)**. Örn: developer'ın sunucuya erişimi yok → Scrum Master hemen halleder.
- **Takımı dış müdahalelerden korur**. Örn: CEO gelip her gün task soruyor → Scrum Master müdahale eder, düzen
  kurar.
- **Takımı agile konusunda yönlendirir**. Örn: takım sprint sonunda review yapmıyor → Scrum Master öğretir,
  uygulatır.
- **Roller arası iletişimi kurar**. Örn: PO ile takımın öncelik algısı farklı → araya girer, netleştirir.
- **Patron değil, yardımcıdır** → takıma emir vermez, koçluk yapar (*servant leader*).

#### The Team

- **Takım büyüklüğü**: derste 7 ± 2 kişi (minimum 5, maksimum 9).
  - Az kişi → gerekli beceriler eksik kalır, işler gecikir.
  - Fazla kişi → iletişim yükü artar, toplantılar ve karar süreçleri verimsizleşir.
  - Not: güncel [Scrum Guide (2020)](https://scrumguides.org/scrum-guide.html) sabit bir aralık vermez; tüm
    Scrum Team için "typically 10 or fewer people" der.
- **Tüm üyeler tam zamanlı çalışmalı.** İstisna: örneğin bir veritabanı yöneticisi takıma part-time destek
  verebilir.
- **Sprint boyunca üyeler değişmez**, sadece sprint aralarında değişebilir; aksi hâlde planlama bozulur.
- **Highly collaborative and self-organizing**: üyeler sürekli iletişim halindedir, dışarıdan emir beklemeden
  işi yönetir.
- **Ideally, no titles but rarely possible**: roller esnek tutulur; herkes gerektiğinde farklı görev üstlenebilir.
  Örn: bir geliştirici test sürecine destek olabilir.
- **Total authority over**: işin nasıl yapılacağı, hangi araçların kullanılacağı, kimin hangi işi yapacağı —
  hepsine takım karar verir.
- **Theory: work is best done by those doing it** → en iyi planı işi yapan insanlar yapar. Bu yüzden
  **estimation** görevini dışarıdan biri değil, takım yapar.
- **Creates the estimates**: sprint planning'de her iş için tahmin doğrudan ekip tarafından yapılır.
- *The team possesses all the necessary skills to deliver a potentially shippable product at the end of each
  sprint* (**cross-functional**).
  - Ekipte farklı uzmanlıklar (developer, tester, UI/UX designer) bulunur.
  - Ama amaç "sadece kendi işimi yapmak" değil, sprint sonunda ürünün tamamlanmasıdır.
  - Örn: frontend geliştirici işini erken bitirdiyse test sürecine ya da backend işlerine destek verir.
  - Mindset: **"doing my job" → "doing the job"**.

| Rol | Odak | Karar verdiği şey | Yapmadığı şey |
|---|---|---|---|
| Product Owner | Ürün değeri (ROI) | **Ne** yapılacak, hangi sırayla | Takıma nasıl yapacağını söylemez |
| Scrum Master | Süreç ve takım verimi | Scrum'ın doğru uygulanması | Patronluk, task ataması |
| Team (Developers) | Teslim | **Nasıl** yapılacak, sprint'e ne kadar iş sığar | Öncelik sırası belirlemez |

### 3.3 Artifacts

#### User Story ve Product Backlog

- User story şablonu:
  - Kimin için → **As a** …
  - Ne yapacak → **I want to** …
  - Değeri ne? → **so that** …

Örnek product backlog (otel rezervasyon sistemi):

| Backlog item | Estimate |
|---|---|
| Allow a guest to make a reservation | 3 |
| As a guest, I want to cancel a reservation. | 5 |
| As a guest, I want to change the dates of a reservation. | 3 |
| As a hotel employee, I can run RevPAR reports (revenue-per-available-room) | 8 |
| Improve exception handling | 8 |
| … | 30 |
| … | 50 |

- 2., 3. ve 4. maddeler user story formatında; 5. madde ("Improve exception handling") ise kullanıcıya dönük
  değil, **teknik bir geliştirme** maddesi. Backlog'da ikisi de olabilir.
- **Prioritized by the product owner** → önceliklendirme yetkisi PO'dadır.
- **Reprioritized at the start of each sprint** → her sprint başında güncel ihtiyaca göre sıra değişir.
- **Top stories küçük ve net olmalı** → listenin tepesindekiler yakında yapılacak; bu yüzden küçük (az effort)
  ve herkesçe anlaşılmış olmalı.
- **Alt sıradaki işler büyük olabilir** → daha sonra yapılacağı için büyüklük sorun değil; detaylı anlaşılması
  gerekmez, zaman var (sonra bölünür).

User story'nin kabul kriterleri (acceptance criteria) pratikte çoğu zaman Gherkin ile, test edilebilir
senaryolar olarak yazılır:

```gherkin
Scenario Outline: eating
  Given there are <start> cucumbers
  When I eat <eat> cucumbers
  Then I should have <left> cucumbers

  Examples:
    | start | eat | left |
    |    12 |   5 |    7 |
    |    20 |   5 |   15 |
```

> Kaynak: [Gherkin Reference](https://cucumber.io/docs/gherkin/reference/) — Cucumber documentation
> (girinti okunurluk için düzenlendi).

#### Sprint Backlog

**Sprint backlog** = takımın sprint boyunca yapacağı işlerin listesi. Kurallar net; emir yok, sorumluluk
gönüllülükle alınır:

1. **Individuals sign up for work of their own choosing** → geliştirici işi kendi seçer.
2. **Any team member can add, delete, or change the sprint backlog** → sprint başladı diye backlog sabit değil;
   her üye item ekleyebilir, silebilir, güncelleyebilir.
3. **Work for the sprint emerges** → sprint içinde yeni işler ortaya çıkabilir; takım bunları backlog'a ekler.
4. **If work is unclear, define a sprint backlog item with a larger amount of time and break it down later** →
   iş net değilse önce büyük yaz, sonra sprint içinde parçalara ayır.
5. **Update work remaining as more becomes known** → iş ilerledikçe kalan süre güncellenir.

(Not: "sprint backlog değişebilir" kuralı, "sprint sırasında PO yeni story ekleyemez" kuralıyla çelişmez:
değişen şey **task**'lardır; sprint'in kapsamı ve Sprint Goal sabittir.)

#### Burndown Chart

- **Burndown chart** = sprint boyunca kalan iş yükünü (genelde saat cinsinden) gösteren grafik.
  - X ekseni: sprint günleri; Y ekseni: kalan iş (saat veya story point).
  - İdeal çizgi sıfıra doğru düz iner; gerçek çizgi idealin üstündeyse takım geride demektir.

#### Sprint Goal

Takımın sprint boyunca odaklandığı kısa ve net hedef cümlesi:

- Amaç odaklıdır, teknik detay içermez.
- Tek cümledir, herkesçe anlaşılır olmalıdır.
- Sprint boyunca değişmez.
- Task listesi değildir, sadece yön verir.
- Örnekler: *"Uygulama SQL Server'da da çalışsın."*, *"Genetik analiz için gerekli özellikleri ekle."*

### 3.4 Ceremonies (Events)

#### Sprint Planning

Sprint'in başında yapılır. Takım burada **ne** yapılacak ve **nasıl** yapılacak sorularını cevaplar. Toplantı
genelde iki parçadır.

**Part One — "Ne yapacağız?"**

- Bu kısmı **Product Owner** yönetir.
- PO, öncelik sırasıyla yapılmasını istediği user story'leri ekibe sunar.
- Her story **acceptance criteria** (kabul kriterleri) ile gelir: story'nin başarıyla tamamlanıp
  tamamlanmadığını belirleyen test edilebilir koşullar.
- Takım story'yi ve kriterlerini PO ile tartışır; herkesin beklentiyi net anlaması sağlanır.
- Ardından ekip, bu story'yi sprint sonunda teslim edip edemeyeceğine **kendisi** karar verir.
- Bu döngü ekip "daha fazla iş alamayız" diyene kadar sürer.
- Yetki sınırı net: **PO story'leri önerir, ekip hangilerini alacağına karar verir.**
- Planlama sonunda bir adet **Sprint Goal** belirlenir.

**Part Two — "Nasıl yapacağız?"**

- Takım seçilen user story'leri küçük görevlere (**task**) böler.
  - **Story**: teslim edilen iş (kullanıcıya değer).
  - **Task**: story'yi gerçekleştirmek için yapılacak işler (arayüzü kodlamak, test yazmak…).
- PO soruları cevaplamak için toplantıda hazır bulunur.
- Task'lar çıkarılırken ekip gerekirse story listesini güncelleyebilir (fazla geldiği anlaşılırsa azaltır).
- Bu kısmın çıktısı → **Sprint Backlog**.
- Ve son olarak: **PO sprint boyunca yeni story isteyemez.**

Örnek story → task ayrıştırması:

- Story: *"As a vacation planner, I want to see photos of the hotels."*

| Task | Tahmin (saat) |
|---|---|
| Orta katmanı (middle tier) kodla | 8 |
| Arayüzü (UI) kodla | 4 |
| Test fixture yaz | 4 |
| Foo class'ını yaz | 6 |
| Performans testlerini güncelle | 4 |

#### Sprint Review

- Tüm paydaşlar davetlidir (müşteri, yönetici, dış ekipler…).
- Takım sprint boyunca ne başardıysa onu gösterir; genelde **demo** şeklinde (yeni özellik, sistem mimarisi…).
- Gayriresmîdir; toplantı havası değil, gösterim ve geri bildirim odaklıdır.
- Süre: sprint'in her haftası için yaklaşık yarım–bir saat (Scrum Guide: 1 aylık sprint için en fazla 4 saat).
- Hazırlık süresi: en fazla 2 saat. Sunum yok, slayt yok → ürün gösterilir.
- Tüm takım katılır, tek bir kişi sunmaz.
- Sprint'te bitirilemeyen story varsa açıkça söylenir, saklanmaz.

#### Sprint Retrospective

Süreci iyileştirmek için yapılan toplantı:

- Tüm takım katılır, **yalnızca takım içi**.
- Amaç: süreci değerlendirip "daha iyi nasıl çalışırız?" sorusuna cevap aramak.
- Sorular genelde üç başlıkta ele alınır:
  - **Start doing** → ne yapmaya başlamalıyız?
  - **Stop doing** → ne yapmayı bırakmalıyız?
  - **Continue doing** → ne işe yarıyor, devam edelim?
- Resmiyet yok, sunum yok, dış müdahale yok.
- Verimliliği, işleyişi ve takım dinamiğini geliştirmeye odaklıdır.
- **Sprint Review ürün odaklıdır, Retrospective süreç odaklıdır.**

#### Daily Scrum Meeting

- Takım içi günlük durum kontrolü. Her gün, **15 dakika**, ayakta (*stand-up*).
- Klasik üç soru: Dün ne yaptım? Bugün ne yapacağım? Önümde engel var mı?
- **Sorun çözme toplantısı değildir** → sadece bilgi paylaşımı; detaylı tartışma toplantıdan sonra ilgili
  kişilerle yapılır.
- (2020 Scrum Guide üç soruyu zorunlu tutmaz; odak Sprint Goal'a doğru ilerlemeyi gözden geçirmektir.)

| Event | Ne zaman | Kim | Odak | Çıktı |
|---|---|---|---|---|
| Sprint Planning | Sprint başı | PO + takım (+ SM) | Ne ve nasıl | Sprint Goal + Sprint Backlog |
| Daily Scrum | Her gün, 15 dk | Takım | İlerleme, engeller | Güncel plan |
| Sprint Review | Sprint sonu | Takım + tüm paydaşlar | **Ürün** | Geri bildirim, güncel backlog |
| Sprint Retrospective | Review'dan sonra | Sadece takım | **Süreç** | İyileştirme aksiyonları |

### 3.5 Story Point, Story Size ve Velocity

- **Story point**, user story'lerin **göreli** iş yükünü tahmin etmek için kullanılır.
  - Mutlak zaman değil; göreli büyüklük ölçer.
  - Her user story diğerlerine göre daha az ya da çok iş gerektirebilir. Örn: login ekranı = 1 point,
    rezervasyon iptali = 3 point.
  - Bu puanlama sayesinde takım sprint başına kaç point tamamlayabildiğini ölçer → bu takımın **velocity**
    (hız) değeridir.

Neden story point?

- Zaman tahmini yapmak zordur, ama **kıyas yapmak kolaydır**. "Bu iş geçen sprintteki şu story'nin iki katı"
  diyerek daha isabetli plan yapılır; velocity belirlenmiş olur.
- Stakeholder'lara gerçekçi beklenti sunulur. Örn: velocity 20 point/sprint, kalan backlog 100 point →
  kabaca 5 sprint.
- İşler büyüdükçe insanlar ince farkları ayırt edemez: 53 point'lik story ile 57 point'lik story arasındaki
  farkı kimse net söyleyemez. Bu yüzden küçük farklarla değil, **artan aralıklarla** tahmin yapılır.
- Çözüm: **Fibonacci dizisi** → 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, …
  (Planning poker destelerinde genelde "modified Fibonacci" kullanılır: 0, ½, 1, 2, 3, 5, 8, 13, 20, 40, 100.)
- Bilmiyorsan **?** kartı koy. (Ama 55 mi 89 mu diye kararsızsan "?" değil, birini seç.)

**Planning poker**

1. Her takım üyesine kartlar dağıtılır; story okunur ve tartışılır.
2. Herkes aynı anda bir kart açar (birbirini etkilememek için).
3. Oylar yakınsa (çoğunluk) tahmin kabul edilir.
4. Değilse en düşük ve en yüksek oyu verenler nedenini anlatır.
5. Yeniden oylanır; uzlaşmaya (çoğunluğa) varılana kadar tekrarlanır.

### 3.6 Refactoring — Kodun İç Yapısını Davranışı Değiştirmeden İyileştirme

- **Tanım** (Martin Fowler): refactoring, mevcut kodun iç yapısını yeniden düzenlemektir; dış davranış (output)
  **sabit kalır**. Fowler'ın ifadesiyle *"a change made to the internal structure of software to make it easier to
  understand and cheaper to modify without changing its observable behavior"*
  ([refactoring.com](https://refactoring.com/)).
- Küçük küçük yapılan bu değişiklikler zamanla sistemin genel yapısını büyük ölçüde iyileştirir.
- **Her refactoring adımından sonra sistem çalışır durumda kalmalıdır** — temel kural bu (ve bunu testler
  garanti eder).

Neden refactoring yapılır?

- Kodun okunabilirliğini artırmak
- Teknik borcu (*technical debt*) azaltmak
- Kod tekrarını (*duplication*) azaltmak
- Bağımlılıkları gevşetmek
- Test yazmayı veya yeni özellik eklemeyi kolaylaştırmak

Örnek refactoring'ler:

| # | Değişiklik | Fowler'daki adı | Amaç |
|---|---|---|---|
| 1 | `x` → `countOfActiveConnections` | Rename Variable | Anlamlı isim → kolay anlaşılır kod |
| 2 | `Triangle`, `Square`, `Circle` içindeki ortak fonksiyonu `Shape` üst sınıfına taşı | Pull Up Method | Tekrarı azaltmak (DRY) |
| 3 | Direkt veritabanı çağrıları yerine `IDataAccess` arayüzü kullan | Extract Interface | Bağımlılığı azaltmak, test edilebilirliği artırmak |

### 3.7 Test-Driven Development (TDD) — Önce Test, Sonra Kod

- **Tanım**: TDD'de otomatik test **önce** yazılır, sonra bu testi geçirecek kadar üretim kodu yazılır.
  → Yani "koddan önce, neyi test edeceğim?" sorusu sorulur.
- Bu yöntem kodun beklenen davranışını netleştirir ve güvenli bir geliştirme ortamı sağlar.

Gerçek hayattan örnek (e-ticaret, "Sepete Ekle" özelliği): kullanıcı ürün detayından "Sepete Ekle"ye basınca
ürün sepete eklenmeli.

1. **RED — test yaz**: "Sepete bir ürün eklendiğinde sepetteki ürün sayısı 1 artmalı." Testi yazarsın → kod
   henüz yok → test **fail** olur.
2. **GREEN — kod yaz**: testi geçirecek en basit kodu yaz → test geçer.
3. **REFACTOR — yapıyı iyileştir**: fonksiyonu bir `Cart` class'ına alırsın, daha temiz yapı. Testler hâlâ
   geçiyorsa sorun yok, ilerle.

Bu döngü **Red → Green → Refactor**; her seferinde sistem çalışır durumda kalır.

```python
# test_cart.py  — adım 1 (RED): önce test
from cart import Cart

def test_add_to_cart_increases_count():
    cart = Cart()
    cart.add("iphone-15")
    assert cart.count() == 1


# cart.py  — adım 2-3 (GREEN + REFACTOR): ilk hali `def add_to_cart(cart, product): cart.append(product)`
# idi, refactor ile Cart sınıfına taşındı
class Cart:
    def __init__(self):
        self._items = []

    def add(self, product):
        self._items.append(product)

    def count(self):
        return len(self._items)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (notlardaki `add_to_cart` örneğinin
> refactor edilmiş hali). `pytest` ile çalıştırılır.

pytest'in resmî "ilk test" örneği — RED aşamasının nasıl göründüğünü de gösterir (`func(3)` 4 döndürür, test
5 bekler → fail):

```python
# content of test_sample.py
def func(x):
    return x + 1


def test_answer():
    assert func(3) == 5
```

> Kaynak: [Get Started — pytest documentation](https://docs.pytest.org/en/stable/getting-started.html) — pytest
> (stable). Çalıştırma: `pytest`

Aynı fikir Java'da JUnit ile (notlarda adı geçen framework):

```java
import static org.junit.jupiter.api.Assertions.assertEquals;

import example.util.Calculator;

import org.junit.jupiter.api.Test;

class MyFirstJUnitJupiterTests {

	private final Calculator calculator = new Calculator();

	@Test
	void addition() {
		assertEquals(2, calculator.add(1, 1));
	}
}
```

> Kaynak: [Writing Tests — JUnit User Guide](https://docs.junit.org/current/writing-tests/intro.html) — JUnit
> Jupiter (JUnit 6.x user guide; aynı örnek JUnit 5'te de geçerli).

Teknik altyapı:

- Testler veri değil **program** olarak yazılır → otomatik çalıştırılır.
- JUnit (Java), pytest (Python), Jest (JS) gibi framework'ler kullanılır.
- Yeni özellik gelince **tüm testler** otomatik çalışır → eski davranış bozuldu mu hemen anlaşılır
  (*regression testing*).

Faydası:

- TDD gereksinimleri netleştirir (testi yazamıyorsan gereksinimi anlamamışsındır).
- Refactor korkusunu kaldırır (testler güvenlik ağı).
- Araştırmalar: Microsoft ve IBM'deki dört ekip üzerinde yapılan endüstriyel vaka çalışmasında TDD kullanan
  projelerin pre-release defect density'si %40–90 daha düşük bulundu; karşılığında ilk geliştirme süresi
  yöneticilerin tahminine göre %15–35 arttı (Nagappan et al., 2008). Kontrollü deney değil, vaka çalışması
  olduğunu unutma.

### 3.8 Pair Programming

- **Pair programming**: iki yazılımcı aynı bilgisayarda beraber kod yazar → biri **driver** (klavyede, yazar),
  diğeri **navigator/observer** (yorumlar, yönlendirir, hataları yakalar). Roller sık sık değişir.
- **Kod gözden kaçar mı?** Hayır → her satıra 2 kişi bakar = anlık code review.
- **Bilgi yayılır**: herkes zamanla birbiriyle eşleşir → bilgi tek kişide kalmaz. Yeni gelen hızlı adapte olur,
  biri giderse panik olmaz.
- **Refactoring desteklenir**: yapı sürekli gözden geçirilir, iyileştirmeler teşvik edilir.
- **Verim ne durumda?** Williams et al. (2000) deneyinde çiftler toplamda yaklaşık %15 daha fazla
  adam-saat harcadı ama yaklaşık %15 daha az hatalı kod üretti; hatanın sonradan düzeltilme maliyeti
  düşünüldüğünde net kazanç sağladığı savunuldu. Yani "iki kişi = iki kat yavaş" değil, ama "her zaman daha
  hızlı" da değil.
- **Collective ownership**: kodun sahibi yok → takımın tamamı sahip.
  - Hata varsa "Bu kodu kim yazdı?" yerine "Beraber nasıl düzeltiriz?"
  - Herkes her yeri değiştirebilir (kodda yetki paylaşımı).
  - Refactoring anında etkili olur: biri iyileştirir, herkes faydalanır.

### 3.9 Scrum of Scrums — Takımlar Arası Koordinasyon

- Büyük projelerde her takım kendi içinde daily scrum yapar → sonra her takım bir kişiyi **ambassador** (elçi)
  olarak seçer.
- Elçiler **Scrum of Scrums** adlı ayrı bir toplantıda buluşur (günlük ya da haftada birkaç kez).
- Elçi geliştirici, Scrum Master ya da takım lideri olabilir → duruma göre.
- Her elçi takımının ne bitirdiğini, ne yapacağını ve ne engel yaşadığını paylaşır — özellikle **diğer
  takımları etkileyen** kısımları.
- Amaç bireysel sorunlar değil, **takımlar arası koordinasyon sorunlarını** çözmek.
  - Örnek: "Biz bu API'yi yapıyoruz ama sizinle nasıl entegre olacağımız belli değil."
  - Çözüm: interface tanımı, sorumluluk paylaşımı, ortak planlama.
- Scrum of Scrums'ın **kendi backlog'u** olur → her madde takımlar arası iletişimi ve uyumu iyileştirmeye yönelik.

### Sık yapılan hatalar / sınav tuzakları

- **Önceliği kim belirler?** Product Owner. **Tahmini kim yapar?** Takım. **Engeli kim kaldırır?** Scrum Master.
- Scrum Master proje yöneticisi/patron değildir; task atamaz.
- **Sprint Review** (ürün, paydaşlar davetli) ile **Retrospective** (süreç, sadece takım) karıştırılır.
- Daily scrum sorun çözme toplantısı değildir; 15 dakikayı geçmez.
- Story point **zaman değildir**; göreli büyüklüktür. Velocity takıma özeldir, takımlar arası kıyaslanmaz.
- Sprint sırasında PO yeni story ekleyemez; ama takım sprint backlog'daki task'ları değiştirebilir.
- Refactoring'de dış davranış değişmez. Davranış değişiyorsa o refactoring değil, yeni özellik/bug fix'tir.
- TDD sırası: **Red → Green → Refactor** (önce kırmızı!).
- Refactoring'in tanımı Agile Manifesto'dan değil, Fowler'dan (ve XP'den) gelir.

### Endüstride

- Jira/Azure Boards'ta backlog, story point, sprint ve otomatik burndown/velocity raporları hazır gelir.
- Pek çok ekip Scrum yerine (veya yanında) **Kanban** kullanır: sprint yok, WIP (work-in-progress) limiti var;
  özellikle operasyon/destek ve data platform ekiplerinde yaygın.
- Büyük organizasyonlarda Scrum of Scrums yerine SAFe, LeSS gibi ölçekleme framework'leri görülür.
- TDD'nin pratikteki karşılığı: her pull request'te CI'ın test koşturması (bkz. DevOps bölümü). Data
  engineering'de dbt test'leri, Great Expectations gibi veri testleri aynı "önce beklentiyi yaz" fikrinin
  uzantısıdır.
- Pair programming bugün çoğunlukla uzaktan (VS Code Live Share vb.) ve "mob programming" şeklinde de yapılıyor.

### Pratik

1. Bir takımın son üç sprintteki velocity'si 18, 22, 20. Backlog'da 120 point iş var. Kaç sprint sürer?
   - Cevap: ortalama velocity 20 → $120/20 = 6$ sprint (kabaca tahmin).
2. "As a student, I want to drop a course so that I can reduce my workload." Bu cümlede *who / what / why*
   nedir?
   - Cevap: who = student, what = drop a course, why = reduce workload.
3. Sprint ortasında CEO yeni bir özellik istiyor. Ne olur?
   - Cevap: PO bunu product backlog'a ekler ve önceliklendirir; mevcut sprint'e alınmaz. Scrum Master takımı bu
     müdahaleden korur.

### Kaynaklar

- Schwaber, K. & Sutherland, J. (2020). [The Scrum Guide](https://scrumguides.org/scrum-guide.html), November
  2020 version.
- Beck, K. et al. (2001). [Manifesto for Agile Software Development](https://agilemanifesto.org/).
- Fowler, M. *Refactoring: Improving the Design of Existing Code*, 2nd ed., Addison-Wesley, 2018.
  [refactoring.com](https://refactoring.com/) · [Catalog of Refactorings](https://refactoring.com/catalog/)
- Beck, K. *Test-Driven Development: By Example*, Addison-Wesley, 2002.
- Nagappan, N., Maximilien, E. M., Bhat, T. & Williams, L. (2008). Realizing quality improvement through test
  driven development: results and experiences of four industrial teams. *Empirical Software Engineering*, 13(3),
  289–302. [doi:10.1007/s10664-008-9062-z](https://doi.org/10.1007/s10664-008-9062-z)
- Williams, L., Kessler, R. R., Cunningham, W. & Jeffries, R. (2000). Strengthening the Case for Pair
  Programming. *IEEE Software*, 17(4), 19–25. [doi:10.1109/52.854064](https://doi.org/10.1109/52.854064)
- Cohn, M. *Agile Estimating and Planning*, Prentice Hall, 2005 (story point, planning poker, velocity).
- Lethbridge & Laganière (2005), Chapter 11; Sommerville (2015), Chapter 3.
