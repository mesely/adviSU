---
course: NLP
course_title: "Natural Language Processing"
title: "Week 3 — Edit Distance"
language: tr
source: NLP/05_week3_edit_distance.md
covers:
  - "Edit distance nedir; insertion, deletion, substitution; Levenshtein distance."
  - "Nerede kullanılır: spellchecking, bioinformatics (DNA alignment), speech recognition, machine translation."
  - "Problemi tanımlamak: $D(i,j)$; brute force → memoization → tabulation (dynamic programming)."
  - "Edit distance tablosu, backtrace ile alignment; Crab → Ruby örneği."
  - "Gerçek hayatta maliyetler eşit değil: QWERTY klavye ve Nokia 3310 tuş takımı."
sections:
  - {line: 33, title: "Edit Distance"}
  - {line: 104, title: "How to calculate min edit distance?"}
  - {line: 270, title: "The edit distance table"}
  - {line: 311, title: "Keyboard layout and typo probability"}
  - {line: 324, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 333, title: "Endüstride"}
  - {line: 340, title: "Kaynaklar"}
---

## Week 3 — Edit Distance

**Bu bölümde:**

- Edit distance nedir; insertion, deletion, substitution; Levenshtein distance.
- Nerede kullanılır: spellchecking, bioinformatics (DNA alignment), speech recognition, machine translation.
- Problemi tanımlamak: $D(i,j)$; brute force → memoization → tabulation (dynamic programming).
- Edit distance tablosu, backtrace ile alignment; Crab → Ruby örneği.
- Gerçek hayatta maliyetler eşit değil: QWERTY klavye ve Nokia 3310 tuş takımı.

### Edit Distance

**Edit distance** measures how similar two strings $a$ and $b$ are by calculating the **minimum number of operations** required to transform one string into the other. (Soru: iki string arasında kaç edit adımı var?)

Three basic operations:

- **Insertion:** adding a character.
- **Deletion:** removing a character.
- **Substitution:** replacing one character with another.

#### Why is edit distance important?

- **Spellchecking:** a key step in text normalization — the system finds the closest correct word to a misspelled input.
- **Bioinformatics:** DNA similarity between sequences written with the letters A, C, G, T.
- **Speech recognition:** comparing the system's transcription with what was actually said.
- **Machine translation** evaluation, ve daha fazlası (record linkage, fuzzy search, plagiarism detection...).

> Edit distance slaytlarının çoğu Jurafsky & Martin'den alınmıştır.

#### Algorithm: Levenshtein distance

- Birçok edit distance algoritması var; bu derste **Levenshtein distance** (Levenshtein, 1966): the minimum number of edit operations (insertion, deletion, substitution) needed to transform one string into another.
- **Cost of operations:**
    - Insertion: 1
    - Deletion: 1
    - Substitution: 1 (ya da bazı tanımlarda 2 — Levenshtein'ın J&M'deki versiyonunda substitution = 1 deletion + 1 insertion = 2)
- The goal is to find the **minimum cost** between two strings.

#### Alignment

Alignment shows the relationship between two strings by lining up matching and non-matching characters. Örnek: "INTENTION" → "EXECUTION". Alttaki satır operasyonları gösterir — **d**: deletion, **s**: substitution, **i**: insertion; `*` boşluk (gap) demek.

```text
I N T E * N T I O N
| | | | | | | | | |
* E X E C U T I O N
d s s   i s
```

- If each operation has a cost of 1, the edit distance is **5** (1 d + 3 s + 1 i).
- If substitution costs 2 units, the distance is **8** (1 + 3·2 + 1) — substitution pahalı olunca toplam maliyet artar.

#### Alignment in computational biology

Given two sequences of bases, align each letter to a letter or a gap (`-`). Alignment, DNA/RNA/protein dizilerindeki en iyi eşleşmeyi bulup evrimsel ya da fonksiyonel benzerliği göstermek için kullanılır.

```text
-AGGCTATCACCTGACCTCCAGGCCGA--TGCCC---
TAG-CTATCAC--GACCGC--GGTCGATTTGCCCGAC
```

(Hizalanmamış hâlleri: `AGGCTATCACCTGACCTCCAGGCCGATGCCC` ve `TAGCTATCACGACCGCGGTCGATTTGCCCGAC`.)

