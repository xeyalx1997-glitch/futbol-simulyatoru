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

Oyun gedəndə dəyişən bukmeker əmsalı 25.12-dən yığılır (`yigim/`, `o` və `u`). Bir neçə yüz oyundan sonra canlı faizi dəqiqləşdirib-dəqiqləşdirmədiyi yoxlanacaq.
