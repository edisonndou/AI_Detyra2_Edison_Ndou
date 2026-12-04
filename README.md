# Detyra 2 — Inteligjencë Artificiale

**Edison Ndou · 03/12/2026**

## Ekzekutimi

Në PowerShell, nga dosja e detyrës, përdor Python 3.10 ose më të ri. Vetëm dy programet e para kërkojnë PySAT.

```powershell
python -m pip install -r requirements.txt
python 01_blocked_queens/blocked_queens.py
python 02_seating_sat/seating_sat.py --dimacs 02_seating_sat/tavolinat.cnf
python 03_killer_sudoku/killer_sudoku.py
python 04_torso_decompositions/torso.py --output 04_torso_decompositions/pareto.json
```

Çdo problem ka dosjen e vet me programin dhe skedarët përkatës. Raportet Pareto
ruajnë çdo `decision_vector` si listë numrash në një rresht, me pragun në fund.

## 1. Blocked N-Queens me A*

Gjendja është lista e kolonave të mbretëreshave në rreshtat e parë. Pasardhësi shton një mbretëreshë në rreshtin pasues, në një qelizë të lirë dhe pa konflikt me vendosjet e deritanishme. Bllokimet vetëm ndalojnë vendosjen në qelizë. Konfliktet diagonale vlejnë edhe përtej një qelize të bllokuar. Veprimi kushton 1. A* përdor radhën me prioritet `f(s) = g(s) + h(s)`, ku `g(s)` është numri i mbretëreshave të vendosura. Në barazim parapëlqehet gjendja më e thellë.

| Opsioni | Heuristika |
| --- | --- |
| `zero` | Kthen 0. A* sillet si kërkimi me kosto uniforme. |
| `remaining` | Kthen `N − g(s)`, numrin e vendosjeve që mbeten. |
| `forward` | Kthen `+∞` kur një rresht i mbetur e ka domenin bosh. Përndryshe kthen `N − g(s)`. |
| `sat` | Kthen `+∞` nëse relaksimi SAT i vazhdimit është UNSAT. Përndryshe kthen `N − g(s)`. |

**Heuristika e pranueshme e propozuar (`sat`).** Nga pika 2 merret mënyra e kodimit me variabla booleane, zgjedhje saktësisht një herë dhe klauzola për çiftet e papajtueshme. Për çdo qelizë ende të lejueshme krijohet një variabël. Kërkohet saktësisht një mbretëreshë për çdo rresht të mbetur dhe maksimumi një për çdo kolonë dhe çdo diagonale të familjes `r − c`. Familja `r + c` lihet jashtë vetëm për konfliktet mes mbretëreshave të ardhshme. Vendosjet ekzistuese kontrollohen kundrejt të dyja familjeve. Çdo plotësim i vlefshëm e kënaq këtë formulë. Kështu, rezultati UNSAT provon se gjendja s’mund të plotësohet dhe kostoja e mbetur është `+∞`. Kur relaksimi është SAT, çdo plotësim i vlefshëm kërkon saktësisht `N − g(s)` vendosje. Prandaj heuristika nuk e mbivlerëson koston optimale.

Me këtë model çdo zgjidhje ka kosto `N`. Për gjendjet e plotësueshme, kufiri `N − g(s)` është tashmë i saktë. Përfitimi i SAT-it vjen nga eliminimi i degëve të pamundura dhe ka kosto shtesë për çdo vlerësim. Programi jep numrin e zgjerimeve për secilën heuristikë. Shembulli në `queens.lp` ka vendosjen e vlefshme me kolonat sipas rreshtit `(3, 1, 4, 2)`. Zgjidhja shfaqet si fakte `queen(r,c).` me indekse nga 1.