#### Speech recognition (and MT evaluation)

Edit distance measures the distance between the actual spoken words (reference, R) and the detected transcription (hypothesis, H). The smaller the distance, the better the system — fewer recognition errors. Burada birim karakter değil **kelime**dir; bu metrik **Word Error Rate (WER)** olarak bilinir.

```text
R  Spokesman confirms    senior government adviser was shot
H  Spokesman said    the senior            adviser was shot dead
          S          I            D                        I
```

- `confirms` → `said`: substitution (S); `the`: insertion (I); `government`: deletion (D); `dead`: insertion (I). Toplam 4 edit.

$$
\text{WER} = \frac{S + D + I}{N}
$$

- $S, D, I$: substitution, deletion, insertion sayısı; $N$: reference'taki kelime sayısı. Örnekte $N = 7$, $\text{WER} = 4/7 \approx 0.57$.

### How to calculate min edit distance?

We need to **search for a path** between the two strings using the operators — bir arama problemi:

- **Initial state:** the word we are transforming.
- **Operators:** insert, delete, substitute.
- **Goal state:** the word we are trying to reach.
- **Path cost:** the number of edits (goal is minimizing this).

![intention kelimesinden Del / Ins / Sub ile türeyen üç komşu durum](../../../NLP/fig/nlpA_edit_search.png)

Sorun: arama uzayı çok büyük; her adımda 3 seçenek var ve aynı ara stringlere farklı yollardan tekrar tekrar ulaşılıyor.

#### Defining the edit distance problem

- For two strings $X$ (length $n$) and $Y$ (length $m$),
- we define $D(i,j)$ as the edit distance between $X[1..i]$ and $Y[1..j]$ — i.e. the first $i$ characters of $X$ and the first $j$ characters of $Y$.
- The edit distance between $X$ and $Y$ is thus $D(n,m)$: the minimum number of insertions, deletions and substitutions to turn $X$ into $Y$.

#### Brute force approach

Solve recursively, starting from the $i$-th character of $X$ and the $j$-th character of $Y$:

- If $X[i]$ and $Y[j]$ are the **same**, no edit needed — solve $D(i+1, j+1)$.
- If not, try all three:
    - **Deletion** — remove the character from $X$, solve $D(i+1, j)$.
    - **Insertion** — insert $Y[j]$ into $X$, solve $D(i, j+1)$.
    - **Substitution** — replace $X[i]$ with $Y[j]$, solve $D(i+1, j+1)$.
- Recursively solve every step and take the minimum.
- **Complexity:** $O(3^{n+m})$ in the worst case (slaytta kabaca $O(3^n)$ olarak yazılır) — her adımda 3 dal, recursion derinliği $n+m$'e kadar çıkabilir. **Exponential.**
- **Redundant computations:** Lots of sub-problems are solved multiple times. Örneğin $D(i+1, j+1)$'e hem tek bir substitution ile, hem de bir insertion + bir deletion ile ulaşılabilir — brute force bunu iki kez baştan hesaplar.

#### Memoization method

- **Cache solutions:** Keep a cache of already computed $D(i,j)$ values. After solving $D(i+1, j+1)$ once (say via substitution), store it.
- **Reuse solutions:** When we come across $D(i+1, j+1)$ again (via insertion + deletion), just read it from the cache.
- Compute all paths and take the minimum — ama her alt problem bir kez hesaplanır.
- **Complexity:** $O(nm)$ farklı $(i,j)$ çifti var; her biri $O(1)$ işle hesaplanır → time $O(nm)$, space $O(nm)$ (slaytta $n \approx m$ varsayımıyla $O(n^2)$).

