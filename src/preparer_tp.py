"""Reconstitue les données fournies en PDF et complète une copie du notebook du TP."""
from pathlib import Path
from collections import Counter
import re
import pandas as pd
import nbformat
from pypdf import PdfReader
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent.parent
rows = []
for i, page in enumerate(PdfReader(ROOT / 'avis_tp8.pdf').pages):
    for line in page.extract_text().splitlines():
        if i == 0 and line.strip() == 'texte classe':
            continue
        match = re.fullmatch(r'(.+)(pos|neg)', line)
        if not match:
            raise ValueError(f'Ligne non reconnue, page {i+1}: {line!r}')
        rows.append(match.groups())
df = pd.DataFrame(rows, columns=['texte', 'classe'])
assert len(df) == 500 and Counter(df.classe) == {'pos': 250, 'neg': 250}
tr, te = train_test_split(df.texte.tolist(), test_size=.3, random_state=42, stratify=df.classe)
assert te[0] == 'Cuisine maison généreuse et goûteuse'
assert len(set(re.findall(r'\w+', ' '.join(tr).lower()))) + 2 == 339
assert max(len(re.findall(r'\w+', t.lower())) for t in df.texte) == 20
df.to_csv(ROOT / 'avis_tp8.csv', index=False, encoding='utf-8')

# Les six écarts-types de la seconde page suivent les six modèles non naïfs.
scores = [
 ['Référence naïve', .5, .25, .5, .333, None, None],
 ['Lexical v1', .753, .798, .753, .744, .747, .040],
 ['Lexical v2', .8, .857, .8, .792, .780, .038],
 ['NB (TF-IDF)', .907, .908, .907, .907, .938, .024],
 ['RL (TF-IDF)', .9, .902, .9, .9, .940, .023],
 ['NB (TF-IDF 1-2 grammes)', .913, .913, .913, .913, .934, .024],
 ['RL (TF-IDF 1-2 grammes)', .907, .908, .907, .907, .944, .016],
]
cols=['modèle','exactitude','précision macro','rappel macro','F1 macro (test)','F1 macro (CV 5 plis)','écart-type CV']
pd.DataFrame(scores,columns=cols).to_csv(ROOT / 'scores_tp8.csv', index=False, encoding='utf-8')

