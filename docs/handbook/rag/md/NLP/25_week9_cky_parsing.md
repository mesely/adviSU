---
course: NLP
course_title: "Natural Language Processing"
title: "Week 9 (devam) — Recognition, Parsing and the CKY Algorithm"
language: tr
source: NLP/25_week9_cky_parsing.md
covers:
  - "Doğru parse'ı bulma problemi; parsing özellikleri: directionality (top-down / bottom-up) ve search strategy (DFS / BFS / best-first)."
  - "Parser'lar için dynamic programming; CKY için CNF dönüşümünün 3 kural tipi ve örnek."
  - "İki soru (+1): recognition, parsing, en olası ağaç (PCFG)."
  - "CKY: fenceposts, sezgi, recognition tablosu, pointer'larla parsing; *Book the flight through Houston* ve *I prefer a morning flight* örnekleri."
  - "Disambiguation: PCFG ve span-based neural constituency parsing; PARSEVAL ile değerlendirme."
  - "NLTK (WFST/CKY, CNF dönüşümü, `ViterbiParser`), sıfırdan CKY ve benepar kodu."
sections:
  - {line: 43, title: "How to find the correct parse?"}
  - {line: 51, title: "Parsing properties"}
  - {line: 73, title: "Dynamic programming for parsers"}
  - {line: 85, title: "CKY algorithm — CNF conversion"}
  - {line: 130, title: "Two questions (+1)"}
  - {line: 140, title: "CKY algorithm"}
  - {line: 217, title: "CKY parsing"}
  - {line: 297, title: "CKY in code"}
  - {line: 421, title: "Disambiguation"}
  - {line: 519, title: "Evaluating parsers — PARSEVAL"}
  - {line: 535, title: "Context-Free Grammars — summary"}
  - {line: 541, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 551, title: "Endüstride"}
  - {line: 557, title: "Pratik"}
  - {line: 568, title: "Kaynaklar"}
---

## Week 9 (devam) — Recognition, Parsing and the CKY Algorithm

**Bu bölümde:**

- Doğru parse'ı bulma problemi; parsing özellikleri: directionality (top-down / bottom-up) ve search strategy (DFS / BFS / best-first).
- Parser'lar için dynamic programming; CKY için CNF dönüşümünün 3 kural tipi ve örnek.
- İki soru (+1): recognition, parsing, en olası ağaç (PCFG).
- CKY: fenceposts, sezgi, recognition tablosu, pointer'larla parsing; *Book the flight through Houston* ve *I prefer a morning flight* örnekleri.
- Disambiguation: PCFG ve span-based neural constituency parsing; PARSEVAL ile değerlendirme.
- NLTK (WFST/CKY, CNF dönüşümü, `ViterbiParser`), sıfırdan CKY ve benepar kodu.

### How to find the correct parse?

- Geçerli (valid) parse'ların ötesinde, **anlamsal olarak makul** (semantically reasonable) geçerli parse'ı bulmak istiyoruz.
- Parse'ı **sözdizimsel olarak disambiguate** eden algoritmalara ihtiyacımız var.
- **Goal:** bir input string ve bir gramer verildiğinde karşılık gelen parse tree'yi bul.
    - **Ambiguity:** yapı anlamı değiştirebilir! Doğru anlam için doğru yapı.
    - Tüm olası üretim yollarını aramak **pahalı**.

### Parsing properties

#### 1. Directionality — yapıların inşa sırası

- **Top-down parsing:**
    - Start symbol $S$ ile başlar; kuralları recursive olarak uygulayıp terminal'lere iner.
    - Avantaj: sadece $S$'ten türetilebilecek (gramatik olarak mümkün) ağaçları dener; kuralları sistematik dener.
    - Dezavantaj: input'la **uyuşmayan** (kelimelerle eşleşmeyen) parse'lar üretme riski yüksek.
