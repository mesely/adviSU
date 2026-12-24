---
course: NetSci
course_title: "Network Science (CS 414)"
title: "Week 5 — Degree Correlations, Power Laws ve Scale-Free Networks"
language: tr
source: NetSci/05_week5_power_laws_scale_free.md
covers:
  - "Protein ağındaki \"kafa karıştırıcı örüntü\": hub'lar neden birbirine değil de küçük node'lara bağlanıyor? **Degree correlations**: assortative, neutral, disassortative."
  - "Degree korelasyonunu ölçmenin üç yolu: $e_{jk}$ matrisi, **$k_{nn}(k)$** fonksiyonu ve **assortativity katsayısı $r$**; korelasyonu yapay üretmek için **rewiring** algoritması."
  - "WWW'nin degree dağılımı ve **power law** $p(x) = Cx^{-\\alpha}$: log-log grafikte düz çizgi, Poisson ile fark, **hub**'lar."
  - "En büyük hub $k_{\\max}$, **momentlerin ıraksaması** ($\\gamma < 3 \\Rightarrow \\langle k^2\\rangle \\to \\infty$) ve \"scale-free\" adının anlamı."
  - "Power law'u doğru ölçmek: linear binning'in tuzağı, **log binning**, **cumulative distribution**, $x_{\\min}$ seçimi, **maximum likelihood**; exponential cutoff, \"Scale-free networks are rare\" tartışması, **Zipf** ve **Pareto** yasaları."
sections:
  - {line: 40, title: "1. Topology of the protein network"}
  - {line: 59, title: "2. Degree correlations in networks"}
  - {line: 304, title: "3. World Wide Web ve power law"}
  - {line: 380, title: "4. The size of the biggest hub ($k_{\\max}$)"}
  - {line: 406, title: "5. Divergences in scale-free distributions"}
  - {line: 441, title: "6. Scale-free: \"ölçek yok\" ne demek?"}
  - {line: 476, title: "7. Power law nasıl çizilir ve üs nasıl ölçülür?"}
  - {line: 650, title: "8. Power law'dan sapmalar"}
  - {line: 714, title: "9. Köprü: BA model'e giriş (growth ve preferential attachment)"}
  - {line: 725, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 739, title: "Endüstride"}
  - {line: 748, title: "Kaynaklar"}
---

## Week 5 — Degree Correlations, Power Laws ve Scale-Free Networks

**Bu bölümde:**

- Protein ağındaki "kafa karıştırıcı örüntü": hub'lar neden birbirine değil de küçük node'lara bağlanıyor? **Degree correlations**: assortative, neutral, disassortative.
- Degree korelasyonunu ölçmenin üç yolu: $e_{jk}$ matrisi, **$k_{nn}(k)$** fonksiyonu ve **assortativity katsayısı $r$**; korelasyonu yapay üretmek için **rewiring** algoritması.
- WWW'nin degree dağılımı ve **power law** $p(x) = Cx^{-\alpha}$: log-log grafikte düz çizgi, Poisson ile fark, **hub**'lar.
- En büyük hub $k_{\max}$, **momentlerin ıraksaması** ($\gamma < 3 \Rightarrow \langle k^2\rangle \to \infty$) ve "scale-free" adının anlamı.
- Power law'u doğru ölçmek: linear binning'in tuzağı, **log binning**, **cumulative distribution**, $x_{\min}$ seçimi, **maximum likelihood**; exponential cutoff, "Scale-free networks are rare" tartışması, **Zipf** ve **Pareto** yasaları.

