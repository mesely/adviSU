---
course: DB
course_title: "Database Systems (CS 306)"
title: "Tree-Structured Index'ler: ISAM ve B+ Tree"
language: tr
source: DB/21_tree_structured_indexes.md
covers:
  - "Range search problemi ve \"index file üstüne index file\" fikri"
  - "ISAM: static tree index, overflow page'ler, insert/delete örnekleri"
  - "B+ tree: order $d$, %50 minimum occupancy, height-balanced yapı, pratikte kapasite hesabı"
  - "B+ tree insert (copy up vs push up) ve delete (redistribution vs merge) adım adım"
  - "Bulk loading ve neden tekrar tekrar insert'ten iyi olduğu"
  - "PostgreSQL'de B-tree index (fillfactor, deduplication = Alternative 3)"
sections:
  - {line: 38, title: "Hatırlatma: index ve data entry"}
  - {line: 48, title: "Range search ve \"index file\" fikri"}
  - {line: 67, title: "ISAM (Indexed Sequential Access Method)"}
  - {line: 171, title: "B+ Tree: en yaygın kullanılan index"}
  - {line: 384, title: "Bulk loading"}
  - {line: 435, title: "Özet"}
  - {line: 460, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 474, title: "Endüstride"}
  - {line: 517, title: "Quiz soruları ve çözümleri"}
  - {line: 655, title: "Kaynaklar"}
---

## Tree-Structured Index'ler: ISAM ve B+ Tree

**Bu bölümde:**

- Range search problemi ve "index file üstüne index file" fikri
- ISAM: static tree index, overflow page'ler, insert/delete örnekleri
- B+ tree: order $d$, %50 minimum occupancy, height-balanced yapı, pratikte kapasite hesabı
- B+ tree insert (copy up vs push up) ve delete (redistribution vs merge) adım adım
- Bulk loading ve neden tekrar tekrar insert'ten iyi olduğu
- PostgreSQL'de B-tree index (fillfactor, deduplication = Alternative 3)

### Hatırlatma: index ve data entry

- Index, **search key** field'ları üzerindeki selection'ları hızlandırır. Search key ≠ key.
- Data entry $k^*$ için üç alternatif (bkz. önceki bölüm): (1) data record'un kendisi,
  (2) $\langle k, \text{rid} \rangle$, (3) $\langle k, \text{rid listesi} \rangle$.
- Alternatif seçimi, indexing tekniğinden bağımsız (orthogonal).
- **Tree-structured** indexing tekniği hem **range search** hem **equality search** destekler.
    - **ISAM:** static yapı.
    - **B+ tree:** dynamic yapı; insert ve delete'lere zarifçe (gracefully) uyum sağlar.

### Range search ve "index file" fikri

- Soru: "gpa > 3.0 olan bütün öğrencileri bul".
- Data sorted file'daysa: binary search ile ilk eşleşen öğrenciyi bul, sonra sırayla tara.
- Sorun: binary search'ün maliyeti yüksek olabilir ($\log_2 B$ I/O, her adım ayrı bir page okuması).
- Basit fikir: bir **index file** oluştur. Her data page için bir entry: $\langle k_i, \text{page } i \rangle$.
    - Binary search'ü artık **daha küçük** index file üzerinde yaparsın.

```text
Index File:   [ k1 | k2 | ... | kN ]
                |    |          |
Data File:   Page1 Page2  ...  PageN
```

- Index file da büyük olabilir. O zaman aynı fikri **tekrar tekrar** uygula: index'in üstüne index,
  onun üstüne index... Sonuç bir ağaç: işte **ISAM**.
- Bunu şöyle düşün: kalın bir sözlükte önce sırttaki harf etiketlerine (A, B, C...), sonra sayfa
  başlarındaki "ilk kelime–son kelime" başlıklarına bakarsın. Her seviye aramayı daraltan bir index.

### ISAM (Indexed Sequential Access Method)

Yapı:

- **Non-leaf (index) page**'ler index entry tutar: $\langle P_0, K_1, P_1, K_2, P_2, \dots, K_m, P_m \rangle$.
    - $P_i$: alt seviyedeki bir page'e pointer. $K_i$: ayraç key.
    - $P_{i-1}$'in gösterdiği alt ağaçtaki key'ler $< K_i$, $P_i$'nin gösterdikleri $\geq K_i$.
- **Leaf page**'ler data entry'leri tutar.
- Leaf seviyesinin altında **overflow page**'ler olabilir (primary leaf page dolunca).

```text
                 [ P0 | K1 | P1 | K2 | P2 | ... | Km | Pm ]     <- index entry'ler
                   /        |          |              \
   Non-leaf pages ...      ...        ...             ...
   Leaf (primary) pages:  [....] [....] [....] ... [....]
   Overflow pages:                 [..]                [..]
```

#### ISAM hakkında notlar

