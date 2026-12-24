---
course: DB
course_title: "Database Systems (CS 306)"
title: "8. Relational Algebra — Örnek Sorgular ve Alıştırmalar"
language: tr
source: DB/08_ra_ornekler_alistirmalar.md
covers:
  - "Sailors–Reserves–Boats üzerinde klasik RA sorguları (boat #103, red boat, red **and** green, all boats)"
  - "Neden \"isimleri kesiştirmek\" yanlış cevap verir"
  - "Company şeması (EMPLOYEE / DEPARTMENT / WORKSIN) üzerinde 13 sorgu: max, \"iki ya da daha fazla\", \"tam olarak bir\","
  - "RA Review Exercise: STUDENTS / COURSES / ENROLL alıştırmaları"
  - "Quiz 3, Quiz 4 (RA kısmı) ve Quiz 5 Q5 çözümleri"
sections:
  - {line: 38, title: "8.1 Örnek instance'lar (Ramakrishnan & Gehrke Fig. 4.15–4.17)"}
  - {line: 102, title: "8.2 Boat #103'ü rezerve eden sailor'ların adları"}
  - {line: 145, title: "8.3 Red boat rezerve eden sailor'ların adları"}
  - {line: 162, title: "8.4 Red **and** green boat rezerve eden sailor'lar"}
  - {line: 209, title: "8.5 Tüm boat'ları rezerve eden sailor'lar (division)"}
  - {line: 232, title: "8.6 Company şeması üzerinde alıştırmalar"}
  - {line: 349, title: "8.7 RA Review Exercise: STUDENTS / COURSES / ENROLL"}
  - {line: 407, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 416, title: "Endüstride"}
  - {line: 423, title: "Quiz soruları ve çözümleri"}
  - {line: 499, title: "Kaynaklar"}
---

## 8. Relational Algebra — Örnek Sorgular ve Alıştırmalar

**Bu bölümde:**

