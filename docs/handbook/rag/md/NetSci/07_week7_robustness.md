---
course: NetSci
course_title: "Network Science (CS 414)"
title: "Week 7 — Resilience and Network Robustness"
language: tr
source: NetSci/07_week7_robustness.md
covers:
  - "**Robustness** nedir, neden bir network sorusudur; Paul Baran'ın centralized / decentralized / distributed topolojileri ve 2003 Northeast Blackout örneği."
  - "**Percolation theory**: site vs. bond percolation, critical threshold $p_c$, üç temel büyüklük ($\\langle s\\rangle$, $P_\\infty$, $\\xi$), critical exponent'ler ve universality."
  - "**Inverse percolation**: node silerek network'ü parçalamak, critical threshold $f_c$; random network'ler için sonuç."
  - "**Molloy-Reed criterion** ($\\kappa=\\langle k^2\\rangle/\\langle k\\rangle>2$) türetmesi, $f_c$ formülü, scale-free network'lerin random failure'a dayanıklılığı ve hub'lara yönelik attack'e kırılganlığı (\"robust yet fragile\")."
  - "**Cascading failures**: blackout, Twitter, deprem verilerinde power law; avalanche exponent tablosu."
  - "Cascade modelleri: **Watts failure propagation (threshold) model**, branching model, ve **Lazarus effect**."
sections:
  - {line: 40, title: "1. Giriş: Robustness neden bir network sorusu?"}
  - {line: 105, title: "2. Percolation Theory"}
  - {line: 276, title: "3. Network Breakdown: Inverse Percolation"}
  - {line: 302, title: "4. Robustness of Scale-free Networks"}
  - {line: 560, title: "5. Cascading Failures: Empirical Results"}
  - {line: 627, title: "6. Modeling Cascading Failures"}
  - {line: 759, title: "7. Lazarus Effect ve cascade'leri durdurmak"}
  - {line: 781, title: "Sık yapılan hatalar / sınav tuzakları"}
  - {line: 796, title: "Endüstride"}
  - {line: 807, title: "Kaynaklar"}
---

## Week 7 — Resilience and Network Robustness

**Bu bölümde:**

- **Robustness** nedir, neden bir network sorusudur; Paul Baran'ın centralized / decentralized / distributed topolojileri ve 2003 Northeast Blackout örneği.
- **Percolation theory**: site vs. bond percolation, critical threshold $p_c$, üç temel büyüklük ($\langle s\rangle$, $P_\infty$, $\xi$), critical exponent'ler ve universality.
- **Inverse percolation**: node silerek network'ü parçalamak, critical threshold $f_c$; random network'ler için sonuç.
- **Molloy-Reed criterion** ($\kappa=\langle k^2\rangle/\langle k\rangle>2$) türetmesi, $f_c$ formülü, scale-free network'lerin random failure'a dayanıklılığı ve hub'lara yönelik attack'e kırılganlığı ("robust yet fragile").
- **Cascading failures**: blackout, Twitter, deprem verilerinde power law; avalanche exponent tablosu.
- Cascade modelleri: **Watts failure propagation (threshold) model**, branching model, ve **Lazarus effect**.

> Bu haftanın slaytları Barabási, *Network Science*, Chapter 8'i ("Network Robustness") izliyor. Slaytta sadece başlık/figür olan yerlerde eksik adımlar o bölümden tamamlandı ([Barabási, Ch. 8](http://networksciencebook.com/chapter/8)).

### 1. Giriş: Robustness neden bir network sorusu?

Slaytlar iki görselle açılıyor:

- Taş bir duvarın/merdivenin arasından köklerini salıp büyümüş bir ağaç ve Jurassic Park'tan Ian Malcolm'un repliği: *"Life finds a way."* Mesaj: canlı sistemler, parçaları bozulsa da işlevini sürdürmenin bir yolunu buluyor.
- Üç fotoğraf: bir arı kolonisi, kuraklıktan çatlamış toprak ve bir güneş patlaması (solar flare). Slaytta yazı yok; ama üçü de "karmaşık bir sistemi sarsan şoklar" olarak okunabilir (koloni çöküşü, ekosistem/iklim stresi, elektrik ve haberleşme altyapısını vurabilecek güneş fırtınası).

**Robustness (dayanıklılık)**: Bir sistemin, bazı bileşenleri bozulduğunda (iç veya dış hatalar) temel işlevlerini sürdürebilmesi. Network bağlamında: bazı node'lar ve link'ler eksilse bile network'ün işini görmeye devam etmesi.

Bunu şöyle düşün: Hücrelerimizde her an sayısız protein yanlış katlanıyor, reaksiyonlar kaçıyor; büyük bir şirkette her gün onlarca kişi izinli ya da hasta. Ama ne hücre ölüyor ne şirket duruyor. Buna karşılık arabanın motorundaki tek bir parça bozulunca çekici çağırıyorsun. Aradaki fark, sistemin arkasındaki **network'ün yapısında** saklı.

Barabási bu konuda üç akraba kavramı ayırıyor (Box 8.5):

| Kavram | Anlamı | Benzetme |
|---|---|---|
| **Robustness** | Hatalara rağmen temel işlevi sürdürmek (node/link eksilse de çalışmak) | Bir kaç lambası yansa da yanmaya devam eden avize |
| **Resilience** | Hataya, çalışma biçimini değiştirerek uyum sağlamak (dinamik bir özellik) | Yol kapanınca rotayı değiştiren navigasyon |
| **Redundancy** | Eksilen parçanın yerini alabilecek paralel bileşenlerin/yolların bulunması | Yedek lastik; iki node arasında birden fazla bağımsız path |

Robustness'ın önemsendiği alanlar: biyoloji ve tıp (hangi mutasyon hastalık yapar, hangisi yapmaz), sosyal bilimler ve ekonomi (kıtlık, savaş, kriz karşısında toplumların istikrarı), ekoloji (bir türün yok olması ekosistemi çökertir mi), mühendislik (arıza olsa da çalışan haberleşme sistemleri, uçaklar).

#### 1.1 Hangi topology daha güvenli? (Paul Baran)

Slayttaki soru: *"Which topology is safer for a communication system?"* Üç seçenek var (Baran'ın meşhur şeması; node'lar "station", bağlantılar "link"):

| Topology | Yapı | Zayıf nokta |
|---|---|---|
| **(A) Centralized** | Tek bir merkeze bağlı yıldız (hub-and-spoke) | Merkez node giderse herkesin iletişimi kopar |
| **(B) Decentralized** | Birbirine bağlı birkaç küçük yıldız ("yıldızlardan oluşan daha büyük bir yıldız") | Birkaç yerel merkezi vurmak ağı parçalar |
| **(C) Distributed** | Izgara/mesh benzeri; her node birkaç komşuya bağlı, hub yok | Tek bir kritik nokta yok; alternatif path'ler var |

- 1959'da RAND, genç mühendis Paul Baran'a "Sovyet nükleer saldırısından sağ çıkabilecek bir haberleşme sistemi" tasarlama görevi verdi.
- Baran, dönemin haberleşme ağını "daha büyük bir yıldız şeklinde bağlanmış yıldızlar kümesi" diye tarif etti (bugün scale-free dediğimiz yapının erken bir tarifi) ve bunun saldırı altında yaşayamayacak kadar merkezî olduğu sonucuna vardı. Centralized yapıyı da eledi: tek merkez yok edilirse uç istasyonlar arasındaki iletişim biter.
- Önerisi: **distributed, mesh benzeri** bir mimari. Yeterince redundant olduğu için bazı node'lar bozulsa bile kalan node'lar alternatif path'lerle bağlı kalır.
- İroni: Baran'ın fikirleri ordu tarafından dikkate alınmadı. İnternet on yıl sonra doğduğunda her node'un nereye bağlanacağına kendisinin karar verdiği dağıtık protokollere dayandı; bu da Baran'ın hayal ettiği düzgün mesh yerine **scale-free** bir İnternet'in ortaya çıkmasının yolunu açtı.

Bunu şöyle düşün: Centralized yapı, bütün yolların tek bir köprüden geçtiği şehir gibidir; köprü kapanırsa şehir ikiye bölünür. Distributed yapı ise ızgara planlı bir şehirdir; bir sokak kapanırsa yan sokaktan dolanırsın.

Cevap bu haftanın sonunda netleşecek: "güvenli" olmak, **neye karşı** güvenli olduğuna bağlı (random failure mı, hedefli attack mi).

#### 1.2 Örnek: Northeast Blackout of 2003