Burimi dhe formati i hyrjes: [KU Leuven — Blocked N-Queens](https://dtai.cs.kuleuven.be/events/ASP-competition/Benchmarks/BlockedQueens.shtml).

## 2. Formula SAT për uljen e 100 mysafirëve

Le të jetë `x[i,t]` e vërtetë kur mysafiri `i` ulet në tavolinën `t`. Bashkësitë `F` dhe `M` ndajnë 100 mysafirët në dy kategori. Diferenca interpretohet për secilën tavolinë.

Formula është konjunksioni i kushteve të mëposhtme.

| Për çdo | Kushti |
| --- | --- |
| Mysafir `i` | `(x[i,1] ∨ … ∨ x[i,10])` dhe `(¬x[i,t] ∨ ¬x[i,u])` për çdo `t < u`. |
| Tavolinë `t` | `Σᵢ x[i,t] = 10`. Me 100 mysafirë dhe 100 karrige, çdo tavolinë mbushet. |
| Tavolinë `t` | `Σᵢ∈F x[i,t] ≤ 6` dhe `Σᵢ∈M x[i,t] ≤ 6`. |
| Çift i ndaluar `(i,j)`, tavolinë `t` | `(¬x[i,t] ∨ ¬x[j,t])`. |
| Çift i detyrueshëm `(i,j)`, tavolinë `t` | `(¬x[i,t] ∨ x[j,t]) ∧ (¬x[j,t] ∨ x[i,t])`. |

Në një tavolinë me 10 veta, nëse `f` është numri i grave, diferenca është `|2f − 10|`. Kushti `|2f − 10| ≤ 3` jep vetëm ndarjet `4/6`, `5/5` dhe `6/4`. Dy kufijtë 6 e imponojnë pikërisht këtë.

Për ta shkruar formulën vetëm me klauzola, `AtMost(k, L)` mund të shprehet si konjunksion i klauzolave `∨(¬l për l ∈ S)` për çdo nënbashkësi `S ⊆ L` me madhësi `k+1`. Barazia `ΣL = 10` shprehet me `AtMost(10, L) ∧ AtMost(90, ¬L)` për listën me 100 literale. Programi përdor kodimin më kompakt me numërues sekuencial dhe variabla ndihmëse. DIMACS ruan formulën e plotë. Identifikuesi i `x[i,t]` është `10(i−1)+t`.

Meqë detyra nuk jep lista konkrete, shembulli përdor gjini alternative `M,F`, çifte të ndaluara `(1,11),(2,12)` dhe çifte të detyrueshme `(1,2),(11,12)`. Një caktim i vlefshëm për shembullin është ulja e mysafirëve 1–10 në tavolinën e parë, 11–20 në të dytën e kështu me radhë. Për të dhënat e tua, jep një skedar JSON me `genders` si varg prej 100 shkronjash `F` ose `M`, dhe `apart` e `together` si lista çiftesh me indekse 1–100.

## 3. Killer Sudoku me CSP

- Variablat `X[r,c]` përfaqësojnë 81 qelizat dhe kanë domenin `{1,…,9}`. Shifrat e dhëna fiksojnë domenet përkatëse.
- Çdo rresht, kolonë dhe bllok 3×3 ka kufizimin `AllDifferent`.
- Çdo kafaz ka `AllDifferent` dhe shumën e përcaktuar në hyrje. Programi gjeneron tuple të vlefshme me shifra të ndryshme dhe i filtron kundrejt domeneve.
- Propagimi heq shifrat e fiksuara nga qelizat e tjera në një njësi, fikson shifrat me vetëm një pozicion të mundshëm dhe ngushton domenet me tuple të kafazeve. Kur propagimi ndalet, MRV zgjedh qelizën me domenin më të vogël dhe backtracking provon shifrat e mbetura.

`killer.json` përmban një shembull demonstrues me kafaze dhe disa shifra fillestare. Fusha `givens` është opsionale. Një zgjidhje për shembullin është kjo tabelë.

```text
5 3 4 | 6 7 8 | 9 1 2
6 7 2 | 1 9 5 | 3 4 8
1 9 8 | 3 4 2 | 5 6 7
8 5 9 | 7 6 1 | 4 2 3
4 2 6 | 8 5 3 | 7 9 1
7 1 3 | 9 2 4 | 8 5 6
9 6 1 | 5 3 7 | 2 8 4
2 8 7 | 4 1 9 | 6 3 5
3 4 5 | 2 8 6 | 1 7 9
```

Burimi i rregullave: [Sudoku.com — Killer Sudoku](https://sudoku.com/killer).

## 4. Torso Decompositions me kërkim lokal

Sipas ESA-s, hyrja është një graf i padorientuar me nyje `0,…,n−1`, me nga një brinjë `u v` për rresht. Vektori i vendimit `[p₁,…,pₙ,t]` përmban një permutim të nyjeve dhe një prag `0 ≤ t < n`. Kur eliminohet një nyje, fqinjët që mbeten lidhen në një klikë. Ruajmë shkallën `d[k]` që ka nyja në momentin e eliminimit. Minimizohen dy objektiva, `t` dhe `w(t) = max(d[t],…,d[n−1])`. Madhësia e torsos është `n−t`. Programi përjashton nga fronti renditjet me gjerësi të plotë mbi 500, të cilat ESA i penalizon me gjerësi 501.

Të dyja metodat nisin me renditjen greedy të shkallës minimale dhe përdorin si fqinj shkëmbimin e dy pozicioneve të permutimit.

- **Simulated Annealing** pranon lëvizje përmirësuese dhe, sipas probabilitetit `exp(−Δ/T)`, edhe përkeqësime. Temperatura bie gjatë kërkimit.
- **Iterated Local Search** pranon përmirësimet. Pas 20 propozimeve radhazi pa përmirësim, bën tre shkëmbime nga renditja më e mirë dhe vazhdon kërkimin.

Për çdo permutim, një kalim nga fundi llogarit gjerësinë për të gjithë pragjet. Udhëzuesi i kërkimit është minimumi i `(α·w(t) + (1−α)·t)/n`, me disa pesha `α`. Arkivi ruan kandidatët më të mirë për çdo prag nga të gjitha renditjet e vizituara dhe raporton frontin e padominuar. Çdo metodë përdor të njëjtin buxhet dhe numri fillestar `--seed` e bën kërkimin të riprodhueshëm.

`torso_demo.gr` është grafi ilustrues me 10 nyje nga përshkrimi i ESA-s. Ky graf është pemë. Eliminimi i gjetheve jep pikën `(w,t)=(1,0)`. Një torso me të paktën dy nyje të mbetura nga një graf i lidhur ka ende një brinjë pas plotësimeve, ndaj gjerësia zero arrihet vetëm në `(0,9)`. Këto janë dy pikat e frontit optimal të këtij shembulli. Për grafet e tjera metodat japin përafrim të frontit. Për një instancë zyrtare shkarko skedarin `.gr` nga të dhënat e ESA-s dhe ekzekuto, p.sh., `python 04_torso_decompositions/torso.py easy.gr --steps 300 --seed 42 --output 04_torso_decompositions/pareto.json`.

Burimet: [specifikimi SpOC 3 nga ESA](https://github.com/esa/SpOC3/tree/main/Challenge%201%20Torso%20Decompositions) dhe [instancat zyrtare](https://github.com/esa/SpOC3/tree/main/Challenge%201%20Torso%20Decompositions/data).

## Rezultatet e ekzekutimit — 01/12/2026

Të katër programet u ekzekutuan nga dosja në Desktop me hyrjet e parazgjedhura. Për programet SAT u përdor PySAT 1.9.dev25 në një mjedis virtual.

### 1. Blocked N-Queens

Të katër heuristikat kthyen të njëjtën zgjidhje për `queens.lp`: `queen(1,3). queen(2,1). queen(3,4). queen(4,2).`

| Heuristika | Gjendje të zgjeruara |
| --- | ---: |
| `zero` | 10 |
| `remaining` | 7 |
| `forward` | 6 |
| `sat` | 5 |

Në këtë instancë, heuristika SAT uli zgjerimet nga 10 në 5 kundrejt heuristikës zero.

### 2. Ulja e mysafirëve me SAT

Zgjidhësi dha **SAT**. Formula e eksportuar në DIMACS ka **24 280 variabla** dhe **51 980 klauzola**. Ky është caktimi që dha zgjidhësi për të dhënat shembull.

| Tavolina | F | M | Mysafirët |
| ---: | ---: | ---: | --- |
| 1 | 4 | 6 | 3, 9, 10, 11, 12, 52, 54, 85, 89, 99 |
| 2 | 6 | 4 | 43, 46, 47, 48, 50, 53, 61, 86, 98, 100 |
| 3 | 5 | 5 | 18, 20, 26, 33, 35, 38, 39, 62, 65, 69 |
| 4 | 5 | 5 | 72, 73, 75, 77, 78, 80, 82, 83, 91, 94 |
| 5 | 4 | 6 | 1, 2, 4, 5, 6, 7, 8, 27, 29, 31 |
| 6 | 4 | 6 | 30, 32, 41, 55, 56, 57, 59, 60, 63, 67 |
| 7 | 6 | 4 | 22, 37, 40, 49, 68, 70, 71, 74, 76, 97 |
| 8 | 6 | 4 | 14, 16, 21, 34, 44, 45, 58, 79, 81, 84 |
| 9 | 6 | 4 | 19, 23, 24, 25, 28, 36, 42, 51, 64, 66 |
| 10 | 4 | 6 | 13, 15, 17, 87, 88, 90, 92, 93, 95, 96 |

### 3. Killer Sudoku

Programi dha këtë zgjidhje për `killer.json`.

```text
5 3 4 6 7 8 9 1 2
6 7 2 1 9 5 3 4 8
1 9 8 3 4 2 5 6 7
8 5 9 7 6 1 4 2 3
4 2 6 8 5 3 7 9 1
7 1 3 9 2 4 8 5 6
9 6 1 5 3 7 2 8 4
2 8 7 4 1 9 6 3 5
3 4 5 2 8 6 1 7 9
```

### 4. Torso Decompositions

Me `--seed 42` dhe `--steps 150`, Simulated Annealing dhe Iterated Local Search gjetën të njëjtin front Pareto për `torso_demo.gr`. Dy pikat përputhen me frontin optimal të nxjerrë për grafin ilustrues në pikën 4.

| Gjerësia | Pragu | Madhësia e torsos | Vektori i vendimit |
| ---: | ---: | ---: | --- |
| 1 | 0 | 10 | `[5, 7, 4, 6, 1, 0, 2, 8, 3, 9, 0]` |
| 0 | 9 | 1 | `[5, 7, 4, 6, 1, 0, 2, 8, 3, 9, 9]` |

#### Instanca zyrtare ESA Small Graph

Skedari `esa_easy.gr` është instanca zyrtare me **1 357 nyje** dhe **2 280 brinjë**. Me parametrat më poshtë, të dy algoritmet dhanë të njëjtat **21 pika të padominuara**. Fronti është rezultat i kërkimit me këtë buxhet. Optimaliteti global i tij mbetet i paprovuar.

| Gjerësia | Pragu | Madhësia e torsos |
| ---: | ---: | ---: |
| 20 | 0 | 1 357 |
| 19 | 1 331 | 26 |
| 18 | 1 338 | 19 |
| 17 deri në 0 | 1 339 deri në 1 356 | 18 deri në 1 |

Në rreshtin e fundit, për çdo rritje të pragut me 1, gjerësia dhe madhësia e torsos ulen me 1. Skedari `pareto_esa_small.json` përmban të 21 pikat dhe vektorët përkatës të vendimit.

```powershell
python 04_torso_decompositions/torso.py 04_torso_decompositions/esa_easy.gr --steps 150 --seed 42 --output 04_torso_decompositions/pareto_esa_small.json
```

Dorëzimi përmban gjithashtu `pareto_demo.json` për grafin ilustrues dhe `tavolinat.cnf` për formulën SAT të shembullit me 100 mysafirë.

Burimi i instancës: [ESA SpOC3 — easy.gr](https://github.com/esa/SpOC3/blob/main/Challenge%201%20Torso%20Decompositions/data/easy.gr).
