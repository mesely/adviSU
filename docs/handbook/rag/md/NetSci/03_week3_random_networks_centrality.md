---
course: NetSci
course_title: "Network Science (CS 414)"
title: "Week 3 — Random Networks, Small World ve Centrality"
language: tr
source: NetSci/03_week3_random_networks_centrality.md
covers:
  - "**Random network** modelleri: $G(N,L)$ ve $G(N,p)$; link sayısı ve degree için **binomial** dağılım, büyük $N$'de **Poisson** yaklaşımı."
  - "Random graph'larda mesafeler: $d_{\\max} \\approx \\log N / \\log\\langle k\\rangle$ ve **small world** fenomeni; Milgram deneyi, \"three, four or six degrees?\"."
  - "\"En ilginç node hangisi?\" sorusu ve **centrality** ölçütleri: degree, betweenness, closeness, eigenvector, PageRank (ve kısaca harmonic, Katz)."
  - "**Normalization** ve **graph centralization**: farklı boyuttaki network'leri adil kıyaslamak."
  - "PageRank'in **random walker**, sarhoş adam (trapped walker) ve **teleport / damping factor** sezgisi."
sections:
  - {line: 41, title: "1. Random Network Model"}
  - {line: 177, title: "2. Six Degrees: Milgram deneyi (1967)"}
  - {line: 188, title: "3. Distances in random graphs (random graph'larda mesafeler)"}
  - {line: 295, title: "4. Network'teki en \"ilginç\" node hangisidir?"}
  - {line: 316, title: "5. Degree centrality"}
  - {line: 400, title: "6. Sadece degree'ye bakarak neyi kaçırıyoruz?"}
  - {line: 406, title: "7. Betweenness centrality"}
  - {line: 450, title: "8. Closeness centrality"}
  - {line: 510, title: "9. PageRank algoritması"}
  - {line: 615, title: "Özet tablo: hangi centrality ne ölçer?"}
  - {line: 627, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 642, title: "Endüstride"}
  - {line: 650, title: "Kaynaklar"}
---

## Week 3 — Random Networks, Small World ve Centrality

**Bu bölümde:**

- **Random network** modelleri: $G(N,L)$ ve $G(N,p)$; link sayısı ve degree için **binomial** dağılım, büyük $N$'de **Poisson** yaklaşımı.
- Random graph'larda mesafeler: $d_{\max} \approx \log N / \log\langle k\rangle$ ve **small world** fenomeni; Milgram deneyi, "three, four or six degrees?".
- "En ilginç node hangisi?" sorusu ve **centrality** ölçütleri: degree, betweenness, closeness, eigenvector, PageRank (ve kısaca harmonic, Katz).
- **Normalization** ve **graph centralization**: farklı boyuttaki network'leri adil kıyaslamak.
- PageRank'in **random walker**, sarhoş adam (trapped walker) ve **teleport / damping factor** sezgisi.