nb = nbformat.read(ROOT / 'TP10_enonce.ipynb', as_version=4)
replacements = {
 8: '''t = torch.tensor([[4, 7, 2], [4, 8, 3]])
forme = t.shape
n = t.numel()
t_gpu = t.to(appareil)
liste = (t_gpu + 1).cpu().tolist()
print("t :", t, "| dtype :", t.dtype)
print("forme :", forme, "| n =", n)
print("t_gpu est sur :", t_gpu.device)
print("liste :", liste)''',
 18: '''def tokens(texte):
    return re.findall(r"\\w+", texte.lower())
compteur = Counter(m for t in X_train for m in tokens(t))
itos = ["<pad>", "<unk>"] + sorted(compteur)
stoi = {mot: i for i, mot in enumerate(itos)}
V = len(itos)
print(tokens("Le tajine n'était PAS froid !"))
print("taille du vocabulaire V =", V)
print("les 10 premiers :", itos[:10])
print("stoi['tajine'] =", stoi["tajine"], "| les 5 mots les plus fréquents :", compteur.most_common(5))''',
 21: '''L = 20
def encoder(texte, L=L):
    idx = [stoi.get(m, 1) for m in tokens(texte)][:L]
    return [0] * (L - len(idx)) + idx
print(encoder("Le tajine était froid", L=6))
print(encoder("Le couscous était wa3er", L=6))
print(max(len(tokens(t)) for t in textes), "mots dans l'avis le plus long")''',
 24: '''X_train_t = torch.tensor([encoder(t) for t in X_train])
X_test_t = torch.tensor([encoder(t) for t in X_test])
y_train_t = torch.tensor([1 if c == "pos" else 0 for c in y_train])
y_test_t = torch.tensor([1 if c == "pos" else 0 for c in y_test])
fixer_graine(0)
chargeur = DataLoader(TensorDataset(X_train_t, y_train_t), batch_size=32, shuffle=True)
xb, yb = next(iter(chargeur))
print("X_train_t :", X_train_t.shape, "| X_test_t :", X_test_t.shape)
print("un lot : xb", xb.shape, "| yb", yb.shape)
print("nombre de lots par époque :", len(chargeur))''',
 30: '''class ClassifieurLSTM(nn.Module):
    def __init__(self, V, d_emb=16, d_cache=32):
        super().__init__()
        self.emb = nn.Embedding(V, d_emb, padding_idx=0)
        self.lstm = nn.LSTM(d_emb, d_cache, batch_first=True)
        self.sortie = nn.Linear(d_cache, 2)
    def forward(self, x):
        v = self.emb(x)
        _, (h_n, c_n) = self.lstm(v)
        return self.sortie(h_n[-1])
fixer_graine(0)
modele = ClassifieurLSTM(V).to(appareil)
print(modele)
scores = modele(xb.to(appareil))
print("scores :", scores.shape)
print("P(neg), P(pos) du 1er avis (modèle non entraîné) :", torch.softmax(scores[0], dim=0).tolist())''',
 33: '''emb = V * 16
lstm = 4 * (32 * 16 + 32 * 32 + 2 * 32)
lin = 2 * 32 + 2
nb_params_main = emb + lstm + lin
print("à la main :", emb, "+", lstm, "+", lin, "=", nb_params_main)
for nom, couche in modele.named_children():
    print(f"{nom:7s}: {sum(p.numel() for p in couche.parameters()):6d} paramètres")
print("total PyTorch :", sum(p.numel() for p in modele.parameters()))''',
 37: '''def entrainer_une_epoque(modele, chargeur, opt):
    modele.train()
    total, n = 0.0, 0
    for xb, yb in chargeur:
        xb, yb = xb.to(appareil), yb.to(appareil)
        opt.zero_grad()
        perte = F.cross_entropy(modele(xb), yb)
        perte.backward()
        opt.step()
        total += perte.item() * len(xb)
        n += len(xb)
    return total / n
fixer_graine(0)
modele = ClassifieurLSTM(V).to(appareil)
opt = torch.optim.Adam(modele.parameters(), lr=0.01)
print("avant :", "perte = %.3f  exactitude = %.3f" % evaluer(modele, X_train_t, y_train_t))
for epoque in range(1, 4):
    p = entrainer_une_epoque(modele, chargeur, opt)
    print(f"époque {epoque} : perte moyenne = {p:.3f}")
print("après :", "perte = %.3f  exactitude = %.3f" % evaluer(modele, X_train_t, y_train_t))''',
 57: '''N_EPOQUES = meilleure  # minimum de perte sur validation, choisi avant le test
fixer_graine(0)
modele_final = ClassifieurLSTM(V).to(appareil)
_ = entrainer_modele(modele_final, X_train_t, y_train_t, n_epoques=N_EPOQUES, lr=0.01)
y_pred_lstm = predire_classes(modele_final, X_test)
print(f"époques retenues = {N_EPOQUES}")
print(f"exactitude = {accuracy_score(y_test, y_pred_lstm):.3f}")
print(classification_report(y_test, y_pred_lstm, digits=3))
mc = confusion_matrix(y_test, y_pred_lstm, labels=["pos", "neg"])
fig, ax = plt.subplots(figsize=(4, 3.4))
ConfusionMatrixDisplay(mc, display_labels=["pos", "neg"]).plot(cmap="Blues", ax=ax)
plt.title("LSTM : matrice de confusion (test)"); plt.show()''',
 62: '''tableau = pd.read_csv("scores_tp8.csv", index_col=0)
ligne_lstm = {"exactitude": accuracy_score(y_test, y_pred_lstm),
              "précision macro": precision_score(y_test, y_pred_lstm, average="macro"),
              "rappel macro": recall_score(y_test, y_pred_lstm, average="macro"),
              "F1 macro (test)": f1_score(y_test, y_pred_lstm, average="macro"),
              "F1 macro (CV 5 plis)": f1_cv.mean(),
              "écart-type CV": f1_cv.std()}
tableau.loc["LSTM"] = ligne_lstm
tableau = tableau.round(3)
tableau.to_csv("scores_tp10.csv")
tableau'''
}
for i, source in replacements.items(): nb.cells[i].source=source
c=nb.cells[45]
c.source=c.source.replace('opt = ...                                            # À COMPLÉTER : Adam, taux d\'apprentissage lr','opt = torch.optim.Adam(modele.parameters(), lr=lr)')
c.source=c.source.replace('...                                              # À COMPLÉTER : 1. une époque d\'entraînement','entrainer_une_epoque(modele, chargeur, opt)')
c.source=c.source.replace('p_tr, a_tr = ...                                 # À COMPLÉTER : 2. évaluer sur (X, y)','p_tr, a_tr = evaluer(modele, X, y)')
c.source=c.source.replace('p_va, a_va = ...                             # À COMPLÉTER : 2. évaluer sur la validation','p_va, a_va = evaluer(modele, X_val, y_val)')
c.source=c.source.replace('...                                          # À COMPLÉTER : 3. ajouter p_va et a_va à l\'historique','historique["perte_val"].append(p_va)\n            historique["exact_val"].append(a_va)')
# Un nombre raisonnable de threads accélère fortement ces petits calculs CPU.
nb.cells[5].source += '\nif appareil.type == "cpu":\n    torch.set_num_threads(2)\nprint("Threads PyTorch :", torch.get_num_threads())'
for i,name in {48:'courbes_apprentissage',52:'taux_apprentissage',57:'matrice_confusion',64:'comparaison_f1',73:'lecture_mot_par_mot'}.items():
    nb.cells[i].source=nb.cells[i].source.replace('plt.show()', f'plt.savefig("resultats/{name}.png", dpi=160, bbox_inches="tight"); plt.show()')
nb.cells[70].source=nb.cells[70].source.replace('analyse\n', 'analyse\n') + '\nanalyse.to_csv("resultats/cas_difficiles.csv", index=False)\nanalyse'
nb.cells.append(nbformat.v4.new_code_cell('''# Sauvegarde des valeurs nécessaires à la traçabilité du compte rendu.
import json
with open("resultats/mesures.json", "w", encoding="utf-8") as f:
    json.dump({"epoques": N_EPOQUES, "historique": hist, "cv": f1_cv.tolist(),
               "graines": f1_graines, "matrice": mc.tolist(), "vocabulaire": V,
               "scores": ligne_lstm, "parametres": nb_params_main,
               "cas_corrects": {c: int((analyse[c] == analyse["vraie"]).sum()) for c in colonnes}},
              f, ensure_ascii=False, indent=2)
print("Mesures enregistrées dans resultats/mesures.json")'''))
assert not any('# À COMPLÉTER' in c.source and '...' in c.source for c in nb.cells if c.cell_type=='code')
nbformat.write(nb, ROOT / 'TP10_complete.ipynb')
print('Données reconstituées et notebook préparé.')
