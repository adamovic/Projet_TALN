# Préparer la présentation du TP10

## Fil conducteur

1. Présenter le problème : classer 500 avis de restaurants en positifs ou négatifs, en comparant un modèle séquentiel aux approches du TP8.
2. Expliquer le découpage stratifié : 350 avis de train, dont 280 pour l'apprentissage et 70 pour la validation, puis 150 pour le test. Le vocabulaire de 339 entrées est construit sur le train ; il comprend `<pad>` et `<unk>`.
3. Suivre un avis : minuscules et découpage en mots, indices, troncature à 20 et remplissage à gauche, embedding de dimension 16, LSTM de taille cachée 32, puis deux scores linéaires.
4. Décrire une mise à jour : remise à zéro des gradients, passe avant et entropie croisée, rétropropagation puis mise à jour Adam. Une époque sur 350 avis utilise 11 lots de 32 au maximum et 11 mises à jour.
5. Justifier quatre époques par le minimum de perte de validation à 0,357. La perte de train continue à baisser ensuite tandis que la perte de validation remonte : indice de surapprentissage.
6. Annoncer les résultats : exactitude 0,840 et F1 macro 0,839 sur le test ; F1 macro en CV 0,852 ± 0,022. La matrice (vrai pos/neg en lignes, prédit pos/neg en colonnes) est [[58, 17], [7, 68]].
7. Comparer prudemment aux scores TP8 fournis : NB TF-IDF et régression logistique atteignent respectivement 0,907 et 0,900 de F1 sur le test. Le LSTM n'est pas automatiquement supérieur sur un petit corpus.

## Questions possibles

- **Pourquoi `<unk>` ?** Pour les mots absents du vocabulaire d'entraînement. Ils partagent un même indice ; cette perte d'information est pénalisante pour les graphies rares en darija.
- **Pourquoi du padding au début ?** Le LSTM unidirectionnel finit alors sur le dernier mot de l'avis ; un embedding nul en fin ne fige pas nécessairement sa mémoire.
- **Pourquoi pas de softmax avant la perte ?** `cross_entropy` attend des scores bruts et effectue la normalisation nécessaire de façon stable.
- **Que signifie macro ?** On calcule la métrique pour chaque classe puis on en prend la moyenne non pondérée.
- **Pourquoi une validation ?** Pour choisir les hyperparamètres sans utiliser les étiquettes du test. Ici, le vocabulaire a toutefois été construit avant la séparation interne, conformément à l'énoncé ; une séparation plus stricte le limiterait au sous-train.
- **Quelle différence entre LSTM et GRU ?** Le GRU a trois groupes de transformations contre quatre pour le LSTM et moins de paramètres ici. Le BiLSTM lit dans deux directions.
- **Les résultats sont-ils absolument reproductibles ?** Les graines sont fixées, mais les versions et le matériel peuvent introduire des écarts. Les CSV ont été reconstitués depuis les PDF et les contrôles ne prouvent pas leur identité caractère par caractère avec les originaux.
- **Pourquoi parler de limite du test ?** L'énoncé réutilise le même jeu de test pour les cinq graines et les variantes : ces analyses sont exploratoires. Sélectionner un modèle sur ces résultats rendrait le test impropre à une évaluation finale indépendante.

Les figures sont de vraies sorties de l'exécution ; ce ne sont pas des captures d'écran de l'interface. Le fichier `resultats/TP10_execute.html` permet de consulter toutes les cellules et leurs sorties.
