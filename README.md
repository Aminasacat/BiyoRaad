# BiyoRaad — Smart Water Management System
Gobolka Maroodi Jeex iyo degmooyinkiisa (Somaliland) · Python, Django, Django REST Framework, SQLite, Bootstrap 5, Leaflet, Chart.js
**Version dhammaystiran — 7 December 2026**

Mashruucan waa **hal project** oo shaqeeya. Laga bilaabo galkan (`manage.py`) waxaad ka furi kartaa system-ka oo dhan.

## Sida loo shido (Windows / Mac / Linux)
Python 3.12 ama ka sii weyn ayaa loo baahan yahay.

```
python -m venv venv
venv\Scripts\activate            (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_locations  (gobolka Maroodi Jeex + 19 degmo + 9 xaafadood Hargeisa)
python manage.py seed_demo       (ikhtiyaari: xog tijaabo ah)
python manage.py runserver
```
Kadib fur http://127.0.0.1:8000 (internet ayaa loo baahan yahay: Bootstrap, Leaflet iyo khariidadda CDN ayey ka yimaadaan).

**Accounts-ka tijaabada** (kaliya haddii aad shaqaysiisay `seed_demo`, password: `Demo12345!`):

| Username | Door | Waxa uu arkaa |
|---|---|---|
| `admin` | Maamule | Dhammaan, `admin.html`, goobaha, `/admin/` |
| `officer` | Sarkaalka biyaha | Maamul ilaha, warbixinnada, akhriska mitirrada |
| `member` | Xubin bulsho | Warbixinnadiisa, mitirradiisa iyo biilashiisa |

Hadaadan isticmaalin `seed_demo`, database-ku wuu madhan yahay: isdiiwaangeli (Register) ama samee admin: `python manage.py createsuperuser`.

## Tests
```
python manage.py test
```
63 tests (27 backend + 36 database/billing) — dhammaan way gudbeen 7 December 2026.

## Waxa ku jira
| Meel | Qofka | Waxa ay tahay |
|---|---|---|
| `biyoraad/*.html`, `biyoraad/assets/` | Huda Saed Osman | Frontend: 17 page, EN/SO, khariidad, dashboards |
| `design/` | Amina Sa'ad Daaud | UI/UX prototype + design system (fur `design/index.html`) |
| `docs/project-management/` | Asma Mohmed Artan | Plan, requirements, progress, team roles, integration status |
| `biyoraad/accounts`, `locations`, `water_sources`, `reports`, `dashboard`, `config/` | Safa Abdi Lahi Sheikh Hassan | Backend: login, doorar, goobo, ilo biyo, warbixinno, dashboard API |
| `biyoraad/billing/`, `docs/database/` | Xamda Abdi Ali | Database: mitirro, akhris, biilal, lacag-bixin + tests + ERD |

## Scope-ka mashruuca
Mashruucu wuxuu ku koobnaan doonaa **gobolka Maroodi Jeex oo dhan**. Gobolka: Maroodi Jeex (19 degmo/deegaan): Hargeisa, Gabiley, Baligubadle, Salaxley, Farawayne, Sabawanaag, Cadaadley, Daarasalaam, Allaybaday, Bali-Mataan, Laas Geel, Wajaale, Agabar, Geed-Balaadh, Arabsiyo, Dacar-buduq, Gumburaha, Saylab-barri, Bali-cabane. Degmada Hargeisa waxay leedahay 9 xaafadood (towns): 26 June, 31 May, Ahmed Dhagax, Ibraahin Koodbuur, Mohamed Mooge, Mohamoud Haybe, Gacan Libaax, Macalin Haaruun, Gacmo Dheere. Degmooyinka kale mid walba wuxuu leeyahay hal town oo isla magaciisa ah. Goobo kale (Berbera, Burao, Borama, iwm.) kuma jiraan. Si loo geliyo gobolka iyo degmooyinka: `python manage.py seed_locations`.

## Pages (17)
Dadweyne: index, about, contact, map, sources, source-details, login, register.
Xubin: dashboard, report, my-reports, billing, profile.
Sarkaal: manage-sources, manage-reports. Maamule: admin, manage-locations.

## API
| Endpoint | Waxa uu qabto |
|---|---|
| `/api/regions/`, `/districts/`, `/towns/`, `/locations/` | Goobaha (qoraal: maamule) |
| `/api/water-sources/` | Ilaha biyaha (qoraal: sarkaal/maamule, tirtir: maamule) |
| `/api/reports/` | Warbixinno: xubin wuxuu arkaa kuwiisa; sarkaal wuxuu beddelaa status-ka |
| `/api/meters/` | Mitirro (sarkaal/maamule ayaa abuura; xubin wuxuu arkaa kuwiisa) |
| `/api/usages/` | Akhriska mitirka — sarkaal ayaa keydiya, **biil si toos ah ayaa loo sameeyaa** |
| `/api/bills/` | Biilasha (akhris keliya) |
| `/api/payments/` | Lacag-bixin: xubin wuxuu bixiyaa biilkiisa; lacag ka badan haraaga lama aqbalo |
| `/api/dashboard/` | Tirooyin (waxaa ku jira `billing`) |

## Settings muhiim ah
| Variable | Default | Macnaha |
|---|---|---|
| `BIYORAAD_PRICE_PER_UNIT` | 1.50 | Qiimaha hal m³ (**tijaabo — kooxdu ha go'aamiso qiimaha dhabta ah**) |
| `BIYORAAD_BILL_DUE_DAYS` | 30 | Maalmaha biilku dhaco |
| `DJANGO_DEBUG`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS` | debug = true | Marka debug la damiyo (production) waa in la dejiyaa |

Biilasha dhacay u beddel `overdue`: `python manage.py mark_overdue_bills` (maalin walba ku orod haddii loo baahdo).

## Fiiro gaar ah
- Xogta dhabta ah ee goobaha, ilaha iyo warbixinnada waa in maamuluhu geliyo; `seed_demo` waa tijaabo oo kaliya.
- Khariidadda iyo magacyada goobaha waxaa sameeya OpenStreetMap; mashruucu ma xakameeyo.
- Xogta kale iyo xaaladda mashruuca: `docs/project-management/06_integration-status.md`.
