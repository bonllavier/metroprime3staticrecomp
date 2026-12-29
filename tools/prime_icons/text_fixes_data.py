"""Corrections for the localized text of the USA discs (RM3E01 and Trilogy R3ME01), read by text_fixes.py.

Everything here was written for the port. The European discs (RM3P01, R3MP01) were only used to find
what was wrong; nothing is copied from them, and the runtime never reads them. Official names of
places and creatures are kept as each language calls them.

Three kinds of rules, per language (GERM, FREN, SPAN, ITAL):
- FRAGMENTS: a short fragment and its correction, applied to every string of that language where the
  fragment appears at word boundaries.
- SCOPED: the same, limited to one string ("ASSETID#index") or one table ("ASSETID"); a "RM3E01:" or
  "R3ME01:" prefix limits it to one disc (SCOPED and WHOLE), when the same text needs another
  correction, or none, on the other disc.
- WHOLE: the string "ASSETID#index" is replaced as a whole, but only if it contains the short guard
  (so another disc revision with a different text at that index is left alone). A plain text keeps
  the original's leading formatting tags (&just=center; ...) and final newline; ('raw', text) is used
  as written.
"""

FRAGMENTS = {
    'SPAN': [
        # Left in English.
        ('Red Phaazoid&pop;', 'Phaazoide carmesí&pop;'),
        ('Phazite Armored Trooper&pop;', 'Soldado de phazita&pop;'),
        ('&just=left;la armadura de Phazita', '&just=left;La armadura de phazita'),
        ('INFORMATION:', 'DATOS:'),
        ('Punto de Enganche Point', 'Punto de Enganche'),
        ('al Stick de Control', 'la Palanca de Control'),
        ('el Stick de Control', 'la Palanca de Control'),
        ('Toggle Bookmark', 'Cambiar marcador'),
        ('Mounted Blast Shield', 'Escudo fijo'),
        ('Planet Tallon IV', 'Planeta Tallon IV'),
        ('Heavy Galactic Federation Crate', 'Contenedor pesado de la Federación'),
        ('&space;Restore Default&space;', '&space;Valores predeterminados&space;'),
        ('[ Bonus Gallery ]', '[ Galería de extras ]'),
        ('&space;Locked&pop;', '&space;Bloqueado&pop;'),
        ('&space;Stop&endlink;', '&space;Parar&endlink;'),
        ('&space;Play&endlink;', '&space;Oír&endlink;'),
        ('&space;View&endlink;', '&space;Ver&endlink;'),
        # Typos and missing accents.
        ('via satélite', 'vía satélite'), ('Phazee', 'Phaaze'), ('Bryo', 'Bryyo'), ('Bryonnis', 'Bryyonnis'),
        ('Cieloab', 'Cielolab'), ('Elyssia', 'Elysia'), ('Gohr', 'Ghor'), ('Pazhita', 'Phazita'),
        ('laviatán', 'leviatán'), ('extramadamente', 'extremadamente'), ('enegía', 'energía'),
        ('ultraresistente', 'ultrarresistente'), ('repitilicus', 'reptilicus'), ('faacultad', 'facultad'),
        ('arrrogante', 'arrogante'), ('solitatario', 'solitario'), ('kinéticos', 'cinéticos'),
        ('sobreexposión', 'sobreexposición'), ('alimeta', 'alimenta'), ('dfue', 'fue'), ('brites', 'brotes'),
        ('almecenamiento', 'almacenamiento'), ('ujna', 'una'), ('no stá', 'no está'), ('anteriosres', 'anteriores'),
        ('permanerce', 'permanecer'), ('espacieles', 'espaciales'), ('enfretamiento', 'enfrentamiento'),
        ('confirmarion', 'confirmaron'), ('camarotas', 'camarotes'), ('regaloGift', 'regalo'), ('vuelte', 'vuelve'),
        ('cominucarse', 'comunicarse'), ('informacióon', 'información'), ('ontener', 'obtener'),
        ('accededar', 'acceder'), ('punte', 'puente'), ('desvastador', 'devastador'), ('Puerte', 'Puerta'),
        ('puerte', 'puerta'), ('suelen mostran', 'suelen mostrar'), ('envia', 'envía'), ('golem', 'gólem'),
        ('Golem', 'Gólem'), ('Golems', 'Gólems'), ('La bese', 'La base'), ('Barrra', 'Barra'),
        ('las arms de', 'las armas de'), ('conctada', 'conectada'), ('rampla', 'rampa'), ('macanismo', 'mecanismo'),
        ('sindica', 'indica'), ('la victima', 'la víctima'), ('extraido', 'extraído'), ('concta', 'conecta'),
        ('electricos', 'eléctricos'), ('regista', 'registra'), ('energénicas', 'energéticas'),
        ('abjetivos', 'objetivos'), ('cuénto', 'cuánto'), ('Defiendela', 'Defiéndela'), ('la NF Olimpo', 'la NFG Olimpo'),
        ('acabo cayendo', 'acabó cayendo'), ('se estrello', 'se estrelló'), ('600 llego', '600 llegó'),
        ('ciencia dejo de', 'ciencia dejó de'), ('tendríamos accedo', 'tendríamos acceso'),
        ('el informa', 'el informe'), ('este informa', 'este informe'), ('Informa de estado', 'Informe de estado'),
        ('por método convencionales', 'por métodos convencionales'),
    ],
    'FREN': [
        ('Gragnol Adult', 'Gragnol adulte'),
        ('complétement', 'complètement'), ('recommendé', 'recommandé'), ('recommendée', 'recommandée'),
        ('recommendées', 'recommandées'), ('Puit de', 'Puits de'), ('miliers', 'milliers'), ('organsime', 'organisme'),
        ("d'arbordage", "d'abordage"), ('attibuts', 'attributs'), ('souffre&pop;', 'soufre&pop;'),
        ("piel d'énergie", "pile d'énergie"), ('inconu', 'inconnu'), ('la scienc,', 'la science,'),
        ("J'ai construis", "J'ai construit"), ('succés', 'succès'), ('developpement', 'développement'),
        ('poursuivimes', 'poursuivîmes'), ('traîté', 'traité'), ('platefrome', 'plateforme'), ('Cèlestius', 'Célestius'),
        ('sécuríté', 'sécurité'), ('ingénieurie', 'ingénierie'), ("jusqu'á", "jusqu'à"), ('les cables', 'les câbles'),
        ('retractée', 'rétractée'), ('Ceci représenté', 'Ceci représente'), ('Il ne nous fallu', 'Il ne nous fallut'),
        ("en s'adaptant", "en m'adaptant"), ('détruisants', 'détruisant'),
        ('peuvent être soulevé par', 'peuvent être soulevés par'), ("avons été témoin d'", "avons été témoins d'"),
    ],
    'GERM': [
        ('Morphology:', 'Morphologie:'), ('Extras-Menu', 'Extras-Menü'), ('Piraten-Hussar', 'Piraten-Husar'),
        ('Hussaren', 'Husaren'), ('Aktualisierte Statusbericht', 'Aktualisierter Statusbericht'),
        ('Metroid-Project', 'Metroid-Projekt'),
        ('Verteidgungssystems', 'Verteidigungssystems'), ('Verteidgungssysteme', 'Verteidigungssysteme'),
        ('Voteil', 'Vorteil'), ('erinneren', 'erinnern'), ('ausgreift', 'ausgereift'), ('Luftwabwehr', 'Luftabwehr'),
        ('Überadung', 'Überladung'), ('Phazooid', 'Phaazoid'), ('Materialen', 'Materialien'), ('Föderarion', 'Föderation'),
        ('großere', 'größere'), ('vorrüber', 'vorüber'), ('vorrübergehend', 'vorübergehend'),
        ('Verletzungsfgefahr', 'Verletzungsgefahr'), ('Ebenblider', 'Ebenbilder'), ('Korrakks', 'Korakks'),
        ('emfindlich', 'empfindlich'), ('konstuiert', 'konstruiert'), ('ein Schwam', 'ein Schwarm'),
        ('Aglität', 'Agilität'), ('widerstandfähig', 'widerstandsfähig'), ('Offensichtilich', 'Offensichtlich'),
        ('Enwicklungsteams', 'Entwicklungsteams'), ('gifitge', 'giftige'), ('morpende', 'morphende'),
        ('Bedrophung', 'Bedrohung'), ('Degenaration', 'Degeneration'), ('Kriminiellen', 'Kriminellen'),
        ('Erfassungsystem', 'Erfassungssystem'), ('Charaktersitk', 'Charakteristik'), ('im Nachkampf', 'im Nahkampf'),
        ('von unschätzbaren Wert', 'von unschätzbarem Wert'), ('hochentwicklte', 'hochentwickelte'),
        ('widerstandsfähgien', 'widerstandsfähigen'), ('duch', 'durch'),
        ('mit hochfrequentem Beam-Waffen', 'mit hochfrequenten Beam-Waffen'), ('Exemplate', 'Exemplare'),
        ('Satelliteninformation zeigen', 'Satelliteninformationen zeigen'), ('Galactische', 'Galaktische'),
        ('diesen Rückschlagen', 'diesen Rückschlägen'), ('in die Barberei', 'in die Barbarei'), ('Loyaliät', 'Loyalität'),
        ('Kampfapells', 'Kampfappells'), ('nichts entgegensetzen', 'nichts entgegenzusetzen'),
        ('radioktives', 'radioaktives'), ('Freudesgesängen', 'Freudengesängen'), ('Mermale', 'Merkmale'),
        ('gößte', 'größte'), ('föderierten Freunden bei', 'föderierten Freunde bei'),
        ('Observationssatteliten', 'Observationssatelliten'), ('Postionen', 'Positionen'),
        ('als Kopfjäger', 'als Kopfgeldjäger'), ('Idividuums', 'Individuums'), ('Traningsdrohnen', 'Trainingsdrohnen'),
        ('Wilkommen', 'Willkommen'), ('Übebrückung', 'Überbrückung'), ('Wrack einers', 'Wrack eines'),
        ('Austretrendes', 'Austretendes'), ('voll auslastet', 'voll ausgelastet'), ('Waffenystem', 'Waffensystem'),
        ('erneut aktiveren', 'erneut aktivieren'), ('Fließgeschwindgkeit', 'Fließgeschwindigkeit'),
        ('Errrichtung', 'Errichtung'), ('Stillegung', 'Stilllegung'), ('angrenzendas', 'angrenzenden'),
        ('Expresss', 'Expresses'), ('ziwschen', 'zwischen'), ('Pilzssporen', 'Pilzsporen'), ('übermittlen', 'übermitteln'),
        ('Rundass', "Rundas'"), ('Magnetischiene', 'Magnetschiene'), ('ausgerichtetet', 'ausgerichtet'),
        ('Seite zu kampfen', 'Seite zu kämpfen'), ('weich Körpermasse', 'weiche Körpermasse'),
        ('Gemäß der Sicherheitsprotokoll', 'Gemäß dem Sicherheitsprotokoll'),
    ],
    'ITAL': [
        # Left in English.
        ('Multi-Lock Blast Shield', 'Scudo Raggi multiblocco'), ('Mounted Blast Shield', 'Scudo Raggi fisso'),
        ('Zipline Cable', 'Cavo della Funivia'),
        ('Data moved to Logbook for review.', 'Dati scaricati nel Registro per ulteriore consultazione.'),
        ('&else;Energy Cell&endif;', '&else;Nucleo Energia&endif;'), ('Vehicle: T.T.C.', 'Veicolo: T.T.C.'),
        ('Cavern Metroid', 'Grotta Metroid'), ('Press&image=', 'Premi &image='),
        ('Tieni premuto Hold &image', 'Tieni premuto &image'),
        ('&space;Stop&endlink;', '&space;Ferma&endlink;'), ('&space;Play&endlink;', '&space;Ascolta&endlink;'),
        # Typos.
        ('antiaree', 'antiaeree'), ('Phazee', 'Phaaze'), ('porterla', 'poterla'), ('La boma', 'La bomba'),
        ('Perquisicilo', 'Perquisiscilo'), ('acciacio', 'acciaio'), ('Il terminal controlla', 'Il terminale controlla'),
        ('Nuogolobot', 'Nugolobot'), ('riempendo', 'riempiendo'), ('immagazinato', 'immagazzinato'),
        ('immagazinata', 'immagazzinata'), ('insaguinato', 'insanguinato'), ('primative', 'primitive'),
        ('sono statti', 'sono stati'), ('retrattitili', 'retrattili'), ('sufficiente pe distruggerlo', 'sufficiente per distruggerlo'),
        ('parete rocciose', 'parete rocciosa'), ('chiuoa', 'chiuso'), ('Multi torretta', 'Multitorretta'),
        ("per l'AU.", "per l'UA."),
    ],
}

