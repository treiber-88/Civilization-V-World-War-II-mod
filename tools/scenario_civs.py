"""Major civilizations, leaders, traits and minor nations."""

# code: (type suffix, name, short, adjective, base civ to copy art from, colors (primary, secondary rgb 0-1), unique units)
MAJORS = {
    'GER': ('GERMANY', 'Greater German Reich', 'Germany', 'German', 'CIVILIZATION_GERMANY',
            (0.30, 0.32, 0.30), (0.85, 0.10, 0.10), [('UNITCLASS_TANK', 'UNIT_GERMAN_PANZER')]),
    'SOV': ('USSR', 'Union of Soviet Socialist Republics', 'Soviet Union', 'Soviet', 'CIVILIZATION_RUSSIA',
            (0.75, 0.05, 0.05), (1.00, 0.85, 0.10), [('UNITCLASS_CAVALRY', 'UNIT_RUSSIAN_COSSACK')]),
    'USA': ('USA', 'United States of America', 'United States', 'American', 'CIVILIZATION_AMERICA',
            (0.12, 0.25, 0.60), (1.00, 1.00, 1.00), [('UNITCLASS_BOMBER', 'UNIT_AMERICAN_B17')]),
    'GBR': ('BRITAIN', 'British Empire', 'Great Britain', 'British', 'CIVILIZATION_ENGLAND',
            (0.85, 0.40, 0.45), (0.05, 0.10, 0.40), []),
    'ITA': ('ITALY', 'Kingdom of Italy', 'Italy', 'Italian', 'CIVILIZATION_ROME',
            (0.10, 0.50, 0.20), (1.00, 1.00, 1.00), []),
    'CHN': ('CHINA', 'Republic of China', 'Nationalist China', 'Chinese', 'CIVILIZATION_CHINA',
            (0.10, 0.20, 0.55), (0.95, 0.95, 0.95), []),
    'JPN': ('JAPAN', 'Empire of Japan', 'Japan', 'Japanese', 'CIVILIZATION_JAPAN',
            (0.98, 0.98, 0.98), (0.80, 0.05, 0.10), [('UNITCLASS_FIGHTER', 'UNIT_JAPANESE_ZERO')]),
    'FRA': ('FRANCE', 'French Republic', 'France', 'French', 'CIVILIZATION_FRANCE',
            (0.25, 0.45, 0.85), (0.95, 0.95, 0.95), [('UNITCLASS_GREAT_WAR_INFANTRY', 'UNIT_FRENCH_FOREIGNLEGION')]),
}
MAJOR_ORDER = ['GER', 'SOV', 'USA', 'GBR', 'ITA', 'CHN', 'JPN', 'FRA']

