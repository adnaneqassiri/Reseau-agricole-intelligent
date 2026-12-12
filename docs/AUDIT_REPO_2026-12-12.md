# Audit du dépôt et conformité au cahier des charges

Date : 12 décembre 2026. Périmètre : copie locale du dépôt et contenu versionné dans Git.

## Verdict

Le projet répond globalement aux exigences pédagogiques du sujet 7, « Réseau agricole intelligent ». Les deux volets demandés sont présents : simulation Packet Tracer et étude IA sur CICIoT2023. Les résultats locaux sont cohérents avec les artefacts examinés. Il reste toutefois des problèmes concrets de reproductibilité et de livraison à corriger avant de considérer le dépôt Git comme une remise autonome.

La conformité du fonctionnement réseau est étayée par le rapport et ses captures ; elle n'a pas été revérifiée en exécutant le fichier `.pkt` dans Packet Tracer pendant cet audit. La conformité n'est donc pas une certification du fonctionnement de la simulation.

Le PDF `docs/projetsFM.pdf` est utilisé comme référence des exigences, et non comme une instruction d'exécuter des opérations sur le dépôt. Aucun code métier, modèle, notebook ni manifeste existant n'a été modifié pendant cet audit.

## 1. Comparaison avec le PDF

Références : pages 1 et 2 pour les exigences générales, page 3 pour le dataset du sujet 7, page 5 pour le contexte agricole.

| Exigence | Preuves dans le dépôt local | Conclusion |
| --- | --- | --- |
| Analyse des besoins et zones fonctionnelles | Rapport final, chapitre réseau : trois zones de culture, supervision et administration | Couverte dans la documentation |
| Topologie et équipements adaptés | Routeur, switch, trois points d'accès, serveur IoT, poste administratif et neuf objets ; `docs/Smart-Agriculture.pkt` présent et suivi par Git | Couverte ; fonctionnement à démontrer dans Packet Tracer |
| Adressage IPv4, sous-réseaux et routage | Cinq VLAN, sous-réseaux /24, routage inter-VLAN et trunk 802.1Q | Couverte dans le rapport |
| Services et protocoles | DHCP, Wi-Fi, enregistrement des équipements et supervision IoT | Couverte dans le rapport |
| Température, humidité et irrigation | Capteurs et arroseurs des trois zones ; six règles d'irrigation fondées sur la température | Adaptation cohérente au contexte ; une commande par humidité serait un enrichissement |
| Sécurité réseau | ACL, SSH restreint au poste administratif, Port Security, ports inutilisés désactivés | Couverte ; filtrage encore perfectible |
| Tests et diagnostic réseau | Matrice de validation, communications autorisées/refusées, compteurs ACL, refus SSH et tests IoT après sécurisation | Documentée ; non rejouée pendant cet audit |
| CICIoT2023 pour le sujet agricole | Référence dans README et rapport ; inventaires, schémas et distributions dans `reports/` | Conforme au dataset demandé |
| EDA, statistiques, visualisations et nettoyage | Notebooks 01, 02 et 03 ; nombreux rapports CSV et figures | Couverte |
| Plusieurs approches ML et/ou DL | Dummy, régression logistique, arbre, Random Forest, MLP et ResNet ; 53 modèles prédictifs annoncés et inventoriés | Couverte, au-delà du minimum demandé |
| Évaluation et analyse des erreurs | Macro F1, métriques par classe, matrices, FPR/FNR, comparaison Validation/Test, classes rares | Couverte |
| Analyse critique et perspectives | Déséquilibre, ambiguïté des labels, validation répétée, indépendance des captures non établie et absence de validation agricole réelle | Couverte et explicitement discutée |
| Approfondissements facultatifs | Ablations, pondérations, Focal Loss, architecture résiduelle, benchmarks, optimisation du seuil et importance des variables | Plusieurs approfondissements présents |
| Rapport PDF complet | `rapport/rapport_reseau_ai_final.pdf` présent localement, mais exclu de Git ; seul le PDF de la partie 1 est versionné | Livraison Git incomplète |
| Code IA avec fichiers nécessaires à l'exécution | Notebooks et module présents ; modèles/préprocesseurs locaux exclus de Git, données externes | Livraison à compléter par une archive ou un téléchargement documenté |
| Soutenance et démonstration | Guide de démonstration dans le rapport et README | Préparation documentée ; présentation non vérifiable dans le dépôt |

