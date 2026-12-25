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
| Hazır GitHub modelləri (penaltyblog: Poisson, Dixon–Coles, bivariate Poisson, negative binomial, Weibull copula) | 3.195–3.744 oyunda bizdən pisdir: +0,0107…0,0119; bizimlə birləşdirəndə də xeyir yoxdur |

## Tavan

Bütün oyunlarda bağlanış əmsalı ilə 51–54% düz tapılır, 65%+ deyiləndə 75%, 80%+ "uduzmur" deyiləndə 88% gəlir. Bundan yuxarısı təsadüfdür: 24 dekabrda gəlməyən kiçik liqa proqnozlarının dördündə də bukmekerlər eyni tərəfi favorit sayırdı. Açılış əmsalı ilə bağlanış əmsalı arasında fərq 0,0034–0,0043-dür, yəni faizə oyuna az qalmış baxmaq daha düzgündür.

## Sınaqda olan

Oyun gedəndə dəyişən bukmeker əmsalı 25.12-dən yığılır (`yigim/`, `o` və `u`). Bir neçə yüz oyundan sonra canlı faizi dəqiqləşdirib-dəqiqləşdirmədiyi yoxlanacaq.
