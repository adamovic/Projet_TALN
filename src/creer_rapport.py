"""Produit le rapport Word à partir des sorties réelles du notebook exécuté."""
from pathlib import Path
import json, shutil
import pandas as pd
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT=Path(__file__).resolve().parent.parent
R=ROOT/'rapport'; R.mkdir(exist_ok=True)
logo=R/'logo_emsi.png'
m=json.loads((ROOT/'resultats/mesures.json').read_text(encoding='utf8'))
scores=pd.read_csv(ROOT/'scores_tp10.csv')
doc=Document(); sec=doc.sections[0]
sec.top_margin=sec.bottom_margin=Cm(2.0); sec.left_margin=sec.right_margin=Cm(2.1)
style=doc.styles['Normal']; style.font.name='Calibri'; style.font.size=Pt(10.5)
style.paragraph_format.space_after=Pt(5); style.paragraph_format.line_spacing=1.12
for name,size in [('Title',25),('Heading 1',16),('Heading 2',12)]:
 s=doc.styles[name]; s.font.name='Calibri'; s.font.size=Pt(size); s.font.bold=True; s.font.color.rgb=RGBColor.from_string('087A46')
 s.paragraph_format.keep_with_next=True
footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
footer.add_run('TP10 TALN  ·  EMSI     ')
field=OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); footer._p.append(field)

def h(t,l=1): doc.add_heading(t,level=l)
def p(t): doc.add_paragraph(t)
def code(t):
 q=doc.add_paragraph(); q.paragraph_format.left_indent=Cm(.35)
 r=q.add_run(t); r.font.name='Consolas'; r.font.size=Pt(8.5)
def fig(name,caption,width=15):
 doc.add_picture(str(ROOT/'resultats'/name),width=Cm(width))
 doc.paragraphs[-1].paragraph_format.keep_with_next=True
 q=doc.add_paragraph(caption); q.style='Caption'; q.alignment=WD_ALIGN_PARAGRAPH.CENTER
def table(headers, rows):
 t=doc.add_table(rows=1,cols=len(headers)); t.style='Light Shading Accent 1'
 for i,v in enumerate(headers): t.rows[0].cells[i].text=str(v)
 for row in rows:
  cells=t.add_row().cells
  for i,v in enumerate(row): cells[i].text=str(v)
 for row in t.rows:
  for c in row.cells:
   for pp in c.paragraphs:
    for run in pp.runs: run.font.size=Pt(9)

if (R/'logo_emsi.png').exists(): doc.add_picture(str(R/'logo_emsi.png'),width=Cm(9))
doc.add_paragraph('\n\n')
q=doc.add_paragraph(); q.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=q.add_run('COMPTE RENDU DU TP10'); r.bold=True; r.font.size=Pt(24); r.font.color.rgb=RGBColor.from_string('087A46')
q=doc.add_paragraph('Classification de sentiment avec un LSTM'); q.alignment=WD_ALIGN_PARAGRAPH.CENTER; q.runs[0].font.size=Pt(17)
doc.add_paragraph('\n')
for text in ['Module : Traitement automatique du langage naturel', 'Formation : 5ᵉ année Intelligence Artificielle & Data', 'Établissement : École Marocaine des Sciences de l’Ingénieur', 'Étudiant(e) : à renseigner', 'Enseignant(e) : à renseigner']:
 q=doc.add_paragraph(text); q.alignment=WD_ALIGN_PARAGRAPH.CENTER
doc.add_page_break()
h('Sommaire')
for x in ['1. Introduction et objectifs','2. Ressources, outils et méthode','3. Partie 0 : tenseurs et données','4. Partie 1 : des textes aux tenseurs','5. Partie 2 : classifieur et apprentissage','6. Partie 3 : validation et modèle final','7. Partie 4 : comparaison et analyse','8. Partie 5 : expériences complémentaires','9. Difficultés, limites et conclusion','10. Sources et livrables']:
 p(x)