# leader key: (civ code, display name, wikipedia article for the portrait, personality base leader, short bio)
LEADERS = {
    'HITLER': ('GER', 'Adolf Hitler', 'Adolf_Hitler', 'LEADER_ATTILA',
               'Chancellor of Germany from 30 January 1933 and Fuehrer from 1934, Adolf Hitler led the Nazi dictatorship that started the Second World War in Europe with the invasion of Poland in 1939.'),
    'STALIN': ('SOV', 'Joseph Stalin', 'Joseph_Stalin', 'LEADER_CATHERINE',
               'General Secretary of the Communist Party, Joseph Stalin ruled the Soviet Union from the late 1920s until 1953, overseeing forced industrialisation, the purges and the Soviet war against Germany.'),
    'ROOSEVELT': ('USA', 'Franklin D. Roosevelt', 'Franklin_D._Roosevelt', 'LEADER_WASHINGTON',
                  'Elected in November 1932 and inaugurated in March 1933, Franklin Delano Roosevelt led the United States through the Great Depression and most of the Second World War.'),
    'MACDONALD': ('GBR', 'Ramsay MacDonald', 'Ramsay_MacDonald', 'LEADER_GANDHI',
                  'Labour\'s first Prime Minister, Ramsay MacDonald headed the National Government of 1931-1935, championing disarmament and the League of Nations.'),
    'CHURCHILL': ('GBR', 'Winston Churchill', 'Winston_Churchill', 'LEADER_ELIZABETH',
                  'Prime Minister from May 1940, Winston Churchill rallied Britain and its Empire to fight on alone after the fall of France and became one of the architects of Allied victory.'),
    'MUSSOLINI': ('ITA', 'Benito Mussolini', 'Benito_Mussolini', 'LEADER_AUGUSTUS',
                  'Founder of Fascism, Benito Mussolini ruled Italy from 1922, conquered Ethiopia and Albania and joined Hitler\'s war in June 1940.'),
    'CHIANG': ('CHN', 'Chiang Kai-shek', 'Chiang_Kai-shek', 'LEADER_WU_ZETIAN',
               'Leader of the Kuomintang and of the Nationalist government in Nanking and later Chungking, Chiang Kai-shek led China\'s eight-year War of Resistance against Japan.'),
    'SAITO': ('JPN', 'Saito Makoto', 'Saitō_Makoto', 'LEADER_RAMKHAMHAENG',
              'Admiral Saito Makoto was Prime Minister of Japan from 1932 to 1934, a moderate who presided over Japan\'s withdrawal from the League of Nations after the Manchurian Incident.'),
    'TOJO': ('JPN', 'Hideki Tojo', 'Hideki_Tojo', 'LEADER_ODA_NOBUNAGA',
             'General Hideki Tojo became Prime Minister in October 1941 and led Japan into war with the United States and the British Empire.'),
    'DALADIER': ('FRA', 'Edouard Daladier', 'Édouard_Daladier', 'LEADER_NAPOLEON',
                 'Radical-Socialist Edouard Daladier first became Prime Minister of France in January 1933; in 1938 he signed the Munich Agreement and in 1939 declared war on Germany.'),
    'DEGAULLE': ('FRA', 'Charles de Gaulle', 'Charles_de_Gaulle', 'LEADER_NAPOLEON',
                 'After the fall of France in 1940, General Charles de Gaulle led the Free French from London and Brazzaville, refusing the armistice and rallying the French Empire to the Allies.'),
}
LEADER_ORDER = ['HITLER', 'STALIN', 'ROOSEVELT', 'MACDONALD', 'CHURCHILL', 'MUSSOLINI', 'CHIANG', 'SAITO', 'TOJO',
                'DALADIER', 'DEGAULLE']
MODE_LEADER = {
    '1933': {'GER': 'HITLER', 'SOV': 'STALIN', 'USA': 'ROOSEVELT', 'GBR': 'MACDONALD', 'ITA': 'MUSSOLINI',
             'CHN': 'CHIANG', 'JPN': 'SAITO', 'FRA': 'DALADIER'},
    '1942': {'GER': 'HITLER', 'SOV': 'STALIN', 'USA': 'ROOSEVELT', 'GBR': 'CHURCHILL', 'ITA': 'MUSSOLINI',
             'CHN': 'CHIANG', 'JPN': 'TOJO', 'FRA': 'DEGAULLE'},
}

# traits: civ code -> (name, description, {column: value}, extra free promotions [(unitcombat, promotion)])
TRAITS = {
    'GER': ('Blitzkrieg', 'Great Generals are earned 50% faster and give an extra +10% combat bonus. Armoured units start with the Blitz promotion.',
            {'GreatGeneralRateModifier': 50, 'GreatGeneralExtraBonus': 10}, [('UNITCOMBAT_ARMOR', 'PROMOTION_BLITZ')]),
    'SOV': ('Deep Battle', 'Land unit maintenance is 33% cheaper. +15% combat strength when fighting a larger civilization.',
            {'LandUnitMaintenanceModifier': -33, 'CombatBonusVsLargerCiv': 15}, []),
    'USA': ('Arsenal of Democracy', 'Naval unit maintenance is 50% cheaper and Great People are born 25% faster. Gold cost of acquiring tiles is reduced by 50%.',
            {'NavalUnitMaintenanceModifier': -50, 'GreatPeopleRateModifier': 25, 'PlotBuyCostModifier': -50}, []),
    'GBR': ('Rule, Britannia', 'Naval unit maintenance is 33% cheaper, +1 spy, and embarked units have +1 movement.',
            {'NavalUnitMaintenanceModifier': -33, 'ExtraSpies': 1, 'ExtraEmbarkMoves': 1}, []),
    'ITA': ('Mare Nostrum', 'Golden Ages last 50% longer and +25% Influence from gifts to city-states. Naval units start with Supply (heal outside friendly territory).',
            {'GoldenAgeDurationModifier': 50, 'CityStateFriendshipModifier': 25}, [('UNITCOMBAT_NAVALMELEE', 'PROMOTION_SUPPLY')]),
    'CHN': ('War of Resistance', '+25% combat strength against more technologically advanced and larger civilizations.',
            {'CombatBonusVsHigherTech': 25, 'CombatBonusVsLargerCiv': 25}, []),
    'JPN': ('Bushido', 'Units fight at full strength even when damaged.',
            {'FightWellDamaged': 1}, []),
    'FRA': ('La France Combattante', '+15% combat strength against larger civilizations. Gain Culture from killing enemy units (50% of their strength).',
            {'CombatBonusVsLargerCiv': 15, 'CultureFromKills': 50}, []),
}