# Trilogy's menu (fe/GuiDVD.PAK, table 3F89B06D5E684C6A) was left mostly in English in every language.
_MENU = '3F89B06D5E684C6A'
_MENU_NAMES = [  # English, German, French, Spanish, Italian
    ('[ Play Game ]', '[ Spielen ]', '[ Jouer ]', '[ Continuar partida ]', '[ Gioca ]'),
    ('[ Start Game ]', '[ Spiel beginnen ]', '[ Commencer ]', '[ Empezar partida ]', '[ Inizia a giocare ]'),
    ('[ Play Single Player ]', '[ Einzelspieler ]', '[ Un joueur ]', '[ Un jugador ]', '[ Giocatore singolo ]'),
    ('[ Start Single Player ]', '[ Einzelspieler beginnen ]', '[ Commencer en solo ]', '[ Empezar Un jugador ]',
     '[ Inizia giocatore singolo ]'),
    ('[ Play MP2: Echoes Multiplayer ]', '[ MP2: Echoes - Mehrspieler ]', '[ MP2: Echoes - Multijoueur ]',
     '[ MP2: Echoes - Multijugador ]', '[ MP2: Echoes - Multigiocatore ]'),
    ('Select game to be erased…', 'Welche Datei soll gelöscht werden?', 'Choisissez la sauvegarde à effacer.',
     '¿Qué partida quieres borrar?', 'Scegli la partita da cancellare.'),
    ('Single Player Games', 'Einzelspieler-Spielstände', 'Parties en solo', 'Partidas de Un jugador',
     'Partite giocatore singolo'),
    ('[ Back ]', '[ Zurück ]', '[ Retour ]', '[ Atrás ]', '[ Indietro ]'),
    ('[ Erase ]', '[ Löschen ]', '[ Effacer ]', '[ Borrar ]', '[ Cancella ]'),
    ('&space;Locked&pop;', '&space;Gesperrt&pop;', '&space;Bloqué&pop;', '&space;Bloqueado&pop;', '&space;Bloccato&pop;'),
    ('&space;On&endlink;', '&space;An&endlink;', '&space;Activé&endlink;', '&space;Sí&endlink;', '&space;Sì&endlink;'),
    ('&space;Off&endlink;', '&space;Aus&endlink;', '&space;Désactivé&endlink;', '&space;No&endlink;', '&space;No&endlink;'),
    ('&space;Unlocked&endif;', '&space;Freigeschaltet&endif;', '&space;Débloqué&endif;', '&space;Desbloqueado&endif;',
     '&space;Sbloccato&endif;'),
    ('Music from', 'Musik aus', 'Musique de', 'Música de', 'Musiche di'),
    ('Use the Nunchuk Control Stick to scroll list', 'Bewege den Control Stick des Nunchuks, um durch die Liste zu blättern.',
     'Utilisez le Stick du Nunchuk pour faire défiler la liste.',
     'Usa la palanca de control del Nunchuk para desplazarte por la lista.',
     'Usa il Control Stick del Nunchuk per scorrere la lista.'),
    ('MP1 - World Gallery', 'MP1 - Welten', 'MP1 - Galerie des mondes', 'MP1 - Galería de mundos', 'MP1 - Galleria dei mondi'),
    ('MP1 - Biology Gallery', 'MP1 - Lebensformen', 'MP1 - Galerie biologique', 'MP1 - Galería de biología',
     'MP1 - Galleria biologica'),
    ('MP1 - Samus Gallery', 'MP1 - Samus', 'MP1 - Galerie de Samus', 'MP1 - Galería de Samus', 'MP1 - Galleria di Samus'),
    ('MP1 - Extra Gallery', 'MP1 - Extras', 'MP1 - Galerie bonus', 'MP1 - Galería de extras', 'MP1 - Galleria extra'),
    ('MP2 - Promo Art Package', 'MP2 - Werbegrafiken', 'MP2 - Art promotionnel', 'MP2 - Arte promocional',
     'MP2 - Arte promozionale'),
    ('MP2 - Character Package', 'MP2 - Charaktere', 'MP2 - Personnages', 'MP2 - Personajes', 'MP2 - Personaggi'),
    ('MP2 - Creature Package', 'MP2 - Kreaturen', 'MP2 - Créatures', 'MP2 - Criaturas', 'MP2 - Creature'),
    ('MP2 - Boss Package', 'MP2 - Bosse', 'MP2 - Boss', 'MP2 - Jefes', 'MP2 - Boss'),
    ('MP2 - Sketch Package', 'MP2 - Skizzen', 'MP2 - Croquis', 'MP2 - Bocetos', 'MP2 - Bozzetti'),
    ('MP2 - Storyboard Package', 'MP2 - Storyboards', 'MP2 - Storyboards', 'MP2 - Guiones gráficos', 'MP2 - Storyboard'),
    ('MP1 Fusion Suit', 'MP1 - Fusion Suit', 'MP1 - Costume Fusion', 'MP1 - Traje Fusión', 'MP1 - Tuta Fusione'),
    ('Metroid Prime Theme', 'Metroid Prime - Thema', 'Thème de Metroid Prime', 'Tema de Metroid Prime',
     'Tema di Metroid Prime'),
    ('Parasite Queen', 'Mutterparasit', 'Reine parasite', 'Parásito Reina', 'Parassita Regina'),
    ('Tallon Overworld', 'Tallon-Oberwelt', 'Surface de Tallon', 'Superficie de Tallon', 'Superficie di Tallon'),
    ('Chozo Shrine', 'Chozo-Tempel', 'Temple Chozo', 'Templo Chozo', 'Santuario Chozo'),
    ('Chozo Ruins', 'Chozo-Ruinen', 'Ruines Chozo', 'Ruinas Chozo', 'Rovine Chozo'),
    ('Flaaghra', 'Flaahgra', 'Flaahgra', 'Flaahgra', 'Flaahgra'),
    ('Magmoor Caverns', 'Höhlen von Magmoor', 'Cavernes du Magmoor', 'Cavernas Magmoor', 'Grotte Magmoor'),
    ('Phendrana Drifts', 'Eiswüste von Phendrana', 'Monts de Phendrana', 'Phendrana', 'Phendrana'),
    ('Phendrana Battle', 'Kampf in Phendrana', 'Combat dans Phendrana', 'Combate en Phendrana', 'Battaglia a Phendrana'),
    ('Crashed Ship', 'Havarierte Fregatte', 'Frégate échouée', 'Nave estrellada', 'Fregata precipitata'),
    ('Phazon Mines', 'Phazon-Minen', 'Mines de Phazon', 'Minas de Phazon', 'Miniere di Phazon'),
    ('Space Pirates', 'Weltraumpiraten', "Pirates de l'espace", 'Piratas espaciales', 'Pirati Spaziali'),
    ('Omega Pirate', 'Omegapirat', 'Pirate oméga', 'Pirata Omega', 'Pirata Omega'),
    ('Meta Ridley', 'Meta-Ridley', 'Méta Ridley', 'Meta Ridley', 'Meta Ridley'),
    ('Metroid Prime Battle', 'Kampf gegen Metroid Prime', 'Combat contre Metroid Prime', 'Combate contra Metroid Prime',
     'Battaglia contro Metroid Prime'),
    ('Metroid Prime Credits', 'Metroid Prime - Abspann', 'Générique de Metroid Prime', 'Créditos de Metroid Prime',
     'Titoli di coda di Metroid Prime'),
    ('Metroid Prime 2: Echoes Theme', 'Metroid Prime 2: Echoes - Thema', 'Thème de Metroid Prime 2: Echoes',
     'Tema de Metroid Prime 2: Echoes', 'Tema di Metroid Prime 2: Echoes'),
    ('Splinter Hive', 'Splinter-Bau', 'Ruche de Splinters', 'Colmena de esquirlas', 'Nido degli Splinter'),
    ('Dark Trooper', 'Dunkler Soldat', 'Soldat Sombre', 'Soldado oscuro', 'Soldato Oscuro'),
    ('Luminoth Temple', 'Tempel der Luminoth', 'Temple Luminoth', 'Templo luminario', 'Tempio Luminoth'),
    ('The Luminoth', 'Die Luminoth', 'Les Luminoth', 'Los Luminarios', 'I Luminoth'),
    ('Dark Temple', 'Dunkler Tempel', 'Temple Sombre', 'Templo Oscuro', 'Tempio Oscuro'),
    ('Dark Agon Wastes', 'Ödland vom dunklen Agon', "Désert d'Agon Sombre", 'Yermos de Agón Oscuro',
     'Deserto di Agon Oscuro'),
    ('Agon Wastes', 'Ödland von Agon', "Désert d'Agon", 'Yermos de Agón', 'Deserto di Agon'),
    ('Torvus Catacombs', 'Torvus-Katakomben', 'Catacombes de Torvus', 'Catacumbas de Torvus', 'Catacombe di Torvus'),
    ('Ing Battle', 'Kampf gegen die Ing', 'Combat contre les Ing', 'Combate contra los Oscuros', 'Battaglia contro gli Ing'),
    ('Sanctuary Fortress', 'Geheiligte Festung', 'Forteresse du Sanctuaire', 'Fortaleza del Santuario',
     'Fortezza del Santuario'),
    ('Dark Samus', 'Dunkle Samus', 'Samus Sombre', 'Samus Oscura', 'Samus Oscura'),
    ('MP3: Corruption Theme', 'MP3: Corruption - Thema', 'Thème de MP3: Corruption', 'Tema de MP3: Corruption',
     'Tema di MP3: Corruption'),
    ('Aurora Unit 313', 'Aurora-Einheit 313', 'Unité Aurora 313', 'Unidad Aurora 313', 'Unità Aurora 313'),
    ('MP1 Track', 'MP1 - Stück', 'MP1 - Piste', 'MP1 - Pista', 'MP1 - Brano'),
    ('MP2 Track', 'MP2 - Stück', 'MP2 - Piste', 'MP2 - Pista', 'MP2 - Brano'),
    ('MP3 Track', 'MP3 - Stück', 'MP3 - Piste', 'MP3 - Pista', 'MP3 - Brano'),
    ('File 1&endif;', 'Datei 1&endif;', 'Fichier 1&endif;', 'Archivo 1&endif;', 'File 1&endif;'),
    ('File 2&endif;', 'Datei 2&endif;', 'Fichier 2&endif;', 'Archivo 2&endif;', 'File 2&endif;'),
    ('File 3&endif;', 'Datei 3&endif;', 'Fichier 3&endif;', 'Archivo 3&endif;', 'File 3&endif;'),
    ('&else;Slot 1&endif;', '&else;Speicherplatz 1&endif;', '&else;Emplacement 1&endif;', '&else;Partida 1&endif;',
     '&else;Slot 1&endif;'),
    ('&else;Slot 2&endif;', '&else;Speicherplatz 2&endif;', '&else;Emplacement 2&endif;', '&else;Partida 2&endif;',
     '&else;Slot 2&endif;'),
    ('&else;Slot 3&endif;', '&else;Speicherplatz 3&endif;', '&else;Emplacement 3&endif;', '&else;Partida 3&endif;',
     '&else;Slot 3&endif;'),
    ('Select Level', 'Level wählen', 'Sélectionnez un niveau', 'Selecciona un nivel', 'Seleziona livello'),
    ('[ GF Ship ]', '[ Schiff der GF ]', '[ Vaisseau de la FG ]', '[ Nave de la FG ]', '[ Nave della FG ]'),
    ('[ Skytown ]', '[ Himmelsstadt ]', '[ Célestius ]', '[ Cielolab ]', '[ Etra ]'),
]
_LANGS = ('GERM', 'FREN', 'SPAN', 'ITAL')
SCOPED = {lang: [] for lang in _LANGS}
for english, *texts in _MENU_NAMES:
    for lang, text in zip(_LANGS, texts):
        if text != english:
            SCOPED[lang].append((_MENU, english, text))