```python
from functools import lru_cache

def edit_distance_memo(x, y):
    @lru_cache(maxsize=None)          # cache: (i, j) -> D(i, j)
    def d(i, j):                      # distance between x[i:] and y[j:]
        if i == len(x):
            return len(y) - j         # kalan her şey insertion
        if j == len(y):
            return len(x) - i         # kalan her şey deletion
        if x[i] == y[j]:
            return d(i + 1, j + 1)    # same character: no edit
        return 1 + min(d(i + 1, j),       # deletion
                       d(i, j + 1),       # insertion
                       d(i + 1, j + 1))   # substitution
    return d(0, 0)

print(edit_distance_memo("intention", "execution"))   # 5
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. (Brute force = aynı fonksiyon `@lru_cache` olmadan.)

#### Tabulation method (dynamic programming)

- **Most optimized method.** Uses **dynamic programming**, **bottom-up**:
    - compute $D(i,j)$ for small $i, j$,
    - then compute larger $D(i,j)$ from the previously computed smaller values,
    - i.e. compute $D(i,j)$ for all $0 \le i \le n$ and $0 \le j \le m$.
- **Dynamic programming:** solving problems by combining solutions to subproblems — break the main problem into sub-problems, solve them optimally, use these solutions to solve the main problem. Hoca: "Will come up in interview questions." Tasarlaması kolay değil; ama iyi tasarlandıktan sonra çözmesi kolay.

**Initialization** (boş string'e/boş string'den dönüşüm):

$$
D(i, 0) = i, \qquad D(0, j) = j
$$

- $D(i,0) = i$: $X$'in ilk $i$ karakterini boş string'e çevirmek için $i$ deletion.
- $D(0,j) = j$: boş string'den $Y$'nin ilk $j$ karakterine ulaşmak için $j$ insertion.

**Recurrence relation:** for each $i = 1 \dots n$, for each $j = 1 \dots m$:

$$
D(i,j) = \min
\begin{cases}
D(i-1, j) + 1 & \text{(deletion)} \\
D(i, j-1) + 1 & \text{(insertion)} \\
D(i-1, j-1) + \begin{cases} 1 & \text{if } X(i) \neq Y(j) \\ 0 & \text{if } X(i) = Y(j) \end{cases} & \text{(substitution / match)}
\end{cases}
$$

(Substitution maliyeti 2 olan versiyonda ilk alt-durumdaki 1 yerine 2 yazılır.)

**Termination:** $D(n,m)$ is the distance.

![MIN-EDIT-DISTANCE algoritması: initialization, recurrence relation ve termination adımları](../../../NLP/fig/nlpA_book_slp3_fig2_21.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure 2.21 — [Chapter 2 "Words and Tokens" PDF](https://web.stanford.edu/~jurafsky/slp3/2.pdf)

Kitaptaki pseudo-code yukarıdaki üç adımın aynısı; tek fark maliyetlerin genel fonksiyon olarak yazılması (`del-cost`, `ins-cost`, `sub-cost`). Bu sayede harfe özel maliyet verilebilir — aşağıdaki "Keyboard layout" fikri tam olarak buna dayanıyor.

- **Complexity:** time $O(nm)$, space $O(nm)$. Sadece mesafe gerekiyorsa (backtrace değil) iki satır tutarak space $O(\min(n,m))$'e indirilebilir.

```python
def min_edit_distance(x, y, sub_cost=1):
    n, m = len(x), len(y)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        D[i][0] = i                      # i deletions
    for j in range(1, m + 1):
        D[0][j] = j                      # j insertions
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(
                D[i - 1][j] + 1,                                        # deletion
                D[i][j - 1] + 1,                                        # insertion
                D[i - 1][j - 1] + (0 if x[i - 1] == y[j - 1] else sub_cost),  # sub
            )
    return D[n][m]

print(min_edit_distance("intention", "execution"))              # 5
print(min_edit_distance("intention", "execution", sub_cost=2))  # 8
print(min_edit_distance("crab", "ruby"))                        # 3
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (çıktılar çalıştırılarak doğrulandı).

NLTK'nın `edit_distance` fonksiyonu aynı tabloyu kurar; tablo başlatma ve tek hücre adımı birebir yukarıdaki initialization ve recurrence:

```python
def _edit_dist_init(len1, len2):
    lev = []
    for i in range(len1):
        lev.append([0] * len2)  # initialize 2D array to zero
    for i in range(len1):
        lev[i][0] = i  # column 0: 0,1,2,3,4,...
    for j in range(len2):
        lev[0][j] = j  # row 0: 0,1,2,3,4,...
    return lev
```