# Diplomacy lines (RESPONSE types that Brave New World leaders define individually)
DIALOGUE = {
    'HITLER': {
        'FIRSTGREETING': 'I am Adolf Hitler, Fuehrer of the German Reich. Germany has awakened, and the world will soon learn what that means.',
        'DEFEATED': 'Then the German people have proven themselves unworthy... Let it all burn.',
        'GREETING_POLITE_HELLO': 'Ah, a friend of the Reich. What can Germany do for you?',
        'GREETING_NEUTRAL_HELLO': 'You stand before the Fuehrer. Speak.',
        'GREETING_HOSTILE_HELLO': 'You test my patience. Say what you came to say.',
        'EXPANSION_SERIOUS_WARNING': 'Germany requires Lebensraum. Your settlers stand in its way.',
        'HOSTILE_AGGRESSIVE_MILITARY_WARNING': 'Your armies gather on my frontier. I would think very carefully before provoking the Wehrmacht.',
        'LUXURY_TRADE': 'The Reich has goods to spare. Let us trade.',
        'OPEN_BORDERS_EXCHANGE': 'Let our columns pass freely, and yours may pass through the Reich.',
        'REQUEST': 'Germany asks a small favour of you. I trust you will not refuse.',
    },
    'STALIN': {
        'FIRSTGREETING': 'I am Stalin, General Secretary of the Communist Party of the Soviet Union. You may speak.',
        'DEFEATED': 'History will judge who was right. The revolution is not finished.',
        'GREETING_POLITE_HELLO': 'Comrade. The Soviet people greet you.',
        'GREETING_NEUTRAL_HELLO': 'What is it you want from the Soviet Union?',
        'GREETING_HOSTILE_HELLO': 'You again. Be brief.',
        'EXPANSION_SERIOUS_WARNING': 'Your expansion threatens the security of the Soviet Union. That will not be tolerated.',
        'HOSTILE_AGGRESSIVE_MILITARY_WARNING': 'The Red Army has noticed your troops. It is not afraid of them.',
        'LUXURY_TRADE': 'The Five-Year Plan has produced a surplus. A fair exchange, perhaps?',
        'OPEN_BORDERS_EXCHANGE': 'An agreement on passage. Purely practical, of course.',
        'REQUEST': 'The Soviet Union has a request. I suggest you consider it favourably.',
    },
    'ROOSEVELT': {
        'FIRSTGREETING': 'Franklin Roosevelt, President of the United States. The only thing we have to fear is fear itself, my friend.',
        'DEFEATED': 'Then America has failed... but the idea of freedom will outlive us all.',
        'GREETING_POLITE_HELLO': 'Good to see you again, my friend. How can we help?',
        'GREETING_NEUTRAL_HELLO': 'Welcome. What brings you to Washington?',
        'GREETING_HOSTILE_HELLO': 'I cannot say I am pleased to see you. What do you want?',
        'EXPANSION_SERIOUS_WARNING': 'Your expansion is causing real concern on this side of the ocean.',
        'HOSTILE_AGGRESSIVE_MILITARY_WARNING': 'We do not seek war, but America will not stand by while you mass troops on our doorstep.',
        'LUXURY_TRADE': 'American industry has plenty to offer. Shall we make a deal?',
        'OPEN_BORDERS_EXCHANGE': 'Good neighbours keep their doors open. What do you say?',
        'REQUEST': 'I have a favour to ask - one friend to another.',
    },
    'MACDONALD': {
        'FIRSTGREETING': 'Ramsay MacDonald, Prime Minister of the National Government. Let us settle our differences at the conference table, not the battlefield.',
        'DEFEATED': 'Disarmament was a noble dream. It seems the world was not ready for it.',
        'GREETING_POLITE_HELLO': 'A pleasure, as always. What may His Majesty\'s Government do for you?',
        'GREETING_NEUTRAL_HELLO': 'Good day. What matter brings you to London?',
        'GREETING_HOSTILE_HELLO': 'I had hoped for better relations between us. What is it?',
        'EXPANSION_SERIOUS_WARNING': 'Your expansion is upsetting the balance of power. Britain cannot ignore it.',
        'HOSTILE_AGGRESSIVE_MILITARY_WARNING': 'This build-up of arms on our borders is contrary to the spirit of Geneva.',
        'LUXURY_TRADE': 'The Empire trades with all the world. Shall we come to terms?',
        'OPEN_BORDERS_EXCHANGE': 'Free passage between our nations would serve the cause of peace.',
        'REQUEST': 'His Majesty\'s Government would be grateful for your assistance.',
    },
    'CHURCHILL': {
        'FIRSTGREETING': 'Winston Churchill, Prime Minister. I have nothing to offer but blood, toil, tears and sweat - and the friendship of the British Empire, should you deserve it.',
        'DEFEATED': 'We shall never surrender... and yet, here we are. Posterity will remember that we fought.',
        'GREETING_POLITE_HELLO': 'My dear friend! Come in, come in. A cigar?',
        'GREETING_NEUTRAL_HELLO': 'You have the floor. Do be quick about it.',
        'GREETING_HOSTILE_HELLO': 'I see you have come crawling to Downing Street. Well?',
        'EXPANSION_SERIOUS_WARNING': 'An appeaser is one who feeds a crocodile, hoping it will eat him last. I am no appeaser. Halt your expansion.',
        'HOSTILE_AGGRESSIVE_MILITARY_WARNING': 'We shall fight on the beaches, we shall fight on the landing grounds. Withdraw your troops.',
        'LUXURY_TRADE': 'Britain has goods to trade, and I have a war to pay for.',
        'OPEN_BORDERS_EXCHANGE': 'Let our men pass through your lands and yours through ours.',
        'REQUEST': 'Give us the tools, and we will finish the job.',
    },
    'MUSSOLINI': {
        'FIRSTGREETING': 'I am Benito Mussolini, Il Duce! Rome shall rise again, and the Mediterranean shall be our sea once more.',
        'DEFEATED': 'Traitors... all of them traitors. The Empire falls.',
        'GREETING_POLITE_HELLO': 'Ah, my friend! Italy welcomes you with open arms.',
        'GREETING_NEUTRAL_HELLO': 'The Duce will hear you. Speak.',
        'GREETING_HOSTILE_HELLO': 'You dare to show your face in Rome?',
        'EXPANSION_SERIOUS_WARNING': 'Your colonies encroach on Italy\'s place in the sun. Withdraw!',
        'HOSTILE_AGGRESSIVE_MILITARY_WARNING': 'Eight million bayonets are watching your armies. Think again.',
        'LUXURY_TRADE': 'Italy offers you the finest goods in the world. Let us trade.',
        'OPEN_BORDERS_EXCHANGE': 'Let our legions march through your country, and yours through mine.',
        'REQUEST': 'Il Duce asks for your assistance. Do not disappoint him.',
    },
    'CHIANG': {
        'FIRSTGREETING': 'I am Chiang Kai-shek, Generalissimo of the Republic of China. China seeks friends who respect her sovereignty.',
        'DEFEATED': 'The Republic has fallen... but China endures.',
        'GREETING_POLITE_HELLO': 'Welcome, friend of China.',
        'GREETING_NEUTRAL_HELLO': 'The Generalissimo will receive you.',
        'GREETING_HOSTILE_HELLO': 'Your hostility toward China has not gone unnoticed. Why are you here?',
        'EXPANSION_SERIOUS_WARNING': 'China has lost too much territory already. Your encroachment must stop.',
        'HOSTILE_AGGRESSIVE_MILITARY_WARNING': 'We have traded space for time before. Do not make us do it again.',
        'LUXURY_TRADE': 'China has silk and tea and much else. Shall we trade?',
        'OPEN_BORDERS_EXCHANGE': 'A road for a road. Open borders between us?',
        'REQUEST': 'The Republic of China requests your aid.',
    },
    'SAITO': {
        'FIRSTGREETING': 'I am Admiral Saito Makoto, Prime Minister of His Imperial Majesty\'s government. Japan desires stability in Asia.',
        'DEFEATED': 'I have failed the Emperor. Forgive me.',
        'GREETING_POLITE_HELLO': 'You honour us with your visit.',
        'GREETING_NEUTRAL_HELLO': 'Welcome to Tokyo. What is your business?',
        'GREETING_HOSTILE_HELLO': 'Relations between us are strained. Speak plainly.',
        'EXPANSION_SERIOUS_WARNING': 'Your expansion into Japan\'s sphere is unacceptable.',
        'HOSTILE_AGGRESSIVE_MILITARY_WARNING': 'The Imperial Navy observes your movements with great concern.',
        'LUXURY_TRADE': 'Japanese industry is ready to do business.',
        'OPEN_BORDERS_EXCHANGE': 'An exchange of passage rights would be acceptable.',
        'REQUEST': 'The government of Japan has a request.',
    },
    'TOJO': {
        'FIRSTGREETING': 'I am General Tojo Hideki, Prime Minister of the Empire of Japan. Asia belongs to the Asians.',
        'DEFEATED': 'The Empire has fallen... I alone bear the responsibility.',
        'GREETING_POLITE_HELLO': 'Welcome, friend of the Co-Prosperity Sphere.',
        'GREETING_NEUTRAL_HELLO': 'State your business with the Empire.',
        'GREETING_HOSTILE_HELLO': 'Your insolence is noted. What do you want?',
        'EXPANSION_SERIOUS_WARNING': 'These lands belong to the Greater East Asia Co-Prosperity Sphere. Withdraw.',
        'HOSTILE_AGGRESSIVE_MILITARY_WARNING': 'The Imperial Army does not retreat. Remove your soldiers from our border.',
        'LUXURY_TRADE': 'The Empire requires resources. Let us trade.',
        'OPEN_BORDERS_EXCHANGE': 'Grant us passage, and you shall have passage.',
        'REQUEST': 'The Empire requires your cooperation.',
    },
    'DALADIER': {
        'FIRSTGREETING': 'Edouard Daladier, President of the Council. France wants peace - and security.',
        'DEFEATED': 'France has fallen. I did what I could.',
        'GREETING_POLITE_HELLO': 'Bienvenue, my friend.',
        'GREETING_NEUTRAL_HELLO': 'Good day. What brings you to Paris?',
        'GREETING_HOSTILE_HELLO': 'You are not welcome here. Be brief.',
        'EXPANSION_SERIOUS_WARNING': 'Your expansion threatens French security. We will not allow it.',
        'HOSTILE_AGGRESSIVE_MILITARY_WARNING': 'France has the Maginot Line and the finest army in Europe. Withdraw your troops.',
        'LUXURY_TRADE': 'France has much to offer. Shall we trade?',
        'OPEN_BORDERS_EXCHANGE': 'Open borders between our nations would benefit us both.',
        'REQUEST': 'France asks for your help in this matter.',
    },
    'DEGAULLE': {
        'FIRSTGREETING': 'I am General de Gaulle. France has lost a battle, but France has not lost the war.',
        'DEFEATED': 'Whatever happens, the flame of French resistance must not be extinguished.',
        'GREETING_POLITE_HELLO': 'Mon ami. France remembers her friends.',
        'GREETING_NEUTRAL_HELLO': 'The General is listening.',
        'GREETING_HOSTILE_HELLO': 'France does not forget an insult. What do you want?',
        'EXPANSION_SERIOUS_WARNING': 'These territories are French. Your encroachment is intolerable.',
        'HOSTILE_AGGRESSIVE_MILITARY_WARNING': 'Fighting France does not bow. Pull back your troops.',
        'LUXURY_TRADE': 'Free France needs resources for the struggle. Let us trade.',
        'OPEN_BORDERS_EXCHANGE': 'Free passage for our forces would serve the common cause.',
        'REQUEST': 'France asks - France does not beg - for your assistance.',
    },
}
DIALOGUE_TYPES = {
    'FIRSTGREETING': 'RESPONSE_FIRST_GREETING', 'DEFEATED': 'RESPONSE_DEFEATED',
    'GREETING_POLITE_HELLO': 'RESPONSE_GREETING_POLITE_HELLO', 'GREETING_NEUTRAL_HELLO': 'RESPONSE_GREETING_NEUTRAL_HELLO',
    'GREETING_HOSTILE_HELLO': 'RESPONSE_GREETING_HOSTILE_HELLO', 'EXPANSION_SERIOUS_WARNING': 'RESPONSE_EXPANSION_SERIOUS_WARNING',
    'HOSTILE_AGGRESSIVE_MILITARY_WARNING': 'RESPONSE_HOSTILE_AGGRESSIVE_MILITARY_WARNING', 'LUXURY_TRADE': 'RESPONSE_LUXURY_TRADE',
    'OPEN_BORDERS_EXCHANGE': 'RESPONSE_OPEN_BORDERS_EXCHANGE', 'REQUEST': 'RESPONSE_REQUEST',
}