# Only the German logbook entry for Aurora Unit 242 has another enemy's name as its title.
SCOPED['GERM'].append(('51CF1C10341DCA62#2', 'Advanced Aerotrooper&pop;', 'Aurora-Einheit 242&pop;'))

_FUSION = {  # Trilogy menu: activate / purchase the Fusion Suit (fe/GuiDVD.PAK FA53C4BF3E3641C6 #2, #6)
    'GERM': ('Fusion Suit aktivieren? Samus trägt dann in MP1 den Fusion Suit.',
             'Fusion Suit erwerben? Samus trägt dann in MP1 den Fusion Suit.'),
    'FREN': ('Activer le costume Fusion? Samus portera le costume Fusion dans MP1.',
             'Acheter le costume Fusion? Samus portera le costume Fusion dans MP1.'),
    'SPAN': ('¿Quieres activar el Traje Fusión? Samus lo llevará puesto en MP1.',
             '¿Quieres comprar el Traje Fusión? Samus lo llevará puesto en MP1.'),
    'ITAL': ('Vuoi attivare la Tuta Fusione? Samus la indosserà in MP1.',
             'Vuoi acquistare la Tuta Fusione? Samus la indosserà in MP1.'),
}
_NETWORK = {  # Parental controls notice (Trilogy MP3 MiscData F26B5C2F9FF2B96E #0, menu FA53C4BF3E3641C6 #100)
    'GERM': 'Die Nutzung der Netzwerkfunktionen ist eingeschränkt. Bitte überprüfe die Einstellungen der Altersbeschränkungen in den Wii-Optionen.',
    'FREN': "L'utilisation des fonctions réseau est restreinte. Veuillez vérifier les paramètres du contrôle parental dans les Paramètres Wii.",
    'SPAN': 'El uso de las funciones de red está restringido. Revisa la configuración del control parental en las Opciones de Wii.',
    'ITAL': "L'uso delle funzioni di rete è limitato. Controlla le impostazioni del Filtro famiglia nelle Opzioni Wii.",
}
_BOARD = {  # Wii Message Board notices (Trilogy MiscData 19E67614C483231C #0: taking; 485D00CEA1713040 #220: posting)
    'GERM': ('Damit die Wii-Pinnwand nicht zu schnell voll wird, mache nicht zu viele Bildschirmfotos.',
             'Damit die Wii-Pinnwand nicht zu schnell voll wird, veröffentliche nicht zu viele Bildschirmfotos.'),
    'FREN': ("Pour que le bureau Wii ne se remplisse pas trop vite, évitez de prendre trop de captures d'écran.",
             "Pour que le bureau Wii ne se remplisse pas trop vite, évitez de publier trop de captures d'écran."),
    'SPAN': ('Para que el tablón de Wii no se llene demasiado rápido, evita hacer demasiadas capturas de pantalla.',
             'Para que el tablón de Wii no se llene demasiado rápido, evita publicar demasiadas capturas de pantalla.'),
    'ITAL': ('Per evitare che la bacheca Wii si riempia troppo in fretta, non catturare troppe immagini.',
             'Per evitare che la bacheca Wii si riempia troppo in fretta, non pubblicare troppe immagini.'),
}
_OLDER = "Questo file appartiene a una versione precedente del gioco. Se non lo elimini, il gioco potrebbe non funzionare correttamente."

WHOLE = {lang: [] for lang in _LANGS}
for lang in _LANGS:
    activate, purchase = _FUSION[lang]
    WHOLE[lang] += [
        ('FA53C4BF3E3641C6#2', 'Activate Fusion Suit', activate),
        ('FA53C4BF3E3641C6#6', 'Purchase Fusion Suit', purchase),
        ('FA53C4BF3E3641C6#100', 'Use of network features', _NETWORK[lang]),
        ('F26B5C2F9FF2B96E#0', 'Use of network features', _NETWORK[lang]),
        ('19E67614C483231C#0', 'Wii Message Board', _BOARD[lang][0]),
        ('485D00CEA1713040#220', 'Wii Message Board', _BOARD[lang][1]),
    ]
WHOLE['SPAN'].append(('1E249B9A4943F8BE#0', 'The blast doors are down',
                      'Gracias por tu ayuda, Samus. Las compuertas blindadas se han cerrado, así que tendrás que buscar '
                      'otro camino para volver a tu nave.'))
# Pump handle (Metroid3.pak, both discs): "Pull back then push forward" had become "push back and forth".
WHOLE['SPAN'].append(('F852491E7CDF4ECB#0', 'para bombear',
                      'Tira del mando hacia atrás y luego empújalo hacia delante para bombear.'))
# Style, chosen by the user (14/11/2026): "Justice will prevail" had become "El crimen nunca paga".
WHOLE['SPAN'].append(('524735BD013D9268#3', 'El crimen nunca paga',
                      '¡Tranquila, que somos los buenos! La justicia siempre triunfa y todo eso... ¿verdad, Samus?'))
