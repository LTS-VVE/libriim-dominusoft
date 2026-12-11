# LibriIm: Kerkesat e projektit

Dokumenti pershkruan librarine online LibriIm: kush e perdor, si porosit, ç'menaxhon administratori dhe si ndertohen te dhenat ne Django.

## 1. Pershkrim i shkurter

LibriIm eshte nje faqe per shitjen e librave ne Shqiperi. Klienti kerkon librin, e shton ne shporte, ploteson te dhenat e dorezimit dhe e paguan ne dorezim (cash). Nuk ka pagese online dhe nuk ka llogari perdoruesi per klientin. Porosite i ndjek administratori nga paneli i Django.

## 2. Audienca

| Grupi | Cfare don | Pengesa tipike |
|---|---|---|
| Lexues te rinj (18-30 vjec) | Libra te rinj, cmim te arsyeshem, porosi te shpejte nga telefoni | Nuk duan te hapin llogari |
| Prinder dhe mesues | Libra per femije dhe per shkolle | Duan te dine nese libri ka stok para se te porosisin |
| Dhurues | Nje liber per dhurate, sipas kategorise | Nuk e dine titullin, shfletojne sipas temes |
| Lexues me moshe | Klasike, histori, libra shqip | Faqe e qarte, germa te lexueshme, pa hapa te panevojshem |

Pjesa me e madhe do ta hape faqen nga telefoni, prandaj faqet duhet te punojne mire ne ekran te vogel.

## 3. Rrugetimi i perdoruesit

Rruga kryesore: kerkim > liste > detaje > shporte > porosi > konfirmim.

1. Klienti hyn ne Home ose ne Books dhe shkruan titullin ose autorin ne kerkim. Mund te filtroje sipas kategorise.
2. Hap faqen e librit dhe sheh kopertinen, cmimin, pershkrimin dhe sa kope ka ne stok.
3. Zgjedh sasine dhe shtyp "Shto ne shporte". Shporta mbahet ne sesion, pa hyrje.
4. Ne Cart ndryshon sasine ose heq libra. Sheh totalin.
5. Ne Checkout shkruan emrin, email, telefonin, qytetin dhe adresen. Pagesa eshte "Pagesa ne dorezim".
6. Sistemi kontrollon stokun, krijon porosine, ul stokun dhe tregon faqen e konfirmimit me kodin e porosise (p.sh. LI-2026-0001).
7. Klienti mund ta anuloje porosine me kodin dhe emailin, nese ajo nuk eshte derguar ende.
8. Mesazhi i konfirmimit shfaqet ne faqe. Email-i i konfirmimit eshte opsional dhe mund te shtohet ne faze te dyte.

## 4. Kerkesat funksionale

- Lista e librave me kerkim (titull, autor), filtrim sipas kategorise dhe cmimit, renditje (me te rejat, cmimi), ndarje ne faqe (12 libra per faqe).
- Faqja e librit me kopertine, autor, kategori, ISBN, cmim, pershkrim dhe gjendje stoku.
- Faqja Categories me te gjitha kategorite dhe numrin e librave.
- Shporta ne sesion: shto, ndrysho sasine, hiq, ruaj totalin.
- Checkout me validim te fushave.
- Faqe konfirmimi dhe faqe anulimi.
- Faqe About dhe Contact. Mesazhet nga Contact ruhen ne databaze.
- Faqe 404 me lidhje per te shkuar te librat.

## 5. Ç'menaxhon administratori

Administratori hyn ne /admin (Django Admin) dhe menaxhon:

- Librat: shton, ndryshon, fsheh (is_active), ngarkon kopertinen, ndryshon cmimin dhe stokun.
- Kategorite: shton dhe riemeron kategori.
- Porosite: i sheh te gjitha, ndryshon statusin (ne pritje, konfirmuar, derguar, dorezuar, anuluar), shton shenim te brendshem, anulon porosi.
- Klientet: sheh te dhenat e kontaktit dhe historikun e porosive.
- Mesazhet e kontaktit: i lexon dhe i shenon si te pergjigjura.
- Stokun: korrigjon sasine manualisht kur vjen mall i ri.

Admin nuk ndryshon te dhenat e nje porosie te dorezuar, pervec statusit te anulimit me arsye.

## 6. Te dhenat kryesore dhe marredheniet

Modele Django (emrat ne anglisht per kodin):

**Category**: name, slug, description

**Book**: title, slug, author, isbn (unik), description, price (decimal, leke), stock (numer i plote >= 0), cover (imazh), category (FK te Category), is_active, created_at

**Customer**: full_name, email, phone, city, address, created_at

**Order**: code (unik, p.sh. LI-2026-0001), customer (FK te Customer), status, payment_method (vetem "cod"), subtotal, delivery_fee, total, note, created_at, cancelled_at, cancel_reason

