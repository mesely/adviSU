---
course: NLP
course_title: "Natural Language Processing"
title: "Week 8–9 — Context-Free Grammars (CFG)"
language: tr
source: NLP/24_week8_9_context_free_grammars.md
covers:
  - "Grammar, syntax ve parsing tanımları; neden tam gramer analizine (full grammatical analysis) ihtiyaç var?"
  - "Constituency, CFG kuralları, terminal / non-terminal semboller, lexicon ve kural yapısı."
  - "CFG ile string üretimi (derivation) ve parse tree'ler; *a flight* ve *I prefer a morning flight* örnekleri."
  - "CFG'nin formal tanımı $(N, \\Sigma, R, S)$, notasyonlar, dil tanımı $L_G$, treebank'ler, grammar equivalence."
  - "Chomsky Normal Form (CNF) ve dönüşüm; ambiguity türleri (POS, attachment, coordination)."
  - "NLTK ile CFG tanımlama, parse etme ve Penn Treebank'e erişim."
sections:
  - {line: 47, title: "Grammar (Dil Bilgisi)"}
  - {line: 55, title: "Grammar and Parsing"}
  - {line: 62, title: "Why do we need full grammatical analysis?"}
  - {line: 76, title: "Constituency (Bileşenlik)"}
  - {line: 88, title: "Context-Free Grammars"}
  - {line: 140, title: "Generating strings with CFG rules"}
  - {line: 207, title: "Formal definition — CFG"}
  - {line: 235, title: "Defining a language"}
  - {line: 255, title: "Treebanks"}
  - {line: 284, title: "Grammar equivalence"}
  - {line: 294, title: "Chomsky Normal Form (CNF)"}
  - {line: 324, title: "Ambiguity"}
  - {line: 391, title: "CFG in code (NLTK)"}
  - {line: 483, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 493, title: "Endüstride"}
  - {line: 499, title: "Pratik"}
  - {line: 518, title: "Kaynaklar"}
---

## Week 8–9 — Context-Free Grammars (CFG)

**Bu bölümde:**

- Grammar, syntax ve parsing tanımları; neden tam gramer analizine (full grammatical analysis) ihtiyaç var?
- Constituency, CFG kuralları, terminal / non-terminal semboller, lexicon ve kural yapısı.
- CFG ile string üretimi (derivation) ve parse tree'ler; *a flight* ve *I prefer a morning flight* örnekleri.
- CFG'nin formal tanımı $(N, \Sigma, R, S)$, notasyonlar, dil tanımı $L_G$, treebank'ler, grammar equivalence.
- Chomsky Normal Form (CNF) ve dönüşüm; ambiguity türleri (POS, attachment, coordination).
- NLTK ile CFG tanımlama, parse etme ve Penn Treebank'e erişim.

**Learning goals (Week 9):** (1) Describe context-free grammars formally, (2) apply production rules to generate sentences given a CFG, (3) convert CFGs to Chomsky Normal Form, (4) apply CKY algorithm to parse sentences using a CFG (CKY bir sonraki parçada).

### Grammar (Dil Bilgisi)

- **Grammar**, dilin yapısına dair kuralları ifade eder: kelimelerin nasıl şekil değiştirdiği ve diğer kelimelerle birleşerek nasıl cümle oluşturduğu. Cambridge Dictionary tanımı:
    - *"(the study or use of) the rules about how words change their form and combine with other words to make sentences."*
- **Tarihsel bağlam:** grammar çok uzun süredir çalışılıyor. Sanskrit dil bilgisi tarifi (Pāṇini geleneği) **MÖ 7.–4. yüzyıllar** arasında yazıldı.
- **Syntax (söz dizimi):** cümlelerin yapısını ve kelimelerin birbiriyle ilişkisini inceleyen alan. Yunanca *syntaxis* = "setting out together or arrangement" (birlikte yerleştirme / düzenleme).
- **POS tags:** kelimenin cümledeki görevini (noun, verb, adjective, ...) belirten etiketler. İlginç bir şekilde **MÖ 1. yüzyıldan** kalma kelime türü kategorileri (Dionysius Thrax) hâlâ kullanımda.

### Grammar and Parsing