_MULTI_LOCK = ('raw', '&push;&main-color=#E67E00FF;Scudo Raggi multiblocco&pop;\n&just=left;Questo tipo di Scudo Raggi è '
               'dotato di più meccanismi di chiusura. Per disattivarli e rimuovere lo scudo è necessario colpire tutti '
               'i bersagli contemporaneamente.')
WHOLE['ITAL'] += [
    ('6204C3BC14C576F0#2', 'This type of Blast Shield', _MULTI_LOCK),
    ('F55D2C75CB1B9AEE#1', 'This type of Blast Shield', _MULTI_LOCK),
    ('F4BA0BF91013A3FF#2', 'Mounted Blast Shields are', (
        'raw', '&push;&main-color=#E67E00FF;Scudo Raggi fisso&pop;\n&just=left;Gli Scudi Raggi fissi si distinguono '
        'perché spesso dispongono di un sistema di chiusura principale, di solito formato da più blocchi di sgancio '
        'da colpire in sequenza. Una volta disattivato il sistema di chiusura, lo scudo può essere rimosso. I colpi '
        'delle armi non bastano a danneggiarlo, ma si può strappare facilmente con una trazione decisa.')),
    ('EFABF984AFAF691C#0', 'is drained of power', ('raw', "Il terminale è stato privato dell'energia.\nLo scudo vicino "
                                                    "è stato disattivato.\nL'unità non può più essere usata.")),
    ('F82D90109A7F1484#9', 'Choosing to save now', (
        'raw', "Se salvi ora, questa partita di\nMetroid Prime 3: Corruption terminerà.\nQuando selezionerai di nuovo "
               "lo slot,\ninizierai una nuova partita.\n\nVuoi salvare?")),
    ('F82D90109A7F1484#2', 'older version of the game', _OLDER),
    ('E92087CA58AB7B2C#2', 'older version of the game', _OLDER),
    ('485D00CEA1713040#162', 'Are you sure?', 'Sei sicuro?'),
]

# Trilogy's Extras gallery hint (MP3/GuiDVD.PAK 4B58B2CD773428CD #103), English in every language.
for _lang, _text in (('GERM', 'Bewege den Stick des Nunchuks, um durch die Liste zu blättern.'),
                     ('FREN', 'Utilisez le Stick du Nunchuk pour faire défiler la liste.'),
                     ('SPAN', 'Usa la palanca del Nunchuk para desplazarte por la lista.'),
                     ('ITAL', 'Usa la levetta del Nunchuk per scorrere la lista.')):
    SCOPED[_lang].append(('4B58B2CD773428CD#103', 'Use the Nunchuk stick to scroll list', _text))

# Corruption: wrong button or reward icons, and a missing &push; (checked against the English and the
# other languages of the same string).
SCOPED['ITAL'] += [
    ('109661868C439384#0', '&image=0xE8D9FB7A41321CE6;', '&image=0x669DE4B24CC08FFF;'),  # gold credit -> voucher
    ('8F2188F416883AC4#0', '&image=0x5FC17B1F30BAA7AE;', '&image=0xF4DCD3D318C1156C;'),  # B -> the prompt's icon
]
SCOPED['SPAN'].append(('82A0F6A1919DA5C0#0', '&image=0xF76434386E7D8B5C;Verduga', 'Verduga'))  # extra friend credit icon
SCOPED['GERM'].append(('A97384659755B60B#0', '&main-color=#B3B300;schimmernde&pop; Objekte erfassen.',
                       '&push;&main-color=#B3B300;schimmernde&pop; Objekte zu erfassen.'))

# Trilogy MP3 scans added for the Wii release, English in every language on the USA disc (the European
# disc carries translated copies in RS5.PAK). Keys: STRG asset #0; guard: the English start.
_SCANS = [
    ('2A8DEBC8931BDFDC', 'Ship Command Received',
     'Schiffsbefehl empfangen.\nFracht wird an ihren Ursprungsort\nzurückgebracht, neuer\nSchiffsbefehl wird ausgeführt.',
     "Commande du vaisseau reçue.\nRetour de la cargaison à son\nemplacement d'origine et exécution\nde la nouvelle commande.",
     'Orden para la nave recibida.\nDevolviendo la carga a su\nubicación original y ejecutando\nla nueva orden.',
     "Comando della nave ricevuto.\nIl carico torna alla posizione\noriginale e viene eseguito il\nnuovo comando."),
    ('EB553B2FCADE850E', 'Door system connected to',
     'Türsystem mit dem Hauptverteiler\ndieses Raums verbunden.\nVerteiler derzeit außer Betrieb.',
     "Système de porte relié au\ndistributeur principal de cette salle.\nDistributeur actuellement hors service.",
     'Sistema de la puerta conectado al\ndistribuidor principal de esta sala.\nDistribuidor desactivado.',
     "Sistema della porta collegato al\ndistributore principale di questa sala.\nDistributore al momento disattivato."),
    ('C8BF092ED9F05937', 'Door Shield engaged',
     'Türschild wegen Energieverlust\naktiviert. Verteiler mit Energie\nversorgen, um die Sperre zu öffnen.',
     "Bouclier de porte activé suite à\nune perte d'énergie. Alimentez le\ndistributeur pour le déverrouiller.",
     'Escudo de la puerta activado por\npérdida de energía. Restablece la energía\ndel distribuidor para abrirlo.',
     "Scudo della porta attivato per\nperdita di energia. Ripristina l'energia\ndel distributore per sbloccarlo."),
    ('BB015C960F0BB519', 'Circuit inside projector',
     'Schaltkreis im Projektor repariert.\nProjektor über die Steuereinheit\naktivieren.',
     "Circuit du projecteur réparé.\nUtilisez l'unité de contrôle\npour activer le projecteur.",
     'Circuito del proyector reparado.\nUsa la unidad de control\npara activar el proyector.',
     "Circuito del proiettore riparato.\nUsa l'unità di controllo\nper attivare il proiettore."),
    ('012FA97C870E45A2', 'Primary lift system online',
     'Hauptaufzugssystem aktiv.\nZugang zum Lastenaufzug gestattet.\nHologramm betreten, um den Aufzug zu starten.',
     "Système d'ascenseur principal opérationnel.\nAccès au monte-charge autorisé.\nEntrez dans l'hologramme pour l'activer.",
     'Sistema de elevación principal activo.\nAcceso al montacargas permitido.\nEntra en el holograma para activarlo.',
     "Sistema di sollevamento primario attivo.\nAccesso al montacarichi consentito.\nEntra nell'ologramma per attivarlo."),
    ('68F1224332D24769', 'Terminal powered down',
     'Terminal abgeschaltet.\nZugang zum nahen Aufzug\nist jetzt gestattet.',
     "Terminal hors tension.\nAccès à l'ascenseur voisin\nautorisé.",
     'Terminal apagado.\nYa se puede acceder al\nascensor cercano.',
     "Terminale spento.\nOra è possibile accedere\nall'ascensore vicino."),
    ('D7B207E0D4F96236', 'Elevator activated',
     'Aufzug aktiviert.\nSteuerkonsole des Aufzugs\nist jetzt außer Betrieb.',
     "Ascenseur activé.\nLa console de contrôle de\nl'ascenseur est hors service.",
     'Ascensor activado.\nLa consola de control del\nascensor ya no funciona.',
     "Ascensore attivato.\nLa console di controllo\ndell'ascensore è disattivata."),
    ('956ED43FE086507D', 'Control console has',
     'Steuerkonsole hat die\nZugangstüren geöffnet. Konsole\nkann nicht mehr benutzt werden.',
     "La console de contrôle a ouvert\nles portes d'accès. Elle ne peut\nplus être utilisée.",
     'La consola de control ha abierto\nlas puertas de acceso. Ya no\nse puede volver a usar.',
     "La console di controllo ha aperto\nle porte di accesso. Non può\npiù essere usata."),
    ('546D86FC8BC13AFD', 'Conveyor redirection',
     'Umleitung des Förderbands abgeschlossen.\nSteuerterminal kann nicht\nmehr benutzt werden.',
     "Redirection du convoyeur terminée.\nLe terminal de contrôle ne peut\nplus être utilisé.",
     'Desvío de la cinta transportadora completado.\nEl terminal de control ya no\nse puede usar.',
     "Deviazione del nastro trasportatore completata.\nIl terminale di controllo non può\npiù essere usato."),
    ('DEAB0BEF1E383D3F', 'Terminal has disengaged\nenergy core',
     'Terminal hat die Schilde des\nEnergiekerns deaktiviert und kann\nnicht mehr benutzt werden.',
     "Le terminal a abaissé les boucliers\ndu noyau d'énergie et ne peut\nplus être utilisé.",
     'El terminal ha desactivado los\nescudos del núcleo de energía y\nya no se puede usar.',
     "Il terminale ha disattivato gli\nscudi del Nucleo Energia e non\npuò più essere usato."),
    ('45803FF59FB6A7B3', 'Terminal has disengaged\nnearby',
     'Terminal hat den nahen\nEnergieschild deaktiviert. Terminal\nkann nicht mehr benutzt werden.',
     "Le terminal a désactivé le bouclier\nd'énergie voisin. Il ne peut\nplus être utilisé.",
     'El terminal ha desactivado el\nescudo de energía cercano. Ya no\nse puede usar.',
     "Il terminale ha disattivato lo\nscudo di energia vicino. Non può\npiù essere usato."),
    ('5DE918A079E6F2E9', 'Control terminal has opened',
     'Steuerterminal hat die nahe\nTür geöffnet. Steuerterminal kann\nnicht mehr benutzt werden.',
     "Le terminal de contrôle a ouvert\nla porte voisine. Il ne peut\nplus être utilisé.",
     'El terminal de control ha abierto\nla puerta cercana. Ya no\nse puede usar.',
     "Il terminale di controllo ha aperto\nla porta vicina. Non può\npiù essere usato."),
    ('AA49D0971B2C7C9D', 'Control terminal has opened',
     'Steuerterminal hat die nahe\nTür geöffnet. Terminal kann\nnicht mehr benutzt werden.',
     "Le terminal de contrôle a ouvert\nla porte voisine. Le terminal\nne peut plus être utilisé.",
     'El terminal de control ha abierto\nla puerta cercana. El terminal\nya no se puede usar.',
     "Il terminale di controllo ha aperto\nla porta vicina. Il terminale\nnon può più essere usato."),
]
for _asset, _guard, *_texts in _SCANS:
    for _lang, _text in zip(_LANGS, _texts):
        WHOLE[_lang].append((f'{_asset}#0', _guard, _text))
