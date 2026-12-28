# GestBiblio

## Emprunts

Un emprunt contient : `id_livre`, `id_membre`, `date_emprunt`,
`date_retour_prevue` et `date_retour` (vide tant que le livre n'est pas rendu).

- Un emprunt dure 14 jours.
- Il faut qu'un exemplaire soit disponible.
- Seul le membre qui a un emprunt en cours sur ce livre peut le rendre.