# minor nations: code -> (TYPE suffix, name, adjective, trait, color, art style key, name in 1942 if different)
ART = {'EU': ('ARTSTYLE_EUROPEAN', '_EURO', 'EUROPEAN '), 'AS': ('ARTSTYLE_ASIAN', '_ASIA', 'ASIAN '),
       'ME': ('ARTSTYLE_MIDDLE_EAST', '_AFRI', 'AFRICAN '), 'AM': ('ARTSTYLE_SOUTH_AMERICA', '_AMER', 'AMERICAN '),
       'MED': ('ARTSTYLE_GRECO_ROMAN', '_MED', 'MEDITERRANEAN ')}
MINORS = {
    'POL': ('POLAND', 'Poland', 'Polish', 'MILITARISTIC', 'PLAYERCOLOR_MINOR_WHITE', 'EU', None),
    'CZE': ('CZECHOSLOVAKIA', 'Czechoslovakia', 'Czechoslovak', 'MERCANTILE', 'PLAYERCOLOR_MINOR_BLUE', 'EU', 'Slovakia'),
    'AUT': ('AUSTRIA', 'Austria', 'Austrian', 'CULTURED', 'PLAYERCOLOR_MINOR_LIGHT_ORANGE', 'EU', None),
    'HUN': ('HUNGARY', 'Hungary', 'Hungarian', 'MILITARISTIC', 'PLAYERCOLOR_MINOR_GREEN', 'EU', None),
    'ROM': ('ROMANIA', 'Romania', 'Romanian', 'MERCANTILE', 'PLAYERCOLOR_MINOR_YELLOW', 'EU', None),
    'BUL': ('BULGARIA', 'Bulgaria', 'Bulgarian', 'MILITARISTIC', 'PLAYERCOLOR_MINOR_LIGHT_GREEN', 'EU', None),
    'YUG': ('YUGOSLAVIA', 'Yugoslavia', 'Yugoslav', 'MILITARISTIC', 'PLAYERCOLOR_MINOR_MIDDLE_BLUE', 'EU', 'Croatia'),
    'GRE': ('GREECE', 'Greece', 'Greek', 'MARITIME', 'PLAYERCOLOR_MINOR_LIGHT_BLUE', 'MED', None),
    'ALB': ('ALBANIA', 'Albania', 'Albanian', 'MILITARISTIC', 'PLAYERCOLOR_MINOR_PURPLE', 'MED', None),
    'TUR': ('TURKEY', 'Turkey', 'Turkish', 'MILITARISTIC', 'PLAYERCOLOR_MINOR_PEACH', 'ME', None),
    'SPA': ('SPAIN', 'Spain', 'Spanish', 'RELIGIOUS', 'PLAYERCOLOR_MINOR_LIGHT_YELLOW', 'MED', None),
    'POR': ('PORTUGAL', 'Portugal', 'Portuguese', 'MARITIME', 'PLAYERCOLOR_MINOR_MIDDLE_CYAN', 'MED', None),
    'SWI': ('SWITZERLAND', 'Switzerland', 'Swiss', 'MERCANTILE', 'PLAYERCOLOR_MINOR_GRAY', 'EU', None),
    'SWE': ('SWEDEN', 'Sweden', 'Swedish', 'MERCANTILE', 'PLAYERCOLOR_MINOR_CYAN', 'EU', None),
    'NOR': ('NORWAY', 'Norway', 'Norwegian', 'MARITIME', 'PLAYERCOLOR_MINOR_LIGHT_PURPLE', 'EU', None),
    'DEN': ('DENMARK', 'Denmark', 'Danish', 'MARITIME', 'PLAYERCOLOR_MINOR_PEACH', 'EU', None),
    'FIN': ('FINLAND', 'Finland', 'Finnish', 'MILITARISTIC', 'PLAYERCOLOR_MINOR_LIGHT_BLUE', 'EU', None),
    'NED': ('NETHERLANDS', 'Netherlands', 'Dutch', 'MERCANTILE', 'PLAYERCOLOR_MINOR_LIGHT_ORANGE', 'EU', None),
    'BEL': ('BELGIUM', 'Belgium', 'Belgian', 'MERCANTILE', 'PLAYERCOLOR_MINOR_YELLOW', 'EU', None),
    'IRL': ('IRELAND', 'Ireland', 'Irish', 'RELIGIOUS', 'PLAYERCOLOR_MINOR_GREEN', 'EU', None),
    'ICE': ('ICELAND', 'Iceland', 'Icelandic', 'MARITIME', 'PLAYERCOLOR_MINOR_MIDDLE_CYAN', 'EU', None),
    'LIT': ('LITHUANIA', 'Lithuania', 'Lithuanian', 'CULTURED', 'PLAYERCOLOR_MINOR_LIGHT_GREEN', 'EU', None),
    'LAT': ('LATVIA', 'Latvia', 'Latvian', 'MARITIME', 'PLAYERCOLOR_MINOR_MIDDLE_PURPLE', 'EU', None),
    'EST': ('ESTONIA', 'Estonia', 'Estonian', 'MARITIME', 'PLAYERCOLOR_MINOR_MIDDLE_BLUE', 'EU', None),
    'SAU': ('SAUDI_ARABIA', 'Saudi Arabia', 'Saudi', 'RELIGIOUS', 'PLAYERCOLOR_MINOR_LIGHT_GREEN', 'ME', None),
    'IRQ': ('IRAQ', 'Iraq', 'Iraqi', 'MERCANTILE', 'PLAYERCOLOR_MINOR_MIDDLE_PURPLE', 'ME', None),
    'IRN': ('PERSIA', 'Persia', 'Persian', 'CULTURED', 'PLAYERCOLOR_MINOR_CYAN', 'ME', 'Iran'),
    'AFG': ('AFGHANISTAN', 'Afghanistan', 'Afghan', 'MILITARISTIC', 'PLAYERCOLOR_MINOR_PEACH', 'ME', None),
    'ETH': ('ETHIOPIA', 'Ethiopia', 'Ethiopian', 'RELIGIOUS', 'PLAYERCOLOR_MINOR_YELLOW', 'ME', None),
    'LBR': ('LIBERIA', 'Liberia', 'Liberian', 'MERCANTILE', 'PLAYERCOLOR_MINOR_LIGHT_PURPLE', 'ME', None),
    'SIA': ('SIAM', 'Siam', 'Siamese', 'CULTURED', 'PLAYERCOLOR_MINOR_PURPLE', 'AS', 'Thailand'),
    'MON': ('MONGOLIA', 'Mongolia', 'Mongolian', 'MILITARISTIC', 'PLAYERCOLOR_MINOR_LIGHT_BLUE', 'AS', None),
    'TIB': ('TIBET', 'Tibet', 'Tibetan', 'RELIGIOUS', 'PLAYERCOLOR_MINOR_LIGHT_ORANGE', 'AS', None),
    'MEX': ('MEXICO', 'Mexico', 'Mexican', 'CULTURED', 'PLAYERCOLOR_MINOR_GREEN', 'AM', None),
    'CUB': ('CUBA', 'Cuba', 'Cuban', 'MERCANTILE', 'PLAYERCOLOR_MINOR_BLUE', 'AM', None),
    'BRA': ('BRAZIL', 'Brazil', 'Brazilian', 'MERCANTILE', 'PLAYERCOLOR_MINOR_LIGHT_YELLOW', 'AM', None),
    'ARG': ('ARGENTINA', 'Argentina', 'Argentine', 'MERCANTILE', 'PLAYERCOLOR_MINOR_LIGHT_BLUE', 'AM', None),
    'CHL': ('CHILE', 'Chile', 'Chilean', 'MARITIME', 'PLAYERCOLOR_MINOR_WHITE', 'AM', None),
    'PRU': ('PERU', 'Peru', 'Peruvian', 'CULTURED', 'PLAYERCOLOR_MINOR_GRAY', 'AM', None),
    'COL': ('COLOMBIA', 'Colombia', 'Colombian', 'RELIGIOUS', 'PLAYERCOLOR_MINOR_YELLOW', 'AM', None),
    'VEN': ('VENEZUELA', 'Venezuela', 'Venezuelan', 'MERCANTILE', 'PLAYERCOLOR_MINOR_MIDDLE_CYAN', 'AM', None),
}
MINOR_ORDER = list(MINORS.keys())
assert len(MINOR_ORDER) <= 41