```python
def _edit_dist_step(
    lev, i, j, s1, s2, last_left, last_right, substitution_cost=1, transpositions=False
):
    c1 = s1[i - 1]
    c2 = s2[j - 1]

    # skipping a character in s1
    a = lev[i - 1][j] + 1
    # skipping a character in s2
    b = lev[i][j - 1] + 1
    # substitution
    c = lev[i - 1][j - 1] + (substitution_cost if c1 != c2 else 0)

    # transposition
    d = c + 1  # never picked by default
    if transpositions and last_left > 0 and last_right > 0:
        d = lev[last_left - 1][last_right - 1] + i - last_left + j - last_right - 1

    # pick the cheapest
    lev[i][j] = min(a, b, c, d)
```

> Kaynak: [nltk/nltk — nltk/metrics/distance.py, L55–L89](https://github.com/nltk/nltk/blob/af02250e57016cfacfc89cd5da6ccfd02a69ee85/nltk/metrics/distance.py#L55-L89) — NLTK (develop branch)

Kullanımı: `nltk.edit_distance("intention", "execution")` → 5; `substitution_cost=2` ile 8; `transpositions=True` ile "ab" → "ba" tek adım sayılır (Damerau-Levenshtein). Hizalamayı da istiyorsan `nltk.metrics.distance.edit_distance_align(s1, s2)` backtrace ile $(i, j)$ eşleşme listesini döner.

### The edit distance table

The table not only gives the minimum number of operations but also lets us **trace the exact operations** by following the path backward.

**Path explanation** (satırlar $X$, sütunlar $Y$; tablo alttan yukarı çizildiğinde):

- **Going diagonally** ($D(i-1,j-1) \to D(i,j)$):
    - substitution if the characters differ,
    - no operation (match) if the characters are the same — sadece bir sonraki karakter çiftine geçilir.
- **Moving upwards** ($D(i-1,j) \to D(i,j)$): **deletion** of a character from the first string $X$.
- **Moving right** ($D(i,j-1) \to D(i,j)$): **insertion** of a character from the second string $Y$ into the first.

**Tracing the path (backtrace):**

- Once the table is filled, start from the final cell $D(n,m)$ and walk back to $D(0,0)$.
- For each cell, decide which neighbour (diagonal, below, left) produced the current value — yani her hücrede hangi operasyonun minimumu verdiğini bir "pointer" olarak saklarsın.
- Backtrace'in maliyeti $O(n+m)$.

![intention → execution tablosu: her hücrede değer ve backpointer okları; kalın hücreler bir minimum alignment yolunu gösteriyor](../../../NLP/fig/nlpA_book_slp3_fig2_22.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Figure 2.22 — [Chapter 2 "Words and Tokens" PDF](https://web.stanford.edu/~jurafsky/slp3/2.pdf)

Bu tabloda substitution maliyeti 2 (Levenshtein'ın J&M versiyonu), bu yüzden sağ alt köşe 8. Satırlar kaynak (*intention*), sütunlar hedef (*execution*); tablo yukarıdan aşağı çizildiği için burada ↑ deletion, ← insertion, ↖ substitution/match. Birden fazla ok olan hücrelerde minimum birden çok komşudan geliyor; kalın hücreleri $D(n,m)$'den geriye takip etmek backtrace'in kendisi.

#### Example: distance from Crab → Ruby

$X$ = CRAB (satırlar, alttan yukarı), $Y$ = RUBY (sütunlar), unit costs:

| | | | | | |
|---|---|---|---|---|---|
| **B** | 4 | 3 | 3 | 2 | **3** |
| **A** | 3 | 2 | 2 | 3 | 4 |
| **R** | 2 | 1 | 2 | 3 | 4 |
| **C** | 1 | 1 | 2 | 3 | 4 |
| **#** | 0 | 1 | 2 | 3 | 4 |
| | **#** | **R** | **U** | **B** | **Y** |

- Sonuç: $D(4,4) = 3$.
- Bir optimal yol: C'yi **sil** (1), R = R **match** (0), A → U **substitute** (1), B = B **match** (0), Y'yi **ekle** (1). Toplam 3.
- Örnek hücre hesabı: $D(\text{CR}, \text{R})$: R = R olduğu için diagonal'den $D(\text{C}, \varnothing) + 0 = 1$.

### Keyboard layout and typo probability

Unit cost her substitution'ı eşit sayıyor; gerçek hayatta öyle değil.

- **QWERTY keyboard:**
    - Letters that are closer to each other are more likely to be mistyped.
    - With unit costs, mistyping `s` as `d` and `s` as `o` cost the same.
    - But on QWERTY, `s` and `d` are adjacent, so `s` → `d` is far more probable than `s` → `o`.
- **Old mobile keypads (Nokia 3310):**
    - Letters are grouped on number keys: G, H and I are on the same key (4).
    - So a typo like `g` → `h` is more probable than `g` → `a`. Klavye mantığı burada geçerli değil, tuş grubu belirleyici.
- **Conclusion:** The likelihood of a typo depends on the physical input device. Daha iyi bir spellchecker için substitution maliyetleri sabit 1 yerine **olasılığa dayalı** (confusion matrix'ten öğrenilen) ağırlıklarla verilir — Kernighan, Church & Gale (1990)'nın noisy channel spelling modeli bunu yapar.

### Sık yapılan hatalar / sınav tuzakları

- Initialization'ı unutma: $D(i,0) = i$ ve $D(0,j) = j$; tablo 0'larla değil, bu değerlerle başlar.
- Karakterler aynıysa diagonal maliyet **0**'dır, 1 değil.
- Substitution maliyeti 2 seçilirse, bir substitution bir deletion + bir insertion'dan pahalı değildir (ikisi de 2); "intention → execution" 5'ten 8'e çıkar. Sınavda hangi maliyetin kullanıldığına dikkat et.
- Brute force exponential, memoization ve tabulation $O(nm)$ time. Memoization top-down (recursive + cache), tabulation bottom-up (döngü ile tablo).
- Edit distance simetriktir (unit cost'ta): $X \to Y$ mesafesi = $Y \to X$ mesafesi; ama bir yöndeki deletion diğer yönde insertion olur.
- WER hesaplarken payda reference'taki kelime sayısıdır, hypothesis'teki değil; WER 1'i geçebilir.

### Endüstride

- **Fuzzy matching / record linkage:** müşteri isimlerini, adresleri eşleştirmek için `rapidfuzz` (C++ hızında Levenshtein, Jaro-Winkler), PostgreSQL'de `fuzzystrmatch` eklentisi (`levenshtein()`), `pg_trgm` ile trigram benzerliği.
- **Arama motorları:** Elasticsearch/OpenSearch "fuzzy query" Damerau-Levenshtein mesafesi 1–2 ile yazım hatalarını tolere eder.
- **ASR ve MT değerlendirme:** WER (speech), CER (character error rate), TER (translation edit rate) hepsi edit distance tabanlıdır; `jiwer` paketi WER hesaplar.
- **Bioinformatics:** Needleman–Wunsch (global) ve Smith–Waterman (local) alignment aynı DP fikrinin skor matrisli versiyonlarıdır; Biopython `PairwiseAligner`.

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft). Minimum edit distance bölümü (eski taslakta Chapter 2 "Regular Expressions, Text Normalization, Edit Distance", §2.8). <https://web.stanford.edu/~jurafsky/slp3/>
- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft, August 2026), Chapter 2 "Words and Tokens", §2.9 Minimum Edit Distance (Figure 2.21–2.22 buradan). <https://web.stanford.edu/~jurafsky/slp3/2.pdf>
- Jurafsky, D. *Minimum Edit Distance* ders slaytları (Stanford CS124). <https://web.stanford.edu/class/cs124/lec/med.pdf>
- Levenshtein, V. I. (1966). Binary codes capable of correcting deletions, insertions, and reversals. *Soviet Physics Doklady* 10(8), 707–710. (Açık erişim linki yok.)
- Wagner, R. A. & Fischer, M. J. (1974). The String-to-String Correction Problem. *Journal of the ACM* 21(1), 168–173. (Açık erişim linki yok.)
- Kernighan, M. D., Church, K. W. & Gale, W. A. (1990). A Spelling Correction Program Based on a Noisy Channel Model. *COLING 1990*. <https://aclanthology.org/C90-2036/>
- NLTK source: `nltk/metrics/distance.py`. <https://github.com/nltk/nltk/blob/develop/nltk/metrics/distance.py>