![14 Ağustos 2003 kesintisinden önce (sol) ve sonra (sağ) Kuzeydoğu ABD'nin gece uydu görüntüsü](../../../NetSci/fig/w7_blackout_2003.png)

- **Origin**: 14 Ağustos 2003, saat 16:10:39 (EDT). Ontario yönüne doğru 3.500 MW'lık bir power surge iletim şebekesini etkiledi.
- **Consequences**: 265 santralde 508'den fazla üretim birimi devre dışı kaldı. Olaydan dakikalar önce NYISO'nun yönettiği sistem 28.700 MW yük taşıyordu; kesintinin zirvesinde yük 5.716 MW'a düştü: yaklaşık %80 kayıp.
- Barabási'nin anlattığı arka plan: Olayın kaynağı Ohio'daki FirstEnergy kontrol odasında alarm sistemindeki bir yazılım hatasıydı. Alarmı görmeyen operatörler, aşırı yüklenip ağaca değen bir iletim hattından sonra gücü yeniden dağıtmaları gerektiğini fark etmedi. Normalde yönetilebilir yerel bir arıza, Ontario'da tahminen 10 milyon, sekiz ABD eyaletinde 45 milyon kişiyi elektriksiz bırakan bir **cascading failure**'a dönüştü.

Bunu şöyle düşün: Domino taşları. İlk taşın devrilmesi tek başına önemsizdir; felaketi yaratan, her taşın bir sonrakini devirecek kadar yakın dizilmiş olmasıdır. Elektrik depolanamadığı için düşen hattın yükü anında komşu hatlara biner; onlar da kaldıramazsa sıra onlara gelir.

Bu örnek iki soruyu birden açıyor: (1) Kaç node bozulunca network parçalanır? (percolation, Bölüm 2-4) (2) Bir arıza neden ve nasıl yayılır? (cascading failures, Bölüm 5-6).

#### 1.3 Kısa tarihçe ve temel kitaplar

![Percolation'dan robustness'a kısa tarihçe (Barabási, Image 8.27)](../../../NetSci/fig/w7_percolation_timeline.png)

| Yıl | Kim | Ne yaptı |
|---|---|---|
| 1957 | Simon Broadbent, John Hammersley | **Percolation**'ı tanıttılar ve matematiksel kavramlarını kurdular. Teori 1960-70'lerde petrol aramadan süperiletkenliğe pek çok uygulama buldu. |
| 1964 | Paul Baran | Haberleşme ağlarının nükleer saldırıya karşı kırılganlığını inceledi; fazla merkezî olduklarını söyleyip mesh benzeri mimari önerdi. |
| 2000 | Albert, Jeong, Barabási | Complex network'lerin **error and attack tolerance**'ını incelediler: failure'a karşı robust, attack'e karşı fragile. (*Nature* kapağı: "Achilles' heel of the Internet") |
| 2001 | Shlomo Havlin ve ekibi | Robustness ile percolation theory arasındaki formel bağı kurdular; scale-free network'ün percolation threshold'unun degree distribution'ın ilk iki momentiyle belirlendiğini gösterdiler. |

Slaytta önerilen iki kitap: Plischke & Bergersen, *Equilibrium Statistical Physics* (3rd ed., World Scientific) ve Stauffer & Aharony, *Introduction to Percolation Theory* (Revised 2nd ed.). Percolation aslında istatistiksel fiziğin bir alt dalı; phase transition, critical exponent gibi kavramlar oradan geliyor.

### 2. Percolation Theory

Soru: **Bir network'ü izole parçalara bölmek için kaç node silmemiz gerekir?** Örneğin İnternet'teki router'ların yüzde kaçı bozulursa İnternet, birbiriyle konuşamayan bilgisayar adacıklarına dönüşür? Bunun matematiği percolation theory'den geliyor.

#### 2.1 Site percolation vs. bond percolation

![Site percolation (kareler/node'lar dolu-boş) ve bond percolation (kenarlar/link'ler açık-kapalı)](../../../NetSci/fig/w7_site_bond_percolation.png)

- **Site percolation**: Lattice'in her *site*'ı (node'u) birbirinden bağımsız olarak $p$ olasılığıyla "dolu" (occupied), $1-p$ olasılığıyla boştur. Komşu dolu site'lar aynı **cluster**'a aittir.
- **Bond percolation**: Bütün site'lar yerindedir; bu sefer her *bond* (link) $p$ olasılığıyla "açık"tır. Açık bond'larla birbirine ulaşabilen site'lar bir cluster oluşturur.

Bunu şöyle düşün: Bir şehir haritası al. Site percolation'da **kavşakları** rastgele kapatıyorsun (kavşak kapalıysa oradan hiçbir yöne gidemezsin). Bond percolation'da kavşaklar açık ama **sokakları** rastgele kapatıyorsun. Network diliyle: site percolation = node removal, bond percolation = link removal.

"Percolation" kelimesi "süzülme" demek: filtre kahvede su, kahve tanelerinin arasındaki boşluklardan bir uçtan diğer uca yol bulabiliyorsa süzülür. Soru hep aynı: bir uçtan öbür uca kesintisiz bir yol (**spanning / percolating cluster**) var mı?

#### 2.2 Percolation transition: üç temel büyüklük

Barabási'nin kurgusu: Kare bir lattice'in her kesişim noktasına $p$ olasılığıyla bir çakıl taşı (**pebble**) koy. Komşu çakıllar bağlı sayılır ve cluster oluşturur.

![(a) p=0.1: çakılların çoğu izole. (b) p=0.7: çoğu tek bir percolating cluster'da. (c) P-sonsuz, p_c'de sıfırdan yükselir. (d) Ortalama cluster size p_c'de diverge eder.](../../../NetSci/fig/w7_percolation_transition.png)

Kilit gözlem: $p$ arttıkça cluster'lar **yavaş yavaş** büyümez. Geniş bir $p$ aralığında lattice bir sürü minik cluster'la doludur; $p$ kritik bir değere, $p_c$'ye yaklaşınca bu küçük cluster'lar birleşir ve $p_c$'de lattice'i boydan boya kat eden büyük bir cluster doğar. Yani $p_c$'de bir **phase transition** yaşanır (suyun 0 derecede buza dönmesi gibi: sıcaklığı azar azar değiştirirsin, ama davranış bir noktada aniden değişir).

Bu geçişi üç büyüklükle ölçüyoruz:

**1) Average cluster size, $\langle s\rangle$ (slaytta $S$)**: Belirli bir $p$ için tüm *sonlu* cluster'ların ortalama büyüklüğü.

$$\langle s\rangle \sim |p-p_c|^{-\gamma_p}$$

- $p_c$'ye yaklaştıkça ortalama cluster size **diverge eder** (sonsuza gider). Üs negatif olduğu için $|p-p_c|\to 0$ iken ifade patlar.
- Aynı divergence $p_c$'nin üstünde de görülür; orada ortalamayı alırken percolating cluster'ı hesaptan çıkarırız. İki tarafta da aynı $\gamma_p$ geçerlidir.

**2) Order parameter, $P_\infty$**: Rastgele seçilen bir çakılın **en büyük cluster'a** ait olma olasılığı.

$$P_\infty \sim (p-p_c)^{\beta_p}$$

- $p<p_c$ için bütün cluster'lar küçüktür, $P_\infty=0$.
- $p$, $p_c$'yi geçince giant component doğar ve $P_\infty$ sıfırdan sürekli biçimde yükselir.
- "Order parameter" adı fizikten: bir fazda sıfır, diğerinde sıfırdan farklı olan ve hangi fazda olduğumuzu söyleyen büyüklük.

**3) Correlation length, $\xi$**: Aynı cluster'a ait iki çakıl arasındaki ortalama mesafe.

$$\xi \sim |p-p_c|^{-\nu}$$

- $p<p_c$ için bu mesafe sonludur; $p_c$'de diverge eder. Yani $p_c$'de en büyük cluster'ın boyutu sonsuz olur ve lattice'i boydan boya kat edebilir.

