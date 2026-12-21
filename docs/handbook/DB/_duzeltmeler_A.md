# Düzeltmeler — DB, parça A (Bölüm 1–19)

- [5.1] Slaytta: "Implementation: IBM's System R, by Chamberlain et. al." → Doğrusu: "Chamberlin" (Donald D. Chamberlin; Astrahan et al. 1976, Chamberlin & Boyce 1974).
- [5.3] Slaytta: "SQL-92 (major revision, current standard)" → Doğrusu: güncel standart SQL:2023 (ISO/IEC 9075:2023); SQL-92'den sonra SQL:1999, 2003, 2006, 2008, 2011, 2016, 2023 geldi.
- [5.3] Slaytta: `WHERE ... E.grade=“A”` → Doğrusu: `E.grade = 'A'` (SQL'de string sabiti tek tırnak; çift tırnak identifier'dır — PostgreSQL docs, 4.1.1/4.1.2.1).
- [5.4] Slaytta: `CREATE TABLE Students (sid: CHAR(20), ...)` → Doğrusu: `sid CHAR(20)` (iki nokta üst üste SQL sözdizimi değil); `ADD COLUMN firstYear: integer` → `ADD COLUMN firstYear INTEGER`.
- [5.5] Slaytta: `(sid CHAR(20) cid CHAR(20), ...` → Doğrusu: `sid CHAR(20),` (virgül eksik, sözdizimi hatası).
- [5.6] Slaytta: foreign key "Must correspond to primary key of the second relation" → Doğrusu: SQL'de referans verilen kolonlar primary key ya da UNIQUE constraint'li kolonlar olabilir (PostgreSQL docs 5.5.5).
- [5.8] Slaytta: "Given YoungStudents, but not Students or Enrolled..." → Doğrusu: view'ın adı `YoungActiveStudents`.
- [5 Quiz 2 Q4] Quizde: Enroll'da `sid` PK'nin parçasıyken `ON UPDATE SET NULL` isteniyor → Not: PK kolonu NOT NULL olduğundan bu eylem PostgreSQL'de hata verir; çözüm olarak surrogate key önerildi.
- [5 Quiz 2 Q9] Quizde: sid 53688 ile yeni tuple ekleme → Not: 53688 instance'ta zaten var (Shero), INSERT PK ihlaliyle reddedilir.
- [6.2] Slaytta: `Works_In(ssn CHAR(1), ...)` → Doğrusu: `ssn CHAR(11)` (FK kolonu, referans verdiği Employees.ssn CHAR(11) ile aynı tipte olmalı).
- [6.4/6.5/6.9] Slaytta: `FOREIGN KEY (ssn) REFERENCES Employees, ON DELETE ...` → Doğrusu: virgülsüz `REFERENCES Employees ON DELETE ...` (ON DELETE, FK tanımının parçası; virgül sözdizimi hatası). Ayrıca `PRIMARY KEY (policyid).` / `PRIMARY KEY (pname, policyid).` → nokta yerine virgül.
- [7.4] Slaytta: "Union (∪) Tuples in relation 1 and in relation 2." → Doğrusu: "relation 1'de VEYA relation 2'de olan tuple'lar" ("and" intersection'ın tanımı) (Ramakrishnan & Gehrke 4.2.2).
- [8.7] Slaytta: schema `STUDENTS(SID, NAME, AGE, GPA)` → Doğrusu (instance'a göre): `STUDENTS(SID, SNAME, GPA)`; son soru "Q6" diye tekrar numaralanmış → Q8.
- [8 Quiz 3 Q5(c)] Quizde: R'de sid 22 (S'de yok) → Not: sonuç boş küme çıkar; Quiz 4 Q2(a)'daki düzeltme (22 → 28) uygulanarak çözüldü.
