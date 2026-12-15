# Gestion des Appareils — Manuel d'utilisation

Version : v3.2.1 · 2026-12-15

Ce manuel décrit l'installation et l'utilisation de la Gestion des Appareils et répond aux questions les plus fréquentes du forum. Vous débutez ? Commencez par le premier chapitre et le démarrage rapide. Si vous connaissez une version antérieure, allez directement au chapitre qui vous pose question.

---

## Sommaire

1. [À quoi sert la Gestion des Appareils](#à-quoi-sert-la-gestion-des-appareils)
2. [Installation, mise à jour, désinstallation](#installation-mise-à-jour-désinstallation)
3. [Free et Pro](#free-et-pro)
4. [Démarrage rapide en 5 étapes](#démarrage-rapide-en-5-étapes)
5. [Enregistrer des appareils](#enregistrer-des-appareils)
6. [Documenter les installations de la maison sans Home Assistant](#documenter-les-installations-de-la-maison-sans-home-assistant)
7. [Import depuis Home Assistant](#import-depuis-home-assistant)
8. [Intégration Home Assistant (MQTT-Discovery)](#intégration-home-assistant-mqtt-discovery)
9. [Appareils multicanaux (parent-enfant)](#appareils-multicanaux-parent-enfant)
10. [Fusionner les appareils en double](#fusionner-les-appareils-en-double)
11. [Documentation d'assurance & succession — les workflows types](#documentation-dassurance--succession--les-workflows-types)
12. [Importer Excel](#importer-excel)
13. [Filtres, recherche et tri](#filtres-recherche-et-tri)
14. [État de suivi : vérifié, à surveiller, informations manquantes](#état-de-suivi--vérifié-à-surveiller-informations-manquantes)
15. [Corbeille & instantanés de la base de données](#corbeille--instantanés-de-la-base-de-données)
16. [Questions fréquentes (FAQ)](#questions-fréquentes-faq)
17. [Résolution des problèmes](#résolution-des-problèmes)
18. [Protection des données et mentions légales](#protection-des-données-et-mentions-légales)
19. [Support et contact](#support-et-contact)

---

## À quoi sert la Gestion des Appareils

Une maison connectée grandit : routeurs, capteurs, prises, caméras, thermostats, passerelles. Où se trouve le numéro de série du répéteur, quand le thermostat a-t-il été acheté, la garantie court-elle encore, quel interrupteur est ponté ? La Gestion des Appareils est un inventaire consultable de tous les appareils de la maison — directement dans Home Assistant.

Usages typiques :

- **Assurance** — inventaire avec numéros de série, dates d'achat, photos et justificatifs ; en cas de sinistre, tout est à portée de main.
- **Garantie** — date d'achat et fin de garantie pour chaque appareil.
- **Maintenance** — firmware, adresse IP et MAC, réseau et intégration en un coup d'œil.
- **Remise, démontage, succession** — la liste pour les proches, l'électricien ou l'acheteur : ce qui fonctionne sans Home Assistant, quels interrupteurs sont pontés, où se trouvent les documents.
- **Location et fiscalité** — documenter l'équipement de logements loués ou les appareils à usage professionnel.

L'application fonctionne comme module complémentaire Home Assistant avec sa propre base de données. Elle s'utilise sur smartphone, tablette et PC et fonctionne aussi sans connexion ; les modifications sont synchronisées dès que la connexion est rétablie.

![Page d'accueil avec aperçu par type, réseau, alimentation et garantie (interface en allemand)](screenshots/de_dashboard.png)

---

## Installation, mise à jour, désinstallation

**Prérequis :** Home Assistant OS ou Supervised (l'entrée de menu *Applications*, anciennement *Modules complémentaires*, doit être présente), architecture amd64, aarch64 (p. ex. Raspberry Pi 4/5) ou armv7, un navigateur à jour. La caméra et le scanner de codes-barres nécessitent une connexion chiffrée (HTTPS), voir [Caméra et scanner](#caméra-et-scanner).

**Installer :**

1. Dans Home Assistant, **Paramètres → Applications** (dans les versions antérieures **Modules complémentaires**) → en bas à droite **Installer une application**. Le **Magasin d'applications** s'ouvre.
2. En haut à droite, le menu à trois points → **Dépôts**.
3. Collez `https://github.com/DerRegner-DE/ha-device-inventory`, cliquez sur **Ajouter**, fermez la boîte de dialogue.
4. Dans le magasin d'applications, recherchez **Geraeteverwaltung** (rechargez la page si nécessaire) → **Installer**.
5. **Démarrer**, activez **Afficher dans la barre latérale**, **Ouvrir l'interface utilisateur web**.

**Mettre à jour :** Home Assistant signale une mise à jour disponible sous *Paramètres → Applications → Geräteverwaltung* (et dans les notifications). Cliquez sur **Mettre à jour** ; laisser *Créer une sauvegarde avant de mettre à jour* activé est recommandé, car les mises à jour peuvent étendre la base de données. Vous pouvez aussi activer *Mise à jour automatique*. Les nouveautés figurent dans le journal des modifications (Changelog) du module complémentaire. Après une mise à jour, consultez la section « Après la mise à jour » du démarrage rapide.

**Désinstaller :** *Paramètres → Applications → Geräteverwaltung → Désinstaller*. Home Assistant supprime alors le répertoire de données du module complémentaire avec la base de données, les photos et la licence. Sauvegardez avant : *Paramètres → Exporter les Données* (JSON ; Excel et PDF avec Pro) ou une sauvegarde Home Assistant qui inclut le module complémentaire.

---

## Free et Pro

Les fonctions de base sont gratuites ; les fonctions avancées sont débloquées par une clé de licence achetée une seule fois (**9,99 €**, sans abonnement).

| | Free | Pro |
|---|:---:|:---:|
| Enregistrer des appareils à la main, toutes les sections de base du formulaire | jusqu'à 50 | illimités |
| Langues | anglais | allemand, anglais, espagnol, français, russe |
| Tableau de bord, recherche, filtres, tri, « Parents uniquement », mode hors ligne, barre latérale, mode sombre | ✓ | ✓ |
| État de suivi : marquer « vérifié » et « à surveiller », filtrer, aperçu des informations manquantes ; liste regroupée par pièce (depuis 3.2.0) | ✓ | ✓ |
| Catégories personnalisées, export JSON | ✓ | ✓ |
| Fusionner les appareils en double, nettoyer les auto-imports | ✓ | ✓ |
| Corbeille, instantanés de la base de données, historique des modifications | ✓ | ✓ |
| Désactiver MQTT, « Nettoyer les entrées orphelines », « Supprimer toutes les entrées MQTT » | ✓ | ✓ |
| Consulter les photos, photos d'installation, documents et informations de remise existants | ✓ | ✓ |
| Import HA, recatégoriser les appareils | — | ✓ |
| Numéro d'inventaire propre avec « Prochain numéro libre » et « Ensemble de biens » (sans Pro : numérotation continue standard, les numéros existants restent visibles) | — | ✓ |
| Export PDF et Excel avec modèles, ordre et images dans le PDF ; importer Excel | — | ✓ |
| Caméra, scanner QR/codes-barres, photo de l'appareil | — | ✓ |
| Téléverser, lier et supprimer des documents | — | ✓ |
| Ajouter et supprimer des photos d'installation | — | ✓ |
| Modifier les champs de remise (« Fonctionne sans Home Assistant ? », « Interrupteur mural ponté ? », « Lien externe ») | — | ✓ |
| Modifier « Installation fixe ? » et filtrer ; prérempli par l'import HA (depuis 3.2.0) | — | ✓ |
| Édition en masse (*Sélectionner*) | — | ✓ |
| Activer MQTT, « Tester la connexion MQTT », « Synchroniser tous les appareils maintenant » (et donc les capteurs dans HA et le lien *Visiter*) | — | ✓ |

Ce qui est déjà saisi reste visible sans licence, et MQTT peut être désactivé et nettoyé à tout moment. Ainsi, aucun résidu ne subsiste si Pro n'est plus actif.

Sans licence, les boutons Pro sont grisés, portent la mention « (Pro) » et ne réagissent ni au clic ni au survol. Dans les Paramètres, depuis 3.1.1, ils sont suivis de la remarque « Fonction Pro – saisissez la clé de licence sous Paramètres → Licence. » avec le lien **Acheter Pro – 9,99 €**.

**Acheter :** dans l'application, sous *Paramètres → Licence*, via **Acheter Pro**, ou via le lien dans le README du dépôt GitHub. Le paiement se fait par carte, Apple Pay ou Google Pay. La clé s'affiche juste après le paiement et arrive en plus par e-mail. Une clé est valable pour trois installations au maximum et n'expire pas.

**Activer :** *Paramètres → Licence*, saisissez la clé dans le champ *Clé de licence*, cliquez sur **Activer**. Les fonctions Pro sont immédiatement disponibles. Depuis 3.2.0, le module complémentaire vérifie la clé lui-même, sans Internet ; les clés achetées auparavant restent valables sans changement. Lors de la saisie, le module contacte une fois notre service de licences afin de compter les trois installations — s'il est injoignable, Pro est activé quand même.

Si vous ne recevez pas d'e-mail après l'achat : vérifiez le dossier spam, sinon écrivez à support@derregner.info.

---

## Démarrage rapide en 5 étapes

1. **Installer le module complémentaire** comme décrit dans [Installation, mise à jour, désinstallation](#installation-mise-à-jour-désinstallation). Après l'installation, la Gestion des Appareils apparaît comme entrée dans la barre latérale de HA.
2. **Activer la licence Pro** sous *Paramètres → Licence*. Sans licence, vous pouvez gérer à la main jusqu'à 50 appareils, l'interface est alors en anglais. Sont Pro, entre autres, l'import HA, les autres langues, l'export PDF/Excel, MQTT, la caméra, le scanner, les documents, les photos d'installation, les champs de remise et l'édition en masse — la liste complète figure sous [Free et Pro](#free-et-pro).
3. **Importer les appareils HA** (Pro) sous *Paramètres → Import Home Assistant → Importer appareils HA*. Pour les grandes installations (300+), l'import peut durer une minute ; il s'exécute en arrière-plan avec un indicateur de progression. Sont repris : nom, fabricant, modèle, firmware, pièce et étage, intégration, réseau et — depuis 3.1.0 — numéro de série, adresse MAC et alimentation (pile/batterie), dans la mesure où Home Assistant les connaît. Un nouvel import ne crée pas de doublons et, pour les appareils existants, ne complète le numéro de série et la MAC que dans les champs vides. Tant qu'aucun appareil n'est saisi, le tableau de bord et la liste des appareils proposent le bouton **Importer depuis Home Assistant** à côté de **Ajouter le premier appareil** ; il mène directement à cette section (depuis 3.1.1). Depuis 3.2.0, le bouton affiche d'abord un aperçu des nouveaux appareils, dans lequel vous choisissez ; voir [Import depuis Home Assistant](#import-depuis-home-assistant).
4. **Facultatif : activer MQTT-Discovery** (Pro) sous *Paramètres → Intégration Home Assistant → Publier les appareils dans HA* — le chapitre [Intégration Home Assistant](#intégration-home-assistant-mqtt-discovery) explique si c'est utile.
5. **Compléter les premiers appareils** : touchez un appareil dans la liste, puis *Modifier*, et saisissez au moins *Date d'Achat* et *Garantie jusqu'au*, et le prix d'achat sous *Remarques*. Avec Pro, ajoutez une photo et des photos d'installation et téléversez les justificatifs comme documents — prêt pour la documentation d'assurance.

![Paramètres avec langue, import Home Assistant et catégories (interface en allemand)](screenshots/de_einstellungen.png)

### Après la mise à jour vers 3.2.0

1. **Ouvrez l'application une fois dans chaque navigateur où vous avez coché des appareils comme vérifiés.** Jusqu'à 3.1.1, la coche verte n'était enregistrée que dans ce navigateur. À la première ouverture, l'application transfère une seule fois les coches existantes vers le serveur ; elles valent ensuite sur tous les appareils.
2. *Paramètres → Recatégoriser les appareils → Aperçu et sélection* (Pro) — complète « Installation fixe » pour les appareils importés (voir le chapitre « Remise à une autre personne »). Consultez l'aperçu, décochez les erreurs, appliquez.
3. **Si vous utilisiez la modification groupée** (*Sélectionner → Changer le type* ou *Changer l'intégration*) : jusqu'à 3.1.1, ces modifications n'arrivaient pas au serveur et n'existaient que dans le navigateur — l'export et les autres appareils affichaient toujours l'ancien état. *Paramètres → Vider le cache* montre ce que contient le serveur ; répétez la modification groupée si nécessaire.

### Après la mise à jour vers 3.1.0

Une seule fois, dans cet ordre :

1. *Paramètres → Import Home Assistant → Importer appareils HA* (Pro) — complète le numéro de série et la MAC des appareils existants et supprime les rattachements erronés à un routeur (voir [Appareils multicanaux](#appareils-multicanaux-parent-enfant)).
2. *Paramètres → Doublons possibles* — vérifier et fusionner les appareils en double (voir [Appareils en double](#fusionner-les-appareils-en-double)).
3. *Paramètres → Recatégoriser les appareils → Aperçu et sélection* (Pro) — depuis 3.1.0, l'aperçu affiche nettement plus de propositions qu'avant, car la détection voit pour la première fois les classes d'appareils de Home Assistant. L'alimentation est également complétée. Consultez d'abord l'aperçu, décochez certaines lignes, puis appliquez. Tout peut être annulé via les instantanés et l'historique de l'appareil.

---

## Enregistrer des appareils

Ajoutez de nouveaux appareils via **Ajouter** dans la barre inférieure, modifiez les appareils existants via la page de détail → **Modifier**. Seuls *Type d'appareil* et *Désignation* sont obligatoires. Le formulaire est divisé en sections repliables :

| Section | Champs |
|---|---|
| Données de base | Type d'appareil, Désignation, Numéro d'inventaire avec le bouton « Prochain numéro libre » et la case « Ensemble de biens », Modèle, Fabricant, Firmware |
| Emplacement | Zone issue de Home Assistant (l'étage en découle) |
| Réseau & Alimentation | Réseau, Alimentation, Adresse IP, Adresse MAC |
| Détails | Numéro de Série, AIN / N° Article, Date d'Achat, Garantie jusqu'au |
| Home Assistant | Intégration, Entity ID, Device ID |
| Notes | Fonction, Remarques, « Fonctionne sans Home Assistant ? », « Interrupteur mural ponté ? », « Installation fixe ? » (depuis 3.2.0), Lien externe (modification des quatre derniers : Pro) |

En mode modification, les sections **Photos d'installation** (Pro ; avec légende, p. ex. « derrière le cache en haut à gauche ») et **Documents** (Pro ; facture, notice — sous forme de fichier ou de lien) s'ajoutent en dessous. Une photo de l'appareil (Pro) peut être prise en haut du formulaire via l'icône de caméra ou sélectionnée comme fichier. Sans Pro, les photos, documents et informations de remise existants restent visibles ; le formulaire affiche alors la mention « La modification des champs de remise est une fonction Pro. Les données existantes restent visibles. » ou « Ajouter ou supprimer des photos d’installation est une fonction Pro. » Chaque modification est enregistrée dans l'*Historique des modifications* de la page de détail et peut y être annulée individuellement.

**Intégration** est un champ libre : la liste de suggestions contient les intégrations courantes et toutes celles présentes dans votre inventaire ; vous pouvez saisir toute autre valeur.

**Valeurs de sélection :**

- *Réseau :* WiFi, LAN, Zigbee, Z-Wave, Bluetooth, Thread/Matter, DECT, CPL, HomeMatic RF, KNX, Modbus, 1-Wire, RS-232, EnOcean, USB
- *Alimentation :* Adaptateur, 230V, Pile, Batterie, USB, PoE, Solaire, Haute Tension
- *Types d'appareils (32) :* Routeur, Répéteur, CPL, Répéteur DECT, Prise, Interrupteur, Ampoule, Actionneur/Relais, Interrupteur/Bouton, Volet roulant, Thermostat, Contrôleur/Passerelle, Caméra, Sonnette, Carillon, Serrure, Système d'Alarme, Assistant Vocal, Smart TV, Streaming, Écran/Dashboard, Tablette, Enceinte, Électroménager, Robot Tondeuse, Arrosage, Ventilateur, Télécommande, Imprimante, Capteur, Smartphone, Autre

Vous créez vos propres types d'appareils sous *Paramètres → Gérer les catégories* ; ils apparaissent ensuite dans toutes les listes de sélection, dans l'édition en masse (Pro) et comme onglets de filtre.

![Formulaire « Nouvel appareil » (interface en allemand)](screenshots/de_formular.png)

### Numéro d'inventaire et ensemble de biens

*Nouveau dans 3.2.0, Pro.* Sans Pro, la numérotation continue standard reste en place ; les numéros déjà saisis restent visibles mais ne peuvent pas être modifiés. Si vous avez déjà étiqueté vos appareils avec vos propres numéros (étiqueteuse, autocollants d'inventaire), saisissez ce numéro dans le champ **Numéro d'inventaire** des Données de base. Inutile de tout réétiqueter.

- Le numéro est libre et reste exactement tel que saisi : **les zéros en tête sont conservés** (« 0001 » reste « 0001 ») ; lettres et tirets sont autorisés (« A-01 »).
- **Prochain numéro libre** (*nouveau dans la 3.2.1*) : le bouton à côté du champ saisit le numéro attribué le plus élevé plus un et conserve le nombre de chiffres (« 0041 » → « 0042 »). S’il y a du texte devant, il poursuit les chiffres de la fin (« EDV-2024-00017 » → « EDV-2024-00018 »). Si vous utilisez plusieurs séries, saisissez d’abord le début (p. ex. « EDV- ») ; si le champ est vide, c’est la série comptant le plus d’appareils qui s’applique. L’application ne comble pas les trous et ne repropose pas les numéros des appareils qui sont dans la corbeille.
- Chaque numéro ne peut être attribué **qu'une seule fois**. S'il est déjà pris, le formulaire n'enregistre pas et indique l'appareil qui le porte déjà. Majuscules/minuscules et espaces en début ou fin ne comptent pas (« a-01 » et « A-01 » sont le même numéro). Les appareils dans la corbeille ne sont pas pris en compte.
- **Exception : ensemble de biens.** Si plusieurs appareils forment ensemble un bien inventorié (p. ex. un PC avec écran et clavier), ils peuvent porter le même numéro. Cochez pour cela **« Ensemble de biens »** sur **chacun** de ces appareils. S'il manque sur l'un d'eux, le numéro est considéré comme doublon.
- Dans la liste des appareils, le numéro apparaît devant le nom ; la liste peut être triée selon ce numéro.
- Le numéro et la case peuvent être modifiés ou vidés à tout moment. Chaque modification figure dans l'historique et peut y être annulée.
- Si un numéro est malgré tout attribué en double (p. ex. par un import Excel ou un appareil restauré depuis la corbeille), la page de détail affiche un avertissement jaune avec les appareils concernés.
- L'import depuis Home Assistant n'écrase jamais le numéro d'inventaire. Dans l'export (PDF/Excel), le numéro d'inventaire figure juste après le numéro courant dans les quatre modèles et dans la liste standard ; la colonne *Ensemble de biens* peut être ajoutée. Dans le PDF, le numéro n'est jamais tronqué. La colonne est toujours présente, même si aucun appareil ne porte encore de numéro d'inventaire ; dans Excel, vous pouvez y saisir les numéros et les réimporter.

![Modification d'un appareil avec numéro d'inventaire, bouton « Prochain numéro libre » et case « ensemble de biens » (interface en allemand)](screenshots/de_formular_ausgefuellt.png)

### Caméra et scanner

Avec Pro, vous pouvez prendre des photos directement et scanner des codes QR/codes-barres. Une adresse MAC contenue dans le code est reconnue et saisie ; sinon, le contenu est placé comme numéro de série dans le formulaire. Les codes structurés (p. ex. `SN:…|MAC:…|MODEL:…`) remplissent plusieurs champs à la fois. Les navigateurs n'autorisent la caméra que via une connexion chiffrée : via Home Assistant Cloud (Nabu Casa), un certificat propre ou un reverse proxy. En accès via `http://<IP>:8123`, la sélection d'une image existante reste possible, la caméra non. Si la caméra ne démarre pas lors du scan, la fenêtre en indique la raison depuis la 3.2.1 : aucune caméra trouvée, accès non autorisé dans le navigateur ou caméra déjà utilisée.

---

## Documenter les installations de la maison sans Home Assistant

Tout ce qui mérite d'être documenté dans une maison n'est pas relié à Home Assistant : photovoltaïque et onduleur, batterie de stockage, pompe à chaleur, borne de recharge, chauffage de piscine, routeur et réseau. Ces installations sont justement coûteuses, avec de longues garanties et des contrats d'entretien — et celui qui reprend la maison doit savoir où se trouvent les documents. La Gestion des Appareils les tient comme appareils créés à la main à côté des appareils importés. Cela fonctionne sans Pro (jusqu'à 50 appareils) et sans aucun import.

1. **Créer des catégories** (une fois) : sous *Paramètres → Gérer les catégories*, ajoutez vos propres catégories comme « Photovoltaïque », « Batterie de stockage », « Pompe à chaleur » ou « Borne de recharge ». Elles sont ensuite proposées dans le formulaire et comme onglets de filtre au-dessus de la liste.
2. **Créer l'appareil** via **Ajouter** : le type et la désignation sont obligatoires. Fabricant, modèle, numéro de série, emplacement, *Date d'Achat* et *Garantie jusqu'au* sont également utiles.
3. **Consigner sous « Notes » ce qu'un tiers doit savoir :** dans *Fonction*, à quoi sert l'installation ; dans *Remarques*, l'installateur, le contrat d'entretien, le numéro de compteur et l'endroit où se trouve le classeur de documents. Les mots de passe n'y ont pas leur place — une indication de l'endroit où ils sont conservés (gestionnaire de mots de passe) suffit.
4. **Avec Pro :** réglez *Fonctionne sans Home Assistant ?* sur *Oui, fonctionne sans HA* si l'installation fonctionne de façon autonome, *Installation fixe ?* sur *Oui, installation fixe*, saisissez sous *Lien externe* le portail du fabricant ou la notice, téléversez facture, procès-verbal de mise en service et fiche technique comme documents et photographiez la plaque signalétique.
5. **Sortie :** les modèles *Dossier d’urgence* et *Succession* de l'export PDF/Excel (Pro) contiennent ces appareils comme tous les autres.

Si une installation comporte plusieurs éléments (onduleur, batterie, compteur), créez chaque élément séparément. Si les éléments portent le même numéro dans votre inventaire, cochez **Ensemble de biens** pour chacun (voir « Numéro d'inventaire et ensemble de biens »).

Si une installation est finalement reliée à Home Assistant plus tard, l'import la crée comme nouvel appareil. Sur la page de détail, **Fusionner avec un autre appareil …** réunit les deux entrées : les informations de l'appareil cible sont conservées, les champs vides sont complétés à partir de l'autre entrée.

---

## Import depuis Home Assistant

*Pro. Aperçu et liste d'exclusions nouveaux en 3.2.0.* Sous *Paramètres → Import Home Assistant → Importer appareils HA*, la Gestion des Appareils reprend les appareils de Home Assistant : nom, fabricant, modèle, firmware, pièce et étage, intégration, réseau, numéro de série, adresse MAC et alimentation, dans la mesure où Home Assistant les connaît. Sur les grandes installations, l'import tourne en arrière-plan avec une barre de progression.

### Aperçu : choisir ce qui est ajouté

Le bouton ouvre d'abord l'aperçu. Il ne montre que les appareils que l'import **créerait**, regroupés par pièce ; les appareils sans pièce figurent sous « Sans pièce ». Au-dessus s'affiche le nombre d'appareils nouveaux, déjà présents et exclus.

1. Tous les nouveaux appareils sont cochés. Décochez ce qui ne doit pas entrer dans l'inventaire. Le champ de filtre aide pour les longues listes ; **Tout sélectionner** ou **Tout désélectionner** agit sur la liste filtrée.
2. **Exclure à l'avenir les appareils non cochés** est préréglé : les appareils décochés ne réapparaissent pas au prochain import. Sans cette case, ils sont seulement ignorés cette fois et proposés à nouveau la prochaine fois.
3. **Importer N** lance l'import. S'il n'y a rien de nouveau, le bouton s'appelle **Mettre à jour l'existant seulement**.

L'import met toujours à jour les appareils existants : il complète numéro de série et adresse MAC dans les champs vides et redéfinit le rattachement des sous-appareils (voir [Appareils multicanaux](#appareils-multicanaux-parent-enfant)). Les valeurs saisies à la main dans ces champs restent, le numéro d'inventaire n'est jamais écrasé. Le résultat s'affiche sous le bouton.

![Aperçu de l'import : nouveaux appareils par pièce, décochables (interface en allemand)](screenshots/de_import_vorschau.png)

### Les appareils retirés volontairement restent dehors

Jusqu'à 3.1.1, chaque import suivant ramenait aussi les appareils supprimés après le premier import. Depuis 3.2.0, la Gestion des Appareils s'en souvient :

- Un appareil que vous supprimez seul ou par sélection est ignoré par l'import tant qu'il est dans la corbeille. Si vous le restaurez, il redevient un appareil normal.
- Si vous le supprimez définitivement (à la main ou automatiquement après 30 jours), il reste exclu jusqu'à ce que vous leviez l'exclusion.
- *Tout mettre à la corbeille*, l'import Excel avec *Remplacer*, la fusion des doublons et le nettoyage des anciens auto-imports n'excluent rien ; vous pouvez ensuite réimporter comme d'habitude.
- Les appareils déjà dans la corbeille lors de la mise à jour vers 3.2.0 sont considérés une fois comme exclus.

### Liste « Exclus de l'import »

Sous le bouton d'import se trouve la liste dépliable **Exclus de l'import (N)** avec nom, motif (*dans la corbeille*, *supprimé définitivement* ou *décoché dans l'aperçu*) et date.

- **Lever** retire un appareil de la liste ; le prochain aperçu le propose à nouveau. **Tout lever (N)** demande une confirmation.
- Les appareils dans la corbeille ne peuvent pas être levés ici ; la ligne indique « Restaurer depuis la corbeille ». Restaurez-les dans la corbeille, sinon ils existeraient en double après le prochain import.
- Sans Pro, la liste est visible, mais lever n'est pas possible.

---

## Intégration Home Assistant (MQTT-Discovery)

De loin la question la plus fréquente du forum. Nous expliquons **ce que** fait l'interrupteur, **quand** il est utile et **comment** s'en débarrasser proprement.

L'activation, *Tester la connexion MQTT* et *Synchroniser tous les appareils maintenant* sont Pro. La désactivation et les deux boutons de nettoyage fonctionnent toujours, même sans licence.

### Que se passe-t-il à l'activation ?

Lorsque vous activez *Publier les appareils dans HA*, le module complémentaire publie **jusqu'à 6 entrées MQTT-Discovery par appareil de l'inventaire** sur le broker configuré dans les options du module complémentaire (par défaut : `core-mosquitto`) :

| Type d'entité | Contenu | Exemple |
|------------|--------|----------|
| Capteur `*_warranty` | Date ISO de fin de garantie | `2027-03-15` |
| Capteur `*_warranty_days` | jours restants sous forme de nombre | `123` |
| Capteur `*_purchase` | Date d'achat | `2024-09-12` |
| Capteur `*_type` | Type d'appareil | `Router` |
| Capteur `*_location` | Emplacement | `Bureau 1er étage` |
| Capteur binaire `*_warranty_active` | `on` tant que la garantie court | `on` / `off` |

Ces entités apparaissent dans HA sous *Paramètres → Appareils et services → MQTT*, avec une fiche d'appareil par entrée de l'inventaire.

**Depuis 3.1.0**, le capteur `*_type` porte en plus les informations saisies comme attributs : emplacement, numéro de série, alimentation, fonction, remarques, « Fonctionne sans HA » et « Interrupteur mural ponté » avec leurs remarques, lien externe ainsi que le nombre de photos et de photos d'installation (attributs `fotos` et `einbauort_bilder`). Les valeurs vides sont omises. Les deux compteurs sont exacts même après *Synchroniser tous les appareils maintenant* ; si vous ajoutez ou supprimez une photo ou une photo d'installation, le nouveau nombre apparaît aussitôt dans HA. Accessible dans les automatisations p. ex. via `state_attr('sensor.landroid_s300_device_type', 'seriennummer')`.

**Retour dans l'application :** Sur la page d'appareil HA de chaque appareil ainsi publié figure le lien **Visiter**. Il ouvre directement cet appareil dans la Gestion des Appareils. Pour les appareils d'autres intégrations (p. ex. la page d'appareil d'origine d'un Shelly), un module complémentaire ne peut pas placer de lien — l'accès passe alors uniquement par la fiche MQTT de l'entrée d'inventaire.

### Identifiants pour le broker MQTT

**À quoi ça sert :** Pour publier, la Gestion des Appareils doit s'authentifier auprès du broker MQTT ; le module complémentaire Mosquitto n'accepte que les participants authentifiés. Sans MQTT, l'application fonctionne entièrement — seuls les capteurs dans HA et le lien *Visiter* sont concernés.

Le module complémentaire demande d'abord les identifiants au Supervisor. Si le module complémentaire Mosquitto les y fournit, il n'y a rien à saisir. Si en revanche le test sous *Paramètres → Intégration Home Assistant → Tester la connexion MQTT* renvoie **« Not authorized »** (code 135), le module complémentaire a besoin d'un utilisateur. Le plus simple est un utilisateur Home Assistant dédié — le module complémentaire Mosquitto accepte tout utilisateur HA :

1. Dans Home Assistant, en bas à gauche **Paramètres** → **Personnes** → ouvrez l'onglet **Utilisateurs** en haut (visible pour les administrateurs ; dans les versions antérieures de HA, seulement après avoir activé le **Mode avancé** dans votre profil).
2. En bas à droite, **Ajouter un utilisateur**. **Nom d'affichage** et **Nom d'utilisateur** p. ex. `geraeteverwaltung`, définissez un **Mot de passe**.
3. Activez **Local uniquement**, laissez **Administrateur** désactivé. **Créer**.
4. **Paramètres** → **Applications** (dans les versions antérieures **Modules complémentaires**) → **Geräteverwaltung** → onglet **Configuration**.
5. Saisissez le nom d'utilisateur dans **mqtt_user** et le mot de passe dans **mqtt_password**. **Enregistrer**, puis en haut dans l'onglet **Info**, **Redémarrer**.
6. Dans la Gestion des Appareils, *Tester la connexion MQTT* — le résultat doit maintenant être « OK ».

Pourquoi un utilisateur dédié plutôt que votre propre compte : il n'a pas de droits d'administrateur, ne se connecte que depuis le réseau local, et la configuration du module complémentaire contient son mot de passe au lieu du vôtre. Quand il n'est plus nécessaire, vous pouvez le supprimer sans toucher à rien d'autre.

### Quand est-ce utile ?

- **Rappels de garantie** : une automatisation HA sur le capteur `*_warranty_days` qui notifie dès que la valeur descend à 30 ou moins. Le capteur binaire `*_warranty_active` ne passe à `off` que le jour de l'expiration et ne convient donc pas pour un avertissement préalable.
- **Cartes de tableau de bord** : « Tous les appareils sous garantie », « Appareils dont la garantie expire bientôt », triés par `*_warranty_days`.
- **Statistiques d'inventaire** dans le tableau de bord HA, sans ouvrir la Gestion des Appareils.

**Pas** utile si vous utilisez le module complémentaire uniquement comme outil de documentation — il ne crée alors que des fiches HA que personne ne consulte.

### Nettoyer quand vous n'en voulez plus

Une question fréquente : *« Comment supprimer tous les topics MQTT quand je désactive le module complémentaire ? »*

Par défaut, les topics MQTT retained **restent** sur le broker, même si vous désactivez l'interrupteur. C'est une particularité de MQTT-Discovery (HA ne supprime pas les messages retained écrits par un autre producteur). Trois façons de nettoyer proprement :

1. **(Recommandé) Nettoyer les entrées orphelines** : dans la section *Intégration Home Assistant* des paramètres, le bouton **« Nettoyer les entrées orphelines »** existe depuis v2.6.0. Il supprime tous les topics retained des appareils d'inventaire que vous avez déjà supprimés dans la Gestion des Appareils. Les appareils actifs ne sont pas touchés. Sûr comme action de routine.

2. **Supprimer toutes les entrées MQTT** : à côté, le bouton **« Supprimer toutes les entrées MQTT »** (rouge). Avec confirmation. Supprime **chaque** message Discovery publié par le module complémentaire, y compris pour les appareils encore présents dans l'inventaire. Dernière étape judicieuse avant de désactiver durablement MQTT-Discovery.

3. **Manuellement avec MQTT Explorer** : topic `geraeteverwaltung/#` et `homeassistant/+/geraeteverwaltung/+/config` — pour chaque topic, clic droit → « Delete topic ». Seule méthode pour les installations existantes sans v2.6.0.

### Les appareils restent dans HA après leur suppression dans le module complémentaire

Jusqu'à v2.5.2, un bug ignorait le nettoyage MQTT lors de la suppression d'appareils individuels — les topics Discovery restaient alors, alors que le module complémentaire aurait dû envoyer lui-même un signal « supprimer cet appareil ». Depuis v2.5.3, le nettoyage d'un appareil individuel fonctionne de nouveau de manière fiable. Pour l'existant : un seul clic sur *Nettoyer les entrées orphelines* supprime les restes.

---

## Appareils multicanaux (parent-enfant)

Exemples : Shelly 2PM (deux canaux de prise dans un même boîtier), hubs Tuya, hubs USB, Bosch SHC avec thermostats connectés. Pour de telles configurations, HA crée souvent plusieurs appareils (appareil principal + un sous-appareil par canal/capteur) et les relie via `via_device_id`.

### Ce que la Gestion des Appareils en fait

- Lors de l'import HA, `via_device_id` est analysé et enregistré comme `parent_uuid` dans l'inventaire.
- Dans la vue détaillée d'un sous-appareil, l'encadré **« Fait partie de : … »** figure en haut, avec un lien cliquable vers l'appareil principal.
- Dans la vue détaillée d'un appareil principal figure l'encadré **« Sous-appareils (N) »** avec la liste de tous les enfants.
- Si vous appuyez sur **Retour** dans le sous-appareil, vous revenez à l'appareil principal — et non à la liste globale.

### Masquer les sous-appareils

Avec les configurations multicanaux, la liste s'allonge vite — trois lignes pour un seul appareil physique. Dans la liste, à gauche du tri, se trouve le bouton **« Parents uniquement »** ; il n'apparaît que si au moins un appareil est rattaché comme sous-appareil à un appareil principal. Actif : les sous-appareils sont masqués, le libellé du bouton indique le nombre d'enfants masqués. Le filtre est conservé pendant la session.

**Les routeurs ne sont pas des appareils principaux (depuis 3.1.0) :** dans Home Assistant, FRITZ!Box et UPnP déclarent *chaque* appareil du réseau comme rattaché à eux. Auparavant, l'import en faisait « Fait partie de FRITZ!Box » — la sonnette, le robot tondeuse et les smartphones disparaissaient alors dans le filtre *Parents uniquement*. L'import ne reprend plus ces rattachements à un routeur et supprime ceux existants lors de la prochaine exécution. Les véritables centrales comme le coordinateur Zigbee, le Bosch Smart Home Controller ou le HomematicIP Access Point restent l'appareil principal de leurs appareils. Si un navigateur déjà ouvert affiche encore l'ancien rattachement : *Paramètres → Vider le cache local → Vider le cache*.

**Les hubs de routage ne sont pas masqués :** HA définit aussi `via_device_id` pour les appareils connectés via un pont (pont Zigbee2MQTT → Hue/IKEA/Aqara, coordinateur ZHA → terminaux, clé Z-Wave-JS → terminaux, serveur Matter → terminaux). Ces « enfants » sont du matériel à part entière, seul le pont est logiciel. Le filtre traite donc les appareils avec l'intégration `mqtt`, `zha`, `zwave_js` ou `matter` comme des appareils principaux — sinon le filtre masquerait les vraies lampes et ne laisserait que le pont.

### Appliquer la modification à tous les enfants

Lors de la modification d'un appareil principal avec sous-appareils, une case à cocher **« Appliquer aussi à N sous-appareils »** apparaît à la fin du formulaire. Si elle est cochée, l'enregistrement applique *en plus* de l'appareil principal une mise à jour en masse des champs suivants à tous les enfants :

- Fabricant
- Date d'achat
- Garantie jusqu'au
- Alimentation
- Numéro d'article AIN

Les champs spécifiques au canal ne sont **pas** hérités : désignation, numéro de série, MAC, IP, emplacement, identifiants Home Assistant.

---

## Fusionner les appareils en double

*Nouveau dans 3.1.0.* Depuis HA 2026.8, Home Assistant crée souvent plusieurs entrées pour un seul appareil physique : le Shelly via sa propre intégration et une deuxième fois via la FRITZ!Box ; avec plusieurs FRITZ!Box en maillage, même une fois par box. L'appareil figurait alors plusieurs fois dans l'inventaire.

**Lors de l'import**, l'application regroupe automatiquement en un seul appareil les entrées ayant la même adresse MAC ou Zigbee issues de différentes intégrations ou configurations. L'entrée conservée est celle de l'intégration qui pilote l'appareil (Shelly, Ring, Bosch …), et non celle du routeur. Le jumeau est mémorisé et n'est pas recréé lors du prochain import.

**Appareils déjà importés en double** (versions antérieures à 3.1.0) :

1. Dépliez *Paramètres → Doublons possibles*, **Rechercher les doublons**.
2. La liste affiche des groupes ayant la même adresse MAC. Le premier appareil de chaque groupe est la proposition qui est conservée.
3. Le bouton **→ dans « Nom de l'appareil cible »** sur une ligne fusionne cet appareil — ou **Appliquer toutes les suggestions** (cliquer deux fois pour confirmer) pour tous les groupes à la fois.

**Manuellement**, pour les appareils sans identifiant commun : sur la page de détail **Fusionner avec un autre appareil …**, recherchez et sélectionnez l'appareil cible, **Fusionner**.

Ce qui se passe lors de la fusion :

- L'appareil cible conserve toutes ses informations. L'application remplit les champs vides à partir de l'autre appareil, les remarques sont ajoutées.
- Les photos, photos d'installation, documents, l'historique des modifications et les sous-appareils passent à l'appareil cible.
- L'autre appareil part à la corbeille. Auparavant, l'application crée un instantané de la base de données — via *Paramètres → Instantanés de la base de données*, tout peut être restauré.

---

## Documentation d'assurance & succession — les workflows types

### Assurance

Le modèle *Assurance* de l'export PDF/Excel sélectionne automatiquement les champs qu'un assureur demande habituellement :

- N°, Numéro d'inventaire (depuis 3.2.0), Type, Désignation, Modèle, Fabricant
- N° de série, AIN / N° d'article
- Date d'achat, Garantie jusqu'au, Emplacement, Remarques
- Lien externe

L'export PDF et Excel, modèles compris, est Pro.

Workflow :

1. Pour chaque appareil de valeur : prenez une photo, téléversez le justificatif d'achat comme document (les deux Pro), renseignez les remarques avec le prix d'achat et, le cas échéant, une note pour l'assurance.
2. Une fois par an : *Paramètres → Exporter les Données → Exporter PDF / Excel... → Modèles → Assurance*, puis **PDF**. Le PDF contient les appareils sous forme de tableau compact ; si vous souhaitez en plus une page de détail par appareil, choisissez **Tous les champs** sous *Modèles* ou composez les champs à la main (les remarques très longues y sont tronquées à 1000 caractères, avec un renvoi vers l'export Excel).
3. Excel en complément, si l'assureur retraite les données — Excel conserve la longueur complète des remarques dans une cellule.

![Boîte d'export avec modèles, choix des champs et ordre (interface en allemand)](screenshots/de_export.png)

### Succession

Le modèle *Succession* s'adresse aux proches — de quoi s'agit-il, où se trouve-t-il, la garantie court-elle encore, où sont les documents, fonctionne-t-il sans HA :

- N°, Numéro d'inventaire (depuis 3.2.0), Type, Désignation, Fabricant, Modèle, N° de série, AIN / N° d'article
- Date d'achat, Garantie jusqu'au
- Emplacement, Étage
- Fonctionne sans HA + remarque
- Lien externe
- Fonction, Remarques

Les détails réseau (MAC, IP, firmware, intégration) n'y figurent volontairement plus depuis 3.0.0 — ils n'intéressent pas les héritiers et ne font qu'occuper de la largeur de colonne.

---

### Remise à une autre personne (démontage/électricien)

*Nouveau dans 3.0.0.* Le cas de figure : un jour, quelqu'un d'autre se retrouve devant l'installation — des proches, un électricien, un acheteur. Cette personne ne connaît ni Home Assistant ni l'historique de la maison.

Pour cela, chaque appareil dispose de quatre champs, tout en bas du formulaire de modification, sous *Notes*. Leur modification nécessite Pro ; les informations existantes restent visibles même sans licence.

**« Fonctionne sans Home Assistant ? »** — trois possibilités : *Inconnu* (par défaut, rien n'est exporté), *Oui, fonctionne sans HA*, *Non, nécessite HA*. Avec *Oui* ou *Non*, un champ de remarque apparaît en dessous pour une explication en clair : « interrupteur directement au mur », « thermostat réglable sur l'appareil », « impossible à utiliser sans HA ».

**« Interrupteur mural ponté ? »** (*nouveau dans 3.1.0*) — le point le plus important pour le démontage : si un interrupteur a été ponté pour cet appareil, la lampe ne fonctionne plus après le démontage. Trois possibilités (*Inconnu*, *Oui, interrupteur ponté ou découplé*, *Non*) et un champ de remarque : quel interrupteur, quelle boîte — ou quel réglage, car souvent rien n'est câblé différemment, c'est l'actionneur qui a été reconfiguré (p. ex. Shelly en mode « detached »). Apparaît sur la page de détail sous le titre « Interrupteur mural ». Le même encadré contient « Dépendance à Home Assistant » (l'information issue de « Fonctionne sans Home Assistant ? ») et « Lien externe ».

**« Installation fixe ? »** (*nouveau en 3.2.0*) — l'appareil est-il fixé dans un mur, une boîte ou le tableau (actionneur encastré, interrupteur mural, prise encastrée, actionneur de volet) ? Il reste alors dans la maison au déménagement, et son démontage relève de l'électricien ; un adaptateur enfichable ou une lampe vous suit. Trois possibilités : *Inconnu*, *Oui, installation fixe*, *Non, enfichable ou mobile*. L'import depuis Home Assistant préremplit le champ : les appareils des types Prise, Interrupteur, Actionneur/Relais et Volet roulant reçoivent *Oui*, sauf s'ils fonctionnent sur pile ou batterie (un bouton sans fil est seulement collé au mur). L'application ne remplit que les champs vides et n'inscrit jamais *Non* d'elle-même. Le champ reste vide si le nom ou le modèle désigne un adaptateur enfichable (par exemple « Plug », FRITZ!DECT 200, Tapo P110) ou si l'entrée n'est pas un appareil physique (bridge, service, serveur). Le préremplissage reste une proposition — là où il est faux, mettez *Non*. Pour les appareils déjà présents, *Paramètres → Recatégoriser les appareils → Aperçu et sélection* ajoute le préremplissage. Sur la page de détail, l'information figure dans l'encadré des informations de remise, et la liste peut être filtrée (*Installation fixe : tous*).

**« Lien externe »** — un renvoi vers un autre système : le document dans Paperless-ngx, la page du manuel du fabricant, une entrée dans votre wiki. Le lien figure sur la page de détail et s'ouvre dans une nouvelle fenêtre. Un simple nom comme `paperless.local/x` suffit, `https://` est ajouté automatiquement.

![Détails de l'appareil avec informations de transmission (interrupteur mural, dépendance à Home Assistant) (interface en allemand)](screenshots/de_detail.png)

Le modèle d'export **« Démontage/électricien »** (*Exporter PDF / Excel... → Modèles*, Pro) en fait la feuille à déposer dans le local technique :

- N°, Numéro d'inventaire (depuis 3.2.0), Type, Désignation, Fabricant, Modèle
- Emplacement, Étage
- Installation fixe (depuis 3.2.0)
- Réseau, Alimentation
- Fonctionne sans HA + remarque
- Interrupteur ponté + remarque
- Lien externe
- Fonction, Remarques

Volontairement **sans** numéros de série, dates d'achat ni garantie : c'est la liste qui peut traîner dans l'entrée, alors que les modèles Assurance et Succession contiennent les données complètes.

La colonne *Intégration* n'y figure plus depuis 3.0.0 — `fritz` ou `bosch_shc` sont des éléments internes de Home Assistant et ne disent rien à un artisan.

Le modèle **« Dossier d’urgence »** (*nouveau dans 3.1.0*) est le dossier pour le tableau électrique — pour l'électricien, le voisin ou l'agent immobilier que les proches appellent en cas d'urgence : appareil, étage et emplacement, fabricant, modèle, numéro de série, alimentation, fonctionne-sans-HA, interrupteurs pontés, date d'achat, garantie, lien vers la notice, fonction et remarques. Sans détails réseau. Les mots de passe n'y ont pas leur place — l'application n'en enregistre jamais ; une remarque indiquant où se trouvent les identifiants (gestionnaire de mots de passe, classeur) suffit. Depuis 3.2.0, il contient aussi « Installation fixe ».

**Tous les modèles comparés :**

| Modèle | Pour qui | Contenu |
|---|---|---|
| Assurance | Gestionnaire de sinistre | Appareil, numéro de série, date d'achat, garantie, emplacement, lien vers la facture |
| Démontage/électricien | Artisan sur place | Appareil, emplacement, réseau, alimentation, fonctionne-sans-HA, interrupteurs pontés, lien — sans données d'achat, installation fixe (depuis 3.2.0) |
| Succession | Proches | Appareil, numéro de série, date d'achat, garantie, emplacement, fonctionne-sans-HA, lien |
| Dossier d’urgence | Personne appelée par les proches | Appareil, emplacement, numéro de série, alimentation, fonctionne-sans-HA, interrupteurs pontés, date d'achat, garantie, lien, installation fixe (depuis 3.2.0) |

Depuis 3.2.0, les quatre modèles contiennent en outre votre propre numéro d'inventaire, juste après le numéro courant.

En PDF, ces quatre modèles produisent un tableau compact au format paysage, environ dix pages pour 300 appareils. Les pages de détail par appareil existent avec **Tous les champs** (également sous *Modèles*) ou si vous composez les champs à la main. Depuis 3.1.0, l'application mémorise votre sélection de champs sur le serveur — elle s'applique donc aussi sur le smartphone ou après l'effacement des données du navigateur.

**Ordre** (*nouveau dans 3.1.0*) : dans la boîte de dialogue d'export, vous pouvez choisir entre *Groupé par catégorie* (comportement précédent) et **Étage › Emplacement › Nom**. Pour la feuille du tableau électrique, la deuxième variante est la bonne : la personne devant le tableau cherche par pièce, pas par nom d'appareil. En Excel, elle produit un tableau continu sans lignes intermédiaires de catégorie, que vous pouvez trier et filtrer librement. Depuis 3.2.0, il existe aussi **Numéro d'inventaire** : une liste à plat triée par votre propre numéro d'inventaire (« 0002 » avant « 0010 »), les appareils sans numéro à la fin.

**Images dans le PDF** (*nouveau dans 3.1.0*) : sous *Images dans le PDF*, vous pouvez ajouter **Photos d’installation** et **Photos de l’appareil et documents image**. Les images figurent en annexe à la fin du PDF ; dans la liste, la colonne *Images* indique la référence pour chaque appareil (B1, B2 …). Une image rattachée à plusieurs appareils n'apparaît qu'une fois, avec tous les appareils concernés. Excel ne contient pas d'images.

## Importer Excel

*Nouveau dans 3.1.0, Pro.* Sous *Paramètres → Exporter les Données*, en dessous des boutons d'export, **Importer Excel** relit un fichier Excel issu de *Exporter PDF / Excel...*.

- L'application reconnaît les colonnes à leur en-tête, et non à leur position. Toute sélection de champs fonctionne, groupée par catégorie comme en tableau continu. La colonne *Étage* n'est pas reprise.
- Les photos, photos d'installation et documents ne font pas partie du fichier.
- La colonne *Inventarnummer* (depuis 3.2.0) est exportée comme colonne de texte, afin qu'Excel ne transforme pas « 0001 » en 1 lors de la modification. Si vous importez votre propre liste, formatez d'abord cette colonne en *Texte*. Les numéros en double n'empêchent pas l'import, mais l'application les indique dans le résultat pour que vous puissiez les corriger.
- Sans autre sélection, les appareils sont ajoutés **en plus** de l'inventaire existant. Si vous réimportez ainsi votre propre export, chaque appareil existe ensuite en double.
- Avec la case **« Remplacer les appareils existants (tous à la corbeille, instantané préalable) »**, tous les appareils existants passent à la corbeille avant la lecture du fichier. Après la sélection du fichier, vous devez le confirmer avec **« Vraiment remplacer tous les appareils ? »**.

---

## Filtres, recherche et tri

- La **recherche** en haut parcourt la désignation, le numéro d'inventaire, le modèle, le fabricant, l'emplacement, la MAC, l'IP, le numéro de série, l'intégration, la fonction et le type.
- **Puces de catégorie** sous la recherche : les catégories intégrées n'apparaissent que si elles contiennent au moins 1 appareil ; les catégories personnalisées (issues de *Gérer les catégories*) apparaissent toujours depuis 3.1.0, de même que les types saisis librement. Un clic bascule entre *actif* et *inactif*. Un filtre actif reste visible même si le dernier appareil de cette catégorie disparaît — pour que vous puissiez le retirer.
- **Aperçu photo** : si un appareil a une photo, la liste l'affiche sous forme de petite vignette (depuis 3.1.0).
- Les **graphiques en anneau** et les **listes Top 10** du tableau de bord sont cliquables — un clic sur une barre de fabricant définit un filtre par fabricant et ouvre la liste des appareils.
- Les **puces de filtre** au-dessus de la liste (p. ex. « Par Fabricant (Top 10) : BOSCH × ») indiquent le filtre actif, le X le supprime.
- **Tri** : liste déroulante à droite. Options : Modifiés récemment (par défaut), Nom A→Z/Z→A, Type, Fabricant, Emplacement, Numéro d'inventaire (depuis 3.2.0 ; « 0002 » avant « 0010 », appareils sans numéro à la fin), Garantie bientôt expirée (expiration la plus proche en premier). Le choix est conservé pendant la session. Avec **Emplacement (groupé)**, la liste affiche depuis 3.2.0 des titres par pièce avec le nombre d'appareils ; les appareils sans pièce figurent à la fin sous « Sans pièce ».
- **Bouton « Parents uniquement »** : masque les enfants (voir le chapitre sur les appareils multicanaux).
- **Modification groupée** (Pro) : avec **Sélectionner** au-dessus de la liste, cochez plusieurs appareils et choisissez *Changer le type*, *Changer l'intégration* ou — depuis 3.2.0 — **Marquer** : marquer comme vérifié ou non vérifié, mettre ou retirer de la surveillance, régler « Installation fixe » sur oui, non ou inconnu. **Supprimer** envoie la sélection à la corbeille. Sans Pro, le bouton est grisé et porte la mention « (Pro) ». Corrigé en 3.2.0 : les changements de type et d'intégration faits en groupe arrivent désormais au serveur (voir « Après la mise à jour vers 3.2.0 »). En mode sélection, un clic sur la ligne sélectionne l'appareil.
- **État de suivi** (depuis 3.2.0) : la liste déroulante *Suivi : tous* au-dessus de la liste n'affiche que *Non vérifiés*, *Vérifiés* ou *À surveiller* (voir le chapitre « État de suivi »).
- **Installation fixe** (depuis 3.2.0, Pro) : la liste déroulante *Installation fixe : tous* voisine filtre par oui, non ou inconnu.
- **Réinitialiser les filtres**, sous une liste vide, supprime tous les filtres d'un coup.

![Liste des appareils triée par numéro d'inventaire (interface en allemand)](screenshots/de_geraete.png)

![Liste regroupée par emplacement, avec coches de vérification et marqueur de surveillance (interface en allemand)](screenshots/de_geraete_raum.png)

---

## État de suivi : vérifié, à surveiller, informations manquantes

*Nouveau en 3.2.0.* Après un import, la liste compte vite 200 à 400 appareils. L'état de suivi montre où vous en êtes et ce qui manque encore. Les marqueurs et les filtres sont gratuits ; les trois informations de remise ne comptent qu'avec Pro, car elles ne se saisissent qu'avec Pro.

### Vérifié et « À surveiller »

- **Vérifié :** le cercle en bas à gauche de chaque carte coche l'appareil (coche verte) ; un second clic retire la coche. Sur la page de détail, le même interrupteur apparaît comme **Vérifié** ou **Non vérifié** sous le nom. Vérifié signifie : cet appareil a été passé en revue, tel qu'il est.
- **À surveiller :** l'interrupteur **Garder à l'œil** voisin marque les appareils que vous voulez garder à l'œil — garantie qui expire, pile faible, justificatif manquant. Dans la liste, l'appareil porte alors un triangle d'avertissement jaune après son nom.
- Depuis 3.2.0, les deux marqueurs sont **enregistrés sur le serveur** et donc identiques sur tous les appareils et navigateurs. Jusqu'à 3.1.1, la coche n'existait que dans le navigateur concerné ; l'application transfère les coches existantes une fois à la première ouverture (voir « Après la mise à jour vers 3.2.0 »).
- Les marqueurs n'apparaissent pas dans l'historique des modifications — ce sont des notes de travail, pas des données d'appareil.
- Pour beaucoup d'appareils à la fois : **Sélectionner** → **Marquer** (Pro).

### Aperçu sur le tableau de bord

La section **État de suivi** du tableau de bord affiche :

- la progression (« 25 appareils vérifiés sur 46 ») avec une barre,
- les boutons **Non vérifiés : N** et **À surveiller : N** — un clic ouvre la liste avec exactement ces appareils,
- en dessous, les **informations manquantes** : pièce, fabricant, modèle, numéro de série, date d'achat et — avec Pro — « Fonctionne sans HA ? », « Installation fixe ? » et « Interrupteur ponté ? » (ce dernier uniquement pour Interrupteur, Ampoule, Actionneur/Relais et Interrupteur/Bouton). Un clic sur une ligne filtre la liste sur les appareils auxquels cette information manque ; le filtre apparaît alors comme étiquette « Manque : … » au-dessus de la liste.

Seuls les appareils **non vérifiés** sont comptés. Si vous cochez un appareil alors que son numéro de série manque, vous avez décidé qu'il est bien ainsi — il n'apparaît plus dans l'aperçu.

![État de suivi sur le tableau de bord (interface en allemand)](screenshots/de_pflegestand.png)

### Avis sur la page de détail

Tant qu'un appareil n'est pas vérifié, sa page de détail affiche un encadré en pointillés **« Reste à renseigner : … »** avec les informations manquantes. Renseignez-les via **Modifier** — ou marquez l'appareil comme vérifié et l'avis disparaît.

**Déroulement habituel après un import :** réglez la liste sur *Non vérifiés*, triez par *Emplacement (groupé)* et parcourez-la pièce par pièce : compléter, cocher, mettre sous surveillance ce qui est incertain.

---

## Corbeille & instantanés de la base de données

### Corbeille

- Les appareils supprimés sont d'abord placés dans la corbeille : restaurables pendant 30 jours dans *Paramètres → Corbeille*.
- Après 30 jours, l'application les supprime automatiquement de façon définitive. Elle le vérifie au démarrage du module complémentaire, puis une fois par jour. Auparavant, elle crée un instantané (« Avant le vidage automatique de la corbeille (30 jours) ») ; il permet de récupérer ces appareils eux aussi.
- Deux modes de restauration : par entrée (bouton sur chaque ligne) ou en masse (« Restaurer N » en haut à droite après sélection).
- *Supprimer définitivement* supprime l'appareil avec ses photos, photos d'installation et documents, y compris les fichiers correspondants.
- **Vider la corbeille** (en haut de la corbeille) supprime définitivement toutes les entrées en une fois. Le premier clic demande « Vraiment supprimer définitivement les {N} ? », seul le second supprime. Auparavant, l'application crée un instantané (« Avant de vider la corbeille ») ; il en va de même lorsque vous supprimez définitivement plusieurs entrées sélectionnées.
- Le bouton *Tout mettre à la corbeille* (Paramètres, tout en bas) est conçu comme bouton de réinitialisation de dernier recours — il déplace tout l'inventaire dans la corbeille, avec instantané.

### Instantanés de la base de données

- Avant chaque action en masse, l'application crée automatiquement un instantané de la base de données : suppression de plusieurs ou de tous les appareils, recatégorisation, édition en masse, fusion, « Appliquer toutes les suggestions », suppression de catégorie, import Excel avec remplacement, nettoyage des auto-imports, vidage de la corbeille ou suppression définitive de plusieurs entrées, vidage automatique de la corbeille et avant chaque restauration.
- Manuellement : *Paramètres → Instantanés de la base de données* → **Créer un instantané maintenant**, p. ex. avant vos propres travaux de nettoyage. Il apparaît dans la liste comme « Créé manuellement ».
- Liste sous *Paramètres → Instantanés de la base de données*. Pour chaque entrée : motif en clair (p. ex. « Avant fusion », « Avant suppression de la catégorie « … » »), ancienneté et taille.
- *Restaurer* remplace la base de données actuelle par l'instantané — une « annulation de la dernière action ».

---

## Questions fréquentes (FAQ)

### « Mon module complémentaire affiche 1500 appareils, alors que j'en ai seulement 200. »

Avant v2.5.2, l'import HA était exécuté plusieurs fois alors que MQTT-Discovery était actif. L'import réimportait alors les appareils publiés par le module complémentaire lui-même — le nombre d'appareils de l'inventaire doublait à chaque import. Correction :

1. Mettez à jour vers v2.5.2 au minimum.
2. Dépliez *Paramètres → Doublons possibles*, section « Propres appareils MQTT d’un ancien import », **Nettoyer les auto-imports**. Le bouton déplace ces entrées dans la corbeille ; auparavant, l'application crée un instantané. Les autres appareils ne sont pas touchés.
3. Après 30 jours, l'application les supprime automatiquement de façon définitive. Si vous êtes pressé : *Paramètres → Corbeille* → **Vider la corbeille**.

### « Je clique sur ‹ Téléverser un document › et j'arrive sur la page de détail sans que rien ne soit téléversé. »

Bug jusqu'à v2.5.3. Corrigé depuis v2.6.0 (`type="button"` sur les boutons, sinon ils soumettent le formulaire englobant). Mettez à jour.

### « Quand je clique sur ‹ Afficher dans HA ›, le navigateur s'ouvre et je dois me reconnecter à HA. »

Cela concernait l'application HA Companion sur smartphone jusqu'à v2.5.3. Depuis v2.6.3, le module complémentaire reconnaît le Companion et ouvre l'appareil directement dans l'application Companion via le lien profond `homeassistant://navigate/…`, sans nouvelle connexion.

### « L'export PDF casse la mise en page pour un appareil avec de longues notes. »

Bug jusqu'à v2.5.3 (fpdf2 + en-tête personnalisé + saut de page multi_cell). Depuis v2.6.0, les notes de la section de détail sont tronquées à 1000 caractères avec la mention « ... (N chars total — full text in Excel export) ». Excel conserve le texte complet dans une cellule sans problème de mise en page.

### « Où la clé de licence est-elle stockée ? Que se passe-t-il lors d'une mise à jour du module complémentaire ? »

La licence est enregistrée dans le dossier de données du module complémentaire sous `license.json` (géré par HA). Les mises à jour du module complémentaire la conservent. Réinstallation = nouvelle saisie nécessaire.

### « La Gestion des Appareils n'apparaît pas dans la barre latérale des autres utilisateurs. »

Home Assistant n'affiche les modules complémentaires dans la barre latérale qu'aux utilisateurs disposant des droits d'administrateur ; c'est le réglage par défaut de Home Assistant pour les modules complémentaires (`panel_admin`), pas un réglage de la Gestion des Appareils. Les utilisateurs sans droits d'administrateur ne voient pas l'entrée. Pour transmettre la liste sans faire de quelqu'un un administrateur, utilisez l'export PDF/Excel (Pro) ou l'export JSON.

### « Quelles langues ? »

DE, EN, ES, FR, RU. Changement sous *Paramètres → Langue*. La version Free est limitée à EN et démarre directement en anglais — Pro débloque toutes les langues. La langue choisie reste mémorisée : dès qu’une clé est activée, elle s’applique de nouveau, y compris après un changement de clé. À la première activation, l’interface passe à la langue du navigateur si elle fait partie des cinq.

---

## Résolution des problèmes

### Le navigateur bloque l'export (« Téléchargement non sécurisé bloqué »)

Cela se produit lorsque vous accédez à Home Assistant via une adresse non chiffrée, c'est-à-dire `http://<IP>:8123`. Les navigateurs ne téléchargent plus de fichiers depuis de telles pages sans demander confirmation. Cela n'a rien à voir avec l'application — l'export est généré et livré correctement.

**Pour obtenir le fichier :** dans la zone de téléchargement du navigateur, cliquez sur **Conserver**. Le fichier est complet et inchangé.

**Pour supprimer définitivement la demande :** accédez à Home Assistant via une connexion chiffrée — via Home Assistant Cloud (Nabu Casa), via un certificat propre avec Duck DNS et Let's Encrypt, ou via un reverse proxy en amont. Le problème ne se produit alors plus.

### Où se trouvent mes données, et comment les sauvegarder ?

Tout ce que l'application enregistre se trouve dans le répertoire de données du module complémentaire :

| Quoi | Où |
|---|---|
| Base de données avec tous les appareils | `/data/db/geraeteverwaltung.db` |
| Photos et photos d'installation | `/data/photos/` |
| Documents | `/data/documents/` |
| Instantanés de la base de données | `/data/db/snapshots/` |
| Réglage MQTT (activé/désactivé) | `/data/db/mqtt_settings.json` |
| Clé de licence | `/data/db/license.json` |

**Sauvegarder** ne demande aucune action manuelle : une sauvegarde Home Assistant inclut l'intégralité du répertoire de données du module complémentaire. Si vous souhaitez aussi conserver la liste des appareils en dehors de HA, utilisez *Paramètres → Exporter les Données → Export JSON*. Avant vos propres interventions, *Paramètres → Instantanés de la base de données → Créer un instantané maintenant* est utile ; l'instantané se trouve toutefois lui aussi dans le répertoire de données du module complémentaire.

**N'écrivez pas** dans la base de données pendant que le module complémentaire fonctionne. L'ouvrir et la modifier via Samba ou SSH risque d'endommager le fichier — l'application le garde ouvert. Pour la consulter, arrêtez d'abord le module complémentaire.

### La connexion MQTT échoue

Dans *Paramètres → Intégration Home Assistant* se trouve **« Tester la connexion MQTT »**. Le bouton renvoie un message d'erreur précis, avec une indication selon le code d'erreur :

- **Code 4 / 5 / 135 (connexion refusée, « Not authorized »)** : les identifiants manquent ou sont incorrects. Pas à pas sous [Identifiants pour le broker MQTT](#identifiants-pour-le-broker-mqtt).
- **Connexion refusée** : le broker Mosquitto est-il démarré ? Port correct (1883 non chiffré, 8883 TLS) ?
- **Inaccessible / délai dépassé** : nom d'hôte/IP correct ? Avec un broker externe : le réseau HA doit pouvoir atteindre le broker.
- **Erreur DNS** : vérifiez le champ `mqtt_host` dans les options du module complémentaire.

### L'import HA renvoie 502 Bad Gateway

Bug jusqu'à v2.5.2 — l'import durait plus longtemps que le délai d'attente HTTP de l'Ingress HA. Depuis v2.5.3, l'import s'exécute en arrière-plan avec interrogation de la progression, plus de dépassement de délai.

### Rapport de diagnostic pour une issue GitHub

*Paramètres → Support et diagnostic* génère un rapport avec la version du module complémentaire, l'architecture, la version Python, l'état MQTT (sans identifiants), le nombre d'appareils et les 200 dernières lignes du journal. Les mots de passe, jetons et adresses e-mail sont supprimés automatiquement ; pour les adresses IP, les deux derniers octets sont masqués. Transmission ou copie dans le presse-papiers d'un clic.

---

## Protection des données et mentions légales

**Où se trouvent les données :** toutes les données des appareils, photos, photos d'installation et documents restent dans votre installation Home Assistant (répertoire de données du module complémentaire). Pour le mode hors ligne, le navigateur de chaque appareil avec lequel vous ouvrez l'application enregistre en plus les données des appareils et la photo de l'appareil. Les photos d'installation et les documents se trouvent uniquement sur le serveur, pas dans le navigateur. L'application ne contient ni suivi ni outils d'analyse.

**Ce que le module complémentaire envoie à l'extérieur :** depuis 3.2.0, le module vérifie lui-même la clé de licence. Lors de l'activation et de la désactivation, il envoie une somme de contrôle de la clé (pas la clé elle-même) et un identifiant d'installation aléatoire à notre service de licences (`geraeteverwaltung-lizenz.pages.dev`, hébergé chez Cloudflare) afin de compter les trois installations par clé. Seules les clés achetées chez Lemon Squeezy avant 3.2.0 et que le module ne connaît pas encore y sont toujours vérifiées — au plus tard jusqu'à l'arrêt de Lemon Squeezy le 31.03.2027. Les données des appareils ne quittent votre installation que si vous exportez vous-même, envoyez un rapport de diagnostic ou publiez des appareils via MQTT sur votre propre broker.

**Garantie :** le logiciel est fourni sans garantie ; les conditions de licence du dépôt GitHub font foi.

---

## Support et contact

- **Signaler un bug ou demander une fonction :** [github.com/DerRegner-DE/ha-device-inventory](https://github.com/DerRegner-DE/ha-device-inventory) → *Issues*. Le plus rapide avec le rapport de diagnostic de *Paramètres → Support et diagnostic*.
- **Sans compte GitHub :** e-mail à support@derregner.info.
- **Échanger avec d'autres utilisateurs :** forum de la communauté simon42, fil « Geräteverwaltung ».

---

Version v3.2.1 · 2026-12-15. Les questions sans réponse ici sont les bienvenues sous forme d'issue sur GitHub ou par e-mail à support@derregner.info — le manuel est mis à jour à chaque version.
