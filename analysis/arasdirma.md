# Kuboklar və milli komandalar (25.12.2026)

Avropa kubokları, ölkə kubokları və milli komandalar da əmsal reytinqinə keçirildi (`pipeline/kubok.py`, `pipeline/bazar.py`). Əvvəl klublar yalnız Elo ilə, milli komandalar yalnız nəticələrlə müqayisə olunurdu, milli komandaların əmsalı isə heç işlədilmirdi.

Necə işləyir:

- Hər liqanın o birilərdən nə qədər güclü olduğu (`g` cədvəli) kubok oyunlarına verilən əmsallardan öyrənilir.
- Güc fərqi hər kubokda eyni qədər işləmir: Avropa kuboklarında 99%, eyni liqanın klubları arasında 98%, ölkə kubokunda 83% (yəqin ki, böyük klublar orada tez-tez ehtiyat oyunçularla çıxır), yoldaşlıq oyununda 54%.
- Oyunun yeri stadionun ölkəsindən tapılır: ev, neytral meydan, "ev sahibi" başqa ölkədə, qonağın ölkəsi.
- Bizim liqalardan olmayan 111 klub (məsələn, Qarabağ, Sabah) kubokdakı əmsallarından reytinq alır.
- Oyunun öz əmsalı erkən çıxanda bizim hesab da pay alır, oyuna yaxınlaşdıqca bu pay sıfıra enir. Açılış əmsalında log-itki: kubok 0,9607 → 0,9535, milli komanda 0,8422 → 0,8272.

2019-cu ildən 21.041 oyun yığılıb, 12.006-sının əmsalı var. Ayarlar klublarda iyul 2023-dən, milli komandalarda yanvar 2024-dən əvvəlki oyunlarda seçilib, cədvəldəkilər ondan sonrakılardır. "Yeni" hər oyundan 8 gün əvvəl məlum olanlarla hesablanıb. Rəqəmlər `analysis/kubok_yoxla.py` ilə təkrar çıxarılır.

| Düz tapma (log-itki) | Oyun | Köhnə | Yeni, 8 gün əvvəl | Yeni, əmsal çıxandan sonra |
|---|---|---|---|---|
| Fərqli liqaların klubları, Elo-su olan | 1.549 | 52,9% (0,9890) | 57,1% (0,9354) | 58,4% (0,9215) |
| onlardan Çempionlar, Avropa, Konfrans Liqası | 867 | 55,0% (0,9725) | 55,6% (0,9593) | 56,9% (0,9481) |
| onlardan ölkə kubokları | 535 | 49,7% (1,0159) | 60,9% (0,8817) | 62,1% (0,8609) |
| Eyni liqanın iki klubu | 866 | 48,8% (1,0154) | 49,0% (1,0088) | 50,1% (0,9937) |
| Elo-su olmayan klub | 1.260 | proqnoz yox idi | 55,9% (0,9536) | 56,7% (0,9395) |
| Bizim liqalardan olmayan klub | 1.030 | proqnoz yox idi | 56,9% (0,9261) | 58,7% (0,9076) |
| Milli komandalar, əmsalı olan | 2.316 | 60,5% (0,8538) | 61,7% (0,8438) | 61,7% (0,8238) |
| onlardan neytral meydanda | 724 | 56,2% (0,9061) | 58,4% (0,8881) | 57,6% (0,8755) |
| Milli komandalar, əmsalı olmayan | 713 | 58,9% (0,8907) | 57,4% (0,8927) | |

| Deyilən → gələn | Köhnə | Yeni, 8 gün əvvəl | Yeni, əmsalla |
|---|---|---|---|
| Kubok, fərqli liqalar, 65%+ qalib | 292 oyun, 74,6 → 72,9 | 363 oyun, 75,3 → 79,1 | 384 oyun, 76,0 → 79,2 |
| Kubok, fərqli liqalar, 80%+ uduzmur | 629 oyun, 87,0 → 82,5 | 705 oyun, 87,3 → 85,8 | 733 oyun, 87,6 → 86,2 |
| Milli komanda, 65%+ qalib | 879 oyun, 78,9 → 79,5 | 875 oyun, 78,2 → 80,2 | 899 oyun, 79,5 → 82,3 |
| Milli komanda, 80%+ uduzmur | 1.409 oyun, 90,0 → 91,4 | 1.472 oyun, 90,0 → 92,1 | 1.501 oyun, 90,1 → 91,9 |