Sembol notu: slaytta correlation length $\zeta$ (zeta) ile yazılmış; Barabási ve fizik literatürü $\xi$ (xi) kullanıyor, ikisi aynı şey. $\gamma_p$, $\beta_p$, $\nu$ üslerine **critical exponent** denir; sistemin $p_c$ yakınındaki davranışını belirlerler. ($\gamma_p$'deki $p$ indisi "percolation" demek; degree exponent $\gamma$ ile karışmasın.)

Bunu şöyle düşün: Bir partide insanlar rastgele tanışıyor. Az tanışma varken ikili-üçlü küçük sohbet grupları var (küçük cluster'lar). Tanışmalar arttıkça gruplar büyüyor; bir noktada, birkaç tanışma daha eklenince salonun bir ucundan öbür ucuna uzanan tek bir dev sohbet grubu oluşuyor. O eşik $p_c$.

#### 2.3 Forest fire benzetmesi

![Kritik noktanın çevresinde en büyük cluster (siyah): p=0.55 (sağ), p=0.593 (orta), p=0.62 (sol). Slayttaki görsel yatay olarak ters basılmış; orijinalde (a) p=0.55 solda.](../../../NetSci/fig/w7_forest_fire.png)

Her çakıl bir ağaç, lattice bir orman olsun. Bir ağaç tutuşursa komşularını tutuşturur; yanan hiçbir ağacın yanmamış komşusu kalmayana kadar yangın sürer. Soru: Rastgele bir ağacı tutuşturursak ormanın ne kadarı yanar ve yangın ne kadar sürer? Cevap ağaç yoğunluğuna, yani $p$'ye bağlı:

- **$p$ küçük ($p=0.55$)**: Orman küçük ağaç adacıklarından oluşur. Yangın en fazla bir adacığı yakar ve **çabuk söner**.
- **$p$ büyük ($p=0.62$)**: Ağaçların çoğu tek bir büyük cluster'dadır. Yangın yoğun ormanı **hızla süpürür**, yine çabuk biter.
- **$p=p_c\approx 0.593$**: Giant component, birçok küçük cluster'ın birleşmesiyle *henüz* doğmuştur; gevşek, dolambaçlı bir yapıdır. Yangın bütün ağaçlara ulaşmak için uzun, kıvrımlı bir yol izlemek zorundadır; bu yüzden **yangının bitmesi en uzun burada sürer**.

Slayttaki iki video da aynı şeyi canlandırıyor: Nils Berglund'un "Percolation" animasyonu (bond percolation'da $p$ artarken bir kenardan yayılan cluster; karede $p\approx 0.456$) ve bir "Percolation simulation" videosu ($200\times200$ lattice, $p=0.560$; en büyük 30 cluster renklendirilmiş, en büyüğü beyaz).

![200x200 lattice'te p=0.560 iken en büyük 30 cluster (en büyüğü beyaz): p_c'ye yaklaşırken cluster'lar dallı budaklı ve iç içe](../../../NetSci/fig/w7_percolation_simulation.png)

Sonraki iki slayt yalnızca birer video karesi: Sasquatch müzik festivalinde tek başına dans etmeye başlayan adamın etrafında dakikalar içinde koca bir kalabalığın toplanması ve asansörde herkes ters dönünce denek kişinin de dönmesi (grup baskısı / conformity deneyi). Slaytta açıklama yok; derste percolation'ın ve threshold davranışının **sosyal karşılığı** olarak gösterilmiş olmalı: katılanların oranı bir eşiği geçince davranış bir anda bütün gruba yayılıyor. Bu fikrin modeli Bölüm 6'daki Watts threshold modelidir.

#### 2.4 Soru: 1D graph'ta percolation için $p_c$ ne olmalı?

Slayttaki soru: *"What should be the value of $p_c$ to have percolation on 1d graph?"*

Cevap: $p_c=1$.

- 1D lattice bir zincirdir: her site'ın sadece sağında ve solunda birer komşusu var. Bir uçtan öbür uca ulaşmanın **tek bir yolu** var ve o yoldaki *her* site dolu olmalı.
- $L$ uzunluğunda bir zincirin tamamının dolu olma olasılığı:

$$P(\text{spanning})=p^{L}$$

- $p<1$ ise $L\to\infty$ iken $p^{L}\to 0$. Tek bir boş site zinciri koparır ve etrafından dolanacak alternatif path yoktur. Dolayısıyla sonsuz zincirde percolation ancak $p=1$'de olur.

Bunu şöyle düşün: Tek şeritli, sapağı olmayan bir dağ yolu. Yolun herhangi bir yerinde tek bir heyelan olması yolu tamamen kapatır. İki boyutlu bir şehirde ise kapalı sokağın etrafından dolanırsın; bu yüzden 2D'de $p_c<1$. Boyut (ve komşu sayısı) arttıkça alternatif yol çoğalır, $p_c$ düşer. Farklı lattice'lerin threshold değerleri için slaytın verdiği kaynak: [Wikipedia, Percolation threshold](https://en.wikipedia.org/wiki/Percolation_threshold).

#### 2.5 Critical exponents ve universality

Percolation theory'nin en şaşırtıcı öngörüsü: critical exponent'ler **universal**'dır; lattice'in türünden ve $p_c$'nin tam değerinden bağımsızdır.

- **$p_c$ universal değildir, lattice türüne bağlıdır.** 2D kare lattice'te $p_c\approx 0.593$; 2D triangular lattice'te $p_c=1/2$ (site percolation).
- **$p_c$ boyutla da değişir.** Kare lattice ($d=2$) için $p_c\approx 0.593$; simple cubic lattice ($d=3$) için $p_c\approx 0.3116$. Yani 3 boyutta percolation transition'a ulaşmak için node'ların daha küçük bir kısmını doldurmak yeter (daha çok komşu, daha çok alternatif yol).
- **Critical exponent'ler lattice türüne değil, sadece boyuta bağlıdır.**

| Boyut | $\gamma_p$ | $\beta_p$ | $\nu$ |
|---|---|---|---|
| $d=2$ (her lattice) | $43/18$ | $5/36$ | $4/3$ |
| $d=3$ | $1.80$ | $0.41$ | $0.88$ |
| $d>6$ (ve random network) | $1$ | $1$ | $1/2$ |

- $d>6$ için üsler artık $d$'ye de bağlı değildir (mean-field değerleri).

Bunu şöyle düşün: Su 100 derecede, alkol 78 derecede kaynar; kaynama **sıcaklığı** maddeye özgüdür ($p_c$ gibi). Ama kaynama noktasına yaklaşırken yoğunluğun, kabarcıkların nasıl davrandığını anlatan matematiksel **biçim** bütün sıvılarda aynıdır (critical exponent'ler gibi). Ayrıntılar değişir, davranışın şekli değişmez.

Critical exponent'lerin ne anlama geldiği ve veriden nasıl ölçüldüğü (log-log plot, finite-size scaling) Week 8'in konusu.

#### 2.6 Kod: giant component'in doğuşu

Network'te "cluster" dediğimiz şey connected component'tir. NetworkX'te component'leri bulmanın standart yolu:

```python
>>> G = nx.path_graph(4)
>>> nx.add_path(G, [10, 11, 12])
>>> [len(c) for c in sorted(nx.connected_components(G), key=len, reverse=True)]
[4, 3]
>>> largest_cc = max(nx.connected_components(G), key=len)
>>> S = [G.subgraph(c).copy() for c in nx.connected_components(G)]
```

> Kaynak: [connected_components — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.components.connected_components.html) — NetworkX 3.7, `networkx.algorithms.components.connected_components`, Examples bölümü

Random network üretirken kullanacağımız fonksiyonun üç adı var; hepsi aynı $G(n,p)$ modeli:

```python
>>> nx.binomial_graph is nx.gnp_random_graph
True
>>> nx.erdos_renyi_graph is nx.gnp_random_graph
True
```

> Kaynak: [gnp_random_graph — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/generated/networkx.generators.random_graphs.gnp_random_graph.html) — NetworkX 3.7, `gnp_random_graph(n, p, seed=None, directed=False, *, create_using=None)`, Examples bölümü

NetworkX galerisindeki "Giant Component" örneği, percolation transition'ın random graph'taki karşılığını çiziyor: $p$ eşiği geçince giant component'in aniden ortaya çıkışı (Week 3'teki $\langle k\rangle=1$ eşiği).

```python
import math
import matplotlib.pyplot as plt
import networkx as nx

n = 150  # 150 nodes
# p value at which giant component (of size log(n) nodes) is expected
p_giant = 1.0 / (n - 1)
# p value at which graph is expected to become completely connected
p_conn = math.log(n) / n
# the following range of p values should be close to the threshold
pvals = [0.003, 0.006, 0.008, 0.015]
fig, axes = plt.subplots(2, 2)
for p, ax, seed in zip(pvals, axes.ravel(), range(len(pvals))):
    #### generate graph ####
    G = nx.binomial_graph(n, p, seed=seed)
    # identify connected/disconnected nodes
    connected = [n for n, d in G.degree() if d > 0]
    disconnected = list(set(G.nodes()) - set(connected))
    # identify largest connected component
    Gcc = sorted(nx.connected_components(G), key=len, reverse=True)
    G0 = G.subgraph(Gcc[0])
    #### draw graph ####
    pos = nx.nx_agraph.graphviz_layout(G)
    ax.set_title(f"p = {p:.3f}")
    # draw largest connected component
    options = {"ax": ax, "edge_color": "tab:red"}
    nx.draw_networkx_edges(G0, pos, width=6.0, **options)
    # draw other connected components
    for Gi in Gcc[1:]:
        if len(Gi) > 1:
            nx.draw_networkx_edges(G.subgraph(Gi), pos, alpha=0.3, width=5.0, **options)
    # draw connected/disconnected nodes
    options = {"ax": ax, "node_size": 30, "edgecolors": "white"}
    nx.draw(G, pos, nodelist=connected, **options)
    nx.draw(G, pos, nodelist=disconnected, alpha=0.25, **options)
fig.tight_layout()
plt.show()
```

> Kaynak: [Giant Component — NetworkX 3.7 documentation (Gallery)](https://networkx.org/documentation/stable/auto_examples/graphviz_layout/plot_giant_component.html) — NetworkX 3.7 örnek galerisi, `plot_giant_component.py` (Graphviz ve PyGraphviz gerektirir)

### 3. Network Breakdown: Inverse Percolation

Robustness'ta asıl ilgilendiğimiz, node'ların **bozulmasının** network bütünlüğüne etkisi. Percolation'ı tersinden oynatıyoruz:

- Kare lattice'i, node'ları kesişim noktaları olan bir network olarak düşün. Başta hepsi yerinde.
- Node'ların $f$ kadarlık bir kesrini (fraction) rastgele sil ve kalan node'ların oluşturduğu en büyük component'in büyüklüğüne bak.
- İki süreç birbirine birebir eşlenir: $f=1-p$. Çakıl koymak yerine çakıl kaldırıyoruz.

Slayttaki grafik ($P_\infty$ dikey eksende, $f$ yatay eksende) üç rejimi gösteriyor:

| Rejim | Durum | $P_\infty$ |
|---|---|---|
| $0<f<f_c$ | Giant component **var**. Eksik node'lar az hasar verir (örnek panel: $f=0.1$). | $P_\infty\sim|f-f_c|^{\beta}$ |
| $f=f_c$ | Giant component **yok olur**. | $0$'a düşer |
| $f>f_c$ | Lattice çok sayıda minik component'e bölünür (örnek panel: $f=0.8$). | $0$ |

En önemli mesaj: **Parçalanma kademeli değildir.** Küçük bir node kesrini silmek network'e sınırlı zarar verir; ama silinen kesir $f_c$ kritik eşiğine ulaşınca network aniden bağlantısız parçalara ayrılır. Yani random node failure'lar, bağlı bir network'ten parçalanmış bir network'e bir **phase transition** yaratır. Bu çöküşü tarif eden critical exponent'ler, percolation'dakilerin aynısıdır ($\gamma_p$, $\beta_p$, $\nu$).

Bunu şöyle düşün: Bir kazaktan ilmek söküyorsun. İlk birkaç ilmekte kazak hâlâ kazaktır, sadece ufak delikler vardır. Ama belli bir noktadan sonra tek bir ilmek daha çekersin ve kazak bir anda iplik yığınına dönüşür. O nokta $f_c$.

**Peki network kare lattice kadar düzenli değilse?** Cevap network'ün topology'sine bağlı. Ama **random network**'ler için cevabı yine percolation theory verir: random node failure altındaki random network'ler, **sonsuz boyutlu percolation** ile aynı scaling exponent'lere sahiptir:

$$\gamma_p=1,\qquad \beta_p=1,\qquad \nu=\tfrac{1}{2}$$

Bunlar yukarıdaki tablodaki $d>6$ değerleridir. (Sezgi: random network'te her node her node'a bağlanabilir, mesafe/geometri kavramı yoktur; bu da efektif olarak "sonsuz boyut" demektir.) Scale-free network'lerde ise hem $f_c$ hem critical exponent'ler değişir (Barabási, Advanced Topics 8.A); sıradaki bölümün konusu bu.

### 4. Robustness of Scale-free Networks

#### 4.1 Gözlem: scale-free network'ler random failure altında dağılmıyor

Slayttaki grafik (Albert, Jeong, Barabási, *Nature* 406, 378, 2000): dikey eksende giant component'in göreli büyüklüğü $S$ (0 ile 1 arası), yatay eksende silinen node kesri $f$.

- Percolation theory'ye göre silinen node sayısı $f_c$'ye ulaşınca network izole parçalara ayrılmalı.
- İnternet'in router haritasında node'lar rastgele tek tek silindiğinde ise simülasyon başka bir şey gösteriyor: İnternet, çok kapsamlı node failure'larında bile **parçalanmayı reddediyor**. En büyük component kademeli olarak küçülüyor ve ancak $f=1$ civarında yok oluyor.
- Aynı davranış degree exponent'i $\gamma=2.5$ olan sentetik bir scale-free network'te de görülüyor ($N=10{,}000$, $k_{min}=1$). Yani bu, İnternet'e özgü değil; **scale-free topology**'nin sonucu.

Slaytın özeti: *Scale-free networks do not appear to break apart under random failures. Reason: the hubs. The likelihood of removing a hub is small.*

- Random failure degree'ye kördür: küçük degree'li bir node'u da hub'ı da aynı olasılıkla vurur.
- Ama scale-free network'te küçük degree'li node sayısı hub sayısından kat kat fazladır. Rastgele seçim neredeyse hep küçük node'lardan birini siler; birkaç dev hub'dan birini seçme şansı ihmal edilebilir.
- Küçük node'lar network'ün bütünlüğüne az katkı yapar; silinmeleri az hasar verir. Network'ü bir arada tutan hub'lar ise yerinde kalır.

Bunu şöyle düşün (Barabási'nin havalimanı benzetmesi): Dünyada rastgele bir havalimanını kapatırsan, büyük ihtimalle sayısız küçük havalimanından birini kapatmış olursun. Bunu dünyanın geri kalanı fark etmez bile: New York'tan Tokyo'ya, Los Angeles'tan Rio'ya hâlâ uçabilirsin.

#### 4.2 Molloy-Reed criterion

Scale-free network'lerin bu anormal yüksek $f_c$'sini anlamak için önce şu soruyu cevaplamalıyız: **Herhangi bir degree distribution'a sahip bir network'te giant component ne zaman vardır?**

Sezgi (slaytta el ele tutuşmuş insan zinciri fotoğrafı, Barabási Image 8.8): Bir giant component'in var olabilmesi için ona ait node'ların çoğu **en az iki** başka node'a bağlı olmalıdır.

Bunu şöyle düşün: El ele tutuşarak uzun bir insan zinciri kuruyorsun. Zincirin ortasındaki herkes iki elini de kullanmak zorunda: biriyle kendisine ulaşan kişiyi, diğeriyle bir sonrakini tutuyor. Tek eliyle tutunan kişi zincirin **ucudur**, zinciri uzatamaz. Zincirin sürmesi için "sana ulaşılan" kişilerin ortalamada en az iki bağlantısı olmalı: biri geliş, biri gidiş.

**Molloy-Reed criterion**: Rastgele bağlanmış (degree correlation'sız) bir network'te giant component vardır, eğer

$$\kappa=\frac{\langle k^2\rangle}{\langle k\rangle}>2$$

- $\langle k\rangle$: ortalama degree (birinci moment); $\langle k^2\rangle$: degree'lerin karelerinin ortalaması (ikinci moment).
- $\kappa<2$ olan network'lerde giant component yoktur; network birçok bağlantısız component'e bölünmüştür.
- Kriter **her** degree distribution $p_k$ için geçerlidir.

**Türetme (slayt 19-20; Barabási Advanced Topics 8.B):**

1. Giant component'e ait, rastgele seçilmiş bir $i$ node'unun ortalama degree'si en az 2 olmalı. $P(k_i\mid i\leftrightarrow j)$ ile, giant component'teki bir $j$ node'una bağlı olan $i$ node'unun degree'sinin $k_i$ olma (koşullu) olasılığını gösterelim. O zaman koşul:

$$\langle k_i\mid i\leftrightarrow j\rangle=\sum_{k_i}k_i\,P(k_i\mid i\leftrightarrow j)=2$$

(Eşitlik eşiği verir; giant component için bu beklenen değer 2'ye eşit ya da 2'den büyük olmalıdır.)

2. Toplamın içindeki olasılığı Bayes teoremiyle açalım:

$$P(k_i\mid i\leftrightarrow j)=\frac{P(k_i,\,i\leftrightarrow j)}{P(i\leftrightarrow j)}=\frac{P(i\leftrightarrow j\mid k_i)\,p(k_i)}{P(i\leftrightarrow j)}$$

3. Degree distribution'ı $p_k$ olan ve degree correlation içermeyen bir network'te:

$$P(i\leftrightarrow j)=\frac{2L}{N(N-1)}=\frac{\langle k\rangle}{N-1},\qquad P(i\leftrightarrow j\mid k_i)=\frac{k_i}{N-1}$$

   - Birincisi: rastgele iki node'un bağlı olma olasılığı = var olan link sayısı / olası çift sayısı.
   - İkincisi: $i$'nin bağlanabileceği $N-1$ node var, her biri $1/(N-1)$ olasılıkla seçilir ve $i$ bunu $k_i$ kez dener.

4. Bunları ilk denkleme koyalım:

$$\sum_{k_i}k_i\,P(k_i\mid i\leftrightarrow j)=\sum_{k_i}k_i\,\frac{P(i\leftrightarrow j\mid k_i)\,p(k_i)}{P(i\leftrightarrow j)}=\sum_{k_i}k_i\,\frac{k_i\,p(k_i)}{\langle k\rangle}=\frac{\sum_{k_i}k_i^{2}\,p(k_i)}{\langle k\rangle}=\frac{\langle k^2\rangle}{\langle k\rangle}$$

5. Sonuç:

$$\kappa=\frac{\langle k^2\rangle}{\langle k\rangle}>2$$

Türetmenin özü tek cümle: Bir link'i takip ederek ulaştığın node'un degree'si rastgele bir node'unki gibi $p_k$ ile değil, $k\,p_k/\langle k\rangle$ ile dağılır (yüksek degree'li node'a ulaşmak daha olasıdır; Week 5'teki friendship paradox mantığı). Bu dağılımın ortalaması $\langle k^2\rangle/\langle k\rangle$'dır ve zincirin sürmesi için 2'yi geçmelidir.

**Örnek: random network.** Poisson dağılımında $\langle k^2\rangle=\langle k\rangle(1+\langle k\rangle)$ olduğundan

$$\kappa=\frac{\langle k\rangle(1+\langle k\rangle)}{\langle k\rangle}=1+\langle k\rangle>2\;\;\Longrightarrow\;\;\langle k\rangle>1$$

Bu, Week 3'te gördüğümüz giant component koşulunun ta kendisi. Molloy-Reed onun genel hâli.

#### 4.3 Critical threshold $f_c$

Şimdi asıl soru: Node'ların $f$ kesrini rastgele silersek network giant component'ini hangi $f_c$'de kaybeder? (Cohen, Erez, ben-Avraham, Havlin, 2000; Barabási Advanced Topics 8.C)

Fikir: Rastgele node silmek, kalan node'ların degree'lerini düşürür (silinen komşulara giden link'ler de gider). Yani degree distribution $p_k\to p'_{k'}$ olarak değişir. Yeni dağılıma Molloy-Reed'i uygula.

1. Degree'si $k$ olan bir node'un her komşusu $f$ olasılıkla silinir, $1-f$ olasılıkla kalır. Dolayısıyla yeni degree $k'$ binomial dağılır. Buradan yeni momentler:

$$\langle k'\rangle=(1-f)\langle k\rangle,\qquad \langle k'^2\rangle=(1-f)^2\langle k^2\rangle+f(1-f)\langle k\rangle$$

2. Eşikte Molloy-Reed oranı tam 2 olur:

$$\kappa'=\frac{\langle k'^2\rangle}{\langle k'\rangle}=(1-f)\,\kappa+f=2$$

3. $f$'yi yalnız bırak:

$$f_c=1-\frac{1}{\dfrac{\langle k^2\rangle}{\langle k\rangle}-1}=1-\frac{1}{\kappa-1}$$

En çarpıcı sonuç: $f_c$ **sadece** $\langle k\rangle$ ve $\langle k^2\rangle$'ye, yani degree distribution'a bağlıdır.

**Random network için:** $\kappa=1+\langle k\rangle$ koyunca

$$f_c^{ER}=1-\frac{1}{\langle k\rangle}$$

- Random network ne kadar yoğunsa $f_c$ o kadar yüksektir; parçalamak için daha çok node silmek gerekir.
- Ama $f_c$ her zaman **sonludur** ($<1$): random network, node'larının sonlu bir kesri silinince mutlaka dağılır. Örnek: $\langle k\rangle=4$ ise $f_c=0.75$; $\langle k\rangle=2$ ise $f_c=0.5$.

**Scale-free network için:** $\gamma<3$ iken $N\to\infty$ limitinde $\langle k^2\rangle$ diverge eder (Week 5). Formüle $\langle k^2\rangle\to\infty$ koyarsak $f_c\to 1$. Yani: **Büyük bir scale-free network'ü parçalamak için node'larının tamamını silmek gerekir**; sonlu bir kesrin rastgele silinmesi onu dağıtmaz.

$\langle k\rangle$ ve $\langle k^2\rangle$'yi scale-free parametreleri ($\gamma$, $k_{min}$, $k_{max}$) cinsinden yazarsak:

$$f_c=\begin{cases}1-\dfrac{1}{\dfrac{\gamma-2}{3-\gamma}\,k_{min}^{\gamma-2}\,k_{max}^{3-\gamma}-1}, & 2<\gamma<3\\[3ex] 1-\dfrac{1}{\dfrac{\gamma-2}{\gamma-3}\,k_{min}-1}, & \gamma>3\end{cases}$$

- $\gamma>3$: $f_c$ sadece $\gamma$ ve $k_{min}$'e bağlıdır, $N$'den bağımsızdır. Bu rejimde scale-free network random network gibi davranır: sonlu bir kesir silinince dağılır. Örnek: $\gamma=4$, $k_{min}=2$ için $\kappa=4$ ve $f_c=2/3$.
- $2<\gamma<3$: $k_{max}$ büyük $N$ için diverge eder ($k_{max}=k_{min}N^{1/(\gamma-1)}$), dolayısıyla $f_c\to 1$.

**Sonlu network'ler:** Gerçek network'ler büyük ama sonludur. $k_{max}$'ın $N$'ye bağlılığını yerine koyunca

$$f_c\approx 1-\frac{C}{N^{\frac{3-\gamma}{\gamma-1}}}$$

($C$: $N$'ye bağlı olmayan terimler.) Network büyüdükçe $f_c$ 1'e yaklaşır.

**Örnek: İnternet.** Router seviyesindeki haritada $\langle k^2\rangle/\langle k\rangle=37.91$. Formüle koyunca $f_c=1-1/36.91\approx 0.972$. Yani İnternet'i parçalamak için router'ların %97'sini silmek gerekir: $N=192{,}244$ router'ın $186{,}861$'inin tesadüfen aynı anda bozulması. Bu olasılık fiilen sıfırdır.

**Enhanced robustness:** Bir network'ün breakdown threshold'u random network tahmininden büyükse, yani $f_c>f_c^{ER}$ ise, network "enhanced robustness" gösterir. Bunun için degree distribution'ın tam bir power law olması gerekmez; $\langle k^2\rangle$'nin aynı büyüklükteki random network'ünkinden büyük olması yeter. Ayrıca aynı sağlamlık link removal için de geçerlidir: random link silme ile random node silmenin $f_c$'si aynıdır (Callaway et al., 2000); fark, eğrinin şeklindedir (bir node'u silmek ortalama $\langle k\rangle$ link götürdüğü için daha çok hasar verir).

Kod: Molloy-Reed oranı ve teorik $f_c$, ardından random failure vs. targeted attack simülasyonu.

```python
import random
import networkx as nx


def giant_fraction(G, n0):
    """Largest connected component'in, baslangictaki node sayisina orani."""
    if G.number_of_nodes() == 0:
        return 0.0
    return len(max(nx.connected_components(G), key=len)) / n0


def removal_curve(G, order, steps=20):
    """Node'lari verilen sirayla sil; her adimda (f, P_inf(f)/P_inf(0)) dondur."""
    H = G.copy()
    n0 = H.number_of_nodes()
    base = giant_fraction(H, n0)
    chunk = n0 // steps
    curve = [(0.0, 1.0)]
    for i in range(1, steps):
        H.remove_nodes_from(order[(i - 1) * chunk : i * chunk])
        curve.append((i / steps, giant_fraction(H, n0) / base))
    return curve


def kappa(G):
    """Molloy-Reed orani: <k^2> / <k>."""
    degs = [d for _, d in G.degree()]
    return sum(d * d for d in degs) / sum(degs)


N = 10_000
networks = {
    "ER (<k>=4)": nx.gnp_random_graph(N, 4 / (N - 1), seed=1),
    "BA (m=2)": nx.barabasi_albert_graph(N, 2, seed=1),
}
rng = random.Random(1)
for name, G in networks.items():
    k = kappa(G)
    print(f"{name}: kappa={k:.2f}  f_c(random, teori)={1 - 1 / (k - 1):.3f}")
    nodes = list(G.nodes())
    rng.shuffle(nodes)                                         # random failure
    hubs_first = sorted(G.nodes(), key=G.degree, reverse=True)  # targeted attack
    fail = removal_curve(G, nodes)
    attack = removal_curve(G, hubs_first)
    for (f, s_fail), (_, s_att) in zip(fail[::4], attack[::4]):
        print(f"  f={f:.1f}  failure={s_fail:.2f}  attack={s_att:.2f}")
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. (NetworkX 3.6.1 ile çalıştırıldı. Kullanılan `barabasi_albert_graph(n, m, seed=None, initial_graph=None, *, create_using=None)` imzası için: [NetworkX 3.7 docs](https://networkx.org/documentation/stable/reference/generated/networkx.generators.random_graphs.barabasi_albert_graph.html).)

Çıktı (seed=1):

| Network | $\kappa$ | teorik $f_c$ | $f=0.2$ failure / attack | $f=0.4$ failure / attack | $f=0.8$ failure / attack |
|---|---|---|---|---|---|
| ER, $\langle k\rangle=4$ | 5.02 | 0.751 | 0.78 / 0.69 | 0.54 / 0.02 | 0.00 / 0.00 |
| BA, $m=2$ ($\langle k\rangle\approx4$) | 14.67 | 0.927 | 0.78 / 0.00 | 0.54 / 0.00 | 0.04 / 0.00 |

- İki network'ün ortalama degree'si aynı ($\approx 4$) ama BA'nın $\langle k^2\rangle$'si çok daha büyük; bu yüzden teorik $f_c$'si 0.75 yerine 0.93.
- Random failure'da ER $f=0.8$'de tamamen dağılmış; BA'da hâlâ küçük bir giant component var.
- Attack'te tablo tersine dönüyor: BA, hub'larının %20'si gidince tamamen parçalanmış; ER aynı noktada hâlâ %69'unu koruyor. Bu, sıradaki alt bölümün konusu.
- Simülasyondaki oran $P_\infty(f)/P_\infty(0)$, başlangıçtaki node sayısına göre normalize edildiği için sağlam network'te bile $1-f$'den büyük olamaz (silinen node'lar zaten yok).

#### 4.4 Attack tolerance: "robust yet fragile"

Hub'lar scale-free network'ü bir arada tutuyorsa, sıradaki soru belli: **Node'ları rastgele değil, en büyük hub'dan başlayarak sırayla silersek ne olur?** Bu sıralamanın tesadüfen gerçekleşme olasılığı sıfırdır; süreç bir **attack**'i taklit eder (topology'yi bilen, hub'ları hedefleyebilen ve network'ü kasten felç etmek isteyen biri).

- Tek bir hub'ın silinmesi network'ü parçalamaz; kalan hub'lar onu hâlâ bir arada tutar.
- Birkaç hub silindikten sonra büyük node öbekleri kopmaya başlar; saldırı sürerse network hızla minik cluster'lara ayrılır.
- Random failure'da kaybolan critical point, attack altında **geri gelir**; üstelik çok düşük bir değerde. Yani hub'ların küçük bir kesrini silmek scale-free network'ü parçalamaya yeter.

Analitik sonuç (Cohen et al., 2001): Hub removal iki şey yapar: (i) maksimum degree'yi $k_{max}$'tan $k'_{max}$'a düşürür, (ii) silinen hub'lara bağlı node'lar link kaybettiği için degree distribution'ı değiştirir. İkisi birleştirilince attack, "ayarlanmış $k'_{max}$ ve $p'_{k'}$ ile random removal" problemine dönüşür ve $f_c$ şu denklemin çözümü olur:

$$f_c^{\frac{2-\gamma}{1-\gamma}}=2+\frac{2-\gamma}{3-\gamma}\,k_{min}\left(f_c^{\frac{3-\gamma}{1-\gamma}}-1\right)$$

- Attack için $f_c$ her zaman random failure için olan $f_c$'den küçüktür.
- Failure için $f_c$, $\gamma$ arttıkça monoton azalır; attack için $f_c$ ise monoton olmayabilir (küçük $\gamma$'da artar, büyük $\gamma$'da azalır).
- $\gamma$ büyüdükçe scale-free network random network'e benzer: hub yoktur, attack ile failure arasındaki fark kapanır. $\gamma\to\infty$ limitinde herkesin degree'si $k_{min}$ olur ve $f_c\to 1-\dfrac{1}{k_{min}-1}$.
- Random network'te hem failure hem attack altında sonlu bir threshold vardır.

Barabási Table 8.1'den birkaç gerçek network ($f_c$ değerleri):

| Network | Random failure (gerçek) | Random failure (randomize edilmiş) | Attack (gerçek) |
|---|---|---|---|
| Internet | 0.92 | 0.84 | 0.16 |
| WWW | 0.88 | 0.85 | 0.12 |
| Power Grid | 0.61 | 0.63 | 0.20 |
| Email | 0.92 | 0.69 | 0.04 |
| Protein Interactions | 0.88 | 0.66 | 0.06 |

(Power grid'in enhanced robustness göstermemesinin nedeni degree distribution'ının exponential olması.)

Bunu şöyle düşün: Rastgele bir küçük havalimanını kapatmak kimsenin umurunda olmaz. Ama Atlanta, Chicago, Denver ve New York'u **aynı anda** kapatırsan Kuzey Amerika'da hava trafiği saatler içinde durur.

Bu ikiliğe **Achilles' heel** deniyor (AJB makalesinin *Nature* kapağı): scale-free network'ler random failure'a karşı son derece robust, hedefli attack'e karşı son derece fragile. İnternet için kötü haber (kasıtlı saldırıya açık); tıp için iyi haber (bakterilerin hub proteinlerini hedefleyen ilaçlar tasarlanabilir).

Baran'ın sorusuna dönersek: hub-and-spoke yapı random failure'a karşı çok güvenlidir (merkezi tesadüfen vurma olasılığı $1/N$), ama attack'e karşı en kötüsüdür. Distributed mesh'te hub yoktur, attack ile failure aynı şeydir; ama sonlu bir $f_c$'de mutlaka dağılır.

Kırılgan noktaları kodla bulmak için NetworkX'in yapısal araçları:

**Articulation point (cut vertex)**: Silindiğinde connected component sayısını artıran node; yani tek başına bir "tek hata noktası".

```python
>>> G = nx.barbell_graph(4, 2)
>>> nx.is_biconnected(G)
False
>>> list(nx.articulation_points(G))
[6, 5, 4, 3]
>>> G.add_edge(2, 8)
>>> nx.is_biconnected(G)
True
>>> list(nx.articulation_points(G))
[]
```

> Kaynak: [articulation_points — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.components.articulation_points.html) — NetworkX 3.7, `networkx.algorithms.components.articulation_points`, Examples bölümü

**Node connectivity**: Graph'ı bağlantısız hâle getirmek için silinmesi gereken minimum node sayısı (attack'e karşı en kötü durum garantisi).

```python
>>> # Platonic icosahedral graph is 5-node-connected
>>> G = nx.icosahedral_graph()
>>> nx.node_connectivity(G)
5
```

> Kaynak: [node_connectivity — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.connectivity.connectivity.node_connectivity.html) — NetworkX 3.7, `node_connectivity(G, s=None, t=None, flow_func=None)`, Examples bölümü

**k-core**: Herkesin en az $k$ komşusunun yine çekirdekte olduğu maksimal subgraph; network'ün "soyulunca geriye kalan" sağlam çekirdeği.

```python
>>> degrees = [0, 1, 2, 2, 2, 2, 3]
>>> H = nx.havel_hakimi_graph(degrees)
>>> H.degree
DegreeView({0: 1, 1: 2, 2: 2, 3: 2, 4: 2, 5: 3, 6: 0})
>>> nx.k_core(H).nodes
NodeView((1, 2, 3, 5))
```

> Kaynak: [k_core — NetworkX 3.7 documentation](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.core.k_core.html) — NetworkX 3.7, `k_core(G, k=None, core_number=None)`, Examples bölümü

### 5. Cascading Failures: Empirical Results

Buraya kadar her node failure'ını bağımsız, rastgele bir olay saydık. Gerçekte bir node'un çalışması komşularının çalışmasına bağlıdır; bir node'un bozulması ona bağlı node'ların bozulmasını tetikleyebilir. Buna **cascading failure** denir. Ortak özellikleri: (1) ilk arızanın network yapısına etkisi sınırlıdır, (2) ama arıza yerinde kalmaz, link'ler boyunca yayılır, (3) sonunda birçok node işlevini yitirir.

Bir cascade'in büyüklüğü $s$ (etkilenen node sayısı, kesilen enerji, retweet sayısı...) ölçüldüğünde, çok farklı sistemlerde aynı dağılım çıkıyor:

$$p(s)\sim s^{-\alpha}$$

$\alpha$'ya **avalanche exponent** denir. Power law şu demek: cascade'lerin ezici çoğunluğu küçüktür (birkaç evde elektrik kesintisi, kimsenin ilgilenmediği tweet'ler, ancak hassas aletlerle ölçülebilen depremler); ama bunlar, nadir görülen devasa olaylarla **bir arada** var olur.

#### 5.1 Blackouts (Power Grid)

- Bir bileşenin çalışma sınırı aşılınca kendini korumak için otomatik devre dışı kalır. Taşıdığı güç diğer bileşenlere yeniden dağıtılır; bu da onların sınırını aşabilir ve yeni kopmalar başlatır: bir arıza çığı (avalanche).
- Blackout büyüklüğünün yaygın ölçüsü **energy unserved** (karşılanamayan enerji). 1984-1998 arası tüm Kuzey Amerika kesintilerinde dağılım power law'a uyuyor.
- Dev örnek: Bölüm 1.2'deki 2003 Northeast Blackout.

#### 5.2 Earthquakes

Slayt: *Cascade Size Distribution of Earthquakes*, $P(S)\sim S^{-\alpha}$, $\alpha\approx 1.67$ (Y. Y. Kagan, *Phys. Earth Planet. Inter.* 135, 173-209, 2003; 1977-2000 arası depremler).

- Fay yüzeyleri pürüzlü ve yapışkandır; kilitlenen fayda levha hareketi sürdükçe gerilim enerjisi birikir. Gerilim pürüzü kırmaya yetince ani bir kayma biriken enerjiyi boşaltır: deprem.
- Grafik, deprem genliklerinin kümülatif dağılımını üç derinlik sınıfı için veriyor: shallow (0-70 km), intermediate (70-300 km), deep (300-700 km). Yatay eksendeki **magnitude**, sismik dalga genliği $s$'nin logaritmasıdır.
- Slayttaki dünya haritası (358.214 olayın episantrları, 1963-1998) depremlerin levha sınırlarına dizildiğini gösteriyor.
- Her yıl yaklaşık 500.000 deprem aletlerle saptanıyor; bunların ancak 100.000 kadarı insanlar tarafından hissedilecek kadar güçlü.
- Depremler doğrudan bir "network olayı" gibi düşünülmez (aradaki bağımlılık ağını haritalamak zor); ama ortaya çıkan cascade'ler network tabanlı cascade'lere çok benzer ve ortak mekanizmalara işaret eder.

#### 5.3 Information Cascades (Twitter)

![Twitter'da information cascade örnekleri: çoğu URL hiç retweet edilmez (üstteki tek node'lar); bazıları büyük retweet çığları başlatır (alttaki). Barabási Image 8.18](../../../NetSci/fig/w7_twitter_cascades.png)

- Node'lar Twitter hesapları; en üstteki node, kısaltılmış bir URL'yi ilk paylaşan hesap. Link'ler onu retweet edenleri gösteriyor.
- İki ay boyunca 74 milyon paylaşım olayını izleyen çalışmada (Bakshy et al., 2011) cascade büyüklükleri power law'a uyuyor: $p(s)\sim s^{-\alpha}$, $\alpha\approx 1.75$ (slayttaki grafik: yatay eksen retweet sayısı $s$, dikey eksen $P(s)$, log-log).
- Paylaşılan URL'lerin ezici çoğunluğu hiç yayılmıyor: ortalama cascade size sadece $\langle s\rangle=1.14$. Ama küçük bir kısmı binlerce kez paylaşılıyor.

Bunu şöyle düşün: Attığın tweet'lerin neredeyse hepsi sessizce kaybolur; ama herkesin zaman tünelinde arada bir, on binlerce kez paylaşılmış bir tweet belirir. İkisi aynı dağılımın iki ucu.

#### 5.4 Diğer ortamlar

Cascading failure'lar başka pek çok ortamda belgelenmiş:

- **Havayolu tarifeleri**: Kötü hava ya da mekanik arıza tarifeler boyunca yayılır, birçok uçuşu geciktirir, binlerce yolcuyu mahsur bırakır. Bir gecikme, uçuşlar arasındaki tampon süreyi aşınca aynı uçağı, ekibi ya da kapıyı kullanan sonraki uçuşlar da gecikir.
- **Food web**: Bir türün yok olması ekosistemin besin ağında yayılır; birçok türün yok olmasına ve diğerlerinin habitatının değişmesine yol açar.
- **Supply chain**: Tek bir bileşenin kıtlığı tedarik zincirlerini felç edebilir. 2011 Tayland selleri kronik bir otomobil parçası kıtlığı yarattı ve dünya çapında 1.000'den fazla otomotiv fabrikasının üretim zincirini aksattı. Hasar su basan fabrikalarla sınırlı kalmadı; dünya çapındaki sigorta talepleri 20 milyar dolara ulaştı.

Barabási ayrıca şu örnekleri veriyor: 10 Ağustos 1996 Oregon kesintisi (1.300 MW taşıyan bir hat sarkıp ağaca değdi; yük iki düşük voltajlı hatta kaydı, onlar da çöktü; sonuç: 11 ABD eyaleti ve 2 Kanada eyaletinde kesinti), router arızalarının trafiği diğer router'lara yıkması, ve 2008'de ABD konut fiyatlarındaki düşüşün finans ağında yayılarak banka, şirket ve hatta ülke iflaslarına yol açması.

![12 Mart 2010'da ABD havalimanları: sıkışık (congested) olanlar mor, normal trafikli olanlar yeşil; çizgiler direkt uçuşlar. Barabási Image 8.19](../../../NetSci/fig/w7_congested_airports.png)

Haritanın mesajı: Sıkışık havalimanları haritaya rastgele serpilmemiş, **kümelenmiş**. Bu, gecikmelerin birbirinden bağımsız olmadığını, havalimanı network'ü boyunca cascade ettiğini gösteriyor (Fleurquin et al., 2013).

#### 5.5 Özet tablo: avalanche exponent'ler

Slayttaki tablonun "Exponent" ve "Cascade" sütunları boş basılmış; değerler Barabási'nin aynı tablosundan ("Avalanche Exponents in Real Systems") tamamlandı:

| Source | Exponent $\alpha$ | Cascade (ölçülen $s$) |
|---|---|---|
| Power grid (North America) | 2.0 | Power |
| Power grid (Sweden) | 1.6 | Energy |
| Power grid (Norway) | 1.7 | Power |
| Power grid (New Zealand) | 1.6 | Energy |
| Power grid (China) | 1.8 | Energy |
| Twitter Cascades | 1.75 | Retweets |
| Earthquakes | 1.67 | Seismic Wave |

- Üçüncü sütun, $s$'nin neyi ölçtüğünü söylüyor: karşılanamayan güç ya da enerji, tipik bir tweet'in ürettiği retweet sayısı, sismik dalganın genliği.
- Elektrik mühendislerinin, medya araştırmacılarının ve sismologların raporladığı üsler birbirine şaşırtıcı derecede yakın: hepsi **1.6 ile 2 arasında**. Bu, altta ortak (universal) bir mekanizma olduğunu düşündürüyor; sıradaki bölüm onu modelliyor.

### 6. Modeling Cascading Failures

Bir cascade'in ortaya çıkışı pek çok değişkene bağlı: network'ün yapısı, yayılma sürecinin doğası, her bileşenin bozulma kriteri. Yine de gözlenen avalanche size dağılımı universal. Modeller farklı ayrıntı seviyelerinde olsa da cascade üreten sistemlerin **üç ortak bileşeni** var:

1. **Flow**: Sistem, bir network üzerindeki bir akışla karakterize edilir (power grid'de elektrik akımı, haberleşme sistemlerinde bilgi akışı).
2. **Local breakdown rule**: Her bileşenin, cascade'e ne zaman katılacağını belirleyen yerel bir kuralı vardır: ya bozularak (power grid, depremler) ya da bir bilgiyi iletmeyi seçerek (Twitter).
3. **Redistribution**: Bir bileşen bozulduğunda ya da aktifleştiğinde trafiği diğer node'lara yeniden dağıtan bir mekanizma vardır.

#### 6.1 Failure Propagation Model (Watts threshold model)

D. Watts, *PNAS* 99, 5766-5771 (2002). Aslen fikirlerin ve görüşlerin yayılmasını modellemek için önerildi; cascading failure'lar için de sıkça kullanılıyor.

**Initial setup:**

- $N$ node'lu bir random graph.
- Başlangıçta her node işlevseldir (state 0: sağlıklı).

**Cascade:**

- Tek bir node'un bozulmasıyla başlar (state 1).
- $f_i$: $i$ node'unun **bozulmuş komşularının oranı**. Sağlıklı bir $i$ node'u, $f_i$ global bir threshold $\varphi$'yi aşarsa bozulur. (Watts'ın ve Barabási'nin tanımı: komşularının en az $\varphi$ kadarlık kesri state 1'deyse.)
- Bozulan node bir daha düzelmez.

**Slayttaki 5 node'luk örnek ($\varphi=0.4$):** Node'lar A, B, C, D, E; link'ler A-B, A-E, A-C, B-C, C-D, D-E.

| Adım | Olay | Oranlar |
|---|---|---|
| (a) | A bozulur | B: $1/2$, E: $1/2$, C: $1/3$, D: $0$ |
| (b) | B ve E bozulur ($1/2>0.4$) | C: $2/3$, D: $1/2$ |
| sonra | C ve D de bozulur ($f>0.4$) | cascade bütün network'ü süpürür, $s=5$ |

- Aynı network'te ilk olarak **B**'yi bozarsak avalanche oluşmaz: B'nin komşuları A ve C'nin ikisi de 3 degree'li, bozuk komşu oranları $1/3<0.4$.
- Ders: Bir node'un etkilenmesi için önemli olan, bozuk komşu **sayısı** değil **oranıdır**. Çok komşusu olan node'u tek bir bozuk komşu sarsamaz.

Bunu şöyle düşün: Yeni bir uygulamaya geçip geçmemeye, arkadaşlarının yüzde kaçının geçtiğine bakarak karar veriyorsun. İki arkadaşın varsa birinin geçmesi (%50) seni ikna eder. Yüz arkadaşın varsa bir kişinin geçmesi (%1) hiçbir şey ifade etmez. Bölüm 2.3'teki dans eden adam ve asansör videoları da aynı mantık: çevrendekilerin yeterli bir oranı bir şeyi yapınca sen de yaparsın.

**Phase diagram (slayt 28, panel c):** Yatay eksen threshold $\varphi$ (0.10-0.26), dikey eksen network'ün ortalama degree'si $\langle k\rangle$ (0-16). Sürekli çizgi, $(\langle k\rangle,\varphi)$ düzleminde cascade'lerin yayılabildiği bölgeyi çevreliyor.

| Rejim | Koşul | Davranış |
|---|---|---|
| **Subcritical** | $\langle k\rangle$ yüksek | Sağlıklı node'ların çok sayıda sağlıklı komşusu var; tek bir node'un durum değiştirmesi diğerlerini threshold'un üstüne taşıyamaz. Cascade'ler çabuk söner, büyüklükleri exponential dağılır; sistem büyük global cascade'leri taşıyamaz. |
| **Supercritical** | $\langle k\rangle$ küçük (ama giant component var) | Tek bir node'u çevirmek birkaç komşusunu threshold'un üstüne atabilir ve global bir cascade tetikler. Pertürbasyonlar büyük çöküşler doğurur. |
| **Critical** | İki rejimin sınırı | Avalanche'ların büyüklükleri çok geniş bir aralığa yayılır: $p(s)\sim s^{-\alpha}$; random (Erdős-Rényi) network için $\alpha=3/2$. |

- Bölgenin iki sınırı var. **Lower critical point**: $\langle k\rangle\approx 1$; bunun altında network zaten giant component'e sahip değildir, cascade yayılacak yol bulamaz. **Upper critical point**: $\langle k\rangle$ o kadar büyür ki node'lar tek bir bozuk komşuya karşı "bağışık" hâle gelir.
- Watts'ın açıklaması: Degree'si $k\le 1/\varphi$ olan node'lar **vulnerable**'dır (tek bir bozuk komşu onları devirmeye yeter). Global cascade, vulnerable node'ların kendi aralarında percolate eden bir cluster oluşturmasıyla mümkündür. Yani cascade koşulu da aslında bir percolation problemidir.

**Cascade size dağılımları (panel d):** $N=10{,}000$, $\varphi=0.18$ için dört farklı $\langle k\rangle$:

| $\langle k\rangle$ | Rejim | $p(s)$ |
|---|---|---|
| 1.05 | Lower critical point | Power law, $\alpha=3/2$ |
| 3.0 | Supercritical | Sadece birkaç küçük avalanche; cascade'lerin çoğu global |
| 5.76 | Upper critical point | Sadece küçük avalanche'lar |
| 10.0 | Subcritical | Sadece küçük avalanche'lar |

Kod: modeli doğrudan simüle edelim.

```python
import random
import networkx as nx


def watts_cascade(G, seed_node, phi):
    """Watts (2002) threshold modeli: bir node, komsularinin en az phi
    orani fail etmisse fail eder. Cascade size'i (fail eden node sayisi) dondurur."""
    failed = {seed_node}
    frontier = [seed_node]
    while frontier:
        nxt = []
        for u in frontier:
            for v in G.neighbors(u):
                if v in failed:
                    continue
                f_v = sum(1 for w in G.neighbors(v) if w in failed) / G.degree(v)
                if f_v >= phi:
                    failed.add(v)
                    nxt.append(v)
        frontier = nxt
    return len(failed)


# Slayttaki 5 node'luk ornek (Barabasi Fig. 8.20a,b), phi = 0.4
G = nx.Graph([("A", "B"), ("A", "E"), ("A", "C"), ("B", "C"), ("E", "D"), ("C", "D")])
print("A'dan baslarsa:", watts_cascade(G, "A", 0.4))
print("B'den baslarsa:", watts_cascade(G, "B", 0.4))

# Random graph uzerinde: <k> buyudukce global cascade kaybolur (phi = 0.18)
N, phi, rng = 10_000, 0.18, random.Random(0)
for k_avg in (1.05, 3.0, 5.76, 10.0):
    G = nx.fast_gnp_random_graph(N, k_avg / (N - 1), seed=0)
    sizes = [watts_cascade(G, rng.randrange(N), phi) for _ in range(300)]
    big = sum(s > 0.1 * N for s in sizes) / len(sizes)
    print(f"<k>={k_avg:5.2f}  ort. cascade={sum(sizes) / len(sizes):8.1f}  global orani={big:.2f}")
```

> Not: bu örnek dokümantasyondan değil, açıklama amaçlı yazıldı. (NetworkX 3.6.1 ile çalıştırıldı.)

Çıktı: A'dan başlarsa $s=5$, B'den başlarsa $s=1$ (slayttaki sonuçla aynı). Random graph'ta:

| $\langle k\rangle$ | Ortalama cascade | Global cascade oranı ($s>0.1N$) |
|---|---|---|
| 1.05 | 24.2 | 0.00 |
| 3.00 | 8309.7 | 0.88 |
| 5.76 | 1539.9 | 0.15 |
| 10.00 | 1.4 | 0.00 |

Yani $\langle k\rangle=3$'te denemelerin %88'i network'ün neredeyse tamamını deviriyor; $\langle k\rangle=10$'da cascade fiilen hiç başlamıyor. Burada sezgiye ters bir sonuç var: **daha yoğun bağlı network cascade'e karşı daha güvenli**; çünkü herkesin çok sayıda sağlam komşusu tek bir arızanın etkisini seyreltiyor.

#### 6.2 Branching model: $\alpha=3/2$ nereden geliyor?

Failure propagation model analitik olarak zor; power law'un kaynağını anlamak için en basit model **branching model**:

- Her cascade bir **branching process**'tir, yani bir ağaç: avalanche'ı başlatan node ağacın kökü (root); onun bozulmasının tetiklediği node'lar dallar. Slayttaki örnekte kök A; A'dan B ve E dallanır; B'den C, E'den D çıkar.
- Model tek bir aktif node'la başlar. Her adımda her aktif node, $p_k$ dağılımından seçilen $k$ tane "çocuk" üretir. $k=0$ seçilirse o dal ölür. Avalanche size, bütün aktif dallar öldüğünde ağacın büyüklüğüdür.

| Rejim | Koşul | Sonuç |
|---|---|---|
| Subcritical | $\langle k\rangle<1$ | Her dal ortalamada birden az çocuk bırakır; ağaçlar çabuk biter, büyüklükler exponential dağılır |
| Supercritical | $\langle k\rangle>1$ | Ağaç süresiz büyür; bütün avalanche'lar global |
| Critical | $\langle k\rangle=1$ | Bazı ağaçlar büyük, bazıları hemen söner; $p(s)\sim s^{-\alpha}$ |

Model analitik olarak çözülebiliyor:

$$\alpha=\begin{cases}3/2, & \gamma\ge 3\\[1ex] \dfrac{\gamma}{\gamma-1}, & 2<\gamma<3\end{cases}$$

- $p_k$ exponential kuyrukluysa (ya da $\gamma\ge3$ ise) $\alpha=3/2$. Sezgi: aktif dal sayısı $x(t)$ her adımda $\pm1$ değişen bir **random walk** gibi davranır; avalanche, $x=1$'den başlayan walk'ın ilk kez $x=0$'a dönmesiyle biter ve 1D random walk'ın ilk dönüş zamanı dağılımı $3/2$ üslü bir power law'dur.
- Scale-free $p_k$ için $2<\gamma<3$ aralığında $\alpha=\gamma/(\gamma-1)$, yani $3/2$ ile $2$ arasında bir değer.
- Bölüm 5.5'teki tablonun bütün değerleri (1.6-2.0) tam bu **1.5-2** aralığına düşüyor.

Sonuç: Yayılma dinamikleri çok farklı modeller (failure propagation, branching, overload, sandpile) aynı scaling law'u ve critical state'i öngörüyor. Avalanche exponent'i belirleyen şey, cascade'in üzerinde yayıldığı network'ün degree exponent'i. Olgu universal, yani modelden bağımsız.

### 7. Lazarus Effect ve cascade'leri durdurmak

Cascading failure'dan kaçınabilir miyiz? İlk akla gelen, yeni link ekleyerek network'ü güçlendirmek. Sorun: çoğu gerçek sistemde yeni bir link kurmak, cascade'in zaman ölçeğinden çok daha uzun sürer (yeni bir iletim hattı yirmi yıl alabilir; cascade şebekeyi saniyeler içinde süpürür).

Sezgiye ters çözüm (Motter, 2004): Cascade'in etkisi **seçici node ve link silerek** azaltılabilir.

- Her cascade'in iki aşaması var: (i) *initial failure* (ilk node/link'in bozulması), (ii) *propagation* (arızanın başka node'ları devirip yayılması).
- (i)'den hemen sonra, arıza yayılmadan, bilinçli olarak birkaç node/link daha çıkarılırsa cascade'in büyüklüğü küçültülebilir. Simülasyonlara göre ilk arızanın yakınındaki **küçük yüklü node'lar** ve **büyük fazla yük taşıyan link'ler** çıkarılmalı.

Bunu şöyle düşün: Orman yangınıyla savaşan itfaiyeciler, yangının yolundaki bir şeridi **bilerek yakar** (karşı ateş). Yangın oraya vardığında yanacak yakıt bulamaz ve durur. Kontrollü küçük hasar, kontrolsüz büyük hasarı önler.

Bu yaklaşımın en çarpıcı örneği **Lazarus effect** (Motter, Gulbahce, Almaas, Barabási, 2008):

- Bir bakterinin büyüme hızı, **biomass** üretme yeteneğiyle belirlenir (hücre duvarını, DNA'sını ve diğer hücresel bileşenlerini kurmak için gereken moleküller).
- Bazı kilit genler eksikse bakteri gerekli biomass'i üretemez; çoğalamaz ve sonunda ölür. Yokluğunda **biomass flux** sıfır olan genlere **essential** gen denir.
- Slayttaki grafik *E. coli* için biomass flux'ı (dikey eksen, 0-0.4) silinen gen sayısına (yatay eksen, 0-40) karşı gösteriyor. Başlangıçtaki mutantta essential bir gen eksik; biomass flux sıfır, yani çoğalamıyor.
- Ama **beş gen daha silindiğinde** biomass flux yeniden açılıyor. Yani sezgiye aykırı biçimde, "ölü" bir organizma **daha fazla gen silinerek** diriltilebiliyor.

Adı, İncil'de ölümden diriltilen Lazarus'tan geliyor. Mantığı: Eksik gen metabolik akışı işe yaramaz bir yöne saptırmıştır; birkaç gen daha kapatılınca akış, biomass üreten alternatif yollara mecburen yönelir. Trafikten örnek: bir köprü kapanınca herkes aynı dar sokağa yığılıp şehri kilitler; birkaç sokağı daha trafiğe kapatırsan sürücüler çevre yoluna yönelir ve trafik yeniden akar.

Genel ders: **Kontrollü hasar bir network'e fayda sağlayabilir.** Robustness sadece "daha çok link" demek değildir.

### Sık yapılan hatalar / sınav tuzakları

- **$p_c$ universal değildir; critical exponent'ler universal'dır.** $p_c$ lattice türüne ve boyuta bağlı (kare 0.593, triangular 0.5, cubic 0.3116). Üsler ise sadece boyuta bağlı.
- **$p$ ile $f$'yi karıştırma.** $p$ dolu/kalan kesir, $f$ silinen kesir; $f=1-p$. Giant component $p>p_c$ iken, yani $f<f_c$ iken vardır.
- **1D'de $p_c=1$.** "0.5" diye atılan cevap yanlış; zincirde tek bir boşluk her şeyi koparır.
- **Random network için $\nu=1/2$**, 1 değil ($\gamma_p=1$, $\beta_p=1$, $\nu=1/2$: $d>6$ mean-field değerleri). Slaytta 17. sayfada $\nu=1$ yazıyor ama 16. sayfadaki $d>6$ değeri ve Barabási'nin güncel metni $1/2$ diyor.
- **Molloy-Reed'de eşik 2'dir, 1 değil.** $\kappa=\langle k^2\rangle/\langle k\rangle>2$. Random network'te bu $\langle k\rangle>1$'e indirgenir; ikisini karıştırma.
- **$\kappa$, $\langle k\rangle^2/\langle k\rangle$ değildir.** $\langle k^2\rangle\neq\langle k\rangle^2$; aradaki fark variance'tır ve scale-free network'lerde devasadır. Bütün hikâye o farkta.
- **$f_c=1$ "network yıkılmaz" demek değildir.** Sadece *random failure* ve $N\to\infty$ için geçerli. Sonlu network'te $f_c<1$ (İnternet: 0.972) ve targeted attack altında $f_c$ çok küçük.
- **"Scale-free = robust" eksik cümle.** Doğrusu: random failure'a robust, attack'e fragile. $\gamma>3$ olan scale-free network'ler ise random failure'da da random network gibi sonlu $f_c$'ye sahip.
- **Attack'te node'lar degree sırasına göre silinir** (en büyük hub'dan başlayarak), rastgele değil.
- **Watts modelinde kriter orandır, sayı değil.** Hub'lar tek bir bozuk komşudan etkilenmez; düşük degree'li node'lar "vulnerable"dır. Ve yüksek $\langle k\rangle$ cascade'i **bastırır**; percolation'daki "daha yoğun = daha bağlı" sezgisiyle karıştırma.
- **Degree exponent $\gamma$, percolation üssü $\gamma_p$ ve avalanche exponent $\alpha$ üç ayrı şeydir.** $\alpha=3/2$ ($\gamma\ge3$) ya da $\gamma/(\gamma-1)$ ($2<\gamma<3$).
- **Lazarus effect "gen eklemek" değildir**; ek gen *silerek* diriltmektir.

### Endüstride

- **Chaos engineering / fault injection**: Netflix'in Chaos Monkey'i gibi araçlar production'da rastgele instance öldürür; bu, random failure'a karşı robustness'ın deneysel testidir. "Hub" servislerin (auth, DNS, config, message broker) bilerek kapatıldığı game day'ler ise targeted attack testidir.
- **Single point of failure analizi**: Servis bağımlılık grafında articulation point ve bridge aramak (`nx.articulation_points`, `nx.bridges`), `node_connectivity` / `edge_connectivity` ile "en az kaç bileşen giderse sistem bölünür" sorusunu cevaplamak. Data engineering'de aynı analiz pipeline DAG'lerine uygulanır: hangi tablo ya da job düşerse downstream'in ne kadarı durur (lineage / blast radius).
- **Cascade önleme kalıpları**: Circuit breaker, bulkhead, rate limiting, load shedding, exponential backoff. Hepsi Bölüm 6'daki "redistribution" adımını kesmeye yarar: düşen servisin yükü komşulara körlemesine yıkılmasın. Bilinçli load shedding, Lazarus effect / karşı ateş mantığının mühendislikteki karşılığıdır.
- **Elektrik şebekeleri**: N-1 (ve N-2) contingency analizi; herhangi bir tek bileşenin kaybında sistemin ayakta kalması şartı. Kontrollü islanding (şebekeyi bilerek adacıklara bölmek) cascade'i durdurmanın standart yoludur.
- **İnternet ve bulut**: BGP yönlendirmesi, multi-region / multi-AZ mimariler, anycast. Büyük IXP'ler ve birkaç bulut sağlayıcı fiilen hub olduğundan, büyük kesintilerin çoğu "hub" arızasıdır.
- **Finans**: Bankalar arası borç ağlarında systemic risk ve contagion stres testleri; "too connected to fail" kurumların belirlenmesi.
- **Epidemiyoloji ve aşılama**: Hub'ları hedefleyen aşılama, hastalık network'üne karşı bilinçli bir "attack"tir; Molloy-Reed aynı matematikle salgın eşiğini verir.
- **Araçlar**: NetworkX (küçük-orta graph'lar), igraph ve graph-tool (büyük graph'larda hızlı percolation/attack simülasyonu), Neo4j Graph Data Science (bağımlılık analizi), pandapower / PowerModels (şebeke cascade simülasyonu).

### Kaynaklar

- A.-L. Barabási, *Network Science*, Chapter 8: "Network Robustness". Cambridge University Press, 2016. Açık erişim: [networksciencebook.com/chapter/8](http://networksciencebook.com/chapter/8)
- R. Albert, H. Jeong, A.-L. Barabási, "Error and attack tolerance of complex networks", *Nature* 406, 378-382 (2000). [doi:10.1038/35019019](https://doi.org/10.1038/35019019), [arXiv:cond-mat/0008064](https://arxiv.org/abs/cond-mat/0008064)
- R. Cohen, K. Erez, D. ben-Avraham, S. Havlin, "Resilience of the Internet to random breakdowns", *Phys. Rev. Lett.* 85, 4626 (2000). [doi:10.1103/PhysRevLett.85.4626](https://doi.org/10.1103/PhysRevLett.85.4626), [arXiv:cond-mat/0007048](https://arxiv.org/abs/cond-mat/0007048)
- R. Cohen, K. Erez, D. ben-Avraham, S. Havlin, "Breakdown of the Internet under intentional attack", *Phys. Rev. Lett.* 86, 3682 (2001). [doi:10.1103/PhysRevLett.86.3682](https://doi.org/10.1103/PhysRevLett.86.3682), [arXiv:cond-mat/0010251](https://arxiv.org/abs/cond-mat/0010251)
- D. S. Callaway, M. E. J. Newman, S. H. Strogatz, D. J. Watts, "Network robustness and fragility: Percolation on random graphs", *Phys. Rev. Lett.* 85, 5468-5471 (2000). [doi:10.1103/PhysRevLett.85.5468](https://doi.org/10.1103/PhysRevLett.85.5468), [arXiv:cond-mat/0007300](https://arxiv.org/abs/cond-mat/0007300)
- M. Molloy, B. Reed, "A critical point for random graphs with a given degree sequence", *Random Structures & Algorithms* 6, 161-180 (1995). [doi:10.1002/rsa.3240060204](https://doi.org/10.1002/rsa.3240060204)
- D. J. Watts, "A simple model of global cascades on random networks", *PNAS* 99, 5766-5771 (2002). [doi:10.1073/pnas.082090499](https://doi.org/10.1073/pnas.082090499)
- A. E. Motter, Y.-C. Lai, "Cascade-based attacks on complex networks", *Phys. Rev. E* 66, 065102 (2002). [doi:10.1103/PhysRevE.66.065102](https://doi.org/10.1103/PhysRevE.66.065102), [arXiv:cond-mat/0301086](https://arxiv.org/abs/cond-mat/0301086)
- A. E. Motter, "Cascade control and defense in complex networks", *Phys. Rev. Lett.* 93, 098701 (2004). [doi:10.1103/PhysRevLett.93.098701](https://doi.org/10.1103/PhysRevLett.93.098701), [arXiv:cond-mat/0401074](https://arxiv.org/abs/cond-mat/0401074)
- A. E. Motter, N. Gulbahce, E. Almaas, A.-L. Barabási, "Predicting synthetic rescues in metabolic networks", *Molecular Systems Biology* 4, 168 (2008). [doi:10.1038/msb.2008.1](https://doi.org/10.1038/msb.2008.1), [arXiv:0803.0962](https://arxiv.org/abs/0803.0962) (Lazarus effect)
- Y. Y. Kagan, "Accuracy of modern global earthquake catalogs", *Phys. Earth Planet. Inter.* 135, 173-209 (2003). [doi:10.1016/S0031-9201(02)00214-5](https://doi.org/10.1016/S0031-9201(02)00214-5)
- E. Bakshy, J. M. Hofman, W. A. Mason, D. J. Watts, "Everyone's an influencer: quantifying influence on Twitter", *WSDM '11*, 65-74 (2011). [doi:10.1145/1935826.1935845](https://doi.org/10.1145/1935826.1935845)
- I. Dobson, B. A. Carreras, V. E. Lynch, D. E. Newman, "Complex systems analysis of series of blackouts: Cascading failure, critical points, and self-organization", *Chaos* 17, 026103 (2007). [doi:10.1063/1.2737822](https://doi.org/10.1063/1.2737822)
- S. R. Broadbent, J. M. Hammersley, "Percolation processes: I. Crystals and mazes", *Math. Proc. Cambridge Philos. Soc.* 53, 629-641 (1957). [doi:10.1017/S0305004100032680](https://doi.org/10.1017/S0305004100032680)
- P. Baran, "On Distributed Communications: I. Introduction to Distributed Communications Networks", RAND Memorandum RM-3420-PR (1964).
- D. Stauffer, A. Aharony, *Introduction to Percolation Theory*, revised 2nd ed., Taylor & Francis (1994). [doi:10.1201/9781315274386](https://doi.org/10.1201/9781315274386)
- M. Plischke, B. Bergersen, *Equilibrium Statistical Physics*, 3rd ed., World Scientific (2006).
- Wikipedia, [Percolation threshold](https://en.wikipedia.org/wiki/Percolation_threshold) (slayttaki link; lattice'lere göre $p_c$ tabloları).
- Slayttaki videolar: [Percolation (Nils Berglund)](https://www.youtube.com/watch?v=cI_B9iqsB9E), [Percolation simulation](https://www.youtube.com/watch?v=-_avUKsUUFA), [Sasquatch music festival 2009 - Guy starts dance party](https://www.youtube.com/watch?v=GA8z7f7a2Pk), [Elevator Experiment (grup baskısı)](https://www.youtube.com/watch?v=7Y0KT0ajZBw).
- NetworkX 3.7 documentation: [connected_components](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.components.connected_components.html), [gnp_random_graph](https://networkx.org/documentation/stable/reference/generated/networkx.generators.random_graphs.gnp_random_graph.html), [barabasi_albert_graph](https://networkx.org/documentation/stable/reference/generated/networkx.generators.random_graphs.barabasi_albert_graph.html), [articulation_points](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.components.articulation_points.html), [node_connectivity](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.connectivity.connectivity.node_connectivity.html), [k_core](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.core.k_core.html), [Giant Component (Gallery)](https://networkx.org/documentation/stable/auto_examples/graphviz_layout/plot_giant_component.html).
