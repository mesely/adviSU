---
course: NetSci
course_title: "Network Science (CS 414)"
title: "Week 6 — BA ve BB Modelleri: Growth, Preferential Attachment ve Fitness"
language: tr
source: NetSci/06_week6_ba_bb_models.md
covers:
  - "**Barabási–Albert (BA) modeli**: iki bileşen (**growth** + **preferential attachment**), $\\Pi(k_i) = k_i/\\sum_j k_j$ ve modelin zaman içindeki büyümesi."
  - "**Degree dynamics**: $k_i(t) = m\\,(t/t_i)^{1/2}$, dinamik üs $\\beta = 1/2$, **first-mover advantage**."
  - "**Rate equation (MFT)** ile degree dağılımının türetilmesi: $P(k) = \\frac{2m(m+1)}{k(k+1)(k+2)} \\sim k^{-3}$."
  - "**Model A** (sadece büyüme) ve **Model B** (sadece tercihli bağlanma): ikisi de scale-free ağ üretemez."
  - "**Preferential attachment'ı ölçmek**: $\\kappa(k)$ fonksiyonu, lineer / sublineer PA."
  - "First-mover advantage'ın gerçek dünyadaki sınırları ve **fitness model (Bianconi–Barabási, BB)**: $\\Pi_i = \\eta_i k_i/\\sum_j \\eta_j k_j$; evolving network modelleri."
sections:
  - {line: 43, title: "1. BA model: Growth (büyüme)"}
  - {line: 51, title: "2. Section 2: Growth and preferential attachment"}
  - {line: 116, title: "3. All nodes follow the same growth law"}
  - {line: 139, title: "4. Section 5.3: Degree dynamics"}
  - {line: 159, title: "5. MFT — Degree distribution: rate equation"}
  - {line: 301, title: "6. Model A ve Model B: iki bileşen de şart mı?"}
  - {line: 340, title: "7. Section 7: Measuring preferential attachment"}
  - {line: 407, title: "8. First mover advantage in real systems"}
  - {line: 419, title: "9. Fitness model (Bianconi–Barabási model)"}
  - {line: 485, title: "10. Evolving network models"}
  - {line: 509, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 520, title: "Endüstride"}
  - {line: 527, title: "Kaynaklar"}
---

## Week 6 — BA ve BB Modelleri: Growth, Preferential Attachment ve Fitness

**Bu bölümde:**

- **Barabási–Albert (BA) modeli**: iki bileşen (**growth** + **preferential attachment**), $\Pi(k_i) = k_i/\sum_j k_j$ ve modelin zaman içindeki büyümesi.
- **Degree dynamics**: $k_i(t) = m\,(t/t_i)^{1/2}$, dinamik üs $\beta = 1/2$, **first-mover advantage**.
- **Rate equation (MFT)** ile degree dağılımının türetilmesi: $P(k) = \frac{2m(m+1)}{k(k+1)(k+2)} \sim k^{-3}$.
- **Model A** (sadece büyüme) ve **Model B** (sadece tercihli bağlanma): ikisi de scale-free ağ üretemez.
- **Preferential attachment'ı ölçmek**: $\kappa(k)$ fonksiyonu, lineer / sublineer PA.
- First-mover advantage'ın gerçek dünyadaki sınırları ve **fitness model (Bianconi–Barabási, BB)**: $\Pi_i = \eta_i k_i/\sum_j \eta_j k_j$; evolving network modelleri.

> Bu hafta Sabancı Üniversitesi'nden Onur Varol hocanın hazırladığı "BA and BB models" sunumuna geçiyoruz. Konular Barabási, *Network Science*, Chapter 5 ("The Barabási–Albert Model") ve Chapter 6 ("Evolving Networks") ile örtüşüyor ([Ch. 5](http://networksciencebook.com/chapter/5), [Ch. 6](http://networksciencebook.com/chapter/6)).

### 1. BA model: Growth (büyüme)

Hatırlarsan eski ER modelinin (Erdős–Rényi rastgele ağ modeli) gerçek dünyayı yansıtmayan en büyük problemi şuydu: node sayısı $N$'in sabit (**fixed**) olduğunu, yani sistemin statik bir model (**static model**) olduğunu varsayıyordu. Bunu nüfusu hiç değişmeyen, okula kimsenin kayıt olmadığı veya mezun olmadığı kapalı bir sınıf gibi düşünebilirsin.

Ancak gerçek hayatta ağlar statik değildir; yeni node'ların eklenmesi yoluyla (**addition of new nodes**) sürekli olarak genişlerler (**expand**). (Week 5'teki WWW host sayısı, atıf ağındaki makale sayısı ve aktör ağındaki film sayısı grafiklerini hatırla.)

Ağların büyümesinin yanı sıra çok kritik ikinci bir kural daha devreye girer: Sisteme yeni katılan node'lar, zaten hâlihazırda en çok bağlantısı olan popüler node'lara bağlanmayı tercih ederler (*prefer to connect to the more connected nodes*).

### 2. Section 2: Growth and preferential attachment

Random network modeli ile gerçek ağlar (**real networks**) arasında iki çok önemli karakteristik fark vardır:

| | Random network (ER) | Gerçek ağlar (BA) |
|---|---|---|
| **Growth** | Node sayısı sabit ve zamandan bağımsız (**time invariant**) | Sürekli artan bir büyüme sürecinin sonucu |
| **Preferential attachment** | Node'lar partnerlerini tamamen rastgele seçer (**randomly choose**) | Yeni gelenler en çok bağlantısı olan node'lara bağlanmayı tercih eder |

