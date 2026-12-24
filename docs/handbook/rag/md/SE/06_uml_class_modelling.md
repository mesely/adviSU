---
course: SE
course_title: "Software Engineering (CS 308)"
title: "6 — Modelling with Classes (UML)"
language: tr
source: SE/06_uml_class_modelling.md
covers:
  - "UML nedir, nereden çıktı; diyagram türleri; extension mechanisms (stereotype, tagged value, constraint)"
  - "Class diagram notasyonu: attribute, operation, visibility, interface, abstract class"
  - "Association'lar: isim, rol, multiplicity, yön, association class, reflexive association"
  - "Generalization, aggregation, composition, propagation, notlar ve OCL"
  - "Genealogy örneği, UML'den Java'ya, domain model türleri ve sınıf/ilişki/sorumluluk bulma süreci"
sections:
  - {line: 41, title: "6.1 UML Nedir?"}
  - {line: 91, title: "6.2 Class Diagrams"}
  - {line: 221, title: "6.3 Associations"}
  - {line: 307, title: "6.4 Generalization (Inheritance)"}
  - {line: 347, title: "6.5 Aggregation, Composition, Propagation"}
  - {line: 486, title: "6.6 Notes ve OCL"}
  - {line: 515, title: "6.7 Örnek: Genealogy (Soy Ağacı) Sistemi — Parent/Child ve Union"}
  - {line: 542, title: "6.8 UML'i Java'da Implement Etmek"}
  - {line: 621, title: "6.9 Exploratory Domain Model, System Domain Model, System Model"}
  - {line: 653, title: "6.10 Suggested Sequence of Activities (Modelleme Süreci)"}
  - {line: 742, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 756, title: "Endüstride"}
  - {line: 767, title: "Kaynaklar"}
---

## 6 — Modelling with Classes (UML)

**Bu bölümde:**

- UML nedir, nereden çıktı; diyagram türleri; extension mechanisms (stereotype, tagged value, constraint)
- Class diagram notasyonu: attribute, operation, visibility, interface, abstract class
- Association'lar: isim, rol, multiplicity, yön, association class, reflexive association
- Generalization, aggregation, composition, propagation, notlar ve OCL
- Genealogy örneği, UML'den Java'ya, domain model türleri ve sınıf/ilişki/sorumluluk bulma süreci

Lethbridge & Laganière, Chapter 5 (*Modelling with Classes*). Şekiller kitaptan ve ders slaytlarından.

### 6.1 UML Nedir?

- **Unified Modelling Language (UML)** is a standard graphical language for modelling object-oriented software.
- Nesne yönelimli programlama yaygınlaşınca karışıklık çıktı: herkes kendi notasyonunu kullanıyordu. **Rumbaugh**
  (OMT), **Booch** (Booch method) ve **Jacobson** (OOSE/use case) yöntemlerini birleştirdi ("Three Amigos").
- 1997'de **Object Management Group (OMG)** UML'i standart olarak kabul etti (UML 1.1, Kasım 1997). Güncel sürüm
  UML 2.5.1 (2017).
- Kısaca: UML, nesnelerin **state**'ini (attribute'lar) ve **behaviour**'ını (metotlar — o nesnenin ne iş
  yaptığı) anlatan, sistemi açıklamaya yarayan bir araçtır. Class kutusunda en üstte class adı, sonra
  attribute'lar, sonra metotlar yer alır.

**UML diyagramları**

| Diyagram | Ne gösterir | Soru |
|---|---|---|
| **Class diagrams** | Sınıflar ve aralarındaki ilişkiler (inheritance, aggregation, dependency…) | Sistemde ne var, ne neyle bağlantılı? |
| **Interaction diagrams** (sequence, communication) | Nesnelerin birbiriyle nasıl mesajlaştığı; behavioural modelling | Kim kime, hangi sırayla ne mesaj gönderiyor? |
| **State diagrams** | Bir nesnenin/sistemin durumları ve durumlar arası geçişler | Nesne hangi durumlardan geçer? |
| **Activity diagrams** | İş akışı, koşullar, kararlar, paralel adımlar | İş nasıl akar? |
| **Component diagrams** | Mantıksal mimari: hangi modüller var, nasıl bağlılar | Yazılım hangi parçalardan oluşur? |
| **Deployment diagrams** | Fiziksel mimari: modüller nerede (hangi sunucu/cihazda) koşuyor | Ne nerede çalışıyor? |

**UML features**

- **Detailed semantics**: UML'deki her şekil (class, association, aggregation…) belirli kurallarla tanımlıdır.
- **Extension mechanisms**: UML'i özelleştirmeyi sağlar; 3 temel mekanizma:
  - **Stereotype**: bir UML öğesini belirli bir amaca göre etiketler: «controller», «entity», «interface».
    Class'ın üstüne «interface» yazarsan onun bir arayüz olduğunu belirtmiş olursun.
  - **Tagged value**: öğeye fazladan bilgi ekler: `{version = 1.2, author = Selman}`.
  - **Constraint**: sistem için bir kural tanımlar, `{}` içinde yazılır: `{balance >= 0}` → hesap bakiyesi
    negatife inemez.
- **Associated textual language**: **Object Constraint Language (OCL)** bu tür kuralları formal yazmak için
  kullanılır.