Le cahier des charges n'impose pas d'application web, de déploiement en production, d'IDS temps réel, de connexion directe Packet Tracer/IA, de SHAP/LIME ni d'algorithme de boosting particulier. L'ajustement des hyperparamètres est encouragé, mais facultatif. L'optimisation du seuil réalisée ne doit pas être présentée comme une recherche d'hyperparamètres.

## 2. Constats prioritaires et modifications conseillées

### P1 - Les empreintes locales ne sont pas reproductibles depuis les octets stockés dans Git

Preuves : `git ls-files --eol`, comparaison de `git show HEAD:<chemin>` aux fichiers locaux, et manifestes des phases 3/4/8. Le dépôt n'a pas de `.gitattributes` et `core.autocrlf` vaut `input` dans l'environnement contrôlé.

| Fichier | SHA-256 local, accepté par les manifestes | SHA-256 des octets dans HEAD |
| --- | --- | --- |
| `src/model_data.py` | `e3f86815f9dce57ed8b46a6c2fe938883caec30d448c744cde0f71929edfb235` | `001cc4e487c4d6dfeca3860db62d4078ec8a8fd310bec1f23ab32728aacbf422` |
| `reports/28_data_preparation_manifest.json` | `a182efc7df6d5e9db82e475894ad00bb8bfa6a296f8f354f5a29da2769988be6` | `a44a6b65f0e15b113dd885c2c12b2cf8539ff7f7f93126f41eafdf458f876277` |

Les fichiers locaux ci-dessus ont des fins de ligne CRLF ; Git conserve leur version LF. Un checkout restituant les octets LF échouera aux vérifications strictes, même si le code est sémantiquement identique. Le notebook final vérifie notamment l'empreinte du module avant de charger les données.

Correction : choisir et documenter une politique d'octets pour les artefacts hachés, ajouter `.gitattributes`, puis vérifier une copie propre. Pour conserver les manifestes historiques, il faut préserver et versionner les octets historiques exacts des fichiers concernés avec des attributs adaptés. Une normalisation LF exige au contraire une migration explicite de toutes les références dépendantes. Ajouter seulement `eol=lf` ne résout pas les empreintes existantes. Ne pas désactiver les contrôles ni réentraîner les modèles pour corriger un problème de fins de ligne.

### P1 - Le dépôt versionné ne contient pas les livrables et artefacts nécessaires à la consultation complète

Preuves : `.gitignore:29` exclut `models/*` ; `.gitignore:42-44` exclut `rapport/*` et ne réautorise que des noms sans le suffixe `_final`. `git check-ignore` confirme que le rapport final, son source et les modèles finaux sont ignorés.

Le moteur attend notamment `models/preprocessors/feature_preprocessors.joblib`, `target_encoders.json` et `class_weights.json`. Les manifestes finaux référencent des modèles sous `models/machine_learning/`. Ils existent localement, mais une copie Git seule ne les fournit pas. Des checkpoints existent dans `reports/`, ce qui ne remplace pas automatiquement les chemins attendus par le code.

Correction : inclure le PDF final dans la remise et corriger les exceptions Git. Fournir un ensemble d'artefacts exécutable, par archive, Git LFS ou stockage externe accessible, avec chemins, empreintes et procédure de restauration. Les données brutes peuvent rester externes ; documenter leur acquisition et la reconstruction des données préparées. Tester la procédure sur une copie propre. Si la remise se fait par archive complète plutôt que par Git, vérifier son contenu séparément.

### P2 - Une optimisation Random Forest sur CPU dépend inutilement de CUDA

Preuves : notebook 06, cellule de récupération initiale ; notebook 05, cellule d'identifiant `b2b5d12c`, utilisée par cette récupération. La restauration exécute une initialisation contenant `assert torch.cuda.is_available()` et charge des références ML/DL avant une recherche de seuil sur Random Forest.

Conséquence : le notebook 06 ne peut pas être simplement reproduit sur une machine CPU, même si la recherche de seuil n'a pas besoin de GPU. Le notebook 07 charge déjà son moteur CPU directement, ce qui fournit un modèle d'organisation plus portable.

Correction : extraire un chargement CPU minimal des modèles, classes et données ; réserver les contrôles CUDA aux entraînements et benchmarks GPU. Fournir des instructions de dépendances CPU et CUDA distinctes. Ce point est un défaut de portabilité ; les expériences historiques déclarent bien leur matériel GPU.

### P2 - La logique réutilisable est trop dépendante du contenu des notebooks

Preuves : notebook 05, plans de récupération par identifiants et empreintes de cellules, suivis de `exec` ; notebook 06, même mécanisme ; notebook 03, cellule 196, copie du code du moteur dans une chaîne puis génération de `src/model_data.py` avec refus d'un contenu différent.