- **Formal models of grammatical structures:** dil bilgisi yapılarını kurallar ve matematiksel temellerle ifade eden formal modeller — ve bu yapıları **parse** etmek.
- **Parsing:** bir cümleyi dil bilgisel parçalarına ayırmak; Cambridge tanımı: *"to separate a sentence into grammatical parts, such as subject, verb, etc."*
- **Context-Free Grammars (CFG):** dillerin syntax'ını temsil etmek için birçok formal modelin kullandığı temel yapı. Bu kurallarla bir cümlenin doğru kurulup kurulmadığı kontrol edilebilir.
- **CKY (Cocke–Kasami–Younger) algorithm:** CFG'ler için parsing algoritması — bir cümlenin CFG'ye uyup uymadığını kontrol eder ve cümleyi gramatik olarak analiz eder.

### Why do we need full grammatical analysis?

Şimdiye kadarki cümle ve kelime modellerimiz **kısa menzilli (short-range)** idi:

| Model | Bağlam | Sınırlama |
|---|---|---|
| **Bag-of-words** | Sıra yok | Kelimelerin sırası ve ilişkisi tamamen göz ardı edilir |
| **N-gram** | Önceki $n-1$ kelime | Sabit uzunlukta (fixed-length) geçmiş |
| **HMM** | Önceki state | Sabit uzunlukta geçmiş |

- Ama dilde **long-range dependencies** var:
    - *The cat runs around* — kısa geçmiş yeterli.
    - *The cat with the yellow spots that is my sister's runs around* — *the cat* ile *runs around* arasında uzun mesafe var; özne–yüklem uyumu (*cat ... runs*) aradaki ifadeye rağmen korunuyor. Bunu yakalamak için **tam gramer analizi** gerekir.

### Constituency (Bileşenlik)

- **Tanım:** bir kelime grubuna **tek bir birim (constituent)** atamak. Cümlede belirli anlamı olan kelime gruplarını tanımlayıp bu grupların nasıl birleştiğini anlamamızı sağlar.
- Constituent kümesini ve bunların nasıl birleştirilebileceğini belirlemek, **gramer geliştirmenin bir parçasıdır**.
- **Örnek — Noun Phrase (NP):** *the girl in the purple skirt* (mor etekli kız) bir NP'dir ve cümlenin öznesi olabilir.
- **Substitution testi:** aynı türdeki constituent'lar cümlenin gramerini bozmadan birbirinin yerine konabilir ve *and/or* ile birleştirilebilir:
    - *The boy* ran quickly
    - *The girl in the purple skirt* ran quickly
    - *The boy and the girl* ran quickly
    - → genel kalıp: **NP** ran quickly
- **Önemi:** hangi kelimelerin birlikte anlamlı bir birim oluşturduğunu ve bu birimlerin cümle yapısına nasıl katkı verdiğini gösterir.

### Context-Free Grammars

- **Sözdizimsel analizin temellerinden biri:**
    - Doğal diller (insan dilleri)
    - **Programlama dilleri de!** — compiler'lar (BNF = Backus–Naur Form bir CFG gösterimidir).
- Doğal dillerdeki **constituent structure**'ı modeller.
- **Tarihçe:**
    - Grameri constituent'lara dayandırma fikri: **Wilhelm Wundt (1900)**.
    - Formalizasyon: **Noam Chomsky (1956)** ve **John Backus (1959)**.
- Bir CFG şunlardan oluşur:
    - **Set of rules (productions):** constituent'ların nasıl gruplanıp sıralanabileceğini söyleyen kurallar.
    - **Lexicon:** kelimeler/semboller kümesi.
- Bu kurallarla cümle **üretebilir (generate)** ve **doğrulayabiliriz (validate)**.

#### Örnek kurallar

```text
NP      -> Det Nominal
NP      -> ProperNoun
Nominal -> Noun | Nominal Noun
```

- $NP \to Det\ Nominal$: NP bir determiner ve bir nominal içerir (*the cat*).
- $NP \to ProperNoun$: NP özel isim olabilir (*John*).
- $Nominal \to Noun \mid Nominal\ Noun$: nominal bir isim ya da isim + isim olabilir (*cat*, *house cat*).
- **Kurallar recursive ve hiyerarşik olarak iç içe olabilir:** $Nominal \to Nominal\ Noun$ kuralı Noun, Noun Noun, Noun Noun Noun, ... üretir (*morning flight*, *morning flight schedule*). Karmaşık yapılar böyle kurulur.

