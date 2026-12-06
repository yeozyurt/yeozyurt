::: {custom-style="RaporBaslik"}
BRAKİSTOKRON (BRACHISTOCHRONE) PROBLEMİ VE ÇÖZÜM YÖNTEMLERİ
:::

::: {custom-style="RaporAlt"}
Optimizasyon Teknikleri Dersi – Dönem Projesi Araştırma Raporu
:::

::: {custom-style="RaporAlt"}
Hazırlayan: Yunus Emre Özyurt  |  Öğrenci No: …………………  |  Aralık 2026
:::

# ÖZET {.unnumbered}

Brakistokron problemi, yerçekimi etkisinde sürtünmesiz kayan bir cismin iki nokta arasını en kısa sürede aldığı eğrinin belirlenmesi problemidir. Johann Bernoulli'nin 1696'da ortaya attığı bu problem, varyasyonlar hesabının ve optimal kontrol teorisinin başlangıç noktası kabul edilir. Bu çalışmada önce problemin tarihsel gelişimi ve ilgili literatür incelenmiş, ardından problem Euler–Lagrange denklemi, Bernoulli'nin optik benzetimi ve Pontryagin maksimum ilkesi ile çözülmüştür. Üç yaklaşımın da aynı sonuca, yani sikloit eğrisine ulaştığı gösterilmiştir. Son olarak eğri ayrıklaştırılarak doğrusal olmayan bir optimizasyon problemine dönüştürülmüş ve Python ile sayısal olarak çözülmüştür. Sayısal çözüm, 160 parça için analitik sonuca %0,001'den daha yakın bir değer vermiştir.

**Anahtar Kelimeler:** Brakistokron, sikloit, varyasyonlar hesabı, Euler–Lagrange denklemi, optimal kontrol, sayısal optimizasyon.

# 1. GİRİŞ

Düşey bir düzlemde, aynı düşey doğru üzerinde bulunmayan A ve B noktaları verilsin; B noktası A noktasından daha aşağıda olsun. Durgun hâlden bırakılan bir cisim, yalnızca yerçekiminin etkisiyle ve sürtünmesiz olarak A'dan B'ye bir eğri boyunca kaysın. Brakistokron problemi, iniş süresini en aza indiren eğrinin hangisi olduğunu sorar. Problemin adı, Yunanca *brachistos* (en kısa) ve *chronos* (zaman) sözcüklerinden gelir.

Sezgi en kısa yol olan doğru parçasını önerse de doğru parçası en hızlı yol değildir. Cismin başlangıçta dik bir eğimle inerek hızı erken kazanması, daha uzun bir yolu daha kısa sürede almasını sağlar. Problemi bir optimizasyon problemi yapan da yol uzunluğu ile hız arasındaki bu ödünleşimdir.

Optimizasyon teknikleri açısından problemin önemi, karar değişkeninin bir sayı ya da vektör değil, bir fonksiyon olmasıdır. Amaç fonksiyonu da her eğriye bir iniş süresi atayan bir fonksiyoneldir. Bu yönüyle problem, sonlu boyutlu optimizasyondan sonsuz boyutlu optimizasyona geçişin en klasik örneğidir. Bu raporda problem tarihsel ve literatür bağlamında ele alınmış, üç farklı yaklaşımla analitik olarak çözülmüş ve sonuç sayısal optimizasyonla doğrulanmıştır.

# 2. TARİHSEL GELİŞİM VE LİTERATÜR TARAMASI

## 2.1. Tarihsel Gelişim

Galileo, 1638'de yayımlanan *İki Yeni Bilim* adlı eserinde çember yayı boyunca inişin kiriş boyunca inişten daha hızlı olduğunu göstermiş, ancak en hızlı eğrinin çember yayı olduğunu yanlış biçimde öne sürmüştür [1], [2]. Huygens ise 1673'te sikloidin tautokron özelliğini, yani sikloit üzerindeki her noktadan bırakılan cismin en alt noktaya aynı sürede ulaştığını kanıtlamıştır [3].

Johann Bernoulli, problemi Haziran 1696'da *Acta Eruditorum* dergisinde dönemin matematikçilerine bir meydan okuma olarak yayımlamıştır [4]. Leibniz'in önerisiyle çözüm süresi uzatılmış ve 1697'de beş bağımsız çözüm ortaya çıkmıştır. Newton'ın çözümü Ocak 1697'de *Philosophical Transactions* dergisinde imzasız olarak yayımlanmış; Bernoulli, yazarı "pençesinden aslanı tanırım" (*ex ungue leonem*) sözüyle tanımıştır [5]. Mayıs 1697'de *Acta Eruditorum*'da Johann ve Jakob Bernoulli'nin çözümleri, Leibniz'in notu ve Newton'ın çözümünün Latince çevirisi birlikte yayımlanmış; l'Hôpital ve Tschirnhaus da çözüm göndermiştir [5], [6].

