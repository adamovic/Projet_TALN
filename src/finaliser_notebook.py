"""Insère les réponses fondées sur l'exécution et exporte une copie lisible."""
from pathlib import Path
import nbformat
from nbconvert import HTMLExporter
root=Path(__file__).resolve().parent.parent
p=root/'TP10_complete.ipynb'
n=nbformat.read(p,4)
answers={
27:"350 = 10 × 32 + 30 : il y a 11 lots, dont un dernier de 30 avis. Sur 30 époques cela fait 330 mises à jour, pour un apprentissage sur les 350 avis. Le sous-train de 280 avis utilisé ensuite comporte quant à lui 9 lots par époque.",
40:"Pour une prédiction uniforme à deux classes, l'entropie croisée vaut −ln(0,5) ≈ 0,693. Sans zero_grad(), PyTorch accumule les gradients des lots successifs ; les mises à jour ne correspondent plus au gradient du seul lot courant et peuvent devenir instables.",
50:"La perte du sous-train descend de 0,538 à presque zéro ; la perte de validation atteint son minimum 0,357 à l'époque 4 (exactitude 0,857), puis augmente globalement. La divergence apparaît après l'époque 4, signe de surapprentissage. Nous retenons donc 4 époques, choisies sur la validation avant l'évaluation finale.",
54:"Avec 0,001 l'apprentissage est lent (meilleure exactitude 0,843 à l'époque 26). Avec 0,01 il progresse rapidement (0,857 à l'époque 4). Ici 0,1 atteint 0,886 à l'époque 7, mais un taux élevé peut rendre les mises à jour instables ; 1,0 finit avec une perte de 0,964 et n'atteint que 0,814 au mieux. Comme dans la descente de gradient du cours, un pas trop petit ralentit la convergence ; trop grand, il peut dépasser le minimum ou osciller. On conserve 0,01 fixé dans le protocole demandé.",
68:"Le LSTM obtient 0,839 sur le test et 0,852 ± 0,022 en CV : il dépasse les deux approches lexicales mais reste sous NB TF-IDF (0,907 et 0,938) et la régression logistique TF-IDF (0,900 et 0,940), chiffres provenant du tableau TP8 fourni. Les cinq graines donnent 0,846 ± 0,017 sur le test, montrant une sensibilité à l'initialisation et au mélange. Le petit corpus limite l'apprentissage de 11 890 paramètres et les indices lexicaux discriminants sont souvent suffisants pour TF-IDF ; l'incertitude due aux 150 exemples et les différences de protocole limitent la généralisation de ce classement.",
75:"Sur ces 12 cas, le LSTM réussit 6 contre 5 pour lexical v2 et 7 pour chacun des deux modèles TF-IDF. Ce petit échantillon ne démontre pas une supériorité générale. Le premier contraste passe de 0,69 après « rapide » à 0,24 après « mais » puis à presque zéro après « froid » ; pour la négation positive, P(pos) tombe presque à zéro après « pas » et « froid », signe que la négation n'est pas correctement comprise dans cet exemple. Les observations sont descriptives, pas des explications causales ; le classifieur n'a été entraîné que sur des séquences complètes. La darija contient des graphies et mots peu fréquents ou inconnus, remplacés par <unk>, ce qui limite la représentation.",
81:"Sur ce test exploratoire avec L=50 et trois graines, le remplissage au début atteint 0,849 ± 0,003 et le remplissage en fin 0,333 ± 0,000. Avec les zéros en fin, le dernier état est calculé après de nombreux pas de remplissage et peut perdre l'information de l'avis ; un vecteur d'embedding nul ne fige pas automatiquement l'état du LSTM. Ces résultats réutilisent le jeu de test et ne constituent pas une nouvelle estimation indépendante.",
85:"Le LSTM compte 11 890 paramètres, le GRU 10 290 et le BiLSTM 18 354. Le GRU possède trois groupes de transformations récurrentes au lieu de quatre pour le LSTM ; le BiLSTM combine deux directions et une sortie plus large. Les F1 moyens sur trois graines sont respectivement 0,837 ± 0,014, 0,851 ± 0,019 et 0,835 ± 0,006 : les écarts sont modestes au regard de la variabilité observée ; cet essai ne suffit pas à établir une supériorité nette. La comparaison utilise plusieurs fois le même test."
}
for i,a in answers.items(): n.cells[i].source='✍️ **Votre réponse :**\n\n'+a
nbformat.write(n,p)
body,_=HTMLExporter().from_notebook_node(n)
(root/'resultats'/'TP10_execute.html').write_text(body,encoding='utf-8')
print('Réponses et export HTML enregistrés.')