- **Bottom-up parsing:**
    - Terminal'lerden (kelimelerden) başlar; birleştirerek $S$'e kadar çıkar.
    - Avantaj: sadece input'la eşleşen parse'lar üretilir.
    - Dezavantaj: çözüm bulunana kadar olası her birleştirmeyi dener (bir $S$'e asla varamayacak alt ağaçlar da kurar) → maliyetli.
- **Mixed strategies:** iki yaklaşımın avantajlarını birleştirir (ör. left-corner parsing, Earley).

#### 2. Search strategy — arama uzayındaki keşif sırası

| Strateji | Nasıl? | Avantaj | Dezavantaj |
|---|---|---|---|
| **Depth-first (DFS)** | Bir dalı çözüm ya da çıkmaz sokağa kadar izle; çıkmazda **backtrack** | Az bellek | Yanlış dallarda zaman kaybı (sol-recursive kurallarda sonsuz döngü riski) |
| **Breadth-first (BFS)** | Her seviyede tüm dalları üret, çözüm bulunana kadar | İlk bulunan çözüm en sığ olanı | Çok sayıda **incomplete parse** saklamak gerekir → yüksek bellek |
| **Best-first** | Kısmi parse'lara skor ver, en yüksek skorlu olanlardan genişlet | Makul parse'lara hızlı ulaşma | Skor fonksiyonu kötüyse yanlış sonuç |

### Dynamic programming for parsers

- **Dynamic programming:** tekrarlanan hesaplamaların karmaşıklığına çözüm.
    - Alt problemleri çöz.
    - Sonuçları bir **tabloda** tut.
    - Daha önce görülmüş problemler için tabloyu kullan (yeniden hesaplama yok).
- **Parsing'de:** girdinin bir segmentinde bir constituent keşfedildiğinde:
    - **Kaydını tut.**
    - Aynı segmente başka bir olası parse geldiğinde o constituent'ı **tekrar kullan**.
    - **Subtree'lerin yeniden analiz edilmesi gerekmez**; bir lookup table'da tutulabilir.
- Bunu şöyle düşün: edit distance ve Viterbi'de olduğu gibi, "bu alt-cümle (span) hangi constituent'lar olabilir?" sorusunun cevabı bir kez hesaplanıp tabloya yazılıyor.

### CKY algorithm — CNF conversion

- CKY parsing için bir **dynamic programming** yaklaşımıdır.
- **Ön koşul:** CFG'nin **Chomsky Normal Form**'da olması:
    - Binary branching.
    - Kuralların RHS'inde sadece **bir terminal** ya da **iki non-terminal**.
    - Ayrıca $\varepsilon$-free ve **unit production** ($A \to B$) içermemeli.

Ele alınması gereken **3 kural tipi**:

| Problem | Örnek | CNF karşılığı |
|---|---|---|
| **Mixed** terminal + non-terminal RHS | $INF\text{-}VP \to to\ VP$ | $INF\text{-}VP \to TO\ VP$, $TO \to to$ |
| **Unit production** (RHS'de tek non-terminal) | $A \to B$, $B \to word$ | $A \to word$ ekle, $A \to B$'yi sil |
| RHS'de **ikiden fazla** non-terminal | $A \to B\ C\ D$ | $A \to X\ D$, $X \to B\ C$ |

- Unit production'larda genel kural: $A \overset{*}{\Rightarrow} B$ (unit zinciri) ve $B \to \gamma$ (unit olmayan) ise $A \to \gamma$ ekle.

#### CNF conversion example

Verilen CFG:

```text
S       -> Aux NP VP
S       -> VP
NP      -> Pronoun
VP      -> Verb
Pronoun -> I | she | me
Verb    -> run | sleep | swim
```

CNF'ye dönüşüm:

```text
S  -> X1 VP
X1 -> Aux NP
S  -> run | sleep | swim      # S -> VP -> Verb -> run|sleep|swim (unit zinciri kaldırıldı)
NP -> I | she | me            # NP -> Pronoun -> ...
VP -> run | sleep | swim      # VP -> Verb -> ...
```

- $S \to Aux\ NP\ VP$ üç sembollü → $X1$ ile bölündü.
- $S \to VP$, $NP \to Pronoun$, $VP \to Verb$ **unit production**'lar → zincirin sonundaki terminal'ler doğrudan LHS'e bağlandı ve unit kurallar silindi.
- (Pronoun ve Verb kuralları başka yerde kullanılmıyorsa artık gereksizdir; $Aux$'un lexicon'u verilmediği için olduğu gibi kaldı.)

### Two questions (+1)

Bir cümle ve CNF'de bir CFG verildiğinde:

1. **Recognition:** cümleyi bu CFG ile türetebilir miyiz? → YES / NO.
2. **Parsing:** cümlenin türetimi (parse tree) nedir?
3. **PCFG:** olası parse'lar arasından **en olası ağaç** hangisi?
    - PCFG her kurala bir olasılık ekler; ağacın olasılığı kullandığı kuralların olasılıklarının çarpımıdır; en yüksek olasılıklı ağaç seçilir.
    - Örnek: $VP \to V\ NP\ [0.7]$, $VP \to V\ PP\ [0.3]$ — *saw* fiilli bir VP için diğer her şey eşitse $V\ NP$ yapısı tercih edilir.

### CKY algorithm

- **Recognition ve parsing yakından ilişkilidir.**
    - Recognition algoritması geçerli bir türetim bulursa **True** döner.
    - Recognition algoritmasına yolu gösteren **backpointer**'lar eklenirse bulunan türetimin parse tree'si elde edilir.

#### Fenceposts

- Cümle için "fencepost"lar (çit direkleri) tanımlarız: alt-string'lere (substring) referans vermenin yolu. İndeksler kelimelerin **arasına** konur:

$$
{}_0\ \text{Book}\ {}_1\ \text{the}\ {}_2\ \text{flight}\ {}_3\ \text{through}\ {}_4\ \text{Houston}\ {}_5
$$

- $span(i, j)$: $i$ ile $j$ arasındaki kelimeler.
    - $span(2, 4)$ = *flight through*
    - $span(0, 5)$ = cümlenin tamamı.

#### CKY algorithm intuition

- Her $span(i, j)$ için geçerli **label** kümesini (S, constituent, POS tag) hesapla ve sonuçları kaydet.
- **En kısa span'lerden başla** — kelimeler için POS (ör. *book* → Verb, *flight* → Noun).
- **Kısa span'lerden uzun span'lere** git; uzun span'ler kısa span'lerin sonuçları birleştirilerek bulunur.
- Sonunda $span(0, n)$'de bir **"S"** varsa geçerli bir parse vardır → cümle **recognized**. Yoksa cümle tanınmaz.
- Her span label'ı için aktive olan kuralların **backtrack**'ini tut; $span(0, n)$'den başlayıp en kısa span'lere kadar inerek parse tree'yi kur.

#### CKY recognition

- CFG CNF'ye çevrildikten sonra her düğümün (preterminal'ler hariç) **iki çocuğu** vardır.
- $n$ = cümledeki kelime sayısı. $(n+1) \times (n+1)$ bir matris tutulur; $[i, j]$ hücresi $span(i, j)$'nin geçerli label'larını içerir (sadece üst üçgen kullanılır).
- $[0, n]$ tüm cümleyi temsil eder.
- **Dolum sırası:** sütun sütun soldan sağa ($j = 1..n$), her sütunda aşağıdan yukarı ($i = j-1..0$). Böylece $[i, j]$'ye gelindiğinde ihtiyaç duyulan tüm $[i, k]$ (solundaki) ve $[k, j]$ (altındaki) hücreler hazırdır.

$$
[i, j] \ni A \iff \exists\, k \in (i, j),\ (A \to B\ C) \in R:\ B \in [i, k] \ \text{and}\ C \in [k, j]
$$

![CKY'de $[i,j]$ hücresi, $k$ bölme noktası için soldaki $[i,k]$ ve alttaki $[k,j]$ hücrelerini birleştirir — J&M Figure 17.13](../../../NLP/fig/nlpB_cky_cell.png)

Pseudocode (J&M'deki CKY-PARSE):

```text
function CKY-PARSE(words, grammar) returns table
  for j <- 1 to LENGTH(words) do
    for all {A | A -> words[j] in grammar}
      table[j-1, j] <- table[j-1, j] U A
    for i <- j-2 downto 0 do
      for k <- i+1 to j-1 do
        for all {A | A -> B C in grammar and B in table[i,k] and C in table[k,j]}
          table[i, j] <- table[i, j] U A
```

> Not: J&M Ch. 17/19'daki CKY-PARSE pseudocode'unun özeti; açıklama amaçlı yeniden yazıldı.

- **Karmaşıklık:** üç iç içe döngü ($j$, $i$, $k$) → $O(n^3 \cdot |G|)$ ($|G|$ = gramer kuralı sayısı). Not: bu **recognition** içindir; tüm parse ağaçlarını tek tek çıkarmak üstel sayıda olabilir.

#### CKY recognition example — *Book the flight through Houston*

![*Book the flight through Houston* için doldurulmuş CKY tablosu; solda dolum sırası (sütunlar soldan sağa, her sütun aşağıdan yukarı) — J&M Figure 17.12](../../../NLP/fig/nlpB_cky_book_flight.png)

| Hücre | Span | Label'lar |
|---|---|---|
| $[0,1]$ | *Book* | S, VP, Verb, Nominal, Noun |
| $[1,2]$ | *the* | Det |
| $[2,3]$ | *flight* | Nominal, Noun |
| $[3,4]$ | *through* | Prep |
| $[4,5]$ | *Houston* | NP, Proper-Noun |
| $[1,3]$ | *the flight* | NP |
| $[0,3]$ | *Book the flight* | S, VP, X2 |
| $[3,5]$ | *through Houston* | PP |
| $[2,5]$ | *flight through Houston* | Nominal |
| $[1,5]$ | *the flight through Houston* | NP |
| $[0,5]$ | tüm cümle | **S**, VP, X2 → recognized |

- Boş hücreler ($[0,2]$, $[0,4]$, $[1,4]$, $[2,4]$): o span'i kapsayan bir constituent yok (ör. *Book the* tek başına bir constituent değil).
- $[0,1]$'de **S** var çünkü CNF'de unit zinciri $S \to VP \to Verb \to book$ kaldırılıp $S \to book$ eklendi (imperative tek kelimelik cümle).

### CKY parsing

- **Goal:** input string ve gramer verildiğinde karşılık gelen parse tree'yi bul.
- Recognizer'ı parser'a çevirmek **iki değişiklikle** kolay:
    1. Her hücrede **türetim yoluna pointer** tut (hangi alt span'lerden geldiği).
    2. Aynı non-terminal'in **birden fazla versiyonunun** tabloya eklenmesine izin ver (ambiguity!).
- Tablo dolduktan sonra $[0, n]$'den başlayıp constituent'ların bileşenlerine recursive olarak geri dön.
- Bu değişikliklerle **tüm olası parse'lar** tabloda tutulabilir.

#### Pointers to each derivation component

- Her hücreden, o hücredeki constituent'ı oluşturan her bileşene pointer tutulur.
- $[i, j]$ hücresindeki $A$, $A \to B\ C$ ile türetildiyse: $B \to [i, k]$ ve $C \to [k, j]$ hücrelerinden geldi diye kaydedilir.
    - Örnek: $[2, 5]$: $NP \to Det\ Nominal$ → pointer'lar: $Det \to [2, 3]$, $Nominal \to [3, 5]$.
- $[0, n]$'de **S** label'ı varsa → tüm cümle için **geçerli parse**; oradan geriye pointer'ları takip ederek ağaç kurulur.
- Bir hücrede birden fazla türetim yolu varsa her biri ayrı bir parse tree verir (ambiguous cümleler için önemli).

#### Example — *I prefer a morning flight*

CKY tablosunu kur ve olası parse'ları bul. CNF gramer (sadece ilgili lexicon):

```text
S       -> NP VP
NP      -> I
NP      -> Det Nominal
Nominal -> Nominal Noun
Nominal -> morning | flight
VP      -> prefer
VP      -> Verb NP
Pronoun -> I
Verb    -> prefer
Det     -> a
Noun    -> morning | flight
```

- (Slayttaki listede $VP \to Verb\ NP\ PP \mid Verb\ PP$ da var ama bu cümlede PP olmadığı için kullanılmıyor; $VP \to Verb\ NP\ PP$ zaten CNF değildir.)

**Adım 1 — tek kelimeler (köşegen):**

- $[0,1]$ *I*: Pronoun, NP ($Pronoun \to I$, $NP \to I$)
- $[1,2]$ *prefer*: Verb, VP
- $[2,3]$ *a*: Det
- $[3,4]$ *morning*: Noun, Nominal
- $[4,5]$ *flight*: Noun, Nominal

**Adım 2 — iki kelimelik span'ler:**

- $[0,2]$ *I prefer*: $[0,1]$ NP + $[1,2]$ VP, $S \to NP\ VP$ → **S**
- $[1,3]$ *prefer a*: — (boş)
- $[2,4]$ *a morning*: $[2,3]$ Det + $[3,4]$ Nominal, $NP \to Det\ Nominal$ → **NP**
- $[3,5]$ *morning flight*: $[3,4]$ Nominal + $[4,5]$ Noun, $Nominal \to Nominal\ Noun$ → **Nominal**

**Adım 3 — üç kelimelik span'ler:**

- $[0,3]$ *I prefer a*: — (boş)
- $[1,4]$ *prefer a morning*: $[1,2]$ Verb + $[2,4]$ NP, $VP \to Verb\ NP$ → **VP**
- $[2,5]$ *a morning flight*: $[2,3]$ Det + $[3,5]$ Nominal, $NP \to Det\ Nominal$ → **NP**

**Adım 4 — dört kelimelik span'ler:**

- $[0,4]$ *I prefer a morning*: $[0,1]$ NP + $[1,4]$ VP, $S \to NP\ VP$ → **S**
- $[1,5]$ *prefer a morning flight*: $[1,2]$ Verb + $[2,5]$ NP, $VP \to Verb\ NP$ → **VP**

**Adım 5 — tüm cümle:**

- $[0,5]$: $[0,1]$ NP + $[1,5]$ VP, $S \to NP\ VP$ → **S** → cümle **recognized**.

Son tablo:

| | *I* | *prefer* | *a* | *morning* | *flight* |
|---|---|---|---|---|---|
| **0** | NP, Pronoun $[0,1]$ | S $[0,2]$ | — $[0,3]$ | S $[0,4]$ | **S** $[0,5]$ |
| **1** | | VP, Verb $[1,2]$ | — $[1,3]$ | VP $[1,4]$ | VP $[1,5]$ |
| **2** | | | Det $[2,3]$ | NP $[2,4]$ | NP $[2,5]$ |
| **3** | | | | Nominal, Noun $[3,4]$ | Nominal $[3,5]$ |
| **4** | | | | | Nominal, Noun $[4,5]$ |

- Backtrace $[0,5]$ S → ($[0,1]$ NP, $[1,5]$ VP) → VP → ($[1,2]$ Verb, $[2,5]$ NP) → NP → ($[2,3]$ Det, $[3,5]$ Nominal) → Nominal → ($[3,4]$ Nominal, $[4,5]$ Noun). Bu gramerle cümlenin **tek** parse'ı var.
- Dikkat: $[0,2]$ ve $[0,4]$'te de S var (*I prefer*, *I prefer a morning* gramatik), ama recognition için önemli olan sadece $[0,n]$.

### CKY in code

#### NLTK Book — WFST (well-formed substring table) ile CKY tarzı tanıma

NLTK kitabındaki bu kod CKY'nin özüdür: `wfst[i][j]` hücresi $span(i,j)$'nin non-terminal'ini tutar, `span → start → mid` döngüleri kısa span'den uzuna ilerler.

```python
def init_wfst(tokens, grammar):
    numtokens = len(tokens)
    wfst = [[None for i in range(numtokens+1)] for j in range(numtokens+1)]
    for i in range(numtokens):
        productions = grammar.productions(rhs=tokens[i])
        wfst[i][i+1] = productions[0].lhs()
    return wfst

def complete_wfst(wfst, tokens, grammar, trace=False):
    index = dict((p.rhs(), p.lhs()) for p in grammar.productions())
    numtokens = len(tokens)
    for span in range(2, numtokens+1):
        for start in range(numtokens+1-span):
            end = start + span
            for mid in range(start+1, end):
                nt1, nt2 = wfst[start][mid], wfst[mid][end]
                if nt1 and nt2 and (nt1,nt2) in index:
                    wfst[start][end] = index[(nt1,nt2)]
                    if trace:
                        print("[%s] %3s [%s] %3s [%s] ==> [%s] %3s [%s]" % \
                        (start, nt1, mid, nt2, end, start, index[(nt1,nt2)], end))
    return wfst
```

```python
>>> tokens = "I shot an elephant in my pajamas".split()
>>> wfst0 = init_wfst(tokens, groucho_grammar)
>>> wfst1 = complete_wfst(wfst0, tokens, groucho_grammar)
>>> display(wfst1, tokens)
WFST 1    2    3    4    5    6    7
0    NP   .    .    S    .    .    S
1    .    V    .    VP   .    .    VP
2    .    .    Det  NP   .    .    .
3    .    .    .    N    .    .    .
4    .    .    .    .    P    .    PP
5    .    .    .    .    .    Det  NP
6    .    .    .    .    .    .    N
```

> Kaynak: [NLTK Book, Chapter 8 — Analyzing Sentence Structure, §4.4 Well-Formed Substring Tables](https://www.nltk.org/book/ch08.html) — NLTK 3 (çıktı kısaltıldı; `groucho_grammar` bir önceki parçadaki gramer)

- Kitabın kendi notu: bu basit WFST her hücrede **tek** non-terminal tutuyor ve backpointer yok — yani recognizer; tam CKY parser için hücrede küme + pointer gerekir (aşağıda). Ayrıca `groucho_grammar` tam CNF değil (`NP -> Det N PP` 3'lü), bu yüzden tablo NP'yi $[2,7]$'de bulamıyor.

#### Sıfırdan CKY parser (backpointer'lı) — slayttaki örnek

```python
from collections import defaultdict

# CNF gramer (slayt 52; sadece ilgili kurallar)
lexical = {                      # A -> kelime
    "I": {"Pronoun", "NP"},
    "prefer": {"Verb", "VP"},
    "a": {"Det"},
    "morning": {"Noun", "Nominal"},
    "flight": {"Noun", "Nominal"},
}
binary = [                       # A -> B C
    ("S", "NP", "VP"),
    ("NP", "Det", "Nominal"),
    ("Nominal", "Nominal", "Noun"),
    ("VP", "Verb", "NP"),
]

def cky_parse(words):
    n = len(words)
    table = defaultdict(set)     # table[(i, j)] = {etiketler}
    back = defaultdict(list)     # back[(i, j, A)] = [(k, B, C), ...]
    for j in range(1, n + 1):
        table[(j - 1, j)] |= lexical.get(words[j - 1], set())
        for i in range(j - 2, -1, -1):          # aşağıdan yukarı
            for k in range(i + 1, j):           # bölme noktası
                for A, B, C in binary:
                    if B in table[(i, k)] and C in table[(k, j)]:
                        table[(i, j)].add(A)
                        back[(i, j, A)].append((k, B, C))
    return table, back

def build(back, words, i, j, A):
    if j == i + 1 and not back[(i, j, A)]:
        return f"({A} {words[i]})"
    k, B, C = back[(i, j, A)][0]                # ilk türetimi izle
    return f"({A} {build(back, words, i, k, B)} {build(back, words, k, j, C)})"

words = "I prefer a morning flight".split()
table, back = cky_parse(words)
print("S" in table[(0, len(words))])            # True -> recognized
print(build(back, words, 0, len(words), "S"))
# (S (NP I) (VP (Verb prefer) (NP (Det a) (Nominal (Nominal morning) (Noun flight)))))
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (çalıştırılıp çıktı doğrulandı). `back[...]` listesinde birden fazla eleman varsa cümle ambiguous'tur; hepsini gezmek tüm ağaçları verir.

#### NLTK — CFG'yi CNF'ye çevirmek

```python
>>> from nltk import CFG
>>> grammar = CFG.fromstring("""
... S -> NP VP
... PP -> P NP
... NP -> NP PP P
... NP -> 'the' Nom | 'a' Nom
... VP -> V NP | VP PP
... Det -> 'a' | 'the'
... Nom -> 'dog' | 'cat'
... V -> 'chased' | 'sat'
... P -> 'on' | 'in'
... """)
>>> grammar
<Grammar with 15 productions>
>>> grammar.chomsky_normal_form()
<Grammar with 18 productions>
```

> Kaynak: [nltk/test/grammar.doctest](https://github.com/nltk/nltk/blob/af02250e57016cfacfc89cd5da6ccfd02a69ee85/nltk/test/grammar.doctest#L71-L88) — NLTK (develop, commit af02250)

- `chomsky_normal_form()` içeride sırasıyla `eliminate_start` → `binarize` (3+ sembollü RHS'leri böl) → `remove_mixed_rules` ('the' Nom gibi karışık RHS) → `remove_unitary_rules` adımlarını uyguluyor ([grammar.py L739-L760](https://github.com/nltk/nltk/blob/af02250e57016cfacfc89cd5da6ccfd02a69ee85/nltk/grammar.py#L739-L760)) — slayttaki 3 kural tipinin birebir karşılığı. $\varepsilon$-kurallı gramerde `ValueError` verir.

### Disambiguation

- CKY **tüm olası parse tree'leri** verir ama aralarında **disambiguate etmez** (hangisinin doğru olduğunu söylemez).
- Çözüm yaklaşımları:
    - **Probabilistic CFGs (PCFG)**
    - **Span-based neural constituency parsing**

#### Probabilistic CFGs — idea

- Her kurala aynı ağırlığı vermek yerine **parse tree'nin kenarlarına (kurallara) olasılık** ver.
- **En olası geçerli parse tree**'yi hesapla ve onu doğru parse kabul et.
- Her kural $A \to \beta$ için $P(A \to \beta \mid A)$; aynı LHS'li kuralların olasılıkları toplamı 1:

$$
\sum_{\beta} P(A \to \beta \mid A) = 1
\qquad
P(T, S) = \prod_{(A \to \beta)\, \in\, T} P(A \to \beta \mid A)
\qquad
\hat{T}(S) = \underset{T:\ \text{yield}(T) = S}{\operatorname{argmax}}\ P(T)
$$

- **Eğitim — yine MLE:** treebank sayımlarından:

$$
P(A \to \beta \mid A) = \frac{C(A \to \beta)}{\sum_{\gamma} C(A \to \gamma)} = \frac{C(A \to \beta)}{C(A)}
$$

- MLE'nin her zamanki uyarıları (caveats) geçerli: görülmemiş olaylar sıfır olasılık alır → **smoothing** kullanılabilir; özellikle **preterminal kurallar** için (POS tag'den kelime üretimi, ör. $Noun \to word$).
- CKY'nin olasılıklı versiyonu (**probabilistic CKY**) her hücrede her non-terminal için **max olasılığı** tutar — Viterbi'nin ağaç versiyonu.

#### NLTK — PCFG ve `ViterbiParser`

```python
grammar = nltk.PCFG.fromstring("""
    S    -> NP VP              [1.0]
    VP   -> TV NP              [0.4]
    VP   -> IV                 [0.3]
    VP   -> DatV NP NP         [0.3]
    TV   -> 'saw'              [1.0]
    IV   -> 'ate'              [1.0]
    DatV -> 'gave'             [1.0]
    NP   -> 'telescopes'       [0.8]
    NP   -> 'Jack'             [0.2]
    """)
```

```python
>>> viterbi_parser = nltk.ViterbiParser(grammar)
>>> for tree in viterbi_parser.parse(['Jack', 'saw', 'telescopes']):
...     print(tree)
(S (NP Jack) (VP (TV saw) (NP telescopes))) (p=0.064)
```

> Kaynak: [NLTK Book, Chapter 8, §6.3 Weighted Grammar](https://www.nltk.org/book/ch08.html) — NLTK 3

- Kontrol: $1.0 \times 0.2 \times 0.4 \times 1.0 \times 0.8 = 0.064$ ($S \to NP\ VP$, $NP \to Jack$, $VP \to TV\ NP$, $TV \to saw$, $NP \to telescopes$).

#### Span-based neural constituency parsing

- CKY'nin **neural uzantısı** (Stern et al., 2017; Kitaev & Klein, 2018).
- Bir **neural classifier** her constituent'a (her span + label'a) bir **skor** atamak üzere eğitilir.
    - Her $span(i, j)$ için neural network bir **temsil** (ör. Transformer/BiLSTM çıktılarından $h_j - h_i$) üretir; bu temsil span'in NP, VP, ... olma skorunu verir.
- CKY algoritması skorları tutacak ve **geçerli parse tree'lerin skorlarını** hesaplayacak şekilde değiştirilir (ağacın skoru = span skorlarının toplamı).
- **En yüksek skorlu parse tree** doğru kabul edilir:

$$
\hat{T} = \underset{T}{\operatorname{argmax}} \sum_{(i, j, l) \in T} s(i, j, l)
$$

- **El yazımı gramer kuralı kullanmaz**; span'lerin öğrenilmiş neural temsillerine dayanır → veriden öğrenerek daha esnek ve daha doğru.

![Span skorunun hesaplanması: cümle subword'lere bölünüp encoder'dan geçiyor, fencepost temsilleri h_i ve h_j'nin farkı (h_j − h_i) span'i temsil ediyor, bir MLP bu span'e (the flight, i=1, j=3) NP skoru veriyor; skorlar CKY tablosunda birleştiriliyor.](../../../NLP/fig/nlpB_book_slp3_fig19_15.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Chapter 19, Figure 19.15 (Kitaev et al., 2019'un parser'ı) — [web.stanford.edu/~jurafsky/slp3/19.pdf](https://web.stanford.edu/~jurafsky/slp3/19.pdf)

- Figürü alttan yukarı oku: kelimeler encoder'dan geçiyor, fencepost'lardaki (0, 1, 2, ...) temsillerden *the flight* span'i için $h_3 - h_1$ hesaplanıyor, MLP bundan her label için bir skor $s(1, 3, \text{NP})$ çıkarıyor; en üstteki CKY tablosu bu skorları toplayıp en iyi ağacı buluyor.

Berkeley Neural Parser (benepar) — Kitaev & Klein (2018)'in resmî kodu, spaCy entegrasyonu:

```python
>>> import benepar, spacy
>>> nlp = spacy.load('en_core_web_md')
>>> if spacy.__version__.startswith('2'):
        nlp.add_pipe(benepar.BeneparComponent("benepar_en3"))
    else:
        nlp.add_pipe("benepar", config={"model": "benepar_en3"})
>>> doc = nlp("The time for action is now. It's never too late to do something.")
>>> sent = list(doc.sents)[0]
>>> print(sent._.parse_string)
(S (NP (NP (DT The) (NN time)) (PP (IN for) (NP (NN action)))) (VP (VBZ is) (ADVP (RB now))) (. .))
>>> sent._.labels
('S',)
>>> list(sent._.children)[0]
The time for action
```

> Kaynak: [nikitakit/self-attentive-parser — README.md, Usage with spaCy](https://github.com/nikitakit/self-attentive-parser/blob/24435a156a64d7433829e9a500a81f46b7e58030/README.md#L48-L63) — benepar 0.2.x (önce `pip install benepar` ve `benepar.download('benepar_en3')`)

### Evaluating parsers — PARSEVAL

- **PARSEVAL metrics** (Black et al., 1991): algoritmanın çıktısını **elle etiketlenmiş referans parse** ile karşılaştırır.
- Bir constituent, referans parse'ta **aynı span için aynı label**'lı constituent ile eşleşiyorsa **doğrudur**.

$$
\text{labeled recall} = \frac{\#\ \text{correct constituents in hypothesis parse of } s}{\#\ \text{total constituents in reference parse of } s}
$$

$$
\text{labeled precision} = \frac{\#\ \text{correct constituents in hypothesis parse of } s}{\#\ \text{total constituents in hypothesis parse of } s}
$$

- **Recall:** parser referanstaki constituent'ları ne kadar eksiksiz yakaladı? **Precision:** parser'ın ürettiği constituent'ların ne kadarı doğru?
- Genelde ikisinin harmonik ortalaması **F1** raporlanır: $F_1 = \frac{2PR}{P + R}$. Standart araç `evalb`; Penn Treebank'te güncel neural parser'lar ~95–96 F1'e ulaşıyor.

### Context-Free Grammars — summary

- Dillerin sözdizimsel analizinin temel taşlarından biri: doğal diller ve programlama dilleri.
- **Syntactic parsing** → bir cümleye sözdizimsel yapı atamak.
- Parse tree'ler: **grammar checking**'de kullanılır, **semantic analysis**'e yardım eder, öğeler arasındaki **ilişkileri bulmayı** kolaylaştırır.

### Sık yapılan hatalar / sınav tuzakları

- CKY **CNF ister**; önce dönüşüm. Unit production'ları kaldırmayı unutma (notun ilk versiyonunda $S \to VP$, $NP \to Pronoun$ kalmıştı — CNF değil).
- Fencepost'lar kelimelerin **arasında**: $span(i, j)$ $j - i$ kelime içerir; $span(2,3)$ = *flight* (tek kelime), $span(2,4)$ = *flight through*.
- Tablo boyutu $(n+1) \times (n+1)$; cevap **$[0, n]$** hücresinde, $[0, n-1]$'de değil.
- Dolum sırası: **sütun sütun, aşağıdan yukarı**; bir hücre doldurulurken $k$ üzerinden **tüm** bölme noktaları denenmeli.
- Karmaşıklık **$O(n^3 |G|)$** (recognition). Tüm parse'ları listelemek üstel olabilir.
- CKY tek başına disambiguate **etmez**; PCFG/neural skorlar gerekir.
- PARSEVAL'de recall paydası **referans**, precision paydası **hipotez** constituent sayısı.

### Endüstride

- Klasik CKY + PCFG bugün daha çok **eğitim ve araştırma** amaçlı; üretimde neural constituency parser'lar (**benepar**, **Stanza** constituency parser) veya çoğunlukla **dependency parser**'lar (spaCy, Stanza, UDPipe, Trankit) kullanılıyor.
- CKY/chart parsing fikri: grammar-constrained LLM decoding, compiler'lar (LR/Earley parser'lar), RNA sekondar yapı tahmini (biyoinformatikte CKY benzeri DP), ve span-based NER/SRL modellerinde (span enumeration + skor) yaşıyor.
- Parse ağaçları: grammar checker'lar, bilgi çıkarımı (relation extraction için yol özellikleri), syntax-aware data augmentation.

### Pratik

- **Soru:** Verilen CFG'yi CNF'ye çevir: $S \to Aux\ NP\ VP$, $S \to VP$, $NP \to Pronoun$, $VP \to Verb$, $Pronoun \to I \mid she \mid me$, $Verb \to run \mid sleep \mid swim$.
    - **Cevap:** $S \to X1\ VP$, $X1 \to Aux\ NP$, $S \to run \mid sleep \mid swim$, $NP \to I \mid she \mid me$, $VP \to run \mid sleep \mid swim$.
- **Soru:** *I prefer a morning flight* için CKY tablosunu kur ve olası parse'ları bul.
    - **Cevap:** yukarıdaki tablo; $[0,5]$'te S var, tek parse: `(S (NP I) (VP (Verb prefer) (NP (Det a) (Nominal (Nominal morning) (Noun flight)))))`.
- **Soru:** *Book the flight through Houston* tablosunda $[0,5]$'te neden birden fazla label var ve cümle ambiguous mu?
    - **Cevap:** S, VP, X2; S iki farklı yoldan türetilebilir: $Verb + NP$ (*book [the flight through Houston]*) ve $X2 + PP$ (*[book the flight] [through Houston]*) → PP-attachment ambiguity, iki parse.
- **Soru:** Referans parse'ta 10 constituent, hipotez parse'ta 8 constituent var, bunların 6'sı doğru. Labeled precision, recall, F1?
    - **Cevap:** $P = 6/8 = 0.75$, $R = 6/10 = 0.6$, $F_1 = 2(0.75)(0.6)/1.35 \approx 0.667$.

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 19 "Context-Free Grammars and Constituency Parsing" ve Appendix E "Statistical Constituency Parsing". [web.stanford.edu/~jurafsky/slp3](https://web.stanford.edu/~jurafsky/slp3/)
- Kasami, T. (1965). An efficient recognition and syntax-analysis algorithm for context-free languages. Technical report AFCRL-65-758; Younger, D. H. (1967). Recognition and parsing of context-free languages in time $n^3$. *Information and Control*, 10(2), 189–208. [doi:10.1016/S0019-9958(67)80007-X](https://doi.org/10.1016/S0019-9958(67)80007-X)
- Black, E. et al. (1991). A Procedure for Quantitatively Comparing the Syntactic Coverage of English Grammars. *Speech and Natural Language Workshop*. [ACL Anthology H91-1060](https://aclanthology.org/H91-1060/)
- Stern, M., Andreas, J., & Klein, D. (2017). A Minimal Span-Based Neural Constituency Parser. ACL. [ACL Anthology P17-1076](https://aclanthology.org/P17-1076/)
- Kitaev, N. & Klein, D. (2018). Constituency Parsing with a Self-Attentive Encoder. ACL. [arXiv:1805.01052](https://arxiv.org/abs/1805.01052)
- Kitaev, N., Cao, S., & Klein, D. (2019). Multilingual Constituency Parsing with Self-Attention and Pre-Training. ACL. [arXiv:1812.11760](https://arxiv.org/abs/1812.11760)
- Bird, S., Klein, E., & Loper, E. *Natural Language Processing with Python*, [Chapter 8](https://www.nltk.org/book/ch08.html).
- [Berkeley Neural Parser (benepar) GitHub](https://github.com/nikitakit/self-attentive-parser)