Johann Bernoulli'nin çözümü, ışığın kırılmasına dayanan zekice ancak probleme özgü bir yöntemdir [2]. Jakob Bernoulli'nin yaklaşımı ise eğrinin her küçük parçasının da optimal olması gerektiği fikrine dayanır ve sonraki genel yöntemlerin habercisidir. Bu genel yöntemi 1744'te Euler geliştirmiş, Lagrange'ın 1755'te önerdiği varyasyon gösterimiyle bugünkü Euler–Lagrange denklemi ortaya çıkmıştır [6].

## 2.2. Literatür Taraması

Klasik varyasyonlar hesabı kitapları, brakistokron problemini Euler–Lagrange denkleminin ilk örneği olarak işler ve çözümün minimum olduğunu Legendre ile Jacobi koşullarıyla doğrular [7]. Sussmann ve Willems [8], problemin aslında tarihteki ilk optimal kontrol problemi olduğunu savunmuş ve Euler–Lagrange denkleminden Weierstrass'a, oradan da Pontryagin maksimum ilkesine [9] uzanan gelişimi bu problem üzerinden anlatmıştır. Kirk [10] ile Bryson ve Ho [11], problemi Hamilton fonksiyonu ve ortak durum (*costate*) denklemleriyle çözen ders kitabı örnekleri sunar. Betts [12] ise problemi, doğrudan transkripsiyon yöntemleriyle doğrusal olmayan programlama (NLP) problemine dönüştürülen sayısal yaklaşımların standart test örneği olarak kullanır.

Literatürün önemli bir bölümü problemin genelleştirilmesine ayrılmıştır. Coulomb sürtünmesi eklendiğinde normal kuvvet eğrinin eğriliğine bağlı hâle gelir ve mekanik enerji korunmaz. Ashby ve arkadaşları [13] bu durumu kısıtlı bir varyasyon problemi olarak ele almış; Lipp [14] aynı problemi optimal kontrol çerçevesinde, Hayen [15] ise daha genel bir mekanik modelle incelemiştir. Venezian [16], Dünya'nın içinden geçen bir tünel için "karasal brakistokron" çözümünü türetmiş; Mertens ve Mingramm [17] ise bitiş noktasının bir eğri üzerinde serbest olduğu durumu çözmüştür. Eğitim alanında Babb ve Currie [18], problemi matematik, fizik ve tarihi birleştiren bir "geniş bağlam problemi" olarak önermiştir. Literatür, sürtünmesiz durumun tamamen çözüldüğünü; güncel çalışmaların ise sürtünmeli, korunumsuz ve serbest uçlu varyantlar ile sayısal yöntemler üzerinde yoğunlaştığını göstermektedir.

# 3. MATEMATİKSEL FORMÜLASYON

A noktası koordinat başlangıcı (0, 0) olarak alınmış ve y ekseni aşağı yönde pozitif seçilmiştir. Hedef nokta $B=(x_B,\,y_B)$ olup $x_B>0$ ve $y_B>0$'dır. Cisim noktasal kütleli kabul edilmiş; sürtünme ve hava direnci ihmal edilmiştir. Sürtünme olmadığından mekanik enerji korunur ve $y$ kadar alçalan cismin hızı

$$\tfrac{1}{2}\,m v^2 = m g y \quad\Rightarrow\quad v(y)=\sqrt{2 g y}$$

