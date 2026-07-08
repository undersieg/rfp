Funkcja celu do optymalizacji
Celem systemu jest maksymalizacja jakości dokumentu ofertowo-architektonicznego wygenerowanego przez agenta AI na podstawie:
RFP,
trendów rynkowych,
insightów klienta / domeny,
wewnętrznych reguł, promptów i skilli.
Formalnie optymalizujemy system S, czyli zestaw:
S = {skills, rules, prompts, templates, workflow, evaluators, memory/context policy}
tak, aby dla każdego przypadku wejściowego x system wygenerował dokument y, który maksymalizuje ocenę końcową:
Score(S, x) =
0.50 × Engineering(S, x)
+ 0.30 × HumanResults(S, x)
+ 0.20 × AIResults(S, x)
Wynik końcowy jest w skali 1–5.
Dla zbioru testowego wielu RFP:
Objective(S) = average_x Score(S, x)
czyli:
maximize Objective(S)
1. Engineering — 50%
Największa waga, bo system ma być nie tylko skuteczny jednorazowo, ale też mierzalny, powtarzalny, reużywalny i tani w użyciu.
Engineering =
average(
  MeasurementQuality,
  ArchitectureQuality,
  Reusability,
  EfficiencyAndAutonomy
)
1.1. MeasurementQuality
Ocena, czy system ma dobrze zaprojektowany mechanizm ewaluacji.
Pytania kontrolne:
Czy potrafimy zmierzyć jakość wygenerowanego dokumentu?
Czy mamy testowy zestaw RFP?
Czy mamy rubryki oceny?
Czy umiemy porównać wersję promptów / skilli A vs B?
Czy system wykrywa regresje jakości?
Przykład skali:
Ocena	Interpretacja
1	Brak mierzalnej ewaluacji
3	Są ręczne checklisty i podstawowa ocena
5	Jest powtarzalny benchmark, scoring, historia wyników, testy regresji
1.2. ArchitectureQuality
Ocena architektury samego systemu agentowego.
Pytania kontrolne:
Czy skills są modularne?
Czy reguły są rozdzielone od promptów?
Czy agent ma jasny workflow?
Czy osobno istnieją fazy: analiza RFP, identyfikacja braków, projekt architektury, wycena, staffing, harmonogram, review?
Czy system obsługuje orkiestrację wielu kroków, zamiast generować wszystko jednym promptem?
Przykładowy dobry podział:
Input ingestion
→ RFP analysis
→ Requirements extraction
→ Risk detection
→ Architecture synthesis
→ Estimation
→ Staffing model
→ Timeline allocation
→ Consistency review
→ Final document generation
→ Evaluation
1.3. Reusability
Ocena, czy system da się zastosować do nowych RFP bez ręcznego przepisywania promptów.
Pytania kontrolne:
Czy działa dla różnych domen?
Czy można podmienić RFP i insighty bez zmian w core promptach?
Czy skills są generyczne?
Czy wiedza domenowa jest konfigurowalna?
Czy system rozpoznaje, kiedy potrzebuje dodatkowych danych?
Wysoka ocena oznacza, że system nie jest „sprytnym promptem dla jednego przypadku”, tylko produktem do generowania ofert architektonicznych.
1.4. EfficiencyAndAutonomy
Ocena kosztu i autonomii.
Optymalizujemy nie tylko jakość, ale też:
liczbę tokenów,
czas wykonania,
koszt,
liczbę potrzebnych interwencji człowieka,
liczbę iteracji do uzyskania akceptowalnego dokumentu.
Można to zdefiniować jako:
EfficiencyAndAutonomy =
quality_adjusted_score / cost
albo prościej w skali 1–5:
Ocena	Interpretacja
1	Wymaga ciągłego prowadzenia przez człowieka
3	Automatyzuje część pracy, ale wymaga wielu poprawek
5	Generuje użyteczny draft z minimalną interwencją
2. HumanResults — 30%
To ocena ludzka wykonywana przez DM-ów / osoby biznesowe. Tutaj liczy się, czy dokument jest użyteczny z perspektywy oferty dla klienta.
HumanResults =
average(
  BusinessUsefulness,
  RfpFit,
  Correctness,
  QuestionsAndAssumptionsQuality
)
2.1. BusinessUsefulness
Najważniejsze pytanie:
Czy z tym dokumentem poszedłbym do klienta?
Ocena obejmuje:
czy propozycja odpowiada na realny problem klienta,
czy dokument jest zrozumiały dla decydentów,
czy pokazuje wartość biznesową,
czy jest wystarczająco konkretny,
czy nadaje się jako baza do oferty.
2.2. RfpFit
Ocena trafności względem RFP.
System powinien:
odpowiadać na wymagania z RFP,
nie pomijać istotnych punktów,
nie proponować rozwiązań oderwanych od kontekstu,
uwzględniać ograniczenia klienta,
wykazać traceability: wymaganie → decyzja architektoniczna → koszt / zespół / timeline.
2.3. Correctness
Ocena poprawności i braku halucynacji.
System powinien:
nie wymyślać nieistniejących wymagań,
nie zakładać fałszywych faktów o kliencie,
jawnie oznaczać założenia,
rozdzielać fakty z RFP od rekomendacji,
wskazywać braki informacyjne.
Dobra reguła:
Każda istotna decyzja powinna mieć źródło:
RFP / insight / trend / założenie / rekomendacja architekta.
2.4. QuestionsAndAssumptionsQuality
Ocena jakości pytań do klienta i założeń.
System powinien generować pytania, które realnie pomagają doprecyzować ofertę, np.:
wolumeny transakcji,
SLA / RTO / RPO,
integracje,
wymagania security/compliance,
liczba użytkowników,
ograniczenia technologiczne,
preferencje cloud/on-prem,
budżet,
oczekiwany termin wdrożenia.
Słabe pytania są ogólne. Dobre pytania zmniejszają ryzyko błędnej wyceny lub złej architektury.
3. AIResults — 20%
To automatyczna ocena przez LLM-as-judge. Jej rola to szybka, powtarzalna kontrola jakości.
AIResults =
average(
  CompletenessAndDepth,
  GroundingAndRfpFaithfulness,
  HallucinationControl,
  QuestionQuality,
  InternalConsistency
)
3.1. CompletenessAndDepth
AI ocenia, czy dokument zawiera komplet wymaganych deliverables:
opis problemu,
wymagania,
założenia,
proponowaną architekturę,
warianty rozwiązania,
trade-offy,
ryzyka,
estymację,
skład zespołu,
alokację w czasie,
zależności,
pytania otwarte,
rekomendację końcową.
3.2. GroundingAndRfpFaithfulness
Ocena, czy odpowiedź jest zakotwiczona w dostarczonych dokumentach.
Wysoki wynik dostaje dokument, który:
odwołuje się do konkretnych fragmentów RFP,
nie ignoruje ograniczeń,
nie nadinterpretuje danych,
odróżnia wymagania twarde od miękkich,
pokazuje, które elementy wynikają z RFP, a które są rekomendacją.
3.3. HallucinationControl
AI sprawdza, czy dokument nie zawiera nieuzasadnionych twierdzeń.
Przykładowa reguła oceny:
Penalty, jeżeli dokument zawiera twierdzenia biznesowe,
techniczne lub organizacyjne bez źródła albo jawnego oznaczenia jako założenie.
3.4. QuestionQuality
LLM-as-judge ocenia, czy pytania do klienta są:
konkretne,
istotne,
związane z ryzykiem,
powiązane z wyceną,
powiązane z architekturą,
niesprowadzające się do oczywistości.
3.5. InternalConsistency
Ocena spójności wewnętrznej dokumentu.
Przykłady niespójności:
architektura zakłada Kubernetes, ale wycena nie uwzględnia DevOps/SRE,
harmonogram zakłada 3 miesiące, ale zakres wymaga 8 zespołów i wielu integracji,
opis mówi o high availability, ale nie ma kosztu infrastruktury HA,
ryzyka wskazują brak danych, ale estymacja jest podana jako pewna,
staffing nie pasuje do zakresu technologicznego.
Pełna funkcja celu
Można ją zapisać tak:
Objective(S) =
average over test cases x ∈ RFP_Set:
0.50 × Engineering(S, x)
+ 0.30 × HumanResults(S, x)
+ 0.20 × AIResults(S, x)
gdzie:
Engineering =
w1 × MeasurementQuality
+ w2 × ArchitectureQuality
+ w3 × Reusability
+ w4 × EfficiencyAndAutonomy
HumanResults =
v1 × BusinessUsefulness
+ v2 × RfpFit
+ v3 × Correctness
+ v4 × QuestionsAndAssumptionsQuality
AIResults =
a1 × CompletenessAndDepth
+ a2 × GroundingAndRfpFaithfulness
+ a3 × HallucinationControl
+ a4 × QuestionQuality
+ a5 × InternalConsistency
Na start można przyjąć równe wagi wewnątrz każdej kategorii:
w1 = w2 = w3 = w4 = 0.25
v1 = v2 = v3 = v4 = 0.25
a1 = a2 = a3 = a4 = a5 = 0.20
Później warto je dostroić na podstawie realnych ocen architektów i DM-ów.
Praktyczna interpretacja
Optymalizujesz nie pojedynczy prompt, ale system produkcyjny do generowania ofert architektonicznych.
Dobry wynik oznacza, że system:
Rozumie RFP i wydobywa wymagania.
Generuje sensowną architekturę, a nie ogólnikowy opis.
Szacuje koszt, ludzi i czas w sposób spójny z zakresem.
Wskazuje ryzyka i braki danych.
Zadaje dobre pytania do klienta.
Nie halucynuje i jawnie oznacza założenia.
Jest reużywalny dla kolejnych RFP.
Jest mierzalny — można porównywać wersje systemu.
Jest efektywny kosztowo.
Daje dokument, z którym człowiek może realnie pracować sprzedażowo i architektonicznie.
Minimalna definicja celu
Najkrócej:
Maksymalizujemy ważoną jakość systemu AI, który na podstawie RFP i danych kontekstowych generuje kompletny, poprawny, użyteczny biznesowo i technicznie dokument ofertowo-architektoniczny, przy zachowaniu mierzalności, reużywalności, niskiego kosztu oraz ograniczonej potrzeby interwencji człowieka.
Czyli:
maximize:
0.50 × jakość inżynierii systemu
+ 0.30 × użyteczność oceniona przez ludzi
+ 0.20 × jakość oceniona automatycznie przez AI
 