Köhnə sayt klub kubokunda oyunun əmsalı çıxandan sonra onu işlədirdi, ona görə orada xeyir əsasən əmsaldan əvvəlki günlərdədir. Əmsalı olmayan milli komandalarda (kiçik ölkələr) xeyir yoxdur, fərq təsadüf qədərdir.

Tapılan və düzəldilən səhvlər:

- Qadın komandalarının oyunları kişi klubu kimi göstərilirdi (ad eynidir). İndi turnirin və komandanın nömrəsinə baxılır.
- Eyni liqanın iki klubu kubokda oynayanda əmsalı liqa oyununun üstünə yazılırdı: 26 dekabr Fulham – Brighton 9 yanvar kubok oyununun əmsalı ilə hesablanırdı. İndi ayrıca saxlanılır.
- Kubok oyununda Misli əmsalı görünmürdü.

Xeyri olmayan: liqa oyunlarının gücünü kubok oyunlarından da öyrənmək (42.155 oyun, 16 əsas liqada log-itki 0,0002 ± 0,0002, 5 böyük liqada 0,0000 ± 0,0004). Ona görə liqa faizləri olduğu kimi qalıb, kubok üçün ayrıca güc saxlanılır.

Mənbələr: ESPN (nəticələr, əmsallar, stadionlar), football-data.co.uk, International football results.

# Faiz necə dəqiqləşdi? (25.12.2026)

Məqsəd: əsas liqalarda daha düzgün faiz. Hər fikir əvvəl keçmiş oyunlarda ölçülüb, sayta yalnız xeyir verən qatılıb. Rəqəmlər `python3 analysis/bazar_yoxla.py QOVLUQ` və `node analysis/canli_reqem.mjs live.json` ilə təkrar çıxarıla bilər.

## 1. Komandanın gücü bukmekerlərin keçmiş əmsallarından (`pipeline/bazar.py`, `bazar.json`)

Oyundan əvvəlki son əmsal komandanın gücünü nəticədən daha yaxşı göstərir: bir oyunun hesabı təsadüfdən çox asılıdır, əmsal isə yox. Ona görə hər komandanın gücü əvvəlki oyunlarına verilən əmsallardan, az çəki ilə də qollarından və zərbələrindən hesablanır. Bu, əmsalı hələ çıxmamış oyunlar üçündür. 38 liqa, 674 komanda. Ayarlar 2020–2023 oyunlarında seçilib, aşağıdakı oyunlar ondan sonrakılardır.

5 böyük liqa (İngiltərə, İspaniya, İtaliya, Almaniya, Fransa), iyul 2023 – dekabr 2026, eyni 5.999 oyun:

| | Köhnə hesab, əmsalsız | Yeni hesab, əmsaldan 8 gün əvvəl | Yeni hesab, əmsal çıxandan sonra |
|---|---|---|---|
| Nəticəni düz tapma | 53,0% | 53,6% | 54,6% |
| Log-itki | 0,9823 | 0,9707 | 0,9623 |
| 65%+ qalib proqnozu: say, gələn | 661, 77,8% | 1.080, 76,3% | 1.217, 75,8% |
| 80%+ uduzmur: say, gələn | 1.664, 89,4% | 2.297, 88,0% | 2.430, 87,9% |
| 60%+ üst/alt: say, gələn | 2.062, 65,1% | 2.143, 65,6% | 2.292, 66,9% |

| Düz tapma | Köhnə, əmsalsız | Yeni, 8 gün əvvəl | Yeni, əmsalla |
|---|---|---|---|
| İngiltərə | 52,0% | 52,7% | 54,1% |
| İspaniya | 53,9% | 54,4% | 55,6% |
| İtaliya | 53,9% | 54,6% | 54,9% |
| Almaniya | 52,9% | 53,4% | 55,3% |
| Fransa | 52,4% | 52,4% | 53,0% |
| 16 əsas Avropa liqası, 18.615 oyun | 50,5% | 51,2% | 52,0% |
| 38 liqa, 42.109 oyun | 49,3% | 50,0% | 50,6% |