olur. Hız yalnızca düşülen yüksekliğe bağlıdır; eğrinin biçimi ise yol uzunluğunu ve hızın yol boyunca dağılımını belirler. Yay uzunluğu elemanı $ds=\sqrt{1+y'^2}\,dx$ ve $dt=ds/v$ olduğundan toplam iniş süresi

$$T[y]=\int_{0}^{x_B}\sqrt{\frac{1+y'(x)^2}{2 g\, y(x)}}\;dx$$

fonksiyoneliyle verilir. Böylece problem, $y(0)=0$ ve $y(x_B)=y_B$ sınır koşullarını sağlayan sürekli türevlenebilir eğriler arasında $T[y]$'yi en küçük yapan eğrinin bulunmasıdır. Sonlu boyutlu optimizasyonda minimum için $\nabla f=0$ koşulu nasıl gerekiyorsa, burada da fonksiyonelin birinci varyasyonunun sıfır olması ($\delta T=0$) gerekir.

# 4. ANALİTİK ÇÖZÜM

## 4.1. Euler–Lagrange Denklemi ve Beltrami Özdeşliği

$J[y]=\int F(x,y,y')\,dx$ biçimindeki bir fonksiyonelin ekstremumu için gerekli koşul Euler–Lagrange denklemidir:

$$\frac{\partial F}{\partial y}-\frac{d}{dx}\left(\frac{\partial F}{\partial y'}\right)=0$$

Denklem (2)'deki integrand $F=\sqrt{(1+y'^2)/y}\,/\sqrt{2g}$ biçimindedir ve $x$'e açıkça bağlı değildir. Bu durumda Denklem (3), birinci mertebeden Beltrami özdeşliğine indirgenir. Sabit çarpan atılarak işlem yapıldığında

$$F-y'\frac{\partial F}{\partial y'}=\frac{1}{\sqrt{y}\,\sqrt{1+y'^2}}=C \quad\Rightarrow\quad y\left(1+y'^2\right)=2R$$

elde edilir. Burada $2R=1/C^2$ bir sabittir.

## 4.2. Sikloit Çözümü

Denklem (4)'te $y=R\,(1-\cos\theta)$ dönüşümü yapılırsa $y'^2=\cot^2(\theta/2)$ ve $dx=R\,(1-\cos\theta)\,d\theta$ bulunur. A noktasından ($\theta=0$) başlanarak integral alındığında

$$x(\theta)=R\,(\theta-\sin\theta),\qquad y(\theta)=R\,(1-\cos\theta),\qquad 0\le\theta\le\theta_B$$

parametrik denklemleri elde edilir. Bu eğri, $R$ yarıçaplı bir çemberin $y=0$ doğrusu boyunca yuvarlanırken çevresindeki bir noktanın çizdiği sikloittir. Eğrinin A noktasındaki teğeti düşeydir; yani cisim önce serbest düşer gibi inerek hız kazanır.

$R$ ve $\theta_B$ sabitleri, eğrinin B noktasından geçme koşulundan bulunur. Oran alınarak $R$ yok edilirse

$$\frac{\theta_B-\sin\theta_B}{1-\cos\theta_B}=\frac{x_B}{y_B},\qquad R=\frac{y_B}{1-\cos\theta_B}$$

denklemleri elde edilir. Soldaki ifade $(0,\,2\pi)$ aralığında kesin artan olduğundan denklemin tek bir kökü vardır ve bu kök Newton–Raphson ya da Brent yöntemiyle kolayca bulunur. Sikloit üzerinde $dt=\sqrt{R/g}\;d\theta$ olduğundan en kısa iniş süresi

$$T^{*}=\theta_B\sqrt{\frac{R}{g}}$$

olarak bulunur. Örneğin B = (2 m; 1 m) ve g = 9,81 m/s² için $\theta_B$ = 3,508 rad (201,0°), R = 0,517 m ve T\* = 0,806 s elde edilir. $x_B/y_B=2>\pi/2$ olduğundan $\theta_B>\pi$'dir; bu nedenle eğri B'nin yaklaşık 3,4 cm altına iner ve ardından B'ye yükselir. Başka bir deyişle en hızlı yol, hedefin altına inmeyi de içerebilir.

## 4.3. Minimumun Doğrulanması

Euler–Lagrange denklemi yalnızca gerekli bir koşuldur. Bu problemde $\partial^2F/\partial y'^2>0$ olduğundan güçlendirilmiş Legendre koşulu sağlanır. Ayrıca A noktasından geçen sikloitler birbirinin A merkezli benzeridir ve A dışında kesişmez; dolayısıyla bir ekstremal alanı oluştururlar ve eşlenik nokta bulunmaz (Jacobi koşulu). Weierstrass yeterlilik teoremine göre sikloit yayı global minimumdur [7].

# 5. ALTERNATİF ÇÖZÜM YAKLAŞIMLARI

## 5.1. Bernoulli'nin Optik Yöntemi

Johann Bernoulli aynı sonuca varyasyonlar hesabını kullanmadan, Fermat'nın en kısa zaman ilkesine dayanarak ulaşmıştır [2]. Işık, kırılma indisi değişen bir ortamda en kısa sürede gideceği yolu izler ve katmanlar arasında Snell yasasına uyar: $\sin\alpha/v$ = sabit. Burada $\alpha$, ışının düşeyle yaptığı açıdır. Bernoulli düşey düzlemi çok ince yatay katmanlara ayırmış ve her katmandaki ışık hızının yerine cismin o derinlikteki hızını, $v=\sqrt{2gy}$, koymuştur. Eğri için $\sin\alpha=1/\sqrt{1+y'^2}$ olduğundan Snell yasası

$$\frac{\sin\alpha}{v}=\frac{1}{\sqrt{2gy}\,\sqrt{1+y'^2}}=\text{sabit}\quad\Rightarrow\quad y\left(1+y'^2\right)=2R$$

denklemine dönüşür. Bu sonuç, Beltrami özdeşliğinden elde edilen Denklem (4) ile aynıdır.

## 5.2. Optimal Kontrol Yaklaşımı

Problem, bir minimum zaman optimal kontrol problemi olarak da yazılabilir [8], [10], [11]. Durum değişkenleri cismin konumu $(x,\,y)$, kontrol değişkeni ise hız vektörünün yatayla yaptığı $\gamma$ açısıdır. Enerji korunumu kullanıldığında sistem denklemleri ve Hamilton fonksiyonu

$$\dot{x}=\sqrt{2gy}\,\cos\gamma,\qquad \dot{y}=\sqrt{2gy}\,\sin\gamma,\qquad H=1+\sqrt{2gy}\,\left(\lambda_x\cos\gamma+\lambda_y\sin\gamma\right)$$

biçimindedir; amaç fonksiyoneli ise bitiş zamanı $t_f$'dir. Pontryagin maksimum ilkesine göre üç koşul sağlanmalıdır: (i) $H$, $x$'e bağlı olmadığından $\lambda_x$ sabittir; (ii) $\partial H/\partial\gamma=0$ koşulundan $\tan\gamma=\lambda_y/\lambda_x$ bulunur; (iii) sistem otonom ve bitiş zamanı serbest olduğundan optimal yörünge boyunca $H=0$'dır. Bu üç koşul birleştirildiğinde

$$\frac{\cos\gamma}{\sqrt{2gy}}=-\lambda_x=\text{sabit}$$

elde edilir. $\cos\gamma=\sin\alpha$ olduğundan bu ifade de Snell yasasının kendisidir. Sikloit üzerinde optimal kontrol $\gamma^{*}(t)=\pi/2-(t/2)\sqrt{g/R}$ biçimindedir; yani optimal hareket yönü zamanla doğrusal olarak döner. Bu sonuç, Bryson ve Ho'nun verdiği klasik sonuçla uyumludur [11]. Üç yöntemin de aynı denkleme ulaşmasının nedeni, problemin yatay öteleme altında değişmez olmasıdır: Beltrami sabiti, Snell sabiti ve $\lambda_x$ ortak durum değişkeni aynı simetriden kaynaklanır.

# 6. SAYISAL ÇÖZÜM

Analitik sonucu doğrulamak ve analitik çözümü bulunmayan varyantlarda kullanılabilecek bir yöntemi göstermek amacıyla problem doğrudan yöntemle sayısal olarak çözülmüştür. $[0,\,x_B]$ aralığı $N$ parçaya bölünmüş; A ve B sabit tutularak $N-1$ iç düğümün yüksekliği karar değişkeni yapılmıştır. Düğümler, sikloidin A'daki düşey teğetini yakalamak için A'ya yakın bölgede sıklaştırılmıştır ($x_i=x_B\,(i/N)^2$). Her doğru parçası üzerinde ivme sabit olduğundan iniş süresi kapalı biçimde hesaplanır:

$$T(y_1,\dots,y_{N-1})=\sum_{i=0}^{N-1}\frac{2L_i}{v_i+v_{i+1}},\qquad v_i=\sqrt{2 g y_i}$$

Burada $L_i$, $i$. parçanın uzunluğudur. Böylece sonsuz boyutlu problem, $N-1$ değişkenli ve $y_i\ge 0$ sınır kısıtlı bir NLP problemine dönüşür. Problem, analitik gradyan kullanılarak SciPy kütüphanesindeki L-BFGS-B (sınırlı bellekli yarı-Newton) algoritmasıyla çözülmüş; başlangıç tahmini olarak doğru parçası alınmıştır. Farklı eğriler boyunca hesaplanan iniş süreleri Tablo 1'de ve Şekil 1'de verilmiştir.

Table: Tablo 1. B = (2 m; 1 m) noktasına farklı eğriler boyunca iniş süreleri

| Eğri                               | İniş süresi T [s] | Sikloide göre fark [%] |
|:-----------------------------------|:-----------------:|:----------------------:|
| Sikloit (analitik optimum)         | 0,806             | –                      |
| Parabol, $x=x_B\,(y/y_B)^2$        | 0,825             | +2,4                   |
| Çember yayı (A'da düşey teğetli)   | 0,830             | +3,1                   |
| Doğru parçası                      | 1,010             | +25,3                  |

![Şekil 1. A'dan B = (2 m; 1 m) noktasına dört farklı eğri ve iniş süreleri](sekil1_egri_karsilastirma.png){width=14cm}

Tablo 1, en kısa yol olan doğru parçasının en yavaş seçenek olduğunu göstermektedir. Galileo'nun önerdiği çember yayı doğru parçasından çok daha iyidir, ancak optimum değildir. Sayısal optimizasyonun sonuçları Şekil 2'de verilmiştir. N = 5 parça ile bulunan süre analitik değerden %0,65, N = 20 ile %0,047, N = 160 ile yalnızca %0,0009 sapmaktadır. Sikloide olan en büyük düşey sapma, 160 parçada 0,3 mm'dir. Parça sayısı iki katına çıktığında hata yaklaşık dörtte birine inmektedir; yani yöntem ikinci mertebeden yakınsamaktadır. En büyük problem (159 değişken) standart bir bilgisayarda 0,05 saniyenin altında çözülmüştür.

![Şekil 2. (a) N = 5, 10 ve 40 parçalı sayısal optimum eğriler ile analitik sikloit; (b) süre hatasının parça sayısına göre değişimi (logaritmik ölçek)](sekil2_sayisal_yakinsama.png){width=15cm}

# 7. GENİŞLETMELER VE UYGULAMALAR

Klasik problemin varsayımları değiştirildiğinde çözüm artık sikloit olmaz. Coulomb sürtünmesi eklendiğinde eğri daha sığ bir biçim alır ve çözüm için kısıtlı varyasyon ya da optimal kontrol yöntemleri gerekir [13]–[15]. Merkezî bir yerçekimi alanında, örneğin homojen yoğunluklu Dünya'nın içinden geçen bir tünelde, en hızlı yol hiposikloittir [16]. Bitiş noktası bir eğri üzerinde serbest bırakıldığında enine koşul (*transversality*) gereği optimal yol hedef eğriyi dik keser [17]. Sikloidin tautokron özelliği ise Huygens tarafından periyodu genlikten bağımsız olan sarkaçlı saatlerin tasarımında kullanılmıştır [3].

Problemin doğrudan uygulamaları arasında kayak ve kaykay rampaları, su kaydırakları ve dökme malzeme olukları sayılabilir [17]. Daha önemli mirası ise yöntemseldir: Havacılık ve uzay alanında minimum zamanlı tırmanma ve fırlatma yörüngeleri, robotikte minimum zamanlı yol planlama ve ulaştırmada hız profili optimizasyonu aynı Hamilton yapısıyla çözülmektedir [11], [12]. Optimizasyon dersi açısından problem; birinci mertebe gerekli koşulu ($\nabla f=0$ ile Euler–Lagrange denklemi), ikinci mertebe yeterli koşulu (pozitif tanımlı Hessian ile Legendre ve Jacobi koşulları) ve ayrıklaştırma yoluyla sonsuz boyutlu bir problemin sonlu boyutlu NLP'ye dönüştürülmesini tek bir örnekte bir araya getirir.

# 8. SONUÇ

Bu çalışmada brakistokron probleminin çözümünün sikloit olduğu üç bağımsız yoldan gösterilmiştir. Varyasyonlar hesabında Beltrami özdeşliği, Bernoulli'nin optik yönteminde Snell yasası ve optimal kontrolde Pontryagin ilkesi aynı korunum bağıntısını, yani $y\,(1+y'^2)$ = sabit denklemini vermektedir. Sayısal deneyde B = (2 m; 1 m) için en kısa iniş süresi 0,806 s olarak bulunmuş, doğru parçasının bu süreyi %25 aştığı görülmüştür. Doğrudan ayrıklaştırma yöntemi, 160 parça ile analitik sonuca %0,001'den daha yakın bir değer üretmiştir. Bu sonuç, aynı yaklaşımın analitik çözümü bulunmayan sürtünmeli ve genelleştirilmiş varyantlarda da güvenle kullanılabileceğini göstermektedir.

1696'da bir meydan okuma olarak ortaya atılan bu soru; varyasyonlar hesabını, analitik mekaniği ve modern optimal kontrol teorisini besleyen bir başlangıç noktası olmuştur. Bu yönüyle brakistokron problemi, optimizasyon tekniklerinin hem tarihsel hem de öğretici açıdan en değerli örneklerinden biridir. Çalışmanın devamında sürtünmeli brakistokron probleminin aynı sayısal çerçevede çözülmesi ve doğrudan yöntemin atış (*shooting*) tabanlı dolaylı yöntemle karşılaştırılması önerilmektedir.

# KAYNAKÇA {.unnumbered}

::: {custom-style="Kaynak"}
[1]	G. Galilei, *Discorsi e Dimostrazioni Matematiche intorno a Due Nuove Scienze*. Leiden: Elzevir, 1638.

[2]	H. Erlichson, "Johann Bernoulli's brachistochrone solution using Fermat's principle of least time," *European Journal of Physics*, c. 20, s. 299–304, 1999.

[3]	C. Huygens, *Horologium Oscillatorium*. Paris: F. Muguet, 1673.

[4]	J. Bernoulli, "Problema novum ad cujus solutionem Mathematici invitantur," *Acta Eruditorum*, c. 15, s. 269, Haziran 1696.

[5]	J. J. O'Connor ve E. F. Robertson, "The brachistochrone problem," *MacTutor History of Mathematics Archive*, University of St Andrews. Erişim adresi: https://mathshistory.st-andrews.ac.uk/HistTopics/Brachistochrone/ (Erişim tarihi: 6 Aralık 2026).

[6]	H. H. Goldstine, *A History of the Calculus of Variations from the 17th through the 19th Century* (Studies in the History of Mathematics and Physical Sciences, c. 5). New York: Springer, 1980, doi: 10.1007/978-1-4613-8106-8.

[7]	I. M. Gelfand ve S. V. Fomin, *Calculus of Variations*, R. A. Silverman, Çev. Englewood Cliffs, NJ: Prentice-Hall, 1963.

[8]	H. J. Sussmann ve J. C. Willems, "300 years of optimal control: From the brachystochrone to the maximum principle," *IEEE Control Systems Magazine*, c. 17, sy. 3, s. 32–44, Haziran 1997, doi: 10.1109/37.588098.

[9]	L. S. Pontryagin, V. G. Boltyanskii, R. V. Gamkrelidze ve E. F. Mishchenko, *The Mathematical Theory of Optimal Processes*, K. N. Trirogoff, Çev., L. W. Neustadt, Ed. New York: Interscience, 1962.

[10]	D. E. Kirk, *Optimal Control Theory: An Introduction*. Englewood Cliffs, NJ: Prentice-Hall, 1970.

[11]	A. E. Bryson ve Y.-C. Ho, *Applied Optimal Control: Optimization, Estimation, and Control*, gözden geçirilmiş bs. Washington, DC: Hemisphere, 1975.

[12]	J. T. Betts, *Practical Methods for Optimal Control and Estimation Using Nonlinear Programming*, 2. bs. Philadelphia: SIAM, 2010.

[13]	N. Ashby, W. E. Brittin, W. F. Love ve W. Wyss, "Brachistochrone with Coulomb friction," *American Journal of Physics*, c. 43, sy. 10, s. 902–906, 1975, doi: 10.1119/1.9976.

[14]	S. C. Lipp, "Brachistochrone with Coulomb friction," *SIAM Journal on Control and Optimization*, c. 35, sy. 2, s. 562–584, 1997, doi: 10.1137/S0363012995287957.

[15]	J. C. Hayen, "Brachistochrone with Coulomb friction," *International Journal of Non-Linear Mechanics*, c. 40, sy. 8, s. 1057–1075, 2005, doi: 10.1016/j.ijnonlinmec.2005.02.004.

[16]	G. Venezian, "Terrestrial brachistochrone," *American Journal of Physics*, c. 34, sy. 8, s. 701, Ağustos 1966, doi: 10.1119/1.1973207.

[17]	S. Mertens ve S. Mingramm, "Brachistochrones with loose ends," *European Journal of Physics*, c. 29, sy. 6, s. 1191–1199, 2008, doi: 10.1088/0143-0807/29/6/008.

[18]	J. Babb ve J. Currie, "The brachistochrone problem: Mathematics for a broad audience via a large context problem," *The Mathematics Enthusiast*, c. 5, sy. 2–3, s. 169–184, 2008.
:::