- **File creation:** önce leaf (data) page'ler search key'e göre sıralı ve **ardışık** allocate edilir;
  sonra index page'ler; sonra overflow page'ler için alan.
- **Index entry:** $\langle \text{search key value}, \text{page id} \rangle$; aramayı leaf page'lerdeki
  data entry'lere **yönlendirir** (direct).
- **Search:** root'tan başla, key karşılaştırmalarıyla leaf'e in. Maliyet:

$$
\text{Cost}_{\text{search}} = \log_F N
$$

- $F$: index page başına entry sayısı (fanout), $N$: leaf page sayısı.
- Binary search $\log_2 N$ iken ISAM $\log_F N$; $F$ yüzlerce olduğu için fark çok büyük.
- **Insert:** data entry'nin ait olduğu leaf'i bul, oraya koy (doluysa overflow page'e).
- **Delete:** leaf'ten bul ve sil; bir overflow page boşaldıysa de-allocate et.
- **Static tree structure:** insert/delete **sadece leaf page'leri** etkiler. Index seviyeleri
  hiç değişmez.

#### Örnek ISAM tree

Her node 2 entry tutabiliyor.

```text
                         Root
                        [ 40 ]
                 /                 \
           [ 20 | 33 ]          [ 51 | 63 ]
          /     |     \        /     |     \
   [10*,15*] [20*,27*] [33*,37*] [40*,46*] [51*,55*] [63*,97*]
```

- Soru (slayt): neden "next-leaf-page" pointer'ına gerek yok?
    - Cevap: leaf page'ler oluşturulurken disk'te **ardışık** allocate edildi ve yapı static olduğu
      için bu sıra hiç bozulmuyor. Bir sonraki leaf, fiziksel olarak bir sonraki page.

**Insert 23\*:** 23, [20\*, 27\*] leaf'ine ait (20 ≤ 23 < 33), leaf dolu → overflow page açılır.

```text
   [10*,15*] [20*,27*] [33*,37*] [40*,46*] [51*,55*] [63*,97*]     <- primary leaf pages
                 |
              [23*]                                                 <- overflow page
```

**Sonra 48\*, 41\*, 42\* insert:** üçü de [40\*, 46\*] leaf'ine ait (40 ≤ k < 51), leaf dolu.

- 48\* → yeni overflow page [48\*].
- 41\* → aynı overflow page'e: [48\*, 41\*] (overflow page içinde sıralama zorunlu değil).
- 42\* → overflow page dolu → zincire ikinci overflow page: [42\*].

```text
   [10*,15*] [20*,27*] [33*,37*] [40*,46*] [51*,55*] [63*,97*]
                 |                   |
              [23*]              [48*,41*]
                                     |
                                  [42*]
```

**Delete 42\*:** ikinci overflow page boşalır → de-allocate edilir.

```text
   [10*,15*] [20*,27*] [33*,37*] [40*,46*] [51*,55*] [63*,97*]
                 |                   |
              [23*]              [48*,41*]
```

**Delete 51\*:** leaf [51\*, 55\*] → [55\*]. Index'teki 51 **kalır** (index static).

**Delete 97\*:** leaf [63\*, 97\*] → [63\*].

```text
                         Root
                        [ 40 ]
                 /                 \
           [ 20 | 33 ]          [ 51 | 63 ]
          /     |     \        /     |     \
   [10*,15*] [20*,27*] [33*,37*] [40*,46*] [55*] [63*]
                 |                   |
              [23*]              [48*,41*]
```

- Dikkat: **51 index seviyesinde var ama leaf'te yok.** ISAM'de bu normal; index entry'ler sadece
  yönlendirme (separator) işi görür, verinin varlığını garanti etmez.
- Sorun: çok insert gelirse overflow chain'ler uzar, arama $\log_F N$ + zincir uzunluğu olur.
  Veri boyutu ve dağılımı sabit kalmıyorsa ISAM performansı bozulur.

### B+ Tree: en yaygın kullanılan index

- **Balanced tree:** bütün leaf'ler aynı derinlikte (height-balanced).
- Insert/delete maliyeti $\log_F N$ ($F$ = fanout, $N$ = leaf page sayısı); ağaç her zaman
  height-balanced kalır.
- **Minimum %50 occupancy** (root hariç). Her node $d \leq m \leq 2d$ entry içerir.
  $d$'ye ağacın **order**'ı denir.
    - Root: en az 1 key (leaf değilse), en çok $2d$.
- Equality ve range search'ü verimli destekler.
- İki katman:
    - **Index entries** (üst seviyeler): "direct search", yani aramayı yönlendirir.
    - **Data entries** (leaf seviyesi): "sequence set"; leaf'ler birbirine **doubly linked list** ile
      bağlı. Range search'te ilk leaf'i bulup sağa doğru yürürsün.

Bunu şöyle düşün: ISAM bir binanın sabit kat planı; kiracı artınca bodruma (overflow) kat ekliyorsun.
B+ tree ise kendini büyüten bir bina: bir kat dolunca odayı ikiye bölüyor, gerekirse en üste yeni
kat çıkıyor; ama her daireye aynı sayıda merdivenle ulaşılıyor.

#### Örnek B+ tree ($d = 2$, node başına en çok 4 key)

```text
                               Root
                     [ 13 | 17 | 24 | 30 ]
          /          |          |          |           \
 [2*,3*,5*,7*] [14*,16*] [19*,20*,22*] [24*,27*,29*] [33*,34*,38*,39*]
```

- Arama root'tan başlar, key karşılaştırmaları leaf'e götürür (ISAM'deki gibi).
- Kural: key $k$ için, $K_i \leq k < K_{i+1}$ olan $P_i$ pointer'ını izle.
- **5\* ara:** $5 < 13$ → en soldaki leaf → bulundu.
- **15\* ara:** $13 \leq 15 < 17$ → [14\*, 16\*] → yok. Leaf'te olmadığı için ağaçta **olmadığını
  kesin biliyoruz** (data entry'ler sadece leaf'lerde).
- **24\* ve büyük her şey:** $24 \leq k < 30$ → [24\*, 27\*, 29\*] leaf'ini bul, sonra linked list
  üzerinden sağa yürüyerek [33\*, ...] leaf'ini de oku.

#### B+ tree'ler pratikte

- Tipik order: $d = 100$. Tipik fill-factor: %67.
- Ortalama fanout: $2d \times 0.67 \approx 133$.
- Tipik kapasiteler:

$$
\text{Height 4: } 133^4 = 312{,}900{,}721 \text{ kayıt}, \qquad
\text{Height 3: } 133^3 = 2{,}352{,}637 \text{ kayıt}
$$

- Üst seviyeler çoğu zaman buffer pool'da tutulabilir (8 KB page varsayımıyla):

| Seviye | Page sayısı | Boyut |
|---|---|---|
| Level 1 | 1 | 8 KB |
| Level 2 | 133 | ≈ 1 MB |
| Level 3 | $133^2 = 17{,}689$ | ≈ 138 MB |

- Yani ilk 3 seviye RAM'deyse, 300 milyon kayıtlık bir tabloda bir arama ≈ 1–2 disk I/O.

#### B+ tree'ye data entry insert

1. Doğru leaf $L$'yi bul.
2. Data entry'yi $L$'ye koy.
3. $L$'de yer varsa → **bitti**.
4. Yoksa $L$'yi **split** et ($L$ ve yeni node $L_2$):
    - Entry'leri eşit dağıt, **ortadaki key'i copy up** et (key leaf'te de kalır).
    - $L_2$'yi gösteren index entry'yi $L$'nin parent'ına ekle.
5. Bu **recursive** olabilir: parent da dolarsa o da split olur.
    - Index node split ederken entry'leri eşit dağıt ama ortadaki key'i **push up** et
      (key index node'da kalmaz, sadece yukarı çıkar). Leaf split ile farkı bu.
6. Split'ler ağacı büyütür; **root split** height'ı 1 artırır.
    - Ağaç ya **genişler** ya da **tepeden** bir seviye uzar (asla aşağıdan uzamaz → hep balanced).

**Copy up vs push up neden farklı?**

- Leaf'te key, **data entry**'nin kendisi. Leaf'ten silersen veriyi kaybedersin → kopyası yukarı çıkar.
- Index node'da key sadece **ayraç** (separator). Alt node'larda aynı ayracı tutmaya gerek yok;
  yukarı taşımak yeterli. Tutsaydın $m+1$ pointer / $m$ key dengesi bozulurdu.

```text
B+TREE-INSERT(root, k*):
    L = leaf where k belongs
    insert k* into L (sorted)
    if |L| <= 2d: return
    split L into L (first d entries) and L2 (remaining d+1 entries)
    sep = first key of L2                  # COPY UP: sep stays in L2
    INSERT-INTO-PARENT(L, sep, L2)

INSERT-INTO-PARENT(N, sep, N2):
    if N is root: make new root [N | sep | N2]; return     # height + 1
    P = parent(N); insert (sep, N2) into P after N
    if |P.keys| <= 2d: return
    split P: left gets first d keys, right gets last d keys
    mid = middle key (the (d+1)-th)        # PUSH UP: mid leaves both halves
    INSERT-INTO-PARENT(P, mid, P_right)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (Ramakrishnan & Gehrke Ch. 10 algoritmasının özeti).

#### Örnek: 8\* insert

Başlangıç ağacı yukarıdaki örnek. 8\*, [2\*, 3\*, 5\*, 7\*] leaf'ine ait ($8 < 13$).

**Adım 1 — leaf split.** Leaf 5 entry olur: [2\*, 3\*, 5\*, 7\*, 8\*] > $2d = 4$.

```text
   [2*,3*]   [5*,7*,8*]
              ^
        5 copy up edilir (5* leaf'te KALIR)
```

**Adım 2 — parent'a 5 eklenir.** Root: [5, 13, 17, 24, 30] → 5 key > 4 → index split.

```text
   [5 | 13]        [24 | 30]
          \        /
            [17]   <- 17 push up edilir (index node'larda bir kere görünür)
```

**Adım 3 — yeni root.** Root split olduğu için height 1 arttı.

```text
                              Root
                             [ 17 ]
                   /                       \
            [ 5 | 13 ]                   [ 24 | 30 ]
          /     |     \               /       |       \
   [2*,3*] [5*,7*,8*] [14*,16*]  [19*,20*,22*] [24*,27*,29*] [33*,34*,38*,39*]
```

- Hem leaf split'te hem index split'te **minimum occupancy** korunuyor (her node'da ≥ 2 entry).
- Bu örnekte split yerine **redistribution** ile kurtulabilirdik (komşu leaf [14\*, 16\*]'da yer var),
  ama pratikte insert'te genelde yapılmaz.

#### B+ tree'den data entry delete

1. Root'tan başla, entry'nin ait olduğu leaf $L$'yi bul.
2. Entry'yi sil.
3. $L$ en az yarı doluysa ($\geq d$ entry) → **bitti**.
4. $L$'de sadece $d-1$ entry kaldıysa:
    - **Re-distribute** dene: **sibling**'den (aynı parent'a sahip komşu node) ödünç al.
      Parent'taki ayraç key güncellenir.
    - Re-distribution olmuyorsa (sibling'de de tam $d$ var) → $L$ ile sibling'i **merge** et.
5. Merge olduysa parent'tan $L$'yi ya da sibling'i gösteren entry silinmeli.
6. Merge root'a kadar yayılabilir → **height azalır**.

Bunu şöyle düşün: bir sınıfta öğrenci sayısı alt sınırın altına düşerse önce yandaki sınıftan bir
öğrenci istersin (redistribute). Yandaki de sınırda ise iki sınıfı birleştirirsin (merge) ve okul
müdürlüğündeki (parent) bir sınıf kaydı silinir.

#### Örnek: 19\* ve 20\* delete (8\* insert'ten sonraki ağaç)

**Delete 19\*:** [19\*, 20\*, 22\*] → [20\*, 22\*]. Hâlâ 2 entry ($= d$) → bitti, kolay.

**Delete 20\*:** [22\*] → 1 entry ($d - 1$) → underflow.

- Sağ sibling [24\*, 27\*, 29\*]'da 3 entry var → **redistribution** mümkün.
- 24\*'ü sola al: [22\*, 24\*] ve [27\*, 29\*].
- Parent'taki ayraç 24 → **27** olur (sağ node'un yeni ilk key'i copy up edilir).

```text
                              Root
                             [ 17 ]
                   /                       \
            [ 5 | 13 ]                   [ 27 | 30 ]
          /     |     \               /       |       \
   [2*,3*] [5*,7*,8*] [14*,16*]   [22*,24*]   [27*,29*]  [33*,34*,38*,39*]
```

#### Örnek: sonra 24\* delete

- [22\*, 24\*] → [22\*] → underflow.
- Sibling [27\*, 29\*]'da sadece 2 entry var → redistribute olmaz → **merge**: [22\*, 27\*, 29\*].
- Parent'tan 27 entry'si **atılır** (toss): sağ index node [30] kalır → 1 key → index node underflow.
- Index node'un sibling'i [5 | 13] de minimumda → index seviyesinde **merge**:
    - Root'taki 17 **aşağı çekilir** (pull down) ve iki node birleşir: [5 | 13 | 17 | 30].
- Root boş kaldı → silinir, yeni root [5 | 13 | 17 | 30]. Height 1 azaldı.

```text
                          Root
                 [ 5 | 13 | 17 | 30 ]
          /      |       |         |        \
   [2*,3*] [5*,7*,8*] [14*,16*] [22*,27*,29*] [33*,34*,38*,39*]
```

- Neden 17 aşağı iniyor? İki index node'u birleştirirken aralarındaki ayracı (parent'taki 17)
  bilmeden birleşik node'daki pointer'ları doğru ayıramazsın; push up'ın tersi.

#### Örnek: non-leaf re-distribution

24\* silinirken ağacın şu durumda olduğunu düşün (farklı bir ağaç):

```text
                                   Root
                                  [ 22 ]
                 /                                    \
     [ 5 | 13 | 17 | 20 ]                            [ 30 ]
    /    |    |    |    \                           /      \
[2*,3*] [5*,7*,8*] [14*,16*] [17*,18*] [20*,21*]  [22*,27*,29*] [33*,34*,38*,39*]
```

- Sağ index node [30] tek key ile underflow. Ama bu sefer **sol** sibling'de 4 key var → index
  seviyesinde **redistribution** yapılabilir.
- Mantık: entry'ler parent'taki ayraç key'in **içinden geçirilerek** (pushing through) taşınır.
    - 22 parent'tan sağ node'a iner, soldan 20 parent'a çıkar → yeterli.
    - Slaytta göstermek için 17 de taşınmış:

```text
                                Root
                               [ 17 ]
                 /                              \
          [ 5 | 13 ]                        [ 20 | 22 | 30 ]
        /     |     \                     /     |      |      \
  [2*,3*] [5*,7*,8*] [14*,16*]   [17*,18*] [20*,21*] [22*,27*,29*] [33*,34*,38*,39*]
```

### Bulk loading

- Büyük bir kayıt koleksiyonu üzerinde B+ tree kurmak istiyoruz. Tek tek insert etmek **çok yavaş**:
  her insert root'tan leaf'e iner, random I/O yapar, lock alır.
- **Bulk loading** çok daha verimli:
    1. **Initialization:** bütün data entry'leri **sırala**; yeni bir (root) page oluştur, ilk leaf
       page'e pointer koy.
    2. Leaf page'ler için index entry'ler her zaman **leaf'in hemen üstündeki en sağdaki index
       page**'e eklenir. Dolunca split olur (split, en sağdaki path üzerinden root'a kadar çıkabilir).

#### Örnek (index node en çok 2 key)

Sıralı leaf page'ler: [3\*,4\*] [6\*,9\*] [10\*,11\*] [12\*,13\*] [20\*,22\*] [23\*,31\*] [35\*,36\*]
[38\*,41\*] [44\*].

| Adım | Eklenen leaf | En sağdaki index page | Olay |
|---|---|---|---|
| 0 | [3\*,4\*] | Root: [ ] (sadece pointer) | Başlangıç |
| 1 | [6\*,9\*] | Root: [6] | |
| 2 | [10\*,11\*] | Root: [6, 10] | Root dolu |
| 3 | [12\*,13\*] | [6, 10, 12] taşar | Split: 10 push up → Root [10], çocuklar [6] ve [12] |
| 4 | [20\*,22\*] | [12, 20] | |
| 5 | [23\*,31\*] | [12, 20, 23] taşar | Split: 20 push up → Root [10, 20], çocuklar [6] [12] [23] |
| 6 | [35\*,36\*] | [23, 35] | (Slayt 100'deki ilk ara durum) |
| 7 | [38\*,41\*] | [23, 35, 38] taşar | Split: 35 push up → Root [10, 20, 35] taşar → 20 push up |
| 8 | [44\*] | [38, 44] | |

Son durum:

```text
                                  Root
                                 [ 20 ]
                    /                              \
                [ 10 ]                           [ 35 ]
              /        \                       /         \
          [ 6 ]       [ 12 ]               [ 23 ]       [ 38 | 44 ]
         /     \      /     \             /      \      /    |    \
   [3*,4*] [6*,9*] [10*,11*] [12*,13*] [20*,22*] [23*,31*] [35*,36*] [38*,41*] [44*]
```

> Not: tablo ve son ağaç slayt 99–100'daki örneğin devamı olarak açıklama amaçlı çözüldü.

#### Bulk loading özeti

| | Option 1: tek tek insert | Option 2: Bulk loading |
|---|---|---|
| Hız | Yavaş | Build sırasında çok daha az I/O |
| Leaf'lerin disk'te yerleşimi | Sequential değil | Leaf'ler **sequential** saklanır (ve linked) |
| Concurrency control | Her insert lock alır | Avantajlı (locking yükü yok denecek kadar az) |
| Fill factor | Kontrol edilemez | Page'lerdeki **fill factor** ayarlanabilir |

### Özet

- Tree-structured index'ler **range search** için ideal, equality search için de iyi.
- **ISAM** static bir yapı:
    - Sadece leaf page'ler değişir; overflow page'ler gerekir.
    - Veri boyutu ve dağılımı sabit kalmazsa overflow chain'ler performansı düşürür.
- **B+ tree** dynamic bir yapı:
    - Insert/delete'ler ağacı height-balanced bırakır; maliyet $\log_F N$.
    - Yüksek fanout ($F$) → derinlik nadiren 3–4'ü geçer.
    - Sorted file tutmaktan hemen her zaman daha iyi.
    - Ortalamada tipik olarak **%67 occupancy**.
    - Büyümeye zarifçe uyduğu için genelde ISAM'e tercih edilir.
    - Büyük veri setinde bulk loading, tekrar tekrar insert'ten çok daha hızlı.
    - Çok yönlülüğü yüzünden DBMS'lerde **en yaygın** index; DBMS'in en çok optimize edilmiş
      bileşenlerinden biri.

| | ISAM | B+ tree |
|---|---|---|
| Yapı | Static | Dynamic |
| Insert/delete neyi değiştirir? | Sadece leaf (overflow page) | Leaf + gerekirse index seviyeleri (split/merge) |
| Leaf'ler arası pointer | Gerekmez (ardışık allocate) | Doubly linked list |
| Index'teki key leaf'te olmak zorunda mı? | Hayır | Hayır |
| Büyüyen veride | Overflow chain uzar | Height-balanced kalır |
| Concurrency | Index page'leri hiç değişmediği için lock gerekmez | Split/merge sırasında index lock gerekir |

### Sık yapılan hatalar / sınav tuzakları

- **Copy up ile push up'ı karıştırmak.** Leaf split: ortadaki key leaf'te **kalır** ve yukarıya
  kopyalanır. Index split: ortadaki key **sadece** yukarı çıkar.
- Leaf split'te hangi tarafa kaç entry: $2d+1$ entry → solda $d$, sağda $d+1$; sağın ilk key'i copy up.
- Root'un da %50 dolu olması gerektiğini sanmak: root istisna (en az 1 key).
- "Her key index'te de bulunmalı" demek: **yanlış**. Index'teki key'ler sadece ayraç; silinen bir
  key (ISAM'de 51, B+ tree'de 24 örneği) index'te kalabilir, bir key de hiç index'e çıkmayabilir.
- Delete'te sibling tanımı: **aynı parent'a sahip** komşu node. Farklı parent'ın çocuğu sibling değil.
- Merge'de index entry'nin "toss" edilmesini ve index merge'de parent key'in "pull down" edilmesini
  unutmak.
- ISAM'de silme index'i değiştirir sanmak: değiştirmez, sadece leaf ve overflow page.
- Fanout hesaplarken key sayısı ile pointer sayısını karıştırmak: $m$ key → $m+1$ pointer.

### Endüstride

- PostgreSQL'in varsayılan index tipi B-tree (Lehman & Yao'nun concurrent B-link tree
  varyantına dayanır). Desteklediği operatörler: `<   <=   =   >=   >`.
- Index oluşturma:

```sql
CREATE UNIQUE INDEX title_idx ON films (title);
```

```sql
CREATE UNIQUE INDEX title_idx ON films (title) WITH (fillfactor = 70);
```

> Kaynak: [CREATE INDEX](https://www.postgresql.org/docs/current/sql-createindex.html) — PostgreSQL 19 Documentation, Examples

- Dokümanda geçen kural: B-tree'lerin varsayılan fillfactor'ü **90**; 10 ile 100 arası seçilebilir.
  Bu bizim "fill factor" kavramımız: bulk loading'de page'leri bilerek boş bırakırsan sonraki
  insert'ler split'e yol açmadan sığar.
- Canlı sistemde tabloyu kilitlemeden index kurmak için:

```sql
CREATE INDEX CONCURRENTLY sales_quantity_index ON sales_table (quantity);
```

> Kaynak: [CREATE INDEX](https://www.postgresql.org/docs/current/sql-createindex.html) — PostgreSQL 19 Documentation, Examples

- PostgreSQL B-tree yapısı (dokümana göre): leaf page'ler table row'larına işaret eden tuple'lar
  tutar, internal page'ler bir alt seviyeye işaret eder; her seviye doubly-linked list olarak
  kullanılabilir; tipik olarak page'lerin %99'dan fazlası leaf page. Page split'ler parent'a yeni
  bir "downlink" ekler ve gerekirse yukarı doğru zincirleme ilerler; en sonunda **root page split**
  olur. Yani derste gördüğümüz algoritmanın birebir aynısı.
  ([B-Tree Implementation](https://www.postgresql.org/docs/current/btree.html#BTREE-IMPLEMENTATION))
- **Deduplication:** PostgreSQL aynı key'e sahip duplicate tuple'ları tek bir **posting list**
  tuple'ında birleştirir; key bir kez saklanır. Bu tam olarak data entry **Alternative 3**
  ($\langle k, \text{rid listesi} \rangle$). Varsayılan olarak açık; `deduplicate_items` storage
  parametresiyle index bazında kapatılabilir.
  ([Deduplication](https://www.postgresql.org/docs/current/btree.html#BTREE-DEDUPLICATION))
- `CREATE INDEX` mevcut bir tabloda **bulk loading** yapar (önce sıralar, sonra leaf'leri sırayla
  doldurur); o yüzden büyük yüklemelerde "önce veriyi yükle, sonra index'i kur" tavsiye edilir.
- MySQL InnoDB'de tablonun kendisi primary key üzerinde bir B+ tree'dir (clustered index,
  Alternative 1); secondary index'ler primary key değerini taşır.

### Quiz soruları ve çözümleri

Quiz 15'in devamı (Q1–Q3 önceki bölümün sonunda) ve Quiz 16'nın B+ tree soruları.

**Quiz 15 — Q4.** Q3'teki fikrin genelleştirilmiş hâli ISAM tree. Örnek ISAM tree (index node en çok
2 key):

```text
                         Root
                        [ 40 ]
                 /                 \
           [ 20 | 33 ]          [ 51 | 63 ]
          /     |     \        /     |     \
   [10*,15*] [20*,27*] [33*,37*] [40*,46*] [51*,55*] [63*,97*]
```

- (a) Root: [40]. Internal node'lar: [20 | 33] ve [51 | 63]. Leaf'ler: en alttaki 6 node.
- (b) Internal node'da en çok 2 key → en çok **3** pointer → fan-out **3**.
- (c) True/False:
    - "Static tree structured index" → **TRUE**.
    - "Bütün leaf node'lar aynı seviyede" → **TRUE**.
    - "Leaf node'lar disk'te ardışık saklanır (next block concept)" → **TRUE**.
    - "Range search için leaf'leri linked list olarak bağlayan pointer'lar gerekir" → **FALSE**
      (leaf'ler ardışık allocate edildiği için gerek yok).
- (d) 63 sil, 64 ekle:
    - Delete 63\*: leaf [63\*, 97\*] → [97\*]. Index'teki 63 **değişmez**.
    - Insert 64\*: $64 \geq 63$ → aynı leaf. Leaf'te artık boş yer var → [64\*, 97\*].
      **Overflow page gerekmez.** (Kâğıtta overflow bucket da çizilmiş; leaf'te yer açıldığı için
      gereksiz.)

**Quiz 15 — Q5.** Disk block 4 KB, disk block adresi 64 bit, key 8 byte. Bir data page = bir disk
block ise B+ tree internal node'unun minimum fanout'u nedir?

- Pointer (block adresi): 64 bit = **8 byte**. Key: 8 byte.
- $m$ key ve $m+1$ pointer bir page'e sığmalı:

$$
8m + 8(m+1) \leq 4096 \;\Rightarrow\; 16m \leq 4088 \;\Rightarrow\; m \leq 255
$$

- Yani bir internal node en çok 255 key, **en çok 256 pointer** (max fanout ≈ 256; kâğıttaki
  $4\text{ KB}/16\text{ byte} = 256$ yaklaşımıyla aynı).
- B+ tree'de minimum %50 occupancy: $2d = 255 \Rightarrow d = 127$ key (aşağı yuvarla) → en az
  $d + 1 = 128$ pointer.
- **Minimum fanout ≈ 128** (root hariç). $2^{64}$ adreslenebilir block sayısı sadece pointer
  boyunu açıklıyor, cevaba doğrudan girmiyor.

**Quiz 15 — Q6.** Order 10 bir B+ tree'de internal node ve root kaç key tutabilir?

- Internal node: $d \leq m \leq 2d$ → **en az 10, en çok 20 key** (11–21 pointer).
- Root: **en az 1, en çok 20 key** (root %50 kuralından muaf).

**Quiz 15 — Q7.** Aşağıdaki ağaçta 13, 22, 40 ara (8\* insert sonrası ağaç):

```text
                              Root
                             [ 17 ]
                   /                       \
            [ 5 | 13 ]                   [ 24 | 30 ]
          /     |     \               /       |       \
   [2*,3*] [5*,7*,8*] [14*,16*]  [19*,20*,22*] [24*,27*,29*] [33*,34*,38*,39*]
```

| Aranan | Root | Internal | Leaf | Sonuç |
|---|---|---|---|---|
| 13 | $13 < 17$ → sol | $13 \geq 13$ → 13'ün sağı | [14\*, 16\*] | **Yok** |
| 22 | $22 \geq 17$ → sağ | $22 < 24$ → en sol | [19\*, 20\*, 22\*] | **Bulundu** |
| 40 | $40 \geq 17$ → sağ | $40 \geq 30$ → en sağ | [33\*, 34\*, 38\*, 39\*] | **Yok** |

- Dikkat: 13 internal node'da **var** ama leaf'te yok. "Index'te gördüm, demek ki var" demek tuzak.

**Quiz 15 — Q8.** 25 ve 26'yı ekle ($d = 2$):

```text
                     Root
           [ 13 | 17 | 24 | 30 ]
   [2*,3*,5*,7*] [14*,16*] [19*,20*,22*] [24*,27*,29*] [33*,34*,38*,39*]
```

- **Insert 25\*:** $24 \leq 25 < 30$ → [24\*, 27\*, 29\*] → yer var → [24\*, 25\*, 27\*, 29\*].
- **Insert 26\*:** aynı leaf → [24\*, 25\*, 26\*, 27\*, 29\*] → 5 entry, taşar → leaf split:
    - [24\*, 25\*] ve [26\*, 27\*, 29\*]; **26 copy up**.
- Root: [13, 17, 24, 26, 30] → 5 key, taşar → index split:
    - [13 | 17] ve [26 | 30]; ortadaki **24 push up** → yeni root [24].

```text
                                   Root
                                  [ 24 ]
                    /                                \
             [ 13 | 17 ]                          [ 26 | 30 ]
           /      |      \                     /       |        \
 [2*,3*,5*,7*] [14*,16*] [19*,20*,22*]   [24*,25*]  [26*,27*,29*]  [33*,34*,38*,39*]
```

- Kâğıttaki çizim 25'i root'a koyup ayrı bir root kutusu açıyor; doğru sonuç yukarıdaki: leaf
  split 26'yı copy up eder, root split 24'ü push up eder, height 1 artar.

**Quiz 15 — Q9.** 19, 20, 24'ü sırayla sil (Q7'deki ağaç). Çözüm yukarıdaki
"19\* ve 20\* delete" ve "sonra 24\* delete" örnekleriyle aynı:

1. Delete 19\*: [20\*, 22\*] → bitti.
2. Delete 20\*: [22\*] underflow → sağ sibling'den 24\* ödünç → [22\*, 24\*], [27\*, 29\*];
   parent'taki 24 → **27**. (Kâğıtta da 24 üstü çizilip 27 yazılmış: doğru.)
3. Delete 24\*: [22\*] underflow → sibling [27\*, 29\*] minimumda → **merge** [22\*, 27\*, 29\*];
   parent'tan 27 atılır → [30] underflow → [5 | 13] ile **merge**, 17 pull down →
   yeni root [5 | 13 | 17 | 30], height 2'ye iner. (Kâğıttaki "Merge" notu doğru.)

**Quiz 15 — Q10.** B+ tree True/False:

- Leaf node'lar aynı seviyede → **TRUE**.
- Data entry'lerdeki bütün key'ler internal node'larda da bulunmalı → **FALSE**.
- Dynamic tree structure index'lerdir → **TRUE**.
- Range search için leaf'ler linked list olarak organize edilmeli → **TRUE** (leaf'ler dinamik
  split'lerle disk'in farklı yerlerine düşebilir; sıradaki leaf'e pointer ile gidilir).

**Quiz 15 — Q11 / Quiz 16 — Q1.** Bulk loading (aynı leaf dizisi:
[3\*,4\*] [6\*,9\*] [10\*,11\*] [12\*,13\*] [20\*,22\*] [23\*,31\*] [35\*,36\*] [38\*,41\*] [44\*]).

- Quiz 16 Q1'in boşluğu: "order 1 B+ tree, yani leaf node'larda **en az 1**, **en çok 2** data entry".
- Çözüm yukarıdaki bulk loading tablosu ve son ağaç. Son leaf [44\*] tek entry ile de olur
  ($d = 1$).

**Quiz 16 — Q2.** 28 ve sonra 40'ı ekle (Q8'deki başlangıç ağacı):

- **Insert 28\*:** $24 \leq 28 < 30$ → [24\*, 27\*, 28\*, 29\*] → sığar.
- **Insert 40\*:** $40 \geq 30$ → [33\*, 34\*, 38\*, 39\*, 40\*] → taşar → leaf split:
  [33\*, 34\*] ve [38\*, 39\*, 40\*]; **38 copy up**.
- Root: [13, 17, 24, 30, 38] → taşar → [13 | 17], [30 | 38]; **24 push up**.

```text
                                   Root
                                  [ 24 ]
                    /                                 \
             [ 13 | 17 ]                           [ 30 | 38 ]
           /      |      \                      /       |        \
 [2*,3*,5*,7*] [14*,16*] [19*,20*,22*]  [24*,27*,28*,29*] [33*,34*] [38*,39*,40*]
```

### Kaynaklar

- Ramakrishnan, R. & Gehrke, J. (2003). *Database Management Systems* (3rd ed.). McGraw-Hill.
  Ch. 10 (Tree-Structured Indexing). [Kitabın resmî sayfası](https://pages.cs.wisc.edu/~dbbook/)
- Comer, D. (1979). The Ubiquitous B-Tree. *ACM Computing Surveys*, 11(2), 121–137.
  [doi:10.1145/356770.356776](https://doi.org/10.1145/356770.356776)
- Lehman, P. L. & Yao, S. B. (1981). Efficient Locking for Concurrent Operations on B-Trees.
  *ACM TODS*, 6(4), 650–670. [doi:10.1145/319628.319663](https://doi.org/10.1145/319628.319663)
- PostgreSQL Global Development Group. *PostgreSQL 19 Documentation*:
  [CREATE INDEX](https://www.postgresql.org/docs/current/sql-createindex.html),
  [Index Types](https://www.postgresql.org/docs/current/indexes-types.html),
  [B-Tree Indexes](https://www.postgresql.org/docs/current/btree.html).
