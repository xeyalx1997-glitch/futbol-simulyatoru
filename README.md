# Min oyun simulyatoru

Futbol oyununu 1000 dəfə oynadıb nəticə ehtimallarını göstərən sayt. Oyun zamanı hesab, vərəqə, əvəzetmə və zərbələr avtomatik gəlir, faizlər dəyişir.

- `index.html`, `live.js`: sayt və canlı məlumat modulu
- `meta.json`, `teams.json`, `fixtures.json`, `h2h.json`: hər səhər `.github/workflows/yenile.yml` ilə yenilənən məlumat
- `pipeline/`: məlumatı yığan və modeli hesablayan kod

Canlı temp və təzyiq zərbələrin dəqiqəsindən hesablanır. Çəkilər 4.057 oyunda ölçülüb, ən yeni 1.215 oyunda yoxlanıb.

Mənbələr: football-data.co.uk, Club Football Match Data, openfootball, fixturedownload.com, International football results, ESPN (canlı). ESPN xidməti rəsmi sənədləşdirilməyib və dəyişə bilər.

Ehtimallar təxmindir, zəmanət deyil. Bukmeker əmsalları sınaqda bu modeldən bir az dəqiq olub.