#### Symbol types

- **Terminal symbols:** dilin kelimeleri; daha fazla üretilemez (türetme orada biter).
    - $Noun \to cat$: *cat* terminaldir.
- **Non-terminal symbols:** terminaller üzerindeki soyutlamalar; gramatik yapının üst düzey temsili.
    - $NP \to Det\ Noun$: NP non-terminal'dir, başka semboller içerir.
- **Terminal semboller kümesi lexicon'u oluşturur.**

#### Structure of context-free rules

- **Right-hand side (RHS):** bir veya daha fazla terminal ve non-terminal'den oluşan **sıralı liste** (ör. *Det Nominal* veya *Noun*).
- **Left-hand side (LHS):** **tek bir non-terminal** (ör. *NP* veya *Nominal*).
- Her kelimeyle ilişkili non-terminal, o kelimenin **POS tag**'idir: $Noun \to cat$, $Verb \to run$.

Örnek gramer + lexicon:

```text
NP         -> Det Nominal
NP         -> ProperNoun
Nominal    -> Noun | Nominal Noun
Det        -> the | a | an
ProperNoun -> Janet
Noun       -> girl | boy | flight
```

### Generating strings with CFG rules

*a flight* ifadesini üretelim:

| Adım | String | Uygulanan kural |
|---|---|---|
| 1 | NP | NP ile başla |
| 2 | Det Nominal | $NP \to Det\ Nominal$ |
| 3 | a Nominal | $Det \to a$ |
| 4 | a Noun | $Nominal \to Noun$ |
| 5 | a flight | $Noun \to flight$ |

- *a flight*, NP non-terminal'inden **türetilebilir (derived)**.
- Türetme (derivation) bir **parse tree** ile gösterilebilir; ağaçtan türetme yolu okunabilir.
- Parse tree'ler kökte genellikle **S** (start symbol, çoğunlukla *sentence*) ile başlar.

![*a flight* için parse tree (NP → Det Nom; Det → a; Nom → Noun → flight)](../../../NLP/fig/nlpB_a_flight_tree.png)

#### Expanded example

Gramere şu kuralları da ekleyelim:

| Kural | Örnek |
|---|---|
| $S \to NP\ VP$ | *I + love summer breeze* |
| $VP \to Verb\ NP$ | *love + summer breeze* |
| $VP \to Verb\ NP\ PP$ | *stroll + the garden + in the morning* |
| $VP \to Verb\ PP$ | *stroll + in the morning* |
| $PP \to Preposition\ NP$ | *from + Los Angeles* |

#### Exercise — *I prefer a morning flight*

Bu cümleyi üretme adımlarını göster. Gramer:

```text
S       -> NP VP
VP      -> Verb NP
NP      -> Pronoun
NP      -> Det Nominal
Nominal -> Nominal Noun
Nominal -> Noun
Pronoun -> I
Verb    -> prefer
Det     -> a
Noun    -> morning | flight
```

Derivation (leftmost):

$$
\begin{aligned}
S &\Rightarrow NP\ VP \Rightarrow Pronoun\ VP \Rightarrow I\ VP \Rightarrow I\ Verb\ NP \Rightarrow I\ prefer\ NP \\
&\Rightarrow I\ prefer\ Det\ Nominal \Rightarrow I\ prefer\ a\ Nominal \Rightarrow I\ prefer\ a\ Nominal\ Noun \\
&\Rightarrow I\ prefer\ a\ Noun\ Noun \Rightarrow I\ prefer\ a\ morning\ Noun \Rightarrow I\ prefer\ a\ morning\ flight
\end{aligned}
$$

Bracketed gösterim:

```text
[S [NP [Pro I]] [VP [V prefer] [NP [Det a] [Nom [Nom [N morning]] [N flight]]]]]
```

