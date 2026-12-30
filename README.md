# Min oyun

Futbol oyunlarının ehtimalını göstərən sayt: https://xeyalx1997-glitch.github.io/futbol-simulyatoru/

Üç səhifə var. Proqnozlar: yuxarıda ehtimal seçilir (50, 65, 80, 90%+), aşağıda həmin faizə çatan oyunlar çıxır. Canlı: növbəti qolu kimin vuracağı, hesab və zərbələr özü yenilənir. Nəticələr: deyilənlərin neçəsi gəlib. Hər oyunun öz səhifəsi var.

- `index.html`: səhifənin quruluşu və görünüşü, `font/`: şriftlər
- `model.js`: bütün faizlərin hesabı, ekrana heç nə yazmır
- `live.js`: canlı hesabların oxunması (ESPN, SportScore)
- `app.js`: səhifələr və qrafiklər, `sual.js`: yazılan sualın cavabı
- `hucum.js`: hücumların hansı tərəfdən gəldiyi
- `meta.json`, `teams.json`, `fixtures.json`, `h2h.json`: hər səhər `.github/workflows/yenile.yml` ilə yenilənən məlumat
- `pipeline/`: məlumatı yığan və modeli hesablayan kod

Canlı model hər dəqiqənin qol ehtimalını vaxta, hesaba, qırmızı vərəqəyə, zərbələrin sayına və yerinə görə hesablayır. 8.926 oyunda qurulub, 1.902 yeni oyunda yoxlanıb, sonra hamısı ilə tamamlanıb. Səhifədəki canlı rəqəmlər `analysis/canli_reqem.mjs`, "100 proqnozdan neçəsi gəlib" rəqəmləri `analysis/secim.py` ilə çıxarılıb. Yoxlama kodu `analysis/` qovluğundadır (bir dəfəlik tədqiqat skriptləri, sayt onlardan asılı deyil).

- `book.json`, `log.json`: hər yarım saat `proqnoz.yml` ilə yenilənən əmsallar və oyundan əvvəl yazılan proqnozlar (`scripts/log.mjs`)
- `bazar.json`: komandaların gücü, bukmekerlərin keçmiş əmsallarından hər səhər hesablanır (`pipeline/bazar.py`). Əmsalı hələ çıxmamış oyunların faizi bundan gəlir, yoxlama: `analysis/bazar_yoxla.py`, `analysis/arasdirma.md`
- `kubok.json`: bu mövsümün kubok və milli komanda oyunları, əmsalları ilə (`pipeline/kubok.py`, hər səhər). Kubok faizi də `bazar.json`-dan gəlir, qarşıdakı 40 günün kubok təqvimi `fixtures.json`-a yazılır. Yoxlama: `analysis/kubok_yoxla.py`. Turnirlərin və komandaların ESPN nömrələri `espn.json`-dadır
- `yeni.json`: dünya üzrə nəticələrdən hesablanan model (`pipeline/yeni.py`). Əmsal tarixçəsi olmayan klublarda birinci modellə birləşdirilir (`analysis/muqayise.md`)
- `misli.json`, `misli-teams.json`: Misli.az əmsalları, yalnız göstərilir (`scripts/misli.mjs`)
- `xi.json`, `xi-history.json`: komandaların son 10 liqa oyunundakı start heyətləri (`scripts/xi.mjs`)

Mənbələr: football-data.co.uk, Club Football Match Data, openfootball, fixturedownload.com, International football results, ESPN (canlı). ESPN və Misli xidmətləri rəsmi sənədləşdirilməyib və dəyişə bilər.

Ehtimallar təxmindir, zəmanət deyil. Bukmeker əmsalları sınaqda bu modeldən bir az dəqiq olub.

## ESPN-də olmayan liqalar

`pipeline/yeni.py` hər səhər növbəti 40 saatın oyunları üçün əmsalsız faiz hazırlayır (`dunya-model.json`). `scripts/dunya.mjs` hər saat bu oyunları SportScore-da tapır (`dunya.json`), səhifə isə canlı hesabı brauzerdən birbaşa SportScore-un açıq vidcet ünvanından oxuyur.

## Hücum məlumatı

`hucum.js` ESPN-in zərbə mətnlərindən tərəfi, hücum növünü və oyunçunu oxuyur; komandaların qeydi hər səhər təzələnir (`hucum.json`). `scripts/yig.mjs` canlı oyunların hücum saylarını 3 dəqiqədən bir `yigim/` qovluğuna yazır. İkisi də faizə qatılmır.

## Sual xanası

`sual.js` yazılan sualı (məsələn, "Qalatasaray Fənərbaxça 3,5 üst") oxuyur, oyunu tapır və faizi deyir. Canlı oyunda hesab, vaxt və zərbələr nəzərə alınır. Yoxlama: `analysis/bazar_yoxla.py`.

`scripts/emsal.mjs` pulsuz sınaqdır: hər saat Misli əmsalını SportScore-dakı bukmekerlərin orta ehtimalı ilə tutuşdurur, 100-dən 102+ qayıtmalı olan seçimi (oyun üzrə bir dəfə) `emsal.json`-a yazır və nəticəni yoxlayır. Proqnoz faizlərinə qatılmır.

Faizin dəyişməsi: `log.json`-da `f` əmsalla yazılan ilk faizdir (ev, heç-heçə, qonaq, 2,5 üst). İndiki faiz ondan 5% və daha çox fərqlənəndə səhifə ▲ və ya ▼ göstərir, faizə heç nə əlavə olunmur. 56.748 keçmiş oyunda oyuna yaxın əmsalın log-itkisi əvvəlkindən 0,0036 az olub, 8 mövsümün hamısında. Kiçik liqaların proqnozu əmsallar oxunandan sonra yazılır.

`scripts/budce.mjs` virtual büdcədir, real pul yoxdur. 31.12.2026-dan yalnız tək oyun: qələbə şansı 65%+ və Misli əmsalı × şans ən azı 1 (`emsal.json`, `f`). Hərəsinə virtual 100 AZN, 90 dəqiqənin hesabı ilə yoxlanır. 26–30 dekabrın kuponları (ümumi əmsal ən azı 2) `budce.json`-da qalıb. Faizlərə qatılmır.

`scripts/elaqe.mjs` əlaqə sınağıdır: keçmişdə bukmekerlərin dediyindən çox gələn 2 qayda (`analysis/elaqe_axtar.py`, köhnə mövsümlərdə yoxlama: `analysis/elaqe_kohne.py`). Uyğun oyun `elaqe.json`-a yazılır, səhifədə keçmiş sayı ilə göstərilir, nəticəsi sayılır. Klubların vəziyyəti hər səhər `elaqe-team.json`-a yazılır (`pipeline/elaqe.py`). Faizlərə qatılmır.