for _lang, _text in zip(_LANGS, ('SPEZIELLE ZUGANGSCODES:', "CODES D'ACCES SPECIAUX:", 'CÓDIGOS DE ACCESO ESPECIALES:',
                                 'CODICI DI ACCESSO SPECIALI:')):
    SCOPED[_lang].append(('2A617E24A49E0E73#0', 'SPECIAL ACCESS CODES:', _text))

# Spanish review of 14/11/2026: meaning lost or reversed, text copied from another scan, inconsistent
# names and typos, chosen by the user from a full read of the Spanish text against English. Names follow
# the revised Spanish of Trilogy USA (Campo Aislante, Visor de Órdenes, Omega Ridley...); "PED"
# naming (Pila/Tanque de Phazon) is kept on purpose. Applied in this order, after the rules above.
FRAGMENTS['SPAN'] += [
    # Meaning reversed or lost.
    ('intentará proteger su punto débil, ', 'protegerá su punto débil; '),
    ('adémás de confundir al enemigo', 'busca la forma de aturdirlo'), ('además de confundir al enemigo', 'busca la forma de aturdirlo'),
    ('y cogerle con la guardia baja.', 'y dejarlo expuesto a un ataque mortal.'),
    ('una armadura y su ha sido tratada', 'una armadura que ha sido tratada'),
    ('son invulnerables, pero pueden sobrecargarse para', 'son vulnerables, aunque sobrecargarlas solo sirve para'),
    ('no te será posible enfrentarte', 'no podrás enfrentarte'), ('Samus Oscura con la Pila de de Phazon', 'Samus Oscura sin la Pila de Phazon'),
    ('que les permite resistir los rayos menos potentes', 'que no resiste ni los rayos menos potentes'),
    ('Sistema giroscópico activado.', 'Sistema giroscópico desactivado.'),
    ('Quemaduras de primer grado.', 'Quemaduras graves de energía.'),
    ('Recupera 50 cápsulas.', 'Recupera 25 unidades.'),
    ('También hay una Estación de Guardado por si la necesitases.', 'También hay una Estación de Recarga por si la necesitas.'),
    ('Hay una Estación de Cargado el otro lado de la pasarela.', 'Hay una Estación de Recarga al otro lado de la pasarela.'),
    ('La Federación sabía que puede contar contigo.', 'Sabía que la Federación podía contar contigo.'),
    ('contigo. ya he dado', 'contigo. Ya he dado'),
    ('que hemos recuperado el cañón de plasma hay que', 'que tienes el cañón de plasma, hay que'),
    ('El Rayo Enganche debe usarse con objetos que brillen.', 'El Rayo Enganche puede usarse con objetos que brillen.'),
    ('Escupe veneno de Phazon.\nVulnerable a los ataques de frío.', 'Ataca con espolones afilados.\nVulnerable a los ataques de frío.'),
    ('Rayo y Morfosfera activos', 'Rayo y Turbosfera activos'),
    ('Boca vulnerable.\nAtaca con tentáculos acorazados.', 'Si dañas el interior de su cabeza,\npodrás arrancarle los tentáculos.'),
    ('Necesitas mejor equipamiento para llegar a él.', 'Un rayo de alta frecuencia podría atravesarlo.'),
    ('¡Hasta los piratas usan trajes especiales!', 'He visto a los piratas usar un escudo especial en el traje que los protege de la lluvia.'),
    ('hasta los piratas usan trajes especiales.', 'los piratas usan un escudo especial en el traje que los protege.'),
    ('Con uno de esos trajes, se podría', 'Con uno de esos escudos, se podría'),
    ('miles de agujeros de gusano', 'cientos de agujeros de gusano'),
    ('Espero que esta no sea a la última vez que combato', 'Espero volver a combatir'),
    ('Espero que esta no sea la última vez que combato', 'Espero volver a combatir'),
    ('Alerta: nueva habilidad. \nRayo de Phazon detectado.', 'Su armadura de phazita se destruye\ncon sus propios ataques de Phazon.'),
    ('pueden guardar datos de Metroid Prime 3', 'tienen datos guardados de Metroid Prime 3'),
    ('Todas provienen de la misma isla.', 'Una de las islas emite lecturas de energía misteriosas.'),
    ('mientras uses el modo Lazo.', 'mientras uses el modo Liana.'),
    ('La forma de vida ha sufrido amputaciones durante el combate.', 'La forma de vida quedó malherida en combate y no pudo ponerse a salvo.'),
    ('para seguir saltando hacia la superficie', 'para seguir saltando pared arriba'),
    # Text copied from another scan, wrong names or numbers.
    ('Fichero FG AN-044.\n(Incidente Valhalla)', 'Fichero FG AN-044.\n(Incidente de Anhur)'),
    ('Fichero GD-202.\n(Cazarrecompensas Ghor)', 'Fichero GD-202.\n(Cazarrecompensas Gandrayda)'),
    ('VH-657', 'VH-357'),
    ('Organismo: gusano de arena.', 'Organismo desconocido sin vida.'),
    ('tránsito 4-A.\nDestino: Minas.', 'tránsito 1-B.\nConecta las zonas del centro de investigación.'),
    ('tránsito 2-B.\nDestino: Centro de mando.', 'tránsito 3-A.\nDestino: Centro de mando.'),
    ('maniobras en Titus', 'maniobras en Tivus'),
    ('MP3 Bryyo de fuego', 'MP3 Bryyo, jungla de espinas'),
    # Second person in the Inventory, like the rest of it.
    ('Cada expansión me permite', 'Cada expansión te permite'), ('Puedo recargar el Lanzamisiles', 'Puedes recargar el Lanzamisiles'),
    ('Estaciones de Munición o en mi nave.', 'Estaciones de Munición o en tu nave.'),
    ('podré permanecer viva.', 'podrás permanecer con vida.'), ('Puedo recargar los tanques', 'Puedes recargar los tanques'),
    ('Estaciones de Guardado o en mi nave.', 'Estaciones de Guardado o en tu nave.'),
    ('A medida que vaya adquiriendo nuevos módulos, podré usar', 'A medida que adquieras nuevos módulos, podrás usar'),
    ('Cuando use este visor, no podré disparar ninguna arma.', 'Mientras uses este visor, no podrás disparar.'),
    ('que puedo dar es limitado', 'que puedes dar es limitado'),
    ('Puedo usar el Turbo', 'Puedes usar el Turbo'), ('lanzándome contra ellos', 'lanzándote contra ellos'),
    ('Misiles que encuentre aumentará', 'Misiles que encuentres aumentará'), ('Misiles que puedo llevar.', 'Misiles que puedes llevar.'),
    ('Necesito controlar mis reservas para lograr', 'Controla tus reservas para'), ('permanecer en Hiper-estado', 'permanecer en hiperestado'),
    ('No debo olvidarme de recoger', 'Recoge'), ('la energía que encuentre para cargarlo.', 'la energía que encuentres para recargarlo.'),
    # Titles glued to their text.
    ('Visor de Combate&pop;&just=left;', 'Visor de Combate&pop;\n&just=left;'),
    ('La Bomba&pop;&just=left;', 'La Bomba&pop;\n&just=left;'),
    ('La Turbosfera&pop;&just=left;', 'La Turbosfera&pop;\n&just=left;'),
    ('Tarjetas de amigo&pop;&just=left;', 'Tarjetas de amigo&pop;\n&just=left;'),
    ('Incidente de Anhur&pop;&just=left;', 'Incidente de Anhur&pop;\n&just=left;'),
    ('Visor de Comando&pop;&just=left; se utiliza', 'Visor de Órdenes&pop;\n&just=left;Se utiliza'),
    ('&pop; &just=left;', '&pop;\n&just=left;'),
    # One name for each thing (as in Trilogy USA where it was revised).
    ('Escudo antigas', 'Campo Aislante'), ('Escudo Antigás', 'Campo Aislante'), ('Traje anticontaminación', 'Campo Aislante'),
    ('el traje antiácido', 'el Campo Aislante'), ('Mejora del traje:\nCampo de energía.', 'Mejora del traje:\nCampo Aislante.'),
    ('gel combustible', 'Gel Fuel'),
    ('Señor poseído', 'Campeón poseído'), ('Campeón Berseker', 'Campeón poseído'),
    ('Visor Radiográfico', 'Visor de Rayos X'), ('Visor de rayos X', 'Visor de Rayos X'),
    ('detrás de una armadura de Phazon', 'detrás de una armadura de phazita'),
    ('Visor de Comando', 'Visor de Órdenes'), ('icono de comando', 'icono de órdenes'), ('iconos de comando', 'iconos de órdenes'),
    ('Rayo Grúa - Nave', 'Grúa de la nave'),
    ('Selector Rápido', 'Visor General'),
    ('Ridley Omega', 'Omega Ridley'),
    ('Soldado de choque pavés', 'Soldado pirata pavés'),
    ('Soldado de choque.\nBlindaje de', 'Pirata de choque.\nBlindaje de'),
    ('Saltón de Phazon', 'Saltamontes de Phazon'), ('Saltón del Phazon', 'Saltamontes de Phazon'),
    ('Este tipo de saltones', 'Este tipo de saltamontes'),
    ('del robot de asalto parecen frágiles', 'del robot de defensa parecen frágiles'),
    ('Estación Zipline', 'Estación de tirolina'),
    ('El bebé de Leviathan', 'El bebé de leviatán'), ('matriz del Leviathan', 'matriz del leviatán'),
    ('Núcleo del leviatán de Elysian', 'Núcleo del leviatán de Elysia'), ('por los Elysian,', 'por los elysios,'),
    ('Semilla de Cielolab', 'Semilla de Elysia'), ('Este de Cielolab, isla', 'Cielolab Este, Elysia'),
    ('Planet Éter', 'Planeta Éter'),
    ('Sobredosis de Phazon', 'Sobrecarga de Phazon'),
    ('Gracias, pastelito.', 'Gracias, Sammy.'),
    ('Puente Heras', 'Puente Hera'), ('Puente Atenes', 'Puente Atenea'),
    ('Sector Zero', 'Sector Cero'),
    # Adaptations that changed the meaning or the tone.
    ('Me encanta que los planes salgan bien.', 'El plan ha funcionado.'),
    ('El proyecto metroide "Terror"', 'El proyecto metroide "Dread"'),
    ('"Cerebro Padre"', '"el Otro Cerebro"'),
    ('son los más ineptos soldados de todos los tiempos', 'son, en su mayoría, soldados ineptos que aún no han muerto en combate'),
    ('los soldados no son excepcionalmente listos y ', ''),
    ('gigantesca nave interestelar', 'gigantesca bestia interestelar'),
    ('Como siempre, su plan sorprendentemente sencillo.', 'Como siempre, su plan era único y excelente.'),
    ('Como siempre, su plan es sorprendentemente sencillo.', 'Como siempre, su plan era único y excelente.'),
    ('Modificamos su gran nave y la llenamos', 'Modificamos su gran bestia estelar y la llenamos'),
    ('¡Sacad los salvavidas!', '¡Lanzad las naves salvavidas!'),
    ('generador de gusanos', 'generador de agujeros de gusano'),
    ('Los controles del casco', 'Los controles de navegación'),
    ('Puesto de observación del puerto', 'Mirador de babor'),
    ('Eje del generador', 'Pozo del generador'),
    ('La torre fresadora', 'La torre de distribución'), ('El disco fresador', 'El disco de distribución'),
    ('volved a posición Zeta', 'volved a la posición Theta'),
    ('En ese caso, es ciertamente una lástima.', 'Entonces es una pena que no estuvieras.'),
    ('proviene de fuera del espacio de la Federación', 'proviene de fuera de la galaxia'),
    ('un gladiador primario', 'un gladiador de los ejércitos primarios'),
    ('Puedes irte ya. ¡Gracias!', 'Puedes irte ya. ¡Buena suerte!'),
    ('se produce un choque anafiláctico', 'reacciona de forma descontrolada'),
    ('produce un choque anafiláctico', 'reacciona de forma descontrolada'),
    ('Esta tarea debe hacerse en modo manual. Samus.', 'Esta tarea debe hacerse manualmente, Samus.'),
    ('Volver a la pantalla de gestión de datos', 'Volver al menú de Wii'),
    ('La reparación se ha debilitado', 'El soporte se ha debilitado'),
    ('Pastor del tanque metroide activo.', 'Barrera del tanque metroide activa.'),
    ('Curso fijo.', 'Rumbo fijado.'),
    ('obligar a la cría a abrir', 'obligar a la nave a abrir'),
    ('no es posible atacar a la cría.', 'no es posible atacar la semilla.'),
    ('seres mezquinos', 'seres feroces'),
    ('en sentido reloj', 'en el sentido de las agujas del reloj'),
    ('en sentido antirreloj', 'en sentido contrario a las agujas del reloj'),
    ('con quienes se juegan los cuartos', 'con quién se la están jugando'),
    ('Estamos tras de ti, ¡Samus! ¡Dales duro!', '¡Estamos contigo, Samus! ¡Dales duro!'),
    # Typos.
    ('Homgo de Phazon', 'Hongo de Phazon'), ('Abodar', 'Abordar'), ('Despósito', 'Depósito'), ('forzaso', 'forzoso'),
    ('Cógido', 'Código'), ('Cuebas', 'Cuevas'), ('mientas', 'mientras'), ('mantenimiendo', 'mantenimiento'),
    ('jueges', 'juegues'), ('enviásela', 'envíasela'), ('seervicio', 'servicio'), ('entrdo', 'entrado'),
    ('prganismo', 'organismo'), ('enrgía', 'energía'), ('cernanas', 'cercanas'), ('satelite', 'satélite'),
    ('especimen', 'espécimen'), ('absorbienron las contaminación', 'absorbieron la contaminación'),
    ('reponsabilidad', 'responsabilidad'), ('se ha caido', 'se ha caído'), ('ha huído', 'ha huido'),
    ('aleación talonina', 'aleación talloniana'), ('grieta en el caso', 'grieta en el casco'), ('Morfoesfera', 'Morfosfera'),
    ('hace132,8', 'hace 132,8'), ('tele transporte', 'teletransporte'), ('un sonda', 'una sonda'),
    ('Un señal', 'Una señal'), ('Una arma', 'Un arma'), ('Un explosión', 'Una explosión'), ('un explosión', 'una explosión'),
    ('Un flota', 'Una flota'), ('Un medida', 'Una medida'), ('Esta cañón', 'Este cañón'), ('La sistema', 'El sistema'),
    ('con un pila de Phazon', 'con una pila de Phazon'), ('muñeco de tu Wii', 'muñeco de tu Mii'),
    ('mapa de la área', 'mapa del área'), ('Reiniciar al Unidad', 'Reiniciar la Unidad'), ('reiniciar al Unidad', 'reiniciar la Unidad'),
    ('bordes &push;&main-color=#4E9761;verde&pop;', 'bordes &push;&main-color=#4E9761;verdes&pop;'), ('en este posición', 'en esta posición'), ('a las sala de máquinas', 'a la sala de máquinas'),
    ('Los tres raíles estén', 'Los tres raíles están'),
    ('La corteza de los brotes de Phazon parecen ser invulnerables', 'La corteza de los brotes de Phazon parece ser invulnerable'),
    ('son\nvulnerable a las explosiones', 'son\nvulnerables a las explosiones'),
    ('La escotilla de seguridad están montadas', 'Las escotillas de seguridad están montadas'),
    ('El panel está conectada', 'El panel está conectado'), ('El cañón pirata ha sido destruida', 'El cañón pirata ha sido destruido'),
    ('están blindado con', 'están blindados con'), ('créditos dorado', 'créditos dorados'), ('cantidad grandes', 'cantidades grandes'),
    ('componentes necesario', 'componentes necesarios'), ('muy poco ejemplares', 'muy pocos ejemplares'),
    ('les hacen resistentes a muchos tipo de armas', 'los hace resistentes a muchos tipos de armas'),
    ('casi todos tipos de disparo', 'casi todo tipo de disparo'), ('en Bryyo ha revelado', 'en Bryyo han revelado'),
    ('El Misil de Hielo pueden', 'El Misil de Hielo puede'), ('las estructura', 'la estructura'), ('nuestro nobles', 'nuestros nobles'),
    ('nuestra gloria líder', 'nuestra gloriosa líder'), ('y comparte la mayor parte', 'y comparten la mayor parte'),
    ('el Phazon que transportaba.', 'el Phazon que transportaban.'), ('Se detecta signos', 'Se detectan signos'),
    ('estos contratiempo', 'estos contratiempos'), ('de la acantilado', 'del acantilado'), ('todos lo blancos', 'todos los blancos'),
    ('todo estaban contaminados', 'todos estaban contaminados'), ('entre ella a grandes', 'entre ellas a grandes'),
    ('la Pila de Phazon. Úsalo bien.', 'la Pila de Phazon. Úsala bien.'),
    ('Se han descargando', 'Se han descargado'), ('mecanismo e las', 'mecanismo de las'), ('la unidad ya cumplido', 'la unidad ya ha cumplido'),
    ('Muerte causa por', 'Muerte causada por'), ('perdió a vida', 'perdió la vida'), ('Para que intenta', 'Parece que intenta'),
    ('El parece haber', 'El sujeto parece haber'), ('Parece un objeto', 'Parece que un objeto'),
    ('Explora tu entorno y con qué objetos', 'Explora tu entorno y descubre con qué objetos'),
    ('dependen de por completo', 'dependen por completo'), ('Se la interrumpido', 'Se ha interrumpido'),
    ('a dejado un punto', 'ha dejado un punto'), ('maquinaria que usada', 'maquinaria que usa'), ('llegar arriba tiempo', 'llegar arriba a tiempo'),
    ('atravesar al Lluvia ácida', 'atravesar la lluvia ácida'), ('Para dejar de caer la bomba', 'Para dejar caer la bomba'),
    ('suministra energía el escudo', 'suministra energía al escudo'), ('con al configuración', 'con la configuración'),
    ('conectada a acceso de personal', 'conectada al acceso de personal'), ('puesto de&push;', 'puesto de &push;'),
    ('una nave la Federación', 'una nave de la Federación'), ('red principal e Cielolab', 'red principal de Cielolab'),
    ('acceder el Visor', 'acceder al Visor'), ('prender reducir a cenizas', 'reducir a cenizas'),
    ('tanto a enemigos y como a', 'tanto a enemigos como a'), ('lanzarla la cápsula', 'lanzar la cápsula'),
    ('de la la isla', 'de la isla'), ('los los habitantes', 'los habitantes'), ('de de detrás', 'de detrás'), ('a a todos', 'a todos'),
    ('Hace hace', 'Hace'), ('un un ataque', 'un ataque'), ('para no mantener el rayo', 'para mantener el rayo'),
    ('En interruptor', 'El interruptor'), ('Haz blanco en todo simultáneamente', 'Haz blanco en todos simultáneamente'),
    ('No se pude', 'No se puede'), ('no puede repeler', 'no pude repeler'), ('fin de mundo', 'fin del mundo'),
    ('podrá a prueba', 'pondrá a prueba'), ('surgen algún efecto', 'surten algún efecto'), ('devuelven os proyectiles', 'devuelven los proyectiles'),
    ('si no que también', 'sino que también'), ('si no de robots', 'sino de robots'), ('aún a costa', 'aun a costa'),
    ('Pero aun somos', 'Pero aún somos'), ('pero aun funciona', 'pero aún funciona'), ('esto aun no ha terminado', 'esto aún no ha terminado'),
    ('¿como van', '¿cómo van'), ('Continua explorando', 'Continúa explorando'), ('proceso continua', 'proceso continúa'),
    ('loq ue', 'lo que'), ('estás estatuas', 'estas estatuas'), ('estás armas', 'estas armas'), ('Está cáscara', 'Esta cáscara'),
    ('trajes. llevaban', 'trajes. Llevaban'), ('. también puedes', '. También puedes'), ('semilla. te ayudaremos', 'semilla. Te ayudaremos'),
    ('con bombas. la verdad', 'con bombas. La verdad'), ('esta puerta. mantendremos', 'esta puerta. Mantendremos'),
    ('si Phaaze es lo que', 'Si Phaaze es lo que'), ('posición. parece que', 'posición. Parece que'), ('frágil. un impacto', 'frágil. Un impacto'),
    ('descomposición. normalmente', 'descomposición. Normalmente'), ('pedazos. la unidad', 'pedazos. La unidad'),
    ('naves. la propia', 'naves. La propia'), ('Samus oscura', 'Samus Oscura'), ('de helios', 'de Helios'), ('de ellas, Mantén', 'de ellas, mantén'),
    ('Cuidado..', 'Cuidado.'), ('Por fin establecemos contacto!', '¡Por fin establecemos contacto!'),
    ('¿me recibe alguien', '¿Me recibe alguien'), (';Son vulnerables', 'Son vulnerables'), ('armas de Phazon-.', 'armas de Phazon.'),
    ('desconocidoUnknown', 'desconocido'),
]
SCOPED['SPAN'] += [
    ('8698E0B7607F9190#0', 'Está en modo automático.', 'Parece que lo han apagado.'),
    ('63537C44C5D7549D#0', 'Escudo invulnerable.', 'Crioquinesis limitada activa.'),
    ('80EB688C67DC82D2#0', 'Volador, explosivo y rápido.\nEliminar a distancia.', 'Acecha en el techo y se lanza\nen picado sobre quien se acerca.'),
    ('EDB181ACBE8967C6#0', 'Volador, explosivo y rápido.\nEliminar a distancia.', 'Acecha en el techo y se lanza\nen picado sobre quien se acerca.'),
    ('52C0874E8BF0F53C#0', 'Shriekbat.', 'Shriekbat urtragiano.'),
    ('52C0874E8BF0F53C#2', '&main-color=#E67E00FF;Shriekbat&pop;', '&main-color=#E67E00FF;Shriekbat urtragiano&pop;'),
    ('1AB1D630AE59840B#0', 'Requiere un flujo de descargas\ncinéticas para su activación.',
     'Ya se ha activado y está\ndesconectada de forma permanente.'),
    ('2D8F16AEDBE5F82C#29', 'Planeta de la Federación', 'Muelle de intercambiador Alfa'),
    ('82A0F6A1919DA5C0#0', 'Verduga con estilo.', 'Muerte con estilo.'),
    ('B3CDCD8809D06344#0', 'Puertas defensivas', 'Patio antiguo'),
    # North Jungle Court / Hall: Corruption has both names one room off; Trilogy only the Court's.
    ('RM3E01:9287F32EBFEBC988#0', 'Pasaje de la torreta norte', 'Patio de la torreta norte'),
    ('RM3E01:80105CBA62E55B95#0', 'Torreta norte', 'Pasaje de la torreta norte'),
    ('R3ME01:9287F32EBFEBC988#0', 'Torreta norte', 'Patio de la torreta norte'),
    ('17AFF9D0BDDDC45C#0', 'Torreta sur', 'Patio de la torreta sur'),
    ('CE8ED5D9B43911FE#89', 'Rotar sí', 'Mover sí'),
    ('62522D6D5C1AE24B#0', '&just=center;Usar &image=', '&just=center;Usa &image='),
    ('5A1FFCA4A8D913CF#2', '&&push;', '&push;'),
    ('F7B6F81CDC46EDC4#9', 'isla espolón. Rápido, no queda mucho tiempo.', 'isla espolón y vuelve aquí.'),
]
WHOLE['SPAN'] += [
    ('0A04A2927C53D750#0', 'parasíticas', ('raw', 'Organismo desconocido.\nSus tejidos han empezado a disolverse\ndebido a varios experimentos.')),
    ('23A992261E7A6192#2', 'grumetes de primera', ('raw',
     '&push;&main-color=#E67E00FF;Grumete blindado pavés&pop;\n&just=left;Su armadura básica les da más resistencia, aunque es '
     'ligera y vulnerable a las explosiones. Sus escudos les resultan muy útiles en combate: resisten casi todas las armas ligeras, '
     'pero no los ataques de Phazon. Si se los arrancas, quedan expuestos.')),
]

