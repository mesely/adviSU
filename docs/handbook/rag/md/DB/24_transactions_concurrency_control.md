---
course: DB
course_title: "Database Systems (CS 306)"
title: "Transactions ve Concurrency Control"
language: tr
source: DB/24_transactions_concurrency_control.md
covers:
  - "Multiuser database'de ne ters gidebilir: transaction kavramı, ACID, multi-tier mimariler"
  - "Schedule, serial/serializable schedule, anomaliler (WR, RW, WW)"
  - "Conflict serializability ve precedence graph"
  - "Lock-based CC: S/X lock, lock manager, 2PL ve Strict 2PL; cascading abort ve recoverable schedule"
  - "Deadlock detection (wait-for graph) ve prevention (wait-die, wound-wait); multiple granularity locking"
  - "Optimistic CC (Kung-Robinson); MySQL InnoDB ve PostgreSQL'de transaction, isolation level, MVCC"
sections:
  - {line: 43, title: "Notion of a transaction"}
  - {line: 111, title: "Multiuser database mimarileri"}
  - {line: 135, title: "ACID"}
  - {line: 186, title: "Scheduling transactions"}
  - {line: 269, title: "Interleaved execution'daki anomaliler"}
  - {line: 318, title: "Conflict serializability"}
  - {line: 400, title: "Lock-based concurrency control"}
  - {line: 477, title: "Recoverable schedule ve cascading abort"}
  - {line: 628, title: "Deadlocks"}
  - {line: 699, title: "Multiple granularity locking"}
  - {line: 744, title: "Optimistic CC (Kung-Robinson)"}
  - {line: 829, title: "Kısa bakış: MySQL (InnoDB)"}
  - {line: 911, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 927, title: "Endüstride"}
  - {line: 1088, title: "Kaynaklar"}
---

## Transactions ve Concurrency Control

**Bu bölümde:**

- Multiuser database'de ne ters gidebilir: transaction kavramı, ACID, multi-tier mimariler
- Schedule, serial/serializable schedule, anomaliler (WR, RW, WW)
- Conflict serializability ve precedence graph
- Lock-based CC: S/X lock, lock manager, 2PL ve Strict 2PL; cascading abort ve recoverable schedule
- Deadlock detection (wait-for graph) ve prevention (wait-die, wound-wait); multiple granularity locking
- Optimistic CC (Kung-Robinson); MySQL InnoDB ve PostgreSQL'de transaction, isolation level, MVCC

### Notion of a transaction

#### Örnek: bankacılık uygulaması

- Entity'ler: Customers, Employees, Accounts.
- Gerçek bir banka DB'sinde müşteriler ATM, internet ve telefonla hesaplarına erişir.
- Bu bir **multiuser database**: aynı anda çok sayıda müşteri bağlı, para transferi yapıyor,
  bakiye soruyor...

**Para transferi, perde arkası.** CM, kendi hesabından BT'nin hesabına 100 YTL gönderiyor
(başlangıç: CM 400 YTL, BT 100 YTL):

1. CM'nin hesabındaki parayı oku ($a$).
2. $a := a - 100$
3. BT'nin hesabındaki parayı oku ($r$).
4. $r := r + 100$

**Aynı anda** banka bütün hesaplardaki toplam parayı hesaplıyor:

- Hesaplardaki parayı tek tek oku ve toplama ekle.

**Önce transfer biter, sonra toplam hesaplanırsa** her şey yolunda:

| Adım | CM | BT | sum |
|---|---|---|---|
| Transfer bitti | 300 | 200 | 0 |
| sum := sum + 300 | 300 | 200 | 300 |
| sum := sum + 200 | 300 | 200 | **500** |

**Ama işlemler araya girerse (interleave):**

| Adım | CM | BT | sum |
|---|---|---|---|
| Transfer: CM'den 100 düşüldü | 300 | 100 | 0 |
| Toplama: sum := sum + 300 | 300 | 100 | 300 |
| Toplama: sum := sum + 100 | 300 | 100 | **400** |
| Transfer: BT'ye 100 eklendi | 300 | 200 | 400 |

- Sonuç: **500 yerine 400**. 100 YTL "havada" kayboldu: toplama işlemi transferin yarım kalmış
  hâlini gördü.

#### Concurrency

- **Concurrency:** para transferi ve hesap toplamı gibi işlemlerin operasyonlarını **araya
  karıştırarak** (interleaving) çalıştırmak.
- Neden? **Performans**: biri disk'e erişirken CPU'yu başkası kullansın.
- Bunu şöyle düşün: tek kasalı bir markette herkes sırayla ödeme yaparsa (serial) çok yavaş olur;
  ama iki kasiyer aynı müşterinin sepetine aynı anda el atarsa da hesap karışır. Concurrency control,
  hızlı ama karışıklıksız çalışmanın kurallarıdır.

#### Transaction

- Bir kullanıcı programı birçok farklı iş yapabilir, ama **DB açısından** sadece **read/write**
  operasyonları önemlidir.
- **Transaction:** DBMS'in bir kullanıcı programına bakışı; **tek bir mantıksal iş birimi** olarak
  yürütülen read ve write dizisi.
    - Örnek: `T1: R(Account1), R(Account2), W(Account1)`.
- Transaction **tek bir birim** olarak yürütülür.
- Kullanıcılar transaction gönderir ve her transaction'ı **tek başına çalışıyormuş gibi** düşünebilir.
- Concurrency'yi DBMS sağlar: farklı transaction'ların action'larını (DB objelerinin read/write'ları)
  araya karıştırır.
- Her transaction, başladığında DB tutarlıysa (consistent) DB'yi **tutarlı bir state'te** bırakmalı:
  $DB \xrightarrow{T_1} DB'$.
- **DB'nin state'i:** DB'nin içinde o an ne varsa.
- DBMS, `CREATE TABLE`'da tanımlanan bazı integrity constraint'leri (IC) zorlar. Bunun ötesinde verinin
  **semantiğini anlamaz** (ör. bir banka hesabının faizinin nasıl hesaplandığını bilmez).
- Ana konular: transaction'ların **araya girmesinin** etkisi ve **crash**'ler.

### Multiuser database mimarileri

- **Centralized** multiuser transaction processing: bütün kullanıcılar tek bir makinedeki
  DBMS'e bağlı.
- **Two-tiered** distributed: client makineler (arayüz + uygulama) ve database server.
- **Three-tiered** distributed: client (presentation) – application server – database server.
  (Şekiller: Lewis, Bernstein, Kifer, *Databases and Transaction Processing*.)

