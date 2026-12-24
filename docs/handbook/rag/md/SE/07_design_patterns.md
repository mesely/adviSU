---
course: SE
course_title: "Software Engineering (CS 308)"
title: "7 — Design Patterns (Week 8)"
language: tr
source: SE/07_design_patterns.md
covers:
  - "Design pattern nedir; bir pattern'ın parçaları (context, problem, forces, solution, antipatterns, related, references)"
  - "Modelleme pattern'ları: Abstraction–Occurrence, General Hierarchy, Player–Role"
  - "Klasik pattern'lar: Singleton, Observer, Delegation, Adapter, Façade, Immutable, Read-only Interface, Proxy,"
  - "Her pattern için notlardaki Java kodu + kısa, çalışan Python örneği"
  - "Pattern'ları körü körüne uygulamamak: overengineering uyarısı"
sections:
  - {line: 49, title: "7.1 Introduction to Design Patterns"}
  - {line: 93, title: "7.2 Abstraction–Occurrence Pattern"}
  - {line: 176, title: "7.3 General Hierarchy Pattern"}
  - {line: 242, title: "7.4 The Player–Role Pattern"}
  - {line: 332, title: "7.5 Singleton Pattern"}
  - {line: 425, title: "7.6 Observer Pattern"}
  - {line: 569, title: "7.7 Delegation Pattern"}
  - {line: 621, title: "7.8 Adapter Pattern"}
  - {line: 683, title: "7.9 Façade Pattern"}
  - {line: 751, title: "7.10 Immutable Pattern"}
  - {line: 800, title: "7.11 The Read-only Interface Pattern"}
  - {line: 857, title: "7.12 The Proxy Pattern"}
  - {line: 940, title: "7.13 The Factory Pattern"}
  - {line: 1011, title: "7.14 The Strategy Pattern"}
  - {line: 1107, title: "7.15 Pattern'ları Ne Zaman (Değil) Kullanmalı"}
  - {line: 1124, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 1141, title: "Endüstride"}
  - {line: 1154, title: "Pratik"}
  - {line: 1169, title: "Kaynaklar"}
---

## 7 — Design Patterns (Week 8)

**Bu bölümde:**

- Design pattern nedir; bir pattern'ın parçaları (context, problem, forces, solution, antipatterns, related, references)
- Modelleme pattern'ları: Abstraction–Occurrence, General Hierarchy, Player–Role
- Klasik pattern'lar: Singleton, Observer, Delegation, Adapter, Façade, Immutable, Read-only Interface, Proxy,
  Factory, Strategy (toplam 13)
- Her pattern için notlardaki Java kodu + kısa, çalışan Python örneği
- Pattern'ları körü körüne uygulamamak: overengineering uyarısı

Ana kaynak Lethbridge & Laganière, Chapter 6 (*Using Design Patterns*); Strategy ve şekli Larman'dan
(*Applying UML and Patterns*); Observer'ın klasik tanımı GoF'tan (Gamma, Helm, Johnson, Vlissides, 1994).

### 7.1 Introduction to Design Patterns

- **Design patterns** = recurring solutions to common problems in software design.
- A pattern is a **general, reusable solution to a problem in a specific context** (not actual code, but a
  blueprint/idea).
- Patterns are documented so that all developers can benefit.
- A good pattern should:
  - Be as **general** as possible (can be reused in many cases),
  - Provide a **proven solution** that works well in that context.
- Bunu şöyle düşün: pattern bir "tarif"tir, yemeğin kendisi değil. Aynı tarifi her mutfakta (dilde/projede)
  kendi malzemenle uygularsın.

#### Pattern Description — What Makes Up a Pattern?

| Parça | Anlamı | Örnek |
|---|---|---|
| **Context** | Pattern'ın uygulanabileceği genel durum | Çok kullanıcının paylaşılan bir kaynağa erişmesi |
| **Problem** | Çözülmesi gereken ana sorun | Bir sınıftan birden fazla nesne oluşmasını nasıl engelleriz? |
| **Forces** | Dengelenmesi gereken kısıtlar / trade-off'lar | Performance vs memory, flexibility vs simplicity |
| **Solution** | O bağlamda işe yaradığı kanıtlanmış çözüm → "balances the forces" | |
| **Antipatterns** (optional) | İyi görünen ama bu bağlamda başarısız olan kötü çözümler | Singleton yerine global variable kullanmak |
| **Related patterns** (optional) | Benzer problemleri çözen diğer pattern'lar | Singleton ↔ Factory |
| **References** | Pattern'ı ilk geliştiren / ilham veren kişiler | GoF, Lethbridge… |

- Lethbridge'in notasyonu: pattern diyagramlarında sınıf isimleri **«Stereotype»** biçiminde yazılır
  (`«Abstraction»`, `«Occurrence»`, `«Player»`…); bunlar gerçek sınıf isimleri değil, **rol**lerdir. Kendi
  sisteminde bu rollere kendi sınıflarını yerleştirirsin.

| # | Pattern | Tür (GoF sınıflandırmasıyla) | Tek cümlede |
|---|---|---|---|
| 1 | Abstraction–Occurrence | Modelleme (Lethbridge) | Ortak bilgi bir sınıfta, örneklere özgü bilgi diğerinde |
| 2 | General Hierarchy | Modelleme (≈ GoF Composite) | Bazı düğümlerin astı olabilen hiyerarşi |
| 3 | Player–Role | Modelleme | Nesnenin rolünü ayrı sınıfa taşı, rol değişebilsin |
| 4 | Singleton | Creational | Tek instance + global erişim |
| 5 | Observer | Behavioral | Değişince bağımlıları habersizce bilgilendir |
| 6 | Delegation | Temel teknik | İşi başka nesnedeki metoda pasla |
| 7 | Adapter | Structural | Uyumsuz arayüzü beklenene çevir |
| 8 | Façade | Structural | Karmaşık paketin önüne tek basit kapı |
| 9 | Immutable | Lethbridge | Oluştuktan sonra state değişmez |
| 10 | Read-only Interface | Lethbridge | Bazılarına sadece okuma arayüzü ver |
| 11 | Proxy | Structural | Aynı arayüzlü vekil; gerçek nesneyi geç yarat |
| 12 | Factory | Creational (≈ Factory Method) | Framework, bilmediği sınıfı uygulamanın fabrikasıyla yaratır |
| 13 | Strategy | Behavioral | Değiştirilebilir algoritmalar, if/else'siz |

### 7.2 Abstraction–Occurrence Pattern

- **Context**: You have a set of related objects (called **occurrences**). They share common data but also
  have differences.
  - Örn. takvimdeki birçok event: hepsi "Event" ama her birinin tarihi/saati farklı.
- **Problem**: How to represent these sets in a class diagram **without repeating the shared information**?
- **Forces**:
  - Avoid duplicate data,
  - Clearly represent both shared attributes and individual differences.