- Sailors–Reserves–Boats üzerinde klasik RA sorguları (boat #103, red boat, red **and** green, all boats)
- Neden "isimleri kesiştirmek" yanlış cevap verir
- Company şeması (EMPLOYEE / DEPARTMENT / WORKSIN) üzerinde 13 sorgu: max, "iki ya da daha fazla", "tam olarak bir",
  "hepsi"
- RA Review Exercise: STUDENTS / COURSES / ENROLL alıştırmaları
- Quiz 3, Quiz 4 (RA kısmı) ve Quiz 5 Q5 çözümleri

### 8.1 Örnek instance'lar (Ramakrishnan & Gehrke Fig. 4.15–4.17)

Sailors $S3$:

| sid | sname | rating | age |
|---|---|---|---|
| 22 | Dustin | 7 | 45.0 |
| 29 | Brutus | 1 | 33.0 |
| 31 | Lubber | 8 | 55.5 |
| 32 | Andy | 8 | 25.5 |
| 58 | Rusty | 10 | 35.0 |
| 64 | Horatio | 7 | 35.0 |
| 71 | Zorba | 10 | 16.0 |
| 74 | Horatio | 9 | 35.0 |
| 85 | Art | 3 | 25.5 |
| 95 | Bob | 3 | 63.5 |

Reserves $R2$:

| sid | bid | day |
|---|---|---|
| 22 | 101 | 10/10/98 |
| 22 | 102 | 10/10/98 |
| 22 | 103 | 10/8/98 |
| 22 | 104 | 10/7/98 |
| 31 | 102 | 11/10/98 |
| 31 | 103 | 11/6/98 |
| 31 | 104 | 11/12/98 |
| 64 | 101 | 9/5/98 |
| 64 | 102 | 9/8/98 |
| 74 | 103 | 9/8/98 |

Boats $B1$:

| bid | bname | color |
|---|---|---|
| 101 | Interlake | blue |
| 102 | Interlake | red |
| 103 | Clipper | green |
| 104 | Marine | red |

- Dikkat: iki tane **Horatio** var (64 ve 74). Bu bilerek konmuş; 8.4'teki tuzak buradan çıkıyor.

```sql
CREATE TABLE Sailors  (sid INTEGER PRIMARY KEY, sname VARCHAR(20), rating INTEGER, age REAL);
CREATE TABLE Boats    (bid INTEGER PRIMARY KEY, bname VARCHAR(20), color VARCHAR(10));
CREATE TABLE Reserves (sid INTEGER REFERENCES Sailors, bid INTEGER REFERENCES Boats, day DATE,
                       PRIMARY KEY (sid, bid, day));

INSERT INTO Sailors VALUES
  (22,'Dustin',7,45.0),(29,'Brutus',1,33.0),(31,'Lubber',8,55.5),(32,'Andy',8,25.5),
  (58,'Rusty',10,35.0),(64,'Horatio',7,35.0),(71,'Zorba',10,16.0),(74,'Horatio',9,35.0),
  (85,'Art',3,25.5),(95,'Bob',3,63.5);
INSERT INTO Boats VALUES
  (101,'Interlake','blue'),(102,'Interlake','red'),(103,'Clipper','green'),(104,'Marine','red');
INSERT INTO Reserves VALUES
  (22,101,'1998-10-10'),(22,102,'1998-10-10'),(22,103,'1998-10-08'),(22,104,'1998-10-07'),
  (31,102,'1998-11-10'),(31,103,'1998-11-06'),(31,104,'1998-11-12'),
  (64,101,'1998-09-05'),(64,102,'1998-09-08'),(74,103,'1998-09-08');
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. Bölüm 9–12'deki SQL sorguları da bu
> tablolar üzerinde çalışır.

### 8.2 Boat #103'ü rezerve eden sailor'ların adları

- Solution 1 (tek ifade):

$$
\pi_{sname}\big((\sigma_{bid=103}\,Reserves) \bowtie Sailors\big)
$$

- Solution 2 (ara sonuçlara ad vererek, $\rho$ ile):

$$
\rho(Temp1,\ \sigma_{bid=103}\,Reserves)
$$

$$
\rho(Temp2,\ Temp1 \bowtie Sailors)
$$

$$
\pi_{sname}(Temp2)
$$

- Solution 3 (önce join, sonra selection):

$$
\pi_{sname}\big(\sigma_{bid=103}(Reserves \bowtie Sailors)\big)
$$

- Üçü de aynı sonucu verir; Solution 1 daha verimli (önce seç, sonra join: daha küçük ara sonuç). Optimizer
  Solution 3'ü verse bile Solution 1'e çevirir (selection pushdown).
- Sonuç: $\sigma_{bid=103}$ → sid 22, 31, 74 → **Dustin, Lubber, Horatio**.

```sql
SELECT S.sname
FROM   Sailors S JOIN Reserves R ON S.sid = R.sid
WHERE  R.bid = 103;
--  sname
-- ---------
--  Dustin
--  Lubber
--  Horatio
```

### 8.3 Red boat rezerve eden sailor'ların adları

- Boat rengi bilgisi sadece Boats'ta → ekstra bir join gerekir:

$$
\pi_{sname}\big((\sigma_{color='red'}\,Boats) \bowtie Reserves \bowtie Sailors\big)
$$

- Daha verimli çözüm (her adımda gereksiz sütunları at):

$$
\pi_{sname}\Big(\pi_{sid}\big((\pi_{bid}\,\sigma_{color='red'}\,Boats) \bowtie Res\big) \bowtie Sailors\Big)
$$

- **Query optimizer bunu birinci çözümden kendisi bulabilir!**
- Red boat'lar 102, 104 → rezerve edenler 22, 31, 64 → **Dustin, Lubber, Horatio** (64 numaralı Horatio).

### 8.4 Red **and** green boat rezerve eden sailor'lar

- Doğru cevap ("bu cevaba ne dersin?"):

$$
\rho\big(Tempred,\ \pi_{sid}((\sigma_{color='red'}\,Boats) \bowtie Reserves)\big)
$$

$$
\rho\big(Tempgreen,\ \pi_{sid}((\sigma_{color='green'}\,Boats) \bowtie Reserves)\big)
$$

$$
\pi_{sname}\big((Tempred \cap Tempgreen) \bowtie Sailors\big)
$$

- Tempred = {22, 31, 64}, Tempgreen = {22, 31, 74} → kesişim {22, 31} → **Dustin, Lubber**. Doğru.
- "Peki bu?" (yanlış cevap):

$$
\pi_{sname}(Tmp1 \bowtie Sailors) \cap \pi_{sname}(Tmp2 \bowtie Sailors)
$$

- Tmp1 (red) isimleri = {Dustin, Lubber, Horatio}, Tmp2 (green) isimleri = {Dustin, Lubber, Horatio} → kesişim
  {Dustin, Lubber, **Horatio**}. **Yanlış!** 64 numaralı Horatio sadece red, 74 numaralı Horatio sadece green
  rezerve etti; hiçbir Horatio ikisini birden yapmadı.
- Ders: kesişimi **key** (`sid`) üzerinden al, isim üzerinden değil. İsim unique değil.
- Bunu şöyle düşün: "hem matematik hem fizik dersini geçen öğrenciler" listesini numara yerine isimle çıkarırsan,
  matematiği geçen Ali ile fiziği geçen başka bir Ali'yi aynı kişi sanırsın.
- "Red **or** green" sorusunda ise $\cup$ kullanılır ya da selection'da $color='red' \lor color='green'$ yazılır.
  "And" için tek bir selection'da $color='red' \land color='green'$ yazmak **boş küme** verir (bir boat'un iki rengi
  olamaz).

```sql
SELECT S.sname
FROM   Sailors S
WHERE  S.sid IN (SELECT R.sid FROM Reserves R JOIN Boats B USING (bid) WHERE B.color = 'red'
                 INTERSECT
                 SELECT R.sid FROM Reserves R JOIN Boats B USING (bid) WHERE B.color = 'green');
--  sname
-- --------
--  Dustin
--  Lubber
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 8.5 Tüm boat'ları rezerve eden sailor'lar (division)

- Division'ın input relation'larının schema'ları **dikkatle seçilmeli**:

$$
\rho\big(Tempsids,\ (\pi_{sid,bid}\,Reserves) / (\pi_{bid}\,Boats)\big)
$$

$$
\pi_{sname}(Tempsids \bowtie Sailors)
$$

- $\pi_{sid,bid}$ şart: Reserves'te `day` de var; $\pi$ almadan bölersen "her boat'u **aynı gün** rezerve
  etmiş" gibi anlamsız bir şey sorarsın.
- Sonuç: sid 22 (101, 102, 103, 104'ün hepsi) → **Dustin**. 31'de 101 yok.
- Tüm **Interlake** boat'larını rezerve edenler için sadece böleni değiştir:

$$
\ldots / \pi_{bid}(\sigma_{bname='Interlake'}\,Boats)
$$

- Interlake = {101, 102} → 22 ve 64 → **Dustin, Horatio** (64).

### 8.6 Company şeması üzerinde alıştırmalar

Schema:

- `EMPLOYEE(NAME, SSN, BDATE, ADDRESS, SALARY)`
- `DEPARTMENT(DNAME, DNUMBER, MGRSSN)` — `MGRSSN` → `EMPLOYEE.SSN`
- `WORKSIN(SSN, DNUMBER, HOURS)` — `DNUMBER` → `DEPARTMENT.DNUMBER`, `SSN` → `EMPLOYEE.SSN`

Kısaltmalar: $E$ = EMPLOYEE, $D$ = DEPARTMENT, $W$ = WORKSIN.

1. Maaşı 30000'den büyük çalışanların adları:

$$
\pi_{NAME}(\sigma_{SALARY > 30000}\,E)
$$

2. Department 5'te çalışanların SSN'leri:

$$
\pi_{SSN}(\sigma_{DNUMBER = 5}\,W)
$$

3. Department 5'te çalışanların adları:

$$
\pi_{NAME}\big((\sigma_{DNUMBER=5}\,W) \bowtie E\big)
$$

4. SSN'i 4321 olan çalışanın yönettiği department'ların adları:

$$
\pi_{DNAME}(\sigma_{MGRSSN = 4321}\,D)
$$

5. Bir department'ın manager'ı olan çalışanların adları:

$$
\pi_{NAME}(E \bowtie_{E.SSN = D.MGRSSN} D)
$$

6. SSN'i 4321 olan çalışanın yönettiği bir department'ta çalışanların SSN'leri:

$$
\pi_{SSN}\big(W \bowtie \pi_{DNUMBER}(\sigma_{MGRSSN=4321}\,D)\big)
$$

7. Aynı sorgu, adlarla:

$$
\pi_{NAME}\Big(E \bowtie \pi_{SSN}\big(W \bowtie \pi_{DNUMBER}(\sigma_{MGRSSN=4321}\,D)\big)\Big)
$$

8. Bir department'ta çalışanların SSN'leri:

$$
\pi_{SSN}(W)
$$

9. **İki ya da daha fazla** department'ta çalışanların SSN'leri — WORKSIN'i kendisiyle eşle, aynı kişi farklı
   department:

$$
\rho(W1, W),\quad \rho(W2, W)
$$

$$
TwoOrMore = \pi_{W1.SSN}\big(\sigma_{W1.SSN = W2.SSN \land W1.DNUMBER \ne W2.DNUMBER}(W1 \times W2)\big)
$$

10. **Tam olarak bir** department'ta çalışanlar = en az bir − iki ya da daha fazla:

$$
\pi_{SSN}(W) - TwoOrMore
$$

11. **Tam olarak iki** department'ta çalışanlar = iki ya da daha fazla − üç ya da daha fazla:

$$
ThreeOrMore = \pi_{W1.SSN}\big(\sigma_{W1.SSN=W2.SSN=W3.SSN \land W1.DNUMBER \ne W2.DNUMBER \land
W1.DNUMBER \ne W3.DNUMBER \land W2.DNUMBER \ne W3.DNUMBER}(W1 \times W2 \times W3)\big)
$$

$$
TwoOrMore - ThreeOrMore
$$

12. **Tüm** department'larda çalışanlar (division):

$$
\pi_{SSN, DNUMBER}(W) / \pi_{DNUMBER}(D)
$$

13. **En yüksek maaşı** alanların SSN'leri — RA'da `MAX` yok; "benden daha çok kazanan biri var" olanları ele:

$$
\rho(E1, E),\quad \rho(E2, E)
$$

$$
\pi_{SSN}(E) - \pi_{E1.SSN}\big(\sigma_{E1.SALARY < E2.SALARY}(E1 \times E2)\big)
$$

- Kalıp: "en büyük" = hepsi − (kendisinden büyüğü olanlar). "En küçük" için $<$ yerine $>$.
- Kalıp: "en az $k$" = $k$ kopya + kopyalar arasında farklılık koşulu. "Tam $k$" = (en az $k$) − (en az $k+1$).

```sql
-- 13: en yüksek maaş (SQL'de aggregation ile kolay)
SELECT SSN FROM EMPLOYEE WHERE SALARY = (SELECT MAX(SALARY) FROM EMPLOYEE);

-- 13: RA'daki "hepsi − daha büyüğü olanlar" mantığının birebir çevirisi
SELECT SSN FROM EMPLOYEE
EXCEPT
SELECT E1.SSN FROM EMPLOYEE E1, EMPLOYEE E2 WHERE E1.SALARY < E2.SALARY;
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 8.7 RA Review Exercise: STUDENTS / COURSES / ENROLL

Schema: `STUDENTS(SID, SNAME, GPA)`, `COURSES(CID, CNAME)`, `ENROLL(SID, CID, GRADE)`. (Slaytın schema satırında
`STUDENTS(SID, NAME, AGE, GPA)` yazıyor, ama instance'ta `AGE` yok ve kolon `SNAME`; instance'a göre yazdım.)

| SID | SNAME | GPA |
|---|---|---|
| S1 | Ali | 2.0 |
| S2 | Sara | 3.5 |
| S3 | Ahmet | 2.5 |
| S4 | Ayse | 4.0 |

| CID | CNAME |
|---|---|
| CS306 | DB |
| CS307 | OS |
| CS300 | DS |

| SID | CID | GRADE |
|---|---|---|
| S1 | CS306 | A |
| S1 | CS307 | B |
| S1 | CS300 | C |
| S2 | CS300 | A |
| S2 | CS306 | F |
| S2 | CS307 | A |
| S3 | CS300 | B |

Kısaltmalar: $St$ = STUDENTS, $C$ = COURSES, $En$ = ENROLL.

| # | Soru | RA | Sonuç |
|---|---|---|---|
| Q1 | Bir derse kayıtlı öğrencilerin ID'leri | $\pi_{SID}(En)$ | S1, S2, S3 |
| Q2 | Bir derse kayıtlı öğrencilerin adları | $\pi_{SNAME}(St \bowtie En)$ | Ali, Sara, Ahmet |
| Q3 | CS306'ya kayıtlıların adları | $\pi_{SNAME}(St \bowtie \sigma_{CID='CS306'}En)$ | Ali, Sara |
| Q4 | Bir ya da daha fazla derse kayıtlı ID'ler | $\pi_{SID}(En)$ (Q1 ile aynı) | S1, S2, S3 |
| Q5 | İki ya da daha fazla derse kayıtlı ID'ler | aşağıda | S1, S2 |
| Q6 | Tam olarak bir derse kayıtlı ID'ler | $Q4 - Q5$ | S3 |
| Q7 | Tüm derslere kayıtlı ID'ler | $\pi_{SID,CID}(En) / \pi_{CID}(C)$ | S1, S2 |
| Q8 | En yüksek GPA'lı ID'ler | aşağıda | S4 |

(Slaytta son soru da "Q6" diye numaralanmış; sıraya göre Q8.)

- Q5:

$$
\pi_{E1.SID}\big(\sigma_{E1.SID = E2.SID \land E1.CID \ne E2.CID}(\rho(E1, En) \times \rho(E2, En))\big)
$$

- Q8:

$$
\pi_{SID}(St) - \pi_{T1.SID}\big(\sigma_{T1.GPA < T2.GPA}(\rho(T1, St) \times \rho(T2, St))\big)
$$

- Kontrol Q7: S1 → {306, 307, 300} hepsi var; S2 → {300, 306, 307} hepsi var; S3 → sadece 300. Sonuç {S1, S2}.
- S4 (Ayse) hiçbir derse kayıtlı değil → Q1–Q7'nin hiçbirinde çıkmaz, ama Q8'in cevabı o.

### Sık yapılan hatalar / sınav tuzakları

- "Red and green" için tek selection'da `color='red' AND color='green'` yazmak → boş küme.
- Kesişimi isim üzerinden almak (iki Horatio).
- "En büyük"ü RA'da `MAX` ile yazmak; temel RA'da aggregation yok.
- "Tam olarak bir"i "en az bir" ile karıştırmak; fark işlemini unutmak.
- Division'dan önce bölünenin $\pi_{sid,bid}$'ini almamak (`day` kalırsa sonuç bozulur).
- Self-join'de $\rho$ ile kopyalara ad vermeyi unutmak; $W \times W$'de hangi `SSN` hangisi belli olmaz.

### Endüstride

- "Exactly $k$" ve "for all" sorguları gerçek hayatta çok sık: "tüm zorunlu eğitimleri tamamlayan çalışanlar",
  "tüm ürün kategorilerinden alım yapmış müşteriler". Pratikte `GROUP BY ... HAVING COUNT(DISTINCT ...)` ile yazılır.
- "En yüksek X"i analitikte genelde window function ile yazarsın: `RANK() OVER (ORDER BY salary DESC) = 1`
  (eşitlikleri de korur).

### Quiz soruları ve çözümleri

#### Quiz 3 — Relational Algebra

- **Q1.** CS306 projesini tek başına yapabilir misin? → İdari soru.
- **Q2.** Diagram'da ne yanlış? `Employees`'e bir `did` attribute'u, `Departments`'a bir `ssn` attribute'u
  eklenmiş. **Hata:** ER'da foreign key attribute'u yazılmaz; ilişkiyi zaten `Works_In` relationship'i temsil eder.
  `did` ve `ssn` burada gereksiz (redundant) ve yanıltıcı (bir çalışan birden çok department'ta çalışabildiği için
  tek bir `did` attribute'u M:N ilişkiyi de bozar). **Neden yapılmış:** öğrenci relational model / tablo kafasıyla
  (FK kolonu) düşünmüş; ER aşamasında henüz tablo yok.
- **Q3.** Semboller: selection $\sigma$, projection $\pi$, cross-product $\times$, equi-join $\bowtie_{a=b}$ (ya da
  $\bowtie_{sid}$), natural join $\bowtie$.
- **Q4.** $S$ = {28 yuppy 9 35.0, 31 lubber 8 55.5, 44 guppy 5 35.0, 58 rusty 10 35.0}.
    - (a) Sadece selection: $\sigma_{rating > 8}(S)$ → yuppy, rusty. "Sailors whose rating is greater than 8."
    - (b) Sadece projection: $\pi_{sname, age}(S)$ → 4 satır. "Names and ages of all sailors."
    - (c) İç içe: $\pi_{sname}(\sigma_{age = 35.0}(S))$ → yuppy, guppy, rusty. "Names of sailors who are 35 years
      old."
- **Q5.** $R$ = {(22, 101, 10/10/96), (58, 103, 11/12/96)}.
    - (a) Key: $(sid, bid, day)$ — aynı sailor aynı boat'u farklı günlerde rezerve edebilir. (Kitabın varsayımı;
      "bir boat günde bir kez" kuralı varsa $(bid, day)$ da candidate key olur.)
    - (b) $\pi_{sid}(\sigma_{bid=101}(R))$ → {22}.
    - (c) $\pi_{sname}(\sigma_{bid=101}(R) \bowtie S)$ → **boş!** 22 numaralı sailor $S$'te yok (dangling
      reference; FK olsaydı bu satır girilemezdi). Quiz 4 Q2(a) bu kaydı **28** yaparak düzeltiyor; o zaman cevap
      yuppy.
    - (d) $\pi_{sname}(S \bowtie R)$ → düzeltilmiş R ile {yuppy, rusty}.
    - (e) $\pi_{sid}(S) - \pi_{sid}(R)$ → düzeltilmiş R ile {31, 44}.
    - (f) $\pi_{sid}(S) - \pi_{S1.sid}(\sigma_{S1.rating < S2.rating}(\rho(S1,S) \times \rho(S2,S)))$ → {58}.
    - (g) (f)'yi $S$ ile join'le, $\pi_{sname}$ → rusty.
    - (h) Aynı kalıp, `age` ile: $\pi_{sid}(S) - \pi_{S1.sid}(\sigma_{S1.age < S2.age}(\ldots))$ → {31}.
    - (i) lubber.
- **Q6.** EMPLOYEE / DEPARTMENT / WORKSIN:
    - (a) $\pi_{NAME}(\sigma_{SALARY < 20000}(E))$
    - (b) $\pi_{NAME}(\sigma_{DNUMBER=5}(W) \bowtie E)$
    - (c) $\pi_{NAME}\big(E \bowtie (\pi_{SSN}(E) - \pi_{E1.SSN}(\sigma_{E1.SALARY < E2.SALARY}(\rho(E1,E) \times
      \rho(E2,E))))\big)$
    - (d) $\pi_{MGRSSN}(\sigma_{DNUMBER=5}(D))$
    - (e) $\pi_{NAME}(E \bowtie_{SSN = MGRSSN} \sigma_{DNUMBER=5}(D))$
    - (f) $\pi_{SSN}(W)$
    - (g) 8.6 madde 9 ($TwoOrMore$).
    - (h) $\pi_{SSN}(W) - TwoOrMore$.
- **Q7.** (Sayfa 1) $S3$, $R2$, $B1$ üzerinde:
    - (a) Tüm boat'ların bid'leri: $\pi_{bid}(B1)$ → {101, 102, 103, 104}.
    - (b) Tüm boat'ları rezerve eden sid'ler → {22} (31'in 101'i yok; 64'ün 103 ve 104'ü yok; 74'ün sadece 103'ü var).
    - (c) Adları → **Dustin**.
- **Q8.** Division'ı Q7 üzerinden çalışmak: $\pi_{sid,bid}(R2) / \pi_{bid}(B1) = \{22\}$.
- **Q9.** Division'ı temel operatörlerle kurmak:
    - (a) "Tüm sailor'lar tüm boat'ları rezerve etmiş" gibi bir instance: $\rho(SR,\ \pi_{sid}(S3) \times
      \pi_{bid}(B1))$ → $10 \times 4 = 40$ tuple.
    - (b) SR'de olup R2'de olmayan çiftler: $SR - \pi_{sid,bid}(R2)$ → $40 - 10 = 30$ tuple (R2'deki 10 çiftin hepsi
      farklı ve hepsi SR'de).
    - (c) (b)'de görünen sid'ler, **en az bir boat'u rezerve etmemiş** sailor'lardır (diskalifiye).
      $\pi_{sid}(b)$ = {29, 31, 32, 58, 64, 71, 74, 85, 95}.
    - (d) Gerçekten tüm boat'ları rezerve edenler: $\pi_{sid}(S3) - \pi_{sid}(SR - \pi_{sid,bid}(R2))$ → {22}.
    - (e) Adları: $\pi_{sname}\big((\pi_{sid}(S3) - \pi_{sid}(SR - \pi_{sid,bid}(R2))) \bowtie S3\big)$ → Dustin.

#### Quiz 4 (RA kısmı: Q1–Q4)

- **Q1.** Semboller: $\sigma$, $\pi$, $\times$, $\bowtie_{c}$ (eşitlik), $\bowtie$.
- **Q2.** $S$ = Quiz 3'teki S2; $R$ = {(22, 101, 10/10/96), (58, 103, 11/12/96)}.
    - (a) Sorunlu kayıt: $R$'deki **sid 22** — $S$'te 22 numaralı sailor yok (referential integrity ihlali,
      dangling reference). Düzeltme: **28** yap (öğrencinin kâğıdındaki düzeltme de bu). Düzeltilmiş R:
      {(28, 101, 10/10/96), (58, 103, 11/12/96)}.
    - (b) Rating'i 8'den büyük sailor'ların rezerve ettiği bid'ler: $\pi_{bid}(\sigma_{rating > 8}(S) \bowtie R)$
      → yuppy (9) → 101, rusty (10) → 103 → **{101, 103}**.
    - (c) 35'ten yaşlı ve bir boat rezerve etmiş sailor adları: $\pi_{sname}(\sigma_{age > 35}(S) \bowtie R)$ →
      35'ten yaşlı tek kişi lubber (55.5), rezervasyonu yok → **boş küme**.
    - (d) En yüksek rating'li sid: Quiz 3 Q5(f) → **{58}**.
- **Q3.** = Quiz 3 Q7: (a) {101, 102, 103, 104}, (b) {22}, (c) Dustin.
- **Q4.** Division: $\pi_{sid,bid}(R2) / \pi_{bid}(B1) = \{22\}$.

#### Quiz 5 Q5 — Division'ı adım adım kurmak

- Quiz 3 Q9 ile birebir aynı soru; cevaplar: (a) $\rho(SR, \pi_{sid}(Sailors) \times \pi_{bid}(Boats))$,
  (b) $SR - \pi_{sid,bid}(R2)$, (c) bu sid'ler en az bir boat'u kaçırmış sailor'lar, (d) $\pi_{sid}(Sailors) -
  \pi_{sid}(SR - \pi_{sid,bid}(R2)) = \{22\}$, (e) $\pi_{sname}(\ldots \bowtie Sailors)$ = Dustin.

### Kaynaklar

- Ramakrishnan & Gehrke, *Database Management Systems*, 3rd ed. — Section 4.2.6 (More Examples of Algebra
  Queries), Fig. 4.15–4.17. [Kitap sayfası](https://pages.cs.wisc.edu/~dbbook/)
- Elmasri & Navathe, *Fundamentals of Database Systems* — Company database şeması (Chapter 8, Relational Algebra).
- Silberschatz, Korth, Sudarshan, *Database System Concepts*, 7th ed. — Chapter 2. [db-book.com](https://db-book.com/)
