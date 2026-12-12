# Bir A/B testi seni nasıl yanıltır: Cookie Cats’i yeniden inceleyelim

*A/B testi bir ürünün iki halini rastgele iki gruba gösterip hangisinin daha iyi çalıştığını ölçmenin en yaygın yoludur. Bu yazı ise iyi bir testin adımlarını tek bir gerçek test üzerinden tekrar anlatıyor. O test de mobil oyunların belki de en çok analiz edilen A/B testi olan Cookie Cats. Bu, ürün, pazarlama ya da veri tarafında test kuran ya da bir test sonucuna bakıp karar veren herkesin okuması gereken bir yazı.*

## Oyun ve test

Cookie Cats, Danimarkalı stüdyo Tactile Entertainment’ın yayınladığı aynı renkten üç taşı yan yana getirmeye dayanan bir bulmaca oyunu. Oyunda belli seviyelerde bir kapı var. Kapı, oyuncunun ilerlemesini bir süreliğine durduran bir engel. Kapıya gelen oyuncu bir sonraki seviyeye geçmek için ya bir süre bekliyor ya da oyun içinden satın alma yapıyor. Bu tür kapılar mobil oyunlarda oldukça yaygın. Amaç hem oyuncuya mola verdirip oyundan çabuk sıkılmasını önlemek hem de bir kısmını satın almaya yönlendirmek. Stüdyo da bu ilk kapının yerini test etmek istemiş. Oyunu yeni yükleyen tam olarak 90.189 oyuncu rastgele iki gruba ayrılmış. Bir grupta kapı her zamanki gibi 30. seviyede, öbür grupta ise 40. seviyede.

Veri setinde her oyuncu için dört bilgi var. Hangi grupta olduğu, ilk 14 günde kaç tur oynadığı, oyunu yükledikten bir gün sonra geri dönüp dönmediği ve yedi gün sonra geri dönüp dönmediği. Son ikisine sektörde 1. gün ve 7. gün tutma oranı deniyor. Yani oyunu yükleyenlerin yüzde kaçının belli bir gün sonra hâlâ oynadığı.

Bu veri seti veri bilimi eğitimlerinde ve blog yazılarında oldukça sık kullanılıyor. Bu analizlerin çoğu da aynı sonuca varıyor. Kapı 30. seviyedeyken 7. gün tutma oranı yüzde 19,0, 40. seviyeye taşındığında ise yüzde 18,2. Fark 0,82 puan ve istatistiksel olarak anlamlı. Puan burada yüzde puanı anlamında, yani iki yüzde arasındaki düz fark. Karar da buna göre veriliyor ve kapı 30’da kalıyor.

Ben de bu testi [bulmaca oyunları çalışmam](/puzzle/tr/) için baştan analiz ettim. Bulduğum şey ise bu kararı oldukça zayıflatıyor. Aşağıda iyi bir A/B testinin adımlarını sırayla anlatıyorum ve her adımda Cookie Cats’e geri dönüyorum. Test bazı adımlardan geçiyor, bazılarından ise geçemiyor.

## Testten önce: soru, ölçü ve güç

İyi bir test, veri toplanmadan önce yazılan birkaç cümleyle başlar. Neyi değiştiriyorum, kimi etkilemesini bekliyorum, başarıyı hangi sayıyla ölçeceğim ve ne kadar büyük bir farkı önemsiyorum. Bu cümleler sonuçlar geldikten sonra yazılırsa insan farkında olmadan veride en iyi görünen sayıyı seçmeye başlıyor.

Cookie Cats’te bu hazırlık önemli bir ayrıntıyı ortaya çıkarıyor. Kapı ancak 30. seviyeye gelen oyuncuyu etkileyebilir. 30. seviyeye gelmek için de en az 29 tur oynamak gerekiyor. Oyuncuların ise sadece yüzde 37’si ilk iki haftada bu kadar oynamış. Geri kalan yüzde 63 hangi grupta olursa olsun kapıyı hiç görmüyor. Yani değişiklik oyuncuların üçte birinden biraz fazlasına dokunuyor, etkisi de tüm oyunculara yayıldığında oldukça küçülüyor.