Bunu gerçek hayattaki bir sosyal ortama benzetebiliriz. Okula yeni bir öğrenci geldiğinde (büyüme), bahçede tek başına köşede oturan rastgele biriyle arkadaş olmaktansa okulun herkes tarafından tanınan en popüler grubuna (hub'lara) dahil olmak ister (tercihli bağlanma). Zengin daha da zenginleşir, popüler olan daha da popülerleşir.

#### 2.1 Origin of SF networks: growth and preferential attachment

Bu iki kuralın scale-free (SF, ölçeksiz) ağları nasıl sıfırdan yarattığını detaylandıralım (Barabási & Albert, 1999):

- **(1) Growth**: Ağlar sürekli olarak yeni node'ların eklenmesiyle genişler. Örneğin WWW için bu, internete sürekli yeni dökümanların (web sayfalarının) eklenmesi demektir. Matematiksel olarak bunu, her zaman adımında sisteme **$m$ tane yeni link'e sahip yeni bir node** eklemek olarak tanımlarız.
- **(2) Preferential attachment**: Yeni eklenen node'lar yüksek bağlantılı node'lara (**highly connected nodes**) bağlanmayı seçer. WWW örneğinde bu, yeni açılan bir blog sitesinin hiç bilinmeyen rastgele bir siteye değil, herkesin bildiği Google veya Wikipedia gibi iyi bilinen sitelere (**well-known sites**) link vermesi anlamına gelir.

Tercihli bağlanmanın olasılığı:

$$
\Pi(k_i) = \frac{k_i}{\sum_j k_j}
$$

- Sisteme yeni giren bir node'un, hâlihazırda ağda bulunan belirli bir $i$ node'una bağlanma ihtimali $\Pi(k_i)$, o $i$ node'unun mevcut bağlantı sayısıyla ($k_i$) **doğru orantılıdır** (*proportional to $k$*).
- Bölme çizgisinin altındaki $\sum_j k_j$ o an ağdaki tüm node'ların degree'lerinin toplamıdır. Bu bölme işlemini, o devasa ağdaki toplam pasta dilimlerinden senin popülerliğine düşen adil payı (olasılığı) bulmak için bir **normalizasyon** işlemi gibi düşünebilirsin ($\sum_i \Pi(k_i) = 1$).

![BA modeli: küçük bir başlangıç ağı büyüdükçe P(k) ~ k^(−3) power law'u ortaya çıkar (Barabási & Albert, Science 286, 509, 1999)](../../../NetSci/fig/w6_ba_model.png)

#### 2.2 BA modelinin zaman içindeki büyümesi

Başlangıçta $m_0$ node ve (slayttaki varsayımla) $m_0$ link'imiz olsun. Her $t$ zaman adımında (**timestep**) sisteme yeni bir node eklenir ve bu node $m \le m_0$ adet yeni link ile gelir. Dolayısıyla $t$ kadar zaman geçtiğinde:

$$
N = t + m_0, \qquad L = m_0 + m\,t
$$

Bunu şöyle düşünebilirsin: Küçük bir şirket kuruyorsun (başlangıç noktası $m_0$). Her geçen gün ($t$ zaman adımı) şirkete yeni bir stajyer (node) katılıyor ve bu stajyer gelirken yanında $m$ tane yeni fikir veya bağlantı (link) getiriyor. 100 günün sonunda şirketteki insan sayısı 100 + baştaki kurucular kadardır. Toplam bağlantı sayısı ise baştaki bağlantılar + 100 stajyerin getirdiği $100m$ yeni bağlantı kadardır. Büyük $t$'de $\langle k\rangle = 2L/N \to 2m$.

NetworkX'teki `barabasi_albert_graph`'ın çekirdeği, preferential attachment'ı çok zarif bir hileyle uygular: her node'u **degree'si kadar** tekrar eden bir listeden **uniform** seçmek, tam olarak $k_i/\sum_j k_j$ olasılığıyla seçmek demektir:

```python
    # List of existing nodes, with nodes repeated once for each adjacent edge
    repeated_nodes = [n for n, d in G.degree() for _ in range(d)]
    # Start adding the other n - m0 nodes.
    source = len(G)
    while source < n:
        # Now choose m unique nodes from the existing nodes
        # Pick uniformly from repeated_nodes (preferential attachment)
        targets = _random_subset(repeated_nodes, m, seed)
        # Add edges to m nodes from the source.
        G.add_edges_from(zip([source] * m, targets))
        # Add one node to the list for each new edge just created.
        repeated_nodes.extend(targets)
        # And the new node "source" has m edges to add to the list.
        repeated_nodes.extend([source] * m)

        source += 1
    return G
```

> Kaynak: [barabasi_albert_graph — NetworkX documentation](https://networkx.org/documentation/stable/reference/generated/networkx.generators.random_graphs.barabasi_albert_graph.html) — NetworkX, `networkx/generators/random_graphs.py` ([GitHub permalink, L720–L736](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/generators/random_graphs.py#L720-L736)). Varsayılan başlangıç ağı $m+1$ node'luk bir star graph'tır.

Kullanımı: `G = nx.barabasi_albert_graph(n=10_000, m=3, seed=42)`.

### 3. All nodes follow the same growth law

Şimdi BA modelindeki node'ların bağlantı sayılarının zamanla nasıl arttığını gösteren diferansiyel denklemlere giriyoruz (**continuum / mean-field** yaklaşımı: $k_i$'yi zamanla sürekli değişen bir sayı gibi düşünürüz). Çıkış noktası: bir node'un degree'sindeki artış hızı, onun mevcut degree'si ($k_i$) ile doğru orantılıdır. Her adımda $m$ yeni link geldiği için:

$$
\frac{dk_i}{dt} = m\,\Pi(k_i) = m\,\frac{k_i}{\sum_{j=1}^{N-1} k_j}
$$

Bunu sadeleştirmek için zaman içindeki toplam degree'yi kullanırız: her link toplam degree'ye 2 katkı yapar, yani $\sum_j k_j = 2mt$ (büyük $t$'de, başlangıç ağı ihmal edilerek; tam hâli $2mt - m$). Yerine koyunca:

$$
\frac{dk_i}{dt} = \frac{k_i}{2t}
$$

Bu denklemin iki tarafını ayırıp integralini aldığımızda ($\int dk_i/k_i = \tfrac{1}{2}\int dt/t$), başlangıç koşulu $k_i(t_i) = m$ ile $i$ node'unun $t$ zamanındaki degree'sini elde ederiz:

$$
k_i(t) = m\left(\frac{t}{t_i}\right)^{\beta}, \qquad \beta = \frac{1}{2}
$$

- $\beta$'ya **dynamical exponent** (dinamik üs) denir ve BA modelinde bu değer her zaman $1/2$'dir.
- $t_i$, o $i$ node'unun sisteme katıldığı zamandır (doğum tarihi gibi). Yani bir node sisteme ne kadar erken katılmışsa ($t_i$ ne kadar küçükse), elindeki bağlantı sayısı zamanla o kadar büyük olacaktır.

### 4. Section 5.3: Degree dynamics

Az önce bulduğumuz $\beta = 1/2$ değerinin anlamı:

- Her bir node'un degree'si aynı $\beta = 1/2$ dinamik üssü ile bir power law izleyerek artar. Dolayısıyla **tüm node'lar aynı dinamik yasayı takip eder**; aralarındaki tek fark doğum tarihleridir ($t_i$).
- Degree'lerdeki bu büyüme **sublinear**'dır ($\beta < 1$). Bu, BA modelinin büyüyen doğasının (**growing nature**) bir sonucudur: sisteme giren her yeni node'un, kendinden önceki node'lardan daha fazla bağlanabileceği hedef seçeneği vardır. Bu nedenle zamanla mevcut node'lar, giderek artan sayıdaki node havuzu içinde yeni link'ler için birbirleriyle rekabet etmek zorunda kalırlar.

Bunu bir sosyal medya platformuna benzetelim. İlk açıldığı yıl platforma üye olan biri (erken gelen node), etrafta takip edecek az kişi olduğu için kolayca popüler olabilir. Ama 10 yıl sonra sisteme giren biri, takip edilecek milyonlarca hesap (büyüyen havuz) arasında kaybolur ve takipçi (bağlantı) kazanmak için çok daha vahşi bir rekabetin içine düşer.

- Daha erken eklenen $i$ node'unun (**earlier node**) $k_i(t)$ degree'si daha yüksek olur. Bu yüzden hub'lar büyüktür, çünkü onlar sisteme ilk gelenlerdir. Pazarlama ve işletme dünyasında bu fenomene **first-mover advantage** (ilk hamle avantajı) denir!

Son olarak, bir $i$ node'unun yeni link kazanma hızını (**rate**) veren formül ($k_i(t)$'nin türevi):

$$
\frac{dk_i(t)}{dt} = \frac{m}{2}\,\frac{1}{\sqrt{t_i\,t}}
$$

- Her zaman diliminde eski (**older**) node'lar daha fazla link kazanır, çünkü $t_i$ değerleri (sisteme giriş zamanları) küçüktür.
- Ayrıca bir node'un link edinme hızı zaman ilerledikçe $t^{-1/2}$ ile orantılı olarak yavaşlar (*decreases with time*). Yani o node'a giden yeni link'ler giderek azalır (*fewer and fewer links*).

### 5. MFT — Degree distribution: rate equation

Şimdi degree dağılımını bir **rate equation** (oran / master denklemi) ile hesaplıyoruz (bu yaklaşım Dorogovtsev, Mendes & Samukhin 2000 ve Krapivsky, Redner & Leyvraz 2000'e dayanır; notta MFT, *mean-field theory*, başlığı altında geçiyor).

Kullandığımız kavramlar:

- **$N(k,t)$**: $t$ zamanında degree'si $k$ olan node'ların sayısı. Bu, toplam node sayısı ile $P(k,t)$ olasılığının çarpımıdır: $N(k,t) = N\,P(k,t)$.
- Her timestep'te bir node eklediğimiz için **$N = t$** varsayımını kullanıyoruz (toplam node sayısı = toplam timestep sayısı; $m_0$ ihmal edilir).
- Yeni gelen her node $m$ link ekler. Her link iki uçlu bir bağ olduğu için toplam degree'ye $2m$ katkıda bulunur; bu yüzden preferential attachment formülü şuna dönüşür:

$$
\Pi(k) = \frac{k}{2mt}
$$

#### 5.1 Yeni bir node geldiğinde degree-$k$ node'lara kaç link gider?

Sisteme yeni bir node ($m$ tane yeni link ile) katıldığında, bu link'lerin degree'si $k$ olan eski node'lara isabet etme sayısı:

$$
\underbrace{\frac{k}{2mt}}_{\text{PA olasılığı}} \cdot \underbrace{N\,P(k,t)}_{k\text{-node sayısı}} \cdot \underbrace{m}_{\text{yeni link sayısı}} = \frac{k}{2}\,P(k,t) \qquad (N = t)
$$

- $\frac{k}{2mt}$: preferential attachment olasılığı (tek bir $k$-node'a bağlanma ihtimali).
- $N\,P(k,t)$: $k$-node'ların toplam sayısı (**total number of $k$-nodes**).
- $m$: yeni node'un getirdiği link sayısı (*new node adds $m$ new links*).

#### 5.2 $t \to t+1$: kazanç ve kayıp

Peki $t$ zamanından $t+1$ zamanına geçerken degree'si $k$ olan node sayısı nasıl değişir? $k$-node sayısındaki **kazanç** (gain) ve **kayıp** (loss) miktarını hesaplamamız lazım:

- **Kazanç (gain)**: Degree'si $k-1$ olan bir node düşün. Yeni gelen eleman gider tam da ona bağlanırsa, o node'un degree'si bir artarak $k$'ya yükselir ve bizim $k$-node grubumuza terfi eder ($k-1 \to k$):

$$
\frac{k-1}{2}\,P(k-1, t)
$$

- **Kayıp (loss)**: Hâlihazırda grubumuzda olan degree'si $k$ bir node düşün. Yeni gelen eleman gider ona bağlanırsa, onun degree'si $k+1$'e çıkar ve grubumuzdan düşer ($k \to k+1$):

$$
\frac{k}{2}\,P(k, t)
$$

Bunları birleştiren, $k$-node sayısının zaman içindeki değişimini veren **rate equation** ($k > m$ için):

$$
(N+1)\,P(k, t+1) = N\,P(k,t) + \frac{k-1}{2}\,P(k-1,t) - \frac{k}{2}\,P(k,t)
$$

Sol taraf $t+1$ anındaki $k$-node sayısını, sağ tarafın başı $t$ anındaki sayıyı, ortadaki $+$'lı terim kazancı (*gain of $k$-nodes via $k-1 \to k$*), sondaki $-$'li terim ise kaybı (*loss of $k$-nodes via $k \to k+1$*) gösterir.

#### 5.3 $k = m$ için ayrı denklem

Az önceki denklem genel $k$'lar içindi. Ancak ağımızda $k < m$ olan hiçbir node yoktur. Neden? Çünkü kurallar gereği sisteme giren her yeni çocuk elinde en az $m$ tane çikolatayla (link ile) geliyor (*each node arrives with degree $m$*). Bu nedenle degree'si $m$ olan node'lar için ayrı bir denklem yazmamız gerekir (*separate equation for degree $m$ nodes*):

$$
(N+1)\,P(m, t+1) = N\,P(m,t) + 1 - \frac{m}{2}\,P(m,t)
$$

- **$+1$**: Sisteme yeni giren $m$-degree node'un kendisi (*add one $m$-degree node*).
- **$-\frac{m}{2}P(m,t)$**: Hâlihazırda $m$ degree'ye sahip eski bir node'un yeni bir link alıp $m+1$'e yükselmesi sonucu yaşanan kayıp (*loss of an $m$-node via $m \to m+1$*).
- Kazanç (gain) terimi yoktur, çünkü $m-1$ diye bir grup olmadığı için oradan $m$'ye yükselen kimse olamaz.

#### 5.4 Stationary state ve çözüm

Bu iki denklemi çözmek için kritik bir varsayım yapıyoruz: $t \to \infty$ giderken (yani $N = t \to \infty$ limitinde) ağın yapısında bir **stationary state** (durağan / kararlı durum) oluşur:

$$
P(k, \infty) = P(k)
$$

Bu şu anlama gelir: Başlangıçta şirket hızla büyürken roller sürekli değişir, ancak şirket on binlerce çalışana ulaştığında ($t \to \infty$) her 100 kişiden kaçının müdür olacağı oranı artık sabitlenir ve zamana göre değişmez.

Bu varsayımla $(N+1)P(k,t+1) - N P(k,t) \to P(k)$ olur; $t$ değişkenleri birbirini götürür ve elimizde sadece $P(k)$ cinsinden bağıntılar kalır:

- **$k = m$ (yeni girenler) için**:

$$
P(m) = 1 - \frac{m}{2}\,P(m) \quad\Longrightarrow\quad P(m) = \frac{2}{m+2}
$$

- **$k > m$ (genel node'lar) için**:

$$
P(k) = \frac{k-1}{2}\,P(k-1) - \frac{k}{2}\,P(k)
$$

Bu formülü düzenlediğimizde ($P(k)(1 + k/2) = \frac{k-1}{2}P(k-1)$), her $k$ degree'sinin olasılığını bir önceki $k-1$ degree'sinin olasılığına bağlayan o meşhur **recursive** formüle ulaşırız:

$$
P(k) = \frac{k-1}{k+2}\,P(k-1)
$$

#### 5.5 Zinciri çözmek

Elimizde recursive formül varken zinciri adım adım çözelim:

$$
\begin{aligned}
P(m) &= \frac{2}{m+2} \\
P(m+1) &= \frac{m}{m+3}\,P(m) = \frac{2m}{(m+2)(m+3)} \\
P(m+2) &= \frac{m+1}{m+4}\,P(m+1) = \frac{2m(m+1)}{(m+2)(m+3)(m+4)} \\
&\;\;\vdots
\end{aligned}
$$

Bu çarpımları yan yana koyduğumuzda pay ve paydadaki terimlerin birbiri ardına sadeleştiğini (**telescoping**) görürüz ve ortaya tek bir genel formül çıkar:

$$
P(k) = \frac{2m(m+1)}{k(k+1)(k+2)}
$$

(Kontrol: $k = m$ koyunca $\frac{2m(m+1)}{m(m+1)(m+2)} = \frac{2}{m+2}$ ✓.)

Bu formülün güzelliği şundadır: $k$ çok büyük olduğunda (**for large $k$**), paydadaki $(k+1)$ ve $(k+2)$ terimleri $k$'ya o kadar yakınsar ki onları da $k$ gibi kabul edebiliriz. Bu durumda formül basitleşir:

$$
P(k) \approx 2m^2\,k^{-3} \;\propto\; k^{-3}
$$

İşte onca hesabın ispatladığı nihai sonuç: **Barabási–Albert modeli gerçekten de $\gamma = 3$ üssüne sahip, scale-free bir dağılım üretir.** Ve bu üs $m$'den bağımsızdır (sadece katsayı $m$'ye bağlı). Tüm o matematiksel yolculuk, başından beri söylediğimiz basit kuralı ispatlamak içindi!

```python
import networkx as nx
import numpy as np

m, N = 3, 200_000
G = nx.barabasi_albert_graph(N, m, seed=7)
deg = np.array([d for _, d in G.degree()])

for k in [m, m + 1, m + 2, 10, 20, 40]:
    empirical = np.mean(deg == k)
    exact = 2 * m * (m + 1) / (k * (k + 1) * (k + 2))
    print(f"k={k:3d}  simülasyon={empirical:.5f}  formül={exact:.5f}")

# Degree dynamics: t_i civarında doğan 100 node'un ortalama degree'si ~ m * sqrt(N / t_i)
for t_i in [100, 1_000, 10_000]:
    avg = np.mean([G.degree(v) for v in range(t_i, t_i + 100)])
    print(t_i, round(avg, 1), round(m * np.sqrt(N / t_i), 1))
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. Tek bir node'un degree'si büyük dalgalanır (mean-field formül ortalamayı verir); bu yüzden aynı dönemde doğan node'ların ortalamasına bakıyoruz. NetworkX'in başlangıç ağı star graph olduğu için küçük sapmalar normaldir.

### 6. Model A ve Model B: iki bileşen de şart mı?

Şimdi BA modelinin neden her iki kurala da (büyüme ve tercihli bağlanma) mecbur olduğunu kanıtlamak için kuralları tek tek bozduğumuz alternatif modellere bakacağız.

#### 6.1 Model A: sadece büyüme var, tercihli bağlanma yok

Model A'da **growth** var, ağa sürekli yeni node'lar katılıyor. Ancak **preferential attachment** kuralını siliyoruz! Yani yeni gelen node'lar popüler node'lara değil, ağdaki herhangi bir node'a eşit olasılıkla (**uniform**) bağlanıyor:

$$
\Pi(k_i) = \frac{1}{m_0 + t - 1} \quad (\text{uniform})
$$

Bu durumda diferansiyel denklemi ($dk_i/dt = m/(m_0 + t - 1) \approx m/t$) çözdüğümüzde $k_i(t) = m\left(1 + \ln(t/t_i)\right)$ bulunur: degree zamanla sadece **logaritmik** büyür. $P(k)$ dağılımı da $k^{-3}$'lü power law'a değil, **üstel (exponential)** bir dağılıma dönüşür:

$$
P(k) = \frac{e}{m}\,\exp\!\left(-\frac{k}{m}\right) \;\propto\; e^{-k}
$$

Bunu şöyle düşünebilirsin: Eğer herkes şirket içinde rastgele terfi ettirilirse, çok uzun süre şirkette kalanlar biraz yükselebilir (büyümenin etkisi) ama kimse asla Bill Gates olamaz (devasa hub'lar oluşmaz). Grafik şelale gibi aşağı çakılır. Model A bize gösterir ki, **tercihli bağlanma olmadan scale-free ağ yaratamayız.**

#### 6.2 Model B: tercihli bağlanma var, büyüme yok

Model B'de ise tam tersini yapıyoruz. **Preferential attachment** var, herkes popüler olana bağlanmak istiyor. Ancak **growth** kuralını siliyoruz! Yani ağdaki node sayısı $N$ tamamen sabittir, tıpkı eski statik ER modeli gibi. Zaman geçtikçe sadece içerideki mevcut node'lar birbirleriyle yeni bağlantılar kurmaya devam eder (her adımda rastgele bir node seçilip tercihli olarak bir node'a bağlanır).

Bu durumda çok garip bir şey olur:

- $P(k)$ başlangıçta kısa bir süreliğine (**initially**) power law gibi görünse de,
- sistem kapalı bir kutu olduğu için kısa süre sonra herkes birbiriyle bağlanmaya başlar; dağılım önce **Gaussian** (çan eğrisi) bir yapıya kayar ($k_i(t) \approx \frac{2}{N}t$, herkes aynı hızla büyür),
- ve $t \to \infty$'da ağ **fully connected** (tam bağlı) bir ağa dönüşür.

Bunu da şöyle düşün: 100 kişilik bir köye kimse girip çıkmıyor ama herkes her gün biriyle tanışıyor. Birkaç ay sonra köydeki herkes herkesle tanışmış olur. Ortada özel bir popülarite, bir hub kalmaz; herkes aynı dereceye ($N-1$) ulaşır. Yani **büyüme (yeni kan / yeni node girişi) olmadan da scale-free ağı ayakta tutamayız.**

| Model | Growth | Pref. attachment | $k_i(t)$ | $P(k)$ |
|---|---|---|---|---|
| ER (random) | Yok | Yok | — | Poisson |
| Model A | Var | Yok (uniform) | $m(1 + \ln(t/t_i))$ | Üstel $\propto e^{-k/m}$ |
| Model B | Yok | Var | $\approx 2t/N$ | Önce power law, sonra Gaussian, sonunda complete graph |
| **BA** | **Var** | **Var** | $m(t/t_i)^{1/2}$ | **Power law $k^{-3}$** |

### 7. Section 7: Measuring preferential attachment

Peki gerçek dünyada bir ağın gerçekten preferential attachment ile mi, yoksa rastgele (**no preferential attachment**) mi büyüdüğünü nasıl anlarız?

$\Pi(k)$'yı doğrudan ölçmek için, iki yakın zamanda ($t$ ve $t + \Delta t$) alınmış iki snapshot'ı karşılaştırırız: degree'si $k$ olan node'ların bu aralıkta kazandığı link sayısı ($\Delta k_i$) ölçülür. $\Delta t$ küçükse:

$$
\frac{dk_i}{dt} \propto \Pi(k_i) \sim \frac{\Delta k_i}{\Delta t}
$$

Ancak bu ölçüm çok gürültülüdür (özellikle büyük $k$'larda az sayıda node olduğu için). Gürültüyü (**noise**) azaltmak için $\Pi(k)$'nın kümülatifini (toplamını) alırız; buna **$\kappa(k)$** fonksiyonu deriz (Jeong, Néda & Barabási, 2003):

$$
\kappa(k) = \sum_{K < k} \Pi(K)
$$

(Bu, Week 5'teki "gürültülü pdf yerine kümülatif dağılım kullan" fikrinin aynısı.) Grafiğe baktığımızda:

- Ağda tercihli bağlanma yoksa (**no pref. attach**, $\Pi(k)$ = sabit), $\kappa(k) \sim k$: dümdüz, doğrusal gider. Yani kimse kimseyi popülerliğine göre kayırmaz.
- Ağda doğrusal tercihli bağlanma varsa (**linear pref. attach**, $\Pi(k) \sim k$), $\kappa(k) \sim k^2$: log-log grafikte eğimi 2 olan, daha dik bir çizgi; lineer eksende ise yukarı doğru kavislenen (karesel olarak hızlanan) bir eğri. Zengin daha da zenginleşiyor.
- Doğayı analiz ederken bu ölçümü yaparız ve eğer eğri bu $k^2$ çizgisine paralel gidiyorsa deriz ki "Evet, bu ağda kesinlikle güçlüler kayırılıyor!"

#### 7.1 Gerçek dünya verileri

![κ(k) ölçümleri: citation network, Internet, neuroscience collaboration ve actor collaboration; kesikli çizgi lineer PA (κ ~ k²), düz çizgi PA yok (κ ~ k)](../../../NetSci/fig/w6_measuring_pa.png)

Hatırlatma: tercihli bağlanma yoksa $\kappa(k) \sim k$, doğrusal tercihli bağlanma varsa $\kappa(k) \sim k^2$. Genel tercihli bağlanma olasılığını şöyle genelleştirebiliriz:

$$
\Pi(k) \sim A + k^{\alpha}
$$

- $A$: hiç linki olmayan ($k=0$) node'ların da bağlantı alabilmesini sağlayan sabit (**initial attractiveness**).
- $\alpha = 1$: lineer PA (BA). $\alpha < 1$: **sublinear** PA (hub'lar daha zayıf kayırılır; degree dağılımı stretched exponential'a döner, power law bozulur). $\alpha > 1$: **superlinear** PA (tek bir süper hub neredeyse tüm link'leri toplar, "winner-takes-all").

Grafiklere baktığımızda:

- **Citation network** (atıf ağı) ve **Internet**'te noktalar $k^2$ referans çizgisine paralel; $\alpha \approx 1$, yani lineer preferential attachment var: en çok atıf alan makale yeni atıfları da topluyor.
- **Neuroscience collaboration** ve **actor collaboration** ağlarında ise eğim biraz daha düşük; en iyi fit $\alpha \approx 0.9 \pm 0.1$, yani **sublinear** preferential attachment. Aktörler her zaman en popüler olanla film çekmiyor, bazen kendi hâllerinde farklı projeler de yapıyorlar.

```python
import networkx as nx
import numpy as np

def measure_pi(G_old, G_new):
    """İki snapshot'tan Pi(k) ~ (degree-k node başına kazanılan link) tahmini."""
    gained, count = {}, {}
    for v, k in G_old.degree():
        gained[k] = gained.get(k, 0) + G_new.degree(v) - k
        count[k] = count.get(k, 0) + 1
    ks = np.array(sorted(count))
    pi = np.array([gained[k] / count[k] for k in ks])
    return ks, pi

G_new = nx.barabasi_albert_graph(100_000, 2, seed=3)
G_old = G_new.subgraph(range(90_000))          # BA'da node id = doğum sırası
ks, pi = measure_pi(G_old, G_new)
kappa = np.cumsum(pi)                          # gürültüyü azaltan kümülatif

m1 = (ks >= 2) & (ks <= 50) & (pi > 0)
m2 = (ks >= 5) & (ks <= 100)
print("Pi(k) eğimi   :", round(np.polyfit(np.log(ks[m1]), np.log(pi[m1]), 1)[0], 2))     # ~1
print("kappa(k) eğimi:", round(np.polyfit(np.log(ks[m2]), np.log(kappa[m2]), 1)[0], 2))  # ~2
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 8. First mover advantage in real systems

Eğer BA modeline göre "ilk gelen en büyük olur" (**first-mover advantage**) kuralı kesinse, o zaman tarihte çıkan ilk ürünün her zaman en çok kullanıcıya sahip olması gerekir. Ama gerçek dünyada durum bazen farklıdır.

Slayttaki harika örneğe bakalım: **Facebook's Snapchat clones** (Facebook'un Snapchat klonları).

- **Snapchat** (sarı çizgi) "story" (hikâye) özelliğini bulan ve ilk hamleyi yapan firmadır; grafikte ilk başta onlar var.
- Ancak daha sonra **Instagram Stories** (mor çizgi), **WhatsApp Status** (yeşil çizgi) ve **Facebook Stories** (mavi çizgi) oyuna sonradan girdi (**late comers**).
- Normalde BA modeline göre Snapchat'in arayı çoktan açıp devasa bir hub olması gerekirdi. Ama grafiklere bakarsan Instagram ve WhatsApp sonradan gelmelerine rağmen Snapchat'i geçip (günlük 500 milyon kullanıcı mertebesine ulaşıp) onu geride bırakmışlar.

Demek ki BA modelinde bir eksik var: Sadece "erken gelmek" (zaman faktörü) her şeyi açıklamaya yetmiyor. Ortada "kalite" veya "güç" dediğimiz, sonradan gelse bile sistemi ele geçirebilen başka bir etken olmalı. (Not: Instagram/WhatsApp'ın arkasında zaten devasa bir kullanıcı tabanı olduğu da bir etken; yani gerçek dünyada fitness'ın yanında başka mekanizmalar da var.)

### 9. Fitness model (Bianconi–Barabási model)

İşte tam bu noktada, o ilk hamle avantajı kuralını yıkan **fitness** (uygunluk / rekabet gücü) kavramı devreye giriyor. Bunu anlatan modelin adı **Bianconi–Barabási (BB) modeli**dir (Bianconi & Barabási, 2001).

![BA modeli (a, b): erken gelen hep önde, çizgiler kesişmez. BB modeli (c, d): fitness'ı yüksek (η = 0.991) geç gelen node diğerlerini geçer](../../../NetSci/fig/w6_ba_vs_bb.png)

Grafikleri kıyaslayalım:

- **Üstteki BA modelinde** (Barabási–Albert): Kim erken geldiyse (çizgisi daha önce başlıyorsa) her zaman diğerlerinin üstünde kalır. Log-log grafikte çizgiler paraleldir (hepsinin eğimi $\beta = 1/2$), **asla kesişmez** (*never intersect*). Erken kalkan yol alır.
- **Alttaki BB modelinde** (Bianconi–Barabási): Çizgiler birbirini keser! Mor çizgi (fitness $\eta = 0.991$) oyuna en son girmesine rağmen inanılmaz bir hızla fırlayıp diğerlerini sollamıştır. Yeşil ($\eta = 0.185$) ve turuncu ($\eta = 0.223$) çizgiler ise erken başlamalarına rağmen morun altında kalmışlardır. Log-log grafikte eğimler farklıdır: her node'un kendi dinamik üssü vardır.

Bu tam olarak Google'ın, Yahoo (1994) veya AltaVista'dan (1995) sonra (1998) kurulup hepsini geride bırakmasının matematiğidir! Sadece yaşlı olmak yetmez; "fit" (güçlü) olan kazanır.

#### 9.1 Fitness model: growth ve preferential attachment

- **Growth**: Her zaman adımında sisteme $m$ link'i olan yeni bir $j$ node'u eklenir. Ancak eski modelden farklı olarak bu yeni node gelirken yanında rastgele seçilmiş bir **fitness** değeri $\eta_j$ getirir. Bu değer bir $\rho(\eta)$ dağılımından seçilir. Bir kez atandığında bir node'un fitness değeri **asla değişmez** (*does not change*). Bunu bir yetenek puanı gibi düşün; şirkete giren her elemanın sabit bir yeteneği veya ikna gücü (fitness) vardır ve bu ömür boyu aynı kalır.
- **Preferential attachment**: İşte formülün değiştiği yer burasıdır. Yeni bir node'un eski bir $i$ node'una bağlanma olasılığı artık **sadece** o node'un bağlantı sayısına ($k_i$) bağlı değildir; aynı zamanda o node'un fitness'ına ($\eta_i$) da bağlıdır. İkisinin **çarpımına** orantılıdır:

$$
\Pi_i = \frac{\eta_i\, k_i}{\sum_j \eta_j\, k_j}
$$

Bu formül şunu söyler: Çok fazla tanıdığın ($k_i$) olabilir, ama eğer yeteneksiz veya kalitesiz (düşük $\eta$) bir node'san yeni gelenler sana pek bağlanmaz. Hem çok bağlantın olmalı hem de çok kaliteli (yüksek $\eta$) olmalısın ki sistemi domine edebilesin!

#### 9.2 BB modelinde degree dynamics

BA'daki analizi tekrarlarsak her node'un degree'si yine bir power law ile büyür, ama artık **fitness'a bağlı bir dinamik üsle**:

$$
k_i(t) = m\left(\frac{t}{t_i}\right)^{\beta(\eta_i)}, \qquad \beta(\eta) = \frac{\eta}{C}
$$

- $C$, $\rho(\eta)$'dan hesaplanan bir sabittir. Herkesin fitness'ı eşitse ($\rho(\eta) = \delta(\eta - 1)$) $C = 2$, $\beta = 1/2$ olur ve model BA'ya indirgenir.
- Fitness'lar $[0,1]$'de uniform dağılırsa $C^* \approx 1.255$ çıkar ve degree dağılımı yaklaşık $\gamma \approx 2.255$ üslü bir power law olur (logaritmik bir düzeltmeyle).
- Yüksek $\eta$'lı node'un $\beta$'sı büyük olduğu için, ne kadar geç gelirse gelsin, yeterince zaman sonra düşük $\eta$'lı eski node'ları geçer: işte çizgilerin kesişmesi.
- (İleri konu: bazı fitness dağılımlarında tek bir node link'lerin sabit bir oranını ele geçirir; bu "winner-takes-all" faza Bianconi & Barabási **Bose–Einstein condensation** analojisi der.)

```python
import random
import networkx as nx

def bianconi_barabasi(n, m, fitness, seed=0):
    """BB fitness modeli: P(i) ~ eta_i * k_i."""
    rng = random.Random(seed)
    G = nx.complete_graph(m + 1)
    eta = {v: fitness(rng) for v in G}
    for new in range(m + 1, n):
        nodes = list(G.nodes())
        weights = [eta[v] * G.degree(v) for v in nodes]
        targets = set()
        while len(targets) < m:
            targets.add(rng.choices(nodes, weights=weights)[0])
        eta[new] = fitness(rng)
        G.add_edges_from((new, t) for t in targets)
    return G, eta

G, eta = bianconi_barabasi(5000, 2, fitness=lambda r: r.random(), seed=1)
top = sorted(G.degree(), key=lambda x: -x[1])[:5]
for v, k in top:
    print(f"node {v:4d} (doğum sırası)  k={k:4d}  eta={eta[v]:.2f}")
# En büyük hub'ların hepsi yüksek fitness'lı (eta ~0.8-1.0); aynı dönemde doğmuş ama
# düşük eta'lı node'lar geride kalır. (Örn. seed=1'de 23. sırada doğan, eta=0.98 node ilk 3'te.)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı ($O(n^2)$, öğretim amaçlı; NetworkX'te hazır BB generator'ı yok).

### 10. Evolving network models

BA modelinin sınırlarını ve neden geliştirilmeye muhtaç olduğunu özetleyelim. BA modeli sadece **minimal** (en sade) bir modeldir. En basit varsayımları yapar:

- **Linear growth** (doğrusal büyüme): her adımda bir node, $m$ link; $\langle k\rangle = 2m$ sabit.
- **Linear preferential attachment** (doğrusal tercihli bağlanma): $\Pi(k_i) \propto k_i$.

Ancak BA modeli gerçek ağlardaki bazı şeyleri yakalayamaz (**does not capture**):

- Degree dağılımının şeklindeki varyasyonlar (ör. küçük-$k$ doygunluğu, yüksek-$k$ kesimi).
- Degree üssündeki (**degree exponent**) varyasyonlar: BA hep $\gamma = 3$ verir, gerçek ağlarda $2 < \gamma < 3$ yaygın.
- Boyuttan bağımsız (**size-independent**) clustering coefficient: BA'da $C \sim (\ln N)^2/N$, büyüdükçe sıfıra gider; gerçek ağlarda sabit kalır.

**Hipotez** (*hypothesis*): BA modeli, gerçek ağların çoğu özelliğini tanımlamak için uyarlanabilir. Bunun için gerçek ağlarda olduğunu bildiğimiz şu mekanizmaları eklememiz gerekir:

- Yeni node olmadan link ekleme (**addition of links without new nodes**; internal links),
- Link'leri yeniden kurma (**link rewiring**),
- Link kaldırma (**link removal**),
- Node kaldırma (**node removal**),
- Kısıtlamalar veya optimizasyonlar (**constraints / optimization**; ör. kapasite sınırı, yaşlanma / aging),
- Fitness (BB modeli), non-linear PA ($\alpha \neq 1$), initial attractiveness ($A$).

NetworkX'te bunların bir kısmı hazır gelir: `extended_barabasi_albert_graph(n, m, p, q)` (yeni link ekleme olasılığı $p$, rewiring olasılığı $q$; Albert & Barabási, 2000) ve `powerlaw_cluster_graph(n, m, p)` (BA + üçgen kapatma ile yüksek clustering; Holme & Kim, 2002).

### Sık yapılan hatalar / sınav tuzakları

- **İki bileşen de gerekli**: Sadece growth → üstel dağılım (Model A); sadece PA → önce Gaussian, sonunda complete graph (Model B).
- **$\sum_j k_j = 2mt$**: Her link iki degree katar; $mt$ değil.
- **$\beta = 1/2$** ve $k_i(t) = m\sqrt{t/t_i}$: degree büyümesi sublinear; link kazanma hızı $\frac{m}{2\sqrt{t_i t}}$, zamanla $t^{-1/2}$ gibi azalır.
- **BA'da $\gamma = 3$** ve $m$'den bağımsız. Tam formül $P(k) = \frac{2m(m+1)}{k(k+1)(k+2)}$, $P(m) = \frac{2}{m+2}$.
- **Rate equation'da $k=m$ ayrı denklem**: $+1$ yeni node; gain terimi yok.
- **$\kappa(k)$**: PA yok → $\kappa \sim k$; lineer PA → $\kappa \sim k^2$ (üstel değil, karesel).
- **BA'da çizgiler kesişmez, BB'de kesişir**; BB'de $\beta(\eta) = \eta/C$ node'a özgü.
- **BA'nın eksikleri**: sabit $\gamma = 3$, kaybolan clustering, $r \approx 0$ (degree correlation yok).

### Endüstride

- **Sentetik graph üretimi**: Graph veritabanı / graph analytics benchmark'larında (LDBC, Graph500) ve GNN testlerinde gerçekçi, heavy-tailed degree'li sentetik veri için BA ve türevleri (ayrıca R-MAT / Kronecker graph'lar) kullanılır. `nx.barabasi_albert_graph` küçük ölçekte prototip için idealdir.
- **"Rich get richer" ve öneri sistemleri**: Popülerlik bazlı öneriler preferential attachment'ı yapay olarak güçlendirir (popularity bias, feedback loop); yeni / niş içeriğe şans tanımak için exploration ve fitness benzeri kalite sinyalleri eklenir.
- **Ürün stratejisi**: First-mover advantage'ın kırılması (Google, Instagram Stories) BB modelinin iş dünyasındaki karşılığıdır; ağ etkisi tek başına yetmez, kalite (fitness) zamanla kazanır.
- **Kapasite planlaması**: Büyüyen bir platformda en eski / en popüler entity'ler (hub kullanıcılar, popüler tablolar, sıcak partition'lar) en hızlı büyür; shard ve partition tasarımı bu dengesizliği öngörmelidir.

### Kaynaklar

- Barabási, A.-L. (2016). *Network Science*, Chapter 5: The Barabási–Albert Model; Chapter 6: Evolving Networks. Cambridge University Press. Açık erişim: <http://networksciencebook.com/chapter/5>, <http://networksciencebook.com/chapter/6>
- Barabási, A.-L., & Albert, R. (1999). Emergence of scaling in random networks. *Science*, 286(5439), 509–512. <https://doi.org/10.1126/science.286.5439.509>; arXiv: <https://arxiv.org/abs/cond-mat/9910332>
- Dorogovtsev, S. N., Mendes, J. F. F., & Samukhin, A. N. (2000). Structure of growing networks with preferential linking. *Physical Review Letters*, 85, 4633. arXiv: <https://arxiv.org/abs/cond-mat/0004434>
- Krapivsky, P. L., Redner, S., & Leyvraz, F. (2000). Connectivity of growing random networks. *Physical Review Letters*, 85, 4629. arXiv: <https://arxiv.org/abs/cond-mat/0005139>
- Jeong, H., Néda, Z., & Barabási, A.-L. (2003). Measuring preferential attachment in evolving networks. *Europhysics Letters*, 61(4), 567–572. arXiv: <https://arxiv.org/abs/cond-mat/0104131>
- Bianconi, G., & Barabási, A.-L. (2001). Competition and multiscaling in evolving networks. *Europhysics Letters*, 54(4), 436–442. arXiv: <https://arxiv.org/abs/cond-mat/0011029>
- Bianconi, G., & Barabási, A.-L. (2001). Bose–Einstein condensation in complex networks. *Physical Review Letters*, 86, 5632. arXiv: <https://arxiv.org/abs/cond-mat/0011224>
- Albert, R., & Barabási, A.-L. (2000). Topology of evolving networks: Local events and universality. *Physical Review Letters*, 85, 5234. arXiv: <https://arxiv.org/abs/cond-mat/0005085>
- Holme, P., & Kim, B. J. (2002). Growing scale-free networks with tunable clustering. *Physical Review E*, 65, 026107. arXiv: <https://arxiv.org/abs/cond-mat/0110452>
- NetworkX documentation — `barabasi_albert_graph`: <https://networkx.org/documentation/stable/reference/generated/networkx.generators.random_graphs.barabasi_albert_graph.html>