- Amaç: tasarımı görsel, anlaşılır ve tutarlı ifade etmek.
- Not: **UML bir methodology (geliştirme yöntemi) değil**, tasarımı modellemek için standart bir **dildir**.

**What constitutes a good model?**

- **Use a standard notation**: herkesin anlayabileceği ortak dil (UML sembolleri).
- **Understandable by clients and users**: teknik olmayanlar da okuyabilmeli.
- **Lead software engineers to insights**: sistem hakkında yeni farkındalık yaratmalı, tasarım kararlarını
  yönlendirmeli.
- **Provide abstraction**: gereksiz detayı gizleyip önemli yapıyı öne çıkarmalı.

**Models are used:**

- Tasarımın yaratılmasına yardım etmek için,
- Tasarımın analizi ve gözden geçirilmesi (review) için,
- Sistemi tanımlayan temel dokümantasyon olarak.

### 6.2 Class Diagrams

- **Class**: dikdörtgen kutu, en üstte sınıfın adı. Örnek: `Rectangle`.
- **Attributes**: sınıfın veri üyeleri. Örnek: `- height: int`, `- width: int`.
- **Operations**: sınıfın işlevleri. Örnek: `+ getArea(): int`, `+ resize(int, int)`.
- **Visibility (erişim belirleyiciler)**:

| Sembol | Anlam |
|---|---|
| `+` | public — her yerden erişilir |
| `-` | private — sadece sınıf içinden |
| `#` | protected — sınıf ve alt sınıflar |
| `~` | package — aynı paket içinden |

- **Operation signature**: fonksiyon adı, parametre adları ve türleri, dönüş türü.
  Format: `operationName(parameterName: parameterType, ...): returnType`

Örnek (öğrencinin notundaki kutu):

| BankAccount |
|---|
| `- balance: double` |
| `+ deposit(amount: double): void`<br>`+ withdraw(amount: double): void`<br>`+ getBalance(): double` |

Aynı sınıf diyagramını metinden çizmek (Mermaid):

```text
---
title: Animal example
---
classDiagram
    note "From Duck till Zebra"
    Animal <|-- Duck
    note for Duck "can fly<br>can swim<br>can dive<br>can help in debugging"
    Animal <|-- Fish
    Animal <|-- Zebra
    Animal : +int age
    Animal : +String gender
    Animal: +isMammal()
    Animal: +mate()
    class Duck{
        +String beakColor
        +swim()
        +quack()
    }
    class Fish{
        -int sizeInFeet
        -canEat()
    }
    class Zebra{
        +bool is_wild
        +run()
    }
```