# German, French and Italian review of 02/12/2026: typos and grammar errors found with a spell checker
# (LibreOffice/igerman98 Hunspell dictionaries) over every string of both discs and with a word-level
# comparison against the European revision. Style changes are left alone; only spelling, agreement,
# wrong words that change the meaning and broken menu tags are corrected.
FRAGMENTS['GERM'] += [
    # Spelling.
    ('Anaylse', 'Analyse'), ('Anfälllig', 'Anfällig'), ('Angiffen', 'Angriffen'), ('Aufgeladende', 'Aufgeladene'),
    ('Bermerkenswert', 'Bemerkenswert'), ('Charakteristken', 'Charakteristiken'), ('DIstanz', 'Distanz'),
    ('Dronen', 'Drohnen'), ('Endpostition', 'Endposition'), ('Enegiequellen', 'Energiequellen'), ('Frieundes', 'Freundes'),
    ('Beam-Geschüz', 'Beam-Geschütz'), ('Grenngel', 'Brenngel'), ('Ihre Hife', 'Ihre Hilfe'), ('Millitär', 'Militär'),
    ('Olypmpus', 'Olympus'), ('Organimus', 'Organismus'), ('Sicherheitsssperren', 'Sicherheitssperren'),
    ('Steuermechanimus', 'Steuermechanismus'), ('Teleporationen', 'Teleportationen'), ('aktivert', 'aktiviert'),
    ('begeehrten', 'begehrten'), ('bespiellose', 'beispiellose'), ('bezeichet', 'bezeichnet'), ('danch', 'danach'),
    ('engültig', 'endgültig'), ('funktionert', 'funktioniert'), ('grßen', 'großen'), ('instandgestetzt', 'instandgesetzt'),
    ('jerweiligen', 'jeweiligen'), ('modifizerter', 'modifizierter'), ('sukkzessive', 'sukzessive'), ('vereendet', 'verendet'),
    ('Überladungsszustand', 'Überladungszustand'), ('Verteidgungssystem', 'Verteidigungssystem'),
    ('Verteidigungsystem', 'Verteidigungssystem'), ('Kyrokinese', 'Kryokinese'), ('Hussar', 'Husar'),
    ('Störtechologie', 'Störtechnologie'), ('zerstümmelt', 'verstümmelt'), ('Sicherheitstation', 'Sicherheitsstation'),
    ('Frachdock', 'Frachtdock'), ('Primirobot', 'Primibot'), ('Vaporobot', 'Vapobot'), ('Mecha-Ridley', 'Meta-Ridley'),
    ('ZurAusrichtung', 'Zur Ausrichtung'), ('sindÜberfälle', 'sind Überfälle'), ('zuviele', 'zu viele'),
    ('Schrapnel', 'Schrapnell'), ('entgegenahm', 'entgegennahm'), ('Dei Weisheit', 'Die Weisheit'), ('Schuß', 'Schuss'),
    ('Polariserung', 'Polarisierung'), ('fröhnte', 'frönte'), ('Position: Transit Station', 'Position: Transitstation'),
    ('ereichen', 'erreichen'), ('Bombardment', 'Bombardement'), ('des öfteren', 'des Öfteren'), ('zu recht ihren', 'zu Recht ihren'),
    # A different word that changes the meaning.
    ('Phazon-Versuchung', 'Phazon-Verseuchung'),  # temptation -> contamination
    ('Pfade der Leere', 'Pfade der Lehre'),  # void -> teaching (the ways of Science)
    ('ausgelöste, freie Phazon', 'losgelöste, freie Phazon'), ('des ausgelösten Phazons', 'des losgelösten Phazons'),
    ('die starke Bande, die Husaren', 'das starke Band, das Husaren'),
    ('Vor ihnen liegt', 'Vor Ihnen liegt'), ('während wir ihren Anzug', 'während wir Ihren Anzug'),
    # Agreement and grammar.
    ('Schützenden Brustpanzer', 'Schützender Brustpanzer'), ('Schwebefähigkeit erlaubt es', 'Schwebefähigkeit erlauben es'),
    ('ihr mobiles Gefechtsschild. Dieser Schild', 'ihr mobiler Gefechtsschild. Dieser Schild'),
    ('angeordnet sein, umschließen', 'angeordnet sind, umschließen'), ('Flugfähigkeit ermöglichen ihnen', 'Flugfähigkeit ermöglicht ihnen'),
    ('widerstandsfähig, bieten ihnen', 'widerstandsfähig, bietet ihnen'), ('All diese Waffensystem lassen', 'All diese Waffensysteme lassen'),
    ('generieren, dass sie effektiv for', 'generieren, das sie effektiv vor'), ('durch enge Bereichen', 'durch enge Bereiche'),
    ('immer noch soviel Nährstoffe', 'immer noch so viele Nährstoffe'), ('unseren Feinden Demut lehren', 'unsere Feinde Demut lehren'),
    ('Überzahl wurde der Valhalla', 'Überzahl wurden der Valhalla'), ('Kurz Zeit später', 'Kurze Zeit später'),
    ('Der Treueeide vergangener', 'Den Treueeiden vergangener'), ('metamorphe Fähigkeit, die denen', 'metamorphe Fähigkeiten, die denen'),
    ('können Sie sein Satellitenverbindung', 'können Sie seine Satellitenverbindung'),
    ('mit angrenzenden Steuerterminal', 'mit angrenzendem Steuerterminal'), ('welch gewaltigen Kräfte', 'welch gewaltige Kräfte'),
    ('für uns beiden doch', 'für uns beide doch'), ('mit starken Ablagerung von', 'mit starken Ablagerungen von'),
    ('Scans deutet an', 'Scan deutet an'),
    ('Gslyss, ein wichtiger und einflussreicher Klan', 'Gslyss, einen wichtigen und einflussreichen Klan'),
    ('Leviathans umsetzen.', 'Leviathans umzusetzen.'), ('neu gewonnen Daten', 'neu gewonnene Daten'),
    ('des Leitungssystem ist', 'des Leitungssystems ist'), ('der massiven Objekte Platz', 'der massiven Objekten Platz'),
    ('kritischen System der Anlage', 'kritischen Systeme der Anlage'), ('des Gyro-Generator inaktiv', 'des Gyro-Generators inaktiv'),
    ('aller angrenzender Zugangstüren', 'aller angrenzenden Zugangstüren'), ('manche, kleinere Hindernisse', 'manche kleineren Hindernisse'),
    ('einen Halt zum Hochzuziehen', 'einen Halt zum Hochziehen'),
]
SCOPED['GERM'] += [
    ('118B8CE14B79D86F#0', 'Spiderball', 'Spider Ball'),  # map label; "Spiderball" elsewhere is an internal id
    ('5ABEFD8A891927F0#0', 'achten', 'siebten'),  # Oamus I is the 7th emperor
]
FRAGMENTS['FREN'] += [
    # Spelling and accents.
    ('Uilisez', 'Utilisez'), ('Vunérable', 'Vulnérable'), ('desactivé', 'désactivé'), ('deverrouillée', 'déverrouillée'),
    ('réparatations', 'réparations'), ('Puit incubateur', 'Puits incubateur'), ('Accés à', 'Accès à'), ('caspule', 'capsule'),
    ('deTallon', 'de Tallon'), ('deconseillée', 'déconseillée'), ('epuisée', 'épuisée'), ('signfie', 'signifie'),
    ('stationet', 'station et'), ('suffisament', 'suffisamment'), ('surchagée', 'surchargée'), ('verrouilée', 'verrouillée'),
    ('nait d', 'naît d'), ('après acalamité', 'après calamité'), ('Selectionner', 'Sélectionner'),
    ('chantiers navaux', 'chantiers navals'), ('Morpholgie', 'Morphologie'), ('accélerer', 'accélérer'),
    ('auxilliaire', 'auxiliaire'), ('bléssés', 'blessés'), ('dangeureuse', 'dangereuse'), ('fontionne', 'fonctionne'),
    ('immobilliser', 'immobiliser'), ('millitaire', 'militaire'), ('nouvelleforme', 'nouvelle forme'),
    ('négligable', 'négligeable'), ('pièger', 'piéger'), ('protègeant', 'protégeant'), ('sytèmes', 'systèmes'),
    ('génèse', 'genèse'), ('Verification', 'Vérification'),
    # Agreement and grammar.
    ('en Hypermode pourrait', 'en Hypermode pourraient'), ('unités ennemis', 'unités ennemies'),
    ("l'infanterie porte une", "l'infanterie portent une"), ('Chasseur Gandrayda', 'Chasseuse Gandrayda'),
    ('un chasseur très prisé', 'une chasseuse très prisée'), ('Pirates eux-même.', 'Pirates eux-mêmes.'),
    ('et la secouru.', 'et la secourus.'), ('a enquêté et à récupéré', 'a enquêté et a récupéré'),
    ("Fuir n'aurait servir", "Fuir n'aurait servi"), ('nous auraient poursuivi sans', 'nous auraient poursuivis sans'),
    ('Seul 6%', 'Seuls 6%'), ('Réorientation du vaisseau terminé.', 'Réorientation du vaisseau terminée.'),
    ('supérieur sont rétractés', 'supérieur sont rétractées'), ('brûlures\nfaite par', 'brûlures\nfaites par'),
    ('de la structure pourraient le faire', 'de la structure pourrait le faire'), ('Seules ses bulbes', 'Seuls ses bulbes'),
    ('ne peuvent être détruit que', 'ne peuvent être détruits que'), ('vous être utile pour', 'vous être utiles pour'),
    ('ont dû détecté', 'ont dû détecter'), ('la tête endommagé,', 'la tête endommagée,'),
    ('oméga Ridley a atteint', 'Oméga Ridley a atteint'), ('Morphologie: méta Ridley', 'Morphologie: Méta Ridley'),
    ('Morphologie: reptilicus', 'Morphologie: Reptilicus'), ('dégâts.\nvulnérable aux', 'dégâts.\nVulnérable aux'),
]
FRAGMENTS['ITAL'] += [
    # Spelling.
    ('Accesso accessore', 'Accesso ascensore'), ("l'acesso a deposito", "l'accesso al deposito"), ('ausialiaria', 'ausiliaria'),
    ('emoraggia', 'emorragia'), ('imbrarazzanti', 'imbarazzanti'), ('immagazinamento', 'immagazzinamento'),
    ('increbibilmente', 'incredibilmente'), ('pianetaNorion', 'pianeta Norion'), ('riprisitinare', 'ripristinare'),
    ('sorrtto dai', 'sorretto dai'), ('Vaporbot', 'Vaporobot'), ('Battico cardiaco', 'Battito cardiaco'), ('Fare detonare', 'Far detonare'),
    # A different word that changes the meaning.
    ('Sono le armi più pesanti riescono', 'Solo le armi più pesanti riescono'),  # "they are" -> "only"
    ('ad amministrare il vaccino', 'a somministrare il vaccino'), ('per amministrare il vaccino', 'per somministrare il vaccino'),
    # Agreement and grammar.
    ('prima di poterle distruggerle', 'prima di poterle distruggere'), ('delle forte correnti', 'delle forti correnti'),
    ('la forma peculiari', 'la forma peculiare'), ('riservato dalle truppe', 'riservato alle truppe'),
    ('contenitori ha spinto', 'contenitori hanno spinto'), ('ghiaccio.\nInvulnerabili alle', 'ghiaccio.\nInvulnerabile alle'),
]
# Corruption's Italian Bryyo logs: the last Lord of Science speaks as a woman, unlike every other language
# (and Trilogy's Italian, where it was revised).
SCOPED['ITAL'] += [
    ('3569E9C6C18163F6#2', 'Dimenticata nel suo esilio, diventata', 'Dimenticato nel suo esilio, diventato'),
    ('3569E9C6C18163F6#2', "l'ultima Signora della Scienza", "l'ultimo Signore della Scienza"),
    ('3569E9C6C18163F6#2', 'me stessa', 'me stesso'),
    ('3345060903C83E3B#2', "l'unica Signora della Scienza", "l'unico Signore della Scienza"),
]