![Three-tiered multiuser distributed transaction processing system: client makinelerinde presentation server'lar, ortada application server, sağda transaction support ve data access içeren DBMS.](../../../DB/fig/B_cc_three_tier.png)

- **Multi-tier architecture:** presentation, application processing ve data management
  fonksiyonlarının **fiziksel olarak ayrıldığı** client–server mimarisi. En yaygını three-tier.
- **Three-tier:** user interface (presentation), functional process logic ("business rules"),
  data storage ve data access **bağımsız modüller** olarak, çoğu zaman ayrı platformlarda geliştirilir.
    - Tipik olarak UI bir masaüstü PC'de standart GUI ile çalışır; process logic bir ya da daha fazla
      modül hâlinde workstation ya da application server'da; RDBMS ise data storage mantığıyla bir
      database server ya da mainframe'de.
    - Orta katman kendisi de çok katmanlı olabilir → **n-tier architecture**.
- Avantajlar:
    - Esnek ve yeniden kullanılabilir uygulamalar; bir katmanı değiştirmek/eklemek bütün sistemi
      yeniden yapılandırmayı gerektirmez.
    - Her katman gereksinim/teknoloji değişikliklerine göre **bağımsız** güncellenebilir.
      Ör. presentation katmanında işletim sistemi değişirse sadece UI kodu etkilenir.

### ACID

| Özellik | Tanım | Kim sağlar? |
|---|---|---|
| **Atomicity** | All or nothing: transaction'ın ya bütün operasyonları yürütülür ya hiçbiri | Recovery manager (log, UNDO) |
| **Consistency** | Transaction DB'yi bir tutarlı state'ten başka bir tutarlı state'e götürür | Programcı + DBMS'in IC kontrolleri |
| **Isolation** | Transaction, sistemde **tek başına** çalışıyor ve operasyonlarını sırayla yürütüyormuş gibi varsayar | Concurrency control |
| **Durability** | Transaction bitince bütün update'leri DB'ye yansımış olmalı (crash'e rağmen) | Recovery manager (log, REDO) |

#### Transaction operasyonları

- Bir transaction bütün action'larını tamamladıktan sonra **commit** edebilir ya da bazı
  action'lardan sonra **abort** edebilir (veya DBMS tarafından abort edilebilir).

```text
Begin Transaction ---- ... ---- Commit Transaction
Begin Transaction ---- ... ---- Abort Transaction   (rollback)
```

- DBMS'in **bütün** transaction'lar için garanti ettiği çok önemli özellik: **atomic** olmaları.
  Kullanıcı bir transaction'ı ya bütün action'larını tek adımda yapıyor ya da hiçbirini yapmıyor
  gibi düşünebilir.
- DBMS bütün action'ları **log**'lar; böylece abort edilen transaction'ların action'larını
  **undo** edebilir (log'u geriye doğru okuyarak rollback).

#### SQL'de transaction'lar

Tek statement'lık **auto-commit** transaction:

```sql
UPDATE students
SET sname = 'Ali'
WHERE sid = '00172'
```

Birden çok statement'lık açık transaction (slayttaki T-SQL/SQL Server sözdizimi):

```sql
BEGIN TRAN
UPDATE Students
SET sname = 'Ali'
WHERE sid = '00172'
UPDATE Students
SET sname = 'Ayse'
WHERE sid = '00210'
COMMIT TRAN
```

> Not: bu sorgular ders slaytından alındı (dokümantasyondan değil); slayttaki ikinci `UPDATE authors`
> tablo adı, `sname`/`sid` kolonlarıyla tutarlı olsun diye `Students` yapıldı.

### Scheduling transactions

- Transaction'ların olası bir interleaving'ine **schedule** denir.

**Örnek** (başlangıç: A = 400, B = 200):

- `T1: BEGIN A=A+100, B=B-100 END` → B'nin hesabından A'nın hesabına 100 $ transfer.
- `T2: BEGIN A=1.06*A, B=1.06*B END` → %6 faiz ödemesi.

**Serial schedule:** farklı transaction'ların action'larını **araya karıştırmaz**.

| T1 | T2 |
|---|---|
| A=A+100 | |
| B=B-100 | |
| | A=1.06\*A |
| | B=1.06\*B |

**Schedule 1:**

| T1 | T2 |
|---|---|
| A=A+100 | |
| | A=1.06\*A |
| B=B-100 | |
| | B=1.06\*B |

**Schedule 2:**

| T1 | T2 |
|---|---|
| A=A+100 | |
| | A=1.06\*A |
| | B=1.06\*B |
| B=B-100 | |

#### Equivalent schedules

- Aynı data objeleri üzerinde aynı operasyon kümesine sahip iki schedule, **her** DB state'i için
  aynı etkiyi yaratıyorsa **equivalent**'tır: $DB \xrightarrow{S_1} DB'$, $DB \xrightarrow{S_2} DB''$,
  $DB' = DB''$.

Schedule 1 ile Schedule 2 equivalent mi? Hesaplayalım:

| | A | B |
|---|---|---|
| Başlangıç | 400 | 200 |
| Schedule 1 | $(400+100) \times 1.06 = 530$ | $(200-100) \times 1.06 = 106$ |
| Schedule 2 | $(400+100) \times 1.06 = 530$ | $200 \times 1.06 - 100 = 112$ |

- $DB' \neq DB''$ → **equivalent değiller**.

#### Serializable schedule

- **Serializable schedule:** transaction'ların **bir serial yürütmesine** equivalent olan schedule.
- Her transaction tutarlılığı koruyorsa, **her serializable schedule tutarlılığı korur**.

İki olası serial schedule:

| Serial schedule | A | B |
|---|---|---|
| T1 → T2 | $500 \times 1.06 = 530$ | $100 \times 1.06 = 106$ |
| T2 → T1 | $424 + 100 = 524$ | $212 - 100 = 112$ |

- **Schedule 1** (530, 106) = T1 → T2 → **serializable**.
- **Schedule 2** (530, 112): T1 → T2 ile de (530, 106), T2 → T1 ile de (524, 112) aynı değil →
  **serializable değil**. (A, T1→T2 gibi; B, T2→T1 gibi davranmış: tutarsız.)

#### DBMS'in bakışı

DBMS aritmetiği görmez, sadece read/write'ları görür. Schedule 2:

| T1 | T2 |
|---|---|
| R(A) | |
| W(A) | |
| | R(A) |
| | W(A) |
| | R(B) |
| | W(B) |
| R(B) | |
| W(B) | |

### Interleaved execution'daki anomaliler

#### Reading uncommitted data (WR conflict, "dirty read")

| T1 | T2 |
|---|---|
| R(A) | |
| W(A) | |
| | R(A) |
| | W(A) |
| | C |
| R(B) | |
| W(B) | |
| Abort | |

- T2, T1'in **henüz commit etmediği** A değerini okudu. T1 abort ederse T2 var olmamış bir değere
  dayanarak commit etmiş olur.

#### Unrepeatable read (RW conflict)

| T1 | T2 |
|---|---|
| R(A) | |
| | R(A) |
| | W(A) |
| | C |
| R(A) | |
| W(A) | |
| C | |

- T1, A'yı iki kez okuyor ve **farklı** değerler görüyor (arada T2 değiştirdi). Ör. T1 "stokta 1
  ürün var" diye okur, T2 son ürünü satar, T1 tekrar okuyunca 0 görür ya da eski değere göre yazıp
  stoğu −1 yapar.

#### Overwriting uncommitted data (WW conflict)

| T1 | T2 |
|---|---|
| W(A) | |
| | W(A) |
| | W(B) |
| | C |
| W(B) | |
| C | |

- Sonuçta A'da **T2'nin**, B'de **T1'in** değeri var. Hiçbir serial sıra bunu üretmez
  (R&G'deki örnek: iki kişi aynı iki çalışanın maaşını aynı değere eşitlemeye çalışıyor → maaşlar
  farklı kalıyor). Bu **lost update**'in bir türü.

### Conflict serializability

- İki action **conflict** eder: farklı transaction'lara aittirler, **aynı objeye** erişirler ve
  **en az biri write**'tır (RW, WR, WW).
- **Conflict equivalent** iki schedule:
    - Aynı transaction'ların aynı action'larını içerir.
    - **Her conflict eden action çifti aynı sırada** yer alır.

**Örnek:** Schedule 1 ile Schedule 2 conflict equivalent mi?

| Schedule 1: T1 | Schedule 1: T2 | | Schedule 2: T1 | Schedule 2: T2 |
|---|---|---|---|---|
| R(A) | | | R(A) | |
| W(A) | | | W(A) | |
| | R(A) | | | R(A) |
| | W(A) | | R(B) | |
| R(B) | | | W(B) | |
| W(B) | | | | W(A) |
| | R(B) | | | R(B) |

- A üzerindeki conflict'ler: T1'in R(A), W(A)'sı her iki schedule'da T2'nin R(A), W(A)'sından önce.
- B üzerindeki conflict: T1'in W(B)'si her ikisinde T2'nin R(B)'sinden önce.
- T2'nin W(A)'sı ile T1'in R(B)/W(B)'si **farklı objeler** → conflict değil, yer değiştirebilir.
- Sonuç: **conflict equivalent**.

- **Conflict serializable:** $S$, **bir** serial schedule'a conflict equivalent ise.
    - Yukarıdaki Schedule 1, serial T1 → T2 [R(A) W(A) R(B) W(B) | R(A) W(A) R(B)] ile conflict
      equivalent → conflict serializable.

**Conflict serializable olmayan örnek:**

| T1 | T2 |
|---|---|
| R(A) | |
| W(A) | |
| | R(A) |
| | W(A) |
| | R(B) |
| | W(B) |
| R(B) | |
| W(B) | |

- A'ya göre T1 önce gelmeli (T1 → T2), B'ye göre T2 önce gelmeli (T2 → T1). Ne Serial1 (T1, T2)
  ne Serial2 (T2, T1) iki sırayı birden sağlar.

#### Precedence graph (serializability graph)

- Her transaction için bir node.
- $T_i$'nin $T_j$ ile conflict eden bir action'ı varsa ve $T_i$'ninki **önce** geliyorsa
  $T_i \rightarrow T_j$ edge'i.
- **Theorem:** schedule conflict serializable $\iff$ precedence graph'ı **acyclic** (ispat:
  contradiction ile). Acyclic ise graph'ın bir **topological sort**'u, equivalent serial sırayı verir.

Yukarıdaki örnek:

```text
         A (T1:W(A) -> T2:R(A))
   T1 -------------------------> T2
      <-------------------------
         B (T2:W(B) -> T1:R(B))
```

- Cycle var → **conflict serializable değil**.

**Algoritma:**

```text
CONFLICT-SERIALIZABLE(S):
    G = graph with one node per transaction
    for each pair of actions (a_i in Ti, a_j in Tj), i != j, a_i before a_j in S:
        if same object and (a_i is W or a_j is W):
            add edge Ti -> Tj
    if G has a cycle: return "NOT conflict serializable"
    return topological_sort(G)      # equivalent serial order
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

- Not: conflict serializability, serializability için **yeterli** ama gerekli değil (bazı
  serializable schedule'lar conflict serializable değildir; ör. "blind write" içerenler). Pratikte
  DBMS'ler conflict serializability'yi hedefler çünkü kontrol etmesi kolay.

### Lock-based concurrency control

![Concurrency control'ün rolü: client'lardan gelen transaction schedule'ları concurrency control modülünden geçer, servis edilecek request schedule'ı data access katmanına iletilir.](../../../DB/fig/B_cc_role.png)

- Her transaction bir objeyi **okumadan önce S (shared)**, **yazmadan önce X (exclusive)** lock almalı.
- S ya da X lock, obje artık gerekmeyince bırakılır.
    - Ör: `T1: S(A), R(A), Release_S(A), X(B), W(B), Release_X(B) …`
- **Uyumluluk:**
    - X, hem X hem S ile conflict eder: başka bir transaction'da X **ya da** S lock varsa kimse
      X lock alamaz.
    - Başka bir transaction'da X lock varsa kimse S lock alamaz.
    - S lock'lar birbiriyle conflict etmez: birden fazla transaction aynı objede S lock tutabilir.

| Tutulan → / İstenen ↓ | (yok) | S | X |
|---|---|---|---|
| S | Evet | Evet | Hayır |
| X | Evet | Hayır | Hayır |

- Bunu şöyle düşün: bir kitap okuma salonunda aynı kitabı istediği kadar kişi aynı anda **okuyabilir**
  (S). Ama biri kitabın üzerine **not yazacaksa** (X) kitabı tek başına alır; o yazarken kimse
  okuyamaz, okuyan varken de kimse yazamaz.

#### Lock management

- Lock ve unlock istekleri **lock manager** tarafından ele alınır.
- Veri yapısı: **lock table** (genelde obje id'si üzerinde hash table). Bir lock table entry'si:
    - Şu an lock tutan transaction sayısı,
    - Tutulan lock'un tipi (shared ya da exclusive),
    - **Lock request queue**'suna pointer.

```text
Lock table
  A : granted {T1:S, T2:S}   queue -> [T4: X]
  B : granted {T8:X}         queue -> [T3: S]
  C : ...
```

- Locking ve unlocking **atomic** operasyonlar olmalı (lock manager'ın kendisi latch/mutex ile korunur).
- **Lock upgrade:** S lock tutan bir transaction, X lock'a yükseltilebilir.

#### Strict 2PL

**Strict Two-Phase Locking (Strict 2PL) protokolü:**

1. Her transaction okumadan önce S, yazmadan önce X lock almalı.
2. Bir transaction'ın tuttuğu **bütün** lock'lar transaction **tamamlandığında** (commit/abort)
   bırakılır.
3. Bir transaction bir objede X lock tutuyorsa başka hiçbir transaction o objede lock (S ya da X)
   alamaz.

#### 2PL (non-strict)

1. Okumadan önce S, yazmadan önce X lock.
2. **Bir transaction herhangi bir lock'u bıraktıktan sonra yeni lock isteyemez.**
3. X lock tutulan objede başkası lock alamaz.

- İsim nereden? İki faz: **growing phase** (sadece lock al) ve **shrinking phase** (sadece bırak).
  Strict 2PL'de shrinking phase, commit anına sıkıştırılmış.

```text
 lock sayısı
   ^         2PL                     Strict 2PL
   |       /‾‾‾‾\                  /‾‾‾‾‾‾‾‾‾‾‾|
   |     /        \              /             |
   |   /            \          /               |
   +------------------> t    +-----------------+--> t
     growing   shrinking       growing      commit: hepsini bırak
```

| | 2PL | Strict 2PL |
|---|---|---|
| Lock bırakma | İlk unlock'tan sonra yeni lock yok | Hepsi commit/abort'ta |
| Conflict serializable schedule | Evet | Evet |
| Cascading abort'u önler | **Hayır** | **Evet** |
| Recoverable schedule garantisi | **Hayır** | **Evet** |
| Concurrency | Biraz daha fazla (lock'lar erken bırakılır) | Biraz daha az |

### Recoverable schedule ve cascading abort

#### Dirty read tekrar

| T1 | T2 |
|---|---|
| R(A) | |
| W(A) | |
| | R(A) |
| | R(B) |
| | W(B) |
| R(C) | |
| W(C) | |
| Abort | |

- T1 abort olursa ne olur? T2, T1'in yazdığı A'yı okudu → **T2'yi de abort etmemiz gerekir!**

#### Cascading abort

- $T_i$ abort edilirse bütün action'ları **undo** edilmeli.
- $T_j$, en son $T_i$'nin yazdığı bir objeyi okuduysa $T_j$ de abort edilmeli → **cascading abort**.

| T1 | T2 |
|---|---|
| R(A) | |
| W(A) | |
| | R(A) |
| | ... |
| R(B) | |
| Abort | |
| | Abort |

**Cascading abort nasıl önlenir?**

- Strict 2PL'de bütün lock'lar transaction'ın **sonunda** bırakılır. Bu şunu garanti eder:
  $T_i$ bir objeyi yazarsa, $T_j$ o objeyi ancak $T_i$ commit ya da abort **ettikten sonra** okuyabilir.
- Dolayısıyla **Strict 2PL cascading abort'ları önler.**

Strict 2PL altında aynı senaryo: T2, A için S lock'u bekler; T1 abort edip bütün lock'ları
bırakınca T2 A'nın **eski** (temiz) değerini okur.

| T1 | T2 |
|---|---|
| S(A), R(A) | |
| X(A), W(A) | |
| | S(A) → **bekler** |
| S(B), R(B) | |
| Abort, Release_all | |
| | R(A) (temiz değer) |

**2PL (non-strict) cascading abort'u önler mi?** Hayır:

| T1 | T2 |
|---|---|
| S(A), R(A) | |
| X(A), W(A) | |
| | S(A) → bekler |
| S(B), R(B) | |
| Release(A) | |
| | R(A) (**dirty**) |
| Abort, Release_all | |
| | → **abort edilmeli** |

- T1 bütün lock'larını aldıktan sonra A'yı bıraktı (2PL kuralına uygun), T2 dirty değeri okudu.

#### Recoverable schedule

| T1 | T2 |
|---|---|
| R(A) | |
| W(A) | |
| | R(A) |
| | W(A) |
| | Commit |
| R(B) | |
| W(B) | |
| Abort | |

- T1 abort olunca ne olur? T2, T1'in dirty değerini okuyup **commit etti**; commit edilmiş bir
  transaction geri alınamaz (durability). Bu schedule **recoverable değil**.
- **Recoverable schedule:** bir transaction $T$, $T$'nin okuduğu değerleri yazmış **bütün**
  transaction'lar commit edene kadar **commit edemez**.

Recoverable örnek (T2, T1 commit ettikten sonra commit ediyor):

| T1 | T2 |
|---|---|
| R(A) | |
| W(A) | |
| | R(A) |
| | W(A) |
| R(B) | |
| W(B) | |
| Commit | |
| | Commit |

Recoverable **olmayan** örnek (T1 henüz bitmemişken T2 commit):

| T1 | T2 |
|---|---|
| R(A) | |
| W(A) | |
| | R(A) |
| | W(A) |
| | Commit |
| R(B) | |
| W(B) ... | |

- **Strict 2PL recoverable schedule üretir:** $T_j$, $T_i$'nin yazdığı objeyi ancak $T_i$ bittikten
  sonra okuyabildiği için, okuduğu her değerin sahibi zaten commit etmiştir.
- **2PL (non-strict) recoverable schedule üretir mi?** Hayır:

| T1 | T2 |
|---|---|
| S(A), R(A) | |
| X(A), W(A) | |
| | S(A) → bekler |
| S(B), R(B) | |
| Release(A) | |
| | R(A) |
| | Commit |
| Abort | |

- Recoverable bir schedule'da da **cascading abort olabilir** (recoverable ≠ cascade-free):

| T1 | T2 | T3 |
|---|---|---|
| | | W(X) |
| | R(X) | |
| | W(Y) | |
| R(Y) | | |
| W(Z) | | |
| | | **Abort** |
| | **Abort** | |
| **Abort** | | |

- T3 abort → X'i okuyan T2 abort → T2'nin yazdığı Y'yi okuyan T1 abort. Kimse commit etmediği için
  schedule recoverable, ama abort'lar zincirleme.

| Schedule sınıfı | Koşul | Strict 2PL üretir mi? |
|---|---|---|
| Recoverable | T, okuduğu değeri yazanlar commit edince commit eder | Evet |
| Avoids cascading aborts (ACA) | T sadece **commit edilmiş** değerleri okur | Evet |
| Strict | Commit edilmemiş değeri ne okur ne üstüne yazar | Evet |

#### MySQL'de commit modları

- **Autocommit on** (varsayılan): her bir SQL komutu ayrı bir transaction.
- **Autocommit off:** yeni transaction `START TRANSACTION` ile başlar, `COMMIT` ya da `ROLLBACK`
  ile biter.

### Deadlocks

- **Deadlock:** lock'ları birbirinin bırakmasını bekleyen transaction'lardan oluşan **cycle**.
- Bunu şöyle düşün: dar bir köprüye iki taraftan aynı anda giren iki araba. İkisi de diğerinin geri
  çekilmesini bekler; biri geri çekilmezse (abort) sonsuza kadar beklerler.
- İki yaklaşım: **deadlock prevention** ve **deadlock detection**.

#### Deadlock detection

- **Wait-for graph** oluştur:
    - Node'lar transaction'lar.
    - $T_i$, $T_j$'nin bir lock'u bırakmasını bekliyorsa $T_i \rightarrow T_j$ edge'i.
- Wait-for graph'ta **periyodik olarak cycle** ara. Cycle varsa bir transaction'ı (victim) abort et.

**Örnek:**

| Adım | T1 | T2 | T3 | T4 | Yeni edge |
|---|---|---|---|---|---|
| 1 | S(A), R(A) | | | | |
| 2 | | X(B), W(B) | | | |
| 3 | S(B) → bekler | | | | T1 → T2 |
| 4 | | | S(C), R(C) | | |
| 5 | | X(C) → bekler | | | T2 → T3 |
| 6 | | | | X(B) → bekler | T4 → T2 |
| 7 | | | X(A) → bekler | | T3 → T1 |

```text
   T1 ------> T2 <------ T4
    ^          |
    |          v
    +-------- T3
```

- Adım 7'den sonra $T_1 \rightarrow T_2 \rightarrow T_3 \rightarrow T_1$ cycle'ı → **DEADLOCK!**
  T4 cycle'da değil ama T2'yi beklediği için o da takılı.

```text
DEADLOCK-DETECT(waits_for):
    for each node T: color[T] = WHITE
    for each node T with color WHITE:
        if DFS(T): return "deadlock"         # gri node'a dönen edge = cycle
DFS(T):
    color[T] = GRAY
    for each U in waits_for[T]:
        if color[U] == GRAY: return True
        if color[U] == WHITE and DFS(U): return True
    color[T] = BLACK; return False
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

#### Deadlock prevention

- **Timestamp'e dayalı öncelik** ata (eski transaction = daha küçük timestamp = **daha yüksek öncelik**).
  $T_i$, $T_j$'nin tuttuğu bir lock'u istiyor. İki politika:
    - **Wait-Die:** $T_i$'nin önceliği yüksekse $T_i$ **bekler**; değilse $T_i$ **abort** olur (ölür).
    - **Wound-Wait:** $T_i$'nin önceliği yüksekse $T_j$ **abort** olur ($T_i$ onu "yaralar");
      değilse $T_i$ **bekler**.
- Bir transaction yeniden başlarsa **orijinal timestamp'ine** sahip olduğundan emin ol (yoksa hep
  genç kalır ve **starvation** yaşar; orijinal timestamp ile zamanla en eski olur ve kazanır).

| | $T_i$ daha eski (yüksek öncelik) | $T_i$ daha genç |
|---|---|---|
| Wait-Die | $T_i$ bekler | $T_i$ abort (die) |
| Wound-Wait | $T_j$ abort (wound) | $T_i$ bekler |

- Neden deadlock olmaz? Wait-Die'da sadece **eski → genç** yönünde bekleme olur; Wound-Wait'te
  sadece **genç → eski**. Bekleme hep tek yönlü olduğu için cycle oluşamaz.
- Hatırlama ipucu: Wait-Die'da yaşlı sabırlı (bekler), genç ölür. Wound-Wait'te yaşlı sabırsız
  (genci yaralar), genç bekler. Her iki durumda **abort olan hep genç**.

### Multiple granularity locking

- Hangi granularity'de lock'layacağına karar vermek zor (tuple mı, page mi, tablo mu?).
- Karar vermek zorunda **kalmamalısın**!
- Data "container"ları iç içe: **Database** ⊃ **Tables** ⊃ **Pages** ⊃ **Tuples**.

**Çözüm: yeni lock modları ve bir protokol (intention lock'lar):**

- Transaction'ların her seviyede lock almasına izin ver, ama özel bir protokolle:
    - Bir item'ı lock'lamadan önce, transaction onun **bütün ancestor**'larına "intention lock"
      koymalı.
    - Unlock: özelden genele (**bottom-up**).
- Modlar: **IS** (intention shared), **IX** (intention exclusive), **S**, **X** ve **SIX**
  (aynı anda S ve IX gibi).

**Uyumluluk matrisi** (✓ = uyumlu):

| | (yok) | IS | IX | S | SIX | X |
|---|---|---|---|---|---|---|
| **IS** | ✓ | ✓ | ✓ | ✓ | ✓ | |
| **IX** | ✓ | ✓ | ✓ | | | |
| **S** | ✓ | ✓ | | ✓ | | |
| **SIX** | ✓ | ✓ | | | | |
| **X** | ✓ | | | | | |

(Slayttaki matris IS, IX, S, X içeriyor; SIX satırı/sütunu R&G'den eklendi.)

**Multiple granularity lock protokolü:**

- Her transaction hiyerarşinin **root**'undan başlar.
- Bir node'da **S ya da IS** almak için parent'ta **IS ya da IX** tutmalı.
    - Parent'ta **SIX** ya da **S** tutuyorsa? → Alt node'larda S/IS'e gerek yok: parent'taki S
      (SIX'in S kısmı) zaten bütün alt ağacı okuma hakkı veriyor.
- Bir node'da **X, IX ya da SIX** almak için parent'ta **IX ya da SIX** tutmalı.
- Lock'lar **bottom-up** sırayla bırakılmalı.
- Protokol doğrudur: doğrudan hiyerarşinin yaprak seviyesinde lock almaya **equivalent**.

**Örnekler:**

- T1, R'yi tarıyor ve birkaç tuple'ı update ediyor: R'de **SIX** alır, sonra tuple'larda tekrar
  tekrar S alır, ara sıra tuple'da X'e upgrade eder.
- T2, index kullanarak R'nin sadece bir kısmını okuyor: R'de **IS**, tuple'larda tekrar tekrar **S**.
- T3, R'nin tamamını okuyor: R'de **S**. Ya da T2 gibi davranabilir; hangisinin seçileceğine
  **lock escalation** ile karar verilebilir (çok sayıda tuple lock'u birikince tablo lock'una geç).

### Optimistic CC (Kung-Robinson)

- Locking **konservatif** bir yaklaşım: conflict'leri baştan önler. Dezavantajları:
    - Lock management overhead'i.
    - Deadlock detection/resolution.
    - Çok kullanılan objelerde lock contention.
- Conflict'ler **nadirse**, lock almayıp commit'ten **önce** conflict kontrolü yaparak daha fazla
  concurrency kazanabiliriz.
- Bunu şöyle düşün: Google Docs'ta herkes kendi kopyasında yazıyor; kaydederken "bu arada biri aynı
  paragrafı değiştirmiş mi?" diye bakılıyor. Değiştirmişse senin değişikliğin reddedilip baştan
  yapman isteniyor.

**Kung-Robinson modeli:** transaction'ların üç fazı var:

1. **READ:** transaction DB'den okur, ama değişiklikleri objelerin **private kopyalarına** yapar.
2. **VALIDATE:** conflict kontrolü.
3. **WRITE:** local kopyalardaki değişiklikleri **public** yap.

#### Validation

- Conflict olmadığını garanti etmeye **yeterli** koşulları test et.
- Her transaction'a bir numeric id (timestamp) verilir; id, **READ fazının sonunda**, validation
  başlamadan hemen önce atanır.
- $\text{ReadSet}(T_i)$: $T_i$'nin okuduğu objeler. $\text{WriteSet}(T_i)$: $T_i$'nin değiştirdiği objeler.
- $T_i < T_j$ olan her $i, j$ çifti için **aşağıdaki testlerden biri** sağlanmalı:

**Test 1:** $T_i$, $T_j$ başlamadan **tamamen bitmiş**.

```text
Ti: |--R--|--V--|--W--|
Tj:                      |--R--|--V--|--W--|
```

**Test 2:** $T_i$, $T_j$ **Write** fazına başlamadan bitmiş **ve**
$\text{WriteSet}(T_i) \cap \text{ReadSet}(T_j) = \emptyset$.

```text
Ti: |--R--|--V--|--W--|
Tj:          |-----R-----|--V--|--W--|
```

- $T_j$ dirty data okuyor mu? Hayır, okuduğu hiçbir şeyi $T_i$ yazmadı.
- $T_i$, $T_j$'nin yazdıklarının üstüne yazıyor mu? Hayır, $T_i$'nin write'ı $T_j$'ninkinden önce bitti.

**Test 3:** $T_i$, Read fazını $T_j$'den **önce** bitiriyor **ve**
$\text{WriteSet}(T_i) \cap \text{ReadSet}(T_j) = \emptyset$ **ve**
$\text{WriteSet}(T_i) \cap \text{WriteSet}(T_j) = \emptyset$.

```text
Ti: |--R--|--V--|-----W-----|
Tj:    |-----R-----|--V--|--W--|
```

- Write fazları çakışabildiği için write set'lerin de ayrık olması gerekiyor.

```text
VALIDATE(Tj):
    for each committed-or-validating Ti with Ti < Tj:
        if Ti finished before Tj started: continue                          # Test 1
        if Ti finished before Tj's write phase and WS(Ti) ∩ RS(Tj) = ∅: continue   # Test 2
        if Ti finished read before Tj's read ended
           and WS(Ti) ∩ RS(Tj) = ∅ and WS(Ti) ∩ WS(Tj) = ∅: continue        # Test 3
        abort and restart Tj
    enter WRITE phase
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

#### Optimistic CC'nin overhead'leri

- Her transaction için ReadSet ve WriteSet'e okuma/yazma aktivitesi kaydedilmeli; bu set'ler
  oluşturulup yok edilmeli.
- Validation sırasında conflict kontrolü yapılmalı ve validate edilmiş write'lar "global" yapılmalı.
    - **Critical section** concurrency'yi azaltabilir.
    - Write'ları global yapma şeması objelerin **clustering**'ini bozabilir.
- Validation'dan geçemeyen transaction'lar **restart** edilir: o ana kadarki iş boşa gider,
  temizlik gerekir.

| | Pessimistic (locking, 2PL) | Optimistic (Kung-Robinson) |
|---|---|---|
| Varsayım | Conflict sık | Conflict nadir |
| Conflict ne zaman fark edilir? | Erişim anında (bekle) | Commit'ten önce (validate) |
| Kaybedilen | Bekleme süresi, deadlock | Restart edilen iş |
| İyi olduğu yer | Yoğun yazma, hot spot'lar | Çoğunlukla okuma, düşük contention |

### Kısa bakış: MySQL (InnoDB)

- Autocommit kapatmak: `SET AUTOCOMMIT=0;`
- Kullanıcı session'dan koparsa transaction **rollback** edilir ve biter.
- **Savepoint**'ler (slaytta "check points" deniyor; recovery'deki checkpoint ile karıştırma):

```sql
SAVEPOINT POINTA;
ROLLBACK TO POINTA;
RELEASE SAVEPOINT POINTA;
```

> Not: bu komutlar ders slaytından alındı (dokümantasyondan değil).

- MySQL concurrency control için hem **lock** hem **multi-versioning** kullanır.
- Isolation level:

```sql
SET [GLOBAL | SESSION] TRANSACTION ISOLATION LEVEL
    {READ UNCOMMITTED | READ COMMITTED | REPEATABLE READ | SERIALIZABLE};
```

> Not: bu sözdizimi ders slaytından alındı (dokümantasyondan değil).

- `GLOBAL`: mevcut session'dan **sonraki** bütün session'lar için. `SESSION`: mevcut session'daki
  bütün sonraki transaction'lar için. Hiçbiri yoksa: mevcut session'daki **bir sonraki** transaction için.

**Isolation level'lar (InnoDB):**

| Level | Plain `SELECT` | Write'lar (`UPDATE`/`DELETE`/locking read) | Olası anomaliler |
|---|---|---|---|
| READ UNCOMMITTED | Nonlocking, commit edilmemiş versiyonu görebilir | Row lock alır | Dirty read |
| READ COMMITTED | Her statement için yeni snapshot (MVCC) | Sadece index record'ları lock'lar (gap lock yok) | Unrepeatable read, phantom |
| REPEATABLE READ (**varsayılan**) | Transaction'daki ilk okumanın snapshot'ı | Range taramalarında gap/next-key lock | Standartta phantom mümkün; InnoDB'de snapshot okuma ve next-key lock'lar çoğu phantom'u engeller |
| SERIALIZABLE | Autocommit kapalıysa `SELECT ... FOR SHARE`'e çevrilir (locking) | Lock | Yok; deadlock mümkün, lock bekleme timeout'u aşılınca rollback |

- Slayttaki "READ UNCOMMITTED/READ COMMITTED kilit kullanmaz" ifadesi sadece **okumalar** için
  doğru; InnoDB her seviyede yazmalar için row lock alır (bkz. düzeltmeler).

**Row level locking:**

```sql
SELECT * FROM tablename LOCK IN SHARE MODE;
SELECT * FROM tablename FOR UPDATE;
```

> Not: bu komutlar ders slaytından alındı (dokümantasyondan değil). MySQL 8.0+'da
> `LOCK IN SHARE MODE` yerine `FOR SHARE` tercih ediliyor.

- `SELECT ... LOCK IN SHARE MODE` / `FOR SHARE`: tabloda **IS**, okunan satırlarda **S** lock.
- `SELECT ... FOR UPDATE`: tabloda **IX**, satırlarda **X** lock. (Multiple granularity locking'in
  birebir uygulaması.)
- **Deadlock avoidance:** tabloları (ve satırları) **hep aynı sırada** lock'la.

MySQL dokümanından intention lock uyumluluk matrisi (satır: istenen, sütun: tutulan):

| | X | IX | S | IS |
|---|---|---|---|---|
| **X** | Conflict | Conflict | Conflict | Conflict |
| **IX** | Conflict | Compatible | Conflict | Compatible |
| **S** | Conflict | Conflict | Compatible | Compatible |
| **IS** | Conflict | Compatible | Compatible | Compatible |

> Kaynak: [17.7.1 InnoDB Locking](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html) — MySQL 8.4 Reference Manual (tablo içeriği aynen; "istenen/tutulan" etiketi eklendi)

#### SQL ile index oluşturma (slayttan)

```sql
CREATE INDEX student_indx1 ON STUDENT (SID)
CREATE INDEX student_indx2 ON STUDENT (NAME)
CREATE INDEX student_indx3 ON STUDENT (NAME,SURNAME)
DROP INDEX student_indx1 ON STUDENT
ALTER TABLE STUDENT DROP INDEX student_indx2
```

> Not: bu komutlar ders slaytından alındı; MySQL'de `DROP INDEX` için `ON tablo` zorunlu olduğundan
> eklendi (PostgreSQL'de `DROP INDEX student_indx1` tek başına geçerli).

- `student_indx3` bir **composite** (çok kolonlu) index: search key = (NAME, SURNAME). B+ tree'de
  önce NAME'e, eşitlikte SURNAME'e göre sıralı; sadece SURNAME ile yapılan arama bu index'in
  sırasından yararlanamaz.

### Sık yapılan hatalar / sınav tuzakları

- **Serial ≠ serializable.** Serial: araya girme yok. Serializable: bir serial schedule'a equivalent.
- Precedence graph'ta **aynı transaction**'ın action'ları ya da **iki read** arasında edge çizmek:
  conflict = farklı transaction + aynı obje + en az bir write.
- Edge yönünü ters çizmek: **önce gelen → sonra gelen**.
- "2PL cascading abort'u önler" demek: önlemez; **Strict** 2PL önler.
- "Recoverable ise cascading abort olmaz" demek: olabilir (T3 → T2 → T1 örneği).
- 2PL'de "lock bıraktıktan sonra" yeni lock istemek: protokol ihlali.
- Wait-Die / Wound-Wait'te kimin abort olduğunu karıştırmak: her iki politikada da **abort olan
  genç** transaction; restart'ta **orijinal timestamp** korunur.
- Wait-for graph'ta edge yönü: **bekleyen → lock'u tutan**.
- Multiple granularity'de bottom-up yerine top-down unlock.
- Optimistic CC'de id'nin transaction başlarken atandığını sanmak: **Read fazının sonunda** atanır.
- Banka örneğinde T2 → T1 serial sonucunu $B = 106$ yazmak: doğrusu $200 \times 1.06 - 100 = 112$.

### Endüstride

#### PostgreSQL'de transaction'lar

```sql
BEGIN;
UPDATE accounts SET balance = balance - 100.00
    WHERE name = 'Alice';
-- etc etc
COMMIT;
```

```sql
BEGIN;
UPDATE accounts SET balance = balance - 100.00
    WHERE name = 'Alice';
SAVEPOINT my_savepoint;
UPDATE accounts SET balance = balance + 100.00
    WHERE name = 'Bob';
-- oops ... forget that and use Wally's account
ROLLBACK TO my_savepoint;
UPDATE accounts SET balance = balance + 100.00
    WHERE name = 'Wally';
COMMIT;
```

> Kaynak: [3.4. Transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html) — PostgreSQL 19 Documentation

- Isolation level seçmek (`SET TRANSACTION` sözdizimi):

```sql
SET TRANSACTION transaction_mode [, ...]
SET TRANSACTION SNAPSHOT snapshot_id
SET SESSION CHARACTERISTICS AS TRANSACTION transaction_mode [, ...]

where transaction_mode is one of:

    ISOLATION LEVEL { SERIALIZABLE | REPEATABLE READ | READ COMMITTED | READ UNCOMMITTED }
    READ WRITE | READ ONLY
    [ NOT ] DEFERRABLE
```

```sql
BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ;
SELECT pg_export_snapshot();
 pg_export_snapshot
---------------------
 00000003-0000001B-1
(1 row)
```

> Kaynak: [SET TRANSACTION](https://www.postgresql.org/docs/current/sql-set-transaction.html) — PostgreSQL 19 Documentation (Synopsis ve Examples)

#### Isolation level'lar ve anomaliler (PostgreSQL)

| Isolation Level | Dirty Read | Nonrepeatable Read | Phantom Read | Serialization Anomaly |
|---|---|---|---|---|
| Read uncommitted | Allowed, but not in PG | Possible | Possible | Possible |
| Read committed | Not possible | Possible | Possible | Possible |
| Repeatable read | Not possible | Not possible | Allowed, but not in PG | Possible |
| Serializable | Not possible | Not possible | Not possible | Not possible |

> Kaynak: [13.2. Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html) — PostgreSQL 19 Documentation, Table 13.1

- PostgreSQL'de varsayılan seviye **Read Committed**; Read Uncommitted istense de içeride Read
  Committed gibi davranır (sadece üç farklı seviye implement edilmiş).
- **Phantom:** aynı `WHERE` koşuluyla tekrar sorgulayınca **yeni satırların** belirmesi (başka
  bir transaction o koşula uyan satır insert etmiş). Tek tek tuple lock'ları bunu önleyemez; ya
  predicate/range lock (InnoDB'nin next-key lock'u) ya da snapshot gerekir.

#### Endüstride: 2PL vs MVCC/SSI

Derste gördüğümüz model (Strict 2PL) okuyucularla yazıcıları **birbirine bekletir**. Modern
sistemlerin çoğu bunun yerine **MVCC** (multi-version concurrency control) kullanır:

- **MVCC:** her yazma, satırın **yeni bir versiyonunu** oluşturur; eski versiyon bir süre kalır.
  Her SQL statement (ya da transaction) verinin bir **snapshot**'ını görür, verinin o anki durumundan
  bağımsız olarak. PostgreSQL dokümanının ifadesiyle, MVCC'de "reading never blocks writing and
  writing never blocks reading."
  ([13.1. Introduction](https://www.postgresql.org/docs/current/mvcc-intro.html))
- **Snapshot Isolation (SI)** = PostgreSQL'in Repeatable Read'i: dirty read, nonrepeatable read ve
  phantom yok; ama **write skew** gibi serialization anomalileri mümkün → SI **serializable değil**.
- **SSI (Serializable Snapshot Isolation):** PostgreSQL'in Serializable seviyesi. Snapshot
  Isolation'ın üzerine, concurrent transaction'lar arasındaki **read/write dependency**'leri izleyen
  **predicate lock**'lar ekler. Bu lock'lar **bloklamaz** (deadlock'a da yol açamaz); sadece tehlikeli
  bir dependency kombinasyonu oluşursa transaction'lardan birini `ERROR: could not serialize access
  due to read/write dependencies among transactions` ile **rollback** eder. Yani SSI aslında
  optimistic CC ile 2PL'in bir karışımı.
- Dokümandaki örnek (`mytab`): A, `class = 1` satırlarının toplamını (30) `class = 2` olarak insert
  eder; B aynı anda `class = 2`'nin toplamını (300) `class = 1` olarak insert eder. Repeatable Read'de
  ikisi de commit eder (hiçbir serial sıra bu sonucu vermez); Serializable'da biri geri alınır.

```text
 class | value
-------+-------
     1 |    10
     1 |    20
     2 |   100
     2 |   200
```

```sql
SELECT SUM(value) FROM mytab WHERE class = 1;
```

> Kaynak: [13.2. Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html) — PostgreSQL 19 Documentation, 13.2.3 Serializable Isolation Level

| | Strict 2PL (ders modeli) | MVCC + SI | MVCC + SSI |
|---|---|---|---|
| Okuyucu yazıcıyı bekletir mi? | Evet (S vs X) | Hayır | Hayır |
| Serializable mı? | Evet (conflict serializable) | **Hayır** (write skew) | Evet |
| Conflict çözümü | Bekleme, deadlock'ta abort | İlk yazan kazanır (write-write) | Serialization failure → retry |
| Uygulama ne yapmalı? | Deadlock hatasında retry | Anomaliyi bilmeli / explicit lock | Serialization failure'da **retry** |
| Örnek sistemler | SQL Server (varsayılan lock-based), DB2 | Oracle "serializable", PG Repeatable Read, InnoDB RR okumaları | PostgreSQL Serializable, CockroachDB |

#### Explicit locking ve deadlock (PostgreSQL)

- Row-level lock modları: `FOR UPDATE`, `FOR NO KEY UPDATE`, `FOR SHARE`, `FOR KEY SHARE`.
- Table-level lock modları: `ACCESS SHARE` (`SELECT` alır), `ROW SHARE`, `ROW EXCLUSIVE`
  (`UPDATE`/`DELETE`/`INSERT` alır), `SHARE UPDATE EXCLUSIVE`, `SHARE`, `SHARE ROW EXCLUSIVE`,
  `EXCLUSIVE`, `ACCESS EXCLUSIVE`. `ROW SHARE`/`ROW EXCLUSIVE`, derste gördüğümüz IS/IX intention
  lock'ların karşılığı gibi düşünülebilir.
- Dokümandaki deadlock örneği (iki transaction aynı iki hesabı ters sırada update ediyor):

İlk transaction:

```sql
UPDATE accounts SET balance = balance + 100.00 WHERE acctnum = 11111;
```

İkinci transaction:

```sql
UPDATE accounts SET balance = balance + 100.00 WHERE acctnum = 22222;
UPDATE accounts SET balance = balance - 100.00 WHERE acctnum = 11111;
```

Sonra ilk transaction:

```sql
UPDATE accounts SET balance = balance - 100.00 WHERE acctnum = 22222;
```

> Kaynak: [13.3. Explicit Locking](https://www.postgresql.org/docs/current/explicit-locking.html) — PostgreSQL 19 Documentation, 13.3.4 Deadlocks

| T1 | T2 | Wait-for graph |
|---|---|---|
| X(11111), update | | |
| | X(22222), update | |
| | X(11111) → bekler | T2 → T1 |
| X(22222) → bekler | | T1 → T2 → **cycle** |

- PostgreSQL deadlock'ları **otomatik tespit eder** (wait-for graph ile, `deadlock_timeout` kadar
  bekledikten sonra) ve transaction'lardan **birini abort ederek** çözer; hangisinin abort edileceği
  önceden kestirilemez.
- Dokümanın tavsiyesi derstekiyle aynı: deadlock'a karşı en iyi savunma, bütün uygulamaların birden
  çok objeyi **tutarlı bir sırada** lock'lamasıdır (bu örnekte: hep küçük `acctnum`'dan başla).
- Data engineering pratiği: ETL job'larında uzun transaction'lar hem lock'ları hem eski MVCC
  versiyonlarını (PostgreSQL'de VACUUM'u bloklar) tutar; batch'leri küçük transaction'lara böl,
  Serializable kullanıyorsan uygulamaya **retry** döngüsü koy.

### Kaynaklar

- Ramakrishnan, R. & Gehrke, J. (2003). *Database Management Systems* (3rd ed.). McGraw-Hill.
  Ch. 16 (Overview of Transaction Management), Ch. 17 (Concurrency Control).
  [Kitabın resmî sayfası](https://pages.cs.wisc.edu/~dbbook/)
- Lewis, P. M., Bernstein, A. J. & Kifer, M. (2002). *Databases and Transaction Processing: An
  Application-Oriented Approach*. Addison-Wesley. (Mimari şekillerin kaynağı.)
- Eswaran, K. P., Gray, J. N., Lorie, R. A. & Traiger, I. L. (1976). The Notions of Consistency and
  Predicate Locks in a Database System. *CACM*, 19(11), 624–633.
  [doi:10.1145/360363.360369](https://doi.org/10.1145/360363.360369)
- Kung, H. T. & Robinson, J. T. (1981). On Optimistic Methods for Concurrency Control. *ACM TODS*,
  6(2), 213–226. [doi:10.1145/319566.319567](https://doi.org/10.1145/319566.319567)
- Rosenkrantz, D. J., Stearns, R. E. & Lewis, P. M. (1978). System Level Concurrency Control for
  Distributed Database Systems. *ACM TODS*, 3(2), 178–198 (wait-die / wound-wait).
  [doi:10.1145/320251.320260](https://doi.org/10.1145/320251.320260)
- Cahill, M. J., Röhm, U. & Fekete, A. D. (2008). Serializable Isolation for Snapshot Databases.
  *Proc. ACM SIGMOD 2008*, 729–738. [doi:10.1145/1376616.1376690](https://doi.org/10.1145/1376616.1376690)
- Ports, D. R. K. & Grittner, K. (2012). Serializable Snapshot Isolation in PostgreSQL. *PVLDB*,
  5(12), 1850–1861. [arXiv:1208.4179](https://arxiv.org/abs/1208.4179)
- PostgreSQL Global Development Group. *PostgreSQL 19 Documentation*:
  [Transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html),
  [MVCC Introduction](https://www.postgresql.org/docs/current/mvcc-intro.html),
  [Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html),
  [Explicit Locking](https://www.postgresql.org/docs/current/explicit-locking.html),
  [SET TRANSACTION](https://www.postgresql.org/docs/current/sql-set-transaction.html).
- Oracle. *MySQL 8.4 Reference Manual*:
  [Transaction Isolation Levels](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html),
  [InnoDB Locking](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html).