> Kaynak: [Class diagrams — Mermaid](https://mermaid.js.org/syntax/classDiagram.html) — Mermaid documentation.

#### a) Stereotypes

- « » içinde yazılan kelime/ifadeye **stereotype** denir; UML'i genişletme mekanizmalarından biri.
  - Class adının üstüne yazılırsa: bu sınıf belirli kurallara uyan özel bir sınıftır («interface», «entity»).
  - Association üstünde kullanılırsa: bu ilişki özel kurallara uyan bir ilişkidir.
- Genelde yapılandırılmış/özelleştirilmiş sınıfları ya da ilişkileri belirtmek için kullanılır.

#### b) Interface

![«interface» Transaction ve onu implement eden sınıf](../../../SE/fig/uml_interface_transaction.png)

- **Interface**, bir sınıfın hangi metotları uygulaması gerektiğini belirten bir şablondur (sadece imzalar,
  gövde yok). UML'de **«interface»** stereotipiyle (ya da "lollipop" daire sembolüyle) gösterilir.
- Örnek: `Transaction` interface'i, içinde `execute()` metodu tanımlı. Java'da:

```java
public interface Transaction {
    public void execute();
}
```

- Bu interface'i başka bir sınıf **implements** ederek `execute()` metodunu doldurur. UML'de bu ilişki kesikli
  çizgi + içi boş üçgen uçlu okla (realization) gösterilir.
- **Neden interface'e ihtiyacımız var?** Farklı sınıflara ortak bir "sözleşme" vermek ve kodu somut sınıfa değil
  sözleşmeye bağlamak için (polymorphism, gevşek bağlılık, test'te mock). Java'da çoklu kalıtım yok; bir sınıf
  birden fazla interface implement edebilir.

#### c) Abstract Class ve Abstract Method

![Abstract Shape sınıfı ve alt sınıfı](../../../SE/fig/uml_abstract_shape.png)

- **Abstract class** nesne olarak oluşturulamaz (instantiate edilemez) ama başka sınıflar tarafından miras
  alınabilir. İçinde gövdesiz (abstract) metotlar tanımlanabilir. Alt sınıf bu metotları **override** ederek
  kendi davranışını yazar.
- Amaç: ortak bir yapı veya davranış tanımlamak, detayları alt sınıflara bırakmak.
- UML'de iki gösterim: isim **italik** yazılır ya da `{abstract}` etiketi kullanılır.
- Örnek: `Shape` abstract sınıfı, `itsAnchorPoint` değişkeni ve soyut `draw()` metodu:

```java
public abstract class Shape {
    private Point itsAnchorPoint;
    public abstract void draw();
}

public class Circle extends Shape {
    public void draw() { /* çemberi çiz */ }
}
```

- Kullanım: abstract sınıf `extends` anahtar kelimesiyle miras alınır.

Python'da aynı kavram `abc` modülüyle:

```python
from abc import ABC

class MyABC(ABC):
    pass
```

```python
class C(ABC):
    @abstractmethod
    def my_abstract_method(self, arg1):
        ...
```

> Kaynak: [abc — Abstract Base Classes](https://docs.python.org/3/library/abc.html) — Python 3 standard library
> (ikinci blok dokümandaki uzun örneğin ilk metodu; kısaltılmıştır).

- `abstractmethod`'u override etmeyen alt sınıf instantiate edilmeye çalışılırsa `TypeError` alınır — Java'daki
  "abstract class'tan nesne yaratılamaz" kuralının Python karşılığı.

### 6.3 Associations

#### d) Associations and Multiplicity

![Multiplicity örnekleri](../../../SE/fig/uml_multiplicity.png)

- **Association**: iki sınıfın nesneleri arasındaki ilişki (çizgi).
- **Multiplicity**: bir uçtaki sınıfın, karşı uçtaki **tek bir** nesneyle kaç nesnesinin ilişkili olabileceği.
  Okuma kuralı: "her X'in … tane Y'si vardır" → sayı **Y'nin yanına** yazılır.

| Gösterim | Anlam |
|---|---|
| `1` | tam olarak bir |
| `0..1` | sıfır veya bir (opsiyonel) |
| `*` (= `0..*`) | sıfır veya daha fazla |
| `1..*` | en az bir |
| `0,3..8` | sıfır ya da 3 ile 8 arası |

Şekildeki satırların okunuşu:

- **Employee * — 1 Company**: her employee tam 1 şirkette çalışır; bir şirketin çok sayıda employee'si olur
  (**many-to-one**).
- **AdministrativeAssistant * — 1..* Manager**: her asistanın en az bir manager'ı, her manager'ın 0 veya daha
  çok asistanı olur (**many-to-many**).
- **Company 1 — 1 BoardOfDirectors**: **one-to-one**.
- **Office 0..1 — * Employee**: her employee'nin 0 ya da 1 ofisi olabilir; bir ofiste çok employee olabilir.
- **Person 0,3..8 — * BoardOfDirectors**: bir yönetim kurulunda ya hiç üye yok ya da 3–8 kişi var; bir kişi çok
  sayıda kurulda olabilir.

#### Labelling Associations

![Association name ve role name](../../../SE/fig/uml_association_labels.png)

- **Association name** (ilişki adı):
  - İki sınıf arasındaki bağlantının doğasını açıkça belirtir; çizginin ortasına yazılır.
  - Fiil ya da fiil öbeği olmalıdır (örn. `worksFor`). Okuma yönü için ▶ konabilir (`allocatedTo ▶`).
  - Cümle gibi düşün: bir sınıf özne, diğeri nesne → *Employee worksFor Company*.
- **Role name** (rol ismi):
  - İlişkinin uç noktasına, sınıfın yanına yazılır; her iki uçta da olabilir.
  - İsim veya isim tamlaması olmalı.
  - O uçtaki sınıfın bu ilişkideki rolünü anlatır → *Person* **boardMember** *of BoardOfDirectors*,
    *Manager* **supervisor** *of AdministrativeAssistant*.

#### Analyzing and Validating Associations

- Multiplicity değerleri gereğinden kısıtlayıcı olabilir; daha esnek seçenekleri düşün:
  - "1" yerine "0..1" olabilir mi? (Yeni işe giren birinin henüz ofisi olmayabilir.)
  - "1..*" yerine sadece "*" yeterli mi?
- **Gereksiz one-to-one ilişkilerden kaçın**: iki sınıf hep birlikte yaşıyorsa ve aynı yapıya sokmak daha
  mantıklıysa tek sınıf yap.
- Kötü modelleme örneği (Person–Address):

![Person–Address: iki kötü, bir iyi modelleme](../../../SE/fig/uml_person_address.png)

  - **Bad**: `addresses` adlı **çoğul attribute** (bir attribute tek değer olmalı).
  - **Bad**: `street1, …, postalCode1, street2, …` — çok fazla attribute, üçüncü adres eklenemez.
  - **Good**: `Person 1 — * Address`, `Address`'te bir `type` attribute'u (ev, iş adresi…).

#### Navigability (Yön)

- Lethbridge'e göre association'lar varsayılan olarak **bi-directional**'dır: iki sınıf da birbirine erişebilir.
  (UML standardında oksuz bir uç teknik olarak "navigability belirtilmemiş" demektir.)
- İlişki sadece tek yönde olmalıysa **ok (→)** ile gösterilir: ilişkiyi sadece oku başlatan sınıf bilir. Örn.
  `Employee → Address`: employee adresini bilir, adres hangi employee'ye ait olduğunu bilmez.

#### e) Association Classes

- Bazen bir attribute iki sınıftan **hiçbirine** mantıklı biçimde konamaz; o attribute **ilişkinin kendisine**
  aittir.
  - Örn. `Student * — * CourseSection`: `grade` ne Student'a (öğrencinin çok notu var) ne CourseSection'a
    (section'da çok öğrenci var) aittir → `Registration` adlı **association class** (ilişkiye kesikli çizgiyle
    bağlı sınıf).
- Doğru implement etmek için association class sıradan bir sınıfa dönüştürülür (reify):

![Booking: Passenger ile SpecificFlight arasındaki ilişkinin sınıfa dönüşmüş hali](../../../SE/fig/uml_booking.png)

  - `Passenger 1 — * Booking * — 1 SpecificFlight`: koltuk numarası, sınıf gibi bilgiler `Booking`'de tutulur.

#### Reflexive Associations

![Course üzerinde reflexive association'lar](../../../SE/fig/uml_reflexive_course.png)

- Bir sınıfın **kendisiyle** ilişkisi:
  - `Course` **prerequisite** / **successor**: bir dersin ön koşulu yine bir derstir (`* — *`).
  - `Course` **isMutuallyExclusiveWith** `Course`: aynı anda alınamayan dersler (simetrik ilişki).

### 6.4 Generalization (Inheritance)

![Recording hiyerarşisi](../../../SE/fig/uml_recording_hierarchy.png)

- UML'de **generalization**, bir üst sınıfın (**superclass**) özelliklerinin alt sınıflar (**subclass**)
  tarafından miras alınmasını ifade eder. Alt sınıftan üst sınıfa içi boş üçgen uçlu ok.
- Slayttaki örnek:
  - `Recording` superclass.
  - `VideoRecording` ve `AudioRecording` doğrudan alt sınıflar.
  - `MusicVideo`, `JazzRecording`, `ClassicalRecording`, `BluesRecording`, `RockRecording` alt sınıfların alt
    sınıfları.
- Java implementasyonu:

```java
public class VideoRecording extends Recording { /* ... */ }
public class AudioRecording extends Recording { /* ... */ }
public class MusicVideo extends VideoRecording { /* ... */ }
public class JazzRecording extends AudioRecording { /* ... */ }
```

- **Gereksiz generalization'dan kaçın**: sınıflar arasında **davranışsal fark yoksa** ve sadece sınıflandırma
  gerekiyorsa, inheritance yerine `RecordingCategory` gibi bir sınıf kullan:

![Gereksiz generalization yerine RecordingCategory](../../../SE/fig/uml_recording_category.png)

- Kural: alt sınıf sadece bir etiket farkıysa (Jazz/Blues/Rock aynı davranıyor) → attribute/ilişki; farklı
  davranış (farklı metot implementasyonu) varsa → subclass.

**Associations vs generalizations in object diagrams**

| Özellik | Association | Generalization |
|---|---|---|
| Nerede tanımlanır? | Class diagram | Class diagram |
| Object diagram'da görünür mü? | Evet (**link** olarak) | Hayır (sadece alt sınıfın nesnesi olur) |
| Ne ifade eder? | Nesneler arası ilişki | Sınıflar arası miras ilişkisi |
| Örnek object diagram | `s1:Student — c1:Course` | `r1:JazzRecording` |

- Yani object diagram'da `JazzRecording` nesnesi için ayrıca bir `AudioRecording` ve `Recording` nesnesi
  çizilmez; tek nesne üç sınıfın da özelliklerini taşır.

### 6.5 Aggregation, Composition, Propagation

#### g) Aggregation

- **Aggregations are special associations that represent "part–whole" relationships.**
  - Bir nesne bütün (*whole/aggregate*), diğerleri onun parçası (*part*).
  - Diyagramda bütün tarafında **boş elmas (◇)** ile gösterilir; "isPartOf" gibi okunur.
- Bir ilişkiyi aggregation olarak modellemek mantıklı mı? Şu sorulara "evet" diyebiliyorsan:
  - Parçalar bütünün **bir parçası** mı? → motor aracın bir parçasıdır.
  - Bütün parçalardan **oluşuyor** mu? → araba tekerleklerden (ve diğer parçalardan) oluşur.
  - Bütünü kontrol eden/sahiplenen, **parçalarını da** kontrol eder mi? → aracın sahibi motorun da sahibidir.
- **Olumlu örnek — Vehicle ve VehiclePart**: motor, direksiyon, tekerlek araçsız anlamsızdır; araç sahipliği
  parçaları da kapsar → aggregation uygundur.
- **Olumsuz örnek — Club ve Member**: üyeler kulübün "parçası" değil, bağımsız bireylerdir; kulübün sahibi
  üyeleri sahiplenemez → aggregation hatalı, normal association yeterli.

![Vehicle aggregation hiyerarşisi](../../../SE/fig/uml_vehicle_aggregation.png)

- `Vehicle` ◇— `Chassis`, `BodyPanel`, `Door`; `Chassis` ◇— `Frame`, `Engine`, `Transmission`, `Wheel`. Hepsi ayrı
  sınıf. Java'da:

```java
public class Vehicle {
    private Chassis chassis;
    private List<BodyPanel> bodyPanels;
    private List<Door> doors;

    // constructor
}

public class Chassis {
    private Frame frame;
    private Engine engine;
    private Transmission transmission;
    private List<Wheel> wheels;

    // constructor
}
```

#### h) Composition

![Composition: Employee ◆— Address](../../../SE/fig/uml_composition_address.png)

- **Composition** = aggregation'ın güçlü hali: parça, bütünün **ömrüne bağlıdır**; bütün yok olursa parçalar da
  yok olur ve bir parça aynı anda sadece **bir** bütüne ait olabilir. **Dolu elmas (◆)** ile gösterilir.
- Örnek: `Employee ◆— 1 Address` (tek yönlü ok): adres nesnesi employee'ye aittir, onunla yaratılır, başkasıyla
  paylaşılmaz. Bu yüzden `Address`'in attribute'ları `Employee` içine de gömülebilirdi; ayrı sınıf yapmak
  yeniden kullanımı sağlar.
- Java'da composition: parçayı **bütünün constructor'ı** yaratır, dışarıdan referans almaz:

```java
public class Address {
    String street;
    String municipality;
    String region;
    String country;
    String postalCode;

    public Address(String street, String municipality, String region,
                   String country, String postalCode) {
        this.street = street;
        this.municipality = municipality;
        this.region = region;
        this.country = country;
        this.postalCode = postalCode;
    }
}

public class Employee {
    String name;
    Address address;

    public Employee(String name, String street, String municipality, String region,
                    String country, String postalCode) {
        this.name = name;
        this.address = new Address(street, municipality, region, country, postalCode);
    }
}
```

| | Association | Aggregation (◇) | Composition (◆) |
|---|---|---|---|
| Anlam | "ile ilişkili" | "parçası" (part-whole) | "ayrılmaz parçası" |
| Parçanın ömrü | Bağımsız | Genelde bağımsız olabilir | Bütünle birlikte doğar/ölür |
| Paylaşım | Serbest | Parça başka bütünlerde de olabilir | Parça tek bütüne aittir |
| Örnek | Club — Member | Vehicle ◇— Wheel | Employee ◆— Address |

PlantUML'de ilişki türleri:

```text
@startuml
Class01 <|-- Class02
Class03 *-- Class04
Class05 o-- Class06
Class07 .. Class08
Class09 -- Class10
@enduml
```

> Kaynak: [Class Diagram — Relations between classes](https://plantuml.com/class-diagram) — PlantUML
> documentation. (`<|--` generalization, `*--` composition, `o--` aggregation, `..` kesikli, `--` association.)

#### i) Propagation

- **Propagation**: bir işlemin (operation) bütüne uygulandığında parçalara yayılması ya da parçaların
  özelliklerinin bütüne yansıtılması. Gerçek dünyadaki part-whole ilişkilerinde doğru bilgi akışını sağlar.
- Örnek: arabanın ağırlığı motor, kapı, tekerlek vs. tüm parçaların ağırlıklarının toplamıdır. Araba kendi
  başına ağırlık "bilmez", parçaları üzerinden hesaplar:

$$
\text{weight}(\text{Vehicle}) = \sum_{p \,\in\, \text{parts}} \text{weight}(p)
$$

```java
public class Vehicle {
    private Collection<VehiclePart> part;

    public int getWeight() {
        int weight = 0;
        for (Iterator<VehiclePart> it = part.iterator(); it.hasNext(); ) {
            weight += (it.next()).getWeight();
        }
        return weight;
    }
}

public class VehiclePart {
    private int weight;
    private Vehicle vehicle;

    public int getWeight() {
        return weight;
    }
}
```

- Aynı şekilde "arabayı taşı" (move) işlemi bütün parçalara yayılır.

### 6.6 Notes ve OCL

#### j) UML'de Notlar

- Küçük, **köşesi katlanmış kâğıt** simgeli kutu içinde yazılır.
- İlgili olduğu öğeye **kesikli çizgiyle** bağlanır; birden fazla sınıfla ilişkiliyse birden fazla çizgi çekilir.
- Diyagrama açıklama/yorum eklemek içindir; semantik kural değildir (kural için constraint/OCL kullanılır).

#### k) OCL (Object Constraint Language)

![LinearShape hiyerarşisi ve OCL constraint'leri](../../../SE/fig/uml_ocl_linearshape.png)

- Adı üzerinde *constraint language*: "her zaman şu şart sağlanmalı" demek için kullanılır (invariant,
  pre/post-condition). `{}` içinde yazılır.
- Şekildeki constraint'lerin açıklaması:

| Constraint | Sınıf | Anlamı |
|---|---|---|
| `{edge->forAll(e1,e2 \| e1 <> e2 implies e1.startPoint <> e2.startPoint and e1.endPoint <> e2.endPoint)}` | LinearShape | Farklı iki kenar aynı noktada başlayamaz veya bitemez → çakışan çizgilerden kaçınmak |
| `{edge->size() = 1}` | Line | Line sadece 1 `LineSegment` içerir (tanım gereği tek çizgi) |
| `{edge->first().startPoint = edge->last().endPoint}` | Polygon | İlk kenarın başı ile son kenarın sonu aynı nokta → çokgen kapalı şekildir |
| `{edge->forAll(e1,e2 \| e1.length = e2.length)}` | RegularPolygon | Tüm kenarlar eşit uzunlukta (eşkenar üçgen, kare…) |
| `{length = edge.length->sum()}` | Path | `length`, tüm kenar uzunluklarının toplamı (dinamik hesaplanır) |
| `{startPoint <> endPoint}` | LineSegment | Başlangıç ve bitiş noktası aynı olamaz (gerçek çizgi için iki farklı nokta) |

- OCL okuma ipuçları: `->` koleksiyon işlemi (`size()`, `forAll`, `sum()`, `first()`), `<>` eşit değil,
  `implies` mantıksal "ise".
- Path uzunluğu formül olarak: $\text{length} = \sum_{e \,\in\, \text{edge}} e.\text{length}$.

### 6.7 Örnek: Genealogy (Soy Ağacı) Sistemi — Parent/Child ve Union

İlk (kötü) model:

![Genealogy — ilk model: her şey Person'da](../../../SE/fig/uml_genealogy_bad.png)

- `Person` reflexive association'larla: `husband 0..1 — wife 0..1` (`{husband.sex = #male}`,
  `{wife.sex = #female}`), `parent 2 — child *`.
- Sorunları (daha iyi modelleyebiliriz):
  - Married people may have no children.
  - Marriages not properly accounted for, i.e., a person may have multiple marriages.
  - Marriage information (e.g., `placeOfMarriage`) is duplicated (iki eşte de tutuluyor).
  - A person must have two parents (multiplicity `2`) → ebeveyni bilinmeyen kişi modellenemez.

Daha iyi modeller:

![Genealogy — Union sınıfıyla iki iyileştirilmiş model](../../../SE/fig/uml_genealogy_better.png)

- **Sol model**: evlilik bilgisi ayrı bir **`Union`** sınıfında (`placeOfMarriage`, `dateOfMarriage`,
  `dateOfDivorce`). `Person 0..2 partner — * Union` ve `Union 0..1 parents — * child Person`. Cinsiyet kuralı
  OCL ile: `{partner->forAll(p1,p2 | p1 <> p2 implies p1.sex <> p2.sex)}`.
- **Sağ model**: `Person`'ın alt sınıfları `Woman` ve `Man`; `Union`'a `femalePartner 0..1` ve `malePartner 0..1`
  ile bağlanıyor.
- Karşılaştırma:
  - **Yapısal sınıf ayrımı (Man/Woman)** → kuralı yapının kendisi **garanti eder** (yanlış model kurulamaz).
  - **OCL kuralı** → sadece bir öneri/doğrulama düzeyinde çalışır (kodda ayrıca kontrol etmen gerekir).

### 6.8 UML'i Java'da Implement Etmek

| UML | Java karşılığı | Örnek |
|---|---|---|
| Attribute | instance variable | `private String name;` |
| Generalization | `extends` | `public class Man extends Person` |
| Interface realization | `implements` | `public class ATM implements Cashier` |
| Association | instance variable (yönüne ve multiplicity'sine göre) | aşağıda |

- **Two-way association** → iki ayrı one-way association olarak kodlanır: iki sınıf da birbirinin referansını
  tutar (ve bu iki referansı tutarlı tutmak sana kalır).
- **One-way, multiplicity "one" veya "optional"** → diğer sınıftan tek bir nesne referansı:
  `private Address address;`
- **One-way, multiplicity "many"** → koleksiyon: `private Collection<Employee> employees;`

Python karşılığı (aynı kurallar):

```python
from dataclasses import dataclass, field

@dataclass
class Address:
    street: str
    country: str

@dataclass
class Employee:
    name: str
    address: Address | None = None            # one-way, optional ("0..1")

@dataclass
class Company:
    name: str
    employees: list[Employee] = field(default_factory=list)   # one-way, many ("*")
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

#### n) Class Collaboration Örneği (Airline)

![Airline sistemi: operasyonların sınıflara dağıtımı](../../../SE/fig/uml_class_collaboration.png)

- Slayt, bir airline sisteminin operasyonlarının sınıflara nasıl dağıtıldığını gösteriyor. Köşeli parantezdeki
  etiketler hangi senaryonun hangi adımı olduğunu belirtir:
  - **[a] specifyAirplane**: `SpecificFlight.specifyAirplane` [a1] → `Airplane.addLinkToSpecificFlight` [a2]
    (two-way link'in iki tarafını da güncellemek gerekiyor).
  - **[b] createFlightLog**: `SpecificFlight.createFlightLog` [b1] → `FlightLog` constructor [b2].
  - **[c] makeBooking**: `PassengerRole.makeBooking` [c1] → `Booking` constructor [c2] →
    `SpecificFlight.addLinkToBooking` [c3] ve `PassengerRole.addLinkToBooking` [c4].
  - **[d] changeAirplane**: `SpecificFlight.changeAirplane` [d1] → eski uçakta `deleteLinkToSpecificFlight` [d2],
    yenide `addLinkToSpecificFlight` [d3].
  - **[e] findCrewMember**: `SpecificFlight.findCrewMember` [e1] → `EmployeeRole.getName` [e2].
- `+` olmayan metotlar (örn. `addLinkToBooking`) public değil, sadece iş birliği yapan sınıfların kullandığı
  yardımcı metotlardır.

```java
public class SpecificFlight {
    private Airplane airplane;
    private Collection<Booking> bookings = new ArrayList<>();

    public void specifyAirplane(Airplane a) {         // [a1]
        if (airplane != null) airplane.deleteLinkToSpecificFlight(this);
        airplane = a;
        a.addLinkToSpecificFlight(this);              // [a2]
    }

    void addLinkToBooking(Booking b) { bookings.add(b); }   // [c3]
}

public class Airplane {
    private Collection<SpecificFlight> flights = new ArrayList<>();
    void addLinkToSpecificFlight(SpecificFlight f) { flights.add(f); }
    void deleteLinkToSpecificFlight(SpecificFlight f) { flights.remove(f); }
}
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (slayttaki two-way association'ın koda dökülmüş
> hali; tam hali Lethbridge & Laganière, Ch. 5).

### 6.9 Exploratory Domain Model, System Domain Model, System Model

| Type of model | Domain'deki şeyleri temsil eden öğeler içerir | Sadece gerçekten implement edilecekleri modeller | Domain'de olmayan ama tam sistem için gereken öğeleri içerir |
|---|---|---|---|
| **Exploratory domain model** — domain analysis sırasında alanı öğrenmek için | Yes | No | No |
| **System domain model** — domain'in sistemde temsil edilen kısımları | Yes | Yes | No |
| **System model** — UI ve sistem mimarisi sınıfları dahil | Yes | Yes | Yes |

**Exploratory Domain Model**

- Alanı anlamak için yapılır; sistemde ne olup olmayacağına karar vermek için kullanılır.
- Sadece sınıf isimleri ve aralarındaki ilişkiler; davranışlar (metotlar) gösterilmez.
- Örnek: `Customer`, `Order`, `Product` var; ama `Customer`'da `+getName()` yok.
- İçerir: domain varlıkları, sınıflar arası association/inheritance. İçermez: metotlar, UI sınıfları,
  veritabanı bağlantıları, teknik detaylar.

**System Domain Model**

- Gerçek sistemde bulunacak domain sınıflarını ve davranışlarını içerir; bu modelden doğrudan kod üretilebilir.
- Ama sistem mimarisiyle (UI, veri erişimi) ilgili sınıflar yoktur.
- Örnek: `Customer` ve içinde `+getName()`, `+placeOrder()`; ama `CustomerController` veya `CustomerRepository`
  yok.
- İçerir: gerçekleştirilecek domain sınıfları + metotlar (`+getTotalPrice()`, `+addProduct()`).
- İçermez: UI sınıfları, veritabanı erişimi/altyapı sınıfları.

**System Model**

- Uygulamanın tam ve eksiksiz modeli: domain sınıflarının yanında sistemin çalışması için gereken her şey.
- Örnek: `Customer`, `CustomerController`, `CustomerRepository`, `CustomerUI` hepsi; `Customer`'da `+getName()`,
  `CustomerController`'da `+handleLogin()`.
- İçerir: domain sınıfları ve metotları, controller/UI/DB gibi teknik sınıflar, sistem mimarisinin tamamı.

### 6.10 Suggested Sequence of Activities (Modelleme Süreci)

1. **Candidate class'ları belirle**: sistemde yer alabilecek temel kavramlar → `Customer`, `Order`, `Product`,
   `Flight`.
2. **Association ve attribute ekle**: `Order → List<Product>`, `Customer → name, email`.
3. **Generalization bul**: ortak davranış/veri → `Employee → Pilot, CabinCrew`.
4. **Sorumlulukları listele**: her sınıf ne iş yapacak? → `Order` toplam fiyatı hesaplamalı.
5. **Spesifik operasyonları belirle**: `Customer.getName()`, `Order.getTotalPrice()`.
6. **Tüm süreci tekrar gözden geçir**: model tatmin edici olana kadar sınıf, ilişki, attribute, metot,
   generalization ekle/sil; sürekli revize et.
7. **Interface'leri tanımla**: farklı sınıfların aynı davranışı gerçekleştirmesini sağla → `Cashier`
   interface'ini hem `Employee` hem `ATM` implement eder.
8. **Design pattern uygula**: gerekirse Singleton, Observer, Factory, Strategy… (bkz. Bölüm 7).

#### Identifying Classes (Sınıfları Belirleme)

- Domain model geliştirirken sınıflar **keşfedilir** (`Product`, `Order`, `Customer` gibi uygulama kavramları).
- UI veya mimari tasarım yapılırken sınıflar **icat edilir** (`Controller`, `PageManager`, `DBHandler`).
- Sınıf tanımlarken **reuse**'u düşün: framework'lerdeki hazır sınıflar, benzer sistemlerdeki yapılar, önceden
  geliştirilmiş parçalar.

**A simple technique for discovering initial classes**

- Gereksinim dokümanından **isim ve isim tamlamalarını** çıkar → "The customer places an order" → customer, order.
- Gereksizleri ele:
  - Çok genel olanlar (thing, info),
  - Tekil örnekler (Ahmet, 50 TL) — bunlar sınıf değil nesne/değer,
  - Uygulamayla ilgisiz olanlar.
- Seçilecek uygun isim türleri:

| Tür | Örnek |
|---|---|
| Somut nesne | Product |
| Rol | Seller, Admin |
| Etkinlik/olay | Order, Reservation |
| Etkileşim | Transaction |
| Konum | Warehouse |
| Organizasyon | Company |

- Özellikle **kullanıcı rollerini ve actor'ları** atlama.

#### Identifying Associations and Attributes

- **En merkezi sınıftan başla**: `Order`, `Customer`.
- Her sınıfa gerekli verileri attribute olarak ekle: `Customer: name, email`; `Product: price, stock`.
- İlişkileri belirle (tipik ilişki fiilleri):
  - **possess / has**: Customer → Order
  - **part-of**: Item → Order
  - **connected-to / related-to**: Payment → Order
- İpucu: az veri, sade sistem; gereksiz detay ekleme. Bir attribute birden çok değer alıyorsa (çoğul) veya
  kendi attribute'ları varsa → ayrı sınıf + association yap (Person/Address örneği).

#### Identifying Generalizations and Interfaces

- **Amaç**: ortak yapıları yukarı taşıyarak tekrarı azaltmak, soyutlama sağlamak.
- İki yöntem:
  - **Bottom-up**: benzer sınıfları grupla → ortak yönlerini üst sınıfa çıkar (`Customer`, `Admin` → `User`).
  - **Top-down**: önce genel sınıfı tanımla, sonra alt sınıflara ayır (`User` → `Customer`, `Admin`).
- **Ne zaman interface?**
  - Sınıfların yapısı çok farklı ama birkaç ortak operasyonları varsa,
  - Bir sınıfın zaten bir superclass'ı varsa (Java'da çoklu kalıtım yok),
  - Örn: `Payable` interface'i → hem `CreditCardPayment` hem `GiftCardPayment` implement eder.

#### Allocating Responsibilities to Classes

- **Responsibility**: sistemin yapması gereken bir işin hangi sınıf tarafından yapılacağı.
- Kurallar:
  - Her requirement en az bir sınıfa atanmalı.
  - Bir sınıftaki sorumluluklar mantıksal olarak birbirine bağlı olmalı (cohesion).
  - Bir sınıf çok fazla şey yapıyorsa bölünmeli → `Order` hem ürün takibi hem ödeme alıyorsa `Order` + `Payment`.
  - Hiç sorumluluğu olmayan sınıf muhtemelen gereksizdir.
  - Bir sorumluluğu hiçbir sınıfa atayamıyorsan → yeni sınıf oluştur.
- Nasıl belirlenir? Use case analizi yap; sistem tanımındaki **fiilleri (verb)** ve **isimleri (noun)** tara →
  "Customer places order" → `Customer: +placeOrder()`.

**Responsibility türleri**

| # | Tür | Örnek |
|---|---|---|
| 1 | Attribute getter/setter (basit veri erişimi) | `getName()`, `setPrice(double p)` |
| 2 | Instance oluşturma/başlatma (initialize) | `Order()` constructor |
| 3 | Kalıcı veri işlemleri (persist/load) | `saveToDatabase()`, `loadFromFile()` |
| 4 | Instance yok etme (referansları temizleme) | `deleteAccount()` |
| 5 | Association yönetimi (link ekleme/silme) | `addProductToCart(Product p)` |
| 6 | Kopyalama / dönüştürme / çıktı üretme | `toJSON()`, `clone()`, `printReceipt()` |
| 7 | Sayısal hesaplama | `calculateTotalPrice()`, `getDiscountPercentage()` |
| 8 | Navigasyon / arama | `findProductByName(String name)` |
| 9 | Diğer, sisteme özgü işler | `verifyCreditCard()`, `sendEmailNotification()` |

### Sık yapılan hatalar / sınav tuzakları

- **Multiplicity'yi ters okumak**: "her Employee'nin 0..1 Office'i var" → `0..1` **Office'in yanına** yazılır.
- **Aggregation ◇ vs composition ◆**: composition'da parça bütünle ölür ve paylaşılamaz. Club–Member aggregation
  bile değildir, düz association'dır.
- **Çoğul attribute** (`addresses`) yazmak hata; ayrı sınıf + `*` association kullan.
- **Gereksiz generalization**: davranış farkı yoksa subclass açma (`RecordingCategory`).
- **Object diagram'da generalization çizilmez**; association'lar link olarak görünür.
- Interface **italik/abstract** değil, «interface» stereotipiyle; abstract class italik isim veya `{abstract}`.
- UML bir **methodology değil**, dildir.
- Exploratory domain model'de **metot yok**; system domain model'de metot var ama UI/DB sınıfı yok; system
  model'de hepsi var.
- Two-way association'ı Java'da kodlarken iki referansı birlikte güncellemeyi unutmak (tutarsız link).

### Endüstride

- Günlük işte UML'in en çok kullanılan kısmı class ve sequence diyagramları; çoğunlukla whiteboard/draw.io
  eskizi ya da "diagrams as code" (PlantUML, Mermaid — GitHub ve GitLab Markdown'da Mermaid doğrudan render
  edilir).
- Data engineering'de aynı fikir **ER diagram** ve **dimensional model** olarak yaşar: association = foreign key,
  multiplicity = cardinality (1:N, N:M → bridge/junction table = association class!), composition = parent
  silinince `ON DELETE CASCADE`.
- ORM'ler (JPA/Hibernate `@OneToMany`, Django `ForeignKey`/`ManyToManyField`, SQLAlchemy `relationship`)
  UML association'larını doğrudan koda çevirir.

### Kaynaklar

- Lethbridge, T. C. & Laganière, R. (2005). *Object-Oriented Software Engineering: Practical Software
  Development using UML and Java*, 2nd ed., McGraw-Hill, Chapter 5 (Modelling with classes).
  [Kitap sitesi](https://www.site.uottawa.ca/school/research/lloseng/)
- Object Management Group. [Unified Modeling Language (UML) Specification, Version 2.5.1](https://www.omg.org/spec/UML/2.5.1/), 2017.
- Object Management Group. [Object Constraint Language (OCL), Version 2.4](https://www.omg.org/spec/OCL/2.4/), 2014.
- Fowler, M. *UML Distilled*, 3rd ed., Addison-Wesley, 2003.
- [Mermaid — Class diagrams](https://mermaid.js.org/syntax/classDiagram.html) ·
  [PlantUML — Class Diagram](https://plantuml.com/class-diagram) ·
  [Python abc](https://docs.python.org/3/library/abc.html)