# ----------------------------------------------------------------------------- diplomacy at start
AXIS = ['GER', 'ITA', 'JPN']
ALLIES = ['SOV', 'USA', 'GBR', 'CHN', 'FRA']
# pairs that were NOT at war in December 1942
PEACE_1942 = {('JPN', 'SOV')}
# minor relations in 1942: code -> (ally major, [majors it is at war with])
MINOR_1942 = {
    'FIN': ('GER', ['SOV', 'GBR']),
    'ROM': ('GER', ['SOV', 'GBR', 'USA']),
    'HUN': ('GER', ['SOV', 'GBR', 'USA']),
    'BUL': ('GER', ['GBR', 'USA']),
    'YUG': ('GER', ['SOV', 'GBR', 'USA']),       # Independent State of Croatia
    'CZE': ('GER', ['SOV', 'GBR', 'USA']),       # Slovak Republic
    'SIA': ('JPN', ['GBR', 'USA']),
    'MEX': ('USA', ['GER', 'ITA', 'JPN']),
    'BRA': ('USA', ['GER', 'ITA']),
    'CUB': ('USA', ['GER', 'ITA', 'JPN']),
    'BEL': ('GBR', ['GER', 'ITA', 'JPN']),       # Belgian Congo / government in exile
    'NED': ('GBR', ['GER', 'ITA', 'JPN']),       # Surinam / government in exile
    'ETH': ('GBR', ['GER', 'ITA', 'JPN']),
    'IRQ': ('GBR', []),
    'IRN': ('GBR', []),                          # Anglo-Soviet occupation
    'MON': ('SOV', []),
}
MINOR_1933 = {
    'MON': ('SOV', []),                          # Soviet satellite
    'ALB': ('ITA', []),                          # Italian protectorate in all but name
    'IRQ': ('GBR', []),
    'CUB': ('USA', []),
    'POL': ('FRA', []), 'CZE': ('FRA', []),      # French alliance system
}
