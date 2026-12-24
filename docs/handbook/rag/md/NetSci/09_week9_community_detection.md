---
course: NetSci
course_title: "Network Science (CS 414)"
title: "Week 9 — Community Detection"
language: tr
source: NetSci/09_week9_community_detection.md
covers:
  - "**Community** nedir: içeride yoğun (cohesion), dışarıya seyrek (separation) bağlı node grupları; clustering ile ilişkisi, Zachary Karate Club, micro / meso / macro ölçek ve community'lerin dayandığı hipotezler (H1–H5)."
  - "Community'yi sayıyla tarif etmek: internal / external degree, clique, strong ve weak community; neden brute-force olmaz (graph bisection, Stirling, Bell number) ve Kernighan–Lin."
  - "**Hierarchical clustering**: agglomerative (Ravasz algoritması, topological overlap, linkage türleri, dendrogram) ve divisive (Girvan–Newman, link betweenness); dendrogram'ı nerede keseceğimiz sorusu ve ağlardaki hierarchy (hierarchical model, $C(k)\\sim k^{-1}$)."
  - "**Modularity**: formülü, null model'den türetilişi, örnek partition'lar, greedy algoritma (Newman 2004), Louvain ve **resolution limit**."
  - "**Infomap / map equation**: random walker'ın yolunu en kısa şekilde tarif ederek community bulmak."
  - "Overlapping community'ler (link communities), algoritma ailesinin haritası (\"Who will cluster the clusterers?\") ve tüm algoritmaların complexity karşılaştırması."
sections:
  - {line: 47, title: "Community nedir?"}
  - {line: 113, title: "Community'lerin dayandığı hipotezler (H1–H5)"}
  - {line: 127, title: "Basics of Communities: community'yi sayıyla tarif etmek"}
  - {line: 186, title: "Kaç farklı partition var? Neden brute-force olmaz"}
  - {line: 325, title: "Hierarchical Clustering"}
  - {line: 623, title: "Hierarchy in networks: hierarchical model"}
  - {line: 684, title: "Modularity"}
  - {line: 830, title: "Modularity tabanlı community bulma: greedy algoritma (Newman 2004)"}
  - {line: 873, title: "Louvain algoritması"}
  - {line: 968, title: "Limits of Modularity: resolution limit"}
  - {line: 1059, title: "Infomap ve map equation"}
  - {line: 1142, title: "Overlapping communities: link communities"}
  - {line: 1160, title: "Who will cluster the clusterers?"}
  - {line: 1186, title: "Algoritmaların karşılaştırması"}
  - {line: 1201, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 1222, title: "Endüstride"}
  - {line: 1245, title: "Kaynaklar"}
---

## Week 9 — Community Detection

**Bu bölümde:**

- **Community** nedir: içeride yoğun (cohesion), dışarıya seyrek (separation) bağlı node grupları; clustering ile ilişkisi, Zachary Karate Club, micro / meso / macro ölçek ve community'lerin dayandığı hipotezler (H1–H5).
- Community'yi sayıyla tarif etmek: internal / external degree, clique, strong ve weak community; neden brute-force olmaz (graph bisection, Stirling, Bell number) ve Kernighan–Lin.
- **Hierarchical clustering**: agglomerative (Ravasz algoritması, topological overlap, linkage türleri, dendrogram) ve divisive (Girvan–Newman, link betweenness); dendrogram'ı nerede keseceğimiz sorusu ve ağlardaki hierarchy (hierarchical model, $C(k)\sim k^{-1}$).
- **Modularity**: formülü, null model'den türetilişi, örnek partition'lar, greedy algoritma (Newman 2004), Louvain ve **resolution limit**.
- **Infomap / map equation**: random walker'ın yolunu en kısa şekilde tarif ederek community bulmak.
- Overlapping community'ler (link communities), algoritma ailesinin haritası ("Who will cluster the clusterers?") ve tüm algoritmaların complexity karşılaştırması.

Bu haftanın ana kaynağı Barabási'nin *Network Science* kitabının 9. bölümü (Communities); slaytlardaki "Section 3 / Section 4" etiketleri o bölümün alt başlıklarına karşılık geliyor. Louvain ve modularity'nin "first principle" türetimi ile resolution limit örnekleri Vincent Traag'ın sunumundan, Infomap görselleri mapequation.org'dan alınmış.

### Community nedir?

Complex network'lerin altında çoğu zaman bir **organizasyon yapısı** yatar. **Community** (diğer adlarıyla **cluster** ya da **module**), bu yapının görünen hâlidir: bir grup node'un kendi içindeki link yoğunluğu ile ağın geri kalanına olan bağlantısı arasındaki *farktan* doğar.

İyi bir community'nin iki özelliği vardır:

- **High cohesion (yüksek iç bağlılık):** Node'ları bir arada tutan çok sayıda internal link vardır.
- **High separation (yüksek ayrışma):** Farklı community'ler arasındaki link'ler daha seyrektir.

Bunu şöyle düşün: Bir üniversite kampüsündeki öğrenci kulüpleri. Satranç kulübündeki herkes birbirini tanır, sürekli beraber takılır (cohesion). Satranç kulübüyle dağcılık kulübü arasında ise sadece birkaç ortak üye ya da arkadaşlık vardır (separation). Kampüsün arkadaşlık ağına yukarıdan baktığında kulüpleri kimse sana söylemese bile, bu "içeride sıkı, dışarıya gevşek" kümeleri gözünle seçebilirsin. Community detection tam olarak bunu yapan algoritmaların adıdır.

**Community detection**, bu yapıları bulmaya yarayan **unsupervised** bir yaklaşımdır. Yani elimizde "şu node şu gruba ait" diyen bir etiket (label) yoktur; algoritma sadece ağın wiring diagram'ına (kim kime bağlı) bakarak grupları kendisi çıkarır.

#### Community detection, clustering'in özel bir hâlidir

Slayttaki küçük şema şu zinciri gösteriyor: **adjacency matrix** (siyah-beyaz, 0/1) → **similarity matrix** (gri tonlu, node çiftlerinin ne kadar benzediği) → ağırlıklı bir graph ve onun üzerindeki gruplar.

- Klasik clustering'de (k-means, hierarchical clustering vb.) elimizde veri noktaları ve aralarındaki *benzerlik / mesafe* vardır; benzer olanları aynı kümeye koyarız.
- Community detection'da ise elimizde sadece link'ler vardır. Benzerliği adjacency matrix'ten kendimiz türetmek zorundayız (örneğin "kaç ortak komşumuz var?"). Benzerliği tanımladıktan sonra iş, bildiğimiz clustering problemine döner.

Bunu şöyle düşün: Clustering, insanları boylarına ve kilolarına göre gruplamaktır; community detection ise insanların boyunu kilosunu hiç bilmeden, sadece "kim kiminle çay içiyor" listesine bakarak grupları bulmaktır.

#### Zachary's Karate Club

Community detection'ın "Hello World"ü bu veri setidir (Zachary, 1977).

- Sosyolog Wayne Zachary, 1970'lerde bir üniversite karate kulübünün **34 üyesini** gözlemledi ve kulüp *dışında* da düzenli görüşen üyeler arasındaki **78 link**'i kaydetti.
- Gözlem sürerken kulübün **başkanı** ile **eğitmeni** (verideki adıyla "Mr. Hi") arasında bir anlaşmazlık çıktı ve kulüp ikiye bölündü: üyelerin yaklaşık yarısı eğitmenin peşinden gidip yeni bir kulüp kurdu, diğer yarısı başkanla kaldı.
- Bu bölünme bize nadir bulunan bir şey verir: **ground truth**. Yani "gerçek community'ler" bellidir. Bu yüzden algoritmalar, bölünmeden *önceki* ağa bakarak bu iki grubu doğru tahmin edebiliyor mu diye test edilir.