Saytın bundan əvvəlki birləşmiş hesabı ilə (əmsalsız, sentyabr–dekabr 2026, 4.129 oyun): düz tapma 51,6 → 52,2% (8 gün əvvəl), 65%+ proqnozlar 345 (77,4%) → 542 (76,2%). 5 böyük liqanın 608 oyununda 52,1 → 54,0%. 608 oyun azdır, bu fərqin bir hissəsi təsadüf ola bilər.

14 yeni aşağı liqa klubunun əmsal tarixçəsi yoxdur, onlarda əvvəlki hesab işləyir. `bazar.json` 35 gündən köhnə olsa, səhifə özü əvvəlki hesaba qayıdır.

## 2. Hesab cədvəli

Köhnə cədvəl "ev sahibi iki və daha çox fərqlə udur" halını çox, heç-heçəni az göstərirdi. Yeni cədvəldə qol sayının ortası dəqiq saxlanılır, ayrı-ayrı hesablar isə real oyunlara uyğunlaşdırılıb (22 liqada qurulub, sonrakı oyunlarda və başqa 16 liqada yoxlanıb).

| | Köhnə deyirdi | Yeni deyir | Real |
|---|---|---|---|
| Hər iki komanda vurur | 52,4% | 53,7% | 54,1% |
| Ev sahibi 2+ fərqlə udur | 23,9% | 22,5% | 21,7% |
| Heç-heçə | 25,0% | 25,8% | 26,0% |
| 2,5 üst | | 51,8% | 52,2% |
| 3,5 üst | | 29,9% | 29,8% |

Milli komandalarda köhnə cədvəl daha yaxşı çıxdı, orada saxlanıldı.

## 3. Oyunun öz əmsalı olanda

Oyun günü yalnız əmsal ən dəqiqidir, bizim hesabı qatmaq zərər verir (25.790 oyun). Əvvəlki günlərdə əmsal hələ dəyişir, ona görə bizim hesab hər gün üçün 7%, ən çoxu 30% pay alır. Üst/alt əmsalı olmayanda qol sayı heç-heçə əmsalından oxunur, bu, öz hesabımızdan daha dəqiqdir. Robot əmsalları indi 7 yox, 20 gün qabağa oxuyur, təqvim faylından isə üst/alt əmsalı da götürülür.

## 4. Canlı oyunda qırmızı vərəqə səhvi

Oyun hadisələrində `red` hərfləri axtarılırdı, "penalty---scored" sözündə də bu hərflər var. Ona görə vurulan penalti də qırmızı vərəqə sayılırdı və vərəqənin gücü çox zəif çıxırdı. Düzəlişdən sonra: 10 nəfər qalan komanda 45% az (əvvəl 19%), rəqibi 58% çox (əvvəl 26%) qol vurur.

| | Köhnə | Yeni |
|---|---|---|
| 1.902 oyun, yekun nəticəni düz tapma | 65,4% | 65,6% |
| Qırmızı vərəqədən sonra (258 oyun) | 77,5% | 80,1% |
| Kalshi birjasında satılan 1.650 oyun, log-itki (birjanın öz qiyməti: 0,7467) | 0,7450 | 0,7424 |
| Orada qırmızı vərəqədən sonra düz tapma (birjanın öz qiyməti: 74,1%) | 72,4% | 74,4% |

Yəni canlı faiz böyük birjanın canlı qiyməti qədər dəqiqdir, canlı əmsal yığmağa ehtiyac qalmadı.

## 5. Bu dəfə yoxlanıb, xeyri olmayanlar

| Fikir | Nəticə |
|---|---|
| Daha "ağıllı" bukmekerlər: Pinnacle, Betfair birjası | orta əmsaldan fərqi ölçü xətası qədərdir (−1,8 və −1,6 × 10⁻⁴) |
| ESPN-dəki DraftKings əvəzinə başqası | 3.200 oyunda ortadan fərqi yoxdur (+1,3 × 10⁻⁴) |
| Handikap (Asian) əmsalını qatmaq | zərərlidir (+1,2…+5,4 × 10⁻⁴) |
| Bağlanış əmsalına öz hesabımızı qatmaq | zərərlidir: 5% pay +0,9, 30% pay +9,2 × 10⁻⁴ |
| Canlıda künc, vərəqə, fol, əvəzetmə | faizi dəqiqləşdirmir |