![*I prefer a morning flight* parse tree'si — J&M Figure 17.4](../../../NLP/fig/nlpB_prefer_tree.png)

- Not: slayttaki bracket gösterimi `[Nom [N morning] [Nom [N flight]]]` şeklinde; ama verilen kural $Nominal \to Nominal\ Noun$ (sol-recursive) olduğundan doğru yapı `[Nom [Nom [N morning]] [N flight]]`dir (J&M figürü de böyle: *flight* head noun, *morning* onu niteliyor).

### Formal definition — CFG

Bir context-free grammar $G$ dört parametreyle tanımlanır: $G = (N, \Sigma, R, S)$

| Sembol | Anlam | Örnek |
|---|---|---|
| $N$ | **Non-terminal** semboller kümesi | NP, VP, Nominal |
| $\Sigma$ | **Terminal** semboller kümesi (kelimeler), $N \cap \Sigma = \emptyset$ | *cat, run, a* |
| $R$ | Kurallar kümesi; her kural $A \to \beta$ biçiminde: $A \in N$, $\beta \in (\Sigma \cup N)^*$ | $NP \to Det\ N$, $VP \to Verb\ NP$ |
| $S$ | Belirlenmiş **start symbol**, $S \in N$ | S (sentence) |

- $(\Sigma \cup N)^*$: terminal ve non-terminal'lerden oluşan **tüm sonlu diziler**in (sonsuz) kümesi; $\beta$ bunlardan biri.

#### Notations

- **Büyük harf** → non-terminal (NP, VP, S).
- $S$ → start symbol.
- **Küçük Yunan harfleri** ($\alpha, \beta, \gamma$) → $(\Sigma \cup N)^*$'dan çekilmiş diziler (terminal + non-terminal karışık olabilir).
- **Küçük Roma harfleri** ($u, v, w$) → sadece **terminal** dizileri (string'ler).

#### Context-free?

- CFG'lere **context-free** denir çünkü bir non-terminal'i genişletirken sadece onun kendisine bakarız, **bulunduğu bağlama (context) bakmayız**:
    - $S \to NP\ VP$
    - NP = *The horse*
    - $VP \to Verb\ NP$ = *threw an arrow*
- $NP$'nin nasıl açılacağı, solundaki/sağındaki sembollerden bağımsızdır. (Context-sensitive gramerde kural $\alpha A \gamma \to \alpha \beta \gamma$ biçimindedir: $A$ sadece belirli bir bağlamda $\beta$ olur.)

### Defining a language

- CFG kuralları cümlelerin hem **üretimini (generation)** hem **parsing**'ini tanımlar.
- CFG kuralları + lexicon bir **dil** tanımlar: tüm olası türetmelerin kümesi.
- Verilen kurallarla türetilemeyen cümle **ungrammatical** kabul edilir.
- **Gramatik olmak anlamlı olmak demek değildir:**
    - *Colorless green ideas sleep furiously* — Chomsky. Gramatik olarak doğru ama anlamsız.

#### Formal definition — language

$L_G$: gramer $G$ ile start symbol $S$'ten türetilebilen, terminal sembollerden oluşan string'lerin kümesi:

$$
L_G = \{\, w \mid w \in \Sigma^* \text{ and } S \overset{*}{\Rightarrow} w \,\}
$$

- $w$: terminal sembollerden oluşan bir string (metin).
- $\Sigma^*$: terminal sembollerin tüm olası (sonlu) dizileri.
- $S \overset{*}{\Rightarrow} w$: $S$'ten **sıfır veya daha fazla** türetme adımıyla $w$'ye ulaşılabilir.

### Treebanks

- **Treebank:** cümleleri ve onlara karşılık gelen **parse tree**'leri içeren corpus.
- **Oluşturma:** genellikle otomatik parser'larla parse edilir, sonra **dilbilimciler elle düzeltir** (hand-correction).
- **Penn Treebank:** en yaygın ve kapsamlı treebank'lerden biri; bir örneklemine **NLTK** üzerinden erişilebilir.
- **Kullanım:** treebank'lerden **gramer kuralları çıkarılabilir** (infer grammar rules), belirli yapıların ne sıklıkla kullanıldığı analiz edilebilir.
- Penn Treebank'te VP'yi genişleten **yaklaşık 4,500 kural** var — fiil öbeklerinin ne kadar çeşitli olduğunu gösterir.
- Treebank'lerde ağaçlar genelde LISP tarzı parantezli gösterimle saklanır; Brown corpus'tan bir Penn Treebank cümlesi:

```text
((S
   (NP-SBJ (DT That)
     (JJ cold) (, ,)
     (JJ empty) (NN sky) )
   (VP (VBD was)
     (ADJP-PRD (JJ full)
       (PP (IN of)
         (NP (NN fire)
           (CC and)
           (NN light) ))))
   (. .) ))
```

![Aynı Brown cümlesinin ağaç gösterimi: S → NP-SBJ (That cold , empty sky) + VP (was + ADJP-PRD (full + PP (of fire and light))) + "."](../../../NLP/fig/nlpB_book_slp3_fig19_6.png)

> Figür: Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft), Chapter 19, Figure 19.6 (parantezli gösterim: Figure 19.5a, LDC Treebank3) — [web.stanford.edu/~jurafsky/slp3/19.pdf](https://web.stanford.edu/~jurafsky/slp3/19.pdf)

- Figürde `-SBJ` (subject) ve `-PRD` (predicate) gibi ekler Penn Treebank'in **function tag**'leri; gramer kuralı çıkarırken genelde atılır ($NP \to DT\ JJ\ ,\ JJ\ NN$ gibi çok "düz" kurallar çıkıyor — 4,500 VP kuralının sebebi bu düzlük).

### Grammar equivalence

- Formal olarak bir **dil**, kelime string'lerinin (muhtemelen sonsuz) kümesidir.
- **İki farklı CFG aynı dili üretebilir** — farklı kurallarla aynı cümle kümesi.

| | Aynı string kümesi | Her cümleye aynı phrase structure (ağaç) |
|---|---|---|
| **Strongly equivalent** | Evet | Evet |
| **Weakly equivalent** | Evet | Hayır (en az bir cümlede farklı ağaç) |

### Chomsky Normal Form (CNF)

- **Kural yapılarının formalizasyonu** — gramerleri daha sistematik ve analiz edilebilir kılar.
- Bir CFG şu durumda CNF'dedir:
    - **$\varepsilon$-free:** boş string üreten kural yok.
    - Her kuralın RHS'i ya **iki non-terminal** ya da **tek bir terminal**dir:
        - $A \to B\ C$
        - $A \to a$
    - ($A, B, C$ non-terminal; $a$ terminal.)
- **Binary branching:** CNF'de parse tree'ler ikili dallanır (her iç düğümün 1 ya da 2 çocuğu var; preterminal → kelime tek çocuk).

#### CNF conversion

- **Her CFG, weakly equivalent bir CNF gramerine dönüştürülebilir** (dil aynı kalır, ağaç yapısı değişebilir).
- RHS'i 2'den uzun kural → yeni non-terminal ile böl:

$$
A \to B\ C\ D \quad\Longrightarrow\quad A \to B\ X, \qquad X \to C\ D
$$

- **Örnek — Penn Treebank'teki VP kuralı:** $VP \to VBD\ NP\ PP^*$ (bir VBD, bir NP, sıfır veya daha fazla PP).
    - Treebank'te bu düz (flat) kurallar olarak görünür:
        - $VP \to VBD\ NP\ PP$
        - $VP \to VBD\ NP\ PP\ PP$
        - $VP \to VBD\ NP\ PP\ PP\ PP$
        - $VP \to VBD\ NP\ PP\ PP\ PP\ PP$
    - Bunların hepsi iki kuralla ikili yapıya getirilebilir: $VP \to VBD\ NP$ ve $VP \to VP\ PP$ (her PP bir üst VP katmanı ekler).
- **Chomsky-adjunction:** $A \to A\ B$ biçimli kurallar; bir sembolün kendisini + başka bir sembolü üretmesi. Tekrarlayan/recursive yapıları (sınırsız PP eklemek gibi) temsil eder.
- Tam CNF dönüşüm adımları (ε-kuralları silme, unit production'ları kaldırma, terminal'leri ayırma, uzun kuralları bölme) bir sonraki parçada CKY ile birlikte anlatılıyor.

### Ambiguity

- Parser'lar için **en ciddi problem**.
- **Structural ambiguity:** gramer bir cümleye **birden fazla parse** atayabilir.

#### POS ambiguity

- POS belirsizliği de farklı parse'lara (structural ambiguity) yol açabilir.
- Birden fazla geçerli POS tag'i olan open-class kelimeler: *light* — adjective mi noun mu?

#### Attachment ambiguity

- Bir constituent parse tree'ye **birden fazla yere** bağlanabilir; farklı bağlamalar farklı anlamlar verir.
- Captain Spaulding'in (Groucho Marx, *Animal Crackers*) ünlü repliği: ***I shot an elephant in my pajamas***
    - **Parse 1 (PP → NP'ye bağlı):** *in my pajamas* fili niteliyor → "Fil, pijamalarımın içindeydi."
    - **Parse 2 (PP → VP'ye bağlı):** *in my pajamas* vurma eylemini/özneyi niteliyor → "Pijamalarımın içindeyken bir fil vurdum."
- **POS tag'leri aynı olsa bile** iki farklı parse tree ve iki farklı anlam → **PP-attachment ambiguity**.

![*I shot an elephant in my pajamas*: solda PP Nominal'e (fil pijamada), sağda VP'ye bağlı — J&M Figure 18.2](../../../NLP/fig/nlpB_elephant_pp.png)

- PP ya NP'ye ya VP'ye bağlanabilir.

**Exercise:** Aşağıdaki kurallarla *I saw a girl with a telescope* için iki farklı parse tree yaz.

```text
S       -> NP VP
NP      -> Pronoun
VP      -> Verb NP PP
VP      -> Verb NP
NP      -> NP PP
NP      -> Det Nominal
Nominal -> Noun
PP      -> Preposition NP
PN -> I,  V -> saw,  Det -> a,  Noun -> girl | telescope,  Preposition -> with
```

**Cevap:**

![PP-attachment: solda *with a telescope* VP'ye bağlı (teleskopla gördüm), sağda NP'ye bağlı (teleskoplu kızı gördüm) — FNLP @ UoE slaytlarından](../../../NLP/fig/nlpB_telescope_pp.png)

```text
VP-attachment: [S [NP [PN I]] [VP [V saw] [NP [Det a] [Nom [N girl]]]
                                   [PP [P with] [NP [Det a] [Nom [N telescope]]]]]]
NP-attachment: [S [NP [PN I]] [VP [V saw] [NP [NP [Det a] [Nom [N girl]]]
                                              [PP [P with] [NP [Det a] [Nom [N telescope]]]]]]]
```

#### Coordination ambiguity

- *and* gibi bağlaçlarla birleştirilmiş öbekler birden fazla şekilde gruplanabilir.
- *Good cats and dogs* →
    - *good (cats and dogs)* — hem kediler hem köpekler iyi
    - *(good cats) and (dogs)* — sadece kediler iyi
- **İkisi de gramatik olarak doğru ve anlamsal olarak mantıklı.**

#### Complex example — Brown corpus

> *President Kennedy today pushed aside other White House business to devote all his time and attention to working on the Berlin crisis address he will deliver tomorrow night to the American people over nationwide television and radio.*

- Gramatik olarak doğru çok sayıda parse var; ama çoğu **anlamsal olarak mantıksız**.
- **Coordination ambiguity:** *nationwide television and radio*
    - *nationwide (television and radio)* — ikisi birlikte ulusal çapta
    - *(nationwide television) and radio* — sadece televizyon ulusal çapta
- **Attachment ambiguity:** *over nationwide television and radio* (PP) herhangi bir seviyedeki NP'lere veya VP'lere bağlanabilir:
    - **VP'ye bağlı:** konuşmanın nasıl iletileceğini anlatır (*deliver ... over nationwide television and radio*).
    - **NP'ye bağlı:** *address*'i (konuşmayı) niteler.

### CFG in code (NLTK)

#### CFG tanımlama ve tüm parse'ları bulma — Groucho Marx örneği

```python
>>> groucho_grammar = nltk.CFG.fromstring("""
... S -> NP VP
... PP -> P NP
... NP -> Det N | Det N PP | 'I'
... VP -> V NP | VP PP
... Det -> 'an' | 'my'
... N -> 'elephant' | 'pajamas'
... V -> 'shot'
... P -> 'in'
... """)
```

```python
>>> sent = ['I', 'shot', 'an', 'elephant', 'in', 'my', 'pajamas']
>>> parser = nltk.ChartParser(groucho_grammar)
>>> for tree in parser.parse(sent):
...     print(tree)
...
(S
  (NP I)
  (VP
    (VP (V shot) (NP (Det an) (N elephant)))
    (PP (P in) (NP (Det my) (N pajamas)))))
(S
  (NP I)
  (VP
    (V shot)
    (NP (Det an) (N elephant) (PP (P in) (NP (Det my) (N pajamas))))))
```

> Kaynak: [NLTK Book, Chapter 8 — Analyzing Sentence Structure, §1.2 Ubiquitous Ambiguity](https://www.nltk.org/book/ch08.html) — NLTK 3 (Bird, Klein & Loper)

- İki ağaç = iki anlam. `VP -> VP PP` kuralı tam olarak slayttaki **Chomsky-adjunction**.

#### Recursive descent parser (top-down)

```python
grammar1 = nltk.CFG.fromstring("""
  S -> NP VP
  VP -> V NP | V NP PP
  PP -> P NP
  V -> "saw" | "ate" | "walked"
  NP -> "John" | "Mary" | "Bob" | Det N | Det N PP
  Det -> "a" | "an" | "the" | "my"
  N -> "man" | "dog" | "cat" | "telescope" | "park"
  P -> "in" | "on" | "by" | "with"
  """)
```

```python
>>> sent = "Mary saw Bob".split()
>>> rd_parser = nltk.RecursiveDescentParser(grammar1)
>>> for tree in rd_parser.parse(sent):
...      print(tree)
(S (NP Mary) (VP (V saw) (NP Bob)))
```

> Kaynak: [NLTK Book, Chapter 8, §3.1 A Simple Grammar](https://www.nltk.org/book/ch08.html) — NLTK 3

#### Penn Treebank'e erişim

```python
>>> from nltk.corpus import treebank
>>> t = treebank.parsed_sents('wsj_0001.mrg')[0]
>>> print(t)
(S
  (NP-SBJ
    (NP (NNP Pierre) (NNP Vinken))
    (, ,)
    (ADJP (NP (CD 61) (NNS years)) (JJ old))
    (, ,))
  (VP
    (MD will)
    (VP
      (VB join)
      (NP (DT the) (NN board))
      (PP-CLR
        (IN as)
        (NP (DT a) (JJ nonexecutive) (NN director)))
      (NP-TMP (NNP Nov.) (CD 29))))
  (. .))
```

> Kaynak: [NLTK Book, Chapter 8, §6.1 Treebanks and Grammars](https://www.nltk.org/book/ch08.html) — NLTK 3

- Treebank'ten kural çıkarmak için her ağacın `t.productions()` listesi toplanabilir (NLTK `Tree.productions`). Bu örnekte VP'nin flat kuralı `VP -> VB NP PP-CLR NP-TMP` — CNF olmayan, 4 çocuklu bir kural; slayttaki "Penn Treebank'te ~4,500 VP kuralı" bundan kaynaklanır.

### Sık yapılan hatalar / sınav tuzakları

- **Terminal vs non-terminal:** POS tag'leri (Noun, Verb, Det) **non-terminal**'dir (preterminal); terminal sadece kelimelerin kendisi.
- CFG kuralının **LHS'inde tek bir non-terminal** olur; RHS sıralıdır.
- **Weakly vs strongly equivalent:** CNF dönüşümü **weak** equivalence korur (aynı dil, farklı ağaçlar).
- CNF'de RHS ya **tam iki non-terminal** ya **tek terminal**; $A \to B$ (unit), $A \to b\ C$ (karışık) ve $A \to \varepsilon$ yasak.
- **Grammatical ≠ meaningful** (*Colorless green ideas sleep furiously*).
- PP-attachment'ta **POS tag'leri aynıdır**; fark sadece ağaç yapısındadır — bu yüzden POS tagger bu belirsizliği çözemez.
- $L_G$ tanımında $w \in \Sigma^*$: string sadece **terminal**lerden oluşmalı.

### Endüstride

- Modern NLP'de el yazımı CFG'ler nadiren tam cümle analizi için kullanılır; yerini **treebank'ten öğrenilen** istatistiksel/neural parser'lar aldı (Berkeley Neural Parser `benepar`, Stanza constituency parser).
- Ama CFG'ler hâlâ: **programlama dili / DSL parser**'larında (ANTLR, Lark, `tree-sitter`), **LLM'lerde structured output / constrained decoding**'de (grammar-constrained generation: llama.cpp GBNF, Outlines, XGrammar — JSON/SQL çıktısını bir CFG'ye zorlamak) ve voice assistant'larda sınırlı domain gramerlerinde kullanılıyor.
- Endüstride daha yaygın sözdizimsel temsil **dependency parsing**'dir (spaCy `token.dep_`, Stanza, UDPipe; Universal Dependencies treebank'leri).

### Pratik

- **Soru:** *I prefer a morning flight* için türetme adımlarını ve parse tree'yi yaz.
    - **Cevap:** yukarıdaki derivation ve bracketed ağaç.
- **Soru:** *I saw a girl with a telescope* için iki parse tree yaz.
    - **Cevap:** VP-attachment ve NP-attachment ağaçları (yukarıda).
- **Soru:** $A \to B\ C\ D\ E$ kuralını CNF'ye çevir.
    - **Cevap:** $A \to B\ X_1$, $X_1 \to C\ X_2$, $X_2 \to D\ E$.
- **Soru:** İki CFG aynı string kümesini üretiyor ama *old men and women* için farklı ağaç veriyor. Nasıl eşdeğerdir?
    - **Cevap:** weakly equivalent.

**Sample midterm questions (Week 8 slaytlarından):**

- Sınav formatı: 100 dakika; 3 easy (3'er puan), 3 medium (5'er puan), 4 hard (8'er puan) soru. Easy + medium (1–6) zorunlu, hard'lardan **2'si** seçilir; toplam 40 puan; dersi geçmek için en az 12 puan (%30). Telefon, tablet, gelişmiş hesap makinesi, laptop yasak.
- **Easy örneği:** *Give three types of ambiguity in NLP. Describe each with a sentence.*
    - **Cevap (slayt):** word sense ambiguity (*bank*), quantifier ambiguity (*Every student read a book* — aynı kitap mı?), reference ambiguity (*John told Bill he won* — *he* kim?), ... (attachment ve coordination ambiguity de geçerli.)
- **Medium örneği:** Verilen unigram ve bigram sayımlarıyla bir cümlenin olasılığını (a) add-1 smoothing ile, (b) verilen $\lambda$'larla interpolation ile hesapla (Week 5'teki tabloya benzer).
- **Hard örneği:** Text classification sistemleri hakkında: (a) dengesiz (unbalanced) veriyle eğitmek performansı nasıl etkiler? (b) böyle sistemlerin insanlara zarar verebileceği bir örnek ver (gerçek ya da kurgu); (c) bu zararları nasıl tespit edebiliriz?

### Kaynaklar

- Jurafsky, D. & Martin, J. H. *Speech and Language Processing* (3rd ed. draft), Chapter 19 "Context-Free Grammars and Constituency Parsing" ve Appendix F "Context-Free Grammars". [web.stanford.edu/~jurafsky/slp3](https://web.stanford.edu/~jurafsky/slp3/)
- Chomsky, N. (1956). Three models for the description of language. *IRE Transactions on Information Theory*, 2(3), 113–124. [doi:10.1109/TIT.1956.1056813](https://doi.org/10.1109/TIT.1956.1056813)
- Chomsky, N. (1957). *Syntactic Structures*. Mouton. (*Colorless green ideas sleep furiously*)
- Backus, J. W. (1959). The syntax and semantics of the proposed international algebraic language of the Zurich ACM-GAMM Conference. *Proceedings of the International Conference on Information Processing*, UNESCO.
- Marcus, M. P., Santorini, B., & Marcinkiewicz, M. A. (1993). Building a Large Annotated Corpus of English: The Penn Treebank. *Computational Linguistics*, 19(2), 313–330. [ACL Anthology J93-2004](https://aclanthology.org/J93-2004/)
- Bird, S., Klein, E., & Loper, E. *Natural Language Processing with Python*, [Chapter 8: Analyzing Sentence Structure](https://www.nltk.org/book/ch08.html).
- Slayt kaynakları: Jurafsky & Martin figürleri ve Foundations of NLP (FNLP), University of Edinburgh.