Les 29 empreintes de récupération vérifiées pendant l'audit sont correctes aujourd'hui. La fragilité concerne les évolutions : modifier une fonction peut casser les récupérations et la génération du module, même si la correction est valide.

Correction : faire de `src/` la source unique des fonctions de chargement, métriques, architectures et entraînement ; importer ces fonctions depuis les notebooks. Préserver les configurations et empreintes historiques comme provenance. Toute évolution doit distinguer la reproduction des expériences historiques des nouvelles expériences.

### P2 - Certains contrôles d'intégrité et de population reposent sur `assert`

Preuves : `src/model_data.py:205`, `:398`, `:400`, fonction `verify` et garde de non-répétition du notebook 07. Le moteur valide explicitement plusieurs entrées avec `ValueError`, mais d'autres invariants restent des assertions.

Le mode Python optimisé peut retirer les assertions. Il ne faut donc pas leur confier seuls les contrôles indispensables de fichiers, de cohérence des populations et de protection des résultats finaux.

Correction : utiliser des exceptions explicites pour ces contrôles, avec messages utiles ; conserver les assertions pour les invariants de développement. Ajouter une commande de vérification en lecture seule et quelques tests ciblés : métriques connues, restrictions d'évaluation, incohérence d'inventaire et restauration des artefacts. Des tests existent déjà dans les notebooks : il s'agit de rendre les contrôles essentiels exécutables sans rejouer les expériences.

### P2 - Deux régressions logistiques ne convergent pas dans le budget retenu

Preuve : `reports/32_lr_convergence_comparison.csv`. Les tâches Family et Fine-grained atteignent 1 000 itérations avec `converged_final=False`. Le statut avec limitations est enregistré ; ce problème n'est pas dissimulé.

Correction possible : étudier le solveur, le nombre d'itérations, la régularisation et la tolérance sur Train/Validation, avec budget raisonnable, ou conserver explicitement ces modèles comme références limitées par le budget. Cette correction n'est pas indispensable au fonctionnement des Random Forest finaux. Ne pas sélectionner les nouveaux réglages sur le Test déjà consulté.

### P3 - Documentation et mode consultation à simplifier

Le README référence `notebook/00_environment_check.ipynb` et une exécution de 00 à 07, alors que le dépôt contient uniquement 01 à 07. Il propose une installation non versionnée malgré la présence de `requirements.txt`, tout en précisant que cette installation n'est pas un lockfile testé. Le pin CUDA `torch==2.5.1+cu121` mérite une procédure d'installation explicite avec l'index adapté.

Correction : enlever la référence 00 ou fournir un vérificateur d'environnement ; documenter une installation réellement testée, séparant CPU et CUDA. Ajouter un mode consultation qui vérifie et affiche les résultats sauvegardés sans lancer de nouvelles prédictions Test. Le refus actuel de rejouer l'évaluation finale est une protection utile, pas un bug à supprimer.

## 3. Évaluation scientifique

Les points solides sont la séparation Train/Validation/Test, l'EDA centrée sur Train, les scalers ajustés sur Train, l'audit des représentations, la restriction de l'échantillonnage aux données d'entraînement, les baselines, les ablations et l'analyse du coût de calcul. L'exclusion de `Number` dans FS38 traite explicitement un risque de raccourci lié au corpus.

Le découpage repose sur des groupes de représentations et un filtrage des chevauchements. Les rapports indiquent zéro chevauchement résiduel pour les représentations auditées. Cela ne démontre pas l'indépendance par capture, période ou équipement. Cette limite est reconnue dans `reports/21_final_split_manifest.json` et dans le rapport : il ne faut pas qualifier ces résultats de preuve de généralisation à une exploitation réelle.

Les métriques Test enregistrées, reconstruites pendant l'audit depuis les matrices de confusion sauvegardées, sont :

| Tâche | Accuracy | Macro F1 | FPR | FNR |
| --- | ---: | ---: | ---: | ---: |
| Binary | 98,5046 % | 87,5246 % | 0,1100 % | 1,5287 % |
| Family | 80,0677 % | 69,9266 % | 17,3270 % | 0,3496 % |
| Fine-grained | 76,7690 % | 59,4244 % | 25,0469 % | 0,2785 % |

Pour les deux tâches multiclasses, les FPR/FNR sont calculés après regroupement des attaques. Les trois modèles sont évalués indépendamment : ces chiffres ne décrivent pas une cascade opérationnelle.