> Bu haftanın konuları Barabási, *Network Science*, Chapter 3 ("Random Networks") ile ve centrality kısmı Newman, *Networks* (2. baskı, 2018), Chapter 7 ("Measures and metrics") ile örtüşüyor ([Ch. 3](http://networksciencebook.com/chapter/3)).

### 1. Random Network Model

Rastgele ağ modellerinde herkes birbirine eşit ya da belli oranda bağlanabilir. Tıpkı bir kışladaki askerlik arkadaşları gibi düşünebilirsin; herkesin birbiriyle tanışma potansiyeli vardır.

- **Erdős numarası** bu duruma güzel bir örnektir. Paul Erdős sürekli dünyayı gezip herkesle ortak makale yazdığı için, akademideki herkesin ona çok kısa yoldan (küçük bir Erdős numarasıyla) bağlanmasını sağlayan bir skor oluşmuştur.
- **Erdős–Rényi graph teorisi** ise bu bağlantıların matematiğini modeller. Örneğin 9 olası komşun varsa ve her birine bağlanma ihtimalin $1/6$ ise, beklenen bağlantı sayın $9 \cdot \tfrac{1}{6} = 1.5$ olur.

Genel tanımıyla **random graph (rastgele ağ)**, $N$ adet node'dan oluşan ve her bir node çiftinin birbirine $p$ olasılığıyla bağlandığı bir ağdır. Ağları oluşturmak için iki temel model vardır:

| Model | Ne sabit? | Link sayısı | Kimden |
|---|---|---|---|
| $G(N, L)$ | $N$ node ve tam olarak $L$ link | Her zaman tam $L$ | Erdős & Rényi (1959) |
| $G(N, p)$ | $N$ node, her çift $p$ olasılıkla bağlı | Rastgele (ortalama $p\binom{N}{2}$) | Gilbert (1959) |

- **$G(N, L)$ modeli**: Elimizde $N$ adet node ve tam olarak $L$ adet link vardır (bazı kaynaklarda $G(n,m)$ diye geçer). Bu $L$ adet link node'lar arasına rastgele fırlatılarak yerleştirilir. Mesela A, B, C adında 3 node'umuz ($N=3$) ve yerleştireceğimiz tam 2 tane link ($L=2$) olsun. Bu 2 linki rastgele atarız; diyelim ki A–B ve B–C bağlanır, A–C boş kalır. Burada ağdaki toplam link sayısı her zaman tam olarak 2'dir, sabittir.
- **$G(N, p)$ modeli**: Elimizde $N$ adet node vardır ve kendi aralarındaki her bir olası çift $p$ olasılığıyla (probability) birbirine bağlanır. Yine 3 node'umuz (A, B, C) olsun ve bağlanma ihtimali $p=0.5$ olsun. A–B'nin bağlanıp bağlanmayacağı için ayrı bir zar atarız, B–C için ayrı, A–C için ayrı. Zarların sonucuna göre bazen 3 node da birbirine bağlanır, bazen hiçbir link oluşmaz. Bu modelde ağdaki toplam link sayısı sabit değildir, tamamen o anki şansa bağlıdır.

NetworkX'teki `gnp_random_graph` fonksiyonunun çekirdeği tam olarak bu "her çift için ayrı zar at" mantığıdır:

```python
    if p >= 1:
        return complete_graph(n, create_using=create_using)

    G = nx.empty_graph(n, create_using=create_using)
    if p <= 0:
        return G

    edgetool = itertools.permutations if directed else itertools.combinations
    for e in edgetool(range(n), 2):
        if seed.random() < p:
            G.add_edge(*e)
    return G
```

> Kaynak: [gnp_random_graph — NetworkX documentation](https://networkx.org/documentation/stable/reference/generated/networkx.generators.random_graphs.gnp_random_graph.html) — NetworkX, `networkx/generators/random_graphs.py` ([GitHub permalink, L172–L183](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/generators/random_graphs.py#L172-L183))

- Aynı dokümana göre `erdos_renyi_graph` ve `binomial_graph`, `gnp_random_graph`'ın takma adlarıdır (alias); bu algoritma $O(n^2)$'dir, sparse (küçük $p$) graph'lar için `fast_gnp_random_graph` daha hızlıdır. $G(N,L)$ için `nx.gnm_random_graph(n, m)` kullanılır.

#### 1.1 Number of links in a random network

![Random network'te link sayısının dağılımı P(L), ortalama link sayısı ⟨L⟩ ve varyansı](../../../NetSci/fig/w3_number_of_links.png)

Bir ağda oluşabilecek maksimum link sayısı $\frac{N(N-1)}{2}$'dir. Bunu bir odadaki herkesin birbiriyle bir kez el sıkışması gibi düşün; torbada $\frac{N(N-1)}{2}$ kadar potansiyel el sıkışma (link) vardır.

$P(L)$, bu rastgele ağın tam olarak $L$ tane linke sahip olma olasılığıdır ve **binomial distribution** ile hesaplanır:

$$
P(L) = \binom{\frac{N(N-1)}{2}}{L} \, p^{L} \, (1-p)^{\frac{N(N-1)}{2} - L}
$$

Formül karmaşık görünse de aslında şunu söyler: Torbadaki tüm olası linklerin içinden tam $L$ tanesini seç, bunların her birinin gerçekleşme ihtimalini ($p^L$) al, geri kalanların da gerçekleşmeme ihtimalini ($(1-p)$'nin kuvveti) alıp çarp. Tıpkı art arda para atıp tam $L$ kere tura gelme ihtimalini hesaplamak gibi.

- **Ortalama link sayısı** $\langle L\rangle$: Maksimum potansiyel link sayısı ile $p$'yi çarparak bulunur. İnsanların birbirine bağlanma ihtimali ($p$) ne kadar yüksekse, ağdaki toplam ortalama bağ sayımız da o kadar fazla olur.

$$
\langle L\rangle = \sum_{L=0}^{N(N-1)/2} L\,P(L) = p\,\frac{N(N-1)}{2}, \qquad \sigma_L^2 = p(1-p)\,\frac{N(N-1)}{2}
$$

- **Ortalama degree** $\langle k\rangle$: Bir node'un beklenen bağlantı sayısıdır. Mantığı çok basit: ağda senden başka $N-1$ potansiyel arkadaş adayı var, her biriyle arkadaş olma ihtimalin $p$ kadar. İkisini çarparsan kendi beklenen arkadaş sayını bulursun.

$$
\langle k\rangle = \frac{2\langle L\rangle}{N} = p(N-1)
$$

#### 1.2 Degree distribution: binomial

![Random network'ün degree dağılımı: binomial formülün parçaları (Select k nodes from N−1, probability of having k edges, probability of missing N−1−k edges)](../../../NetSci/fig/w3_binomial_degree.png)

$P(k)$, rastgele seçilen tek bir node'un tam olarak $k$ tane degree'ye (bağlantıya) sahip olma olasılığıdır:

$$
P(k) = \binom{N-1}{k} \, p^{k} \, (1-p)^{(N-1)-k}
$$

Slayttaki oltalara (oklara) bakarsan o ürkütücü formül çok net parçalara ayrılmış:

- **$\binom{N-1}{k}$**: Senin dışındaki $N-1$ potansiyel node arasından rastgele $k$ tanesini seçmek (*select $k$ nodes from $N-1$*).
- **$p^k$**: O seçilen $k$ adet node ile başarılı şekilde edge kurma olasılığı.
- **$(1-p)^{(N-1)-k}$**: Geriye kalan $N-1-k$ node ile edge kuramama, yani onları ıskalama olasılığı (*probability of missing edges*).

Ortalaması ve genişliği:

$$
\langle k\rangle = p(N-1), \qquad \sigma_k^2 = p(1-p)(N-1), \qquad \frac{\sigma_k}{\langle k\rangle} = \left[\frac{1-p}{p}\,\frac{1}{N-1}\right]^{1/2} \approx \frac{1}{(N-1)^{1/2}}
$$

Görselin en altındaki bu oran ağın büyüklüğüyle ilgilidir: Ağın boyutu ($N$) arttıkça dağılımın genişliği (ortalamaya göre) daralır. Yani devasa bir ağda rastgele bir node çektiğinde, onun degree'sinin ağın ortalaması ($\langle k\rangle$) civarında olacağından neredeyse emin olabiliriz. Küçük bir partide kiminin 1, kiminin 10 arkadaşı olabilir ama milyonlarca kişilik bir modelde şans faktörü dengelenir ve herkes ortalama değere çok yakınsamaya başlar.

- Not: Son $\approx$ adımı $p$ sabit tutulurken geçerli. Gerçek ağlar gibi sparse ağlarda $\langle k\rangle$ sabit kalır ($p = \langle k\rangle/(N-1)$ küçülür); o zaman oran $\approx 1/\sqrt{\langle k\rangle}$ olur. Her iki durumda da sonuç aynı: random network'te node'ların degree'leri ortalamanın etrafında toplanır, hub çıkmaz.

#### 1.3 Poisson degree distribution

![Binomial (exact result) ve Poisson (large N limit) karşılaştırması: tepe noktası ve genişlik](../../../NetSci/fig/w3_poisson_degree.png)

Binom dağılımı bize **exact result** (kesin ve tam sonuç) verir ama $N$ çok devasa rakamlara çıktığında o trilyonluk kombinasyonları bilgisayara hesaplatmak işkence hâline gelir. İşte burada Poisson dağılımı hayat kurtarır. Eğer ağ çok büyükse (**large $N$ limit**) ve $k \ll N$ ise (yani $p$ küçükse), binom formülü matematiksel olarak Poisson dağılımına evrilir:

$$
P(k) = e^{-\langle k\rangle} \, \frac{\langle k\rangle^{k}}{k!}
$$

Bu formül hesaplamayı inanılmaz derecede kolaylaştırır çünkü artık $p$ veya $N$ ile tek tek uğraşmana gerek kalmaz. Sadece ağın ortalama degree'sini ($\langle k\rangle$) bilmen, tüm olasılık eğrisini çizebilmen için yeterlidir.

| | Binomial (sol) | Poisson (sağ) |
|---|---|---|
| Formül | $\binom{N-1}{k}p^k(1-p)^{N-1-k}$ | $e^{-\langle k\rangle}\langle k\rangle^k/k!$ |
| Tepe noktası | $k = \langle k\rangle = p(N-1)$ | $k = \langle k\rangle$ |
| Genişlik | $\sigma_k = [p(1-p)(N-1)]^{1/2}$ | $\sigma_k = \langle k\rangle^{1/2}$ |
| Gereken parametre | $N$ ve $p$ | Sadece $\langle k\rangle$ |

- Binom dağılımında genişlik (standart sapma) hesabı için $N$ ve $p$'ye ihtiyaç varken, Poisson dağılımında genişlik (**dispersion**) doğrudan ortalamanın ($\langle k\rangle$) kareköküne eşittir.
- Kısacası, gerçek hayattaki devasa internet veya telekomünikasyon ağlarını incelerken binomun yorucu matematiği yerine Poisson'un bu pratik kestirimini kullanırız. (Ama Week 5'te göreceğiz: gerçek ağların degree dağılımı aslında Poisson değil, power law'dur.)
- Slayttaki sağ üst grafik: $\langle k\rangle = 50$ ile $N = 10^2, 10^3, 10^4, 10^5$ için çizilen dağılımlar; $N$ büyüdükçe binomial noktalar Poisson eğrisinin üstüne oturuyor.

Binomial ve Poisson'u simülasyonla kıyaslamak:

```python
import networkx as nx
import numpy as np
from collections import Counter
from scipy.stats import binom, poisson

N, p = 10_000, 0.001                  # <k> = p (N-1) ~ 10
G = nx.fast_gnp_random_graph(N, p, seed=42)

degrees = [d for _, d in G.degree()]
k_mean = np.mean(degrees)
print(f"<k> simülasyon = {k_mean:.2f}, teori = {p * (N - 1):.2f}")

counts = Counter(degrees)
for k in range(5, 16):
    emp = counts.get(k, 0) / N
    print(k, round(emp, 4), round(binom.pmf(k, N - 1, p), 4), round(poisson.pmf(k, p * (N - 1)), 4))
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### 2. Six Degrees: Milgram deneyi (1967)

Bu bölüm, dünyadaki herhangi iki insanın birbirine ne kadar az adımda bağlanabileceğini gösteren ünlü **Milgram deneyinin** (*Six Degrees of Separation*, altı derece uzaklık) orijinal katılım talimatlarını içeriyor. Deneyin amacı, hedef kişiye (**target person**) ulaşana kadar mektubun kaç el değiştirdiğini ölçmektir. Talimatlar şöyledir:

1. Bu kâğıdın altındaki listeye adınızı ekleyin ki, bu mektubu alacak bir sonraki kişi kimden geldiğini bilsin.
2. Bir kartpostalı koparın. Doldurun ve Harvard Üniversitesi'ne geri gönderin. Pul gerekmez. Bu kartpostal çok önemli çünkü dosyanın hedef kişiye doğru ilerleyişini takip etmemizi sağlıyor.
3. Eğer hedef kişiyi şahsen tanıyorsanız, bu dosyayı doğrudan ona postalayın. Bunu sadece hedef kişiyle daha önce tanıştıysanız ve birbirinize ilk adınızla hitap edecek kadar yakınsanız yapın.
4. Eğer hedef kişiyi şahsen tanımıyorsanız, onunla doğrudan iletişime geçmeye çalışmayın. Bunun yerine bu dosyayı (kartpostallar ve her şey dahil), hedef kişiyi tanıma ihtimali sizden daha yüksek olan kişisel bir tanıdığınıza postalayın. Dosyayı bir arkadaşınıza, akrabanıza veya tanıdığınıza gönderebilirsiniz, ancak bu kişi ilk adıyla hitap ettiğiniz biri olmalıdır.

Bunu bir emaneti elden ele ulaştırma oyunu gibi düşün. Hedefi doğrudan tanımıyorsan, "Bunu benim çevremde en iyi kim bilebilir veya kimin çevresi daha geniştir?" diyerek kendi ağındaki en mantıklı bağlantıya (node'a) gönderiyorsun ve mesaj zincirleme bir şekilde hedefe doğru ilerliyor. (Dikkat: bu, insanların sadece *yerel* bilgiyle kısa yolu bulabildiğini de gösterir; buna **decentralized search** denir — Kleinberg, 2000.)

### 3. Distances in random graphs (random graph'larda mesafeler)

Random graph'lar, neredeyse sabit node degree'lerine sahip, **ağaca benzer (tree-like)** bir topology'ye sahip olma eğilimindedir.

![Random graph'ta mesafe katmanları: d mesafesinde ⟨k⟩^d node; geometrik seri ve d_max formülü](../../../NetSci/fig/w3_distances_random_graph.png)

Bunu bir soy ağacı veya dedikodunun yayılması gibi düşün. Sen merkezdesin (kendine olan mesafen $d=0$, başlangıç noktasısın). Senin tanıdığın ortalama $\langle k\rangle$ kişi var. O $\langle k\rangle$ kişinin de kendi tanıdığı $\langle k\rangle$ kişi var ve network bu şekilde dallanarak, katlanarak büyüyor.

- $d=1$ (doğrudan bağlantıların) mesafesinde ortalama $\langle k\rangle$ tane node vardır.
- $d=2$ (arkadaşlarının arkadaşları) mesafesinde ortalama $\langle k\rangle^2$ tane node vardır.
- $d=3$ mesafesinde ortalama $\langle k\rangle^3$ tane node vardır.
- Bu mantıkla, $d$ mesafesinde ortalama $\langle k\rangle^d$ tane node bulunur.

Ağdaki toplam node sayısını ($N$) bulmak için tüm bu katmanlardaki node sayılarını toplarız; bu bir **geometrik seri**dir:

$$
N = 1 + \langle k\rangle + \langle k\rangle^2 + \dots + \langle k\rangle^{d_{\max}} = \frac{\langle k\rangle^{d_{\max}+1} - 1}{\langle k\rangle - 1} \approx \langle k\rangle^{d_{\max}}
$$

Çok büyük network'lerde (milyonlarca node düşün) bu toplam yaklaşık olarak $\langle k\rangle^{d_{\max}}$'a eşit kabul edilir. Bizim asıl bulmak istediğimiz şey ağın çapı, yani bir uçtan diğer uca en uzun mesafe olan $d_{\max}$'tır. Bu yüzden üstel formülden $d_{\max}$'ı yalnız bırakmak için iki tarafın logaritmasını alırız:

$$
d_{\max} = \frac{\log N}{\log\langle k\rangle}
$$

Bu formüller gözünü korkutmasın, mantığı çok basittir: Eğer herkesin ortalama 10 arkadaşı ($\langle k\rangle = 10$) varsa ve dünyada 10 milyar insan ($N = 10^{10}$) varsa, rastgele birine ulaşmak için en fazla kaç adım ($d_{\max}$) gitmen gerekir? $\log(10^{10})/\log(10) = 10$ adım. Yani logaritma, devasa bir ağda her adımda katlanarak (üstel) büyüyen bağlantıların toplam insan sayısına ne kadar çabuk ulaşacağını hesaplamanın matematiksel kısa yoludur.

**Sum of geometric series (geometrik serilerin toplamı)**: Yukarıdaki $N$ toplamını formülize ederken kullanılan genel kural:

$$
a + ar + ar^2 + ar^3 + \dots + ar^n = \sum_{k=0}^{n} ar^k = a\left(\frac{1 - r^{n+1}}{1 - r}\right)
$$

Burada $a$ başlangıç değerini (bizim örneğimizde merkezdeki 1 node, yani sen), $r$ ise her adımda katlanma oranını (bizim örneğimizde $\langle k\rangle$, yani ortalama arkadaş sayısı) temsil eder.

Çoğu network'te bu formül, $d_{\max}$'tan (maksimum mesafe) ziyade rastgele seçilen iki node arasındaki **ortalama mesafeye** (average distance) $\langle d\rangle$ daha iyi bir yaklaşım sunar:

$$
\langle d\rangle \approx \frac{\ln N}{\ln\langle k\rangle}
$$

(Sebep: $d_{\max}$ çoğunlukla birkaç uç node'un oluşturduğu uzun "kuyruklar" tarafından belirlenir; ağaç yaklaşımı ise tipik mesafeyi yakalar.)

#### 3.1 Small world phenomena

**Small world** fenomenini, ortalama path length'in (veya network çapının) sistem boyutuna ($N$) **logaritmik** olarak bağlı olması durumu olarak adlandırıyoruz. Dolayısıyla "küçük" demek, $\langle d\rangle$'nin $N$ ile değil, $\log N$ ile orantılı olması demektir:

$$
\langle d\rangle \propto \frac{\ln N}{\ln \langle k\rangle}
$$

Bunu şöyle düşün: Dünyada milyarlarca insan ($N$) var ama herhangi birine ulaşmak için milyarlarca adım atmıyorsun; logaritmik büyüme sayesinde çok daha az adımda (birkaç kişide) ulaşıyorsun. İşte koca dünya bu yüzden bize "küçük" hissiyatı verir!

- Formüldeki $1/\ln\langle k\rangle$ terimi, network ne kadar yoğunsa (**denser**), yani node'ların ortalama bağlantı sayısı ne kadar fazlaysa, node'lar arasındaki mesafenin o kadar küçük olacağı anlamına gelir. Mantıken düşünürsek, herkesin çok fazla tanıdığı varsa aradaki aracılar azalır ve hedefe çok daha hızlı ulaşırsın.

```python
>>> G = nx.path_graph(5)
>>> nx.average_shortest_path_length(G)
2.0
```

> Kaynak: [average_shortest_path_length — NetworkX documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.shortest_paths.generic.average_shortest_path_length.html) — NetworkX, Examples bölümü

Random graph üzerinde $\ln N/\ln\langle k\rangle$ tahminini doğrulamak:

```python
import math
import networkx as nx

for N in [1_000, 4_000, 16_000]:
    k = 10
    G = nx.fast_gnp_random_graph(N, k / (N - 1), seed=1)
    giant = G.subgraph(max(nx.connected_components(G), key=len))
    # tam ortalama pahalı: 200 kaynaktan BFS ile tahmin
    srcs = list(giant)[:200]
    tot = cnt = 0
    for s in srcs:
        for d in nx.single_source_shortest_path_length(giant, s).values():
            if d > 0:
                tot += d
                cnt += 1
    print(N, round(tot / cnt, 2), round(math.log(N) / math.log(k), 2))
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. $N$ 16 katına çıkarken $\langle d\rangle$ sadece ~1.2 artar: small world.

#### 3.2 Three, four or six degrees? (üç, dört veya altı derece?)

![Dünya sosyal ağı için ⟨d⟩ = ln N / ln⟨k⟩ = 3.28; Milgram'ın zincirlerindeki aracı sayısı (üst) ve Facebook'ta worldwide/USA mesafe dağılımı (alt)](../../../NetSci/fig/w3_three_four_six_degrees.png)

Dünyadaki social network'ler için:

- $\langle k\rangle \simeq 10^3$ (bir insanın ortalama 1000 tanıdığı olduğunu varsayıyoruz).
- $N \simeq 7 \times 10^9$ (dünya nüfusu, yani toplam node sayısı).

$$
\langle d\rangle = \frac{\ln N}{\ln\langle k\rangle} = \frac{\ln(7\times 10^9)}{\ln(10^3)} \approx \frac{22.67}{6.91} \approx 3.28
$$

Bu hesaba göre dünya çapında rastgele iki kişi arasındaki ortalama mesafe sadece 3.28 adım çıkıyor. Yani teorik olarak seninle dünyanın diğer ucundaki rastgele biri arasında sadece 3-4 adım var!

Teorik matematik bize ortalama mesafeyi 3.28 olarak verse de, gerçek ölçümler biraz daha uzun:

- **Milgram (1967)**, üst grafik: tamamlanan 64 zincirde mektuplar hedefe çoğunlukla **5–6 aracı** (intermediary) ile ulaştı; yani yaklaşık 6 adım. O hep duyduğumuz ünlü "Six Degrees of Separation" lafı tam olarak buradan gelir.
- **Facebook (2011)**, alt grafik (Backstrom et al., 2012): ~721 milyon kullanıcı arasında ortalama mesafe dünya çapında $\approx 4.74$, sadece ABD içinde (daha kapalı ve yoğun bir ağ) $\approx 4.3$. Yani "four degrees".
- Teori ile ölçüm arasındaki fark normal: gerçek sosyal ağlar random değildir (clustering, coğrafya, community'ler mesafeyi uzatır) ve Milgram'ın katılımcıları en kısa yolu değil, yerel bilgiyle tahmin ettikleri bir yolu seçti.

### 4. Network'teki en "ilginç" node hangisidir?

- "İlginç" kelimesinin tanımı nedir?
- İlişkiler nasıl tanımlanır?
- Network'lerde node'ları "ilginç" veya "merkezi" (**central**) olmalarına dair bazı tanımlara göre sıralamak için **centrality measures** (merkezilik ölçütleri) tanımlarız. Bunu okulun en popüler çocuğunu veya şehrin en işlek meydanını bulmaya çalışmak gibi düşün; kime göre veya neye göre popüler/işlek olduğunu belirlemek için farklı matematiksel ölçütlere ihtiyacımız var.
- Örnek sorular:
  - Bir sosyal ağda (social network) bir kişi ne kadar etkilidir (**influential**)?
  - Acil bir durumda bir yol ne kadar kritiktir?
  - Bir hastalığı tedavi etmek için hangi ilaçlar kullanılmalıdır (hangi proteinler hedeflenmeli)?

Tanıma bağlı olarak farklı node'lar daha central çıkabilir. Yani gücü Instagram takipçisine göre mi yoksa tanıdığı nüfuzlu insan sayısına göre mi ölçtüğüne bağlı olarak sistemin en kilit kişisi değişecektir. Merkezilik türleri: **(A)** betweenness centrality, **(B)** closeness centrality, **(C)** eigenvector centrality, **(D)** degree centrality, **(E)** harmonic centrality, **(F)** Katz centrality.

![Her network'te X, belirli bir ölçüte göre Y'den daha central: indegree, outdegree, betweenness, closeness](../../../NetSci/fig/w3_centrality_x_vs_y.png)

Aşağıdaki network'lerin her birinde X node'u belirli bir ölçüte (**measure**) göre Y node'undan daha yüksek centrality'ye sahiptir. Görseldeki dört ölçütün mantığını arkadaşına anlatır gibi özetleyelim:

- **indegree**: X node'una dışarıdan bir sürü ok (edge) geliyor, Y'ye ise gelmiyor. X'i herkesin gidip tavsiye ettiği o meşhur, popüler restoran gibi düşün.
- **outdegree**: X node'undan dışarıya bir sürü ok çıkıyor, Y'den çıkmıyor. X'i herkese laf yetiştiren, bilgi veya dedikodu yayan, çok konuşan kişi olarak düşünebilirsin.
- **betweenness**: X node'u iki farklı bağımsız grubu birbirine bağlayan köprü görevi görüyor. Eğer X olmasaydı bu iki grup asla iletişim kuramazdı; bu yüzden X ağın akışı için çok kilit bir rolde. Y ise grubun köşesinde kendi hâlinde takılıyor.
- **closeness**: X node'u ağın geometrik olarak tam ortasında duruyor. Bu yüzden gruptaki diğer tüm node'lara ulaşması (mesafe olarak) çok daha kısa ve kolay. Y ise zincirin en ucunda, olaylara epey uzak kalmış.

### 5. Degree centrality

Ana fikir şudur: **En çok arkadaşı olan kişi en önemlisidir.**

$$
C_D(v) = k_v
$$

Bağlantı sayısının (number of connections) en iyi centrality ölçütü olduğu durumlar:

- Senin için iyilik yapacak kişileri arıyorsan.
- Konuşabileceğin veya beraber kahve içebileceğin kişileri arıyorsan.

Bunu bir sınıftaki en sosyal öğrenci gibi düşün. Etrafında ne kadar çok kişi varsa degree'si o kadar yüksektir. Dedikodu yaymak veya birilerinden anında borç istemek için harika bir pozisyondur, ama sınıfın dışındaki diğer sınıflarla bağ kurup kurmadığını bize söylemez.

#### 5.1 Normalization (normalizasyon)

![Normalized degree centrality örneği](../../../NetSci/fig/w3_normalized_degree.png)

Farklı büyüklükteki network'leri birbiriyle kıyaslayabilmek için node'ların degree'sini alıp olası maksimum değere, yani $(N-1)$'e böleriz:

$$
C'_D(v) = \frac{k_v}{N-1}
$$

Bunu neden yaptığımızı şöyle düşün: Senin 5 tane yakın arkadaşın var diyelim. Eğer sadece 6 kişilik ufak bir köyde yaşıyorsan sen muazzam sosyal birisindir ($5/5 = 1$, yani herkesi tanıyorsun). Ama 1000 kişilik bir lisede okuyorsan 5 arkadaşın olması o kadar da büyük bir olay değildir ($5/999 \approx 0.005$). İşte bu yüzden degree değerini o ağdaki kendin hariç toplam node sayısına ($N-1$) böleriz ki ağın boyutundan bağımsız, adil bir sosyallik yüzdesi bulalım.

NetworkX'teki `degree_centrality` tam olarak bu normalize edilmiş değeri döndürür:

```python
>>> G = nx.Graph([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3)])
>>> nx.degree_centrality(G)
{0: 1.0, 1: 1.0, 2: 0.6666666666666666, 3: 0.6666666666666666}
```

> Kaynak: [degree_centrality — NetworkX documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.centrality.degree_centrality.html) — NetworkX, `networkx/algorithms/centrality/degree_alg.py` ([GitHub permalink, L28–L30](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/centrality/degree_alg.py#L28-L30))

Directed graph'ta `degree_centrality` in + out degree'yi toplar (değerler $[0, 2]$ aralığında); ayrı ayrı bakmak için `in_degree_centrality` ve `out_degree_centrality` vardır.

#### 5.2 Graph centralization (graph merkezileşmesi)

Node centrality tanımını tek bir node'dan çıkarıp tüm graph'ın geneline genişletebiliriz. Bu ölçüt, node'lar arasındaki centrality **varyasyonunu**, yani eşitsizliğini sayısallaştırır (Freeman, 1979):

$$
C_D(G) = \frac{\sum_{i=1}^{|V|} \left[ C_D(v^*) - C_D(v_i) \right]}{|V|^2 - 3|V| + 2} = \frac{\sum_{i=1}^{N} \left[ C_D(v^*) - C_D(v_i) \right]}{(N-1)(N-2)}
$$

- **Pay**: Graph'taki en yüksek centrality'ye sahip yıldız node'un ($v^*$) değeri ile diğer tüm node'ların ($v_i$) değerleri arasındaki farkların toplamı. ("Her node, centrality'si graph'taki maksimum değerden ne kadar uzak?")
- **Payda**: Aynı boyuttaki herhangi bir network'te teorik olarak görülebilecek en büyük fark toplamı; bu da $(N-1)(N-1-1) = (N-1)(N-2) = N^2 - 3N + 2$'dir (formüldeki payda bunun açılımı). Bu maksimuma **star graph**'ta ulaşılır: merkezin degree'si $N-1$, diğer $N-1$ node'un degree'si 1, toplam fark $(N-1)(N-2)$.
- Aklında tutman gereken bir nokta: herhangi bir node'un kendisiyle olan farkı 0'dır (yani $v^*$ toplamda 0 katkı yapar).
- Burada $C_D$ ham degree'dir; normalize edilmiş degree ($k/(N-1)$) kullanırsan payda $(N-2)$ olur. İkisi aynı sonucu verir.

Bunu bir ülkedeki güç dağılımı gibi düşünebilirsin. Herkesin eşit sayıda arkadaşı varsa kimse kimseden daha merkezi değildir, merkezileşme sıfırdır. Ama ortada her şeye hâkim bir kral node varsa ve diğerleri sadece ona bağlıysa, merkezileşme tavan yapar ve 1'e ulaşır.

**Example degree centralization (derece merkezileşmesi örnekleri)**

![Star graph (centralization = 1.0), iki üçgenin bir köprü node'la bağlandığı graph ve 5 node'luk path (ikisi de 0.167)](../../../NetSci/fig/w3_degree_centralization.png)

| Graph | Degree'ler | Pay | Payda $(N-1)(N-2)$ | $C_D(G)$ |
|---|---|---|---|---|
| Star, $N=6$ | 5,1,1,1,1,1 | $5\cdot 4 = 20$ | $5\cdot 4 = 20$ | **1.0** |
| İki üçgen + köprü, $N=7$ | 3,3,2,2,2,2,2 | $5\cdot 1 = 5$ | $6\cdot 5 = 30$ | **0.167** |
| Path, $N=5$ | 1,2,2,2,1 | $1+1 = 2$ | $4\cdot 3 = 12$ | **0.167** |

Gördüğün gibi her şeyin tek bir merkeze bağlı olduğu star yapısında merkezileşme en üst düzeyde (1.0). Herkesin birbirine benzer güçte olduğu diğer iki yapıda ise merkezileşme çok daha düşük (0.167).

```python
import networkx as nx

def degree_centralization(G):
    n = G.number_of_nodes()
    degs = [d for _, d in G.degree()]
    k_max = max(degs)
    return sum(k_max - d for d in degs) / ((n - 1) * (n - 2))

star = nx.star_graph(5)                                   # 6 node
bridge = nx.Graph([(0, 1), (0, 2), (1, 2), (2, 3), (3, 4), (4, 5), (4, 6), (5, 6)])
path = nx.path_graph(5)
for name, G in [("star", star), ("iki ucgen", bridge), ("path", path)]:
    print(name, round(degree_centralization(G), 3))      # 1.0, 0.167, 0.167
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı (NetworkX'te hazır bir graph centralization fonksiyonu yok).

### 6. Sadece degree'ye bakarak neyi kaçırıyoruz?

Aşağıdaki graph'larda degree, merkeziliği tam olarak yakalamada hangi açılardan yetersiz kalır?

**Brokerage not captured by degree** (degree'nin yakalayamadığı aracılık / köprü rolü): Sadece kimin ne kadar çok bağlantısı olduğuna (degree) bakarsak, gruplar arası köprü kuran o kilit isimleri gözden kaçırırız. Ortadan birbirine bağlı iki üçgeni düşünelim (yukarıdaki ikinci graph, bir tür **barbell graph**). Ortadaki köprü görevi gören node'ların degree'si sadece 2 veya 3 olabilir, ancak o köprü node'lar olmasaydı ağın iki yarısı birbirinden tamamen kopuk kalacaktı. Bunu iki farklı mahalleyi birbirine bağlayan tek bir dar köprü gibi düşün; o köprünün kendisine bağlı yol sayısı az olabilir ama mahalleleri birbirine bağlayan tek bağlantı (**brokerage**) olduğu için stratejik önemi paha biçilemezdir. Degree, bu köprü rolünün kritik değerini anlamamıza yetmez.

### 7. Betweenness centrality

**Sezgi (intuition)**: Bireylerin minimum adımda (hop) birbirine ulaşabilmesi için kaç çift insanın senin üzerinden geçmesi gerekir?

Bunu bir kargo aktarma merkezi gibi düşün. Eğer doğu ve batı yakası arasındaki tüm kargolar mecbur senin bulunduğun şehirden geçmek zorundaysa, senin betweenness centrality'n (aracılık merkeziliğin) çok yüksektir.

**Linton Freeman** (1927–2018) Amerikalı yapısalcı bir sosyologdur. Social network'ler alanındaki öncü çalışmalarıyla bilinir ve betweenness centrality'nin ilk formel ölçütünü geliştirmiştir (Freeman, 1977).

$$
C_B(v) = \sum_{s \neq v \neq t} \frac{\sigma_{st}(v)}{\sigma_{st}}
$$

- $\sigma_{st}$: $s$ ve $t$ node'larını birbirine bağlayan tüm en kısa yolların (**shortest path**) sayısı.
- $\sigma_{st}(v)$: Bu en kısa yollardan kaç tanesinin tam olarak bizim hesapladığımız $v$ node'unun üzerinden geçtiği.

Yani formül aslında şunu soruyor: Ağdaki herkes birbiriyle en kısa yoldan görüşmek istese, konuşmaların yüzde kaçı mecbur senin üzerinden ($v$) geçmek zorunda kalır?

- **Normalization**: Betweenness'ı, $v$ haricindeki node çiftlerinin sayısına bölerek normalize etmek yaygındır. Bu sayı **directed** graph'ta $(N-1)(N-2)$, **undirected** graph'ta $(N-1)(N-2)/2$'dir (sırasız çiftler). NetworkX `normalized=True` ile bunu otomatik yapar.

**One caveat! (Bir uyarı!)** Hesaplama açısından, bir graph'taki tüm node'ların betweenness ve closeness centrality'lerini bulmak, tüm node çiftleri arasındaki en kısa yolları hesaplamayı gerektirir.

- **Floyd–Warshall** algoritması ile bu $O(V^3)$ zaman alır (yani karmaşık bir ağda bilgisayarı epey yorar).
- **Sparse** graph'larda (edge sayısının nispeten az olduğu ağlarda) **Johnson** algoritması daha verimli olabilir: $O(V^2 \log V + VE)$.
- Pratikte betweenness için **Brandes algoritması** (Brandes, 2001) kullanılır: tüm çiftlerin yollarını saklamadan, her kaynaktan bir BFS (weighted ise Dijkstra) yapıp bağımlılıkları geriye doğru biriktirir. Unweighted graph'ta $O(VE)$, weighted graph'ta $O(VE + V^2\log V)$ zaman ve $O(V+E)$ bellek. NetworkX'in `betweenness_centrality`'si de budur; çok büyük ağlarda `k=` parametresiyle rastgele $k$ kaynak örnekleyip yaklaşık hesaplar.

Bunu şehirdeki tüm binalar arasındaki en kısa yolu tek tek bulmaya çalışmak gibi düşün; eğer her yer her yere bağlıysa (yoğun ağ) hesaplamak çok zordur, ama az sayıda ana yol varsa (seyrek ağ) sistemi çok daha hızlı hesaplarsın.

```python
>>> G = nx.path_graph(3)
>>> nx.betweenness_centrality(G, normalized=False, endpoints=False)
{0: 0.0, 1: 1.0, 2: 0.0}
```

> Kaynak: [betweenness_centrality — NetworkX documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.centrality.betweenness_centrality.html) — NetworkX, `networkx/algorithms/centrality/betweenness.py` ([GitHub permalink, L139–L141](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/centrality/betweenness.py#L139-L141))

Aynı dokümandaki açıklama: 3 node'luk path'te sadece 0 ile 2 arasındaki en kısa yol 1'den geçer, bu yüzden ham sayılar `{0: 0, 1: 1, 2: 0}`; normalize ederken undirected olduğu için $(n-1)(n-2)/2 = 1$'e bölünür.

#### 7.1 Örnek: degree ve betweenness farklı şeyler söyler

![Altı node'luk yoğun bir küme (A–F), D–G–H–I zinciri ve I'ya bağlı J, K, L](../../../NetSci/fig/w3_betweenness_example.png)

- **High betweenness ama low degree**: Örneğin **G** veya **H**. Çok az kişiye bağlılar (degree 2) ama iki grubu birbirine bağladıkları için stratejik önemleri, yani betweenness'ları çok yüksektir. Bunları İstanbul Boğazı'ndaki köprüler gibi düşünebilirsin.
- **Low betweenness ama high degree**: Örneğin **C**. Kendi mahallesinde çok popüler, bir sürü arkadaşı var yani degree'si yüksek; ama mahalle dışına çıkan yolların üzerinde olmadığı için (kümedeki herkes birbirine zaten doğrudan bağlı) uzak gruplar ona muhtaç değil, betweenness'ı ~0.

### 8. Closeness centrality

Bir node'un closeness centrality'si, o node ile graph'taki diğer tüm node'lar arasındaki en kısa yolların uzunluğuna dayanır: mesafeler ne kadar küçükse node o kadar central'dır. Dolayısıyla bir node ne kadar merkezi ise diğer tüm node'lara o kadar yakındır.

$$
C(x) = \frac{1}{\sum_{y} d(y, x)}
$$

- $d(y,x)$: $x$ ve $y$ node'ları arasındaki mesafe (**distance**).
- Yani $x$ node'unun diğer tüm $y$ node'larına olan uzaklıklarını toplayıp tersini alıyoruz. Uzaklıkların toplamı ne kadar küçükse, sen herkese o kadar yakınsın demektir ve closeness değerin o kadar yüksek çıkar. Bunu şehir merkezinde yaşamak gibi düşün; hastaneye, okula, markete olan toplam mesafen çok azdır, yani ağın geneline yakınsındır.

**Normalized closeness centrality**: Ağın büyüklüğünden bağımsız adil bir değer elde etmek için $N-1$ ile **çarparız** (toplam mesafe yerine *ortalama* mesafenin tersini almış oluruz):

$$
C'(x) = (N-1)\,C(x) = \frac{N-1}{\sum_{y} d(y,x)} = \frac{1}{\text{ortalama mesafe}}
$$

Böylece herkese doğrudan bağlı bir node (star merkezi) $C'=1$ alır.

```python
>>> G = nx.Graph([(0, 1), (0, 2), (0, 3), (1, 2), (1, 3)])
>>> nx.closeness_centrality(G)
{0: 1.0, 1: 1.0, 2: 0.75, 3: 0.75}
```

> Kaynak: [closeness_centrality — NetworkX documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.centrality.closeness_centrality.html) — NetworkX, `networkx/algorithms/centrality/closeness.py` ([GitHub permalink, L80–L82](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/centrality/closeness.py#L80-L82))

- NetworkX dokümanına göre fonksiyon $C(u) = (n-1)/\sum_v d(v,u)$ yani normalize hâli hesaplar. Disconnected graph'lar için Wasserman–Faust düzeltmesi (`wf_improved=True`) ile ulaşılabilen node oranıyla ölçekler. Directed graph'ta **gelen** (incoming) mesafeyi kullanır; giden mesafe için `G.reverse()` üzerinde çağır.

#### 8.1 Örnek: high degree ama low closeness

![I merkezli ağaç benzeri ağ; uçta N–O–P/Q kolu ve D–E–F–G döngüsü](../../../NetSci/fig/w3_closeness_example.png)

Hangi node görece high degree'ye sahipken low closeness'a sahiptir?

- Cevap: **O** (ve **F**). İkisinin de degree'si 3 (I hariç en yüksek degree'lerden), ama O ağın en ucundaki kolda (N–O–P/Q) duruyor; F de I'dan iki adım ötedeki döngünün dibinde. Kendi çaplarında birkaç bağlantıları var, yani degree'leri fena değil; ama ağın diğer ucundaki A, B veya K gibi node'lara ulaşmaları için epey yol kat etmeleri gerekir. NetworkX ile hesaplayınca closeness'ları ~0.35 ve ~0.33; buna karşılık degree'si yine 3 olan C, I'ya doğrudan bağlı olduğu için ~0.43 alır.
- **I** ise hem en yüksek degree'ye (8) hem en yüksek closeness'a (~0.62) sahip.

#### 8.2 Harmonic ve Katz centrality (listedeki diğer iki ölçüt)

Notta listelenen ama ayrıntısı verilmeyen iki ölçüt:

- **Harmonic centrality**: Mesafelerin toplamının tersi yerine terslerin toplamı: $H(x) = \sum_{y \neq x} \frac{1}{d(y,x)}$. Ulaşılamayan node için $1/\infty = 0$ olduğu için **disconnected** graph'larda da sorunsuz çalışır (closeness'ın zayıf noktası). NetworkX: `nx.harmonic_centrality(G)`.
- **Katz centrality** (Katz, 1953): Eigenvector centrality'ye her node'a sabit bir "bedava" puan $\beta$ ekler: $x_i = \alpha \sum_j A_{ij} x_j + \beta$. Böylece hiç gelen linki olmayan node'lar bile sıfır almaz; directed acyclic ağlarda eigenvector centrality'nin sıfıra çöküp anlamsızlaşması sorununu çözer. $\alpha < 1/\lambda_{\max}$ olmalı.

```python
>>> import math
>>> G = nx.path_graph(4)
>>> phi = (1 + math.sqrt(5)) / 2.0  # largest eigenvalue of adj matrix
>>> centrality = nx.katz_centrality(G, 1 / phi - 0.01)
>>> for n, c in sorted(centrality.items()):
...     print(f"{n} {c:.2f}")
0 0.37
1 0.60
2 0.60
3 0.37
```

> Kaynak: [katz_centrality — NetworkX documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.centrality.katz_centrality.html) — NetworkX, `networkx/algorithms/centrality/katz.py` ([GitHub permalink, L100–L110](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/centrality/katz.py#L100-L110))

### 9. PageRank algoritması

Google'ın PageRank patentine (ve Wikipedia'daki tanımına) göre: PageRank, bir web sitesinin ne kadar önemli olduğuna dair kaba bir tahmin belirlemek için bir sayfaya gelen linklerin **sayısını ve kalitesini** sayarak çalışır. Temel varsayım, daha önemli web sitelerinin diğer web sitelerinden daha fazla link alma ihtimalinin yüksek olmasıdır.

Bunu gerçek hayattaki referans sistemi gibi düşün. Sıradan 10 kişinin senin için "çok iyi birisidir" demesi fena değildir ama alanında dünyaca ünlü bir uzmanın bunu söylemesi senin değerini uçurur. Linklerin sadece sayısı değil, kimden geldiği (kalitesi) de çok etkilidir.

- PageRank, rastgele linklere tıklayan bir kişinin belirli bir sayfaya ulaşma ihtimalini temsil eden bir **probability distribution** (olasılık dağılımı) üretir (tüm sayfaların PageRank'leri toplamı 1). Yani sistem aslında şunu hesaplıyor: İnternette sörf yapıp körü körüne linklere tıklayan rastgele birinin, eninde sonunda senin web sitene düşme ihtimali yüzde kaçtır?
- **PageRank is a special form of eigenvector centrality.** Ne kadar central olduğun, komşularının ne kadar central olduğuna bağlıdır. "Bana arkadaşını söyle, sana kim olduğunu söyleyeyim" lafının network bilimindeki karşılığıdır. Etrafındaki node'lar ne kadar güçlüyse, o güç onların üzerinden sana da aktarılır.

![Weighted eigenvector centrality: C(i) = w_ji·C(j) + w_ki·C(k) + w_li·C(l)](../../../NetSci/fig/w3_eigenvector_weighted.png)

#### 9.1 Eigenvector centrality (özvektör merkeziliği)

$$
x_v = \frac{1}{\lambda} \sum_{t \in M(v)} x_t = \frac{1}{\lambda} \sum_{t \in G} a_{v,t}\, x_t \qquad \Longleftrightarrow \qquad A\mathbf{x} = \lambda \mathbf{x}
$$

- $M(v)$: $v$'nin komşuları; $a_{v,t}$: adjacency matrisinin elemanı (komşuysa 1, değilse 0; weighted ağda ağırlık — yukarıdaki figürdeki $w_{ji}$'ler gibi).
- $\lambda$: bir sabit; denklemin matris hâli $A\mathbf{x} = \lambda\mathbf{x}$ olduğu için $\lambda$ bir **eigenvalue**, $\mathbf{x}$ de bir **eigenvector**'dür.
- Centrality olarak, $A$'nın **en büyük eigenvalue'suna** ($\lambda_{\max}$) karşılık gelen eigenvector alınır. Perron–Frobenius teoremine göre connected bir graph'ta bu eigenvector'ün tüm elemanları pozitiftir, yani anlamlı bir sıralama verir.

Bu matematiksel ifade aslında sürekli devam eden bir **güç aktarım döngüsünü** anlatır. Her node sahip olduğu etki gücünü komşularıyla sürekli paylaşır ve sistem kendi içinde bir dengeye oturduğunda (power iteration yakınsadığında) ortaya çıkan eigenvector'ün elemanları, kimin gerçekten ağdaki en nüfuzlu kişi (veya sayfa) olduğunu bize matematiksel olarak gösterir.

```python
>>> G = nx.path_graph(4)
>>> centrality = nx.eigenvector_centrality(G)
>>> sorted((v, f"{c:0.2f}") for v, c in centrality.items())
[(0, '0.37'), (1, '0.60'), (2, '0.60'), (3, '0.37')]
```

> Kaynak: [eigenvector_centrality — NetworkX documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.centrality.eigenvector_centrality.html) — NetworkX, `networkx/algorithms/centrality/eigenvector.py` ([GitHub permalink, L78–L81](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/centrality/eigenvector.py#L78-L81))

#### 9.2 PageRank Web'e düzen getirir

- Sadece sana yönlendiren sayfalar (*point to you*) önemli değildir; **o sayfalara** kaç (ve ne kadar önemli) sayfanın yönlendirdiği de önemlidir ve bu zincirleme gider.
- **Recursive** (özyinelemeli) bir tanım sayesinde centrality'yi yapay olarak şişirmek (*artificially inflate*) daha zordur. Eskiden uyanıklar yüzlerce sahte site açıp asıl sitelerine link vererek Google'ı kandırmaya çalışırdı (**link farm**). Ama PageRank'te bu sahte sitelerin kendileri hiçbir güçlü siteden link almadığı için (zincirleme bir destek gelmediği için) verdikleri oy da çok düşük ağırlıklıdır; suni şişirme büyük ölçüde etkisiz kalır. (Tamamen bağışık değildir; bu yüzden arama motorları ek spam tespiti de kullanır.)

![Slashdot etkisi: büyük bir platformdan gelen tek link sayfanın önemini uçurur](../../../NetSci/fig/w3_slashdot.png)

- Eğer bir web sayfası **"slashdotted"** olursa (Slashdot gibi büyük bir platformda yayınlanıp oradan link alırsa), büyük bir dikkat kazanır: tek ama çok önemli bir kaynaktan gelen link, binlerce önemsiz linkten değerlidir.

#### 9.3 Random walker sezgisi

Bir network'teki edge'leri çok uzun bir süre boyunca takip eden bir **random walker** (rastgele yürüyüşçü), her bir node'da belirli bir oranda zaman harcayacaktır ve bu oran bir **importance** (önem) ölçütü olarak kullanılabilir.

Bunu bitmek bilmeyen enerjisi olan hayalet bir turistin sadece yolları (edge'leri) takip ederek şehir şehir dolaşması gibi düşün. Yıllar sonra bu turistin hangi şehirde (node'da) toplam ne kadar zaman geçirdiğine bakarsak, o şehirlerin haritadaki gerçek önem derecesini bulmuş oluruz. İstanbul gibi devasa hub'larda yollar kesiştiği için turist mecburen orada daha çok vakit geçirecektir. (Matematiksel olarak bu oran, random walk'ın **stationary distribution**'ıdır.)

**Saf random walk metriğiyle ilgili problem:**

![Sarhoş (drunk) walker'ın çıkışı olmayan bir bölgede hapsolması](../../../NetSci/fig/w3_drunk_walker.png)

- Sarhoş (**drunk**) kişi hapsolabilir (**trapped**) ve sonunda sürekli daireler çizerek dolaşmaya başlayabilir. Yönünü bilmeyen sarhoş bir adamı düşün. Sokağa çıkıyor ama girdiği mahalleden dışarı çıkan hiçbir yol yok. Orada kısılıp kalır ve sonsuza dek aynı üç beş sokak arasında dönüp durur. Bu durum algoritmanın kafasını karıştırır ve o mahallenin puanını yapay olarak tavana vurdurur (directed graph'ta çıkışı olmayan bir grup node, yani bir **spider trap**; hiç çıkan linki olmayan tek sayfa ise **dangling node**).
- **Çözüm**: Sarhoşun belirli bir olasılıkla ışınlanmasına (**teleport**) izin verilir.
- Örneğin rastgele sörf yapan bir kullanıcı (websurfer) bir süre linkleri takip eder, ancak belirli bir olasılıkla "rastgele" bir sayfaya ışınlanır (bunun için favorilere eklenmiş bir sayfayı, bookmarked page, kullanabilir veya baştan başlamak için bir arama motorunu kullanabilir). İnternette gezinirken bir Wikipedia sayfasından diğerine tıklıyorsun ama bir süre sonra sıkılıp adres çubuğuna doğrudan "youtube.com" yazıyorsun. İşte bu adres yazma veya favorilere tıklama anı, senin o kısır döngüden kurtulup ağın başka bir köşesine ışınlandığın andır.

#### 9.4 PageRank formülü

$$
PR(p_i) = \frac{1-d}{N} + d \sum_{p_j \in M(p_i)} \frac{PR(p_j)}{L(p_j)}
$$

- **$d$: damping factor** (sönümleme faktörü). Sörfçünün tıklamaya devam etme olasılığıdır (genelde $d = 0.85$). Geriye kalan $1-d = 0.15$'lik kısım ise az önce bahsettiğimiz rastgele ışınlanma (teleport) ihtimalidir; teleport $N$ sayfaya eşit dağıldığı için $(1-d)/N$.
- **$M(p_i)$**: $p_i$'ye link veren sayfalar kümesi.
- **$L(p_j)$: number of outbound links** (dışarı çıkan bağlantı sayısı, out-degree). Formülün sağ tarafındaki $PR/L$ bölmesi bize şunu anlatır: Bir sayfanın sana verdiği referans puanı, o sayfanın kaç farklı yere link verdiğine bölünerek sana ulaşır. Yani devasa bir haber sitesi sana link verirse bu harikadır, ama eğer o haber sitesi aynı sayfada senin gibi 500 kişiye daha link veriyorsa o büyük referans gücü 500'e bölünür ve sana sadece küçük bir dilim düşer.
- Dangling node'lar ($L(p_j) = 0$) için pratikte o sayfanın puanı tüm sayfalara eşit dağıtılır (NetworkX'te `dangling` parametresi).

![Aynı network'te eigenvector centrality (sol) ve PageRank (sağ): node boyutu = centrality](../../../NetSci/fig/w3_eigenvector_vs_pagerank.png)

Figürdeki fark: eigenvector centrality'de güçlü bir node'un komşuları da (kendi degree'leri düşük olsa bile) büyük görünür; PageRank'te ise bir node'un oyu out-degree'sine bölündüğü için çok bağlantılı bir hub'ın komşusu olmak tek başına o kadar puan getirmez, puan daha dengeli dağılır.

NetworkX'te (`alpha` = damping factor $d$):

```python
>>> G = nx.DiGraph(nx.path_graph(4))
>>> pr = nx.pagerank(G, alpha=0.9)
```

> Kaynak: [pagerank — NetworkX documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.link_analysis.pagerank_alg.pagerank.html) — NetworkX, `networkx/algorithms/link_analysis/pagerank_alg.py` ([GitHub permalink, L77–L78](https://github.com/networkx/networkx/blob/09a2bf00d4a8f1c1fc468751acce84eeafd60a83/networkx/algorithms/link_analysis/pagerank_alg.py#L77-L78))

Formülü elle power iteration ile uygulamak (dokümandaki sonuçla karşılaştırmak için):

```python
import networkx as nx

def pagerank_power(G, d=0.85, iters=100, tol=1e-10):
    N = G.number_of_nodes()
    pr = {v: 1 / N for v in G}
    for _ in range(iters):
        dangling = sum(pr[v] for v in G if G.out_degree(v) == 0)
        new = {}
        for v in G:
            incoming = sum(pr[u] / G.out_degree(u) for u in G.predecessors(v))
            new[v] = (1 - d) / N + d * (incoming + dangling / N)
        if sum(abs(new[v] - pr[v]) for v in G) < tol:
            break
        pr = new
    return new

G = nx.DiGraph([(1, 2), (1, 3), (2, 3), (3, 1), (4, 3)])
print(pagerank_power(G))
print(nx.pagerank(G, alpha=0.85))   # aynı değerler
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

### Özet tablo: hangi centrality ne ölçer?

| Ölçüt | Soru | Formül (özet) | NetworkX |
|---|---|---|---|
| Degree | Kaç arkadaşın var? | $k_v/(N-1)$ | `degree_centrality` |
| Betweenness | En kısa yolların kaçı senden geçiyor? | $\sum \sigma_{st}(v)/\sigma_{st}$ | `betweenness_centrality` |
| Closeness | Herkese ortalama ne kadar yakınsın? | $(N-1)/\sum_y d(y,x)$ | `closeness_centrality` |
| Harmonic | Closeness, ama disconnected'da da çalışır | $\sum_y 1/d(y,x)$ | `harmonic_centrality` |
| Eigenvector | Arkadaşların ne kadar önemli? | $A\mathbf{x} = \lambda_{\max}\mathbf{x}$ | `eigenvector_centrality` |
| Katz | Eigenvector + herkese taban puan | $\mathbf{x} = \alpha A\mathbf{x} + \beta$ | `katz_centrality` |
| PageRank | Rastgele sörfçü ne sıklıkla burada? | $\frac{1-d}{N} + d\sum PR_j/L_j$ | `pagerank` |

### Sık yapılan hatalar / sınav tuzakları

- **$G(N,L)$ vs $G(N,p)$**: İlkinde link sayısı **sabit**, ikincisinde **rastgele** (binomial). NetworkX: `gnm_random_graph` vs `gnp_random_graph` (= `erdos_renyi_graph`).
- **Binomial genişliği**: $\sigma_k^2 = p(1-p)(N-1)$ varyanstır; standart sapma bunun kareköküdür. Poisson'da $\sigma_k = \sqrt{\langle k\rangle}$.
- **Poisson yaklaşımının şartı**: büyük $N$ **ve** $\langle k\rangle \ll N$ (küçük $p$).
- **Geometrik seri merkezi**: Merkezdeki node $d=0$'dadır; $d=1$'de $\langle k\rangle$ node vardır. Toplam $1 + \langle k\rangle + \dots$ ifadesindeki "1" merkezin kendisidir.
- **Small world**: "küçük" = $\langle d\rangle \propto \ln N$ (logaritmik), sabit değil.
- **3.28 vs 6 vs 4.74**: 3.28 random-graph teorisi; ~6 Milgram'ın aracı sayısına dayalı adım sayısı; 4.74 (dünya) / 4.3 (ABD) Facebook'taki ortalama mesafe.
- **Betweenness normalizasyonu**: undirected'ta $(N-1)(N-2)/2$, directed'ta $(N-1)(N-2)$.
- **Closeness normalizasyonu**: $N-1$ ile **çarpılır** (bölünmez); sonuç ortalama mesafenin tersidir. Disconnected graph'ta klasik closeness bozulur; harmonic kullan.
- **Centralization paydası**: $(N-1)(N-2)$ (ham degree ile); star graph = 1.
- **Eigenvector centrality**: Centrality değerleri eigenvalue değil, en büyük eigenvalue'ya ait **eigenvector**'ün elemanlarıdır. Directed acyclic graph'ta sıfıra çöker; Katz veya PageRank kullan.
- **PageRank'te $d$**: $d$ link takip etme olasılığı (0.85), $1-d$ teleport olasılığı. NetworkX'te parametrenin adı `alpha`.
- **Floyd–Warshall $O(V^3)$** vs **Brandes $O(VE)$**: Betweenness için Floyd–Warshall'a gerek yok.

### Endüstride

- **Null model olarak random graph**: Bir ağdaki clustering, motif sayısı veya community yapısının "anlamlı" olup olmadığını aynı $N, L$'ye (veya aynı degree dizisine, bkz. configuration model) sahip rastgele ağlarla kıyaslayarak test ederiz. NetworkX: `gnm_random_graph`, `random_reference`.
- **PageRank** arama motorlarının ilk büyük fikriydi; bugün **Personalized PageRank** öneri sistemlerinde (Twitter'ın "Who to Follow"/WTF, Pinterest'in Pixie'si), fraud detection'da (dolandırıcı hesaplara yakınlık) ve knowledge graph'larda kullanılır. Büyük ölçekte Spark GraphFrames (`pageRank`), Neo4j Graph Data Science (`gds.pageRank`), igraph veya NetworKit tercih edilir.
- **Betweenness** ağdaki darboğazları bulur: altyapı ağlarında kritik router/köprü, organizasyon ağında "broker" çalışan, tedarik zincirinde tek noktalı arıza. Büyük graph'larda yaklaşık (örneklemeli) betweenness kullanılır (`k=` parametresi).
- **Degree/closeness** sosyal ağ analitiğinde influencer seçimi ve bilgi yayma (Week 10) için ilk bakılan metriklerdir.
- **Data engineering**: Centrality skorları genelde batch job olarak (Spark/NetworKit) hesaplanır ve feature store'a node feature'ı olarak yazılır; downstream ML modelleri (churn, fraud) bunları kullanır.

### Kaynaklar

- Barabási, A.-L. (2016). *Network Science*, Chapter 3: Random Networks. Cambridge University Press. Açık erişim: <http://networksciencebook.com/chapter/3>
- Erdős, P., & Rényi, A. (1959). On random graphs I. *Publicationes Mathematicae Debrecen*, 6, 290–297.
- Gilbert, E. N. (1959). Random graphs. *The Annals of Mathematical Statistics*, 30(4), 1141–1144. <https://doi.org/10.1214/aoms/1177706098>
- Milgram, S. (1967). The small world problem. *Psychology Today*, 1(1), 61–67.
- Travers, J., & Milgram, S. (1969). An experimental study of the small world problem. *Sociometry*, 32(4), 425–443. <https://doi.org/10.2307/2786545>
- Backstrom, L., Boldi, P., Rosa, M., Ugander, J., & Vigna, S. (2012). Four degrees of separation. *WebSci 2012*. arXiv: <https://arxiv.org/abs/1111.4570>
- Kleinberg, J. (2000). Navigation in a small world. *Nature*, 406, 845. <https://doi.org/10.1038/35022643>
- Freeman, L. C. (1977). A set of measures of centrality based on betweenness. *Sociometry*, 40(1), 35–41. <https://doi.org/10.2307/3033543>
- Freeman, L. C. (1979). Centrality in social networks: Conceptual clarification. *Social Networks*, 1(3), 215–239. <https://doi.org/10.1016/0378-8733(78)90021-7>
- Brandes, U. (2001). A faster algorithm for betweenness centrality. *Journal of Mathematical Sociology*, 25(2), 163–177. <https://doi.org/10.1080/0022250X.2001.9990249>
- Katz, L. (1953). A new status index derived from sociometric analysis. *Psychometrika*, 18(1), 39–43. <https://doi.org/10.1007/BF02289026>
- Brin, S., & Page, L. (1998). The anatomy of a large-scale hypertextual Web search engine. *Computer Networks and ISDN Systems*, 30(1–7), 107–117. Açık erişim (Stanford CS224W okuma listesi): <https://snap.stanford.edu/class/cs224w-readings/Brin98Anatomy.pdf>
- Page, L., Brin, S., Motwani, R., & Winograd, T. (1999). The PageRank citation ranking: Bringing order to the Web. Stanford InfoLab Technical Report. <http://ilpubs.stanford.edu:8090/422/>
- Newman, M. E. J. (2018). *Networks* (2nd ed.), Chapter 7: Measures and metrics. Oxford University Press.
- NetworkX documentation — Centrality: <https://networkx.org/documentation/stable/reference/algorithms/centrality.html>
