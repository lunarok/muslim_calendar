# Muslim Calendar : guide d'utilisation

🌐 **Français** · [English](../en/README.md) · [Bahasa Indonesia](../id/README.md) · [العربية](../ar/README.md)

Muslim Calendar calcule dans Home Assistant les **heures de prière**, la
**date hégirienne**, les **événements islamiques** et la **direction de la
qibla**. Tout est calculé localement : aucun service internet n'est appelé.

- [1. Installation](#1-installation)
- [2. Configuration](#2-configuration)
- [3. La carte](#3-la-carte)
- [4. Les capteurs](#4-les-capteurs)
- [5. Langue des noms hégiriens](#5-langue-des-noms-hégiriens)
- [6. Automatisations : l'adhan et le reste](#6-automatisations--ladhan-et-le-reste)
- [7. Assist : posez vos questions à voix haute](#7-assist--posez-vos-questions-à-voix-haute)
- [8. Questions fréquentes](#8-questions-fréquentes)

---

## 1. Installation

Muslim Calendar demande **Home Assistant 2025.12** ou plus récent.

1. Ouvrez **HACS** → menu ⋮ → **Dépôts personnalisés**.
2. Ajoutez `https://github.com/lunarok/muslim_calendar` avec le type **Intégration**.
3. Cherchez **Muslim Calendar**, cliquez sur **Télécharger**, puis
   **redémarrez Home Assistant**.
4. **Paramètres → Appareils et services → Ajouter une intégration → Muslim
   Calendar**.

La carte est fournie avec l'intégration et chargée automatiquement.

> Vous utilisiez la **Prayer Horizon Card** ? Supprimez-la de HACS (et sa
> ressource Lovelace si vous l'aviez ajoutée à la main). Les tableaux de bord
> qui utilisent `custom:prayer-horizon-card` continuent de fonctionner.

## 2. Configuration

Il y a une seule entrée **Muslim Calendar**, avec un **lieu** par endroit
suivi : la maison, une personne ou un téléphone qui voyage avec vous, un
proche dans une autre ville… Ajoutez-en un avec **Ajouter un lieu** sur la
page de l'intégration. Chaque lieu a son appareil, à son nom
(`sensor.maison_fajr`, `sensor.moi_fajr`), et ses réglages, modifiés depuis
son menu ⋮ → **Reconfigurer**. **Configurer** modifie les réglages communs à
tous les lieux : langue des noms, date hégirienne (décalage, début du jour,
mois fixés après l'observation) et événements supplémentaires.
L'intégration se recharge pour appliquer un changement.

> **Depuis la 2.4 ou avant** : chaque entrée devient un lieu de l'entrée
> unique, avec son titre, ses réglages, son appareil et ses entités. Les
> identifiants d'entité, les `unique_id` et les attributs ne changent pas.
> Les réglages communs sont ceux de la première entrée.

**Ajouter une action de prière** (3.0), sur la même page, crée une règle qui
lance des actions à une prière d'un lieu (lumières, volets, télé…) : voir
[§ 6](#6-automatisations--ladhan-et-le-reste). La section **Notification**
d'un lieu envoie un message texte à l'adhan.

| Réglage d'un lieu | Conseil |
|---|---|
| **Nom** | par exemple *Maison*, ou votre prénom pour un téléphone ; les entités portent ce nom |
| **Lieu** | la maison, une personne ou un téléphone (les heures et la qibla suivent sa position et sont recalculées dès qu'elle bouge), ou des coordonnées personnalisées sur la carte |
| **Méthode de calcul** | prenez celle de votre mosquée ou de l'organisme officiel de votre pays (en France : souvent `france`, UOIF 12°) |
| **Asr** | chaféite, malékite, hanbalite (ombre = 1×) ou hanafite (ombre = 2×, plus tard) |
| **Hautes latitudes** | limite du Fajr et de l'Isha quand la nuit est courte : milieu de la nuit (par défaut, comportement des versions précédentes), septième de la nuit ou angle du crépuscule. Dans les cercles polaires, les horaires du jour le plus proche avec un lever et un coucher du soleil sont utilisés |
| **Angles Fajr / Isha** | seulement avec la méthode « Personnalisée » |
| **Ajuster les heures** | minutes à ajouter ou retirer à chaque prière, pour coller à l'horaire de votre mosquée |
| **Imsak** | minutes avant le Fajr (10 par défaut ; 0, 15 ou 20 selon les mosquées) |
| **Iqama** | minutes entre l'adhan et l'iqama (10 ; 5 pour Maghrib et Isha) |
| **Heure du Jumu'a** | heure de la prière du vendredi à votre mosquée ; vide : l'heure de Dhuhr |
| **Moments makruh** | durée des moments après le lever du soleil, avant midi et avant le coucher |

| Réglage commun (Configurer) | Conseil |
|---|---|
| **Langue des noms de mois et d'événements** | voir [§ 5](#5-langue-des-noms-hégiriens) |
| **Décalage de la date hégirienne** | −2 à +2 jours si votre pays suit l'observation de la lune |
| **Début du jour hégirien** | **Maghrib** (par défaut pour les nouvelles entrées) : la date hégirienne change au coucher du soleil et les nuits (Laylat al-Qadr, al-Barā'a, al-Isrā', dix dernières nuits) commencent la veille au soir. **Minuit** : comportement d'avant la 2.3, conservé pour les entrées existantes |
| **Compter les jeûnes déconseillés** | activé par défaut : le jour du doute et le vendredi ou le samedi jeûnés seuls sont signalés makrouh par le capteur Jeûne interdit. Les écoles divergent sur ces jours |
| **Événements supplémentaires** | Tasu'a, jour de Tarwiya et jours de Tachriq (activés par défaut) ; jours blancs, lundis et jeudis, six jours de Chawwal et nuits impaires des dix dernières (désactivés par défaut, car ils reviennent chaque semaine ou chaque mois) |

Méthodes disponibles (angles dans le [README](../../README.md#calculation-methods)) : `isna`, `moonsighting`, `mwl`, `makkah`, `egypt`, `karachi`, `kuwait`, `qatar`, `dubai`, `singapore`, `jakim`, `kemenag`, `france`, `france_15`, `france_18`, `turkey`, `algeria`, `tunisia`, `morocco`, `russia`, `tehran`, `jafari`, `london`, `custom`.

## 3. La carte

Modifier un tableau de bord → **Ajouter une carte** → **Muslim Calendar**, puis tout se règle dans l'éditeur visuel :

- **Lieu** : depuis la 2.5, chaque lieu (Maison, Moi…) a son appareil ; choisissez celui que la carte affiche. Mettez deux cartes côte à côte pour suivre la maison et un téléphone.
- **Horaires affichés** : Imsak, Chourouq et Tahajjud s'ajoutent ou se retirent ; l'iqama peut s'afficher sous chaque prière ; le vendredi, le Jumu'a remplace Dhuhr (l'heure réglée pour le lieu, sinon Dhuhr).
- **Frise de la journée** : 24 heures avec les prières, l'heure actuelle et les trois moments makrouh hachurés (lever, zénith, coucher), tels que réglés pour le lieu. Une ligne signale le moment makrouh en cours et jusqu'à quand. Toucher la frise affiche l'heure d'une prière ou d'un moment makrouh (pratique sur téléphone).
- **En-tête** : le lieu, et son fuseau horaire quand il diffère de celui de Home Assistant (`Jakarta · UTC+7` en voyage). La Qibla est sur la rangée de la date hégirienne (`show_qibla: false` la masque).
- **Ramadan** : pendant le Ramadan (ou tous les jours avec `ramadan_mode: on`), le jour du Ramadan, un compte à rebours de l'iftar ou de l'imsak, les deux heures, et la nuit sacrée (Laylat al-Qadr, dix dernières nuits…).
- **Jeûne** : hors Ramadan, une ligne quand le jeûne est recommandé aujourd'hui ou demain (lundi, jours blancs, Arafat…, avec l'imsak du lendemain), interdit (Aïds, Tachriq) ou déconseillé (s'il est compté dans les réglages).
- **Vue mois** : le bouton à côté de l'horloge (ou `view: month`) affiche le tableau des horaires du mois, avec la date hégirienne, les vendredis et le jour en cours marqués, mois précédent et suivant, et un bouton **Imprimer** (A4, une page). Le bouton **Ramadan** affiche le tableau du 1er au dernier jour du Ramadan, corrections d'observation comprises. Les horaires viennent de l'action `get_times`, exactement comme les capteurs. L'impression fonctionne depuis un navigateur ; l'application mobile peut ne pas ouvrir la fenêtre d'impression.
- **Tailles** : compacte (une ligne d'horaires et la prochaine prière), normale, ou grande pour une tablette murale. Sur une colonne large, les horaires passent seuls sur une ligne.

La carte suit la langue et le thème de Home Assistant. Elle retrouve seule les entités du lieu, même renommées.

```yaml
type: custom:muslim-calendar-card
device: <id de l'appareil> # lieu (un appareil par lieu) : le premier par défaut
view: day                  # day, month ou ramadan (tableaux imprimables)
size: normal               # compact, normal ou large (tablette)
times: [fajr, shuruq, dhuhr, asr, maghrib, isha]  # aussi : imsak, tahajjud
show_iqamah: false         # iqama sous chaque prière
show_jumua: true           # Jumu'a à la place de Dhuhr le vendredi
show_location: false       # nom du lieu en haut de la carte
show_clock: true
show_timeline: true        # frise de la journée
show_makruh: true          # moments makrouh sur la frise, et celui en cours
show_fasting: true         # jeûne recommandé ou interdit, aujourd'hui et demain
ramadan_mode: auto         # auto (pendant le Ramadan), on (tous les jours) ou off
show_events: true
events_count: 2            # 1 à 5
show_qibla: true
```

Les tableaux de bord qui utilisent encore `custom:prayer-horizon-card` continuent de fonctionner, mais ce nom n'est gardé que pour la compatibilité : modifiez la carte en YAML et remplacez `type: custom:prayer-horizon-card` par `type: custom:muslim-calendar-card` (mêmes options) pour profiter de l'éditeur visuel.

## 4. Les capteurs

| Capteur | État | Utile pour |
|---|---|---|
| Fajr, Chourouq, Dhuhr, Asr, Maghrib, Isha | heure du jour | déclencher l'adhan |
| Iqama Fajr… Isha | heure de l'iqama | rappel avant l'iqama |
| Imsak | quelques minutes avant Fajr (réglable, 10 par défaut) | suhur pendant le Ramadan |
| Tahajjud | début du dernier tiers de la nuit | réveil pour la prière de nuit |
| Prochaine prière | `Fajr`… `Isha` | attributs `next_prayer_key`, `next_prayer_name`, `next_prayer_time`, `next_prayer_minutes_until`, `next_prayer_iqamah` |
| Heure de la prochaine prière | `HH:MM` | affichage |
| Imsak de demain, Prières de demain | heures de demain | préparer le réveil |
| Date hégirienne (et de demain) | `21 Joumada al-Akhira 1448` | affichage ; attributs `hijri_day`, `hijri_month`, `hijri_year`, `hijri_date_arabic`… |
| Mois hégirien | `ramadan`, `shawwal`… (affiché traduit) | automatisations du Ramadan |
| Prochains mois | prochain mois hégirien | attribut `month_<mois>` : date de début |
| Événements | prochain événement | attributs `next_event_name`, `next_event_date`, `event_<événement>` ; depuis la 2.3 `next_event_start`, `next_event_end` (une nuit commence au Maghrib de la veille) et `next_event_night` |
| Moment makruh (capteur binaire) | activé pendant un moment makruh | attribut `current` : `tulu`, `istiwa` ou `ghurub` |
| Direction de la qibla | degrés depuis le nord | |
| Événements islamiques (calendrier) | événements et débuts de mois | calendrier de Home Assistant |
| Minutes avant l'iftar, Minutes avant l'imsak | minutes jusqu'au prochain Maghrib et au prochain imsak, tous les jours | comptes à rebours pour le Ramadan, les jeûnes sunna et les jours rattrapés ; attributs `time`, `date`, `ramadan`, `recommended`, `reasons`, `forbidden` |
| Jeûne interdit (capteur binaire) | activé les deux Aïds et les jours de Tachriq (`kind` : `haram`) ; avec l'option *Compter les jeûnes déconseillés*, aussi le jour du doute (30 Chaabane) et un vendredi ou un samedi sans jeûne sunna propre (`kind` : `makruh`) | attributs `reason`, `kind`, `tomorrow`, `next_date`, `next_reason`, `upcoming` (les prochains jours interdits, sur environ un an) |
| Jumu'a | heure de la prochaine prière du vendredi (l'heure réglée, sinon Dhuhr) | rappel le vendredi |
| Jeûne recommandé (capteur binaire) | activé quand jeûner aujourd'hui est sunna : lundi, jeudi, jours blancs, Tasu'a, Achoura, premiers jours de Dhou al-Hijja, Arafat, six jours de Chawwal | attributs `reasons`, `tomorrow`, `tomorrow_reasons` ; désactivé pendant le Ramadan et les jours où le jeûne est interdit (Aïds, Tachriq) |
| Ramadan (capteur binaire) | activé pendant le Ramadan, dès le Maghrib de la veille si le jour commence au Maghrib | attributs `day`, `last_ten_nights`, `fasting_today`, `fasting_tomorrow` |
| Nuit sacrée (capteur binaire) | activé du Maghrib au Fajr de Laylat al-Qadr, al-Barā'a, al-Isrā', des dix dernières nuits (et des nuits impaires si activées) | attribut `name` |
| Adhan, Iqama (entités événement) | se déclenchent à chaque adhan et iqama | attribut `event_type` : `fajr`… `isha`, `jumua` le vendredi |

Les heures sont de vrais horodatages : utilisez-les directement dans un
déclencheur « heure » (`at: sensor.…_fajr`), avec un décalage si besoin.

## 5. Langue des noms hégiriens

Le réglage **Langue des noms de mois et d'événements** choisit la langue de
l'**état** des capteurs Date hégirienne, Prochains mois, Événements et du
calendrier : français, anglais, arabe ou indonésien (par défaut, la langue
de Home Assistant). Par exemple, en arabe : `21 جمادى الآخرة 1448 هـ`.

Les **attributs** restent en anglais pour que les automatisations ne
dépendent pas de la langue, et les noms arabes sont toujours dans
`hijri_date_arabic`, `hijri_month_arabic` et `next_event_arabic`.

> Dans une automatisation, testez le capteur **Mois hégirien** (`ramadan`)
> ou les attributs, jamais l'état traduit d'une date.

## 6. Automatisations : l'adhan et le reste

Remplacez `muslim_calendar` par le nom de votre appareil dans les
identifiants (Paramètres → Entités). Pour un fichier audio, déposez-le dans
**Médias → Médias locaux** (dossier `media/` de Home Assistant).

### Adhan joué par l'intégration (2.7, sans automatisation)

Dans les réglages du lieu (⋮ → **Reconfigurer**), ouvrez la section
**Adhan** : choisissez les **lecteurs**, l'**adhan** (et, si vous le
souhaitez, un **adhan du Fajr** différent) dans vos médias, et un **volume**
(0 garde le volume du lecteur ; sinon il est rétabli à la fin de l'adhan).

Chaque champ accepte **plusieurs fichiers** : l'un d'eux est tiré au
hasard à chaque fois, pour varier les appels. **Adhan du Fajr** … **Adhan
du Jumu'a** donnent à une prière ses propres adhans (sinon ceux par défaut),
et **Appel à l'iqama** est joué à l'iqama, avec un interrupteur **Appel
iqama Fajr** … **Isha** par prière.

Chaque prière a un interrupteur **Adhan Fajr** … **Adhan Isha** (et
**Adhan Jumua**, désactivé par défaut puisque le Dhuhr est déjà joué le
vendredi) : désactivez-en un pour sauter cet adhan, depuis un tableau de bord
ou une automatisation. Pour tester, lancez l'action **Muslim Calendar :
Jouer l'adhan** (`muslim_calendar.play_adhan`).

Une enceinte qui gère les annonces (Sonos, Music Assistant, ESPHome, Google
Cast…) met sa musique en pause et la reprend ensuite. Un autre lecteur en
train de jouer est mis en pause, et le reste.

Depuis la 3.0, lumières, volets, télé et notification se règlent aussi
dans l'intégration (ci-dessous). Les automatisations qui suivent restent
utiles pour le reste, ou pour jouer l'adhan à votre façon.

### Actions à chaque prière (3.0, sans automatisation)

Sur la page de l'intégration, **Ajouter une action de prière** crée une
règle : un **lieu**, une **prière** (Fajr, Chourouq, Dhuhr, Asr, Maghrib,
Isha ou Jumu'a), un **moment** et des **actions**. Le moment est l'adhan,
l'iqamah (pour les cinq prières), ou **avant ou après la prière** avec un
**décalage** en minutes depuis l'adhan (−15 : un quart d'heure avant
Maghrib ; 30 : Isha + 30 minutes). Les actions s'écrivent dans l'éditeur des
scripts : lumières, scènes, scripts, `automation.turn_on`, conditions,
délais… Chourouq n'a pas d'adhan, mais c'est le moment d'ouvrir les volets
ou d'éteindre les lumières de l'aube.

Ajoutez autant de règles que vous voulez, plusieurs par prière si besoin ;
chacune se modifie ou se supprime depuis son menu ⋮. Les actions partent
**en même temps que l'adhan**, en arrière-plan : elles ne le retardent
jamais, et une action qui échoue est notée dans le journal sans arrêter
l'adhan, la notification ni les actions suivantes. Avec **Seulement si
l'adhan de la prière est activé** (coché par défaut), l'interrupteur
**Adhan Fajr** d'une chambre coupe aussi ses actions. Comme pour les
événements, une prière passée pendant que Home Assistant était arrêté ne
déclenche rien au démarrage.

Exemple : allumer la terrasse à Maghrib et l'éteindre à Isha + 30 minutes,
deux règles avec ces actions :

```yaml
# Maghrib · adhan
- action: light.turn_on
  target:
    entity_id: light.terrasse
# Isha, décalage 30
- action: light.turn_off
  target:
    entity_id: light.terrasse
```

Variables utilisables dans les modèles : `prayer` (`fajr` … `isha`,
`shuruq`, `jumua`), `prayer_name` (nom traduit), `prayer_label` (icône et
nom, par exemple `🌇 Maghrib`), `kind` (`adhan`, `iqamah`, `offset`),
`offset`, `time` (heure de la prière), `at` (heure du moment : l'iqamah, ou
la prière décalée), `location`, `adhan_enabled`, `hijri_date` et
`next_prayer` (`prayer`, `name`, `time`). Le nombre d'exécutions, la
dernière exécution et la dernière erreur de chaque règle sont dans les
diagnostics de l'intégration ; chaque exécution apparaît dans le journal de
bord sous le nom de la règle.

> **Volets et rideaux pilotés au soleil** (Adaptive Cover Pro et
> intégrations semblables) : une commande directe `cover.close_cover` y est
> vue comme une **dérogation manuelle**, qui suspend l'automatisme pendant
> un moment. Passez plutôt par l'intégration des volets : coupez son
> contrôle automatique puis fermez, appuyez sur son bouton « appliquer la
> position », ou appelez un script à vous qui fait l'un ou l'autre :
>
> ```yaml
> # Maghrib · adhan : fermer sans déclencher de dérogation
> - action: switch.turn_off          # contrôle automatique des volets
>   target:
>     entity_id: switch.volets_salon_automatic_control
> - action: cover.close_cover
>   target:
>     entity_id: cover.volets_salon
> # Fajr : rendre la main à l'automatisme
> - action: switch.turn_on
>   target:
>     entity_id: switch.volets_salon_automatic_control
> ```
>
> Les noms d'entités dépendent de votre intégration de volets.

### Notification texte à l'adhan (3.0)

La section **Notification** du lieu envoie un message à l'adhan :

- **Entités de notification** : une ou plusieurs entités `notify` (envoi
  avec `notify.send_message` : Telegram, application mobile, e-mail… quand
  leur intégration crée des entités notify) ;
- **Ou une action** : un script à vous, ou `telegram_bot.send_message` avec
  des options ; le texte est dans la variable `message` ;
- **Quand** : l'adhan ou l'iqamah de chaque prière. Par défaut, l'adhan des
  cinq prières, pas Jumu'a (Dhuhr sonne déjà le vendredi), et seulement si
  l'adhan de la prière est activé ;
- **Message à l'adhan** (par défaut
  `🕌 Adhan · {{ prayer_label }} · {{ time.strftime('%H:%M') }}`) et
  **message à l'iqamah**, avec les variables ci-dessus ;
- **Ajouter les noms indonésiens et malais** : `🌌 Fajr (Subuh)`,
  `☀️ Dhuhr (Zuhur)`, `🌙 Isha (Isya)` ;
- **Rappel avant l'adhan** (en minutes, 0 : aucun) et son message ;
- **Horaires du jour à** : une heure à laquelle envoyer les horaires du
  jour en un message.

Le message part en arrière-plan, sans retarder l'adhan, et un envoi qui
échoue est retenté (3 tentatives à 10 secondes d'écart).

### Mettre la télé en pause pendant l'adhan (3.0)

Dans la section **Adhan**, **Autres lecteurs à mettre en pause** met en
pause chacun de ces lecteurs (une télé, une autre enceinte) s'il est en
lecture au moment de l'adhan. Avec **Reprendre après l'adhan**, ils
reprennent quand l'adhan se termine (au plus 7 minutes) ; sinon ils restent
en pause, à reprendre à la main.

### Adhan avec les événements de prière (le plus simple)

À chaque adhan et iqama, l'intégration émet l'événement
`muslim_calendar_prayer` (`prayer`, `kind` : `adhan` ou `iqamah`,
`location`, `time`) et les entités événement **Adhan** et **Iqama** du lieu
changent. Une seule automatisation couvre toutes les prières, Fajr compris :

```yaml
alias: "Adhan"
triggers:
  - trigger: state
    entity_id: event.maison_adhan
    not_from: unavailable
actions:
  - action: media_player.play_media
    target:
      entity_id: media_player.salon
    data:
      media_content_id: >-
        media-source://media_source/local/{{ 'adhan_fajr.mp3'
        if trigger.to_state.attributes.event_type == 'fajr' else 'adhan.mp3' }}
      media_content_type: music
```

Avec l'événement du bus, pour l'iqama de n'importe quel lieu :

```yaml
triggers:
  - trigger: event
    event_type: muslim_calendar_prayer
    event_data:
      kind: iqamah
```

### Rappel de jeûne la veille au soir

```yaml
alias: "Jeûne sunna demain"
triggers:
  - trigger: time
    at: "21:00:00"
conditions:
  - condition: state
    entity_id: binary_sensor.maison_jeune_recommande
    attribute: tomorrow
    state: true
actions:
  - action: notify.notify
    data:
      message: >-
        Jeûne recommandé demain :
        {{ state_attr('binary_sensor.maison_jeune_recommande', 'tomorrow_reasons') | join(', ') }}
```

### Un tableau mensuel avec `get_times`

L'action `muslim_calendar.get_times` renvoie les horaires d'un ou plusieurs
jours (jusqu'à 366), pour un lieu (`device_id`) ou tous, avec les iqamas,
l'imsak, la date hégirienne et le Jumu'a. `muslim_calendar.get_hijri` renvoie
la date hégirienne d'un jour, ses événements et si le jeûne est recommandé.

```yaml
action: muslim_calendar.get_times
data:
  date: "2027-02-01"
  days: 28
response_variable: horaires
```


### Adhan sur une enceinte, à chaque prière

```yaml
alias: "Adhan"
triggers:
  - trigger: time
    at: sensor.muslim_calendar_dhuhr
  - trigger: time
    at: sensor.muslim_calendar_asr
  - trigger: time
    at: sensor.muslim_calendar_maghrib
  - trigger: time
    at: sensor.muslim_calendar_isha
actions:
  - action: media_player.play_media
    target:
      entity_id: media_player.salon
    data:
      media_content_id: media-source://media_source/local/adhan.mp3
      media_content_type: music
```

Pour Fajr, faites une seconde automatisation avec un adhan propre au Fajr
(*as-salātu khayrun min an-nawm*) et un volume plus bas, par exemple en
ajoutant avant la lecture :

```yaml
  - action: media_player.volume_set
    target:
      entity_id: media_player.chambre
    data:
      volume_level: 0.25
```

### Allumer une lumière et couper la télé à l'adhan

```yaml
alias: "Adhan : lumière et télé"
triggers:
  - trigger: time
    at: sensor.muslim_calendar_maghrib
actions:
  - action: light.turn_on
    target:
      entity_id: light.salon
  - action: media_player.media_pause
    target:
      entity_id: media_player.television
```

### Rappel 15 minutes avant la prochaine prière

```yaml
alias: "Prière dans 15 minutes"
triggers:
  - trigger: numeric_state
    entity_id: sensor.muslim_calendar_next_prayer
    attribute: next_prayer_minutes_until
    below: 15
actions:
  - action: notify.notify
    data:
      message: >-
        {{ state_attr('sensor.muslim_calendar_next_prayer', 'next_prayer_name') }}
        dans {{ state_attr('sensor.muslim_calendar_next_prayer', 'next_prayer_minutes_until') }} minutes
```

### Ramadan : réveil pour le suhur

```yaml
alias: "Suhur"
triggers:
  - trigger: time
    at: sensor.muslim_calendar_imsak
    offset: "-00:45:00"
conditions:
  - condition: state
    entity_id: sensor.muslim_calendar_hijri_month
    state: ramadan
actions:
  - action: light.turn_on
    target:
      entity_id: light.cuisine
```

### Décorations allumées pendant tout le Ramadan

```yaml
alias: "Lanternes du Ramadan"
triggers:
  - trigger: state
    entity_id: sensor.muslim_calendar_hijri_month
actions:
  - action: >-
      {{ 'switch.turn_on' if trigger.to_state.state == 'ramadan' else 'switch.turn_off' }}
    target:
      entity_id: switch.lanternes
```

### Lier à Halaqa

Avec l'intégration [Halaqa](https://github.com/lunarok/ha-halaqa), lancez
l'écoute en boucle du passage à mémoriser 20 minutes après Fajr :

```yaml
alias: "Hifz après Fajr"
triggers:
  - trigger: time
    at: sensor.muslim_calendar_fajr
    offset: "00:20:00"
actions:
  - action: halaqa.play
    data:
      device_id: <équipement hifz>
```

## 7. Assist : posez vos questions à voix haute

Demandez à Assist, en français, anglais, indonésien ou arabe :

- « À quelle heure est Asr ? » (aussi le Fajr, l'imsak, le lever du soleil,
  la Joumou'a…) : la prochaine, celle de demain si celle du jour est passée ;
- « Quelle est la prochaine prière ? » ;
- « Quelle est la date hégirienne ? » ;
- « Quand commence le Ramadan ? » (aussi l'Aïd al-Fitr, l'Aïd al-Adha,
  Arafat, le nouvel an hégirien, Achoura, le Mawlid, Isra et Mi'raj, la nuit
  du milieu de Chaabane, Laylat al-Qadr).

Avec plusieurs lieux, la réponse donne l'heure de chacun.

- **Agent local de Home Assistant** : l'option **Phrases Assist** (activée
  par défaut, dans les options de l'intégration) écrit le fichier
  `custom_sentences/<langue>/muslim_calendar.yaml` dans votre configuration.
  Pour adapter les phrases, supprimez la première ligne du fichier
  (`# Managed by Muslim Calendar`) : il ne sera plus jamais modifié.
- **Agent IA** (OpenAI, Anthropic, Google…) : rien à faire, les questions
  sont des outils de l'API Assist.

## 8. Questions fréquentes

**Les heures diffèrent de celles de ma mosquée.**
Vérifiez la méthode de calcul et l'Asr, puis ajustez chaque prière de
quelques minutes dans **Ajuster les heures**.

**La date hégirienne a un jour d'écart.**
Utilisez le **décalage de la date hégirienne** (±1 ou ±2 jours).

**Le Ramadan (ou l'Aïd) est annoncé un autre jour que le calcul.**
Fixez ce mois seul avec l'action `muslim_calendar.set_month_start` (Outils de
développement → Actions) : année et mois hégiriens, et date du 1er. Les autres
mois gardent le calcul ; sans date, retour au calcul.

```yaml
action: muslim_calendar.set_month_start
data:
  hijri_year: 1448
  hijri_month: 9
  date: "2027-02-09"
```

**L'Asr de ma mosquée est quelques minutes plus tard.**
Certains horaires publiés donnent l'Asr 1 à 6 minutes plus tard selon la
saison, alors que les autres prières concordent. Ajoutez quelques minutes à
l'Asr (par exemple +3) dans **Ajuster les heures**.

**Les heures suivent un téléphone mais ne bougent pas.**
La position est suivie en direct (à partir d'un déplacement d'environ 1 km). Vérifiez que le traqueur du téléphone a
des coordonnées (une zone sans GPS n'en a pas).

**La carte ne s'affiche pas après une mise à jour.**
Videz le cache du navigateur (ou de l'application mobile).

**Je voyage : les horaires me suivent, mais les heures semblent fausses.**
Depuis la 2.7.2, un lieu qui suit une personne ou un téléphone (ou des
coordonnées personnalisées) prend le fuseau horaire de l'endroit où il se
trouve, déduit hors ligne de sa position : sa journée, ses horaires et la
carte suivent l'heure locale. Home Assistant affiche toutefois les capteurs
horodatés dans son propre fuseau : à Jakarta, un Fajr à 5 h 30 heure locale
apparaît à 23 h 30 (heure de Paris) sur la page de l'entité. L'attribut
`local_time` donne `05:30`, avec `time_zone` (`Asia/Jakarta`) ; la carte et
Assist utilisent l'heure locale.

---

Méthodes, attributs détaillés et développement : voir le
[README](../../README.md). Un problème, une idée ?
[Ouvrez un ticket](https://github.com/lunarok/muslim_calendar/issues).