> Bu haftanın konuları Barabási, *Network Science*, Chapter 4 ("The Scale-Free Property") ve Chapter 7 ("Degree Correlations") ile; ölçüm kısmı Newman (2005) ve Clauset, Shalizi & Newman (2009) ile örtüşüyor ([Ch. 4](http://networksciencebook.com/chapter/4), [Ch. 7](http://networksciencebook.com/chapter/7)).

### 1. Topology of the protein network

- **Nodes**: Proteinlerdir.
- **Links**: Bu proteinler arasındaki fiziksel etkileşimleri (bağlanmaları) temsil eder.
- **Puzzling pattern** (kafa karıştırıcı örüntü): Hub'lar genellikle küçük degree'ye sahip node'lara bağlanma eğilimindedir. Peki bu neden kafa karıştırıcıdır?

Açıklaması şu: Rastgele bir ağda (random network), $k$ degree'sine sahip bir node'un $k'$ degree'sine sahip başka bir node'a bağlanma olasılığı:

$$
p_{kk'} = \frac{k\,k'}{2L}
$$

Bu formül aslında şunu söyler: İki node'un ağdaki bağlantı sayısı ne kadar çoksa, tesadüfen birbirlerine çarpıp bağlanma ihtimalleri de o kadar yüksektir.

- Slayttaki ağda ($N = 1{,}458$, $L = 1{,}746$) $k \approx 50$ ve $k' = 13$ olan iki popüler node'un bağlanma ihtimali $\frac{50 \cdot 13}{2 \cdot 1746} \approx 0.19$ çıkar. Ancak $k=2$ ve $k'=1$ gibi çok asosyal iki node'un denk gelme ihtimali $\frac{2}{3492} \approx 0.0006$'dır; yani hub çiftinin bağlanması yüzlerce kat daha olası.
- (Barabási'nin kitabındaki aynı örnek, maya protein ağının daha büyük bir hâliyle: $N=1{,}870$, $L=2{,}277$, $k=56$, $k'=13$ için $p = 0.16$, $p_{1,2} = 0.0004$; yani 400 kat fark.)

Ancak gerçek protein ağlarına baktığımızda, ihtimali çok yüksek olmasına rağmen devasa hub'lar arasında hiç link görmüyoruz; tam tersine, ihtimali çok düşük olmasına rağmen degree'si 1 ve 2 olan küçük node'lar arasında veya bu küçük node'lar ile hub'lar arasında bir sürü link görüyoruz! Bunu koca bir şirketteki CEO'ların (hub'ların) sadece kendi aralarında toplantı yapmak yerine sürekli stajyerlerle (küçük node'lar) çalışması gibi düşünebilirsin. Matematiksel beklentiye tamamen zıt ama doğanın seçimi bu yönde.

### 2. Degree correlations in networks

![Assortative (hub'lar birbirine bağlı), neutral ve disassortative (hub'lar birbirinden kaçıyor) ağlar; kırmızı = hub'lar](../../../NetSci/fig/w5_degree_correlations.png)

Network'lerde üç ana degree correlation durumu vardır:

| Tür | Ne olur? | Benzetme |
|---|---|---|
| **Assortative** | Hub'lar birbirlerine bağlanma eğilimi gösterir | Lisedeki en popüler çocukların sadece diğer popüler çocuklarla takılması (VIP kulübü) |
| **Neutral** | Node'lar beklenen rastgele olasılıklarla birbirine bağlanır | Kimsenin kimseye özel bir ilgisi olmayan tesadüfi bir kalabalık |
| **Disassortative** | Hub'lar birbirlerine bağlanmaktan kaçınır | Hastanedeki doktor–hasta ağı: doktorlar (hub'lar) diğer doktorları değil, çok sayıda hastayı (küçük node'lar) tedavi eder |

Degree korelasyonlarını sayısallaştırmak (**quantifying**) için üç yaklaşım kullanırız:

1. Tam istatistiksel açıklama (**full statistical description**): $e_{jk}$ matrisi
2. Degree korelasyon fonksiyonu (**degree correlation function**): $k_{nn}(k)$
3. Korelasyon katsayısı (**correlation coefficient**): $r$

#### 2.1 Full statistical description: $e_{jk}$

- **$e_{jk}$**: Rastgele seçilen bir edge'in iki ucunda degree'si $j$ ve degree'si $k$ olan iki node bulma olasılığı. Tüm $e_{jk}$ ihtimallerinin toplamı 1'e eşittir: $\sum_{j,k} e_{jk} = 1$, ve $\sum_j e_{jk} = q_k$.
- **$q_k$**: Bir link'in tek bir ucunda degree'si $k$ olan bir node bulma olasılığı:

$$
q_k = \frac{k\,p_k}{\langle k\rangle}
$$

Bir link'in ucunda bir node bulma olasılığı, daha fazla bağlantıya sahip olan (more connected) node'lara doğru eğilimlidir (**biased**): çok linki olan bir node'a rastgele bir link üzerinden "denk gelme" şansın da fazladır. Yani $q_k = C k p_k$ şeklinde ifade edilir ve buradaki $C$ bir normalizasyon sabitidir; normalizasyon sonrası $C = 1/\langle k\rangle$ olarak bulunur.

Eğer network'te hiçbir degree korelasyonu yoksa (**no degree correlations**), yani kimse bağlanacağı kişiyi popülerliğine göre seçmiyorsa, formül şu hâle gelir:

$$
e_{jk} = q_j\, q_k
$$

Bu formülden olan her türlü sapma (**deviations**), o ağda degree korelasyonlarının olduğuna dair kesin bir işarettir (**signature**). Bunu zar atmak gibi düşün. Hileli olmayan iki zarın ikisinin de 6 gelme ihtimali bağımsız ihtimallerin çarpımıdır ($\tfrac16 \cdot \tfrac16$). Eğer zarları attığında beklediğinden çok daha fazla çift 6 geliyorsa, o zarlarda (yani o eşleşmelerde) bir hile/eğilim (korelasyon) var demektir.

**Example: $e_{jk}$ for a scale-free network**

![Scale-free ağlarda e_jk ısı haritaları: neutral, assortative (köşegende yoğunluk) ve disassortative (L şekli)](../../../NetSci/fig/w5_ejk_matrices.png)

Burada $e_{jk}$ değerlerinin scale-free bir ağda nasıl göründüğünü matris (ısı haritası) üzerinde inceliyoruz:

- **Assortative** matrisi: Güç (açık renkli parlak kısımlar) matrisin köşegeninde (**diagonal**) toplanmıştır. Bu, benzer bağlantı sayısına sahip node'ların (örneğin degree'si 10 olanın yine 10 olanla) birbirleriyle eşleştiğini gösterir.
- **Disassortative** matrisi: Parlak kısımlar L şeklini alarak kenarlara kaymıştır. Bu da hub'ların küçük node'lara (örneğin degree'si 40 olanın 5 olana) bağlandığını gösterir.
- **Neutral** matrisi: Belirgin bir köşegen veya L şekli yoktur; dağılım daha homojen ve rastgeledir.
- Görsellerdeki her bir matris, $N = 10^4$, $\gamma = 2.5$ ve $\langle k\rangle = 3$ değerleriyle (static model ile) üretilmiş 100 bağımsız scale-free ağın ortalaması alınarak oluşturulmuştur.

**Problem with the full statistical description**: Peki bu tam istatistiksel açıklamayı ($e_{jk}$ matrislerini) kullanmanın problemi nedir?

1. Bir matrisi sadece gözle inceleyerek (**visual inspection**) içinden bilgi çıkarmak çok zordur. Matris büyüdükçe siyah bir ekranda parlayan ufak piksellerden ibaret hâle gelir, sana net bir sayısal sonuç vermez; farklı ağları kıyaslamak da zorlaşır.
2. Bu yöntem çok fazla sayıda bağımsız eleman (**independent elements**) gerektirir. Undirected bir network'te $e_{jk}$, $k_{\max} \times k_{\max}$ boyutunda simetrik bir matristir; kısıtlamalar ($\sum_{j,k} e_{jk} = 1$ ve $\sum_j e_{jk} = q_k$) düşüldükten sonra bile yaklaşık

$$
\frac{k_{\max}(k_{\max}-1)}{2} \approx \frac{k_{\max}^2}{2}
$$

bağımsız eleman kalır. $k_{\max} = 1000$ olan bir ağda bu yarım milyon sayı demek.

Sonuç olarak, $e_{jk}$ matrisi içinde barındırılan bu devasa bilgiyi indirgemenin (**reduce**) bir yolunu bulmamız gerekiyor. Bunu bir kitabın her bir harfini tek tek sayıp anlam çıkarmaya çalışmak yerine o kitabın bir sayfalık özetini okumaya çalışmak gibi düşünebilirsin. İşlem yükünü hafifletmeliyiz.

#### 2.2 Average next neighbor degree: $k_{nn}(k)$

$k_{nn}(k)$ (bazı slaytlarda $k_{annd}$): degree'si $k$ olan node'ların birinci derece komşularının **ortalama degree'si**.

![Merkezdeki i node'u ve dört komşusu j1, j2, j3, j4](../../../NetSci/fig/w5_knn_example.png)

Tek bir node için:

$$
k_{nn}(k_i) = \frac{1}{k_i} \sum_{j=1}^{N} A_{ij}\, k_j
$$

Daha genel bir ortalama için (tüm degree-$k$ node'ları üzerinden):

$$
k_{nn}(k) = \sum_{k'} k'\, P(k' \mid k)
$$

Burada $P(k'\mid k)$, degree'si $k$ olan bir node'un komşusunun degree'sinin $k'$ olma olasılığıdır.

- Görseldeki örneğe bakarsak; merkezdeki $i$ node'unun 4 tane komşusu var ($j_1, j_2, j_3, j_4$). Bu komşuların kendi degree'leri sırasıyla 4, 3, 3 ve 1. Merkezdeki node'un $k_{nn}$ değeri, bu komşuların degree'lerinin toplamının ($4+3+3+1 = 11$) komşu sayısına (4) bölünmesiyle bulunur: $k_{nn}(k_i) = 11/4 = 2.75$.
- Bunu bir kişinin arkadaşlarının ortalama ne kadar popüler olduğunu ölçmek gibi düşünebilirsin. Senin 4 arkadaşın varsa, o 4 arkadaşının sahip olduğu toplam arkadaş sayısını dörde bölerek senin sosyal çevrenin "ortalama popülerlik" seviyesini matematiksel olarak bulmuş olursun.
- **Neutral** bir ağda $k_{nn}(k)$, $k$'dan bağımsızdır ve sabit bir yatay çizgidir: $k_{nn}(k) = \frac{\langle k^2\rangle}{\langle k\rangle}$ (slayttaki "random prediction" çizgisi). Bu değer $\langle k\rangle$'den büyüktür: "arkadaşlarının ortalama olarak senden daha çok arkadaşı vardır" (**friendship paradox**).

![k_nn(k): bilimsel işbirliği ağında (a) k ile artıyor (assortative), metabolik ağda (c) k ile azalıyor (disassortative)](../../../NetSci/fig/w5_knn_real.png)

Gerçek ağlarda $k_{nn}(k)$ genelde bir power law ile yaklaşık yazılır (**scaling hypothesis**): $k_{nn}(k) = a\,k^{\mu}$. $\mu$'nün işareti korelasyonun türünü söyler.

- **Assortative network** (benzerlik arayan ağlar): Hub'lar diğer hub'lara bağlanma eğilimindedir. Bu nedenle bir node'un degree'si ($k$) ne kadar yüksekse, en yakın komşularının ortalama degree'si de o kadar yüksek olur: $k_{nn}(k)$, $k$ arttıkça artar ($\mu > 0$). Bilimsel işbirliği ağları (**scientific collaboration**) buna örnektir (figür (a), $\mu \approx 0.37$). Bunu ünlü oyuncuların sadece diğer ünlü oyuncularla aynı projelerde yer alması gibi düşünebilirsin; sen ne kadar popülersen çevren de o kadar popüler insanlardan oluşur.
- **Disassortative network** (zıtların bağlandığı ağlar): Hub'lar düşük degree'li node'lara bağlanmayı tercih eder. Bu nedenle $k_{nn}(k)$, $k$ arttıkça düşer ($\mu < 0$). Metabolik ağlar (**metabolic network**) buna örnektir (figür (c), $\mu \approx -0.76$). Bunu devasa bir sunucu merkezi (hub) gibi düşün; o sunucu başka dev sunuculara değil, binlerce tek bağlantılı sıradan bilgisayara bağlanır. Hub büyüdükçe bağlandığı node'ların ortalama popülerliği yerlere çakılır.

```python
>>> G = nx.path_graph(4)
>>> G.edges[1, 2]["weight"] = 3
>>> nx.average_degree_connectivity(G)
{1: 2.0, 2: 1.5}
>>> nx.average_degree_connectivity(G, weight="weight")
{1: 2.0, 2: 1.75}
```

> Kaynak: [average_degree_connectivity — NetworkX documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.assortativity.average_degree_connectivity.html) — NetworkX, `networkx/algorithms/assortativity/connectivity.py` ([GitHub permalink, L59–L64](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/assortativity/connectivity.py#L59-L64))

`average_degree_connectivity` tam olarak $k_{nn}(k)$'dır (degree → komşuların ortalama degree'si); node bazındaki $k_{nn}(k_i)$ için `nx.average_neighbor_degree(G)` kullanılır:

```python
>>> G = nx.path_graph(4)
>>> G.edges[0, 1]["weight"] = 5
>>> G.edges[2, 3]["weight"] = 3

>>> nx.average_neighbor_degree(G)
{0: 2.0, 1: 1.5, 2: 1.5, 3: 2.0}
```

> Kaynak: [average_neighbor_degree — NetworkX documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.assortativity.average_neighbor_degree.html) — NetworkX, `networkx/algorithms/assortativity/neighbor_degree.py` ([GitHub permalink, L70–L75](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/assortativity/neighbor_degree.py#L70-L75))

#### 2.3 Degree correlation coefficient $r$

Eğer degree korelasyonları varsa, $e_{jk}$ değeri $q_j q_k$ çarpımından farklı olacaktır. Bu korelasyonun büyüklüğü (**magnitude**) şu farkla yakalanır:

$$
\langle jk\rangle - \langle j\rangle\langle k\rangle = \sum_{jk} jk\,(e_{jk} - q_j q_k)
$$

Bu fark şu sonuçları vermelidir:

- Assortative network'ler için **pozitif**,
- Neutral network'ler için **sıfır**,
- Disassortative network'ler için **negatif**.

Farklı network'leri birbiriyle kıyaslayabilmek için bu değeri maksimum değeriyle normalize etmemiz gerekir. Maksimum değere mükemmel assortative bir ağda (**perfectly assortative network**, yani $e_{jk} = q_k\delta_{jk}$: herkes sadece kendi degree'sindekilerle bağlı) ulaşılır:

$$
\sigma_r^2 = \max \sum_{jk} jk\,(e_{jk} - q_j q_k) = \sum_{jk} jk\,(q_k\delta_{jk} - q_j q_k)
$$

Normalizasyonun sonucunda $r$ katsayısını elde ederiz (Newman, 2002):

$$
r = \frac{\sum_{jk} jk\,(e_{jk} - q_j q_k)}{\sigma_r^2}, \qquad -1 \le r \le 1
$$

Aslında $r$, bir edge'in iki ucundaki node'ların degree'leri arasındaki **Pearson korelasyon katsayısıdır** (tam olarak: "excess degree" $k-1$ ile, ama Pearson kaydırmaya duyarsız olduğu için aynı sayı çıkar). Sonuç olarak:

- $r < 0$ ise: **disassortative**
- $r = 0$ ise: **neutral**
- $r > 0$ ise: **assortative**

Bunu bir arkadaşlık uyum testi gibi düşün. Sonuç pozitif $+1$'e yakın çıkarsa (assortative) tamamen kankanızla eşleşmişsiniz demektir; benzerler birbirini bulmuştur. Sonuç negatif $-1$'e yakın çıkarsa (disassortative) zıt kutuplar birbirini çekmiştir. 0 çıkarsa (neutral) ortada özel bir çekim yoktur, tamamen rastgele aynı asansöre binmiş iki yabancı gibisinizdir.

```python
>>> G = nx.path_graph(4)
>>> r = nx.degree_assortativity_coefficient(G)
>>> print(f"{r:3.1f}")
-0.5
```

> Kaynak: [degree_assortativity_coefficient — NetworkX documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.assortativity.degree_assortativity_coefficient.html) — NetworkX, `networkx/algorithms/assortativity/correlation.py` ([GitHub permalink, L51–L54](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/assortativity/correlation.py#L51-L54))

(Path'te uçlardaki degree-1 node'lar degree-2 node'lara bağlı: "küçük–büyük" eşleşmesi, yani disassortative.)

#### 2.4 Generating degree correlations (Section 7.6)

![Step 1: rastgele iki link seç, uçlarını k_a ≥ k_b ≥ k_c ≥ k_d diye etiketle; Step 2: assortative veya disassortative rewiring](../../../NetSci/fig/w5_rewiring.png)

Şimdi bir network'ün degree correlation yapısını yapay olarak nasıl oluşturabileceğimizi gösteren iki adımlı bir algoritmayı anlatacağız (Xulvi-Brunet & Sokolov, 2004). Bunu, elindeki mevcut bir ağı bozmadan sadece bağlantıların yerini değiştirerek ağın sosyallik karakterini yeniden programlamak gibi düşünebilirsin. Önemli: rewiring sırasında **her node'un degree'si korunur**, yani degree distribution değişmez; sadece kimin kime bağlı olduğu değişir.

- **Step 1: Link selection (bağlantı seçimi)**: Rastgele iki tane link seçiyoruz. Bu iki link'in uçlarındaki dört node'u $a, b, c, d$ olarak etiketliyoruz. Bu isimlendirmeyi rastgele değil, node'ların degree'lerine göre büyükten küçüğe sıralayarak yapıyoruz: $k_a \ge k_b \ge k_c \ge k_d$. Yani $a$ en çok bağlantısı olan, $d$ en az bağlantısı olan node.
- **Step 2: Rewiring (yeniden bağlama)**: Seçilen o iki eski link'i koparıp, bu dört node arasında yeni çiftler oluşturacak şekilde kabloları yeniden bağlıyoruz. Elde etmek istediğimiz korelasyon türüne göre iki yol var:
  - **Step 2A: Assortative** (benzerlerin eşleşmesi): En yüksek degree'li iki node'u ($a$ ile $b$) kendi aralarında, en düşük degree'li iki node'u da ($c$ ile $d$) kendi aralarında bağlarız. Böylece network'ün assortative doğasını güçlendiririz. Bunu sosyetik bir davet gibi düşün; çok zenginler kendi aralarında iş yapıyor, daha dar bütçesi olanlar kendi aralarında takılıyor.
  - **Step 2B: Disassortative** (zıtların eşleşmesi): En yüksek ve en düşük degree'li node'ları ($a$ ile $d$) ve ortadakileri ($b$ ile $c$) eşleştiririz. Bu da network'ün disassortative doğasını güçlendirir. Bunu bir şirketteki mentorluk programı gibi düşünebilirsin; en tecrübeli patron gidip en yeni stajyerle eşleşiyor.
- Bu adımlar çok kez tekrarlanır. (Yeni link zaten varsa o adım atlanır, böylece multi-edge oluşmaz.)

NetworkX'teki `double_edge_swap` bu algoritmanın "rastgele" versiyonudur (degree'leri koruyarak iki edge'i takas eder, ama degree'ye bakmadan). Dokümandaki tanım:

```python
def double_edge_swap(G, nswap=1, max_tries=100, seed=None):
    """Swap two edges in the graph while keeping the node degrees fixed.

    A double-edge swap removes two randomly chosen edges u-v and x-y
    and creates the new edges u-x and v-y::

     u--v            u  v
            becomes  |  |
     x--y            x  y

    If either the edge u-x or v-y already exist no swap is performed
    and another attempt is made to find a suitable edge pair.
```

> Kaynak: [double_edge_swap — NetworkX documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.swap.double_edge_swap.html) — NetworkX, `networkx/algorithms/swap.py` ([GitHub permalink, L136–L146](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/swap.py#L136-L146))

Xulvi-Brunet & Sokolov'un yönlendirilmiş versiyonunu elle yazmak:

```python
import random
import networkx as nx

def correlated_rewire(G, n_steps, assortative=True, seed=0):
    rng = random.Random(seed)
    G = G.copy()
    for _ in range(n_steps):
        (u, v), (x, y) = rng.sample(list(G.edges()), 2)
        nodes = {u, v, x, y}
        if len(nodes) < 4:
            continue
        a, b, c, d = sorted(nodes, key=G.degree, reverse=True)   # k_a >= ... >= k_d
        new = [(a, b), (c, d)] if assortative else [(a, d), (b, c)]
        if any(G.has_edge(*e) for e in new):
            continue
        G.remove_edges_from([(u, v), (x, y)])
        G.add_edges_from(new)
    return G

G = nx.barabasi_albert_graph(2000, 2, seed=1)
print("orijinal r   :", round(nx.degree_assortativity_coefficient(G), 3))
for flag in (True, False):
    H = correlated_rewire(G, 20_000, assortative=flag)
    same_degrees = dict(H.degree()) == dict(G.degree())
    print("assortative" if flag else "disassort. ",
          round(nx.degree_assortativity_coefficient(H), 3), same_degrees)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (Barabási Ch. 7.6 / Xulvi-Brunet & Sokolov 2004'teki algoritmanın deterministik hâli). Degree'ler korunur ama $r$ belirgin şekilde artar/azalır.

#### 2.5 Real networks

![Gerçek ağların node sayısı n ve assortativity katsayısı r (Newman, 2002)](../../../NetSci/fig/w5_r_table.png)

Şimdi gerçek hayattan çeşitli network örneklerini, içerdikleri node sayılarını ($n$) ve assortativity katsayılarını ($r$) inceleyeceğiz. Katsayının pozitif veya negatif olması ağın tüm karakterini belirliyor.

**$r > 0$: Assortative network'ler**

- Hub'lar diğer hub'lara bağlanma eğilimindedir.
- **Social network'ler** assortative yapıdadır.
- Örnekler: fizikçilerin ($r = 0.363$), biyologların ($0.127$) veya matematikçilerin ($0.120$) ortak makale yazma ağları, film aktörlerinin beraber oynama ağı ($0.208$), şirket yöneticilerinin ağı ($0.276$). Gerçek hayattaki lise bahçesini düşün; popüler gençler genellikle yine diğer popüler gençlerle gruplaşır.

**$r < 0$: Disassortative network'ler**

- Hub'lar küçük node'lara bağlanma eğilimindedir.
- **Biological** ve **technological** network'ler disassortative yapıdadır.
- Örnekler: İnternet ($-0.189$), World Wide Web ($-0.065$), protein etkileşimleri ($-0.156$), nöral ağ ($-0.163$), deniz ($-0.247$) ve tatlı su ($-0.276$) besin zincirleri. Bunu evindeki Wi-Fi modemi gibi düşün. Modem (hub) evdeki akıllı telefona, televizyona, buzdolabına (küçük node'lara) bağlanır. O küçük cihazlar kendi aralarında değil, doğrudan ana merkeze bağlıdır.

Tablonun altındaki modeller: random graph ve Barabási–Albert modeli $r = 0$ (neutral) verir (BA için bu büyük $N$ limitinde geçerli).

### 3. World Wide Web ve power law

![WWW: nodes = dökümanlar, links = URL'ler; beklenen çan eğrisi yerine in-degree ve out-degree log-log grafiklerde düz çizgi (Albert, Jeong & Barabási, 1999)](../../../NetSci/fig/w5_www_degree.png)

Şimdi WWW yapısının nasıl modellendiğini anlatacağız:

- **Nodes**: WWW dökümanları, yani web sayfaları.
- **Links**: URL linkleri (directed).
- Slayta göre sistemde 3 milyardan fazla döküman (node) bulunuyor (2000'lerin başı; bugün çok daha fazla).
- **Robot** (crawler, tarayıcı bot): Bir dökümanda bulunan tüm URL'leri toplar ve onlara recursive (özyinelemeli, zincirleme) olarak tıklayarak Web'in devasa haritasını çıkarır. (Albert, Jeong & Barabási 1999'da bu yöntemle nd.edu alan adındaki ~325 bin sayfayı taradı.)

Figürün sağ tarafındaki grafikler çok ilginç bir yanılgıyı gösteriyor:

- **Expected (beklenen)**: Ortadaki çan eğrisi. İnsanlar Web'in, insanların boy uzunlukları gibi bir dağılıma sahip olacağını beklemişti. Yani sitelerin çoğunun ortalama bir link sayısına ($\langle k\rangle$) sahip olacağı, çok linkli veya hiç linksiz sitelerin nadir olacağı düşünülmüştü (random network → Poisson).
- Ancak alt kısımdaki **in-degree** ve **out-degree** grafikleri, gerçekte çan eğrisi değil, logaritmik ölçekte dümdüz aşağı inen bir çizgi bulunduğunu gösteriyor ($\gamma_{\text{in}} \approx 2.1$, $\gamma_{\text{out}} \approx 2.45$). Web, insanların boy uzunluklarına değil, dünyadaki servet dağılımına benziyordu: Google veya Wikipedia gibi devasa sayıda link alan birkaç dev hub varken, kimsenin link vermediği milyarlarca "fakir" site vardı.

#### 3.1 Power law ve log-log grafikleri

![Power law örnekleri (log-log): Moby Dick'te kelime frekansı, bilimsel makale atıfları, web hit'leri, satılan kitaplar, alınan telefon çağrıları, deprem büyüklüğü](../../../NetSci/fig/w5_powerlaw_examples.png)

Normal bir çan eğrisi yerine **az sayıda devin çok şeye, çok sayıda cücenin az şeye** sahip olması durumu sadece internette yok. Buna **power law** (güç yasası) diyoruz ve log-log grafiğine (hem x hem y ekseninin logaritmik olduğu grafiğe) çizdiğinde ok gibi dümdüz aşağı inen bir çizgi çıkarır. Örnekler:

- Moby Dick kitabındaki kelime frekansları, bilimsel makale atıfları, web sitesi ziyaretleri, en çok satan kitaplar, alınan telefon çağrıları, deprem şiddetleri, Ay'daki krater çapları, güneş patlamaları, savaşların yoğunluğu, en zenginlerin serveti, soyadı sıklıkları, şehir nüfusları; hatta (allometri tarafında) hayvanların metabolizma hızları gibi büyüklüklerin vücut kütlesiyle ölçeklenmesi.
- Bütün bunlar grafikte o ünlü düz çizgiyi verir. Depremleri ele alalım; her gün hissetmediğimiz milyonlarca minik sarsıntı ("fakir node'lar") olur ama on yılda bir bütün şehri yıkan devasa bir deprem ("hub") meydana gelir. Doğa olayları çan eğrisi sevmez.
- Grafiklerdeki gri taralı alanlar: power law'un henüz başlamadığı küçük-$x$ bölgesi (aşağıda $x_{\min}$ konusu).

#### 3.2 Power law distribution

Log-log grafiğindeki düz çizginin formülü:

$$
\ln p(x) = c - \alpha \ln x
$$

Formülü logaritmadan kurtarmak amacıyla iki tarafın da üssünü alırız (**exponentiate**). $x$ boyutunda bir öğeyi (örneğin tam olarak 100 bin ziyaretçisi olan bir sayfayı) gözlemleme olasılığımız:

$$
p(x) = C\, x^{-\alpha}, \qquad C = e^{c}
$$

- **$C$: normalization constant** (normalizasyon sabiti). Tüm $x$ değerlerinin olasılıklarının toplamı 1'e (yüzde yüz) eşit olmalıdır; $C$ bu hesabı dengede tutan sigorta gibidir.
- **$\alpha$: power law exponent** (güç yasası üssü). O grafikte aşağı doğru inen çizginin eğimi $-\alpha$'dır. Eğimi bir kaydırak gibi düşün; bu rakam büyüdükçe grafiğin dikliği artar ve büyük değerler o kadar nadirleşir. (Network'lerde degree için aynı üsse genelde $\gamma$ denir: $p_k \sim k^{-\gamma}$.)

#### 3.3 Poisson vs power law

![Poisson (yeşil) ve power law p_k ~ k^(−2.1) (mor): lineer ve log-log ölçekte; altta random ve scale-free ağ örnekleri](../../../NetSci/fig/w5_poisson_vs_powerlaw.png)

İki farklı dünyayı karşılaştırıyoruz:

- **Poisson** (veya üstel) dağılımda log-log grafiğinde bile çizgi bir süre sonra şelale gibi hızla aşağı çakılır. Yani çok yüksek degree'ye sahip bir node bulma ihtimalin neredeyse sıfırdır.
- **Power law** dağılımında ($p_k \sim k^{-2.1}$) log-log grafiğinde o meşhur dümdüz inen çizgiyi görürüz. Lineer ölçekte ise power law, küçük $k$'larda Poisson'dan çok daha yüksektir (çok sayıda küçük node), ortada daha düşüktür, kuyrukta yine çok daha yüksektir (hub'lar).
- **Yeşil Poisson network**'ünde herkes ortalama bir sosyalliğe sahiptir. Kimse kimseden çok daha popüler değildir, herkes birbirine benzer.
- **Mor power law network**'ünde ise devasa hub'lar vardır. Bazı node'lar ağın bütün yükünü çekerken diğerleri sadece bir veya iki bağlantıya sahiptir.

![Poisson (random) yapı: ABD karayolu ağı; power law (scale-free) yapı: ABD havayolu ağı](../../../NetSci/fig/w5_highway_airline.png)

Şimdi bu iki dağılımın gerçek hayattaki ağlara nasıl yansıdığını anlatalım:

- **(a) ve (b): Poisson (random) yapı**. Burada çoğu node aynı sayıda link'e sahiptir; aşırı derecede yüksek bağlantısı olan node'lar (hub'lar) yoktur. Bunu (b)'deki ABD karayolu ağı gibi düşün. Her şehrin bağlandığı otoyol sayısı üç aşağı beş yukarı aynıdır. Bir şehre 500 tane otoyol bağlanırken diğerine 1 tane bağlanması fiziksel olarak imkânsızdır.
- **(c) ve (d): Power law (scale-free) yapı**. Burada çok sayıda node sadece birkaç link'e sahipken, çok az sayıdaki hub devasa miktarda link'e sahiptir. Bunu (d)'deki ABD havayolu rotaları gibi düşünebilirsin. Chicago veya Los Angeles gibi havalimanları yüzlerce uçuşun bağlandığı devasa hub'lardır; kasaba havalimanlarından ise günde sadece bir iki uçuş kalkar. Karayolunun aksine havayolu ağında bir şehre bağlanabilecek rota sayısının fiziksel bir sınırı olmadığı için böyle eşitsiz bir yapı rahatça kurulabilir.

```python
import networkx as nx
import numpy as np

N = 10_000
er = nx.gnm_random_graph(N, 2 * N, seed=0)          # <k> = 4
ba = nx.barabasi_albert_graph(N, 2, seed=0)          # <k> ~ 4
for name, G in [("ER", er), ("BA", ba)]:
    k = np.array([d for _, d in G.degree()])
    print(f"{name}: <k>={k.mean():.2f}  k_max={k.max()}  <k^2>={np.mean(k**2):.1f}")
# ER: k_max ~ 15, BA: k_max ~ birkaç yüz -> hub'lar
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 4. The size of the biggest hub ($k_{\max}$)

Tüm gerçek network'ler sonludur (**finite**). Dünya nüfusu veya internetteki sayfa sayısı ne kadar büyük olursa olsun sonuçta bir sınırı vardır. Bu yüzden sonsuz büyüklükte bir node olamaz; beklenen bir maksimum degree ($k_{\max}$, **natural cutoff**) vardır.

Peki bu $k_{\max}$ değerini nasıl tahmin ediyoruz? $k_{\max}$'tan daha büyük bir degree'ye sahip bir node bulma olasılığımız, ağdaki tek bir node'u seçme olasılığını (yani $1/N$'i) aşmamalıdır. Bunu bir piyango gibi düşün. Eğer ağda $N$ tane insan varsa, piyangonun sana vurma ihtimali $1/N$'dir. En büyük hub'dan daha da büyük birini bulma ihtimalin bu piyango ihtimalinden bile küçük olmalı ki, o kişinin gerçekten "en büyük" olduğundan emin olalım:

$$
\int_{k_{\max}}^{\infty} P(k)\,dk \approx \frac{1}{N}
$$

Önce normalizasyon: $P(k) = Ck^{-\gamma}$, $k \in [k_{\min}, \infty)$ ve $\int_{k_{\min}}^{\infty} P(k)\,dk = 1$'den

$$
C = \frac{1}{\int_{k_{\min}}^{\infty} k^{-\gamma}\,dk} = (\gamma-1)\,k_{\min}^{\gamma-1}, \qquad P(k) = (\gamma-1)\,k_{\min}^{\gamma-1}\,k^{-\gamma}
$$

Sonra integral:

$$
\int_{k_{\max}}^{\infty} P(k)\,dk = (\gamma-1)k_{\min}^{\gamma-1} \int_{k_{\max}}^{\infty} k^{-\gamma}\,dk = \frac{k_{\min}^{\gamma-1}}{k_{\max}^{\gamma-1}} = \frac{1}{N}
\quad\Longrightarrow\quad
k_{\max} = k_{\min}\, N^{\frac{1}{\gamma-1}}
$$

Burada $\gamma$, önceki kısımda $\alpha$ dediğimiz power law üssüdür; kaynaklarda bazen $\alpha$ bazen $\gamma$ kullanılır ama anlattığı şey aynı kaydırak eğimidir. Bu formül bize şunu söyler: Bir network'teki en büyük hub'ın sahip olabileceği bağlantı sayısı, o network'teki toplam node sayısına ($N$) **polinom** olarak bağlıdır. Ağ büyüdükçe hub'lar da devasa şekilde büyür. (Kıyas: random network'te $k_{\max}$ sadece $\ln N$ gibi, çok yavaş büyür. Örneğin $N=10^6$, $k_{\min}=1$, $\gamma=2.1$ için $k_{\max} \approx 10^{6/1.1} \approx 2.8\times 10^5$.)

### 5. Divergences in scale-free distributions

Şimdi bir network'ün **moment**lerini hesaplıyoruz. $m$'inci moment, node'ların degree değerlerinin $m$'inci kuvvetinin ortalamasıdır: $m=1$ ortalama degree, $m=2$ ikinci moment (varyans $\sigma^2 = \langle k^2\rangle - \langle k\rangle^2$ bunun üzerinden hesaplanır).

$$
\langle k^m\rangle = \int_{k_{\min}}^{\infty} k^m P(k)\,dk = (\gamma-1)k_{\min}^{\gamma-1}\int_{k_{\min}}^{\infty} k^{m-\gamma}\,dk = \frac{(\gamma-1)}{(m-\gamma+1)}\,k_{\min}^{\gamma-1}\left[k^{m-\gamma+1}\right]_{k_{\min}}^{\infty}
$$

Formüller karmaşık görünebilir ama çıkan çok net bir kural var: integralin sonucundaki $(m - \gamma + 1)$ ifadesinin işaretine bakarız.

- **$m - \gamma + 1 < 0$ ise**: $k^{m-\gamma+1} \to 0$ ($k \to \infty$), formül düzgün çalışır ve sonlu bir sayı çıkar:

$$
\langle k^m\rangle = -\frac{(\gamma-1)}{(m-\gamma+1)}\,k_{\min}^{m}
$$

- **$m - \gamma + 1 > 0$ ise**: İntegral **diverges** (ıraksar), yani sonuç sonsuza gider. Sabit bir $\gamma$ için bu, **$m > \gamma - 1$ olan tüm momentlerin sonsuza ıraksayacağı** anlamına gelir. Bunu bir limit denemesi gibi düşünebilirsin. Hesaplamaya çalıştığın $m$ derecesi, sistemin katsayısı olan $\gamma$ değerini belli bir sınırda aştığı an denklemler patlar ve bize sonsuz sonuçlar verir.
- (Sonlu bir ağda integralin üst sınırı $\infty$ değil $k_{\max}$'tır; o yüzden pratikte "sonsuz" değil, $N$ ile birlikte sınırsızca büyür: $\langle k^2\rangle \sim k_{\max}^{3-\gamma}$.)

#### 5.1 Divergence of the higher moments

![Gerçek ağların boyutu, ⟨k⟩, κ ve degree üsleri γ_in, γ_out; birçok γ değeri 3'ten küçük](../../../NetSci/fig/w5_gamma_table.png)

Slayttaki tabloda World Wide Web, internet router'ları, aktörler veya atıf ağları gibi gerçek hayat network'lerinin degree üsleri ($\gamma$) listelenmiş. Buradaki en kritik bulgu: **Birçok degree üssü 3'ten küçüktür** (çoğu $2 < \gamma < 3$ aralığında).

Peki bu neye yol açar? $m > \gamma - 1$ kuralını hatırlayalım. Ağdaki dalgalanmayı görmek için $m = 2$ (ikinci moment) kullanmak istersek, $\gamma < 3$ olduğu için $2 > \gamma - 1$ ıraksama şartı her zaman sağlanır. Yani:

$$
\gamma < 3 \;\Longrightarrow\; \langle k^2\rangle \to \infty \quad (N \to \infty)
$$

ağ boyutu sonsuza yaklaştığında ikinci moment (dolayısıyla varyans) da sonsuza gider (**diverges**)! ($\gamma < 2$ ise ortalama $\langle k\rangle$ bile ıraksar.)

Bunu şöyle açıklayabiliriz: Geleneksel istatistikte (örneğin insanların boy ortalamasında) sistemden sapmalar belli bir sınırda kalır, uçurumlar yoktur. Ancak internet gibi scale-free çalışan network'lerde varyansın sonsuza gitmesi demek, sistemde o kadar devasa ve olağandışı hub'lar vardır ki istatistiksel olarak standart bir dalgalanmadan söz etmek imkânsız hâle gelir demektir. Her an karşına tüm sistemi tek başına taşıyan inanılmaz büyüklükte yeni bir dev merkez çıkabilir. (Bu yüzden Week 7'de göreceğimiz robustness ve Week 10'daki epidemic threshold gibi $\langle k^2\rangle$'ye bağlı büyüklükler scale-free ağlarda tamamen farklı davranır.)

### 6. Scale-free: "ölçek yok" ne demek?

![Random network'te rastgele node: k = ⟨k⟩ ± ⟨k⟩^(1/2), ölçek ⟨k⟩; scale-free network'te k = ⟨k⟩ ± ∞, ölçek yok](../../../NetSci/fig/w5_scale.png)

**Random network** modeli ile başlayalım:

- Bu modelde rastgele seçilen bir node'un degree'si: $k = \langle k\rangle \pm \langle k\rangle^{1/2}$.
- **Scale** (ölçek) olarak $\langle k\rangle$ alınır.
- Bunu insan boyu gibi düşün. Ortalama boy 1.75 metre ise (ölçeğimiz budur), rastgele seçtiğin birinin boyu 1.70 veya 1.85 çıkabilir ama 15 metre çıkması imkânsızdır. Herkes bu "ölçek" etrafında kümelenir.

**Scale-free network** modeli ise tamamen farklıdır:

- Bu modelde rastgele seçilen bir node'un degree'si: $k = \langle k\rangle \pm \infty$ ($\gamma < 3$ için $\sigma$ ıraksar).
- **Scale**: Yoktur (**none**).
- Bunu YouTube videolarının izlenmesi gibi düşün. Ortalama bir video bin kez izlenmiş olabilir ama rastgele tıkladığın bir video milyarlarca izlenmiş devasa bir hub da çıkabilir. Sapma miktarı sınırsız büyüyebildiği için bu ağı tanımlayacak tek bir standart "ölçek" bulamayız; işte bu yüzden adına **scale-free** (ölçeksiz) diyoruz!
- Matematiksel olarak "scale-free" aynı zamanda şunu da ifade eder: $p(bx) = b^{-\alpha}p(x)$, yani power law, eksenleri ölçeklediğinde şeklini korur (hangi büyüklükte bakarsan bak aynı görünür). Bu özelliğe sahip tek dağılım power law'dur.

![Gerçek ağlarda standart sapma σ vs ⟨k⟩: hepsi random network beklentisinin (yeşil kesikli ⟨k⟩^(1/2) çizgisi) çok üstünde](../../../NetSci/fig/w5_sigma_vs_k.png)

Şimdi gerçek dünya network'lerinin bu iki modelden hangisine uyduğuna bakalım. Ortalama degree ($\langle k\rangle$) ile standart sapmayı ($\sigma$) karşılaştıran grafiğe bakarsak, alttaki yeşil kesikli çizgi random network modelinin beklenen sapma miktarıdır ($\sigma = \langle k\rangle^{1/2}$). Ancak WWW, email, citations (atıflar), metabolic, Internet gibi tüm gerçek hayat network'leri bu yeşil çizginin çok ama çok üzerindedir. Yani gerçek dünyada sapmalar ve devasa hub'lar random teorinin tahmininin çok ötesindedir.

#### 6.1 Neden $\gamma = 4, 5, 6$ gibi üsler görmüyoruz?

- Bir network'ün scale-free olduğunu dokümante edebilmek (kanıtlayabilmek) için, log-log grafiğinde en az 2–3 büyüklük mertebesi (**orders of magnitude**) boyunca inen düz bir çizgi görmemiz gerekir. Yani en büyük hub'ın ($k_{\max}$) en az $10^2$–$10^3$ civarında bağlantıya sahip olması lazım.
- Ancak bu durum, gereken network boyutu (**system size**) üzerinde devasa kısıtlamalar yaratır. $k_{\max} = k_{\min}N^{1/(\gamma-1)}$'den:

$$
N = \left(\frac{k_{\max}}{k_{\min}}\right)^{\gamma - 1}
$$

- Örneğin $\gamma = 5$ olan bir üssü ölçmek için, $k_{\min} \sim 1$ ve $k_{\max} \simeq 10^2$ ile $N = (10^2)^{4} = 10^8$ (100 milyon) node gerekir. Bu boyutta çok az network haritası vardır.
- Slayttaki cep telefonu arama ağı (**mobile call network**) örneğinde $N = 4.6$ milyon için $\gamma = 8.4$ hesaplanmıştır; bu kadar büyük bir üs, o boyutta bir ağda ancak çok dar bir aralıkta görülebilir.

Bunu arkadaşına anlatır gibi şöyle toparlayabiliriz: Çok nadir görülen bir balık türünü (çok yüksek $\gamma$) bulmak istiyorsan küçük bir gölde değil, devasa bir okyanusta (çok büyük $N$) arama yapman gerekir. Aksi takdirde küçük bir havuzda öyle bir dağılımı göstermeye yetecek hub'ları bulman matematiğe aykırıdır. Üs ($\gamma$) büyüdükçe, onu yakalayabilmek için evrenin ($N$) de çok daha büyük olması şarttır. Yani büyük-$\gamma$'lı ağlar muhtemelen var, ama onları scale-free olarak *belgelemek* zor.

### 7. Power law nasıl çizilir ve üs nasıl ölçülür?

![Şehir nüfusları (log-log) ve eğimi cetvelle ölçme: k = −1.12, −1.2, −1](../../../NetSci/fig/w5_ruler.png)

- Şehir nüfusları (population) ve bu nüfusa sahip şehir sayıları (cities) log-log grafiğine aktarıldığında aşağı doğru inen siyah noktalar dizisi görürüz.
- Bu dümdüz inen hattın eğimini (yani üssü) bulmamız gerekir.
- Cetvelli görsel tam olarak eskiden bu işin nasıl yapıldığını gösteren harika bir örnektir. Bilim insanları log-log grafiğinin çıktısını alır, noktaların üzerinden geçen en iyi düz çizgiyi göz kararı bulmak için verilerin tam üzerine fiziksel bir ahşap cetvel (**ruler**) koyar ve o doğrunun eğimini elle hesaplarlardı. Günümüzde bu cetvel işlemi yerine bilgisayarda araçlar kullanıyoruz (ama aşağıda göreceğimiz gibi düz lineer regresyon en iyi araç değil), yine de bu analoji power law grafiğinin o cetvelle çizilmiş gibi inen çizgi yapısını çok iyi yansıtır.

![Aynı veri: (a) lineer ölçek, (b) linear binning, (c) log-binning, (d) cumulative](../../../NetSci/fig/w5_binning.png)

Dört temel kural:

1. **Use a log-log plot** (log-log grafiği kullanın). Lineer ölçekte (a) her şey sol alt köşeye yapışır, hiçbir şey göremezsin.
2. **Avoid linear binning** (doğrusal / eşit aralıklı gruplamadan kaçının).
3. **Use logarithmic binning** (logaritmik gruplama kullanın).
4. **Use cumulative distribution** (kümülatif dağılım kullanın).

#### 7.1 Linear (straight) binning'in problemi

Verileri eşit aralıklı gruplarla (**bins**) log-log grafiğine aktardığımızda grafiğin iki farklı yüzünü görürüz:

- Grafiğin sol üst tarafında ($x < 10$ iken) on binlerce gözlemimiz (**observations**) vardır. Yani 1 veya 5 gibi çok az bağlantısı olan sıradan node'lardan o kadar çok buluruz ki grafik bu kısımda pürüzsüz bir çizgi oluşturur.
- Ancak grafiğin sağ alt tarafında, kuyruk kısmında gürültü (**noise in the tail**) görürüz. Burada ($x > 500$ iken) her kutuda sadece 0, 1 veya 2 gözlemimiz vardır, çünkü 500'den fazla bağlantısı olan o devasa hub'lar çok nadirdir. Bir aralıkta 1 tane hub varken bir sonrakinde hiç olmayabilir; bu yüzden kuyruk, $1/N$ seviyesinde yatay bir "zemin" çizgisine (figür (b)'deki düz sıra) yapışır.
- Üstelik grafikte 0 değerine sahip o boşlukları göremeyiz bile, çünkü $\log 0 = -\infty$'dur ve grafiğe çizilemez.

![Linear binning ile least squares'in uydurduğu eğim (fitted α, turuncu) gerçek eğimden (true α, mor) çok daha yatık](../../../NetSci/fig/w5_fitted_vs_true.png)

Bu kadar dağınık bir veriye **least squares regression** (en küçük kareler) ile düz bir çizgi (**fitted line**) uydurmaya çalışırsak, hesapladığımız $\alpha$ üssü gerçekte olması gerekenden çok daha **düşük** çıkar. Bunu bir hedef tahtası gibi düşün; noktalar grafiğin sonuna doğru sağa sola o kadar saçma sapan dağılır (ve o yatay zemin çizgisi o kadar ağır basar) ki, bilgisayar en iyi çizgiyi çizebilmek için mecburen o gürültüye aldanıp çizgiyi yatırır. Sonuç olarak sistemin karakterini anlatan o kilit şifreyi, yani gerçek eğimi (**true $\alpha$**), tamamen yanlış bulmuş oluruz.

#### 7.2 Çözüm 1: Logarithmic binning

Bu yöntemde verileri eşit aralıklı kutulara (örneğin 1–10, 10–20, 20–30) koymak yerine, üstel olarak genişleyen kutulara (**exponentially wider bins**) böleriz. Kutu sınırları 1, 2, 4, 8, 16, 32 şeklinde katlanarak artar. Yani bağlantı sayısı az olanları dar kutulara koyarken devasa hub'ları çok geniş aralıklı kutulara koyarız. Daha sonra her kutudaki sayıyı **kutunun genişliğine bölerek** (*normalize by the width of the bin*) adil bir yoğunluk buluruz.

![Log binning sonrası: eşit aralıklı veri noktaları, kuyrukta daha az gürültü (fit: α = 2.41)](../../../NetSci/fig/w5_logbinning_fit.png)

- **Avantaj**: Grafikteki saçılmış noktalar toparlanır, log ölçekte eşit aralıklı veri noktaları (**evenly spaced datapoints**) elde ederiz ve kuyruktaki gürültü (**less noise in the tail**) ciddi oranda azalır. Bu veriyle fit edilen üs $\alpha = 2.41$, gerçek değere (2.5) çok daha yakın.
- **Dezavantaj** (**disadvantage**): Gruplama veriyi pürüzsüzleştirir (**smoothes out data**) ama aynı zamanda devasa kutuların içindeki ince detayları da sildiği için bilgi kaybına (**loses information**) yol açar.

#### 7.3 Çözüm 2: Cumulative distribution

Bu yöntemde hiçbir bilgi kaybı (**no loss of information**) yaşanmaz. Verileri kutulara ayırmaya gerek yoktur, çünkü gözlemlenen her $x$ değerinin bir karşılığı bulunur. Ancak artık elimizde olasılık yoğunluğu değil, kümülatif dağılım vardır. Yani "Tam olarak $X$ değerine sahip kaç node var?" diye sormayız. Bunun yerine "$x$ değerlerinden kaç tanesi **en az** $X$ kadar büyüktür?" diye sorarız:

$$
P(X \ge x) = \int_{x}^{\infty} p(x')\,dx'
$$

Bunu şöyle düşünebilirsin: "Tam olarak 543 arkadaşı olan kaç kişi var?" sorusunun cevabı 0 olabilir ve bu da logaritmada hataya yol açar. Ama "En az 543 arkadaşı olan kaç kişi var?" dersen, o değerden büyük herkesi sayacağın için cevap (en büyük gözleme kadar) asla sıfır olmaz. Bu çok zekice hamle o sıfır noktalarını tamamen ortadan kaldırıp eğriyi pürüzsüzleştirir.

En can alıcı kural ise şudur: **Bir power law dağılımının kümülatif dağılımı da yine bir power law'dur; tek fark, yeni üssümüz $\alpha - 1$ olur.**

$$
\int c\,x^{-\alpha}\,dx = \frac{c}{1-\alpha}\,x^{-(\alpha-1)}
\qquad\Longrightarrow\qquad
P(X \ge x) = \int_{x}^{\infty} c\,x'^{-\alpha}\,dx' = \frac{c}{\alpha-1}\,x^{-(\alpha-1)}
$$

(Slayttaki ilk ifade belirsiz integraldir; $x$'ten sonsuza integral alınca işaret düzelir ve katsayı $c/(\alpha-1)$ olur, pozitif bir olasılık.)

Formülün bize anlattığı şey çok basittir: Orijinal verileri alıp kümülatif toplama vursan bile sistemin o temel power law doğası bozulmaz; grafikte sadece inen çizginin eğimini gösteren sayı tam olarak 1 birim azalır. Böylece hiçbir veriyi çöpe atmadan, o gürültülü boşluklardan kurtulur ve ağın gerçek karakterini ($\alpha$ değerini) çok daha isabetli buluruz.

![Kümülatif dağılım ve fit: α − 1 = 1.43, yani α = 2.43](../../../NetSci/fig/w5_cumulative_fit.png)

Kümülatif yöntemi kullandığımızda fit edilen üs (**fitted exponent**) $\alpha - 1 = 1.43$, yani $\alpha = 2.43$ çıkıyor. Bu sonuç verinin gerçek (**actual**) değeri olan 2.5'e çok daha yakındır. Bunu bulanık bir fotoğrafı netleştirmek veya bir enstrümanı doğru notaya akort etmek gibi düşün; kümülatif yöntem o saptıran gürültüyü sildiği için hesaplamamız doğrudan hedefe kilitleniyor.

#### 7.4 Fitting'e nereden başlamalı? $x_{\min}$

![Makale atıfları: power law sadece kuyrukta, x_min ≈ 100'den sonra başlıyor; gri taralı alan dışarıda bırakılıyor](../../../NetSci/fig/w5_xmin.png)

- Bazı veriler power law yapısını sadece kuyruk kısmında (**in the tail**) gösterir.
- Binning yaptıktan veya kümülatif dağılım aldıktan sonra doğruyu sadece bu kuyruk kısmına uydurabilirsin (**fit to the tail**).
- Bu yüzden power law'un başladığını düşündüğün o kritik $x$ değerini, yani **$x_{\min}$**'i seçmen gerekir.
- Kesinlikle $x_{\min} > 0$ olmalıdır, çünkü $x^{-\alpha}$ formülü $x = 0$'da sonsuz çıkar (ve normalize edilemez).

Slayttaki makale atıfları (**citations to papers**) örneğine bakalım: power law sadece kuyrukta, yani atıf sayısı 100'den büyük olduğunda ($x_{\min} \approx 100$) belirgin hâle geliyor. Bunu bir konsere benzetebilirsin. Kapıların ilk açıldığı saatlerde (küçük $x$ değerleri) kimin nerede duracağı çok karışıktır, rastgele bir kalabalık vardır. Ama içerisi iyice dolduktan sonra ($x_{\min}$'i geçince) asıl düzen belli olur. İşte biz de matematiği sadece o düzenin başladığı yerden itibaren ölçmeye başlarız; başlardaki kaosu (grafikteki gri taralı alanı) görmezden geliriz.

- Clauset, Shalizi & Newman (2009) $x_{\min}$'i de veriden seçmeyi önerir: her aday $x_{\min}$ için fit yap, veriyle fit arasındaki **Kolmogorov–Smirnov** mesafesini en küçük yapan $x_{\min}$'i seç.

#### 7.5 En iyi yöntem: Maximum likelihood fitting

$$
\hat{\alpha} = 1 + n\left[\sum_{i=1}^{n} \ln\frac{x_i}{x_{\min}}\right]^{-1}
$$

- $x_i$: sahip olduğun tüm veri noktaları ($x_i \ge x_{\min}$ olanlar); $n$: bunların sayısı.
- Bu formülü kendi veri setimize uyguladığımızda $\alpha = 2.503$ buluruz; gerçek değere olağanüstü derecede yakın (**pretty close**)! Standart hatası da hesaplanabilir: $\sigma = (\hat\alpha - 1)/\sqrt{n}$.
- **Dikkat**: Bu formülü kullanabilmek için elindeki verinin bir power law dağılımı olduğundan emin olman gerekir. Çünkü bu yöntem sana sadece bir **exponent** değeri verir, ama o modelin veriye gerçekten ne kadar iyi oturduğunu (**goodness of fit**) söylemez. Goodness of fit için ayrıca test yapılır (KS testi + bootstrap ile p-değeri, veya log-normal / exponential gibi alternatiflerle **likelihood ratio** karşılaştırması).

Bu yöntemi elindeki kalıbı kullanarak hamur kesmeye benzetebilirsin. O kalıp, hamurun gerçekten o şekle uygun olup olmadığını kontrol etmez (goodness of fit'i ölçmez); sen ona "burada bir power law var" dediğin an, çok hassas bir ölçüm cihazı gibi o $\alpha$ eğimini çok küçük hata payıyla hesaplar. Hızlı ve kesindir ama sadece ne yaptığını biliyorsan işe yarar.

Python'da bu işin standart aracı `powerlaw` paketidir (Alstott, Bullmore & Plenz, 2014; Clauset et al. yöntemini uygular: MLE + KS ile $x_{\min}$ + likelihood ratio):

```python
    import powerlaw
    import numpy as np

    data = np.array([1.7, 3.2, 5.4, 2.1, 1.5, 2.8]) # data can be a list or a numpy array
    fit = powerlaw.Fit(data)

    print(fit.power_law.alpha)
    print(fit.power_law.xmin)

    R, p = fit.distribution_compare('power_law', 'lognormal')
```

> Kaynak: [powerlaw-devs/powerlaw — README.rst](https://github.com/powerlaw-devs/powerlaw/blob/8eb3b79f28f74568a09a8e3d0d78d8e54484ea06/README.rst#L26-L35) — `powerlaw` paketi, README.rst L26–L35 (API dokümanı: <https://powerlaw-devs.github.io/powerlaw/>). `R > 0` ve küçük `p` → power law, log-normal'den anlamlı derecede daha iyi.

MLE formülünü ve binning hatasını kendin görmek için:

```python
import numpy as np

rng = np.random.default_rng(0)
alpha_true, xmin, n = 2.5, 1.0, 100_000
# Ters CDF ile sürekli power law örnekle: x = xmin * (1-u)^(-1/(alpha-1))
x = xmin * (1 - rng.random(n)) ** (-1 / (alpha_true - 1))

alpha_mle = 1 + n / np.sum(np.log(x / xmin))
print("MLE:", round(alpha_mle, 3), "+/-", round((alpha_mle - 1) / np.sqrt(n), 3))

# Linear binning + least squares (yanlış yöntem)
counts, edges = np.histogram(x, bins=1000)
mid = (edges[:-1] + edges[1:]) / 2
mask = counts > 0
slope = np.polyfit(np.log(mid[mask]), np.log(counts[mask]), 1)[0]
print("linear binning LS:", round(-slope, 3))     # 2.5'ten belirgin şekilde düşük

# Cumulative + least squares
xs = np.sort(x)
ccdf = 1 - np.arange(n) / n
slope_c = np.polyfit(np.log(xs), np.log(ccdf), 1)[0]
print("cumulative LS:", round(1 - slope_c, 3))   # alpha = 1 + (alpha-1)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (MLE formülü Newman 2005, Eq. 5 / Clauset et al. 2009, Eq. 3.1).

#### 7.6 Gerçek dünya verileri için $x_{\min}$ ve $\alpha$

Slayttaki tablo (Newman, 2005; Lada Adamic'in ders slaytından) hayatın ne kadar ilginç bir matematiksel düzene sahip olduğunu gösteriyor:

| Büyüklük | $x_{\min}$ | $\alpha$ |
|---|---|---|
| Kelimelerin kullanım sıklığı | 1 | 2.20 |
| Makalelere yapılan atıf sayısı | 100 | 3.04 |
| Web sitelerine gelen hit sayısı | 1 | 2.40 |
| ABD'de satılan kitap kopyası | 2 000 000 | 3.51 |
| Alınan telefon çağrıları | 10 | 2.22 |
| Depremlerin büyüklüğü (magnitude) | 3.8 | 3.04 |
| Ay kraterlerinin çapı | 0.01 | 3.14 |
| Güneş patlamalarının yoğunluğu | 200 | 1.83 |
| Savaşların yoğunluğu | 3 | 1.80 |
| Amerikalıların net serveti | \$600m | 2.09 |
| Soyadı sıklığı | 10 000 | 1.94 |
| ABD şehir nüfusları | 40 000 | 2.30 |

Bütün bu birbirinden tamamen bağımsız fiziksel, sosyal veya ekonomik olayların hepsinin log-log grafiğinde aynı aşağı inen çizgiyi çizmesi çok çarpıcıdır. Evrenin gizli bir büyüme kodu var gibi düşünebilirsin; Ay'ı vuran meteorlarla Amerikalıların banka hesapları aynı tip matematiksel formüle boyun eğiyor. (Bu power law'ları üreten mekanizmalar farklıdır: preferential attachment / "rich get richer", kritik olaylar, çarpımsal süreçler vb. Network'ler için mekanizmayı Week 6'da göreceğiz.)

#### 7.7 Network'lerde power law

Birçok gerçek dünya network'ünün degree dağılımı power law yapısına uyuyor:

| Network | $\alpha$ (in/out degree) |
|---|---|
| Film aktörleri | 2.3 |
| Telefon arama grafiği | 2.1 |
| Email network'leri | 1.5 / 2.0 |
| Cinsel temas ağı | 3.2 |
| WWW | 2.3 / 2.7 |
| Internet | 2.5 |
| Peer-to-peer | 2.1 |
| Metabolik network | 2.2 |
| Protein etkileşimleri | 2.4 |

Gördüğün gibi bilgisayar kablolarından (internet), hücrelerimizin içindeki kimyasal reaksiyonlara (metabolic network) ve hatta Hollywood oyuncularına kadar birçok sistem aynı scale-free mantıkla organize oluyor: bir avuç hub sistemi bir arada tutarken geri kalan çok sayıdaki küçük node sadece birkaç bağlantıya sahip. Üslerin büyük kısmının **2 ile 3 arasında** toplanması dikkat çekicidir ($\langle k\rangle$ sonlu ama $\langle k^2\rangle$ ıraksıyor), ama istisnalar da var (email 1.5, cinsel temas 3.2) ve bunun evrensel bir doğa kanunu olup olmadığı tartışmalıdır (bkz. 8.2).

### 8. Power law'dan sapmalar

#### 8.1 Power law with an exponential cutoff

![p(x) ~ x^(−a) e^(−x/κ): power law olarak başlar, üstel olarak biter; ama log-normal veya double exponential da olabilir](../../../NetSci/fig/w5_exp_cutoff.png)

Bazen veriler saf bir power law şeklinde sonsuza kadar devam etmez:

$$
p(x) \sim x^{-a}\, e^{-x/\kappa}
$$

- Sistem bir power law olarak başlar (**starts out as a power law**): başlarda o bildiğimiz dümdüz inen çizgiyi çizer.
- Ancak $x$, $\kappa$ (kesim ölçeği) civarına gelince üstel bir dağılım olarak sona erer (**ends up as an exponential**): çizgi aniden şelale gibi aşağı çakılır.
- Bunu bir şehrin büyümesi gibi düşünebilirsin. Şehir başlarda devasa gökdelenler dikerek (power law hub'ları) hızla büyür. Ama bir noktada şehrin fiziksel sınırlarına (dağlara veya denize) çarpılır ve gökdelen yapacak yer kalmadığı için büyüme aniden durur (**exponential cutoff**). Network'lerde de benzer şekilde bir node'un bağlantı kapasitesi sınırlıysa (bir havalimanının pist sayısı, bir insanın zamanı) kesim görülür.
- Ayrıca bu tür bir eğri sadece üstel kesim değil, **log-normal** veya **double exponential** gibi başka bir dağılım da olabilir (*but could also be a lognormal or double exponential...*). Gözle ayırt etmek zordur; likelihood ratio testi gerekir.

#### 8.2 "Scale-free networks are rare" tartışması

- **Anna D. Broido** ve **Aaron Clauset** 927 farklı ağ üzerinde Clauset et al. (2009) istatistiksel yöntemini uyguladılar ve en sıkı tanıma göre ağların sadece ~%4'ünün "güçlü biçimde scale-free" olduğunu bildirdiler (preprint 2018, *Nature Communications* 2019). Sosyal ağlar en fazla "zayıf" scale-free çıktı; bazı teknolojik ve biyolojik ağlar ise güçlü scale-free.
- Scale-free kavramını yaygınlaştıran **Barabási** bu iddiaya şiddetle karşı çıktı. "**Love is All You Need: Clauset's fruitless search for scale-free networks**" başlıklı blog yazısında Clauset'in araştırmasını "meyvesiz bir arayış" (**fruitless search**) olarak nitelendirdi.
- Barabási'ye göre asıl sorun yöntemsel: Clauset, ağların power law olup olmadığını test ederken sadece katı bir şekilde "saf power law" tanımına uyanları kabul etmiş; az önce anlattığımız exponential cutoff veya benzeri esneklikleri (sonlu boyut etkileri, saturation vb.) gösteren ağları "scale-free değil" sayarak dışarıda bırakmıştır. Yazıda, makalenin kendi tablosunda ağların yaklaşık yarısının exponential cutoff'lu power law'u tercih ettiğini, bunun da teoriyi desteklediğini savunur.
- Yani Barabási'ye göre doğadaki ağlar ders kitaplarındaki o mükemmel çizgiye uymak zorunda değildir; bir sistemi scale-free yapan şey, $\langle k^2\rangle$'yi ıraksatacak kadar büyük **hub'ların varlığıdır**. Clauset tarafı ise "scale-free" iddiasının ölçülebilir, test edilebilir bir iddia olması gerektiğini savunur. Topluluğun genel kanaati: Broido–Clauset analizi istatistiksel olarak sağlam; ama sonuç büyük ölçüde "scale-free"i nasıl tanımladığına bağlı (Holme, 2019).

#### 8.3 Zipf ve Pareto yasaları: power law ile ne ilgileri var?

**Zipf yasası (Zipf's law):**

- Harvard Üniversitesi'nde dilbilim profesörü olan **George Kingsley Zipf**, kelimelerin kullanım sıklığını araştırdı. 3., 8. veya 100. en yaygın kelimenin "boyutunu" (**size**) belirlemeye çalıştı.
- Burada "size", kelimenin İngilizce metindeki **frekansıdır** (kullanım sıklığı), kelimenin uzunluğu (harf sayısı) değil.
- Zipf yasası: Bir olayın $r$'inci en büyük gerçekleşmesinin boyutu, onun **rank**'i (sıralaması) ile ters orantılıdır (**inversely proportional**):

$$
y \sim r^{-\beta}, \qquad \beta \approx 1
$$

- Bunu İngilizcedeki "the" kelimesi gibi düşün. En çok kullanılan kelimedir (rank 1); "of" ikinci en çok kullanılandır (rank 2). Zipf yasası der ki ikinci kelime birincinin yaklaşık yarısı kadar kullanılır, üçüncü kelime üçte biri kadar. Sıralama ile kullanım arasında (yaklaşık) bir ters orantı vardır.

**Pareto yasası (Pareto's law):**

- İtalyan ekonomist **Vilfredo Pareto**, gelir dağılımı (**distribution of income**) ile ilgileniyordu.
- Pareto yasası **kümülatif dağılım** cinsinden ifade edilir; yani bir kişinin $x$ veya daha fazla (*$x$ or more*) kazanma olasılığını verir:

$$
P[X > x] \sim x^{-k}
$$

- Buradaki $k$, az önce işlediğimiz kümülatif power law üssü $\alpha - 1$ ile tamamen aynıdır. Bunu meşhur **80/20 kuralı** gibi düşün: insanların %20'si servetin %80'ine sahiptir (Pareto'nun İtalya'daki toprak mülkiyeti gözlemi; tam 80/20 oranı belirli bir üsse, $\alpha \approx 2.16$'ya karşılık gelir). Bu zenginlik uçurumu, tıpkı internetteki linklerin dağılımı gibi bir power law yaratır.

**Zipf'ten Pareto'ya nasıl geçeriz?** (*So how do we go from Zipf to Pareto?*)

Zipf yasası **rank**'i referans alırken, Pareto yasası **frequency**'yi (nüfus/gelir büyüklüğünü) referans alır. Aslında ikisi de aynı şeyin farklı yüzüdür, sadece eksenleri yer değiştirmiştir.

- "$r$'inci en büyük şehrin $n$ sakini vardır" (*The $r$th largest city has $n$ inhabitants*) demek ile "$r$ tane şehrin $n$ veya daha fazla sakini vardır" (*$r$ cities have $n$ or more inhabitants*) demek aynı kapıya çıkar. İkincisi tam olarak Pareto dağılımının (kümülatif dağılımın) tanımıdır; tek fark $x$ ve $y$ eksenlerinin yer değiştirmiş (**flipped**) olmasıdır.
  - Zipf'te $x$ ekseninde $r$ (sıralama), $y$ ekseninde $n$ (nüfus/gelir) vardır.
  - Pareto'da ise $x$ ekseninde $n$, $y$ ekseninde $r$ vardır.
- Eksenleri ters çevirdiğimizde (**inverting the axes**) formülleri de birbirine çevirebiliriz:

$$
n \sim r^{-\beta} \;\;(\text{Zipf}) \quad\Longleftrightarrow\quad r \sim n^{-1/\beta} \;\;(\text{Pareto})
$$

Yani Pareto üssü $1/\beta$'dır; ve $1/\beta = \alpha - 1$ olduğu için yoğunluk (pdf) üssü $\alpha = 1 + 1/\beta$ olur. Zipf'in klasik $\beta = 1$'i, $\alpha = 2$'ye karşılık gelir.

### 9. Köprü: BA model'e giriş (growth ve preferential attachment)

![(a) WWW host sayısı, (b) atıf ağındaki makale sayısı, (c) aktör ağındaki film sayısı: hepsi zamanla büyüyor](../../../NetSci/fig/w6_network_growth.png)

Eski Erdős–Rényi (ER) modelinin gerçek hayatla örtüşmeyen en büyük sorunu, ağdaki node sayısı $N$'in sabit (**fixed**), yani modelin statik (**static**) olduğunu varsaymasıdır. Barabási–Albert (BA) modelinin temel farkları:

- **Growth (büyüme)**: Gerçek hayatta ağlar yeni node'ların eklenmesi yoluyla sürekli genişler. Grafiklerde: (a) WWW'de host sayısı yıllar içinde sıfırdan milyarlara çıkmış; (b) atıf ağında makale sayıları zamanla roket gibi fırlamış; (c) film sektörü büyüdükçe aktör ağı devasa boyutlara ulaşmış. Hiçbir ağ kurulduğu günkü gibi sabit kalmaz.
- **Preferential attachment (tercihli bağlanma)**: ER gibi random modeller, yeni bir node'un etkileşim kuracağı partneri tamamen rastgele seçtiğini varsayar. Gerçek ağlarda ise yeni node'lar hâlihazırda en çok bağlantıya sahip olan (**more connected**) node'lara bağlanmayı tercih eder. Bunu yeni bir şehre taşındığında iş araman gibi düşün: gidip rastgele bakkal amcaya sormaktansa o şehrin en köklü ve en çok tanıdığı olan emlakçısına veya belediye başkanına (hub'lara) gidersin. Zengin daha da zenginleşir, popüler daha da popülerleşir.

Scale-free ağların o devasa hub'ları üretebilmesinin sırrı bu iki bileşenin birlikteliğidir. Modelin matematiği Week 6'nın konusu.

### Sık yapılan hatalar / sınav tuzakları

- **$p_{kk'} = kk'/2L$**: Random ağda hub'ların birbirine bağlanması *beklenir*; protein ağında olmaması disassortativity'nin işaretidir.
- **$q_k \neq p_k$**: Bir link'in ucundaki node'un degree dağılımı $q_k = kp_k/\langle k\rangle$'dir; hub'lara doğru eğilimlidir (friendship paradox'un kaynağı).
- **Neutral ağda $k_{nn}(k)$ sabit**: $\langle k^2\rangle/\langle k\rangle$; $\langle k\rangle$ değil.
- **$r$'nin işareti**: Sosyal ağlar $r > 0$, biyolojik/teknolojik ağlar $r < 0$. $r$ edge'lerin iki ucundaki degree'lerin Pearson korelasyonudur.
- **Rewiring degree'leri korur**; degree distribution değişmez, sadece korelasyon değişir.
- **$k_{\max} = k_{\min}N^{1/(\gamma-1)}$**: Scale-free'de polinom, random'da logaritmik büyür.
- **Moment ıraksaması**: $m > \gamma - 1$ olan momentler ıraksar. $2<\gamma<3$: $\langle k\rangle$ sonlu, $\langle k^2\rangle$ sonsuz. $\gamma<2$: ortalama da sonsuz.
- **Linear binning + least squares** üssü **düşük** tahmin eder. Doğrusu: MLE (+ KS ile $x_{\min}$); grafik için log binning veya CCDF.
- **CCDF üssü $\alpha-1$**'dir; CCDF'ten okuduğun eğime 1 eklemeyi unutma.
- **MLE goodness of fit vermez**; power law olup olmadığını ayrıca test et (log-normal ile karşılaştır).
- **Zipf ↔ Pareto**: Zipf rank üssü $\beta$ ⇒ Pareto (CCDF) üssü $1/\beta$ ⇒ pdf üssü $1 + 1/\beta$.

### Endüstride

- **Veri profilleme**: Data engineering'de kullanıcı aktivitesi, sipariş adedi, sayfa görüntülenmesi, key frekansları neredeyse her zaman heavy-tailed'dır. Ortalama ve standart sapma yanıltıcıdır; medyan, persentiller (p99) ve log-log CCDF ile bakılır.
- **Data skew**: Spark/Flink join ve group-by'larda power law dağılımlı key'ler (hub kullanıcılar, popüler ürünler) tek bir partition'ı şişirir. Çözümler: **salting**, Spark AQE'nin skew join optimizasyonu, broadcast join, hot key'leri ayrı işleme.
- **Cache ve CDN**: Zipf dağılımı nedeniyle küçük bir cache isteklerin büyük kısmını karşılar; cache boyutlandırma Zipf varsayımıyla yapılır.
- **Graph sistemleri**: Hub node'lar (süper node'lar) graph veritabanlarında (Neo4j, JanusGraph) ve GNN eğitiminde (neighbor sampling) performans sorunudur; GraphSAGE gibi yöntemler komşu örneklemesiyle bunu sınırlar.
- **Assortativity**: Sosyal ağ analitiği ve fraud tespiti (dolandırıcı hesapların birbirine mi yoksa normal hesaplara mı bağlandığı) için hızlı bir yapısal metriktir; NetworkX, igraph (`assortativity_degree`) ve Neo4j GDS'te hazırdır.
- **Araçlar**: `powerlaw` (Python), `poweRlaw` (R); Clauset et al. (2009) yöntemi standarttır.

### Kaynaklar

- Barabási, A.-L. (2016). *Network Science*, Chapter 4: The Scale-Free Property; Chapter 7: Degree Correlations. Cambridge University Press. Açık erişim: <http://networksciencebook.com/chapter/4>, <http://networksciencebook.com/chapter/7>
- Albert, R., Jeong, H., & Barabási, A.-L. (1999). Diameter of the World-Wide Web. *Nature*, 401, 130–131. <https://doi.org/10.1038/43601>
- Newman, M. E. J. (2002). Assortative mixing in networks. *Physical Review Letters*, 89, 208701. arXiv: <https://arxiv.org/abs/cond-mat/0205405>
- Newman, M. E. J. (2003). Mixing patterns in networks. *Physical Review E*, 67, 026126. arXiv: <https://arxiv.org/abs/cond-mat/0209450>
- Pastor-Satorras, R., Vázquez, A., & Vespignani, A. (2001). Dynamical and correlation properties of the Internet. *Physical Review Letters*, 87, 258701. arXiv: <https://arxiv.org/abs/cond-mat/0105161>
- Xulvi-Brunet, R., & Sokolov, I. M. (2004). Reshuffling scale-free networks: From random to assortative. *Physical Review E*, 70, 066102. arXiv: <https://arxiv.org/abs/cond-mat/0405095>
- Newman, M. E. J. (2005). Power laws, Pareto distributions and Zipf's law. *Contemporary Physics*, 46(5), 323–351. arXiv: <https://arxiv.org/abs/cond-mat/0412004>
- Clauset, A., Shalizi, C. R., & Newman, M. E. J. (2009). Power-law distributions in empirical data. *SIAM Review*, 51(4), 661–703. arXiv: <https://arxiv.org/abs/0706.1062>
- Alstott, J., Bullmore, E., & Plenz, D. (2014). powerlaw: A Python package for analysis of heavy-tailed distributions. *PLoS ONE*, 9(1), e85777. arXiv: <https://arxiv.org/abs/1305.0215>; kod: <https://github.com/powerlaw-devs/powerlaw>
- Broido, A. D., & Clauset, A. (2019). Scale-free networks are rare. *Nature Communications*, 10, 1017. <https://doi.org/10.1038/s41467-019-08746-5> (arXiv: <https://arxiv.org/abs/1801.03400>)
- Barabási, A.-L. (2018). Love is all you need: Clauset's fruitless search for scale-free networks (blog yazısı, yeniden yayım): <https://comdig.cssociety.org/2018/03/23/love-is-all-you-need-clausets-fruitless-search-for-scale-free-networks/>
- Holme, P. (2019). Rare and everywhere: Perspectives on scale-free networks. *Nature Communications*, 10, 1016. <https://doi.org/10.1038/s41467-019-09038-8>
- Zipf, G. K. (1949). *Human Behavior and the Principle of Least Effort*. Addison-Wesley.
- Pareto, V. (1896). *Cours d'économie politique*. Lausanne: F. Rouge.
- NetworkX documentation — Assortativity: <https://networkx.org/documentation/stable/reference/algorithms/assortativity.html>