Mənbələr: football-data.co.uk, ESPN, [Kalshi alış-satışları](https://huggingface.co/datasets/TrevorJS/kalshi-trades) (CC BY 4.0, yalnız yoxlama üçün).

# Faizi nə azaldır? (24–25.12.2026)

Hər yoxlama yalnız oyundan əvvəl məlum olan rəqəmlərlə aparılıb. Log-itki nə qədər kiçikdirsə, faizlər o qədər dəqiqdir. "65%+" sütununda: deyilən → gələn.

## Tapılan və düzəldilən zərərlər

| Zərər | Nə idi | Düzəlişdən sonra |
|---|---|---|
| Liqaların qarışması | Nəticə lentində liqa yalnız adla tanınırdı: "Premier Lig" adı 29 ölkədə var, hamısı bir liqa sayılırdı | İndi liqa nömrəsi ilə ayrılır. 28 həftə, 59.423 oyun: log-itki 1,0010 → 0,9969, düz tapma 51,25 → 51,61%, 2,5 üst −0,0124 |
| Kiçik liqalarda əmsalın olmaması | Faiz yalnız keçmiş nəticələrdən idi | SportScore-dan 3–8 bukmekerin orta əmsalı qoşuldu (aşağıdakı cədvəl) |
| Köhnə oyunun gəlməsi | Oyun komanda adı ilə soruşulanda 19 oyundan 17-də köhnə görüş gəlirdi | Oyun öz nömrəsi ilə soruşulur |
| İki adlı klublar | 8 klub mövsüm içində ad dəyişib, tarixçəsi sıfırdan başlayırdı (Ham-Kam, Dinamo Bucuresti və s.) | Adlar birləşdirildi (`model.py`, `SAME`) |
| Qol sayının artması | Payızda bütün liqalarda oyun başına 2,99 qol, model 2,85 deyirdi | Ümumi qol səviyyəsi son 60 günə görə düzəlir: 2,5 üst −0,0004, payızda −0,0018 |

## Kiçik liqalarda əmsalın xeyri

| | Oyun | Əmsalsız | Əmsalla |
|---|---|---|---|
| TipsAudit, iyun–oktyabr 2026, düz tapma | 6.958 | 48,9% | 51,3% |
| OddsIntel, 10–22 oktyabr 2026, düz tapma | 3.728 | 51,0% | 54,1% |
| OddsIntel, 65%+ qalib proqnozu | | 459 oyun, 73,0 → 72,8 | 676 oyun, 74,5 → 75,6 |
| OddsIntel, 80%+ uduzmur | | 1.038 oyun, 85,8 → 85,2 | 1.292 oyun, 86,7 → 88,9 |
| OddsIntel, 2,5 üst, log-itki | 3.449 | 0,6723 | 0,6665 |

Əmsala bizim modeli qatmaq əlavə xeyir vermir, zərər də vermir (çəki 0,9: 0,9649, 1,0: 0,9642). Bizim faiz bukmekerdən 10+ bənd yüksək olanda belə "uduzmur" 80 əvəzinə 66% gəlib, ona görə tək öz modelimizə güvənmək olmaz.

Mənbələr: TipsAudit (tipsaudit.com, CC BY 4.0), OddsIntel nümunəsi (CC BY-NC, yalnız yoxlama üçün), football-data.co.uk, SportScore (saytda link göstərilir).

## Yoxlanıb, xeyri olmayanlar

| Fikir | Nəticə |
|---|---|
| Birinci hissənin hesabını qatmaq | xeyir yoxdur, bəzən zərərlidir |
| Qırmızı vərəqəli oyunların çəkisini azaltmaq | bir az zərərlidir (+0,0003) |
| Yoldaşlıq və kubok oyunlarını çıxarmaq | lazım deyil, "çöp" deyil |
| 2000–2020 illərin oyunlarını çıxarmaq | fərq yoxdur |
| Hər liqaya ayrıca qol səviyyəsi | zərərlidir |
| Marja çıxarmağın başqa 6 üsulu (Shin, goto_conversion və s.) | 56.775 oyunda fərq ±0,0001, saytdakı üsul ən yaxşılar sırasındadır |
| Əmsalın hərəkəti: açılışdan bağlanışa artıb, ya düşüb | 56.719 oyunda bağlanış əmsalından artıq heç nə demir |
| Bukmekerlərin bir-birindən fərqlənməsi | faizin düzlüyünə təsiri yoxdur |
| Hazır GitHub modelləri (penaltyblog: Poisson, Dixon–Coles, bivariate Poisson, negative binomial, Weibull copula) | 3.195–3.744 oyunda bizdən pisdir: +0,0107…0,0119; bizimlə birləşdirəndə də xeyir yoxdur |

## Liqalar faizi korlayırmı?

Yox. 22 liqada (56.775 oyun, 2019–2026, bağlanış əmsalı) deyilənlə gələn arasındakı fərqlər təsadüf qədərdir. Aylar, həftənin günləri, bayram günləri (26–28 dekabr, 1–2 yanvar) də eynidir. Liqalar başqa cür fərqlənir: güclü oyunun nə qədər tez-tez çıxması ilə.

| Liqa | Düz tapma | 65%+ oyunların payı | Belə deyiləndə gələn |
|---|---|---|---|
| Hollandiya | 55,8% | 31% | 75% |
| Portuqaliya | 55,7% | 29% | 79% |
| Yunanıstan | 53,7% | 29% | 79% |
| Şotlandiya Premyer | 55,1% | 27% | 80% |
| İngiltərə Premyer | 54,5% | 23% | 73% |
| Almaniya | 53,4% | 23% | 74% |
| İtaliya A | 54,9% | 22% | 74% |
| İspaniya | 54,1% | 19% | 77% |
| Fransa | 52,5% | 19% | 74% |
| Belçika | 53,0% | 17% | 75% |
| Türkiyə | 53,4% | 15% | 77% |
| İngiltərə Çempionşip, Liqa 1, Liqa 2 | 46–50% | 3–7% | 69–73% |
| İspaniya 2, İtaliya B, Fransa 2, Almaniya 2 | 46–47% | 3–5% | 71–82% |

## Tavan

Bütün oyunlarda bağlanış əmsalı ilə 51–54% düz tapılır, 65%+ deyiləndə 75%, 80%+ "uduzmur" deyiləndə 88% gəlir. Bundan yuxarısı təsadüfdür: 24 dekabrda gəlməyən kiçik liqa proqnozlarının dördündə də bukmekerlər eyni tərəfi favorit sayırdı. Açılış əmsalı ilə bağlanış əmsalı arasında fərq 0,0034–0,0043-dür, yəni faizə oyuna az qalmış baxmaq daha düzgündür.

## Baş səhifədəki "Uduzmur, 80%+" siyahısı

Ev sahibinin və ya qonağın uduzmama ehtimalı 80% və yuxarı olan oyunlar, bu gün və sonrakı 2 gün.

| Yoxlama | Say | Deyilən → gələn |
|---|---|---|
| 22 liqa, avqust 2019 – dekabr 2026, bağlanış əmsalı (football-data.co.uk) | 17.163 oyun | 86,3 → 86,6 |
| Eyni liqalar, avqust 2025-dən | 3.344 oyun | 86,1 → 87,1 |
| Kiçik liqalar, iyun–oktyabr 2026 | 1.331 oyun | 86,7 → 88,2 |
| 80–85% deyiləndə | 8.093 oyun | 82,4 → 82,1 |
| 85–90% deyiləndə | 5.124 oyun | 87,3 → 87,8 |
| 90%+ deyiləndə | 3.946 oyun | 93,1 → 94,2 |
| Bir günün siyahısından təsadüfi 4 oyun bir kuponda | 1.125 gün | dördü də gəlib: 58,1% |
| Bir günün ən yüksək faizli 4 oyunu bir kuponda | 1.125 gün | 67,9 → 71,9 |

**Qazanc yoxdur.** 25.12.2026 siyahısındakı 53 oyundan 40-ına Misli 1X və ya X2 üçün 1,03–1,14 verib, 12-sinə 1,00 (yəni oynanmır), biri Misli-də olmayıb. Ehtimal × əmsal orta hesabla 0,911-dir: 100 manatdan təxminən 91 manat qayıdır, heç bir oyunda 1-dən yuxarı deyil. Səhifə bu rəqəmi hər dəfə təzə əmsallarla özü hesablayıb yazır.

**Yalnız 90 dəqiqə sayılır.** Əlavə vaxta və ya penaltilərə gedən oyunun hesabı goldakikalardan götürülür. "Əlavə vaxt oldusa, 90 dəqiqə heç-heçədir" demək olmaz: goldakikaları tam olan 202 belə oyundan 12-si (cavab oyunları) 90 dəqiqədən sonra bərabər deyildi. Goldakikası olmayan kubok oyunu hesaba qatılmır.

Şotlandiyanın Liqa 1 və Liqa 2 oyunları siyahıya düşmür: canlı mənbədə və Misli-də yoxdur, nəticəsini yoxlamaq olmur.

Oyundan əvvəl siyahıda olan oyunlar `log.json`-da `u` ilə işarələnir (tərəf, ehtimal), nəticəsi səhifədə "Gəldi / Gəlmədi" kimi görünür.

## Sınaqda olan

Oyun gedəndə dəyişən bukmeker əmsalı 25.12-dən yığılır (`yigim/`, `o` və `u`). Kalshi birjası ilə yoxlama canlı əmsalın faizi dəqiqləşdirmədiyini göstərdi (yuxarıda, 4-cü bölmə), ona görə bu yığım yalnız kiçik liqalar üçün maraqlıdır.

# Bukmekerlərin bilmədiyi əlaqə varmı? (26.12.2026)

`analysis/elaqe_axtar.py`: 22 liqa, 56.746 oyun, 31.510 qayda (iki şərtin cütü, hər liqada ayrıca). Qaydalar 2023/24-ə qədərki mövsümlərdə tapılıb, sonrakılarda yoxlanıb.

| | Həqiqi nəticələr | Təsadüfi nəticələr (3 sınaq) |
|---|---|---|
| Əvvəl yaxşı görünən qayda | 210 | 155–281 |
| Sonra da qalan | 6 | 3–4 |
| Tapılan qaydaların sonra 100 manatdan qaytardığı | 94,7 | 92–95 |

Yəni qalanların çoxu təsadüf ola bilər. Beşi `scripts/elaqe.mjs`-də dondurulub və yeni oyunlarda sayılır, faizə qatılmır:

| Qayda | Seçim | Oyun | Deyilən → gələn |
|---|---|---|---|
| İtaliya B, qonağın şansı 25–40% | heç-heçə | 1.406 | 30,4 → 35,6 |
| İtaliya B, həftə içi | heç-heçə | 412 | 28,6 → 37,4 |
| İtaliya B, ev sahibi liqaya yeni gəlib, cədvəlin ortasındadır | heç-heçə | 293 | 28,6 → 38,6 |
| Qonaq son 6 oyunda zərbədə üstün, qolda yox, əmsalı düşür | qonaq | 1.046 | 36,3 → 42,2 |
| İngiltərə 2-ci liqası, ev sahibi son oyununu udub, qonaq 25–33% | qonaq | 368 | 28,8 → 37,2 |

Eyni oyunlarda ev sahibinin 65%+ "uduzmur" proqnozu: 4-cü qaydada 73,5 → 69,8, 5-cidə 71,2 → 62,8, 2-cidə 75,4 → 78,8. Bu rəqəmlər qaydaların tapıldığı oyunlardandır, ona görə olduğundan yaxşı görünə bilər.

## Həmin qaydalar görmədikləri oyunlarda (2005/06–2018/19)

`analysis/elaqe_kohne.py`, 61.592 oyun. Əmsal: bukmekerlərin ortası, 4-cü qaydada Pinnacle-ın açılış və bağlanış əmsalı.

| Qayda | Oyun | Deyilən → gələn | 100 manatdan | Qərar |
|---|---|---|---|---|
| İtaliya B, qonaq 25–40%, heç-heçə | 2.838 | 31,4 → 33,9 | 98,7 | qalır, amma xeyir yoxdur |
| İtaliya B, həftə içi, heç-heçə | 890 | 29,8 → 31,6 | 95,8 | çıxarıldı |
| İtaliya B, liqaya yeni gələn ev sahibi, heç-heçə | 481 | 30,1 → 29,2 | 88 | çıxarıldı |
| Zərbədə üstün, qolda yox, əmsalı düşən qonaq | 669 | 34,8 → 36,6 | 107,6 ± 13 | qalır |
| İngiltərə 2-ci liqası, qonaq 25–33% | 762 | 28,9 → 28,0 | 89,6 | çıxarıldı |

## Genişləndirilmiş axtarış

95 yeni əlamət: eyni gün və əvvəlki gün başqa oyunların nəticələri, liqanın son turu, növbəti və əvvəlki rəqib, ortaq rəqiblər, künc, vərəqə, hissə nəticələri, bukmekerlərin bir-birindən, handikapın və qol əmsalının 1X2-dən fərqi, yuvarlaq əmsal. 40.010 qayda: həqiqi nəticələrdə 9-u qalıb, təsadüfi nəticələrdə (4 sınaq) 2, 7, 8 və 1. Tapılan 215 qayda sonrakı mövsümlərdə 100 manatdan 93,4 qaytarıb.

Bütün 188 əlamət və əmsallar maşın öyrənməsinə verildi (2019–2023-də öyrənib, sonrakılarda yoxlanıb). Log-itki, əmsal → hamısı birlikdə: ev 0,62006 → 0,61997, heç-heçə 0,56625 → 0,56620, qonaq 0,55637 → 0,55622, 2,5 üst 0,67363 → 0,67388. Yəni əmsala demək olar heç nə əlavə etmir.

## Google TimesFM (31.12.2026): qoşulmadı

TimesFM 2.5 (200M, zaman sırası modeli, əlavə öyrədilmədən) hər komandanın son 128 oyununa qədər üç sırasını davam etdirdi: atılan və buraxılan qolun gözləniləndən fərqi, bukmeker əmsalından çıxan güc. 46 723 oyun, 22 liqa; 2024-cü ilin iyuluna qədər öyrədilib, sonrakı 17 322 oyunda yoxlanıb. Rəqəm log-loss-un yaxşılaşmasıdır, ×0,00001, 95% aralığı ilə.

| 1X2 | TimesFM | Həmin sıraların sadə ortalaması | TimesFM ortalamanın üstünə |
|---|---|---|---|
| əmsal yoxdur, yalnız öz reytinqimiz | +451 ±137 | +484 ±157 | −11 ±39 |
| erkən əmsal | +25 ±41 | −36 ±65 | −17 ±28 |
| son əmsal | +29 ±42 | −30 ±64 | −16 ±29 |

Favoritin düz gəlməsi son əmsalla 51,18% → 51,22%; qələbə 65%+ 74,2% → 74,2%. 2,5 qolda da fayda yoxdur. Əmsalsız halda qazanc bukmeker gücü sırasından gəlir, onu sadə ortalama da verir və saytda bunun üçün `bazar.json` var. Model 925 MB-dır. Kod: `timesfm_yoxla.py`.

### TimesFM 3.0

Çəkilərinin lisenziyası yalnız sınağa icazə verir, işlək sayta yox (rəsmi yol BigQuery-dir). 12 000 oyunda öyrədilib, 2024-cü ilin iyulundan sonrakı oyunlarda yoxlanıb. 1X2, eyni vahid:

| Üsul | Yoxlanan oyun | Erkən əmsalın üstünə | Son əmsalın üstünə |
|---|---|---|---|
| hər sıra ayrıca | 17 322 | −6 ±59 | −12 ±61 |
| sıralar birlikdə, qol gözləntimiz və meydan məlum | 17 322 | +23 ±53 | +16 ±53 |
| üstəlik növbəti oyunun əmsalı məlum | 16 928 | +56 ±53 | +27 ±47 |

Əmsal olmayanda sadə ortalamaların üstünə: −81 ±56 və +3 ±60. Qol təxmini öz gözləntimizdən zəifdir (nəticə ilə əlaqə, ev: 0,284–0,296, bizdə 0,317). Qoşulmadı.

### TimesFM siqnalları ilə qayda axtarışı

"A və B olanda nəticə əmsalın dediyindən çox gəlir", A TimesFM siqnalıdır. Köhnə oyunlarda tapılıb (z ≥ 2,8), sonrakılarda yoxlanıb (z ≥ 1,64). Nəzarət: nəticələr əmsalların ehtimalı ilə təsadüfi çəkilib, 6 dəfə.

| Siqnal | Qayda | Qalan | Təsadüfi nəticələrdə qalan |
|---|---|---|---|
| 2.5 | 20 635 | 3 | 1–5 |
| 3.0, hər sıra ayrıca | 19 010 | 2 | 0–6 |
| 3.0, sıralar birlikdə | 16 645 | 5 | 0–6 |
| 3.0, əmsal məlum | 10 865 | 1 | 0–3 |

Heç bir qayda qoşulmadı. Kod: `timesfm3_yoxla.py` (proqnoz), `timesfm_qayda.py` (qaydalar).