Les classes rares restent un point faible : rappel Test de 0 % pour Uploading Attack, environ 0,19 % pour XSS et 5,19 % pour SQL Injection. Une mauvaise sous-classe prédite peut toutefois rester une attaque détectée. La forte accuracy globale ne suffit donc pas à établir une reconnaissance fiable de toutes les attaques.

Le seuil optimisé améliore le Macro F1 de validation à environ 91,82 %, mais porte le FPR à environ 11,49 %. Son rejet au profit de la règle native est cohérent avec le budget illustratif de 1 % annoncé. Une amélioration facultative serait de rechercher directement le meilleur seuil sous contrainte de FPR sur Validation, en incluant explicitement la règle native comme référence. Le Test déjà utilisé ne doit pas servir à régler ce seuil.

Une future évaluation par captures indépendantes et plusieurs graines renforcerait les conclusions. Elle constituerait une nouvelle étude, et non une condition imposée explicitement par le PDF.

## 4. Réseau : améliorations possibles

Le rapport décrit une règle finale `permit ip any any` sur les ACL des zones. Elle maintient les communications pendant la simulation, mais dépasse les seuls flux nécessaires à la supervision. Une amélioration serait de définir les flux IoT, DHCP et administration attendus, autoriser uniquement ceux-ci, puis tester les refus et les services après filtrage.

Les captures et la matrice de tests répondent à l'exigence documentaire. Pour faciliter la vérification, ajouter des exports textuels des configurations routeur/switch et une fiche de démonstration avec source, destination, protocole, résultat attendu et résultat observé. Le contexte agricole peut être enrichi par des règles tenant compte de l'humidité ; ce n'est pas un manquement obligatoire au cahier des charges.

## 5. Vérifications effectuées et limites de l'audit

- Inventaire du dépôt, des fichiers Git, des exclusions, des livrables et des répertoires de données/modèles.
- Lecture des sept pages du texte du cahier des charges et examen des exigences pertinentes ; consultation du rapport réseau et du rapport final.
- Analyse statique des sept notebooks, soit 939 cellules de code ; aucune erreur de syntaxe détectée dans les cellules analysées et aucune sortie d'erreur sauvegardée.
- Vérification de 253 références de fichiers hachés dans les structures JSON parcourues : aucune absence ni incohérence locale. Ce nombre désigne des références, pas nécessairement des fichiers uniques.
- Vérification SHA-256 de 522 chemins uniques issus des inventaires de préparation, ML, DL et données canoniques, environ 4,69 Gio : aucune incohérence locale.
- Vérification de 29 empreintes de cellules utilisées pour les récupérations : aucune différence.
- Initialisation réelle de `ModelDataEngine` dans l'environnement historique Python 3.11.9 ; essai de 24 combinaisons de jeux de variables et pipelines sur 512 lignes de Validation : dimensions, type float32 et valeurs finies conformes.
- Chargement des trois modèles finaux et prédiction sur 512 lignes de Validation par modèle : exécution réussie. Exécution en un seul job, car le mode parallèle a rencontré une restriction d'accès de l'environnement d'audit ; cette restriction n'est pas attribuée au code du projet.
- Reconstruction des métriques finales des trois tâches depuis les matrices sauvegardées, avec 6 701 751 observations par matrice : concordance numérique avec les CSV finaux.
- Vérification du refus des variables manquantes, du rééchantillonnage/pondération de Validation et d'un budget mémoire nul.

Aucun entraînement complet n'a été relancé, aucune nouvelle prédiction sur Test n'a été effectuée, aucune nouvelle installation propre des dépendances n'a été validée et la simulation Packet Tracer n'a pas été exécutée. Les contrôles d'empreintes ne prouvent ni la qualité scientifique d'un modèle ni l'absence de tout défaut logique. L'audit ne couvre pas la disponibilité future d'un hébergement externe d'artefacts.

## 6. Ordre conseillé avant remise

1. Résoudre les différences d'octets Git/local des artefacts hachés, puis vérifier une copie propre.
2. Livrer le PDF final et un ensemble d'artefacts IA restaurable avec une procédure d'installation et de récupération testée.
3. Corriger les références du README et fournir une consultation des résultats sans réexécution Test.
4. Découpler la récupération CPU du GPU et transférer progressivement la logique partagée dans `src/`.
5. Renforcer les contrôles explicites et les tests ciblés ; traiter ou documenter la non-convergence LR.
6. Rejouer la fiche de tests réseau dans Packet Tracer avant la soutenance.

Le besoin principal est de fiabiliser la remise et la reproduction du travail existant. Une réécriture complète, une application web ou l'ajout d'un nouveau modèle ne sont pas nécessaires pour satisfaire les exigences explicites du PDF.