**OrderItem**: order (FK te Order), book (FK te Book), quantity, unit_price (kopje e cmimit ne momentin e porosise)

**ContactMessage**: name, email, subject, message, created_at, is_answered

Marredheniet:

- Nje Category ka shume Book. Nje Book i perket nje Category.
- Nje Customer ka shume Order. Nje Order i perket nje Customer.
- Nje Order ka shume OrderItem. Nje OrderItem lidh nje Order me nje Book.
- Book dhe Order jane ne marredhenie shume-me-shume permes OrderItem.
- Customer krijohet ose gjendet me email-in e njejte per porosi te reja.

## 7. Rregullat e biznesit

### Stoku

- Libri mund te shtohet ne shporte vetem nese stock > 0 dhe is_active eshte true.
- Sasia ne shporte nuk mund te kaloje stokun aktual dhe nuk mund te jete mbi 10 kope per liber.
- Stoku kontrollohet serish ne momentin e Checkout. Nese dikush tjeter ka blere kopjen e fundit, klienti sheh mesazh dhe shporta ndryshohet.
- Stoku ulet kur porosia krijohet (brenda nje transaksioni te vetem, per te shmangur porosi te dyfishta per te njejtin liber).
- Stoku nuk mund te behet negativ.
- Kur porosia anulohet, sasite kthehen ne stok.
- Kur stock = 0, faqja tregon "Nuk ka ne stok" dhe butoni eshte i çaktivizuar.

### Pagesa ne dorezim

- Eshte e vetmja menyre pagese. Klienti paguan cash kur merr librat.
- Totali = nentotali + transporti. Transporti: 300 leke, falas per porosi mbi 3000 leke (vlera mund te ndryshohen nga admini).
- Porosia nuk ka status "paguar" derisa admini ta shenoje si "dorezuar".
- Telefoni eshte i detyrueshem, sepse korrieri e therret klientin para dorezimit.
- Porosi pa adrese te plote ose me telefon te pavlefshem nuk pranohet.

### Anulimi

- Klienti mund ta anuloje porosine vetem kur statusi eshte "ne pritje" ose "konfirmuar", duke dhene kodin e porosise dhe emailin.
- Pas statusit "derguar" anulimi behet vetem nga administratori (p.sh. kthim).
- Porosia e dorezuar nuk anulohet.
- Anulimi vendos status "anuluar", ruan daten dhe arsyen dhe kthen stokun.
- Porosia e anuluar nuk fshihet, mbetet ne histori.

## 8. Statuset e porosise

ne pritje > konfirmuar > derguar > dorezuar

Nga "ne pritje" dhe "konfirmuar" mund te shkohet ne "anuluar". Nga "derguar" vetem admini mund ta anuloje.

## 9. Gjendjet bosh dhe mesazhet e gabimit

| Vend | Gjendja | Mesazhi |
|---|---|---|
| Books | Kerkimi pa rezultat | Nuk u gjet asnje liber per "[teksti]". Provoni nje fjale tjeter ose shikoni te gjitha librat. |
| Categories | Kategori pa libra | Kjo kategori nuk ka libra per momentin. |
| Book Detail | Stok 0 | Nuk ka ne stok. |
| Book Detail | Sasi mbi stok | Kemi vetem [n] kope ne stok. |
| Cart | Shporta bosh | Shporta juaj eshte bosh. Shfletoni librat per te filluar. |
| Cart | Stoku ndryshoi | Sasia e "[titulli]" u ndryshua sepse ka vetem [n] kope. |
| Checkout | Fushe boshe | Kjo fushe eshte e detyrueshme. |
| Checkout | Email i gabuar | Shkruani nje email te vlefshem. |
| Checkout | Telefon i gabuar | Shkruani nje numer telefoni te vlefshem. |
| Checkout | Liber pa stok | "[titulli]" nuk eshte me i disponueshem. Hiqeni nga shporta per te vazhduar. |
| Anulimi | Kod ose email i gabuar | Nuk gjetem asnje porosi me keto te dhena. |
| Anulimi | Porosia e derguar | Kjo porosi eshte derguar. Na kontaktoni per ta anuluar. |
| Contact | Mesazh i shkurter | Mesazhi duhet te kete te pakten 10 karaktere. |
| 404 | Faqe e panjohur | Kjo faqe nuk ekziston. Kthehuni te librat. |

## 10. Kerkesa jo funksionale

- Faqet punojne ne telefon, tablet dhe kompjuter.
- Faqja e librave hapet brenda 3 sekondave ne internet normal.
- Validimi behet edhe ne server, jo vetem ne shfletues.
- Te dhenat e klienteve perdoren vetem per porosine.
- Gjuha e faqes: shqip.

## 11. Dorezimet

- Project_Requirements.md (ky dokument)
- Sitemap.pdf
- Wireframe.pdf