p('Les titres du document permettent aussi la navigation dans Word. Les sorties chiffrées ci-dessous proviennent du notebook exécuté ; les illustrations sont les figures produites par ce calcul.')
h('1. Introduction et objectifs')
p('Ce TP compare une approche séquentielle de classification de sentiment aux méthodes lexicales et aux modèles TF-IDF du TP8. Un LSTM lit chaque avis de restaurant et prédit une classe positive ou négative. Le travail couvre la préparation du corpus, la construction d’un vocabulaire, l’entraînement, la validation et l’analyse des erreurs.')
h('2. Ressources, outils et méthode')
p('Les ressources initiales sont l’énoncé PDF et notebook, l’aide-mémoire, ainsi que les PDF des avis et scores du TP8. Les CSV attendus ont été reconstitués à partir de ces PDF : 500 lignes, 250 avis par classe, premier avis du test et vocabulaire conformes aux repères fournis. Ces contrôles ne prouvent pas une identité exacte avec les CSV originaux.')
p('L’exécution utilise Python 3.14, PyTorch 2.10 sur CPU, pandas, NumPy, Matplotlib, scikit-learn et Jupyter. Le découpage stratifié reprend random_state=42 : 350 avis d’entraînement et 150 de test. Le train est séparé en 280 avis pour apprendre et 70 pour choisir la durée d’entraînement.')
p('Les figures sont enregistrées directement pendant l’exécution. Les extraits de sortie sont reproduits depuis les cellules exécutées ; ils ne sont pas des captures d’écran. Le notebook HTML et les sorties intégrales sont livrés pour vérification.')
h('3. Partie 0 : tenseurs et données')
h('Exercice 0.1 — Manipulation',2)
p('Objectif : créer un tenseur, vérifier sa forme, puis le placer sur l’appareil de calcul. Méthode : torch.tensor, shape, numel et to(appareil).')
code('t = torch.tensor([[4, 7, 2], [4, 8, 3]])\nt_gpu = t.to(appareil)\nliste = (t_gpu + 1).cpu().tolist()')
p('Sortie observée : forme (2, 3), 6 éléments, type int64, appareil CPU ; liste [[5, 8, 3], [5, 9, 4]]. Les quatre contrôles de cet exercice réussissent. La forme représente deux phrases de trois indices.')
h('Chargement des données',2)
p('Le découpage produit 350 avis de train et 150 de test, avec le premier avis attendu « Cuisine maison généreuse et goûteuse ». Chaque classe comporte 175 avis en train et 75 en test. Ces chiffres vérifient la stratification.')
h('4. Partie 1 : des textes aux tenseurs')
h('Exercice 1.1 — Vocabulaire',2)
code('tokens = re.findall(r"\\w+", texte.lower())\nitos = ["<pad>", "<unk>"] + sorted(compteur)\nstoi = {mot: i for i, mot in enumerate(itos)}')
p('Objectif : associer chaque mot à un entier. La tokenisation de « Le tajine n’était PAS froid ! » renvoie [le, tajine, n, était, pas, froid]. Le vocabulaire construit sur le train contient 339 entrées, dont <pad>=0 et <unk>=1. Les mots non vus sont représentés par <unk>.')
h('Exercice 1.2 — Encodage',2)
code('idx = [stoi.get(m, 1) for m in tokens(texte)][:L]\nreturn [0] * (L - len(idx)) + idx')
p('Objectif : obtenir des séquences de longueur 20. Pour L=6, « Le tajine était froid » donne [0, 0, 178, 306, 337, 139] ; le mot inconnu « wa3er » reçoit 1. Le remplissage au début laisse un vrai mot à la dernière position lue.')
h('Exercice 1.3 et question 1.4 — Lots',2)
p('Les tenseurs ont les formes (350, 20) et (150, 20). DataLoader mélange des lots de 32 ; 350 = 10 × 32 + 30, soit 11 lots et 330 mises à jour sur 30 époques de train complet. Le sous-train de 280 avis utilisé pour la validation comporte 9 lots par époque.')
h('5. Partie 2 : classifieur et apprentissage')
h('Exercices 2.1 et 2.2 — Architecture et paramètres',2)
code('self.emb = nn.Embedding(V, 16, padding_idx=0)\nself.lstm = nn.LSTM(16, 32, batch_first=True)\nself.sortie = nn.Linear(32, 2)\n_, (h_n, c_n) = self.lstm(self.emb(x))\nreturn self.sortie(h_n[-1])')
table(['Couche','Calcul','Paramètres'],[['Embedding','339 × 16','5 424'],['LSTM','4 × (32 × 16 + 32² + 2 × 32)','6 400'],['Linéaire','2 × 32 + 2','66'],['Total','','11 890']])
p('Le modèle reçoit un lot de 32 séquences et renvoie 32 paires de scores bruts. Le total calculé manuellement est égal au décompte PyTorch. L’entropie croisée applique elle-même la normalisation nécessaire : aucune softmax n’est ajoutée avant la perte.')
h('Exercice 2.3 et question 2.4 — Entraînement',2)
code('opt.zero_grad()\nperte = F.cross_entropy(modele(xb), yb)\nperte.backward()\nopt.step()')
p('La perte du train passe de 0,696 avant apprentissage à 0,124 après trois époques ; l’exactitude passe de 0,523 à 0,960. La valeur initiale est proche de −ln(0,5) ≈ 0,693, correspondant à une prédiction binaire uniforme. Sans zero_grad, les gradients s’accumuleraient entre les lots.')
h('6. Partie 3 : validation et modèle final')
h('Exercices 3.1 à 3.3 — Courbes',2)
p('La fonction d’entraînement enregistre les pertes et exactitudes des deux ensembles à chaque époque. La figure montre la diminution de la perte d’entraînement et le minimum de validation de 0,357 à l’époque 4 ; la hausse ultérieure de la perte de validation suggère un surapprentissage. Quatre époques sont retenues avant l’évaluation finale.')
fig('courbes_apprentissage.png','Figure 1 — Pertes et exactitudes sur sous-train et validation.')
h('Question 3.5 — Taux d’apprentissage',2)
p('Le taux 0,001 converge lentement ; 0,01 atteint 0,857 de meilleure exactitude de validation à l’époque 4 ; 0,1 atteint 0,886 à l’époque 7 ; 1,0 termine avec une perte de train de 0,964 et une meilleure exactitude de 0,814. Un pas trop grand peut osciller ou dépasser un minimum. Le protocole final conserve 0,01 comme demandé.')
fig('taux_apprentissage.png','Figure 2 — Effet du taux d’apprentissage.')
h('Exercice 3.6 — Test du modèle final',2)
p('Un modèle neuf est entraîné quatre époques sur les 350 avis du train. Il obtient sur 150 avis une exactitude de 0,840, une précision macro de 0,846, un rappel macro de 0,840 et un F1 macro de 0,839. La matrice, lignes vraies puis colonnes prédites dans l’ordre pos/neg, est [[58, 17], [7, 68]] : 24 erreurs au total.')
fig('matrice_confusion.png','Figure 3 — Matrice de confusion du modèle final.',10)
h('7. Partie 4 : comparaison et analyse')
h('Exercice 4.1 — Tableau et validation croisée',2)
p('La validation croisée à cinq plis reconstruit le vocabulaire sur les quatre plis d’entraînement. Les F1 par pli sont 0,839 ; 0,840 ; 0,829 ; 0,890 ; 0,860, soit 0,852 ± 0,022 (écart-type population). Le tableau TP8 provient du PDF fourni : ses modèles ne sont pas réentraînés ici.')
table(['Modèle','F1 test','F1 CV'],[[r['modèle'],f"{r['F1 macro (test)']:.3f}", '—' if pd.isna(r['F1 macro (CV 5 plis)']) else f"{r['F1 macro (CV 5 plis)']:.3f}"] for _,r in scores.iterrows()])
fig('comparaison_f1.png','Figure 4 — Comparaison des F1 macro sur le test.')
h('Questions 4.3 et 4.6 — Variabilité et cas difficiles',2)
p('Les cinq graines donnent un F1 de 0,846 ± 0,017 sur le test. Le LSTM dépasse les approches lexicales mais reste sous les scores TF-IDF rapportés au TP8. Un corpus réduit pour 11 890 paramètres et des indices lexicaux très discriminants sont deux explications plausibles, non démontrées par cette expérience.')
p('Sur 12 exemples difficiles, le LSTM réussit 6 cas contre 5 pour lexical v2 et 7 pour chacun des modèles TF-IDF. Par exemple, « Le tajine n’était pas froid, il était parfait » est prédit négatif malgré son étiquette positive. Les formes rares ou inconnues en darija sont souvent remplacées par <unk>.')
fig('lecture_mot_par_mot.png','Figure 5 — Probabilité positive au fil d’un avis contrasté.')
p('La probabilité affichée passe de 0,69 après « rapide » à 0,24 après « mais », puis devient proche de zéro après « froid ». Ces lectures intermédiaires sont descriptives : la couche de sortie a été entraînée sur des séquences complètes, et ces valeurs ne constituent pas une preuve causale.')
h('8. Partie 5 : expériences complémentaires')
h('Question 5.1 — Position du remplissage',2)
p('Pour L=50 et trois graines, le F1 moyen vaut 0,849 ± 0,003 avec remplissage au début et 0,333 ± 0,000 en fin. Un embedding nul ne bloque pas les transitions récurrentes : après de nombreux pas vides, l’état final peut perdre l’information utile.')
h('Question 5.2 — GRU et BiLSTM',2)
table(['Réseau','Paramètres','F1 test, 3 graines'],[['LSTM','11 890','0,837 ± 0,014'],['GRU','10 290','0,851 ± 0,019'],['BiLSTM','18 354','0,835 ± 0,006']])
p('Le GRU utilise trois groupes de transformations au lieu de quatre pour le LSTM ; le modèle bidirectionnel possède deux directions et une sortie plus large. Les écarts restent modestes relativement à la variabilité observée.')
h('9. Difficultés, limites et conclusion')
p('Les CSV manquaient ; leur reconstitution a été contrôlée par les invariants disponibles. La machine ne disposait pas de GPU ; le calcul a donc été effectué sur CPU. Les 12 cellules de vérification du professeur ne signalent aucun échec et les 38 cellules de code s’exécutent sans erreur.')
p('Le protocole construit le vocabulaire sur tout le train avant la séparation sous-train/validation : la validation intervient donc dans la constitution du vocabulaire, sans utiliser ses étiquettes. Pour une sélection plus stricte, il faudrait reconstruire ce vocabulaire sur le seul sous-train. La sélection du nombre d’époques avant la CV n’est pas imbriquée ; les scores CV ne sont donc pas une estimation entièrement indépendante de la sélection.')
p('Le sujet demande une mesure finale sur le test, puis réutilise ce même test pour cinq graines et les variantes facultatives. Ces mesures sont exploratoires et ne doivent pas servir à sélectionner un modèle puis à revendiquer une évaluation indépendante. Le petit échantillon de cas difficiles ne permet pas de conclure largement.')
p('Le TP montre comment encoder une séquence et entraîner un LSTM, mais aussi que la complexité d’un réseau ne garantit pas une meilleure généralisation sur un petit corpus. Ici les modèles TF-IDF du tableau de référence restent meilleurs selon les scores fournis.')
h('10. Sources et livrables')
p('Sources pédagogiques : TP10_enonce.ipynb, TP10_enonce.pdf, Aide_memoire_TP10.pdf, avis_tp8.pdf et scores_tp8.pdf, fournis avec le projet. Le logo EMSI provient d’un fichier déjà présent sur la machine dans un autre dossier de travail.')
p('Livrables principaux : TP10_complete.ipynb, scores_tp10.csv, resultats/mesures.json, figures et export HTML. Les captures d’écran demandées n’ont pas pu être produites automatiquement : les sorties et graphiques présentés sont issus directement du notebook exécuté.')
doc.save(R/'Compte_rendu_TP10.docx')
print('Rapport Word créé:', R/'Compte_rendu_TP10.docx')