![Zachary's Karate Club: kareler ve daireler bölünmeden sonraki iki grubu, kesikli çizgi ayrımı gösterir](../../../NetSci/fig/w9_karate_club.png)

Bunu şöyle düşün: Bir arkadaş grubunda iki kişi küsüyor ve herkes "kimin tarafını" tutacağına karar vermek zorunda kalıyor. Kim kimin tarafına geçer? Büyük ihtimalle zaten daha çok vakit geçirdiği kişinin. Yani kavga, ağda zaten var olan ama görünmeyen fay hattını ortaya çıkarır.

NetworkX bu ağı hazır verir; her node'un hangi tarafa geçtiği `club` attribute'unda tutulur:

```python
>>> G = nx.karate_club_graph()
>>> G.nodes[5]["club"]
'Mr. Hi'
>>> G.nodes[9]["club"]
'Officer'
```

> Kaynak: [karate_club_graph — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/generated/networkx.generators.social.karate_club_graph.html) — NetworkX 3.7, Examples bölümü

**Karate Club Club.** Bu veri seti o kadar çok kullanılıyor ki network science camiasında bir şaka geleneği doğmuş: *Zachary's Karate Club Club* (Est. 2013). Kuralı şu: Bir network konferansında Zachary'nin karate kulübünü örnek olarak kullanan **ilk** konuşmacı kulübe kabul edilir ve kupayı (iki karatecili altın kupa) bir sonraki konferansa kadar taşır. Yani ödül başarıya değil, sadece katılıma verilir (https://networkkarate.tumblr.com/).

#### Gerçek ağlarda community: biyolojik örnek

Slayttaki siyah zeminli büyük figür bir hücrenin fonksiyonel ağını gösteriyor: node'lar genler, renkli kümeler ise aynı biyolojik işi yapan gen grupları (Ribosome & translation, Mitochondria, Peroxisome, RNA processing, Chromatin & transcription, Secretion & vesicle transport, Protein folding & glycosylation, DNA replication & repair, Mitosis & chromosome segregation, Nuclear-cytoplasmic transport, Cell polarity & morphogenesis, Metabolism & amino acid biosynthesis ...).

Buradaki mesaj: Community'ler sadece sosyal ağlara özgü değildir. Biyolojide aynı fonksiyonu gören moleküller ağda da aynı community'ye düşer; yani **yapı (structure) fonksiyonu (function) ele verir**. Ağın topolojisinden bulduğun community, bilinen biyolojik sınıflandırmayla örtüşüyorsa algoritman anlamlı bir şey bulmuş demektir.

#### Hangi ölçekte bakıyoruz? Micro, meso, macro

| Ölçek | Neye bakarız | Tipik ölçüler |
|---|---|---|
| **Microscopic** | Tek tek node'lar ve link'ler | degree, clustering coefficient, centrality |
| **Mesoscopic** | Node grupları | community'ler, motif'ler, core-periphery |
| **Macroscopic** | Ağın tamamı | degree distribution, average path length, diameter |

Community detection **mesoscopic** ölçekle ilgilenir: tek tek bireylerle (micro) dünya çapındaki Facebook haritası (macro) arasındaki "orta kat".

Bunu şöyle düşün: Bir ülkeyi incelerken tek tek vatandaşlara bakmak micro, ülkenin toplam nüfusuna ve GSYH'sine bakmak macro'dur. Şehirler, mahalleler, meslek grupları ise meso'dur. Ülkenin nasıl işlediğini anlamak istiyorsan çoğu zaman en bilgilendirici kat burasıdır.

### Community'lerin dayandığı hipotezler (H1–H5)

Community detection'ın tek bir "doğru" tanımı yoktur; onun yerine birkaç makul varsayıma dayanır. Slayt bunları beş madde olarak veriyor:

- **H1 — Uniqueness hypothesis:** Bir ağın community yapısı, wiring diagram'ında *tek bir şekilde* kodlanmıştır. Yani ortada bulunmayı bekleyen bir ground truth vardır ve bunu sadece link'lere bakarak bulabiliriz.
- **H2 — Connectedness hypothesis:** Bir community, **connected** bir subgraph'tır. Aynı community'nin her üyesine, yine o community'nin üyeleri üzerinden ulaşabilmelisin. Birbirine hiç yolu olmayan iki ada aynı community olamaz.
- **H3 — Density hypothesis:** Community'ler ağın **lokal olarak yoğun** bölgelerine karşılık gelir. Bir node'un kendi community'sindekilerle link kurma ihtimali, dışarıdakilerle kurma ihtimalinden yüksektir.
- **H4 — Random hypothesis:** Rastgele bağlanmış (randomly wired) ağlarda community yapısı **beklenmez**. Çünkü random bir ağda link'ler her yere eşit olasılıkla dağılır; sistematik bir "yoğun bölge" oluşmaz. Bu hipotez modularity'nin temelidir: Bir grubun gerçekten community olup olmadığını, random bir ağda beklenen yoğunlukla kıyaslayarak anlarız.
- **H5 — Maximal modularity hypothesis:** Bir ağ için **modularity'si ($M$) en yüksek** olan partition, en iyi community yapısını verir.

Not: Barabási'nin kitabında aynı fikirler dört hipotez olarak geçer (H1 Fundamental, H2 Connectedness and Density, H3 Random, H4 Maximal Modularity). Slayt, kitaptaki H2'yi ikiye bölüp (connectedness ve density) beş hipotez olarak numaralandırmış; içerik aynıdır.

Bunu şöyle düşün: H1 "bir hazine var" der, H2 ve H3 hazinenin neye benzediğini tarif eder ("tek parça ve yoğun"), H4 "çölde rastgele kum yığınına hazine deme" der, H5 ise elimize bir dedektör verir ("en çok öten yer hazinedir"). Dedektörün (modularity) kusurlarını bölümün sonunda göreceğiz.

### Basics of Communities: community'yi sayıyla tarif etmek

#### Cliques as communities

İlk akla gelen tanım: "Community, herkesin herkesi tanıdığı gruptur." Graph theory'de bunun adı **clique**'tir: **$k$ node'lu complete subgraph** (üçgen bir 3-clique, dört node'un altı link'le tam bağlı hâli bir 4-clique ...).

Ama clique, community tanımı olarak fazla katıdır:

- **Üçgenler sık, büyük clique'ler nadirdir.** Gerçek ağlarda 3-clique'ten bol bir şey yoktur ama 10 kişilik tam bağlı bir grup bulmak çok zordur.
- **Community'ler complete subgraph olmak zorunda değildir.** Aynı community'deki birçok node birbirine doğrudan bağlı değildir. 200 kişilik bir bölümde herkes herkesi tanımaz ama yine de aynı community'dir.
- **Clique bulmak pahalıdır.** Bir ağdaki clique'leri (özellikle en büyük clique'i) bulmak **NP-complete** sınıfında bir problemdir. Slayttaki küçük figür bunu gösteriyor: sadece birkaç node'luk bir ağda bile 4-clique'i (kırmızı) bulmak için onlarca aday alt kümeyi tek tek denemek gerekiyor.

Bunu şöyle düşün: "Arkadaş grubu = herkesin herkesle tek tek yakın arkadaş olduğu grup" dersen, sınıftaki 40 kişiden belki 4 kişilik bir grup çıkar. Hâlbuki sınıfın kendisi de bir topluluktur. Tanımı gevşetmemiz lazım.

#### Internal ve external degree

$N_C$ node'dan oluşan connected bir subgraph $C$ düşünelim. $C$'nin içindeki bir $i$ node'unun degree'sini ikiye ayırırız:

$$k_i = k_i^{int} + k_i^{ext}$$

- **Internal degree** $k_i^{int}$: $i$'nin, **aynı community** $C$ içindeki node'lara giden link sayısı.
- **External degree** $k_i^{ext}$: $i$'nin, **ağın geri kalanına** giden link sayısı.

İki uç durum:

- $k_i^{ext}=0$ ise: $i$'nin bütün komşuları $C$'nin içindedir; $C$, $i$ için iyi bir community'dir.
- $k_i^{int}=0$ ise: $i$'nin bütün komşuları başka community'lerdedir; $i$ başka bir community'ye atanmalıdır.

Slayttaki örnekte turuncu community'deki bir node için $k_i^{int}=3$ ve $k_i^{ext}=1$: üç komşusu kendi grubunda, bir komşusu dışarıda.

Bunu şöyle düşün: Telefon rehberindeki kişileri "aynı şirketten olanlar" (internal) ve "şirket dışından olanlar" (external) diye ayırıyorsun. Rehberinin tamamı şirket dışıysa, muhtemelen yanlış şirkette çalışıyorsun.

#### Strong ve weak community

Clique'ten daha gevşek iki tanım:

- **Strong community:** $C$'deki **her bir** node'un community içine giden link'i, dışarıya giden link'inden fazladır:

$$k_i^{int}(C) > k_i^{ext}(C) \quad \text{her } i \in C \text{ için}$$

- **Weak community:** Node'lara tek tek bakmayız; $C$'nin **toplam** internal degree'si, toplam external degree'sinden büyük olsun yeter:

$$\sum_{i \in C} k_i^{int}(C) > \sum_{i \in C} k_i^{ext}(C)$$

Slayt ikinci formülde $k^{in}$ ve $k^{out}$ yazıyor; bunlar directed ağlardaki in-degree / out-degree değil, yukarıdaki internal / external degree'nin aynısıdır.

![Aynı ağ üzerinde üç tanım: (a) clique (turuncu), (b) strong community (mor), (c) weak community (yeşil)](../../../NetSci/fig/w9_clique_strong_weak.png)

| Tanım | Koşul | Katılık |
|---|---|---|
| **Clique** | Herkes herkese bağlı (complete subgraph) | En katı |
| **Strong community** | *Her* node için $k_i^{int} > k_i^{ext}$ | Orta |
| **Weak community** | *Toplamda* $\sum k_i^{int} > \sum k_i^{ext}$ | En gevşek |

- Her clique bir strong community olmak zorunda değildir (üyelerinin dışarıya çok link'i olabilir), ama her strong community aynı zamanda weak community'dir: koşul her node için sağlanıyorsa toplamı için de sağlanır.
- Figürde (c)'deki yeşil grupta alttaki node'un içeriye 2, dışarıya 2 link'i var; tek başına strong koşulunu bozuyor ama grubun toplamı hâlâ içeride ağır bastığı için weak community oluyor.

Bunu şöyle düşün: Strong community "sınıftaki *herkes* notunun yarısından fazlasını bu dersten alıyor" demek; weak community ise "sınıfın *ortalaması* geçer not" demek. Birkaç kişi kalsa bile ortalama kurtarabilir.

### Kaç farklı partition var? Neden brute-force olmaz

#### Graph bisection ve Stirling yaklaşımı

En basit soruyla başlayalım: Bir ağı **iki** community'ye kaç farklı şekilde bölebiliriz?

**Graph bisection:** Ağı, birbiriyle kesişmeyen (non-overlapping) iki **eşit** subgraph'a böl; öyle ki iki grup arasındaki link sayısı (**cut size**) minimum olsun.

Brute-force yaklaşım: Bütün olası bölmeleri dene, cut size'ı en küçük olanı seç. Peki kaç tane bölme var? $N$ node'u $n_1$ ve $n_2$ büyüklüğünde iki gruba ayırmanın yolu sayısı:

$$\frac{N!}{n_1!\,n_2!}$$

Faktöriyeller büyük $N$ için hesaplanamaz hâle gelir; bu yüzden **Stirling yaklaşımını** kullanırız:

$$n! \simeq \sqrt{2\pi n}\left(\frac{n}{e}\right)^{n}$$

Yerine koyarsak:

$$\frac{N!}{n_1!\,n_2!} \simeq \frac{\sqrt{2\pi N}\,(N/e)^{N}}{\sqrt{2\pi n_1}\,(n_1/e)^{n_1}\;\sqrt{2\pi n_2}\,(n_2/e)^{n_2}} \sim \frac{N^{N+1/2}}{n_1^{\,n_1+1/2}\; n_2^{\,n_2+1/2}}$$

- $n_1+n_2=N$ olduğu için $e$'li terimler sadeleşir: $e^{-N}/(e^{-n_1}e^{-n_2})=1$.
- Son adımda ($\sim$) sabit çarpan $1/\sqrt{2\pi}$ atılmıştır; bizi ilgilendiren büyüme hızıdır.

Eşit bölme için $n_1=n_2=N/2$ koyarsak:

$$\frac{N^{N+1/2}}{\left(N/2\right)^{N+1}} = \frac{2^{N+1}}{\sqrt{N}} = e^{(N+1)\ln 2-\frac{1}{2}\ln N}$$

Sonuç: Bisection sayısı $N$ ile **üstel (exponential)** büyür. Sayılarla:

| $N$ | Bisection sayısı | Süre (bilgisayar $N=10$ durumunu 1 ms'de bitiriyorsa) |
|---|---|---|
| 10 | $\binom{10}{5}=252$ | 1 milisaniye |
| 100 | $\binom{100}{50}\approx 10^{29}$ | yaklaşık $10^{16}$ yıl |

Evrenin yaşı yaklaşık $1.4\times10^{10}$ yıl. Yani sadece 100 node'luk bir ağı ikiye bölmenin en iyi yolunu deneyerek bulmak, evrenin yaşının bir milyon katı kadar sürer.

Bunu şöyle düşün: 10 kişilik bir sınıfı iki halı saha takımına ayırmanın 252 yolu var; hepsini deneyebilirsin. 100 kişilik bir okulu iki takıma ayırmak istediğinde ise seçenek sayısı öyle bir patlar ki, her saniye bir milyar kombinasyon denesen bile iş bitmez. Bu yüzden community detection'da hep **heuristic** (akıllı kestirme) algoritmalar kullanırız.

Küçük sayıları kendin doğrulayabilirsin:

```python
from math import comb

print(comb(10, 5))             # 252
print(f"{comb(100, 50):.2e}")  # 1.01e+29
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

#### Graph partitioning'in tarihi: Kernighan–Lin algoritması

Graph bisection'ın kökeni community detection değil, **çip tasarımıdır**: milyarlarca transistörü bir çipe, aralarındaki kablolar mümkün olduğunca az kesişecek şekilde yerleştirmek gerekir. Bu problem için 1970'te Bell Labs'te önerilen klasik heuristic **Kernighan–Lin** algoritmasıdır:

1. Ağı **önceden belirlenmiş büyüklükte** iki gruba (rastgele) böl. Bu bölmeye **cut** denir.
2. Biri bir gruptan, diğeri öbür gruptan olmak üzere her node **çiftini** incele. Yer değiştirdiklerinde (swap) **cut size'ı** (iki grup arasındaki link sayısı) en çok azaltan çifti bul.
3. O çifti **swap et**.
4. Eğer cut size'ı azaltan hiçbir çift yoksa, cut size'ı **en az artıran** çifti swap et (lokal minimuma takılmamak için).
5. Her node **bir kez** yer değiştirene kadar devam et; süreç boyunca görülen en iyi cut'ı sakla.

Slayttaki figürde üstte yeşil ve mor gruplar arasında dört link var; işaretli iki node swap edilince altta cut size ikiye düşüyor.

Bunu şöyle düşün: Düğünde iki masaya misafir yerleştiriyorsun ve masalar arası "bağırarak konuşmayı" azaltmak istiyorsun. Her seferinde "şu masadan Ayşe ile bu masadan Mehmet yer değiştirse karşı masayla konuşan kişi sayısı en çok azalır" diyerek ikili değiş tokuş yapıyorsun.

Kısıtları:

- Grup **sayısını** (iki) ve **büyüklüklerini** baştan vermen gerekir. Community detection'da ise ne kaç community olduğunu ne de büyüklüklerini biliriz.
- Başlangıç bölmesine bağlıdır; farklı başlangıçlar farklı sonuçlar verebilir.

NetworkX'te fonksiyonun imzası `kernighan_lin_bisection(G, partition=None, max_iter=10, weight='weight', seed=None)` şeklindedir ve iki node kümesi döndürür:

```python
import networkx as nx

G = nx.karate_club_graph()
A, B = nx.community.kernighan_lin_bisection(G, seed=42)
print(len(A), len(B))            # iki esit buyuklukte grup
print(nx.cut_size(G, A, B))      # iki grup arasindaki link sayisi
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. Fonksiyon imzası [kernighan_lin_bisection — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.bipartitions.kernighan_lin_bisection.html) sayfasından alınmıştır (sayfada hazır bir Examples bölümü yok).

#### Community sayısı bilinmiyorsa: partition ve Bell number

Graph partitioning ile community detection arasındaki temel fark:

| | Graph partitioning | Community detection |
|---|---|---|
| Grup sayısı | Önceden verilir | **Bilinmiyor** |
| Grup büyüklükleri | Önceden verilir | **Bilinmiyor** |
| Amaç | Cut size'ı minimize et | Ağın doğal gruplarını bul |

**Partition:** Bir ağın node'larını, **her node tam olarak bir gruba ait olacak şekilde** gruplara bölmek. Grup sayısı serbesttir.

$N$ node'un olası partition sayısı **Bell number** ile verilir:

$$B_N = \frac{1}{e}\sum_{j=0}^{\infty}\frac{j^{N}}{j!}$$

İlk değerler: $B_0=1,\; B_1=1,\; B_2=2,\; B_3=5,\; B_4=15,\; B_5=52,\; B_6=203, \dots$

Örnek: 3 node'u ($a,b,c$) bölmenin $B_3=5$ yolu vardır: $\{abc\}$; $\{a\}\{bc\}$; $\{b\}\{ac\}$; $\{c\}\{ab\}$; $\{a\}\{b\}\{c\}$.

Slayttaki **Bell triangle**, bu sayıları toplama yaparak üretmenin pratik yoludur:

1. İlk satıra tek başına 1 yaz.
2. Her yeni satır, bir önceki satırın **en sağdaki** elemanıyla başlar.
3. Satırdaki diğer her eleman = **solundaki sayı** + **solundakinin bir üstündeki sayı**.
4. Yeni satır, bir öncekinden bir eleman uzun olana kadar 3. adımı tekrarla.
5. Her satırın **en solundaki** sayı o satırın Bell number'ıdır.

| Satır | | | | | |
|---|---|---|---|---|---|
| $B_0$ | 1 | | | | |
| $B_1$ | 1 | 2 | | | |
| $B_2$ | 2 | 3 | 5 | | |
| $B_3$ | 5 | 7 | 10 | 15 | |
| $B_4$ | 15 | 20 | 27 | 37 | 52 |

Örneğin $B_3$ satırı: 5 ile başla (önceki satırın sonu); $5+2=7$; $7+3=10$; $10+5=15$.

```python
def bell_numbers(n_max):
    row = [1]
    bells = [1]                  # B_0
    for _ in range(n_max):
        new_row = [row[-1]]      # yeni satir, onceki satirin son elemaniyla baslar
        for x in row:
            new_row.append(new_row[-1] + x)   # soldaki + sol ustteki
        row = new_row
        bells.append(row[0])
    return bells

print(bell_numbers(10))
# [1, 1, 2, 5, 15, 52, 203, 877, 4140, 21147, 115975]
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

Slayttaki log ölçekli grafik $B_N$'yi $e^{N}$ ile kıyaslıyor: Bell number, üstel fonksiyondan **bile hızlı** büyür ($N=50$ için $10^{40}$'tan fazla partition). Sonuç aynı: Bütün partition'ları tek tek incelemek imkânsızdır; iyi bir partition'ı *aramadan bulan* algoritmalara ihtiyacımız var.

### Hierarchical Clustering

Hierarchical clustering'in fikri: Tek bir partition üretmek yerine, node'ların **hangi sırayla** bir araya geldiğini (ya da ayrıldığını) gösteren bütün bir aile ağacı çıkar. Genel akış:

1. Ağ için bir **similarity matrix** kur.
2. Similarity matrix, iki node'un birbirine ne kadar benzediğini söyler. Bunu **adjacency matrix'ten** bizim türetmemiz gerekir.
3. Yüksek benzerliğe sahip node gruplarını **iteratif** olarak belirle. Bunun iki zıt stratejisi vardır:
   - **Agglomerative** algoritmalar: benzerliği yüksek node'ları ve community'leri **birleştirir** (aşağıdan yukarı).
   - **Divisive** algoritmalar: benzerliği düşük node'ları bağlayan link'leri **kaldırarak** community'leri **böler** (yukarıdan aşağı).
4. **Hierarchical tree** ya da **dendrogram**: algoritmanın izlediği birleştirme / bölme geçmişini görselleştirir. Bu ağacın farklı yüksekliklerdeki **yatay kesimleri** farklı community partition'ları verir.

Bunu şöyle düşün: Agglomerative, tek tek Lego parçalarını birleştirip önce küçük bloklar, sonra büyük yapılar kurmaktır. Divisive ise bitmiş Lego şatosunu en zayıf bağlantı yerlerinden kıra kıra parçalara ayırmaktır. İkisinde de "hangi parça hangisiyle ne zaman birleşti / ayrıldı" kaydını tutarsan aynı türden bir ağaç (dendrogram) elde edersin.

| | Agglomerative (Ravasz) | Divisive (Girvan–Newman) |
|---|---|---|
| Yön | Bottom-up: $N$ ayrı node'dan tek community'ye | Top-down: tek ağdan $N$ ayrı node'a |
| Temel işlem | En **benzer** iki grubu **birleştir** | En "köprü" link'i **kaldır** |
| Ölçülen şey | Node benzerliği (topological overlap) — aynı community'dekiler için **yüksek** | Link centrality (betweenness) — community'ler **arası** link'ler için **yüksek** |
| Her adımda yeniden hesap | Yeni grubun diğerlerine benzerliği (linkage) | Bütün link'lerin centrality'si |
| Çıktı | Dendrogram | Dendrogram |
| Complexity | $O(N^2)$ | $O(L^2N)$; sparse ağda $O(N^3)$ |

#### Agglomerative: Ravasz algoritması

Ravasz ve arkadaşlarının (2002, *Science*) metabolic network'lerdeki modülleri bulmak için önerdiği algoritma dört adımdır.

**Step 1 — Similarity matrix'i tanımla.**

İstediğimiz özellik: Benzerlik, **aynı community'ye ait olması muhtemel** node çiftleri için yüksek, farklı community'lere ait olması muhtemel çiftler için düşük olsun. Ağ bağlamında: birbirine doğrudan bağlı olan ve / veya çok sayıda **ortak komşusu** olan node'lar büyük ihtimalle aynı yoğun mahallededir; benzerlikleri büyük olmalı.

Bunu yakalayan ölçü **topological overlap**'tir:

$$x_{ij}^{o} = \frac{J_N(i,j)}{\min(k_i,k_j)}$$

- $J_N(i,j)$: $i$ ve $j$'nin **ortak komşu sayısı**; eğer $i$ ile $j$ arasında doğrudan link varsa buna **+1** eklenir.
- $\min(k_i,k_j)$: iki node'un degree'lerinden küçük olanı.

Not: Barabási'nin kitabındaki (9.7) denkleminde payda $\min(k_i,k_j)+1-\Theta(A_{ij})$ olarak yazılır ($\Theta$ Heaviside step function, $A_{ij}$ adjacency matrix). Birbirine **bağlı** çiftler için $\Theta(A_{ij})=1$ olduğundan iki ifade aynı sonucu verir; slayt Ravasz'ın orijinal, sade hâlini kullanıyor.

Slayttaki 11 node'luk örnek ağ (A–K) üzerinde:

- **A–B:** Ortak komşu C (1 tane) + doğrudan link (+1) → $J_N=2$; $\min(k_A,k_B)=2$ → $x^o=2/2=1$. Aynı komşulara sahip ve birbirine bağlı iki node: maksimum overlap.
- **C–D:** Ortak komşu yok, doğrudan link var → $J_N=1$; $\min(3,3)=3$ → $x^o=1/3$.
- **H–I:** Ortak komşu J (1) + doğrudan link (+1) → $J_N=2$; $\min(k_H,k_I)=\min(3,4)=3$ → $x^o=2/3$.
- **C–E:** Birbirine bağlı değiller ama D ortak komşu → $J_N=1$; $\min(3,3)=3$ → $x^o=1/3$. Yani link olmayan çiftler için de overlap sıfırdan farklı olabilir.
- **A–E:** Ne link ne ortak komşu → $x^o=0$.

```python
edges = [("A","B"),("A","C"),("B","C"),("C","D"),("D","E"),("D","I"),("E","F"),("E","G"),
         ("F","G"),("G","H"),("H","I"),("H","J"),("I","J"),("I","K"),("J","K")]
nbr = {}
for u, v in edges:
    nbr.setdefault(u, set()).add(v)
    nbr.setdefault(v, set()).add(u)

def overlap(i, j):
    J = len(nbr[i] & nbr[j]) + (1 if j in nbr[i] else 0)   # ortak komsu (+1 link varsa)
    return J / min(len(nbr[i]), len(nbr[j]))

for i, j in [("A","B"), ("C","D"), ("H","I"), ("C","E"), ("A","E")]:
    print(i, j, round(overlap(i, j), 3))
# A B 1.0 / C D 0.333 / H I 0.667 / C E 0.333 / A E 0.0
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

Bunu şöyle düşün: İki kişinin "aynı çevreden" olup olmadığını anlamak için ortak arkadaşlarına bakarsın. Ama paydadaki $\min(k_i,k_j)$ önemli: 5 arkadaşı olan birinin 5 arkadaşı da seninle ortaksa bu çok güçlü bir işarettir; 5000 takipçili bir fenomenle 5 ortak tanıdığın olması ise hiçbir şey ifade etmez. Küçük olan degree'ye bölmek, "az arkadaşı olanın çevresinin ne kadarı ortak?" sorusunu sorar.

**Step 2 — Group similarity'ye karar ver (linkage).**

Node'lar birleşip gruplara dönüştükçe artık iki *node'un* değil iki *grubun* benzerliğini ölçmemiz gerekir. Gruplar, karşılıklı benzerliklerine göre **single**, **complete** ya da **average cluster linkage** ile birleştirilir.

Slayttaki örnekte grup 1 = {A, B, C}, grup 2 = {D, E, F, G} ve node çiftleri arasındaki mesafeler $r_{ij}$ şöyle:

| $r_{ij}$ | D | E | F | G |
|---|---|---|---|---|
| **A** | 2.75 | 2.22 | 3.46 | 3.08 |
| **B** | 3.38 | 2.68 | 3.97 | 3.40 |
| **C** | 2.31 | 1.59 | 2.88 | 2.34 |

| Linkage | İki grup arasındaki değer | Örnekte | Karakteri |
|---|---|---|---|
| **Single linkage** | Bütün çiftler içindeki **en küçük** $r_{ij}$ (en yakın iki üye) | $x_{12}=1.59$ (C–E) | Zincirleme uzun kümeler üretmeye meyilli |
| **Complete linkage** | Bütün çiftler içindeki **en büyük** $r_{ij}$ (en uzak iki üye) | $x_{12}=3.97$ (B–F) | Kompakt, benzer çaplı kümeler |
| **Average linkage** | Bütün çiftlerin **ortalaması** | $x_{12}=2.84$ | İkisinin arası; Ravasz algoritmasının kullandığı |

Average'ı kontrol edelim: 12 değerin toplamı $34.06$, $34.06/12\approx 2.84$.

![Single, complete ve average linkage: iki grup arasındaki benzerliği üç farklı şekilde ölçmek](../../../NetSci/fig/w9_linkage.png)

Dikkat: Bu figürdeki $r_{ij}$ bir **mesafedir** (küçük = benzer). Topological overlap ise bir **benzerliktir** (büyük = benzer). Mesafeyle çalışırken en küçük değerli çifti, benzerlikle çalışırken en büyük değerli çifti birleştirirsin; mantık aynıdır.

Bunu şöyle düşün: İki mahallenin birbirine ne kadar "yakın" olduğunu soruyorsun. Single linkage "en yakın iki evin arası kaç metre?" der; complete linkage "en uzak iki evin arası kaç metre?" der; average linkage ise "rastgele birer ev seçsem ortalama kaç metre?" der.

**Step 3 — Hierarchical clustering'i uygula.**

1. Her node'u **kendi başına bir community** olarak ata ve bütün node çiftleri için benzerliği hesapla. Başlangıçta bu "community"ler arasındaki benzerlik, doğrudan node benzerlikleridir.
2. **En yüksek benzerliğe** sahip community çiftini bul ve tek bir community olarak **birleştir**.
3. Yeni community ile diğer bütün community'ler arasındaki benzerliği (seçtiğin linkage ile) **yeniden hesapla**.
4. Bütün node'lar tek bir community'de birleşene kadar 2. ve 3. adımı tekrarla.

**Step 4 — Dendrogram'ı kur.**

Dendrogram, node'ların community'lere **tam olarak hangi sırayla** atandığını gösterir. Altta tek tek node'lar (yapraklar), üstte her şeyin birleştiği kök vardır; iki dalın birleştiği yükseklik, o iki grubun ne kadar benzer olduğunu söyler.

![Ravasz algoritması: (a) her link üzerinde topological overlap değeri, (b) average linkage sonrası yeniden sıralanmış overlap matrisi ve dendrogram; turuncu kesikli çizgi üç modülü verir](../../../NetSci/fig/w9_ravasz_overlap_dendrogram.png)

Figürü okumak:

- (a)'da ağın içine kasıtlı olarak üç modül gömülmüş: {A, B, C}, {E, F, G} ve {H, I, J, K}. D node'u üçüne de birer link'le bağlı ve hiçbirine tam ait değil.
- (b)'deki matrisin satır ve sütunları, clustering'den sonra benzer node'lar yan yana gelecek şekilde yeniden sıralanmış. Köşegen üzerindeki kırmızı bloklar (yüksek overlap) modüllerdir.
- Dendrogram'ı turuncu çizgiden kesersen tam olarak bu üç modül (ve tek başına D) çıkar.
- Dendrogram ayrıca EFG ile HIJK modüllerinin birbirine, ABC modülüne olduğundan daha yakın olduğunu söyler (aralarında G–H link'i var).

**Computational complexity (Ravasz).**

| Adım | İş | Complexity |
|---|---|---|
| Step 1 | Similarity matrix: $N^2$ node çiftini karşılaştır | $O(N^2)$ |
| Step 2–3 | Group similarity: her birleştirmede yeni grubun diğerlerine uzaklığı, $N$ kez | $O(N^2)$ |
| Step 4 | Dendrogram'ın kurulması | $O(N\log N)$ |
| **Toplam** | | $O(N^2)$ |

Linkage ve dendrogram için pratikte SciPy kullanılır. Dokümantasyondaki örnek, sekiz tane tek boyutlu gözlemi önce `ward` sonra `single` linkage ile birleştirip dendrogram'ını çizer:

```python
>>> from scipy.cluster.hierarchy import dendrogram, linkage
>>> from matplotlib import pyplot as plt
>>> X = [[i] for i in [2, 8, 0, 4, 1, 9, 9, 0]]

>>> Z = linkage(X, 'ward')
>>> fig = plt.figure(figsize=(25, 10))
>>> dn = dendrogram(Z)

>>> Z = linkage(X, 'single')
>>> fig = plt.figure(figsize=(25, 10))
>>> dn = dendrogram(Z)
>>> plt.show()
```

> Kaynak: [scipy.cluster.hierarchy.linkage — SciPy v1.18.0 Manual](https://docs.scipy.org/doc/scipy/reference/generated/scipy.cluster.hierarchy.linkage.html) — SciPy 1.18.0, Examples bölümü (üç ardışık kod bloğu birleştirilmiştir)

`linkage` fonksiyonunun `method` parametresi slayttaki seçenekleri doğrudan karşılar: `'single'`, `'complete'`, `'average'`. Bir ağ üzerinde kullanmak için topological overlap'i mesafeye çevirip ($d_{ij}=1-x_{ij}^{o}$) condensed distance matrix olarak vermen gerekir.

#### Divisive: Girvan–Newman algoritması

Agglomerative yaklaşım "kim kime benziyor?" diye sorar. Girvan ve Newman (2002, *PNAS*) soruyu tersinden sorar: "Hangi link'ler community'leri birbirine bağlayan **köprüler**?" Köprüleri bulup kaldırırsan community'ler kendiliğinden ayrışır. Slaytın özet cümlesiyle: **Bridge removal** — iki community'yi bağlayan köprüleri belirleyebilirsek, onları kaldırmak bu ayrı grupları ortaya çıkarır.

**Step 1 — Bir centrality ölçüsü tanımla.**

Burada aradığımız ölçü, agglomerative'in tersidir: **farklı** community'lerdeki node'ları bağlayan link'ler için **yüksek**, aynı community içindeki link'ler için düşük olmalı. İki seçenek:

- **Link betweenness:** Bütün node çiftleri arasındaki **shortest path**'lerden kaç tanesinin o link üzerinden geçtiği. İki community arasında tek bir köprü varsa, bir taraftan diğerine giden bütün shortest path'ler o köprüden geçmek zorundadır; bu yüzden community'ler arası link'lerin betweenness'i yüksektir. Slayttaki küçük örnekte ortadaki link'in değeri 0.57 iken uçlardaki link'ler 0.17–0.31 arasındadır.
- **Random-walk betweenness:** Rastgele bir $m$, $n$ node çifti seçilir. Bir walker $m$'den başlar ve her adımda komşu link'lerden birini **eşit olasılıkla** seçerek $n$'ye ulaşana kadar yürür. Random-walk betweenness $x_{ij}$, bütün olası $m$, $n$ başlangıç / bitiş seçimleri üzerinden ortalama alındığında walker'ın $i \to j$ link'inden geçmiş olma olasılığıdır. Aynı örnekte ortadaki link 0.4, uçlardakiler 0.18–0.23 değerini alır: sıralama aynı, farklar daha yumuşak.

Bunu şöyle düşün: İstanbul'un iki yakası iki community, köprüler de aradaki link'ler. Link betweenness "navigasyonun önerdiği en kısa rotaların kaçı bu yoldan geçiyor?" diye sayar; Boğaz köprüleri açık ara birinci çıkar. Random-walk betweenness ise navigasyonsuz, her kavşakta rastgele dönen turistlerin hangi yollardan ne sıklıkla geçtiğini sayar. Turistler bile bir yakadan diğerine geçmek için eninde sonunda köprüye uğramak zorundadır.

**Step 2 — Hierarchical clustering.**

a) Her link'in centrality'sini **hesapla**.
b) Centrality'si **en büyük** olan link'i **kaldır**; eşitlik varsa rastgele birini seç.
c) Değişen ağ için bütün link'lerin centrality'sini **yeniden hesapla**.
d) Bütün link'ler kaldırılana kadar (b) ve (c)'yi tekrarla. Bu süreç bir **dendrogram** verir.

![Girvan–Newman: her adımda betweenness'i en yüksek link (kırmızı çarpı) kaldırılır; (a) C–D, (b) G–H, (c) D–I, (d) sonuçta ayrışan gruplar](../../../NetSci/fig/w9_girvan_newman.png)

Figürdeki akış: Önce C–D link'i kaldırılır ve {A, B, C} üçgeni kopar. Sonra G–H, ardından D–I kaldırılır ve {H, I, J, K} ayrılır. Geriye {E, F, G} ve ona tek link'le tutunan D kalır.

(c) adımı kritiktir: **Her kaldırmadan sonra betweenness yeniden hesaplanmalıdır.** Çünkü bir köprü kaldırılınca shortest path'ler başka link'lere kayar ve daha önce önemsiz görünen bir link yeni köprü hâline gelebilir. Sadece başta bir kez hesaplayıp sırayla silmek yanlış sonuç verir.

Girvan ve Newman algoritmayı Zachary's Karate Club'a uyguladığında bulunan iki grup, gerçek bölünmeyle neredeyse birebir örtüştü; yalnızca tek bir node (3 numaralı) yanlış sınıflandı.

**Computational complexity (Girvan–Newman).**

| Adım | İş | Complexity |
|---|---|---|
| Step 1a | Link betweenness'in bir kez hesaplanması | $O(LN)$ |
| Step 1b | Her link kaldırıldıktan sonra yeniden hesaplama ($L$ kez) | $O(L^2N)$ |
| **Toplam** | | $O(L^2N)$; sparse ağda ($L\sim N$) $O(N^3)$ |

Random-walk betweenness daha da pahalıdır: $N\times N$'lik bir matrisin tersini almak $O(N^3)$, akışları bütün node çiftleri üzerinden ortalamak $O(LN^2)$ tutar; tek bir hesap bile $O[(L+N)N^2]$, sparse ağda $O(N^3)$'tür.

$O(N^3)$ pratikte şu demek: Girvan–Newman birkaç bin node'un üzerindeki ağlarda kullanılamaz hâle gelir. Tarihsel olarak çok önemli, bugün ise daha çok öğretici.

NetworkX'te `girvan_newman` bir **generator** döndürür: her `next()` çağrısı dendrogram'ın bir alt seviyesini (bir fazla community'li partition'ı) verir. İlk bölünmeyi almak için:

```python
>>> G = nx.path_graph(10)
>>> comp = nx.community.girvan_newman(G)
>>> tuple(sorted(c) for c in next(comp))
([0, 1, 2, 3, 4], [5, 6, 7, 8, 9])
```

> Kaynak: [girvan_newman — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.centrality.girvan_newman.html) — NetworkX 3.7, Examples bölümü

Sadece ilk $k$ seviyeyi almak için `itertools.islice`:

```python
>>> import itertools
>>> G = nx.path_graph(8)
>>> k = 2
>>> comp = nx.community.girvan_newman(G)
>>> for communities in itertools.islice(comp, k):
...     print(tuple(sorted(c) for c in communities))
...
([0, 1, 2, 3], [4, 5, 6, 7])
([0, 1], [2, 3], [4, 5, 6, 7])
```

> Kaynak: [girvan_newman — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.centrality.girvan_newman.html) — NetworkX 3.7, Examples bölümü

Community sayısı $k$'yı geçince durmak için `itertools.takewhile`:

```python
>>> import itertools
>>> G = nx.path_graph(8)
>>> k = 4
>>> comp = nx.community.girvan_newman(G)
>>> limited = itertools.takewhile(lambda c: len(c) <= k, comp)
>>> for communities in limited:
...     print(tuple(sorted(c) for c in communities))
...
([0, 1, 2, 3], [4, 5, 6, 7])
([0, 1], [2, 3], [4, 5, 6, 7])
([0, 1], [2, 3], [4, 5], [6, 7])
```

> Kaynak: [girvan_newman — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.centrality.girvan_newman.html) — NetworkX 3.7, Examples bölümü

Hangi link'in kaldırılacağını `most_valuable_edge` ile kendin belirleyebilirsin; örneğin ağırlıklı edge betweenness kullanmak için:

```python
>>> from networkx import edge_betweenness_centrality as betweenness
>>> def most_central_edge(G):
...     centrality = betweenness(G, weight="weight")
...     return max(centrality, key=centrality.get)
...
>>> G = nx.path_graph(10)
>>> comp = nx.community.girvan_newman(G, most_valuable_edge=most_central_edge)
>>> tuple(sorted(c) for c in next(comp))
([0, 1, 2, 3, 4], [5, 6, 7, 8, 9])
```

> Kaynak: [girvan_newman — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.centrality.girvan_newman.html) — NetworkX 3.7, Examples bölümü

python-igraph'ta aynı algoritma doğrudan bir dendrogram nesnesi döndürür; `as_clustering()` onu modularity'si en yüksek seviyeden keser:

```python
import igraph as ig
import matplotlib.pyplot as plt

g = ig.Graph.Famous("Zachary")

communities = g.community_edge_betweenness()
communities = communities.as_clustering()
```

> Kaynak: [Communities — igraph stable documentation](https://python.igraph.org/en/stable/tutorials/visualize_communities.html) — python-igraph, "Communities" tutorial'ının ilk üç kod bloğu birleştirilmiştir

#### Dendrogram'ı nerede kesmeli?

Hierarchical clustering'in en büyük belirsizliği budur (slayt: *Ambiguity in hierarchical clustering — Where to "cut"?*). Dendrogram tek bir cevap vermez; kestiğin her yükseklik farklı bir partition verir.

![Aynı dendrogram'ın üç farklı yükseklikten kesilmesi: (b) iki, (c) üç, (d) dört community](../../../NetSci/fig/w9_dendrogram_cut.png)

Figürde aynı ağ için:

- En üstten kesersen **2** community: {A, B, C} ve geri kalan her şey.
- Biraz aşağıdan kesersen **3** community: {A, B, C}, {D, E, F, G}, {H, I, J, K}.
- Daha da aşağıdan kesersen **4** community: D tek başına ayrılır.

Hangisi "doğru"? Hierarchical clustering'in kendisi bunu söyleyemez. Hangi kesimin en iyi olduğunu söyleyecek **ayrı bir kalite ölçüsüne** ihtiyacımız var. Bu ölçü **modularity**'dir: Her kesim seviyesi için modularity'yi hesaplar, en yüksek olduğu seviyeyi seçeriz.

Bunu şöyle düşün: Dendrogram bir soy ağacı gibi. "Aile" derken çekirdek aileyi mi, kuzenleri de mi, bütün sülaleyi mi kastettiğin, ağacı hangi kuşaktan kestiğine bağlıdır. Ağaç sana bütün seçenekleri verir ama hangisinin "aile" olduğuna karar vermek için ayrı bir kritere ihtiyacın var.

NetworkX galerisindeki örnek tam bunu yapar: Karate club'ta Girvan–Newman'ın ürettiği **bütün** seviyeleri alır ve her biri için modularity hesaplar; en yüksek modularity'li $k$ en iyi kesimdir.

```python
import networkx as nx
import pandas as pd
import matplotlib.pyplot as plt

# Load karate graph and find communities using Girvan-Newman
G = nx.karate_club_graph()
communities = list(nx.community.girvan_newman(G))

# Modularity -> measures the strength of division of a network into modules
modularity_df = pd.DataFrame(
    [
        [k + 1, nx.community.modularity(G, communities[k])]
        for k in range(len(communities))
    ],
    columns=["k", "modularity"],
)
```

> Kaynak: [Community Detection using Girvan-Newman — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/auto_examples/algorithms/plot_girvan_newman.html) — NetworkX 3.7 gallery, `plot_girvan_newman.py` (kısaltılmıştır: sayfadaki görselleştirme fonksiyonları ve plot kısmı alınmamıştır)

### Hierarchy in networks: hierarchical model

Hierarchical clustering iki soruyu gündeme getirir:

- **Nested communities:** Algoritma, küçük modüllerin büyük modüllerin içine yuvalandığını (nested) *varsayar*. Peki gerçek ağlarda böyle bir hiyerarşi var mı, yoksa onu algoritma mı dayatıyor?
- **Scale-free özelliğiyle çelişki:** Density hypothesis'e göre ağ, birbirine zayıf bağlı yoğun adacıklara bölünebilir. Ama scale-free ağlarda çok sayıda node'a bağlanan **hub**'lar vardır. Hub'lar her yere bağlıyken izole community'ler nasıl var olabilir?

Ravasz ve Barabási'nin (2003) **hierarchical network model**'i bu iki özelliğin aynı anda mümkün olduğunu gösteren deterministik bir yapıdır.

![Hierarchical model: (a) 5 node'luk tam bağlı modül, (b) dört kopyası eklenip dış node'lar merkeze bağlanınca 25 node, (c) aynı işlem tekrarlanınca 125 node](../../../NetSci/fig/w9_hierarchical_model.png)

Kuruluşu:

1. **5 node'luk tam bağlı (fully connected) bir modülle** başla: ortada bir node, çevresinde dört node (köşegenler de bağlı).
2. Bu modülün **dört kopyasını** oluştur. Kopyaların **çevre (peripheral) node'larını**, orijinal modülün **merkez node'una** bağla. Sonuç: $N=25$ node.
3. 25 node'luk yapının yine dört kopyasını oluştur, çevre node'larını yine en baştaki merkez node'a bağla. Sonuç: $N=125$ node.
4. İstediğin kadar tekrarla.

Bunu şöyle düşün: Bir şirket düşün. 5 kişilik ekipler var (herkes herkesi tanır). Beş ekip bir departman oluşturur ve hepsi departman müdürüne bağlanır. Beş departman bir bölge oluşturur ve hepsi bölge müdürüne bağlanır. En alttaki çalışanlar sıkı küçük ekiplerde yaşarken, yukarı çıktıkça yöneticiler çok sayıda ama birbirini tanımayan insana bağlanır.

Bu modelin üç imzası vardır:

**(1) Scale-free property.** Elde edilen ağ scale-free'dir; degree distribution'ı bir power law izler:

$$p_k \sim k^{-\gamma}, \qquad \gamma = 1+\frac{\ln 5}{\ln 4} \approx 2.161$$

Slayttaki log-log grafikte $p_k$ noktaları düz bir çizgi üzerine dizilir. Her iterasyonda merkez node'un degree'si yaklaşık 4 katına çıkarken node sayısı 5 katına çıkar; üsteki $\ln 5/\ln 4$ oranı buradan gelir.

**(2) Clustering coefficient'in $k$ ile ölçeklenmesi.** Bir node'un clustering coefficient'i, komşuları arasındaki gerçek link sayısının olası maksimuma oranıdır:

$$C(k) = \frac{\text{k komşu arasındaki link sayısı}}{k(k-1)/2}$$

Hierarchical model'de bu büyüklük degree ile ters orantılı düşer:

$$C(k) \sim k^{-1}$$

- **Küçük $k$'lı node'lar:** Clustering coefficient'leri **yüksektir**; komşuları birbirine sıkıca bağlıdır, yoğun ve kompakt community'lerin içinde yaşarlar.
- **Büyük $k$'lı node'lar (hub'lar):** Clustering coefficient'leri **düşüktür**; birbirinden bağımsız community'leri birbirine bağlarlar, dolayısıyla komşuları birbirini tanımaz.

Modeldeki sayılar: 5 node'luk modülün merkezindeki node $k=4$ ve $C=1$; 25 node'luk modülün merkezi $k=20$ ve $C=3/19$; 125 node'luk modülün merkezi $k=84$ ve $C=3/83$. Degree büyüdükçe $C$ düşüyor.

Slayttaki grafikte mor noktalar (hierarchical model) $k^{-1}$ eğimli çizgiyi izlerken, yeşil noktalar (aynı büyüklükteki bir scale-free ağ, hiyerarşi yok) yatay bir çizgi etrafında dağılıyor: $C(k)$, $k$'dan bağımsız. Bu, **hierarchical modularity'nin test edilebilir imzasıdır**: Bir ağda $C(k)$'yı çiz; $k^{-1}$ gibi düşüyorsa ağda iç içe community'ler vardır, düz kalıyorsa yoktur (Erdős–Rényi ve Barabási–Albert modellerinde $C(k)$ düzdür).

Bunu şöyle düşün: Küçük bir ekipteki stajyerin 4 arkadaşı vardır ve bu dördü de birbirini tanır ($C$ yüksek). CEO'nun 500 tanıdığı vardır ama pazarlamadaki Ayşe ile fabrikadaki Mehmet birbirini tanımaz ($C$ düşük). CEO community'lerin *içinde* değil, *arasında* durur.

**(3) Clustering coefficient $N$'den bağımsızdır.** Erdős–Rényi ve Barabási–Albert modellerinde ağ büyüdükçe ortalama clustering coefficient düşer. Hierarchical model'de ise ağ ne kadar büyürse büyüsün sabittir:

$$C \approx 0.743$$

Slayttaki $C(N)$ grafiğinde mor noktalar üstte dümdüz bir çizgide dururken, yeşil daireler (karşılaştırma modeli) $N$ arttıkça hızla düşüyor. $N$'den bağımsız clustering, gerçek metabolic network'lerde de gözlenmiştir.

Özet tablo (slayt 28):

| İmza | Hierarchical model | Hiyerarşisiz scale-free model |
|---|---|---|
| 1. Degree distribution | Power law, $\gamma\approx 2.161$ | Power law |
| 2. $C(k)$ | $\sim k^{-1}$ | $k$'dan bağımsız (düz) |
| 3. $C(N)$ | $N$'den bağımsız ($\approx 0.743$) | $N$ büyüdükçe düşer |

Slayt, ikinci imzanın yanında "DGM" notunu düşmüş: $C(k)\sim k^{-1}$ ölçeklenmesi ilk olarak Dorogovtsev, Goltsev ve Mendes'in deterministik scale-free modeli için gösterilmiştir.

### Modularity

Dendrogram'ı nerede keseceğimizi ve genel olarak bir partition'ın "iyi" olup olmadığını söyleyecek bir ölçüye ihtiyacımız vardı. **Modularity** bu ölçüdür ve H4'e (random hypothesis) dayanır:

> Random ağlarda community yapısı olmaz. O hâlde bir partition'ın kalitesini, community'lerin içindeki link sayısını **random bir baseline'da beklenen** link sayısıyla kıyaslayarak ölçebiliriz.

Slaytın ifadesiyle **modularity optimization**: ağdaki partitioning'in ne kadar "iyi" olduğunu sayısallaştıran bir ölçüye dayanır; bir partition'ın modularity'si community'leri random baseline'a göre değerlendirir.

#### Formül

$n_c$ community'ye ayrılmış bir partition için:

$$M = \sum_{c=1}^{n_c}\left[\frac{L_c}{L}-\left(\frac{k_c}{2L}\right)^{2}\right]$$

Slayt aynı formülü $Q$ harfiyle ve ortak çarpanı dışarı alarak yazıyor:

$$Q = \frac{1}{L}\sum_{C}\left(L_C-\frac{k_C^{2}}{4L}\right)$$

- $L$: ağdaki toplam link sayısı.
- $L_c$: $c$ community'sinin **içindeki** link sayısı.
- $k_c$: $c$ community'sindeki node'ların **toplam degree'si**.
- $n_c$: community sayısı.

Kaynaklarda $M$ (Barabási) ve $Q$ (Newman, Traag, NetworkX) aynı şeydir.

İki terimi okumak:

- $L_c/L$: ağdaki link'lerin ne kadarı bu community'nin **içinde**? (gözlenen)
- $(k_c/2L)^2$: degree'ler aynı kalsaydı ama link'ler rastgele dağıtılsaydı, link'lerin ne kadarının bu community'nin içine düşmesini **beklerdik**? Ağda toplam $2L$ tane "link ucu" (stub) vardır; rastgele bir ucun $c$'de olma olasılığı $k_c/2L$, bir link'in **iki ucunun da** $c$'de olma olasılığı bunun karesidir.

Yani modularity = **(gözlenen iç link oranı) − (random'da beklenen iç link oranı)**, bütün community'ler üzerinden toplanmış hâlidir.

Bunu şöyle düşün: Bir sınıfta "kız–kız" ve "erkek–erkek" arkadaşlıkların çok olması, öğrencilerin cinsiyete göre gruplaştığını gösterir mi? Tek başına göstermez; sınıfın yüzde 90'ı kızsa zaten çoğu arkadaşlık kız–kız olacaktır. Asıl soru: "Bu kadar kız ve erkek varken *tesadüfen* kaç tane aynı cinsiyet arkadaşlığı beklerdim ve gerçekte ondan ne kadar fazlası var?" Modularity bu "beklenenden fazlası"nı ölçer.

#### First principle approach: modularity nereden geliyor? (Traag'ın slaytları)

Aynı formüle sıfırdan şöyle varılır.

**Adım 1 — "İyi" link'leri ödüllendir, "kötü" link'leri cezalandır.** Her node çifti için iki soru soralım: Aynı community'de mi, farklı community'de mi? Aralarında link var mı, yok mu?

| | Link **var** ($A_{ij}=1$) | Link **yok** ($A_{ij}=0$) |
|---|---|---|
| **Aynı** community ($\delta_{ij}=1$) | ödül: $+a_{ij}$ | ceza: $-b_{ij}$ |
| **Farklı** community ($\delta_{ij}=0$) | ceza: $-a_{ij}$ | ödül: $+b_{ij}$ |

- Aynı community içinde link olması iyi (ödül); olmaması kötü (ceza).
- Farklı community'ler arasında link olması kötü (ceza); olmaması iyi (ödül).

**Adım 2 — İçerideki ve aradaki katkıların eşit olduğunu varsay.** Yani bir link'in içeride olmasının ödülü ($a_{ij}$) ile dışarıda olmasının cezası ($-a_{ij}$) aynı büyüklükte.

**Adım 3 — Sadece internal link'lere sadeleşir.** Bu simetri sayesinde toplam, bir sabit dışında yalnızca **aynı community'deki** çiftler üzerinden yazılabilir. Minimize edilecek objective function (bir "enerji"; düşük olması iyi):

$$\mathcal{H} = -\sum_{ij}\Big(a_{ij}A_{ij}-b_{ij}\,(1-A_{ij})\Big)\,\delta_{ij}$$

- $A_{ij}$: adjacency matrix ($i$ ile $j$ arasında link varsa 1).
- $\delta_{ij}$: $i$ ve $j$ aynı community'deyse 1, değilse 0.

**Adım 4 — Ağırlıkları bir null model ile seç.**

$$a_{ij}=1-\gamma_{RB}\,p_{ij}, \qquad b_{ij}=\gamma_{RB}\,p_{ij}$$

- $p_{ij}$: **null model** — random bir ağda $i$ ile $j$ arasında link olma olasılığı (beklenen link sayısı). Kısıtı: $\sum_{ij}p_{ij}=2m$ (null model'deki toplam link sayısı gerçek ağdakiyle aynı olmalı; $m$ burada link sayısıdır, yani Barabási'nin $L$'si).
- $\gamma$: **resolution parameter**.
  - $\gamma$ büyürse → daha **küçük** community'ler.
  - $\gamma$ küçülürse → daha **büyük** community'ler.

Mantığı: Zaten link olması çok beklenen bir çiftin ($p_{ij}$ büyük) aynı community'de bağlı olması sürpriz değildir; ödülü küçük olmalı. Link olması hiç beklenmeyen bir çiftin bağlı olması ise güçlü bir community işaretidir.

Yerine koyunca **Reichardt–Bornholdt objective function** çıkar:

$$\mathcal{H}_{RB} = -\sum_{ij}\big(A_{ij}-\gamma\,p_{ij}\big)\,\delta_{ij}$$

**Adım 5 — Configuration null model.** Link'leri yeniden bağla (rewire) ama **degree'leri değiştirme**. Bu durumda $i$ ile $j$ arasında link olma olasılığı:

$$p_{ij}=\frac{k_i k_j}{2m}$$

($i$'nin $k_i$ ucu var; her birinin, ağdaki $2m$ uçtan $j$'ye ait $k_j$ tanesinden birine bağlanma olasılığı $k_j/2m$.)

**Adım 6 — $\gamma=1$ modularity'yi verir.**

$$Q = \frac{1}{2m}\sum_{ij}\left(A_{ij}-\frac{k_i k_j}{2m}\right)\delta_{ij} \;\sim\; -\mathcal{H}$$

Yani modularity'yi **maksimize** etmek, $\mathcal{H}$'yi **minimize** etmekle aynı şeydir. Bu "node çiftleri üzerinden" yazılmış hâl, yukarıdaki "community'ler üzerinden" yazılmış $M$ formülüyle özdeştir: $\delta_{ij}$ sadece aynı community'deki çiftleri bırakır; $\sum A_{ij}$ community içinde $2L_c$, $\sum k_ik_j$ ise $k_c^2$ verir.

#### Basic properties

- **Aralığı sınırlıdır.** Slayt "normalized: $-1$ (kötü partition) ile $1$ (iyi partition) arasında" diyor. Daha keskin sınır $-\tfrac{1}{2}\le Q<1$'dir (Brandes et al., 2008); pratikte akılda tutulacak şey: 1'e yakın = güçlü community yapısı, 0 civarı = random'dan farksız, negatif = random'dan da kötü.
- **Trivial partition'ların modularity'si $Q=0$'dır.** Bütün node'ları tek community'ye koyarsan $L_c=L$ ve $k_c=2L$ olur: $M=1-1=0$.
- **Optimal partition'da hiçbir community tek node'dan oluşmaz.** Bağlantısı olan tek bir node'u komşusunun community'sine katmak modularity'yi her zaman artırır.
- **Optimal partition'da her community kendi içinde connected'dır** (H2 ile uyumlu).
- **Modularity maximization NP-complete'tir** (karar problemi olarak; optimizasyon hâli NP-hard). Yani en iyi partition'ı garanti eden verimli bir algoritma bilinmiyor; pratikte hep heuristic kullanırız.

#### Hangi partition? Dört örnek

Slayt, $\{C_c,\; c=1,\dots,n_c\}$ partition'larından hangisinin seçileceğini 9 node'luk aynı ağ üzerinde gösteriyor:

![Aynı ağın dört farklı partition'ı ve modularity değerleri](../../../NetSci/fig/w9_modularity_partitions.png)

| Partition | $M$ | Yorum |
|---|---|---|
| (a) **Optimal partition**: gözle görülen iki community | $0.41$ | Modularity'yi maksimize eden partition |
| (b) **Suboptimal partition**: sınır yanlış yerden çizilmiş | $0.22$ | Pozitif ama optimal değil |
| (c) **Single community**: herkes aynı community'de | $0$ | Ağın yapısından bağımsız olarak hep sıfır |
| (d) **Negative modularity**: her node ayrı community | $-0.12$ | Hiç iç link yok, sadece "beklenen" terim kalıyor |

- **Higher modularity implies better partition:** $M$ ne kadar yüksekse community yapısı o kadar iyidir (H5).
- **Zero modularity:** Bütün node'ları tek community'ye atarsan, ağ ne olursa olsun $M=0$.
- **Negative modularity:** Her node'u ayrı bir community'ye atarsan $L_c=0$ olur ve $M=-\sum_c (k_c/2L)^2<0$.
- **Modularity is size dependent:** Modularity değerleri ağın büyüklüğüne bağlıdır; farklı büyüklükteki iki ağın $M$ değerlerini doğrudan kıyaslamak yanıltıcıdır.

Elle bir örnek: Tek bir köprüyle birbirine bağlı iki üçgen (NetworkX'te `barbell_graph(3, 0)`). $L=7$. İki üçgeni iki community alırsak her biri için $L_c=3$ ve $k_c=2+2+3=7$:

$$M = 2\left[\frac{3}{7}-\left(\frac{7}{14}\right)^{2}\right] = 2\,(0.4286-0.25) = 0.3571$$

```python
def modularity(edges, communities):
    L = len(edges)
    M = 0.0
    for c in communities:
        L_c = sum(1 for u, v in edges if u in c and v in c)        # community ici link
        k_c = sum(1 for u, v in edges for x in (u, v) if x in c)   # toplam degree
        M += L_c / L - (k_c / (2 * L)) ** 2
    return M

barbell = [(0, 1), (0, 2), (1, 2), (3, 4), (3, 5), (4, 5), (2, 3)]
print(modularity(barbell, [{0, 1, 2}, {3, 4, 5}]))      # 0.3571428571428571
print(modularity(barbell, [{0, 1, 2, 3, 4, 5}]))        # 0.0   (single community)
print(modularity(barbell, [{i} for i in range(6)]))     # -0.173... (her node ayri)
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

NetworkX'in kendi `modularity` fonksiyonu aynı ağ için aynı sayıyı verir:

```python
>>> G = nx.barbell_graph(3, 0)
>>> nx.community.modularity(G, [{0, 1, 2}, {3, 4, 5}])
0.35714285714285715
>>> nx.community.modularity(G, nx.community.label_propagation_communities(G))
0.35714285714285715
```

> Kaynak: [modularity — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.quality.modularity.html) — NetworkX 3.7, Examples bölümü

İkinci satır, **label propagation** ile bulunan community'lerin de aynı iki üçgen olduğunu gösteriyor. `modularity(G, communities, weight='weight', resolution=1)` imzasındaki `resolution`, yukarıdaki $\gamma$ parametresidir.

### Modularity tabanlı community bulma: greedy algoritma (Newman 2004)

Modularity'yi maksimize eden partition'ı bulmak NP-hard olduğuna göre heuristic kullanacağız. İlk ve en basit olanı Newman'ın (2004) **greedy** algoritmasıdır: Modularity'yi artırdığı sürece community'leri iteratif olarak birleştirir. Bottom-up çalıştığı için agglomerative hierarchical clustering'e çok benzer; tek fark, "en benzer çifti" değil "**modularity'yi en çok artıran** çifti" birleştirmesidir.

- **Step 1.** Her node'u kendi başına bir community'ye ata. Yani $N$ community ile başlarız.
- **Step 2.** En az bir link'le birbirine bağlı olan her community çiftini incele ve bu iki community'yi birleştirirsek modularity'nin ne kadar değişeceğini ($\Delta M$) hesapla.
- **Step 3.** $\Delta M$'si **en büyük** olan community çiftini bul ve birleştir. Not: Bir partition'ın modularity'si her zaman ağın **tam topolojisinden** hesaplanır.
- **Step 4.** Bütün node'lar tek bir community'de birleşene kadar Step 2'ye dön.
- **Step 5.** Her adımdaki $M$'yi kaydet ve modularity'nin **maksimum** olduğu partition'ı seç.

Dikkat: Algoritma modularity azalmaya başlasa bile durmaz, sonuna kadar birleştirmeye devam eder (bir dendrogram çıkarır) ve sonra geriye dönüp en iyi seviyeyi seçer. Yani "dendrogram'ı nerede keseyim?" sorusunun cevabı algoritmanın içine gömülüdür.

Bunu şöyle düşün: Şirket birleşmeleri. Başta herkes tek kişilik şirket. Her turda "hangi iki şirket birleşirse toplam verimlilik en çok artar?" diye bakıp o ikisini birleştiriyorsun. Sonunda tek dev holding kalana kadar devam ediyor, sonra tarihe bakıp "verimliliğin zirve yaptığı an şuydu, o andaki şirket yapısı en iyisiydi" diyorsun.

**Uygulama: Physics E-print Archive.** Newman algoritmayı fizikçilerin ortak yazarlık (collaboration) ağına uyguladı ($N=56{,}276$ vertex):

- En üst seviyede dört büyük community çıkıyor ve her biri neredeyse tek bir alt alana denk geliyor: 13,454 node (yüzde 93'ü condensed matter), 11,070 node (yüzde 87'si high-energy physics), 9,278 node (yüzde 98'i astrophysics), 9,350 node (yüzde 86'sı condensed matter); artı 600 civarı küçük community.
- 9,350 node'luk community'ye algoritmayı **tekrar** uygulayınca daha küçük gruplar çıkıyor (1744, 1009, 1005, 615, 480, 460 ...); grup büyüklükleri power law dağılıyor.
- Bunlardan 134 node'luk bir alt grubun içinde 28 node'luk tek bir **araştırma grubu** bile ayırt edilebiliyor.

Mesaj: Community'ler iç içedir ve büyük bir community'yi alıp algoritmayı yeniden çalıştırarak alt yapısını çıkarabilirsin.

**Computational complexity (greedy).**

| Adım | İş | Complexity |
|---|---|---|
| Step 1–2 | $L$ link için $\Delta M$ hesabı (her biri sabit zamanda) | $O(L)$ |
| Step 3 | Birleştirmeden sonra matrisin güncellenmesi | $O(N)$ |
| Step 4 | $N-1$ community birleştirmesi | $O[(L+N)N]$; sparse ağda $O(N^2)$ |

Clauset, Newman ve Moore (2004) sparse matrisler için akıllı veri yapıları (max-heap) kullanarak bunu $O(N\log^2 N)$'e indirdi. NetworkX'teki `greedy_modularity_communities` bu **Clauset–Newman–Moore** versiyonudur:

```python
>>> G = nx.karate_club_graph()
>>> c = nx.community.greedy_modularity_communities(G)
>>> sorted(c[0])
[8, 14, 15, 18, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33]
```

> Kaynak: [greedy_modularity_communities — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.modularity_max.greedy_modularity_communities.html) — NetworkX 3.7, Examples bölümü

Fonksiyon community'leri büyükten küçüğe sıralı döndürür; `c[0]` en büyük community'dir (karate club'ta bu, başkanın etrafındaki gruptur).

### Louvain algoritması

Greedy algoritmanın $O(N^2)$'si milyonlarca node'luk ağlar için hâlâ çok pahalıdır. Blondel ve arkadaşlarının (2008) **Louvain** algoritması modularity optimization'ın en popüler yöntemidir: yine bottom-up çalışır, modularity'de ($Q$) en büyük artışı sağlayacak birleştirmeleri arar, ama bunu çok daha hızlı yapar. İki adımın tekrarından oluşur:

**Step I — Modularity optimization (lokal hareketler).**

1. Her node'u ayrı bir community'ye ata.
2. Bir $i$ node'u al; onu **komşularından birinin** community'sine taşırsan modularity'de ne kadar kazanç olacağını her komşu için hesapla.
3. $i$'yi kazancın **en büyük** olduğu community'ye taşı; ama sadece kazanç **pozitifse**. Pozitif kazanç yoksa $i$ yerinde kalır.
4. Hiçbir node'un taşınması modularity'yi artırmayana kadar bütün node'lar için tekrarla.

İzole bir $i$ node'unu $C$ community'sine taşımanın modularity kazancı:

$$\Delta M = \left[\frac{\Sigma_{in}+2k_{i,in}}{2W}-\left(\frac{\Sigma_{tot}+k_i}{2W}\right)^{2}\right]-\left[\frac{\Sigma_{in}}{2W}-\left(\frac{\Sigma_{tot}}{2W}\right)^{2}-\left(\frac{k_i}{2W}\right)^{2}\right]$$

- $\Sigma_{in}$: $C$'nin içindeki link ağırlıklarının toplamı.
- $\Sigma_{tot}$: $C$'deki node'ların bütün link ağırlıklarının toplamı (toplam degree).
- $k_i$: $i$'ye değen link'lerin ağırlık toplamı.
- $k_{i,in}$: $i$'den $C$'deki node'lara giden link'lerin ağırlık toplamı.
- $W$: ağdaki bütün link ağırlıklarının toplamı.

İlk köşeli parantez "$i$, $C$'ye katıldıktan sonraki" modularity katkısı, ikincisi "öncesi"dir ($C$ ve tek başına $i$). Açıp sadeleştirirsen:

$$\Delta M = \frac{k_{i,in}}{W}-\frac{\Sigma_{tot}\,k_i}{2W^{2}}$$

Bu, aşağıda resolution limit'te göreceğimiz $\Delta M_{AB}$ formülünün "B tek bir node" özel hâlidir. Güzel yanı: Sadece $i$'nin **komşularına** bakarak, sabit zamanda hesaplanır; bütün ağı yeniden taramaya gerek yoktur.

**Step II — Community aggregation.**

Step I'de bulunan her community'yi **tek bir "süper node"** hâline getirerek yeni bir ağ kur:

- İki süper node arasındaki link'in **ağırlığı** = o iki community arasındaki link'lerin (ağırlıklarının) toplamı.
- Aynı community **içindeki** link'ler, süper node üzerinde ağırlıklı bir **self-loop** olur.

Step I + Step II'ye birlikte bir **pass** denir. Yeni (küçülmüş) ağ üzerinde pass'ler, modularity artık artmayana kadar tekrarlanır. Her pass'te community sayısı azalır.

![Louvain: 16 node'luk ağda birinci pass dört community bulur ve bunları dört süper node'a indirger; ikinci pass ikiye indirir](../../../NetSci/fig/w9_louvain.png)

Figürü okumak:

- Sol altta 16 node'luk başlangıç ağı. **Modularity optimization** sonunda dört community oluşuyor (yeşil, mavi, kırmızı, açık mavi).
- **Community aggregation** ile bu dört community dört süper node'a dönüşüyor. Self-loop'ların üzerindeki sayılar (14, 4, 16, 2) community içi link'leri **iki kez** sayar (her link'in iki ucu da içeride); yani yeşil community'de 7 iç link var. Kenarlardaki sayılar (4, 1, 1, 1, 3) community'ler arası link sayılarıdır.
- **2. pass:** Yeşil ile mavi birleşiyor ($14+4+2\cdot 4=26$), kırmızı ile açık mavi birleşiyor ($16+2+2\cdot 3=24$); aralarında $1+1+1=3$ link kalıyor. Algoritma iki community ile bitiyor.

Bunu şöyle düşün: Önce mahalleler oluşur: herkes "hangi komşumun grubuna katılırsam en mutlu olurum?" diye bakıp taşınır. Taşınmalar durulunca her mahalleyi haritada tek bir nokta olarak çizersin ve aynı oyunu bu sefer mahalleler arasında oynarsın: mahalleler ilçelere, ilçeler şehirlere dönüşür. Her seviyede aynı basit kural, ama her seferinde çok daha küçük bir harita üzerinde.

Özellikleri:

- **Hız:** Pratikte kabaca $O(L)$ ile ölçeklenir (link sayısıyla doğrusal); milyonlarca node'luk ağlarda çalışır. Barabási'nin karşılaştırmasında test edilen bütün ağlarda en kısa sürede biten yöntemdir.
- **Hierarchical çıktı:** Her pass bir seviye verir; istersen ara seviyelere de bakabilirsin (`louvain_partitions`).
- **Deterministik değildir:** Node'ların hangi sırayla ele alındığı sonucu etkileyebilir; NetworkX sırayı rastgele karıştırır, bu yüzden tekrarlanabilirlik için `seed` vermelisin.
- **Zayıf yanı:** Louvain bazen kendi içinde kötü bağlı, hatta disconnected community'ler üretebilir. **Leiden** algoritması (Traag, Waltman ve van Eck, 2019) araya bir "refinement" adımı ekleyerek community'lerin iyi bağlı olmasını garanti eder; bugün Louvain'in yerine önerilen budur.

```python
>>> import networkx as nx
>>> G = nx.petersen_graph()
>>> nx.community.louvain_communities(G, seed=111)
[{0, 4, 5, 7, 9}, {1, 2, 3, 6, 8}]
```

> Kaynak: [louvain_communities — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.louvain.louvain_communities.html) — NetworkX 3.7, Examples bölümü

Fonksiyonun imzası `louvain_communities(G, weight='weight', resolution=1, threshold=1e-07, max_level=None, seed=None)` şeklindedir; `resolution` yine $\gamma$'dır. Karate club üzerinde farklı $\gamma$ değerlerinin etkisini görmek için:

```python
import networkx as nx

G = nx.karate_club_graph()
for gamma in (0.5, 1.0, 2.0):
    comms = nx.community.louvain_communities(G, resolution=gamma, seed=42)
    Q = nx.community.modularity(G, comms)   # standart (gamma=1) modularity
    print(gamma, len(comms), round(Q, 3))   # gamma buyudukce community sayisi artar
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

NetworkX 3.7'de Leiden de vardır. Dokümantasyondaki örnek, aralarında 4 node'luk bir yol bulunan iki üçgenden oluşan `barbell_graph(3, 4)` üzerinde resolution'ı artırınca community sayısının 3'ten 4'e çıktığını gösterir:

```python
>>> G = nx.barbell_graph(3, 4)
>>> cpm_comm = nx.community.leiden_communities(G, resolution=0.2, seed=62537113)
>>> len(cpm_comm)
3
>>> sorted(sorted(c) for c in cpm_comm)
[[0, 1, 2], [3, 4, 5, 6], [7, 8, 9]]

>>> cpm_comm = nx.community.leiden_communities(G, resolution=0.4, seed=62537114)
>>> len(cpm_comm)
4
>>> sorted(sorted(c) for c in cpm_comm)
[[0, 1, 2], [3, 4], [5, 6], [7, 8, 9]]
```

> Kaynak: [leiden_communities — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.community.leiden.leiden_communities.html) — NetworkX 3.7, Examples bölümü (iki ardışık kod bloğu birleştirilmiştir). Bu fonksiyonun varsayılan kalite ölçüsü modularity değil `metric='cpm'` (Constant Potts Model)'dir.

### Limits of Modularity: resolution limit

Modularity bu kadar merkezî bir rol oynadığına göre sınırlarını bilmek zorundayız. En önemlisi **resolution limit**'tir (Fortunato ve Barthélemy, 2007): **Modularity maximization, küçük community'leri zorla daha büyük community'lerin içine iter.**

#### Türetme

İki community düşün: $A$ ve $B$; toplam degree'leri $k_A$ ve $k_B$, aralarındaki link sayısı $L_{AB}$. Bu ikisini tek bir community'de birleştirirsek modularity şu kadar değişir:

$$\Delta M_{AB} = \frac{L_{AB}}{L}-\frac{k_A k_B}{2L^{2}}$$

- İlk terim: birleştirince "iç link" hâline gelen link'lerin oranı (kazanç).
- İkinci terim: random'da $A$ ile $B$ arasında beklenen link oranı (kayıp).

$A$ ve $B$ gerçekten ayrı community'lerse ayrı kalmalılar, yani $\Delta M_{AB}<0$ olmalı. Ama şu duruma bak:

$$\frac{k_A k_B}{2L}<1 \quad\text{ve}\quad L_{AB}\ge 1 \;\;\Longrightarrow\;\; \Delta M_{AB}>0$$

Çünkü $L_{AB}\ge1$ ise ilk terim en az $1/L$'dir; ikinci terim ise $\frac{1}{L}\cdot\frac{k_Ak_B}{2L}<\frac{1}{L}$ olur. Yani aralarında **tek bir link** bile varsa, modularity'yi maksimize etmek için $A$ ile $B$'yi **birleştirmek zorundayız**.

Basitlik için $k_A\sim k_B=k$ alırsak koşul şuna dönüşür:

$$k\le\sqrt{2L}$$

**Modularity'nin bir resolution limit'i vardır: toplam degree'si $\sqrt{2L}$'den küçük olan community'leri tespit edemez.**

Sezgisi: $k_Ak_B/2L$, random bir ağda $A$ ile $B$ arasında **beklenen link sayısıdır**. Bu sayı 1'den küçükse, aradaki tek bir link bile "beklenenden fazla" sayılır ve modularity bu iki grubu "birbirine şaşırtıcı derecede bağlı" görüp birleştirir.

Dikkat edilecek nokta: Eşik community'nin kendi özelliklerine değil, **ağın toplam büyüklüğüne** ($L$) bağlıdır. Ağ büyüdükçe eşik yükselir; aynı community küçük bir ağda görünürken büyük bir ağda görünmez olur. Örneğin $L=1{,}497{,}134$ link'li bir WWW örneğinde modularity, toplam degree'si yaklaşık 1730'un altındaki community'leri ayırt etmekte zorlanır. Gerçek ağlarda ise çok sayıda küçük community vardır.

Bunu şöyle düşün: Modularity uzaktan çekilmiş bir uydu fotoğrafı gibi. Küçük bir kasabanın fotoğrafında tek tek evleri seçersin. Aynı çözünürlükte bütün bir ülkenin fotoğrafını çekersen, birbirine tek bir yolla bağlı iki küçük köy tek bir leke gibi görünür. Köyler değişmedi; değişen, kadrajın büyüklüğü.

#### Örnek 1: ring of cliques — modularity clique'leri birleştirebilir

![Ring of cliques: her biri tam bağlı clique'ler, komşularına tek link'le bağlı; modularity komşu clique'leri ikişer ikişer birleştirir](../../../NetSci/fig/w9_ring_of_cliques.png)

Bir halka üzerine dizilmiş clique'ler düşün; her clique komşusuna **tek bir link'le** bağlı. Sezgisel olarak doğru cevap bellidir: her clique ayrı bir community. Ama clique sayısı yeterince çoksa ($L$ büyükse), modularity komşu clique'leri **ikişer ikişer birleştiren** partition'a daha yüksek puan verir.

Sayılarla doğrulayalım. 5 node'luk clique'ler: her clique'in 10 iç link'i ve toplam degree'si $2\cdot10+2=22$ var.

```python
from math import sqrt

def ring_of_cliques_modularity(n_cliques, m, group):
    """group=1: her clique ayri community; group=2: komsu clique'ler ikiser birlesik."""
    L_clique = m * (m - 1) // 2
    L = n_cliques * (L_clique + 1)          # +1: halkadaki kopru link
    k_clique = 2 * L_clique + 2             # bir clique'in toplam degree'si
    n_c = n_cliques // group
    L_c = group * L_clique + (group - 1)    # community ici link sayisi
    k_c = group * k_clique
    return n_c * (L_c / L - (k_c / (2 * L)) ** 2)

for n in (10, 30, 100):
    L = n * (5 * 4 // 2 + 1)
    print(n, round(sqrt(2 * L), 1),
          round(ring_of_cliques_modularity(n, 5, 1), 4),
          round(ring_of_cliques_modularity(n, 5, 2), 4))
# 10   14.8  0.8091  0.7545   -> k=22 > sqrt(2L): clique'ler ayri kalir
# 30   25.7  0.8758  0.8879   -> k=22 < sqrt(2L): ciftler halinde birlestirmek daha "iyi"
# 100  46.9  0.8991  0.9345
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı.

10 clique'te $k=22>\sqrt{2L}=14.8$: doğru partition kazanır. 30 clique'te $k=22<\sqrt{2L}=25.7$: clique'leri çiftler hâlinde birleştiren (yanlış) partition daha yüksek modularity alır. Hiçbir clique değişmedi; sadece ağ büyüdü.

#### Örnek 2: ring of rings — modularity halkaları bölebilir

Ters yönde bir hata da mümkündür. Slayttaki ikinci örnekte, birbirine bağlı uzun **halkalar** (ring) var. Doğal cevap "her halka bir community" olurdu; ama modularity her halkayı **birkaç parçaya böler** (figürde her halka üç-dört farklı renge boyanmış). Çünkü uzun, seyrek bir halkanın toplam degree'si büyüktür ve onu parçalamak "beklenen link" cezasını azaltır.

Yani modularity yalnızca küçükleri birleştirmekle kalmaz; **büyük ama seyrek** yapıları da gereksiz yere bölebilir.

#### Örnek 3: farklı büyüklükte clique'ler — hiçbir $\gamma$ kurtarmaz

Akla gelen çözüm: $\gamma=1$'e sabitlenmek yerine resolution parameter'ı ayarlayalım, "doğru" partition'ı bulana kadar $\gamma$ ile oynayalım.

Slayttaki örnekte tek bir link'le bağlı, **çok farklı büyüklükte** iki yapı var: büyük, çok yoğun bir clique ve küçük clique'lerden oluşan seyrek bir grup. Üç farklı $\gamma$ için sonuç:

- **Düşük $\gamma$:** Büyük clique tek parça (doğru), ama küçük clique'ler tek bir community'ye yapışmış (yanlış).
- **Orta $\gamma$:** Küçük clique'ler hâlâ birleşik, büyük clique ise parçalanmaya başlamış (iki tarafta da yanlış).
- **Yüksek $\gamma$:** Küçük clique'ler nihayet ayrılmış (doğru), ama büyük clique paramparça olmuş (yanlış).

Sonuç slaytın altında yazıyor: **Hiçbir $\gamma$ "doğru" partition'ı vermez.** Çünkü $\gamma$ ağın tamamı için **tek bir** ölçek belirler; ağda aynı anda hem büyük hem küçük community'ler varsa tek bir ölçek ikisine birden uymaz.

#### Pratikte ne yapılır?

- Modularity ile bulduğun **büyük community'leri alıp** algoritmayı onların üzerinde yeniden çalıştır (yukarıdaki fizik arşivi örneğinde yapılan tam olarak bu).
- Birden fazla $\gamma$ değeri dene ve sonuçların ne kadar stabil olduğuna bak.
- Modularity'ye dayanmayan bir yöntemle (Infomap gibi) çapraz kontrol yap.
- Modularity'nin diğer kusurlarını da aklında tut: Maksimuma çok yakın modularity'ye sahip **çok sayıda farklı** partition olabilir (modularity plateau), ve **random ağlarda bile** yüksek modularity'li partition'lar bulunabilir. İkincisi, modularity'yi motive eden random hypothesis (H4) ile çelişen rahatsız edici bir bulgudur.

### Infomap ve map equation

Modularity "link yoğunluğuna" bakıyordu. **Infomap** (Rosvall ve Bergstrom, 2008) bambaşka bir yerden yaklaşır: **bilgi akışı**. Slaytın tanımı: *Infomap, ağdaki bilgi akışının bir tarifini information theory araçlarıyla en iyi şekilde sıkıştırarak (optimally compressing) ağı modüllere ayırır.*

#### Fikir: random walker'ın yolunu en kısa şekilde tarif etmek

Ağ üzerinde rastgele dolaşan bir **random walker** düşün. Bu walker'ın izlediği yolu birine telefonda tarif etmek istiyorsun ve mümkün olan **en az bit** ile yapmak istiyorsun.

![Infomap: (A) random walker'ın yolu, (B) her node'a tek seviyeli Huffman kodu, (C) iki seviyeli kod: modül adları + modül içinde tekrar kullanılan node kodları, (D) sadece modül seviyesi](../../../NetSci/fig/w9_infomap.png)

Figürdeki dört panel:

- **(A)** Turuncu çizgi, random walker'ın ağ üzerindeki örnek yolu.
- **(B) Tek seviyeli kodlama:** Her node'a benzersiz bir isim (binary kod) ver. Kodlar **Huffman coding** ile üretilir: walker'ın sık ziyaret ettiği node'lar kısa, nadir ziyaret ettikleri uzun kod alır. Bu şekilde örnek yol **314 bit** tutar.
- **(C) İki seviyeli kodlama:** Ağı modüllere ayır. Her **modüle** bir isim ver, modül **içindeki** node'lara ise kısa kodlar ver ve bu kısa kodları **farklı modüllerde tekrar kullan**. Ayrıca her modüle bir **exit code** (çıkış kodu) ver. Aynı yol bu sefer **243 bit** tutar; ortalamada yaklaşık **yüzde 32 daha kısa**.
- **(D)** Node isimlerini atıp sadece modül isimlerini bırakırsan, ağın kaba taneli (coarse-grained) haritasını elde edersin: bu harita zaten community yapısıdır.

İki seviyeli kod neden daha kısa? Çünkü walker bir community'ye girdiğinde orada **uzun süre takılıp kalır** (içeride çok link, dışarıya az link). Modül adını bir kez söylersin, sonra uzun süre sadece kısa node kodlarını kullanırsın.

Bunu şöyle düşün: Adres tarifi. Türkiye'deki her sokağa benzersiz bir isim vermek zorunda olsaydın isimler çok uzun olurdu. Onun yerine şehir adı + sokak adı kullanırız ve "Atatürk Caddesi" her şehirde tekrar kullanılabilir. Bir kargocu gün boyu aynı şehrin içinde dolaşıyorsa "İzmir" demen bir kez yeter, sonra sadece sokak adlarını söylersin. Şehir sınırlarını (modülleri) ne kadar iyi çizersen, kargocunun güzergâhını o kadar kısa tarif edersin. Infomap'in aradığı şey, **tarifi en kısa yapan sınırlardır**.

#### Map equation

Bir $\mathsf{M}$ partition'ı ($m$ modül) için, random walker'ın bir adımını tarif etmek için gereken **ortalama bit sayısı**:

$$L(\mathsf{M}) = q_{\curvearrowright}\,H(\mathcal{Q}) + \sum_{i=1}^{m} p_{\circlearrowright}^{\,i}\,H(\mathcal{P}^{i})$$

- **Birinci terim — movement between modules (modüller arası hareket):**
  - $q_{\curvearrowright}$: walker'ın bir adımda **modül değiştirme** olasılığı.
  - $H(\mathcal{Q})$: modül adlarının (index codebook) entropy'si; yani bir modül adını söylemek için gereken ortalama bit.
- **İkinci terim — movement within modules (modül içi hareket):**
  - $p_{\circlearrowright}^{\,i}$: walker'ın $i$ modülünün codebook'unu kullanma oranı ($i$ içinde geçirdiği adımlar + $i$'den çıkış).
  - $H(\mathcal{P}^{i})$: $i$ modülünün içindeki hareketlerin entropy'si (node kodları + exit code).

Amaç: $L(\mathsf{M})$'yi **minimize** eden partition'ı bulmak. İki terim arasında bir **trade-off** vardır:

- Çok sayıda küçük modül → modül içi kodlar kısa (ikinci terim küçük) ama walker sürekli modül değiştirir (birinci terim büyük).
- Az sayıda büyük modül → modül değiştirme nadir (birinci terim küçük) ama modül içi kodlar uzar (ikinci terim büyük).

Slaytlardaki animasyon (5 kare) aynı 25 node'luk ağ üzerinde modülleri adım adım oluşturup bu trade-off'u gösteriyor:

| Kare | Durum | Between modules | Within modules | $L(\mathsf{M})$ |
|---|---|---|---|---|
| 1 | Her node ayrı modül | 4.53 | 2.00 | 6.53 bit |
| 2 | İlk küçük modül (yeşil, 3 node) oluştu | 3.98 | 2.15 | 6.13 bit |
| 3 | Kırmızı, yeşil ve mavi modüller oluştu | 1.59 | 2.46 | 4.05 bit |
| 4 | Turuncu modül oluşmaya başladı | 0.75 | 2.73 | 3.48 bit |
| 5 | Dört modül tamamlandı | 0.13 | 2.97 | **3.09 bit** |

Tabloyu okumak: Modüller büyüdükçe "between" terimi 4.53'ten 0.13'e çakılıyor (walker artık neredeyse hiç modül değiştirmiyor), "within" terimi ise 2.00'den 2.97'ye biraz artıyor (modül içi kodlar uzuyor). Toplam 6.53 bitten 3.09 bite, yani yarısından azına iniyor. Minimum, gözle de gördüğümüz dört community'de.

#### Algoritma ve özellikleri

- Infomap, map equation'ı optimize etmek için **Louvain ile aynı prosedürü** kullanır: node'ları komşu modüllere taşı (bu sefer $L$'yi azaltıyorsa), modülleri süper node'lara indirge, tekrarla. Tek fark kalite fonksiyonudur: Louvain $M$'yi maksimize eder, Infomap $L$'yi minimize eder.
- Complexity'si $O(N\log N)$ mertebesindedir; Louvain ile birlikte en ölçeklenebilir iki yöntemdir.
- **Directed ve weighted** ağlarda doğal olarak çalışır; çünkü random walker link yönünü ve ağırlığını zaten takip eder. Akışın önemli olduğu ağlarda (web, atıf ağları, ulaşım) özellikle uygundur.
- Benchmark karşılaştırmalarında (Lancichinetti ve Fortunato, 2009) en iyi performans gösteren yöntemler arasındadır.

| | Modularity (Louvain) | Map equation (Infomap) |
|---|---|---|
| Community tanımı | Random'da beklenenden **daha yoğun** link | Random walker'ın **uzun süre içinde kaldığı** bölge |
| Kalite fonksiyonu | $M$ (maksimize edilir) | $L$ (minimize edilir) |
| Dayandığı araç | Null model (configuration model) | Information theory (entropy, Huffman coding) |
| Directed ağlar | Uyarlama gerekir | Doğal |
| Bilinen kusur | Resolution limit | Akışın anlamsız olduğu ağlarda yorumu zayıf |

Resmî Python paketi `infomap`'tir (`pip install infomap`). Repo README'sindeki quick start, karate club üzerinde çalıştırıp modül sayısını ve codelength'i ($L$) yazdırır:

```python
import networkx as nx
import infomap

graph = nx.karate_club_graph()
result = infomap.run(graph, seed=123, num_trials=20)

print(result.num_top_modules, result.codelength)
print(result.modules())  # {node_id: module_id}
```

> Kaynak: [mapequation/infomap — README.rst, "Quick start with Python"](https://github.com/mapequation/infomap/blob/6f37bdc0bb74eaa78f94c19a767ef2f7640ea057/README.rst?plain=1#L61-L72) — Infomap resmî reposu, `README.rst`

`result.codelength`, yukarıdaki tablonun son sütunudur: bulunan partition için bit cinsinden $L(\mathsf{M})$.

### Overlapping communities: link communities

Slayt 48, Ahn, Bagrow ve Lehmann'ın 2010 tarihli *Nature* makalesini gösteriyor: *Link communities reveal multiscale complexity in networks.*

Şimdiye kadarki bütün yöntemler bir **partition** üretiyordu: her node **tam olarak bir** community'ye ait. Ama gerçek hayatta bir insan aynı anda ailesinin, iş arkadaşlarının ve hobi grubunun üyesidir. Community'ler **örtüşür (overlap)**.

Makalenin figürünün anlattıkları:

- **(a)** Lokal yapı aslında basittir: tek bir node, ait olduğu community'leri (aile, iş, okul) gayet net görür.
- **(b)** Ama *her* node bu durumdayken global yapı karmakarışık görünür.
- **(c)** Yaygın overlap, hiyerarşik organizasyonun bulunmasını engeller: bir node, node dendrogram'ının birden fazla yaprağında aynı anda bulunamaz; dolayısıyla tek bir ağaç bütün hiyerarşiyi kodlayamaz.
- **(d, e)** Çözüm: node'ları değil **link'leri** kümelemek. Link'ler arasındaki benzerlik matrisi ve **link dendrogram'ı** kurulur.
- **(f)** Kelime çağrışım ağında "Newton" kelimesinin etrafındaki link community'leri: "Newton, gravity, apple", "Science, scientists", "Smart, intellect, scientists", "Clever, wit" gibi kavram grupları; Newton bunların birkaçına birden aittir.

Ana fikir: Bir node birçok community'ye ait olabilir ama bir **link** genellikle **tek bir** ilişkiyi temsil eder (seninle annen arasındaki link "aile"dir, seninle patronun arasındaki link "iş"tir). O hâlde link'leri partition'la; node'lar, link'lerinin ait olduğu bütün community'lerin üyesi olur ve overlap kendiliğinden ortaya çıkar. Yöntem aslında bildiğimiz agglomerative hierarchical clustering'dir, sadece node'lar yerine link'lere uygulanır; complexity'si $O(N^2)$'dir.

Bunu şöyle düşün: İnsanları tek bir WhatsApp grubuna koymaya çalışmak yerine, *konuşmaları* gruplara ayırıyorsun. Her konuşma tek bir gruba aittir; sen ise konuştuğun bütün grupların üyesisin.

### Who will cluster the clusterers?

Community detection literatüründe yüzlerce algoritma var. Hangisi hangisine benziyor? Michele Coscia (2019) eğlenceli ve öğretici bir şey yaptı: **community detection algoritmalarının kendisine community detection uyguladı.**

- Onlarca algoritmayı aynı ağlar üzerinde çalıştırdı.
- İki algoritmanın bulduğu partition'lar birbirine ne kadar benziyorsa, bu iki algoritma arasına o kadar güçlü bir link koydu.
- Ortaya çıkan "algoritma benzerlik ağı" üzerinde community detection yaptı.

![Algoritmaların benzerlik ağı: node'lar community detection algoritmaları, link kalınlığı sonuçlarının benzerliği, renkler algoritma aileleri](../../../NetSci/fig/w9_clusterers.png)

Slayt, figürdeki kümeleri dört aileyle etiketliyor: **Centrality-based**, **Overlapping approaches**, **Neighbor similarity** ve **Modularity maximization**. Figürdeki üyelerden okunabilenler:

- **Yeşil küme — modularity maximization:** louvain, fastgreedy, spinglass, netcarto, tabu, extr, msg ... Hepsi modularity'yi optimize ettiği için benzer sonuçlar buluyor.
- **Kırmızı küme — overlapping approaches:** kclique, bigclam, moses, ilcd, olc, hlc, linecomms, demon ... Node'ların birden fazla community'ye ait olmasına izin veren yöntemler.
- **Mavi küme:** infomap, walktrap, edgebetween (Girvan–Newman), labelperc (label propagation), slpa, mcl ... Akış, random walk ve betweenness temelli yöntemler; slayttaki "centrality-based" etiketi büyük ihtimalle bu kümeyi işaret ediyor.
- **Mor küme:** agglomerative, ward, kmeans, dbscan, birch, affinity, meanshift ... Klasik data clustering yöntemleri; "neighbor similarity" etiketi büyük ihtimalle bunlar için.
- **Turuncu küme:** kerlin (Kernighan–Lin), fluid, conga, bnmtf gibi diğer yöntemler.

Mesajlar:

- "Community"nin **tek bir tanımı yoktur**. Farklı algoritma aileleri farklı tanımları optimize eder ve bu yüzden sistematik olarak farklı sonuçlar bulur.
- Aynı aileden iki algoritma denemek sana yeni bilgi vermez; sonuçlarını doğrulamak istiyorsan **farklı ailelerden** yöntemleri karşılaştır (örneğin Louvain + Infomap).
- Algoritma seçimi, "bu ağda community derken neyi kastediyorum?" sorusunun cevabına bağlıdır: yoğunluk mu, akış mı, örtüşen gruplar mı?

**Okuma önerisi (slayt 51).** Dersin son slaytı Santo Fortunato'nun Google Scholar sayfasından üç temel kaynağı gösteriyor: *Community detection in graphs* (Physics Reports, 2010; alanın standart review'u), *Resolution limit in community detection* (Fortunato ve Barthélemy, PNAS, 2007) ve *Community detection algorithms: a comparative analysis* (Lancichinetti ve Fortunato, PRE, 2009).

### Algoritmaların karşılaştırması

| Algoritma | Türü | Ne optimize eder / kullanır | Complexity | Not |
|---|---|---|---|---|
| **Kernighan–Lin** | Graph bisection | Cut size (min) | iterasyon başına $O(N^2\log N)$ mertebesi | Grup sayısı ve büyüklüğü önceden verilmeli |
| **Ravasz** | Hierarchical, agglomerative | Topological overlap + average linkage | $O(N^2)$ | Dendrogram; kesim yeri belirsiz |
| **Girvan–Newman** | Hierarchical, divisive | Link betweenness (köprüleri kaldır) | $O(L^2N)$; sparse'ta $O(N^3)$ | Küçük ağlar için; tarihsel olarak çok önemli |
| **Greedy modularity** (Newman 2004) | Modularity optimization | $M$ (max), community birleştirme | $O[(L+N)N]$; sparse'ta $O(N^2)$ | En iyi kesimi $M$ ile seçer |
| **Greedy, optimized** (Clauset–Newman–Moore) | Modularity optimization | $M$ (max) | $O(N\log^2 N)$ | NetworkX `greedy_modularity_communities` |
| **Louvain** | Modularity optimization | $M$ (max), lokal taşıma + aggregation | pratikte $\sim O(L)$ | Çok hızlı; resolution limit; Leiden ile iyileştirildi |
| **Infomap** | Flow optimization | Map equation $L$ (min) | $O(N\log N)$ | Directed / weighted ağlarda doğal |
| **Link clustering** (Ahn et al.) | Hierarchical, agglomerative; overlapping | Link benzerliği | $O(N^2)$ | Overlapping community'ler |

Kernighan–Lin satırındaki complexity Barabási'nin tablosunda yer almaz; orijinal makaledeki (Kernighan ve Lin, 1970) tahmine dayanır. Diğer satırlar Barabási Table 9.1 ve ilgili bölümlerle uyumludur.

### Sık yapılan hatalar / sınav tuzakları

- **Strong vs. weak community'yi karıştırmak.** Strong: koşul **her node için tek tek** ($k_i^{int}>k_i^{ext}$). Weak: koşul **toplamlar için** ($\sum k_i^{int}>\sum k_i^{ext}$). Her strong community weak'tir, tersi doğru değildir.
- **Clique = community sanmak.** Clique fazla katı bir tanımdır; community'lerin çoğu complete subgraph değildir ve clique bulmak NP-complete'tir.
- **Graph partitioning ile community detection'ı aynı şey sanmak.** Partitioning'de grup sayısı ve büyüklüğü **verilir**; community detection'da ikisi de **bilinmez**.
- **Bisection sayısını yanlış hatırlamak.** $N=10$ için $\binom{10}{5}=252$ (256 değil); $N=100$ için yaklaşık $10^{29}$. Büyüme **üsteldir**; Bell number ise üstelden bile hızlı büyür.
- **Bell number'ı bisection sayısıyla karıştırmak.** Bisection: tam iki eşit grup. Bell number: grup sayısı ve büyüklüğü serbest, **bütün** olası partition'lar.
- **Topological overlap'te +1'i unutmak.** $J_N(i,j)$ ortak komşu sayısıdır **artı** aralarında doğrudan link varsa 1. Paydada degree'lerin **küçüğü** vardır.
- **Linkage türlerini ters ezberlemek.** Mesafe üzerinden: single = **en yakın** çift (min), complete = **en uzak** çift (max), average = ortalama. Örnekte 1.59 / 3.97 / 2.84.
- **Girvan–Newman'da betweenness'i bir kez hesaplamak.** Her link kaldırıldıktan sonra **yeniden** hesaplanmalıdır; algoritmayı $O(N^3)$ yapan da budur.
- **Agglomerative ve divisive'de ölçünün yönünü karıştırmak.** Agglomerative'de similarity **aynı** community'deki çiftler için yüksektir (en yükseği **birleştir**). Divisive'de centrality community'ler **arası** link'ler için yüksektir (en yükseği **kaldır**).
- **Dendrogram tek bir partition verir sanmak.** Dendrogram bir partition *ailesi* verir; hangi seviyenin en iyi olduğunu söylemek için modularity gibi ayrı bir ölçü gerekir.
- **$C(k)\sim k^{-1}$'i yanlış yorumlamak.** Bu, hub'ların clustering coefficient'inin **düşük** olduğunu söyler (hub'lar community'leri birbirine bağlar). Hierarchical modularity'nin imzasıdır; Erdős–Rényi ve Barabási–Albert modellerinde $C(k)$ düzdür.
- **Modularity'nin özel değerlerini karıştırmak.** Tek community → $M=0$ (her zaman). Her node ayrı community → $M<0$. Maksimum 1'i geçemez.
- **Modularity formülünde $k_c$'yi yanlış almak.** $k_c$ community'deki node'ların **toplam degree'sidir** (dışarıya giden link'ler dahil), iç link sayısının iki katı değil. Payda $2L$'dir.
- **Yüksek modularity = kesin community yapısı sanmak.** Random ağlarda bile yüksek modularity'li partition bulunabilir; modularity değerleri ağ büyüklüğüne bağlıdır.
- **Resolution limit'i community'nin özelliği sanmak.** Eşik $k\le\sqrt{2L}$ **ağın toplam link sayısına** bağlıdır. Aynı community küçük ağda bulunur, büyük ağda bulunmaz. Ve $\gamma$ ile oynamak her zaman çözüm değildir (farklı büyüklükte clique'ler örneği).
- **Louvain'in deterministik olduğunu sanmak.** Node sırası sonucu değiştirir; `seed` vermeden iki çalıştırma farklı partition verebilir.
- **Map equation'ı maksimize etmeye çalışmak.** Modularity **maksimize**, map equation (codelength) **minimize** edilir.
- **Map equation'daki iki terimi karıştırmak.** Birinci terim modüller **arası** hareket, ikinci terim modül **içi** hareket. Modüller büyüdükçe birincisi düşer, ikincisi artar.

### Endüstride

- **Araçlar.**
  - **NetworkX** (`nx.community`): öğrenme ve küçük / orta ağlar (on binlerce node) için. Louvain, Leiden, greedy modularity, Girvan–Newman, label propagation, Kernighan–Lin hepsi hazır.
  - **python-igraph** ve **leidenalg**: C tabanlı, milyonlarca link'te rahat çalışır; `community_multilevel` (Louvain), `community_leiden`, `community_infomap`, `community_edge_betweenness`.
  - **infomap**: map equation'ın resmî implementasyonu (CLI + Python).
  - **graph-tool**: stochastic block model tabanlı, istatistiksel olarak daha sağlam community inference.
  - **Büyük ölçek:** Neo4j Graph Data Science (Louvain, Leiden, Label Propagation), Spark GraphFrames (Label Propagation), GPU üzerinde RAPIDS cuGraph (Louvain, Leiden).
  - **Görselleştirme:** Gephi'deki "Modularity" butonu Louvain çalıştırır.
- **Pratik varsayılan.** Bugün çoğu ekip ilk denemede **Leiden** (ya da Louvain) kullanır: hızlıdır, parametresi azdır. Sonuçlar Infomap ile çapraz kontrol edilir.
- **Kullanım alanları.**
  - **Fraud detection:** Birbirine sıkı bağlı ama dışarıyla az etkileşen hesap grupları (fraud ring) tipik bir community imzasıdır.
  - **Recommendation ve müşteri segmentasyonu:** Kullanıcı–ürün ya da kullanıcı–kullanıcı ağlarında community'ler "benzer zevk" gruplarını verir.
  - **Sosyal medya analizi:** Echo chamber'lar, kutuplaşma, koordineli bot ağlarının tespiti.
  - **Biyoinformatik:** Protein–protein etkileşim ağlarında fonksiyonel modüller, hastalık modülleri; single-cell RNA-seq analizinde hücre tiplerini bulmak için standart yöntem Leiden clustering'dir (Scanpy, Seurat).
  - **Altyapı ve yazılım:** Büyük bir graph'ı makinelere bölmek (graph partitioning; METIS, Kernighan–Lin'in torunlarıdır), mikroservis sınırlarını bağımlılık graph'ından çıkarmak, VLSI çip yerleşimi.
  - **Data engineering:** Entity resolution'da (aynı müşteriye ait kayıtları birleştirme) "eşleşme graph'ı" üzerinde connected components ya da community detection kullanılır.
- **Pratik uyarılar.**
  - `seed` sabitle ve algoritmayı birkaç kez çalıştır; sonuçların ne kadar stabil olduğuna bak.
  - Ground truth varsa bulduğun partition'ı NMI ya da ARI ile kıyasla; yoksa modularity'ye tek başına güvenme.
  - Çok büyük ağlarda devasa bir "her şey" community'si çıkıyorsa resolution limit'ten şüphelen: `resolution` parametresini artır ya da büyük community'leri alıp yeniden böl.
  - Directed ve akış anlamı taşıyan ağlarda (ödeme akışı, tıklama akışı) Infomap çoğu zaman modularity'den daha anlamlı sonuç verir.

### Kaynaklar

- Barabási, A.-L. (2016). *Network Science*, Chapter 9: Communities. Cambridge University Press. Açık erişim: <http://networksciencebook.com/chapter/9>
- Zachary, W. W. (1977). An information flow model for conflict and fission in small groups. *Journal of Anthropological Research*, 33(4), 452–473. <https://doi.org/10.1086/jar.33.4.3629752>
- Kernighan, B. W., & Lin, S. (1970). An efficient heuristic procedure for partitioning graphs. *Bell System Technical Journal*, 49(2), 291–307. <https://doi.org/10.1002/j.1538-7305.1970.tb01770.x>
- Ravasz, E., Somera, A. L., Mongru, D. A., Oltvai, Z. N., & Barabási, A.-L. (2002). Hierarchical organization of modularity in metabolic networks. *Science*, 297(5586), 1551–1555. <https://doi.org/10.1126/science.1073374> (arXiv: <https://arxiv.org/abs/cond-mat/0209244>)
- Ravasz, E., & Barabási, A.-L. (2003). Hierarchical organization in complex networks. *Physical Review E*, 67, 026112. <https://doi.org/10.1103/PhysRevE.67.026112> (arXiv: <https://arxiv.org/abs/cond-mat/0206130>)
- Girvan, M., & Newman, M. E. J. (2002). Community structure in social and biological networks. *PNAS*, 99(12), 7821–7826. <https://doi.org/10.1073/pnas.122653799> (arXiv: <https://arxiv.org/abs/cond-mat/0112110>)
- Newman, M. E. J., & Girvan, M. (2004). Finding and evaluating community structure in networks. *Physical Review E*, 69, 026113. <https://doi.org/10.1103/PhysRevE.69.026113> (arXiv: <https://arxiv.org/abs/cond-mat/0308217>)
- Newman, M. E. J. (2004). Fast algorithm for detecting community structure in networks. *Physical Review E*, 69, 066133. <https://doi.org/10.1103/PhysRevE.69.066133> (arXiv: <https://arxiv.org/abs/cond-mat/0309508>)
- Clauset, A., Newman, M. E. J., & Moore, C. (2004). Finding community structure in very large networks. *Physical Review E*, 70, 066111. <https://doi.org/10.1103/PhysRevE.70.066111> (arXiv: <https://arxiv.org/abs/cond-mat/0408187>)
- Reichardt, J., & Bornholdt, S. (2006). Statistical mechanics of community detection. *Physical Review E*, 74, 016110. arXiv: <https://arxiv.org/abs/cond-mat/0603718>
- Fortunato, S., & Barthélemy, M. (2007). Resolution limit in community detection. *PNAS*, 104(1), 36–41. <https://doi.org/10.1073/pnas.0605965104> (arXiv: <https://arxiv.org/abs/physics/0607100>)
- Brandes, U., Delling, D., Gaertler, M., Görke, R., Hoefer, M., Nikoloski, Z., & Wagner, D. (2008). On modularity clustering. *IEEE Transactions on Knowledge and Data Engineering*, 20(2), 172–188. <https://doi.org/10.1109/TKDE.2007.190689> (ön çalışma, arXiv: "Maximizing Modularity is hard", <https://arxiv.org/abs/physics/0608255>)
- Blondel, V. D., Guillaume, J.-L., Lambiotte, R., & Lefebvre, E. (2008). Fast unfolding of communities in large networks. *Journal of Statistical Mechanics: Theory and Experiment*, P10008. <https://doi.org/10.1088/1742-5468/2008/10/P10008> (arXiv: <https://arxiv.org/abs/0803.0476>)
- Rosvall, M., & Bergstrom, C. T. (2008). Maps of random walks on complex networks reveal community structure. *PNAS*, 105(4), 1118–1123. <https://doi.org/10.1073/pnas.0706851105> (arXiv: <https://arxiv.org/abs/0707.0609>)
- Lancichinetti, A., & Fortunato, S. (2009). Community detection algorithms: a comparative analysis. *Physical Review E*, 80, 056117. arXiv: <https://arxiv.org/abs/0908.1062>
- Fortunato, S. (2010). Community detection in graphs. *Physics Reports*, 486(3–5), 75–174. <https://doi.org/10.1016/j.physrep.2009.11.002> (arXiv: <https://arxiv.org/abs/0906.0612>)
- Ahn, Y.-Y., Bagrow, J. P., & Lehmann, S. (2010). Link communities reveal multiscale complexity in networks. *Nature*, 466, 761–764. <https://doi.org/10.1038/nature09182> (arXiv: <https://arxiv.org/abs/0903.3178>)
- Traag, V. A., Van Dooren, P., & Nesterov, Y. (2011). Narrow scope for resolution-limit-free community detection. *Physical Review E*, 84, 016114. arXiv: <https://arxiv.org/abs/1104.3083>
- Traag, V. A., Waltman, L., & van Eck, N. J. (2019). From Louvain to Leiden: guaranteeing well-connected communities. *Scientific Reports*, 9, 5233. <https://doi.org/10.1038/s41598-019-41695-z> (arXiv: <https://arxiv.org/abs/1810.08473>)
- Coscia, M. (2019). Discovering communities of community discovery. *Proceedings of the 2019 IEEE/ACM International Conference on Advances in Social Networks Analysis and Mining (ASONAM)*. arXiv: <https://arxiv.org/abs/1907.02277>; yazarın blog yazısı: <http://www.michelecoscia.com/?p=1709>
- Infomap ve map equation: <https://www.mapequation.org/infomap/>; kaynak kod: <https://github.com/mapequation/infomap>
- NetworkX community modülü: <https://networkx.org/documentation/stable/reference/algorithms/community.html>
- Zachary's Karate Club Club: <https://networkkarate.tumblr.com/>