Ana ölçüyü de test başlamadan seçmek gerekiyor. Bu testte iki aday var, 1. gün ve 7. gün. Ben 7. günü seçerdim, çünkü kapı bir bekleme getiriyor ve asıl merak edilen de oyuncunun bu bekleyişten sonra oyuna geri dönüp dönmediği. Seçimin önceden yapılması burada gerçekten önemli. 1. günde fark 0,59 puan ve anlamlı değil, 7. günde ise anlamlı. İki ölçüye de bakıp anlamlı çıkanı seçmek, şansı iki kez denemek demek.

Son hazırlık da testin ne kadar küçük bir farkı yakalayabileceğini hesaplamak. Buna istatistikte güç analizi deniyor. Ölçülmek istenen fark ne kadar küçükse o kadar çok oyuncu gerekiyor. Cookie Cats’in 90.189 oyuncusu, 7. gün tutmada yaklaşık 0,73 puanlık bir farkı yüzde 80 olasılıkla yakalamaya yetiyor. Yüzde 80 olasılık da gerçekten o büyüklükte bir fark varsa testin onu her beş denemenin dördünde bulacağı anlamına geliyor. Kapıyı görebilecek oyuncularla sınırlı kalınca ise bu eşik 1,51 puana çıkıyor. Yani daha küçük bir gerçek fark varsa test onu büyük olasılıkla göremiyor.

Kendi testin için bu hesabı aşağıdaki araçla yapabilirsin. Başlangıç değerleri Cookie Cats’ten geliyor.

::: calculator

## İlk kontrol: grupların büyüklüğü

Rastgele bölünmüş iki grup aşağı yukarı eşit büyüklükte olmalı. Cookie Cats’te ise kapı 30 grubunda 44.700, kapı 40 grubunda da 45.489 oyuncu var. Eşit bir bölünmede ikisinin de 45.094 civarında olması beklenirdi. Aradaki fark 789 oyuncu. Küçük bir sayı gibi görünüyor ama 90 bin kişilik bir testte bu kadar büyük bir farkın şans eseri çıkma olasılığı yaklaşık yüzde 0,9. Yani yüz testte birden az.

