# Modellərin müqayisəsi (24.12.2026)

Eyni 4.129 oyun, 37 liqa, 3 sentyabr – 23 dekabr 2026. Hər proqnoz yalnız oyundan əvvəlki nəticələrlə hesablanıb. Log-itki nə qədər kiçikdirsə, faizlər o qədər dəqiqdir.

| Model | Düz tapıb | Log-itki |
|---|---|---|
| Birləşmiş + əmsal | 53,3% | 0,9871 |
| Bukmeker | 52,9% | 0,9841 |
| Əvvəlki sayt (ev/səfər) + əmsal | 52,8% | 0,9894 |
| Sayt, bütün oyunlar, əmsalsız | 51,9% | 1,0024 |
| Birləşmiş, əmsalsız | 51,4% | 1,0007 |
| Yeni model, əmsalsız | 50,8% | 1,0058 |
| Sayt, ev/səfər, əmsalsız | 50,1% | 1,0134 |

Birləşmişin bu cədvəldən seçildiyi üçün rəqəmi bir az nikbin ola bilər. Qol sayı əmsalı və heyət düzəlişi bu yoxlamaya daxil deyil. Kod: `muqayise/` (bir dəfəlik tədqiqat skriptləri).

## Əmsalın çəkisi (24.12.2026)

Eyni 4.129 oyun. Marja bərabər bölünmür, üstlü üsulla çıxılır, əmsalın çəkisi 75% əvəzinə 90%-dir.

| | Log-itki | Güclü proqnoz |
|---|---|---|
| Əvvəl: 75%, bərabər bölgü, 65%+ | 0,9862 | 411 oyun, 79,8% düz |
| İndi: 90%, üstlü üsul, 67%+ | 0,9826 | 481 oyun, 79,8% düz |

Dəyişiklik −0,0036 (±0,0014). Böyük nümunədə (93.552 oyun, 2019–2026) üç dövrün hər birində də azalıb. Canlı qol proqnozunda fərq yoxdur. Əsas qolçu, qapıçı, yeni məşqçi, istirahət: əhəmiyyətli xeyir vermədi (`heyet.py`, `mesqci.py`).