- **Solution**: `«Abstraction» 1 —— * «Occurrence»`. Ortak bilgi abstraction'da, her örneğe özgü bilgi
  occurrence'ta tutulur.
- Burada **Abstraction → TVSeries**, **Occurrence → Episode**. (Kitaptaki diğer klasik örnek: kütüphanede
  `Title` (kitabın adı, yazarı, ISBN) ↔ `LibraryItem` (rafta duran her bir fiziksel kopya, barkodu).)

![Abstraction–Occurrence: TVSeries 1 — * Episode](../../../SE/fig/dp_abstraction_occurrence.png)

```java
public class TVSeries {
    private String seriesName;
    private String producer;
    private Collection<Episode> episode = new ArrayList<>();

    void addEpisode(Episode episode) {
        this.episode.add(episode);
    }
}

public class Episode {
    private int number;
    private String title;
    private String storySynopsis;
    private TVSeries series;

    public Episode(TVSeries series, int number, String title, String storySynopsis) {
        this.series = series;
        this.number = number;
        this.title = title;
        this.storySynopsis = storySynopsis;
        series.addEpisode(this);   // two-way link: episode kendini dizinin listesine ekler
    }
}
```

> Not: notlardaki kod; koleksiyonun ilklendirilmesi (`= new ArrayList<>()`) eklendi — yoksa
> `addEpisode` `NullPointerException` atar.

Aynı fikir Python'da (çalışan örnek):

```python
from dataclasses import dataclass, field

@dataclass
class TVSeries:                      # «Abstraction»: ortak bilgi tek yerde
    series_name: str
    producer: str
    episodes: list["Episode"] = field(default_factory=list)

@dataclass
class Episode:                       # «Occurrence»: sadece farklı olan bilgi
    series: TVSeries = field(repr=False)
    number: int = 0
    title: str = ""

    def __post_init__(self):
        self.series.episodes.append(self)   # two-way link'i kur

    @property
    def producer(self) -> str:       # ortak bilgi abstraction'dan okunur
        return self.series.producer

got = TVSeries("Game of Thrones", "HBO")
Episode(got, 1, "Winter Is Coming")
Episode(got, 2, "The Kingsroad")
print([e.title for e in got.episodes], got.episodes[1].producer)
# ['Winter Is Coming', 'The Kingsroad'] HBO
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (Python 3.13 ile çalıştırıldı).

- **Antipatterns** (Lethbridge):
  - Tek bir `Episode` sınıfına `seriesName`, `producer` koymak → her bölümde aynı bilgi tekrarlanır.
  - Her dizi için ayrı alt sınıf açmak (`GameOfThronesEpisode extends Episode`) → yeni dizi = yeni sınıf, saçma.

### 7.3 General Hierarchy Pattern

- **Context**: Her objenin 0, 1, 2…n **superior** (üst) veya **subordinate** (ast) nesnesi olabilir.
  Bazılarının astı hiç olamaz — şirketteki intern rolü gibi.
- **Problem**: How do you represent a hierarchy of objects in which **some objects cannot have subordinates**?
- **Forces**:
  - Flexible structure (hiyerarşinin derinliği/şekli serbest olmalı),
  - Enforce constraints (ast alamayan nesneye ast eklenememeli),
  - Must share common attributes and methods (hepsi aynı üst sınıftan).
- **Solution**: `«Node»` abstract üst sınıf; alt sınıfları `«NonSuperiorNode»` (astı olamaz) ve
  `«SuperiorNode»` (astı olabilir). `SuperiorNode` ile `Node` arasında `0..1 — *` association (*supervises*,
  *contains*).

![General Hierarchy: Employee/Manager ve FileSystemItem/Directory](../../../SE/fig/dp_general_hierarchy.png)

- **Sol örnek**: Manager **supervises** Employee. Yani Manager'ın subordinate'ı Secretary veya Technician
  olabilir. Secretary ve Technician'ın astı olamaz; onlar bir şey supervise etmiyorlar.
- **Sağ örnek**: Directory'nin (klasör gibi düşünebiliriz) subordinate'i File → `.jpg`, `.png`, `.pdf`, `.cpp`.
  File'ın astı yok.
- Buradaki ilişkilerde **Manager'ın da Manager'ı olabilir, Directory'nin de Directory'si olabilir** — çünkü
  ilişki `Node` (Employee / FileSystemItem) ile kurulmuş; Manager da bir Employee'dir.
- GoF'taki **Composite** pattern'ın neredeyse aynısıdır (Leaf = NonSuperiorNode, Composite = SuperiorNode).
  Composite ek olarak bir işlemin ağaca **yayılmasını** (propagation, Bölüm 6.5) vurgular:

```python
from __future__ import annotations
from abc import ABC, abstractmethod

class FileSystemItem(ABC):                     # «Node»
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def size(self) -> int: ...

class File(FileSystemItem):                    # «NonSuperiorNode»: astı olamaz
    def __init__(self, name: str, size: int):
        super().__init__(name)
        self._size = size

    def size(self) -> int:
        return self._size

class Directory(FileSystemItem):               # «SuperiorNode»: 0..* ast
    def __init__(self, name: str):
        super().__init__(name)
        self.children: list[FileSystemItem] = []

    def add(self, item: FileSystemItem) -> Directory:
        self.children.append(item)
        return self

    def size(self) -> int:                     # işlem ağaca yayılır (propagation)
        return sum(c.size() for c in self.children)

root = Directory("root").add(File("a.png", 300)).add(
    Directory("src").add(File("main.cpp", 120)).add(File("util.cpp", 80)))