Bu durumun adı örneklem oranı uyumsuzluğu, İngilizcede de sample ratio mismatch ya da kısaca SRM. Microsoft’un deney ekibinden araştırmacılar bunu sonuçlara güvenmeden önce yapılması gereken ilk kontrol olarak görmekte ([Fabijan ve diğerleri, 2019](https://doi.org/10.1145/3292500.3330722)). Çünkü bir gruptan oyuncu eksikse eksilen oyuncular genelde rastgele seçilmiş kişiler olmuyor. Bir yazılım hatası ya da bir filtre belli türde oyuncuları gruptan düşürüyor. Bu da iki grubun artık aynı türde insanlardan oluşmadığı anlamına geliyor.

Kayıp oyuncuların nerede olduğunu bulmak için oyuncuları kapıyı görebilecek olanlar ve göremeyecek olanlar diye ikiye ayırdım. Bu ayrım kapının yerinden etkilenmiyor, çünkü 29 tura kadar iki gruptaki oyun tamamen aynı. Kapıyı görebilecek oyuncularda gruplar neredeyse eşit, 16.958’e 16.924. Kapıyı hiç göremeyecek olanlarda ise kapı 40 grubunda 823 oyuncu fazla. Yani eksik oyuncular kapı 30 grubundan ve az oynayan oyunculardan düşmüş.

::: chart split
Cookie Cats A/B testi verisi, 90.189 oyuncu · 21_ab_guide.py ile hesaplandı
:::

## Kapıyı hiç görmeyenler

Bu ayrımın bir faydası daha var. Kapıyı hiç görmeyen oyuncular için iki grup arasında gerçek bir fark olamaz, çünkü onlar için oyun birebir aynı. Tıpta ilacın yanında verilen etkisiz hapa benzediği için böyle bir gruba plasebo grubu deniyor. Burada bir fark çıkarsa o farkın kaynağı kapı olamaz.

Kapıyı hiç görmeyenlerde 7. gün tutma oranı kapı 30 grubunda yüzde 4,12, kapı 40 grubunda ise yüzde 3,84. Fark 0,27 puan. Tek başına istatistiksel olarak anlamlı değil ama sıfırdan da uzak ve yönü de yine kapı 30 lehine. Eksik oyuncular az oynayan ve büyük olasılıkla geri dönmeyen oyuncular olduğu için kapı 30 grubu olduğundan biraz daha sadık görünüyor.

## Adil bir karşılaştırma

Bu iki bulgu yan yana konunca 0,82 puanlık farkın tamamının kapıdan gelmediği anlaşılıyor. Bir kısmı grupların farklı oyunculardan oluşmasından kaynaklanıyor.

Daha adil bir tahmin için kapının etkisini önce sadece kapıyı görebilecek oyuncularda ölçtüm, çünkü orada iki grup eşit. Sonra bu etkiyi o oyuncuların tüm oyunculardaki payıyla, yani yüzde 37,2 ile çarptım. Bu payı da eksiksiz olan kapı 40 grubundan aldım. Kapıyı görmeyenlerde gerçek etki sıfır olduğu için tüm oyunculardaki etki de bu ikisinin çarpımına eşit oluyor. Aşağıdaki grafik 0,82 puanın adım adım nasıl eridiğini gösteriyor.

::: chart waterfall
Cookie Cats A/B testi verisi · 20_gate_experiment.py ve 21_ab_guide.py ile hesaplandı
:::

Sonuç 0,36 puan, yani yaygın analizdeki rakamın yarısından az. Güven aralığı da kapı 40 lehine 0,05 puan ile kapı 30 lehine 0,76 puan arasında. Güven aralığı, aynı test defalarca yapılsaydı gerçek farkın büyük olasılıkla nerede olacağını gösteriyor. Bu aralık sıfırı da içine aldığı için kapıyı 40’a taşımanın 7. gün tutmayı düşürdüğü bu veriyle kesin olarak söylenemiyor. p değeri de yaklaşık 0,08. p değeri ise gerçekte hiç fark yokken en az bu kadar büyük bir farkın şans eseri görülme olasılığı. Yaygın eşik 0,05 olduğu için sonuç bu eşiğin üstünde kalıyor.

::: chart intervals
Yaygın analiz için iki oran z testi, adil tahmin için 4.000 tekrarlı bootstrap · 20_gate_experiment.py
:::

Bunu bir de işletme diliyle anlatmak gerekirse oyunu yükleyen her 100.000 oyuncudan yaygın analize göre 820 kişi daha az 7. günde geri dönüyor. Adil tahmine göre ise bu sayı 361. Aralığı da 47 kişilik küçük bir kazançtan yaklaşık 760 kişilik bir kayba kadar uzanıyor.

## Erken bakmanın bedeli

Cookie Cats verisinde oyuncuların teste hangi gün katıldığı yok. Bu yüzden bu adımı bir simülasyonla anlatacağım. Testlerde en sık yapılan hata da aslında burada. Test sürerken sonuçlara her gün bakmak ve fark anlamlı göründüğü ilk gün testi durdurmak.

Bunu görmek için tam olarak 20.000 adet A/A testi simüle ettim. A/A testinde iki grup aynı şeyi görüyor, yani aralarında gerçek bir fark yok. Her testte Cookie Cats kadar oyuncu var ve 7. gün tutma oranı da Cookie Cats’teki gibi yüzde 18,6. Oyuncular da 14 güne eşit dağılarak geliyor.

Sadece en sonda bir kez bakıldığında testlerin yüzde 4,9’u yanlışlıkla anlamlı çıkıyor. Bu da beklenen yüzde 5’e oldukça yakın, çünkü 0,05 eşiği zaten bu demek. Her gün bakıp ilk anlamlı günde durunca ise bu oran yüzde 21,9’a çıkıyor. Yani gerçekte hiçbir fark yokken her beş testten biri bir kazanan buluyor.

::: chart peeking
20.000 simüle A/A testi, her biri 90.189 oyuncu ve yüzde 18,6 tutma oranıyla · 21_ab_guide.py
:::

Erken durdurulan testler farkı da büyütüyor. Durdurulan testlerin yarısına yakını ilk üç gün içinde duruyor. Durdukları anda gösterdikleri fark ortalama 1,30 puan. Aynı testler 14 gün sürdürülseydi ortalama fark 0,34 puana inecekti ve bu testlerin sadece yüzde 23’ü sonda da anlamlı kalacaktı. Yani erken durdurulan bir test hem olmayan bir farkı buluyor hem de onu neredeyse dört kat büyük gösteriyor.

Bu sorunun istatistikteki adı tekrarlanan anlamlılık testi ve 1960’lardan beri biliniyor ([Armitage, McPherson ve Rowe, 1969](https://doi.org/10.2307/2343787)). Çözümü de oldukça basit. Ya gereken oyuncu sayısı baştan belirlenip sonuca sadece sonda bakılıyor ya da sürekli izlemeye uygun istatistik yöntemleri kullanılıyor ([Johari ve diğerleri, 2017](https://doi.org/10.1145/3097983.3097992)).

## Ortalamanın tuzağı

Tutma oranlarının yanında bir de oynanan tur sayısı var. Kapı 30 grubundaki oyuncular ilk 14 günde ortalama 52,5 tur, kapı 40 grubundakiler ise 51,3 tur oynamış. İlk bakışta kapı 30 yine daha iyi görünüyor.

Ama kapı 30 grubunda 49.854 tur oynamış bir oyuncu var. İkinci en çok oynayan oyuncu ise 2.961 turda kalıyor. İki haftada 49.854 tur günde 3.500’den fazla tur demek, bu da büyük olasılıkla bir veri hatası ya da bir bot. Bu tek oyuncu çıkarılınca kapı 30’un ortalaması da 51,3’e iniyor ve fark tamamen kayboluyor. Ortanca oyuncu ise iki grupta da 16 ile 17 tur oynamış. Ortanca, oyuncular sıralandığında tam ortada kalan değer olduğu için böyle uç değerlerden etkilenmiyor.

Tur sayısı ya da harcanan para gibi birkaç kişinin çok yüksek değerler aldığı ölçülerde bu yüzden sadece ortalamaya bakmak oldukça yanıltıcı olabiliyor. Ortancaya, dağılımın tamamına ve en uçtaki birkaç kayda da bakmak gerekiyor. Bu arada 3.994 oyuncu da oyunu yükleyip hiç tur oynamamış.

## Anlamlı olmak ve önemli olmak

Bir sonucun istatistiksel olarak anlamlı olması, farkın rastlantı olmadığına dair yeterli kanıt bulunduğu anlamına geliyor. Farkın işletme için önemli olup olmadığı ise ayrı bir soru. İkisine birlikte bakınca Cookie Cats için tablo şöyle oluyor.

- Kapıyı 40’a taşımanın 7. gün tutmayı düşürdüğü bu veriyle kanıtlanamıyor. Bir zarar varsa da büyük olasılıkla 100.000 oyuncuda birkaç yüz kişilik bir kayıp.
- Kapının yeri gelirle de ilgili, çünkü kapıda bekleyen oyuncuların bir kısmı satın alma yapıyor. Veri setinde gelir yok. Bu yüzden bu testle verilecek her karar resmin sadece bir kısmına dayanıyor.
- 0,36 puanlık bir etkiyi yüzde 80 olasılıkla yakalamak için bölünmesi düzgün yeni bir test yaklaşık 219.500 oyuncu gerektiriyor. Bu da orijinal testin 2,4 katı.

Benim önerim de bu yüzden önce bölünme hatasının kaynağını bulmak. Hata düzeltildikten sonra da yeterince büyük yeni bir test kurmak ya da kararı gelir verisiyle birlikte vermek. Kapının 30’da kalması yanlış bir karar olmayabilir. Ama yaygın analizin gösterdiği kadar sağlam bir karar da değil.

## Kontrol listesi

Bir sonraki testin için yanında tutabileceğin kısa bir liste.

- Test başlamadan hipotezi, ana ölçüyü ve önemsediğin en küçük farkı yaz.
- Değişikliği kimin görebileceğini düşün ve etkiyi o oyuncularda da ölç.
- Gereken oyuncu sayısını önceden hesapla ve test bitmeden durdurma.
- Sonuçlara bakmadan önce grupların büyüklüğünü kontrol et.
- Değişikliğin dokunamayacağı bir grup varsa onu plasebo grubu olarak kullan.
- Tek bir p değerinin yanında güven aralığına da bak.
- Ortalamaların yanında ortancaya ve uç değerlere de bak.
- Kararı istatistiksel anlamlılıkla birlikte işletmeye etkisine göre ver.

Bir dahaki A/B testinde sonuç tablosundan önce iki grubun büyüklüğüne bakarsan bu yazı da amacına ulaşmış demektir.

## Yöntem

**Veri.** Cookie Cats A/B testinin herkese açık kopyası, 90.189 satır. Her satırda oyuncu numarası, grup (gate_30 ya da gate_40), ilk 14 gündeki tur sayısı, 1. gün ve 7. gün tutma bilgisi var.

**Tutma oranı farkları.** İki oran için z testi. Güven aralıkları yüzde 95 düzeyinde Wald aralığı. p değerleri iki yönlü.

**Bölünme kontrolü.** Toplam grup büyüklükleri için tek serbestlik dereceli ki kare uyum testi, alt gruplar için de kesin binom testi. Kapıyı görebilecek oyuncu, ilk 14 günde en az 29 tur oynamış oyuncu. Başarısız denemeler de tur sayıldığı için 29 tur kapıya ulaşmak için gerekli ama yeterli değil. Bu yüzden bu gruba kapıyı görebilecek oyuncular diyorum. 29 tura kadar iki gruptaki oyun aynı olduğu için bu ayrım kapının yerinden etkilenmiyor.

**Adil tahmin.** Kapı 40 grubunda kapıyı görebilecek oyuncuların payı ile bu oyuncular arasındaki 7. gün farkının çarpımı. Güven aralığı ve p değeri, iki grubun ayrı ayrı yeniden örneklendiği 4.000 tekrarlı bootstrap ile hesaplandı ([Efron, 1979](https://doi.org/10.1214/aos/1176344552)). Bootstrap, eldeki veriden yerine koyarak tekrar tekrar örnek çekip tahminin ne kadar oynadığını ölçen bir yöntem.

**Güç ve örneklem.** İki yönlü yüzde 5 anlamlılık ve yüzde 80 güç için normal yaklaşımlı formül. Sayfadaki hesaplayıcı da aynı formülü kullanıyor ve hesabı tarayıcının içinde yapıyor.

**Simülasyon.** 20.000 A/A testi. Her testte 90.189 oyuncu 14 güne eşit dağılıyor ve her oyuncu yazı tura ile bir gruba atanıyor. Her oyuncunun 7. günde geri dönme olasılığı iki grupta da Cookie Cats’in ortalaması olan yüzde 18,6. Her günün sonunda o güne kadar gelen bütün oyuncularla bir z testi yapıldı.

## Kaynakça

**Veri**

- Tactile Entertainment, Cookie Cats A/B testi verisi. Herkese açık kopya: [github.com/robguilarr/ab_testing_cookie_cats](https://github.com/robguilarr/ab_testing_cookie_cats).

**Yöntem**

- Kohavi, R., Tang, D. ve Xu, Y. (2020). *Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing.* Cambridge University Press. [doi.org/10.1017/9781108653985](https://doi.org/10.1017/9781108653985)
- Fabijan, A., Gupchup, J., Gupta, S., Omhover, J., Qin, W., Vermeer, L. ve Dmitriev, P. (2019). Diagnosing Sample Ratio Mismatch in Online Controlled Experiments. *KDD 2019.* [doi.org/10.1145/3292500.3330722](https://doi.org/10.1145/3292500.3330722)
- Armitage, P., McPherson, C. K. ve Rowe, B. C. (1969). Repeated Significance Tests on Accumulating Data. *Journal of the Royal Statistical Society, Series A.* [doi.org/10.2307/2343787](https://doi.org/10.2307/2343787)
- Johari, R., Koomen, P., Pekelis, L. ve Walsh, D. (2017). Peeking at A/B Tests. *KDD 2017.* [doi.org/10.1145/3097983.3097992](https://doi.org/10.1145/3097983.3097992)
- Efron, B. (1979). Bootstrap Methods: Another Look at the Jackknife. *The Annals of Statistics.* [doi.org/10.1214/aos/1176344552](https://doi.org/10.1214/aos/1176344552)

**Yazılım**

- Python 3 ve NumPy ([Harris ve diğerleri, 2020](https://doi.org/10.1038/s41586-020-2649-2)). Bulmaca çalışmasındaki analiz için ayrıca SciPy ve DuckDB. Kod: 20_gate_experiment.py ve 21_ab_guide.py.