# Broken menu tags (both discs; the English text and the European revision agree). Left as they are,
# because the runtime recognises a string by its text and an identical string elsewhere is right:
# - Corruption, German: the third button of a three-way option (FC36CD6C4FB05DE5 #3) repeats the second
#   one, choice=1 included;
# - Corruption, Spanish and Italian: a two-choice popup (12805554C7EC2D1A) uses the layout of another
#   popup (73EC9E8F6F7D0005);
# - Trilogy menu: the Default and Back buttons (FA53C4BF3E3641C6 #20, #21) lack their highlight, but
#   "Standard", "Zurück", "Atrás"... are also plain labels elsewhere; the corrupted-file notice
#   E92087CA58AB7B2C #1 is the same text as F82D90109A7F1484 #1.

# Trilogy menu (fe/GuiDVD.PAK): in every language six options light another row's highlight, three
# friend slots light none, and the friend roster notice names Metroid Prime 3 and the wrong colour
# instead of the game it is about.
_ROLLOVER_SWAP = [(86, 2, 1), (89, 1, 4), (90, 3, 2), (91, 4, 3), (108, 3, 4), (109, 4, 3)]
_SLOT_ROLLOVER = [(405, 2), (406, 4), (407, 3)]
_FRIENDS = {  # 3F89B06D5E684C6A #424
    'GERM': 'Freunde in WEISS haben Speicherdaten von &lookup=gamename;.',
    'FREN': 'Les amis affichés en BLANC ont des données de sauvegarde de &lookup=gamename;.',
    'SPAN': 'Los amigos que aparecen en BLANCO tienen datos guardados de &lookup=gamename;.',
    'ITAL': 'Gli amici indicati in BIANCO hanno dati di salvataggio di &lookup=gamename;.',
}
for _lang in _LANGS:
    for _index, _was, _now in _ROLLOVER_SWAP:
        SCOPED[_lang].append((f'{_MENU}#{_index}', f'rollover=menu{_was}_hl;', f'rollover=menu{_now}_hl;'))
    for _index, _row in _SLOT_ROLLOVER:
        SCOPED[_lang].append((f'{_MENU}#{_index}', '&wholepane;&endlink;', f'&wholepane;&rollover=menu{_row}_hl;&endlink;'))
    WHOLE[_lang].append((f'{_MENU}#424', 'Metroid Prime 3', ('raw', _FRIENDS[_lang])))
# Corruption's Italian Spring Ball prompt called it "Salto Bomba", the bomb jump (revised in Trilogy).
SCOPED['ITAL'].append(('389AF5C99B9E4714#0', 'un Salto Bomba', 'un salto'))