print(root.size())   # 500
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. Composite'in referans anlatımı:
> [Composite — Refactoring.Guru](https://refactoring.guru/design-patterns/composite).

- **Antipattern**: hiyerarşinin her seviyesi için ayrı sınıf (`CEO`, `VP`, `Director`…) ve sabit derinlik
  varsaymak.

### 7.4 The Player–Role Pattern

- **Context**: A **role** = specific behaviour/properties in a context.
  - Örn. bir kişi sınıfta **Student**, işte **Employee** olabilir.
- **Problem**: How to let one object **change roles** or **have multiple roles at the same time**?
- **Forces**:
  - Store role-specific data in separate classes (örn. Graduate rolü vs Part-time rolü),
  - Avoid multiple inheritance,
  - Don't change an object's class when its role changes (Java'da bir nesnenin sınıfı sonradan değişemez).
- **Solution**: `«Player»` sınıfı bir (veya birkaç) `«AbstractRole»`'e association ile bağlanır; somut roller
  `«AbstractRole»`'ün alt sınıflarıdır. Rol değişince player'ın role referansı değişir, player'ın kendisi değil.

![Player–Role: Student, AttendanceRole ve LevelRole](../../../SE/fig/dp_player_role.png)

```java
public abstract class LevelRole {
    public abstract char getPassingGrade();
}
public class GraduateStudent extends LevelRole {
    public char getPassingGrade() { return 'C'; }
}
public class UndergraduateStudent extends LevelRole {
    public char getPassingGrade() { return 'D'; }
}

public abstract class AttendanceRole {
    public abstract int getWeeklyHour();
}
public class FullTimeStudent extends AttendanceRole {
    public int getWeeklyHour() { return 40; }
}
public class PartTimeStudent extends AttendanceRole {
    public int getWeeklyHour() { return 20; }
}

public class Student {
    private AttendanceRole attendance;
    private LevelRole level;

    public void setAttendanceRole(AttendanceRole a) { attendance = a; }
    public void setLevelRole(LevelRole l) { level = l; }
    public char getPassingGrade() { return level.getPassingGrade(); }
    public int getWeeklyHour() { return attendance.getWeeklyHour(); }
}
```

- Burada mesela class'lardan birini silip `Student`'ın içine koyabilirdik (`if (isGraduate) … else …`), ama
  `Student` class'ı çok karmaşık olurdu, object-orientation mantığı giderdi.
- Alternatif "kötü" çözüm: `FullTimeGraduateStudent`, `PartTimeGraduateStudent`… → iki bağımsız boyut
  (2 × 2) için 4 alt sınıf; boyut sayısı arttıkça sınıf patlaması olur ve öğrenci part-time'dan full-time'a
  geçince nesneyi yeniden yaratmak gerekir.

```python
from abc import ABC, abstractmethod

class LevelRole(ABC):
    @abstractmethod
    def passing_grade(self) -> str: ...

class Graduate(LevelRole):
    def passing_grade(self) -> str: return "C"

class Undergraduate(LevelRole):
    def passing_grade(self) -> str: return "D"

class AttendanceRole(ABC):
    @abstractmethod
    def weekly_hours(self) -> int: ...

class FullTime(AttendanceRole):
    def weekly_hours(self) -> int: return 40

class PartTime(AttendanceRole):
    def weekly_hours(self) -> int: return 20

class Student:                                  # «Player»
    def __init__(self, name: str, level: LevelRole, attendance: AttendanceRole):
        self.name, self.level, self.attendance = name, level, attendance

    def passing_grade(self) -> str:             # role'e delege eder
        return self.level.passing_grade()

s = Student("Ayşe", Undergraduate(), FullTime())
print(s.passing_grade(), s.attendance.weekly_hours())   # D 40
s.level, s.attendance = Graduate(), PartTime()          # nesne aynı, rol değişti
print(s.passing_grade(), s.attendance.weekly_hours())   # C 20
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 7.5 Singleton Pattern

- **Context**: You need a class that has **only one instance** (örn. `ConfigManager`, `Logger`,
  `AppSettings`).
- **Problem**: How to ensure only one object is ever created?
- **Forces**:
  - Public constructor → can't prevent multiple objects,
  - The single instance must be **globally accessible**.
- **Solution**:
  - Use a **private constructor**,
  - Hold the instance in a **private static field**,
  - Provide access through a **public static method** (usually `getInstance()`).
- Refactoring.Guru'nun tanımı: "lets you ensure that a class has only one instance" — ve bu instance'a global
  erişim noktası verir ([Singleton — Refactoring.Guru](https://refactoring.guru/design-patterns/singleton)).

**Lazy initialization** — instance is created only when needed:

```java
public class Company {
    private static Company theCompany = null;
    private Company() { }
    public static Company getInstance() {
        if (theCompany == null)
            theCompany = new Company();
        return theCompany;
    }
}
```

**Eager initialization** — instance is created immediately when the class is loaded:

```java
public class Company {
    private static final Company theCompany = new Company();
    private Company() { }
    public static Company getInstance() {
        return theCompany;
    }
}
```

- **Lazy is better when**: object creation is expensive, ya da instance'a hiç ihtiyaç duyulmayabilir.
- Dikkat: yukarıdaki lazy sürüm **thread-safe değildir** — iki thread aynı anda `theCompany == null` görürse
  iki nesne yaratılabilir. Çözümler: metodu `synchronized` yapmak, eager init, ya da *initialization-on-demand
  holder* (iç static sınıf; JVM sınıf yüklemesini zaten thread-safe yapar):

```java
public class Company {
    private Company() { }
    private static class Holder {
        static final Company INSTANCE = new Company();   // Holder ilk erişimde yüklenir
    }
    public static Company getInstance() { return Holder.INSTANCE; }
}
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (bilinen Java idiom'u; Bloch, *Effective
> Java*, Item 83).

**Why not use static methods instead of Singleton?**

- **No polymorphism**: static methods can't be overridden → no subclassing.
- **No remote access**: technologies like Java RMI require instance methods.
- **Less flexible**: if you later drop the singleton idea (örn. ileride iki `Company` gerekirse), static
  tasarım uyum sağlayamaz.

Python'da en yaygın "singleton" aslında **modülün kendisi**dir (modül bir kez import edilir). Standart
kütüphanede de bu fikir var — `logging.getLogger`:

```python
logger = logging.getLogger(__name__)
```

> Kaynak: [logging — Logging facility for Python](https://docs.python.org/3/library/logging.html) — Python 3
> standard library. Doküman: "Multiple calls to getLogger() with the same name will always return a
> reference to the same Logger object."

Sınıfla yapmak istersen (`__new__` ile lazy):

```python
class Company:
    _instance = None

    def __new__(cls):
        if cls._instance is None:               # lazy initialization
            cls._instance = super().__new__(cls)
        return cls._instance

print(Company() is Company())   # True
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 7.6 Observer Pattern

- **Context**: A tight two-way link between classes makes them hard to reuse separately
  (örn. UI → Backend doğrudan bağlı = coupling).
- **Problem**:
  - How can an object send updates to others **without knowing their exact types or classes**?
  - How to reduce coupling between modules?
- **Forces**: maximize flexibility and independence between objects.
- **Solution**: `«Observable»` (subject) bir observer listesi tutar ve değişince hepsine `update()` çağırır;
  `«Observer»` bir arayüz/abstract sınıftır. Observable sadece bu arayüzü bilir, somut sınıfları bilmez.

![Observer: aynı veriyi gösteren üç pencere (tablo, bar, pie) ve tek observable](../../../SE/fig/dp_observer.png)

- Şekil (GoF, 1994): `a = 50%, b = 30%, c = 20%` verisi tek bir **observable**'da; tablo, bar chart ve pie
  chart üç **observer**. Düz ok: *change notification*; kesikli ok: *requests, modification*. Biri veriyi
  değiştirince diğer ikisi de otomatik güncellenir.

```java
// === ABSTRACT OBSERVABLE ===
public abstract class ChartSource {
    // Tüm observer'ların depolandığı liste
    protected Collection<Chart> chart = new ArrayList<>();

    // Observer eklemek için metot
    void addChart(Chart c) {
        chart.add(c);
    }

    // Observer'ları güncelleyen metot
    protected void notifyCharts() {
        for (Iterator<Chart> it = chart.iterator(); it.hasNext();) {
            Chart c = it.next();
            c.update(); // Her bir gözlemciye update çağrısı gönderilir
        }
    }

    // Observer'lara veri sağlayacak metot
    public abstract Data getData();
}

// === ABSTRACT OBSERVER ===
public abstract class Chart {
    // Her chart bağlı olduğu ChartSource'u tutar
    protected ChartSource cs;
    // Gözlemcinin çağrılacak update fonksiyonu
    abstract public void update();
}

public class PieChart extends Chart {
    public PieChart(ChartSource cs) {
        this.cs = cs;
        cs.addChart(this); // PieChart kendini kaynağa observer olarak ekler
    }
    public void update() {
        Data data = cs.getData();
        // Draw a pie chart
    }
}
```

- Bu sürüm **pull** modelidir: `update()` parametresiz gelir, observer veriyi `cs.getData()` ile kendisi çeker.
  **Push** modelinde değişen veri `update(data)` parametresiyle gönderilir.
- Java standart kütüphanesindeki hazır Observer: `java.beans.PropertyChangeSupport` (eski
  `java.util.Observable` Java 9'dan beri deprecated):

```java
public class MyBean {
    private final PropertyChangeSupport pcs = new PropertyChangeSupport(this);

    public void addPropertyChangeListener(PropertyChangeListener listener) {
        this.pcs.addPropertyChangeListener(listener);
    }

    public void removePropertyChangeListener(PropertyChangeListener listener) {
        this.pcs.removePropertyChangeListener(listener);
    }

    private String value;

    public String getValue() {
        return this.value;
    }

    public void setValue(String newValue) {
        String oldValue = this.value;
        this.value = newValue;
        this.pcs.firePropertyChange("value", oldValue, newValue);
    }

    [...]
}
```

> Kaynak: [PropertyChangeSupport (Java SE 21 & JDK 21)](https://docs.oracle.com/en/java/javase/21/docs/api/java.desktop/java/beans/PropertyChangeSupport.html)
> — Java SE 21 API, `java.desktop/java.beans`. (`[...]` dokümanın kendisinde.) Burada `MyBean` observable,
> listener'lar observer; `MyBean` işi `pcs`'ye **delege** ediyor (bkz. 7.7).

Python'da çalışan sürüm (push yerine pull, notlardaki gibi):

```python
from typing import Protocol

class Observer(Protocol):
    def update(self, source: "ChartSource") -> None: ...

class ChartSource:                                   # «Observable»
    def __init__(self) -> None:
        self._observers: list[Observer] = []
        self._data: dict[str, int] = {}

    def attach(self, o: Observer) -> None:
        self._observers.append(o)

    def set_data(self, data: dict[str, int]) -> None:
        self._data = data
        for o in self._observers:                    # kim olduklarını bilmeden haber ver
            o.update(self)

    def get_data(self) -> dict[str, int]:
        return self._data

class PieChart:                                      # «ConcreteObserver»
    def update(self, source: ChartSource) -> None:
        d = source.get_data()
        total = sum(d.values())
        print("pie:", {k: f"{100 * v / total:.0f}%" for k, v in d.items()})

class BarChart:
    def update(self, source: ChartSource) -> None:
        print("bar:", {k: "#" * v for k, v in source.get_data().items()})

src = ChartSource()
src.attach(PieChart())
src.attach(BarChart())
src.set_data({"A": 3, "B": 1})
# pie: {'A': '75%', 'B': '25%'}
# bar: {'A': '###', 'B': '#'}
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. Referans anlatım:
> [Observer — Refactoring.Guru](https://refactoring.guru/design-patterns/observer).

- Observer, MVC'nin (Bölüm 9.6) ve event-driven / publish-subscribe mimarilerin (Bölüm 9.8, 11) temelidir.

### 7.7 Delegation Pattern

- **Context**: A method you need **already exists in another class**, but you can't use inheritance (because
  there is no **is-a** relationship).
- **Problem**: How to reuse that method effectively without subclassing?
- **Forces**: you want to reduce cost by reusing existing logic (ama yanlış inheritance kurmadan).
- **Solution**: `«Delegator»`, `«Delegate»`'e bir association tutar; kendi metodu çağrıldığında işi
  delegate'teki metoda paslar ("ben bilmem, o bilir").

![Delegation: Booking → SpecificFlight → RegularFlight flightNumber()](../../../SE/fig/dp_delegation.png)

- Şekildeki zincir: `Booking.flightNumber()` → `specificFlight.flightNumber()` →
  `regularFlight.flightNumber()`. Uçuş numarası aslında `RegularFlight`'ta tutuluyor (her gün aynı sefer);
  `Booking` ve `SpecificFlight` sadece soruyu iletiyor. (Bu aynı zamanda Abstraction–Occurrence'ın bir
  kullanımı: RegularFlight = abstraction, SpecificFlight = occurrence.)

```python
class RegularFlight:
    def __init__(self, number: str):
        self._number = number

    def flight_number(self) -> str:
        return self._number

class SpecificFlight:
    def __init__(self, regular: RegularFlight, date: str):
        self.regular_flight, self.date = regular, date

    def flight_number(self) -> str:                 # «Delegator»
        return self.regular_flight.flight_number()  # «Delegate»'e paslar

class Booking:
    def __init__(self, flight: SpecificFlight, seat: str):
        self.specific_flight, self.seat = flight, seat

    def flight_number(self) -> str:
        return self.specific_flight.flight_number()

b = Booking(SpecificFlight(RegularFlight("TK1923"), "2025-06-01"), "12A")
print(b.flight_number())   # TK1923
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

- **Antipattern** (Lethbridge): delegasyon yerine **yanlış inheritance**. Klasik gerçek örnek: Java'da
  `java.util.Stack extends Vector` — Stack bir Vector *değildir*, ama inheritance yüzünden
  `stack.add(0, x)` gibi yığın mantığını bozan metotlar da açıkta kalır. Bugün Java dokümanı Stack yerine
  `Deque` arayüzünü önerir ([Stack — Java SE 21](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Stack.html)).
  Doğrusu: `Stack` içinde bir liste tutup `push`/`pop`'u ona delege etmek.
- "Composition over inheritance" (GoF: *favor object composition over class inheritance*) prensibinin en
  basit hali delegation'dır.

### 7.8 Adapter Pattern

- **Context**: You have a class you want to reuse, but its method names **don't match the expected interface**
  (örn. `getSpeed()` vs `speed()`).
- **Problem**: How to use a class **polymorphically**, even though its method signature is incompatible?
- **Forces**:
  - No access to multiple inheritance,
  - Want to reuse logic **without changing the existing class** (çoğu zaman kaynak kodu elimizde değil — 3rd
    party kütüphane).
- **Solution**: `«Adapter»` hiyerarşiye katılır (beklenen arayüzü uygular) ve içinde `«Adaptee»`'yi tutar;
  çağrıları adaptee'nin metoduna çevirerek delege eder.

![Adapter: Torus, TimsTorus.calcVolume()'u Shape3D.volume() olarak sunar](../../../SE/fig/dp_adapter.png)

- Şekil: `Shape3D.volume()` beklenen arayüz; `Sphere` doğrudan uyguluyor. Elimizde hazır bir `TimsTorus`
  sınıfı var ama metodu `calcVolume()`. `Torus` adapter'ı: `volume() { return adaptee.calcVolume(); }`.
- Bunu şöyle düşün: yurt dışında priz adaptörü — cihazı (adaptee) değiştirmiyorsun, araya uyum parçası
  koyuyorsun.

```python
import math
from abc import ABC, abstractmethod

class Shape3D(ABC):                         # client'ın beklediği arayüz
    @abstractmethod
    def volume(self) -> float: ...

class Sphere(Shape3D):
    def __init__(self, r: float):
        self.r = r

    def volume(self) -> float:
        return 4 / 3 * math.pi * self.r ** 3

class TimsTorus:                            # «Adaptee»: değiştiremediğimiz hazır sınıf
    def __init__(self, R: float, r: float):
        self.R, self.r = R, r

    def calc_volume(self) -> float:         # isim uyuşmuyor!
        return 2 * math.pi ** 2 * self.R * self.r ** 2

class Torus(Shape3D):                       # «Adapter»
    def __init__(self, R: float, r: float):
        self.adaptee = TimsTorus(R, r)

    def volume(self) -> float:
        return self.adaptee.calc_volume()

for s in (Sphere(1), Torus(2, 1)):          # polymorphic kullanım
    print(type(s).__name__, round(s.volume(), 2))
# Sphere 4.19
# Torus 39.48
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. Formüller: küre $V = \frac{4}{3}\pi r^3$,
> torus $V = 2\pi^2 R r^2$ ($R$: merkezden tüp merkezine uzaklık, $r$: tüp yarıçapı).

- JDK'daki adapter örnekleri: `Arrays.asList` ("Returns a fixed-size list backed by the specified array" —
  diziyi `List` arayüzüyle sunar), `InputStreamReader` (byte stream → character stream)
  ([Arrays — Java SE 21](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Arrays.html)).
- Referans: [Adapter — Refactoring.Guru](https://refactoring.guru/design-patterns/adapter).

### 7.9 Façade Pattern

- **Context**: You have a complex system with **many classes/packages**.
- **Problem**: How to make this system easier to use and understand for other developers or systems?
- **Forces**:
  - Too many classes to deal with,
  - Direct calls → every class depends on every detail,
  - Hard to maintain/change.
- **Solution**: Paketin önüne tek bir `«Facade»` sınıfı koy; dışarıdakiler sadece onunla konuşur, o da
  içerideki `«PackageClass1..n»`'leri çağırır.

![Façade: tek «Facade», arkasında birden çok «PackageClass»](../../../SE/fig/dp_facade.png)

```java
public class Computer {
    private CPU cpu = new CPU();
    private Memory memory = new Memory();
    private HardDrive hardDrive = new HardDrive();

    public void startComputer() {
        cpu.freeze();
        memory.load(BOOT_ADDRESS, hardDrive.read(BOOT_SECTOR, SECTOR_SIZE));
        cpu.jump(BOOT_ADDRESS);
        cpu.execute();
    }
}
```

- Böyle mesela bilgisayarı başlatmak zordu (CPU'yu dondur, diskten boot sektörünü oku, belleğe yükle,
  adrese atla, çalıştır); şimdi sadece `startComputer` komutuyla başlatabilirsin.
- Burada **Computer = Façade class**; **CPU, Memory, HardDrive = package classes**.
- Lethbridge'in örneği: havayolu sisteminde `Airline` sınıfı, `RegularFlight`, `Person`… paketinin façade'ı;
  dışarıdan `findFlight()`, `makeBooking()` çağrılır.

```python
class CPU:
    def freeze(self): print("cpu: freeze")
    def jump(self, addr): print(f"cpu: jump {addr:#x}")
    def execute(self): print("cpu: execute")

class HardDrive:
    def read(self, sector, size): return b"\x90" * size

class Memory:
    def load(self, addr, data): print(f"mem: load {len(data)} bytes at {addr:#x}")

class Computer:                                   # «Facade»
    BOOT_ADDRESS, BOOT_SECTOR, SECTOR_SIZE = 0x7C00, 0, 512

    def __init__(self):
        self.cpu, self.memory, self.hard_drive = CPU(), Memory(), HardDrive()

    def start(self):                              # tek çağrı, karmaşa içeride
        self.cpu.freeze()
        self.memory.load(self.BOOT_ADDRESS,
                         self.hard_drive.read(self.BOOT_SECTOR, self.SECTOR_SIZE))
        self.cpu.jump(self.BOOT_ADDRESS)
        self.cpu.execute()

Computer().start()
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. Referans:
> [Facade — Refactoring.Guru](https://refactoring.guru/design-patterns/facade).

- Façade vs Adapter: Adapter **var olan bir arayüze uydurur** (tek sınıf), Façade **yeni, daha basit bir
  arayüz yaratır** (bütün bir paket için).

### 7.10 Immutable Pattern

- **Context**: An object whose **state never changes after it's created** (örn. `String`, `Point`, para
  miktarı).
- **Problem**: How to prevent any modifications after construction?
- **Forces / Solution** (Lethbridge):
  - **No setter methods** — değerler sadece constructor'da atanır,
  - **No side-effects** (yan etkili metot yok) — "değiştiren" her metot bunun yerine **yeni bir nesne**
    döndürür,
  - **No way to expose internal state** — içerideki mutable nesnelerin (liste vb.) referansı dışarı
    verilmez (gerekirse kopyası verilir).
- Faydası: thread-safe (kilitsiz paylaşılabilir), cache'lenebilir, `HashMap` key'i olarak güvenli.

Java'da en kısa yol **record** (Java 16+):

```java
record Rectangle(double length, double width) { }
```

> Kaynak: [Record Classes — Java Language Updates (Java SE 21)](https://docs.oracle.com/en/java/javase/21/language/records.html)
> — doküman: her component için "A private final field" üretilir; setter yoktur.

Python'da `@dataclass(frozen=True)`:

```python
import dataclasses
from dataclasses import dataclass

@dataclass(frozen=True)
class Point:
    x: float
    y: float

    def moved(self, dx: float, dy: float) -> "Point":   # değiştirme yok, yeni nesne
        return Point(self.x + dx, self.y + dy)

p = Point(1, 2)
q = p.moved(3, 0)
print(p, q)               # Point(x=1, y=2) Point(x=4, y=2)
try:
    p.x = 10
except dataclasses.FrozenInstanceError as e:
    print("FrozenInstanceError:", e)   # cannot assign to field 'x'
```

> Not: örnek açıklama amaçlı yazıldı; davranış [dataclasses — Frozen instances](https://docs.python.org/3/library/dataclasses.html#frozen-instances)
> bölümüne dayanıyor. Doküman açıkça uyarır: Python'da gerçekten immutable nesne yaratmak mümkün değildir,
> `frozen=True` immutability'yi **taklit eder** (`__setattr__`/`__delattr__` `FrozenInstanceError` atar).

### 7.11 The Read-only Interface Pattern

- **Context**: You have a class (örn. `User`) that contains sensitive or critical data.
  - Some classes (örn. `UserService`) should be able to **modify** it.
  - Others (örn. UI, ExternalAPI) should be able to **read only**.
- **Problem**: How can you selectively allow access so that some classes can both read and write, others can
  only read — when access modifiers (`public`, `private`) are not enough?
- **Forces**:
  - `public` exposes both getter and setter,
  - You want to avoid accidental mutation,
  - You want a class to appear **immutable in some contexts, mutable in others**.
- **Solution**: Sadece okuma metotlarını içeren bir `«ReadOnlyInterface»` tanımla; `«Mutator»` sınıf onu
  implement eder (setter'lar da onda). Yetkisiz sınıflar (`«UnprivilegedClass»`) nesneyi **sadece interface
  tipiyle** görür.

![Read-only Interface: «interface» Person.getName() ve MutablePerson](../../../SE/fig/dp_readonly_interface.png)

- Şekil: `«interface» Person` sadece `getName()` içeriyor; `MutablePerson` (`firstName`, `lastName`,
  `setFirstName()`, `setLastName()`, `getName()`) onu implement ediyor. UI'a `Person` tipinde referans
  verilirse setter'ları göremez.
- Java standart kütüphanesindeki benzeri: `Collections.unmodifiableList(list)` —
  "Returns an unmodifiable view of the specified list"; değiştirme denemesi `UnsupportedOperationException`
  atar ([Collections — Java SE 21](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Collections.html)).
  Yani orijinal listeyi tutan sınıf yazabilir, view'ı alan sadece okuyabilir.

```python
from typing import Protocol

class Person(Protocol):                       # «ReadOnlyInterface»
    def get_name(self) -> str: ...

class MutablePerson:                          # «Mutator»
    def __init__(self, first: str, last: str):
        self._first, self._last = first, last

    def set_first_name(self, v: str) -> None: self._first = v
    def set_last_name(self, v: str) -> None: self._last = v
    def get_name(self) -> str: return f"{self._first} {self._last}"

def render_badge(p: Person) -> str:           # «UnprivilegedClass»: sadece okur
    return f"[{p.get_name()}]"

class UserService:                            # yetkili sınıf: yazabilir
    def rename(self, p: MutablePerson, last: str) -> None:
        p.set_last_name(last)

u = MutablePerson("Ada", "Byron")
UserService().rename(u, "Lovelace")
print(render_badge(u))   # [Ada Lovelace]
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. Python'da koruma derleme zamanında değil,
> type checker (mypy/pyright) seviyesindedir: `render_badge` içinde `p.set_last_name(...)` yazarsan mypy hata
> verir, ama runtime engellemez.

- **Antipattern**: setter'ları public bırakıp "lütfen UI'dan çağırmayın" diye yorum yazmak.

### 7.12 The Proxy Pattern

- **Context**: Some objects are **expensive to create** (örn. huge images, large database records).
- **Problem**:
  - How can we use an object without creating it immediately?
  - We want the app to behave as if the object exists, but **delay its actual creation**.
- **Forces**:
  - We want to save memory and time,
  - We want to hide when the real object is loaded,
  - We want to use **the same interface** for proxy and real object.
- **Solution**: Use a **proxy class** that stands in for the real object. It implements the same interface,
  but only creates the real object when it is first needed (**lazy load**). Then, it forwards all method
  calls to the real object.

![Proxy: ListProxy ve PersistentList, ikisi de «interface» List](../../../SE/fig/dp_proxy.png)

- Şekil: `ListProxy` ve `PersistentList` ikisi de `List` arayüzünü implement ediyor; `ListProxy 0..1 → 0..1
  PersistentList`. Not: *"The list elements will be loaded into local memory only when needed."*
- Proxy türleri (GoF): **virtual proxy** (lazy load — bizim örnek), **remote proxy** (uzak nesneyi yerelmiş
  gibi gösterir: RMI/gRPC stub), **protection proxy** (erişim kontrolü), **caching proxy**.

```python
from abc import ABC, abstractmethod

class Image(ABC):                              # ortak arayüz
    @abstractmethod
    def show(self) -> str: ...

class HeavyImage(Image):                       # «HeavyWeight»: yaratması pahalı
    def __init__(self, path: str):
        print(f"  (loading {path} from disk...)")
        self.path = path

    def show(self) -> str:
        return f"showing {self.path}"

class ImageProxy(Image):                       # «Proxy»: aynı arayüz, lazy load
    def __init__(self, path: str):
        self.path = path
        self._real: HeavyImage | None = None

    def show(self) -> str:
        if self._real is None:                 # ilk ihtiyaçta yarat
            self._real = HeavyImage(self.path)
        return self._real.show()               # çağrıyı ilet

gallery = [ImageProxy(f"img{i}.png") for i in range(3)]   # hiçbiri yüklenmedi
print(gallery[1].show())   #   (loading img1.png from disk...)  showing img1.png
print(gallery[1].show())   # showing img1.png  -> ikinci kez yükleme yok
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

- Java'da çalışma zamanında proxy üretmek için `java.lang.reflect.Proxy` ("provides static methods for
  creating objects that act like instances of interfaces but allow for customized method invocation"):

```java
     InvocationHandler handler = new MyInvocationHandler(...);
     Foo f = (Foo) Proxy.newProxyInstance(Foo.class.getClassLoader(),
                                          new Class<?>[] { Foo.class },
                                          handler);
```

> Kaynak: [Proxy (Java SE 21 & JDK 21)](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/reflect/Proxy.html)
> — Java SE 21 API, `java.base/java.lang.reflect`. Spring AOP ve Hibernate'in lazy-loading entity'leri bu
> mekanizmayla (veya bytecode üreten kütüphanelerle) proxy oluşturur.

- Python'da tek bir pahalı attribute için hazır lazy-load: `functools.cached_property`:

```python
class DataSet:

    def __init__(self, sequence_of_numbers):
        self._data = tuple(sequence_of_numbers)

    @cached_property
    def stdev(self):
        return statistics.stdev(self._data)
```

> Kaynak: [functools.cached_property](https://docs.python.org/3/library/functools.html#functools.cached_property)
> — Python 3 standard library ("computed once and then cached as a normal attribute").

### 7.13 The Factory Pattern

- **Context**: A **framework** needs to create objects, but their exact type depends on the **app**
  (örn. GUI vs Game).
- **Problem**: How can the framework create app-specific objects **without knowing them in advance**?
- **Forces**:
  - Framework must stay reusable and generic,
  - Object creation must be extensible and flexible.
- **Solution**:
  - Define a **factory interface** in the framework,
  - Let the app provide **its own factory class**,
  - The framework calls the factory to create subclasses it doesn't know.

![Factory: framework'te MediaFileManager/MediaFactory, uygulamada XYZImageFactory](../../../SE/fig/dp_factory.png)

- Şekil: kesikli çizginin üstü **framework**, altı **application**. `MediaFileManager` `«interface»
  MediaFactory.createMedia(filename)`'i çağırır; uygulama `XYZImageFactory`'yi yazar, o da `XYZImage`
  (bir `MediaFile`) yaratır. Framework `XYZImage`'ı hiç bilmez.
- GoF'taki karşılıkları: **Factory Method** (yaratma metodu alt sınıfta override edilir) ve **Abstract
  Factory** (ilişkili nesne ailesini yaratan fabrika nesnesi). Lethbridge'in buradaki hali fabrika nesnesi
  enjekte edildiği için Abstract Factory'ye daha yakındır.

```python
from abc import ABC, abstractmethod

# ---------- framework ----------
class MediaFile(ABC):
    def __init__(self, filename: str):
        self.filename = filename

    @abstractmethod
    def open(self) -> str: ...

class MediaFactory(ABC):                        # «interface» Factory
    @abstractmethod
    def create_media(self, filename: str) -> MediaFile: ...

class MediaFileManager:                         # framework kodu: somut sınıfı bilmez
    def __init__(self) -> None:
        self.factory: MediaFactory | None = None
        self.files: list[MediaFile] = []

    def set_media_factory(self, f: MediaFactory) -> None:
        self.factory = f

    def import_file(self, filename: str) -> MediaFile:
        m = self.factory.create_media(filename)
        self.files.append(m)
        return m

# ---------- application ----------
class XYZImage(MediaFile):
    def open(self) -> str:
        return f"XYZ viewer -> {self.filename}"

class XYZImageFactory(MediaFactory):
    def create_media(self, filename: str) -> MediaFile:
        return XYZImage(filename)

mgr = MediaFileManager()
mgr.set_media_factory(XYZImageFactory())
print(mgr.import_file("cat.xyz").open())   # XYZ viewer -> cat.xyz
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. Referanslar:
> [Factory Method — Refactoring.Guru](https://refactoring.guru/design-patterns/factory-method),
> [Abstract Factory — Refactoring.Guru](https://refactoring.guru/design-patterns/abstract-factory).

- Gerçek hayattan: JDBC `DriverManager.getConnection(url)` — framework (JDBC) hangi veritabanı sürücüsünün
  `Connection` sınıfını yaratacağını bilmez; sürücü (PostgreSQL, MySQL) kendi implementasyonunu sağlar.

### 7.14 The Strategy Pattern

- **Context**: You have multiple related algorithms (örn. sorting, payment, compression), and you want to
  **choose one dynamically**.
- **Problem**: How to design code that supports **interchangeable algorithms without changing the client
  code**?
- **Forces**:
  - You want flexibility to switch behaviours at **runtime**,
  - You want to avoid `if-else` or `switch` in the client,
  - You want to isolate how policies work.
- **Solution**:
  - Define a **Strategy interface**,
  - Implement each algorithm in a **separate class**,
  - Let the **context class** use a strategy instance to delegate work.

![Strategy: Sale ve ISalePricingStrategy hiyerarşisi (Larman)](../../../SE/fig/dp_strategy.png)

- Şekil (Larman, *Applying UML and Patterns*, Ch. 26): `Sale.getTotal()` işi
  `«interface» ISalePricingStrategy.getTotal(Sale)`'e delege eder. Somut stratejiler:
  - `PercentageDiscountPricingStrategy` (`percentage`) → `return sale.getPreDiscountTotal() * percentage`,
  - `AbsoluteDiscountOverThresholdPricingStrategy` (`discount`, `threshold`),
  - `CompositePricingStrategy` (abstract; `add(ISalePricingStrategy)`) ve alt sınıfları
    `CompositeBestForCustomerPricingStrategy`, `CompositeBestForStorePricingStrategy` — burada Strategy ile
    **Composite** birleşmiş: birden çok indirimden müşteri/mağaza için en iyisini seç.

```python
from abc import ABC, abstractmethod
from decimal import Decimal

class Sale:
    def __init__(self, pre_discount_total: Decimal, strategy: "PricingStrategy"):
        self.pre_discount_total = pre_discount_total
        self.strategy = strategy                       # runtime'da değiştirilebilir

    def get_total(self) -> Decimal:
        return self.strategy.get_total(self)           # işi strategy'ye delege et

class PricingStrategy(ABC):                            # «interface» ISalePricingStrategy
    @abstractmethod
    def get_total(self, sale: Sale) -> Decimal: ...

class PercentageDiscount(PricingStrategy):
    def __init__(self, percentage: Decimal):
        self.percentage = percentage

    def get_total(self, sale: Sale) -> Decimal:
        return sale.pre_discount_total * self.percentage

class AbsoluteDiscountOverThreshold(PricingStrategy):
    def __init__(self, discount: Decimal, threshold: Decimal):
        self.discount, self.threshold = discount, threshold

    def get_total(self, sale: Sale) -> Decimal:
        t = sale.pre_discount_total
        return t - self.discount if t > self.threshold else t

class CompositeBestForCustomer(PricingStrategy):       # Composite + Strategy
    def __init__(self, *strategies: PricingStrategy):
        self.strategies = list(strategies)

    def get_total(self, sale: Sale) -> Decimal:
        return min(s.get_total(sale) for s in self.strategies)

sale = Sale(Decimal("500"), PercentageDiscount(Decimal("0.85")))
print(sale.get_total())        # 425.00
sale.strategy = CompositeBestForCustomer(
    PercentageDiscount(Decimal("0.85")),
    AbsoluteDiscountOverThreshold(Decimal("100"), Decimal("400")))
print(sale.get_total())        # 400
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (şekildeki tasarımın Python'a çevrilmiş
> hali). Referans: [Strategy — Refactoring.Guru](https://refactoring.guru/design-patterns/strategy).

- Dilin içine gömülü Strategy: Python'da `sorted(..., key=...)` — sıralama algoritması sabit, karşılaştırma
  politikası parametre olarak verilen fonksiyon:

```python
>>> sorted("This is a test string from Andrew".split(), key=str.casefold)
['a', 'Andrew', 'from', 'is', 'string', 'test', 'This']
```

```python
>>> student_tuples = [
...     ('john', 'A', 15),
...     ('jane', 'B', 12),
...     ('dave', 'B', 10),
... ]
>>> sorted(student_tuples, key=lambda student: student[2])   # sort by age
[('dave', 'B', 10), ('jane', 'B', 12), ('john', 'A', 15)]
```

> Kaynak: [Sorting Techniques — Key Functions](https://docs.python.org/3/howto/sorting.html) — Python 3
> HOWTO. Java karşılığı: `list.sort(Comparator.comparing(Student::age))` — `Comparator` bir strategy
> arayüzüdür.

### 7.15 Pattern'ları Ne Zaman (Değil) Kullanmalı

Design patterns:

- **should not be applied blindly** → kalıp gibi ezber yapma, körü körüne uygulama,
- **understand the underlying forces** → arkadaki tasarım nedenlerini, gerilimi, dengelenmesi gereken şeyleri
  iyi analiz et,
- **design decision must be justified** → her karar gerekçeli olmalı,
- **developing patterns is hard** → iyi desen üretmek zordur,
- **peer review & iteration** → gözden geçirme ve tekrar tekrar iyileştirme gerekir.

Otherwise, it can lead to **overengineering**, wrong abstractions, rigid and bloated code (esnek olmayan ve
şişmiş kod), and systems that are harder to understand and maintain.

- Örnek: tek bir ödeme yöntemi varken `PaymentStrategyFactoryProvider` yazmak. YAGNI ("You Aren't Gonna Need
  It") — ihtiyaç gerçekten çıkınca refactor et (Bölüm 3.6).

### Sık yapılan hatalar / sınav tuzakları

- **Adapter vs Façade vs Proxy**: hepsi "araya bir sınıf koyar" ama — Adapter **farklı** arayüzü **beklenene**
  çevirir; Façade **çok sınıfa tek basit** arayüz verir; Proxy **aynı** arayüzü korur, erişimi/yaratmayı
  kontrol eder.
- **Strategy vs Player–Role**: ikisi de "davranışı ayrı nesneye koy, delege et". Strategy algoritma seçimidir;
  Player–Role nesnenin **rolü/verisi**dir (role-specific data tutar).
- **Delegation ≠ inheritance**: is-a yoksa extends etme (Stack extends Vector antipattern'ı).
- Lazy Singleton'ın **thread-safe olmadığı**; static metotların neden Singleton'ın yerini tutmadığı
  (polymorphism, RMI, esneklik) sınavda sorulur.
- **Immutable** ≠ sadece `final` field: içerideki mutable listeyi dışarı verirsen nesne hâlâ değiştirilebilir.
- Abstraction–Occurrence'da multiplicity `1 — *` (abstraction tarafı 1); occurrence'a ortak bilgiyi kopyalamak
  antipattern'dır.
- General Hierarchy'de association **Node** ile **SuperiorNode** arasında kurulur (subordinate tarafı `*`,
  superior tarafı `0..1`) — böylece Manager'ın Manager'ı olabilir.
- Pattern tanımındaki parçalar: **Context, Problem, Forces, Solution** (+ Antipatterns, Related, References).

### Endüstride

- **Spring**: bean'ler varsayılan olarak singleton scope'tadır (container başına tek instance — klasik
  `getInstance()` gerekmez); AOP/`@Transactional` proxy ile çalışır; `ApplicationEventPublisher` observer'dır.
- **Django/SQLAlchemy/Hibernate**: lazy-loaded ilişkiler proxy'dir (`user.orders` ilk erişimde sorgu atar →
  N+1 problemi buradan doğar).
- **Data engineering**: Airflow operator'ları ve `hooks` adapter'dır (her dış sistemi ortak arayüze uydurur);
  pandas/Spark'ta `read_csv`/`read_parquet` façade gibi davranır; Kafka consumer'ları publish-subscribe ile
  observer fikrinin dağıtık halidir.
- **Immutable** veri: Spark DataFrame'leri ve Python `frozen` dataclass'lar config/DTO için standart;
  paralel işlemde kilit ihtiyacını ortadan kaldırır.
- Strategy: ödeme sağlayıcıları (Stripe/PayPal), sıkıştırma (`gzip`/`zstd`), retry/backoff politikaları.

### Pratik

1. Bir kütüphanede "Harry Potter 1" kitabının 5 fiziksel kopyası var. Hangi pattern? Hangi sınıf abstraction?
   — *Cevap*: Abstraction–Occurrence; `Title` (isim, yazar, ISBN) abstraction, `LibraryItem` (barkod, raf)
   occurrence; `Title 1 — * LibraryItem`.
2. Bir çalışan hem "Proje Yöneticisi" hem "Mentor" olabiliyor ve rolleri yıl içinde değişiyor. Inheritance
   neden kötü? — *Cevap*: Çoklu kalıtım yok, nesnenin sınıfı değiştirilemez, kombinasyon başına sınıf
   patlaması; Player–Role kullan.
3. Elinde `getSpeed()` metodu olan bir 3rd party `Car` sınıfı var; sistemin `Vehicle.speed()` bekliyor. —
   *Cevap*: Adapter (`CarAdapter implements Vehicle`, `speed() { return car.getSpeed(); }`).
4. Lazy Singleton'ı çok thread'li bir web sunucusunda kullanırsan ne olabilir? — *Cevap*: Race condition ile
   iki instance; eager init / holder idiom / `synchronized`.
5. 20 sınıflı bir ödeme altyapısını başka takım kullanacak; her şeyi görmelerini istemiyorsun. — *Cevap*:
   Façade (`PaymentService.pay(order)`).

### Kaynaklar

- Lethbridge, T. C. & Laganière, R. (2005). *Object-Oriented Software Engineering: Practical Software
  Development using UML and Java*, 2nd ed., McGraw-Hill, Chapter 6 (Using Design Patterns).
  [Kitap sitesi](https://www.site.uottawa.ca/school/research/lloseng/)
- Gamma, E., Helm, R., Johnson, R. & Vlissides, J. (1994). *Design Patterns: Elements of Reusable
  Object-Oriented Software*. Addison-Wesley ("Gang of Four", GoF).
- Larman, C. (2004). *Applying UML and Patterns*, 3rd ed., Prentice Hall — Strategy/Composite pricing örneği.
- Bloch, J. (2018). *Effective Java*, 3rd ed., Addison-Wesley — Item 3 (singleton), Item 17 (immutability),
  Item 83 (lazy initialization).
- [Refactoring.Guru — Design Patterns catalog](https://refactoring.guru/design-patterns/catalog)
- Java SE 21 API: [PropertyChangeSupport](https://docs.oracle.com/en/java/javase/21/docs/api/java.desktop/java/beans/PropertyChangeSupport.html),
  [java.lang.reflect.Proxy](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/reflect/Proxy.html),
  [Collections](https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/Collections.html),
  [Record Classes](https://docs.oracle.com/en/java/javase/21/language/records.html)
- Python 3: [dataclasses](https://docs.python.org/3/library/dataclasses.html),
  [functools](https://docs.python.org/3/library/functools.html),
  [logging](https://docs.python.org/3/library/logging.html),
  [Sorting HOWTO](https://docs.python.org/3/howto/sorting.html),
  [abc](https://docs.python.org/3/library/abc.html)
