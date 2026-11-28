"""PlayGo question bank: 20 questions for each topic in the create-game form.

Every entry is a tuple: (question, correct answer, wrong 1, wrong 2, wrong 3).

Why tuples instead of the {"options": [...], "correct_answer": 1} format that
main.py uses: when the correct answer is written as its own item, there is no
index to miscount by hand. The index is computed by code after the options
are shuffled, so a typo can never point at the wrong answer, and the right
answer lands in a random slot every game instead of the slot it was typed in.

Questions were written to avoid anything that changes over time (current
office holders, latest records, current prices), so they stay correct without
updates. Please still skim them before a big party and tell me about anything
that looks off: a bank of 300 questions deserves a second pair of eyes.
"""

import random
import re


KENYAN_QUESTION_BANK = {

    "General Knowledge": [
        ("What is the capital city of Kenya?", "Nairobi", "Mombasa", "Kisumu", "Nakuru"),
        ("What is the highest mountain in Kenya?", "Mount Kenya", "Mount Kilimanjaro", "Mount Elgon", "Mount Longonot"),
        ("In which year did Kenya gain independence from Britain?", "1963", "1957", "1960", "1964"),
        ("Who was Kenya's first President?", "Jomo Kenyatta", "Daniel arap Moi", "Mwai Kibaki", "Tom Mboya"),
        ("Which two languages are Kenya's official languages?", "English and Kiswahili", "English and French", "Kiswahili and Kikuyu", "English and Luo"),
        ("What is the currency of Kenya?", "Kenyan shilling", "Kenyan dollar", "Kenyan rand", "Kenyan birr"),
        ("Which lake is shared by Kenya, Uganda and Tanzania?", "Lake Victoria", "Lake Turkana", "Lake Naivasha", "Lake Tanganyika"),
        ("Which Kenyan game reserve is famous for the wildebeest river crossings?", "Maasai Mara", "Amboseli", "Tsavo East", "Samburu"),
        ("How many counties does Kenya have?", "47", "42", "50", "8"),
        ("Which colour is NOT on the Kenyan flag?", "Yellow", "Black", "Red", "Green"),
        ("What does the Swahili word 'Harambee' mean?", "Let us all pull together", "Welcome home", "Peace and love", "Hard work pays"),
        ("Which ocean borders Kenya's coast?", "Indian Ocean", "Atlantic Ocean", "Pacific Ocean", "Arctic Ocean"),
        ("Which imaginary line crosses Kenya, near the town of Nanyuki?", "The Equator", "The Tropic of Cancer", "The Prime Meridian", "The Tropic of Capricorn"),
        ("Which Kenyan city is the country's main seaport?", "Mombasa", "Kisumu", "Eldoret", "Nyeri"),
        ("Which of these animals is NOT one of Africa's Big Five?", "Giraffe", "Lion", "Leopard", "Buffalo"),
        ("Which Kenyan woman won the Nobel Peace Prize in 2004?", "Wangari Maathai", "Martha Karua", "Grace Ogot", "Charity Ngilu"),
        ("The Standard Gauge Railway links Nairobi with which port city?", "Mombasa", "Kisumu", "Lamu", "Malindi"),
        ("On which date is Jamhuri Day celebrated in Kenya?", "12 December", "1 June", "20 October", "27 August"),
        ("Which Kenyan highland town is nicknamed the 'Home of Champions' for its runners?", "Iten", "Kericho", "Nyahururu", "Kitale"),
        ("What does the popular Kenyan dish 'nyama choma' consist of?", "Grilled meat", "Maize and beans", "Fried fish", "Spiced rice"),
    ],

    "Science": [
        ("The Great Rift Valley that runs through Kenya was formed mainly by the movement of what?", "Tectonic plates", "Ocean currents", "Glaciers", "Strong winds"),
        ("Mount Kenya is what kind of mountain?", "An extinct volcano", "A fold mountain", "A block mountain", "An uplifted plateau"),
        ("The famous 'Turkana Boy' fossil found in Kenya belongs to which species?", "Homo erectus", "Homo sapiens", "Neanderthal", "Australopithecus afarensis"),
        ("Which family is famous for fossil discoveries in Kenya and Tanzania?", "The Leakey family", "The Darwin family", "The Curie family", "The Wright family"),
        ("Which gas do plants absorb from the air for photosynthesis?", "Carbon dioxide", "Oxygen", "Nitrogen", "Helium"),
        ("What is the chemical formula for table salt?", "NaCl", "H2O", "CO2", "KCl"),
        ("What is the hardest natural substance on Earth?", "Diamond", "Gold", "Iron", "Quartz"),
        ("Which planet is closest to the Sun?", "Mercury", "Venus", "Earth", "Mars"),
        ("Approximately how fast does light travel?", "300,000 km per second", "3,000 km per second", "30,000 km per second", "3 million km per second"),
        ("How many bones are in an adult human body?", "206", "106", "256", "306"),
        ("Which gas makes up most of Earth's atmosphere?", "Nitrogen", "Oxygen", "Carbon dioxide", "Argon"),
        ("Malaria is spread by the bite of which insect?", "Female Anopheles mosquito", "Tsetse fly", "Housefly", "Sandfly"),
        ("Which element has the chemical symbol Fe?", "Iron", "Fluorine", "Lead", "Silver"),
        ("In which part of a plant cell does photosynthesis take place?", "Chloroplasts", "Nucleus", "Mitochondria", "Cell wall"),
        ("What gives the flamingos at Lake Nakuru their pink colour?", "Pigments in the algae and tiny creatures they eat", "Minerals in the lake water", "Sunburn from the equatorial sun", "A natural dye in their feathers from birth"),
        ("Which force keeps the planets in orbit around the Sun?", "Gravity", "Magnetism", "Friction", "Electricity"),
        ("Roughly how long is daylight near the equator, all year round?", "About 12 hours", "About 8 hours", "About 16 hours", "About 20 hours"),
        ("At sea level, at what temperature does water boil?", "100°C", "90°C", "110°C", "212°C"),
        ("What is the largest organ of the human body?", "Skin", "Liver", "Lungs", "Heart"),
        ("Which blood cells carry oxygen around the body?", "Red blood cells", "White blood cells", "Platelets", "Plasma cells"),
    ],

    "Artificial Intelligence": [
        ("What does 'AI' stand for?", "Artificial Intelligence", "Automated Internet", "Advanced Input", "Applied Integration"),
        ("Who coined the term 'artificial intelligence' in the 1950s?", "John McCarthy", "Alan Turing", "Bill Gates", "Elon Musk"),
        ("Which scientist proposed the famous 'Turing Test' for machine intelligence?", "Alan Turing", "John McCarthy", "Ada Lovelace", "Claude Shannon"),
        ("Which company created ChatGPT?", "OpenAI", "Google", "Microsoft", "Tesla"),
        ("What does 'LLM' stand for in AI?", "Large Language Model", "Long Learning Machine", "Linked Logic Module", "Light Language Memory"),
        ("Which AI program defeated Go champion Lee Sedol in 2016?", "AlphaGo", "Deep Blue", "Watson", "ELIZA"),
        ("Which computer beat chess champion Garry Kasparov in 1997?", "Deep Blue", "AlphaGo", "Watson", "Siri"),
        ("Which programming language is most widely used for AI and machine learning?", "Python", "COBOL", "Pascal", "Fortran"),
        ("Artificial neural networks are loosely inspired by what?", "The human brain", "The solar system", "The internet", "Spider webs"),
        ("What does 'GPU' stand for, the chips often used to train AI models?", "Graphics Processing Unit", "General Power Unit", "Graphical Program Utility", "Global Processing Unit"),
        ("In machine learning, the data used to teach a model is called what?", "Training data", "Output data", "Spare data", "Backup data"),
        ("Which company makes the voice assistant Siri?", "Apple", "Google", "Amazon", "Samsung"),
        ("ELIZA, one of the first chatbots, was created in the 1960s at which institute?", "MIT", "Oxford", "Stanford", "Harvard"),
        ("When an AI confidently gives a false answer, this is often called what?", "A hallucination", "A compilation", "An encryption", "An update"),
        ("AI that can create new text, images or music is called what?", "Generative AI", "Reactive AI", "Archival AI", "Binary AI"),
        ("Which DeepMind system predicts the 3D structure of proteins?", "AlphaFold", "AlphaGo", "Gemini", "Deep Blue"),
        ("What does computer vision allow machines to do?", "Understand images and video", "Browse the internet faster", "Cool down processors", "Print documents"),
        ("What is the instruction you give to a chatbot called?", "A prompt", "A patch", "A port", "A packet"),
        ("Which company developed the AI model family called Gemini?", "Google", "Meta", "Apple", "IBM"),
        ("Supervised learning is trained on data that is what?", "Labelled with the correct answers", "Completely random", "Written in code only", "Deleted after use"),
    ],

    "Machine Learning": [
        ("Which technique is typically used to predict a number, like the price of a house?", "Linear regression", "K-means clustering", "Sorting", "Tokenization"),
        ("Deciding whether an email is spam or not spam is what type of problem?", "Classification", "Regression", "Clustering", "Compression"),
        ("What is 'overfitting'?", "A model that memorises its training data but fails on new data", "A model that trains too fast", "A model with no features", "A model that is too small"),
        ("PyTorch was originally developed by which company?", "Meta (Facebook)", "Google", "Amazon", "Apple"),
        ("Which Python library is known for classic algorithms like decision trees and SVMs?", "scikit-learn", "Flask", "Django", "Pygame"),
        ("Why do we keep a separate test set?", "To check how the model performs on unseen data", "To make training faster", "To store backups", "To reduce file size"),
        ("K-means is an example of what kind of learning?", "Unsupervised learning", "Supervised learning", "Reinforcement learning", "Rule-based learning"),
        ("Accuracy is the number of correct predictions divided by what?", "The total number of predictions", "The number of features", "The number of wrong predictions", "The training time"),
        ("Which of these is commonly used to measure error in regression?", "RMSE", "Confusion matrix", "Precision", "Recall"),
        ("What is the goal of gradient descent?", "To minimise the model's loss", "To clean the data", "To collect more rows", "To plot charts"),
        ("In a dataset, the input columns used to make predictions are called what?", "Features", "Labels", "Folders", "Layers"),
        ("A random forest is made up of many of what?", "Decision trees", "Neural networks", "Clusters", "Databases"),
        ("What does 'NLP' stand for in AI?", "Natural Language Processing", "New Learning Protocol", "Network Layer Programming", "Neural Logic Pipeline"),
        ("Which Python library is widely used for working with DataFrames?", "pandas", "Flask", "Requests", "Pillow"),
        ("A confusion matrix shows what?", "Correct and incorrect predictions for each class", "The model's file size", "How fast training ran", "The order of the columns"),
        ("A mobile-money company wants to catch fraud, but only about 1 in 1,000 transactions is fraudulent. What is this data problem called?", "Class imbalance", "Overfitting", "Data leakage", "Normalisation"),
        ("A model that is too simple to capture the patterns in the data is said to be what?", "Underfitting", "Overfitting", "Overclocked", "Encrypted"),
        ("What is cross-validation used for?", "Evaluating a model on different splits of the data", "Translating data into another language", "Compressing a dataset", "Choosing a colour scheme"),
        ("In supervised learning, the correct answer the model learns to predict is called what?", "The label (target)", "The feature", "The epoch", "The bias"),
        ("Deep learning uses neural networks with many what?", "Layers", "Screens", "Keyboards", "Folders"),
    ],

    "Technology": [
        ("In which year was M-Pesa launched in Kenya?", "2007", "2003", "2010", "2015"),
        ("In 'M-Pesa', what does the Swahili word 'pesa' mean?", "Money", "Phone", "Peace", "Pay-day"),
        ("What does the Swahili word 'Ushahidi', the name of a Kenyan-born mapping platform, mean?", "Testimony", "Freedom", "Market", "Friendship"),
        ("What nickname is Nairobi's technology scene known by?", "Silicon Savannah", "Silicon Valley East", "Tech Safari", "Digital Delta"),
        ("Which Kenyan company operates the M-Pesa mobile money service?", "Safaricom", "Airtel", "Telkom", "Equity Bank"),
        ("Konza Technopolis, Kenya's planned 'smart city', is in which county?", "Machakos", "Nakuru", "Kisumu", "Mombasa"),
        ("Codes like *144# that you dial on a basic phone use which technology?", "USSD", "Bluetooth", "NFC", "GPS"),
        ("What does HTML stand for?", "HyperText Markup Language", "High Tech Machine Language", "Home Tool Markup Language", "Hyper Transfer Mail Link"),
        ("What does 'CPU' stand for?", "Central Processing Unit", "Computer Power Utility", "Central Program Update", "Core Peripheral Unit"),
        ("Who co-founded Microsoft with Paul Allen?", "Bill Gates", "Steve Jobs", "Mark Zuckerberg", "Jeff Bezos"),
        ("Which company develops the Android operating system?", "Google", "Apple", "Microsoft", "Nokia"),
        ("What does 'URL' stand for?", "Uniform Resource Locator", "Universal Radio Link", "Unified Router Line", "User Reference Label"),
        ("In which year was the first iPhone released?", "2007", "2004", "2010", "2012"),
        ("In which year was Kenya's Data Protection Act passed?", "2019", "2010", "2015", "2022"),
        ("Which of these is a free, open-source operating system?", "Linux", "Windows", "macOS", "iOS"),
        ("Who founded Facebook?", "Mark Zuckerberg", "Jack Dorsey", "Larry Page", "Elon Musk"),
        ("A 'bit' is short for what?", "Binary digit", "Basic item", "Big tag", "Byte unit"),
        ("Which is the world's most used search engine?", "Google", "Bing", "Yahoo", "DuckDuckGo"),
        ("In cloud computing, what is 'the cloud'?", "Remote servers you access over the internet", "A weather-tracking app", "A type of antivirus", "A phone charger"),
        ("What does 'SIM' stand for in a SIM card?", "Subscriber Identity Module", "Secure Internet Mobile", "Signal Input Memory", "System Integrated Modem"),
    ],

    "History": [
        ("The Mau Mau uprising against British colonial rule began in which year?", "1952", "1948", "1960", "1963"),
        ("In which year did Kenya become a republic?", "1964", "1963", "1969", "1978"),
        ("Who succeeded Jomo Kenyatta as President of Kenya in 1978?", "Daniel arap Moi", "Mwai Kibaki", "Oginga Odinga", "Tom Mboya"),
        ("Who became Kenya's third President in 2002?", "Mwai Kibaki", "Uhuru Kenyatta", "Raila Odinga", "Daniel arap Moi"),
        ("Who was Kenya's fourth President?", "Uhuru Kenyatta", "Mwai Kibaki", "William Ruto", "Raila Odinga"),
        ("In which city were the Lancaster House independence conferences held?", "London", "Nairobi", "Dar es Salaam", "Cairo"),
        ("Which Nandi leader resisted British colonial rule and was killed in 1905?", "Koitalel Arap Samoei", "Dedan Kimathi", "Waiyaki wa Hinga", "Mekatilili wa Menza"),
        ("Mekatilili wa Menza led resistance against the British among which community?", "The Giriama", "The Kikuyu", "The Maasai", "The Luo"),
        ("Dedan Kimathi is remembered as a leader in which movement?", "The Mau Mau", "The Green Belt Movement", "The Harambee movement", "The Pan-African Congress"),
        ("Mashujaa Day, honouring Kenya's heroes, is celebrated on which date?", "20 October", "1 June", "12 December", "27 August"),
        ("What does Madaraka Day, celebrated on 1 June, mark?", "Kenya attaining internal self-rule in 1963", "The end of the Mau Mau war", "The signing of the 2010 Constitution", "Kenya joining the East African Community"),
        ("What was the colonial railway from Mombasa to Lake Victoria nicknamed?", "The Lunatic Express", "The Savannah Flyer", "The Blue Train", "The Iron Camel"),
        ("Which European power built Fort Jesus in Mombasa in the 1590s?", "Portugal", "Britain", "Germany", "The Netherlands"),
        ("In which year was the trade unionist and politician Tom Mboya assassinated in Nairobi?", "1969", "1963", "1975", "1982"),
        ("In which year was Kenya's new Constitution, creating 47 counties, promulgated?", "2010", "2002", "2013", "1992"),
        ("Wangari Maathai founded which environmental movement in 1977?", "The Green Belt Movement", "The Kenya Wildlife Trust", "Greenpeace Kenya", "The Tree Planters Union"),
        ("In which year did Kenya hold its first general election after ending one-party rule?", "1992", "1988", "1997", "2002"),
        ("Which country ruled Kenya as a colony before independence?", "Britain", "Portugal", "Germany", "France"),
        ("Jomo Kenyatta wrote which famous 1938 book about Kikuyu life and culture?", "Facing Mount Kenya", "Weep Not, Child", "Petals of Blood", "The River Between"),
        ("Who was Kenya's first Vice President?", "Jaramogi Oginga Odinga", "Daniel arap Moi", "Joseph Murumbi", "Tom Mboya"),
    ],

    "World Geography": [
        ("What is the longest river in Africa?", "The Nile", "The Congo", "The Niger", "The Zambezi"),
        ("What is Africa's largest lake?", "Lake Victoria", "Lake Tanganyika", "Lake Malawi", "Lake Turkana"),
        ("Which desert covers much of northern Africa?", "The Sahara", "The Kalahari", "The Gobi", "The Namib"),
        ("What is the highest mountain in Africa?", "Mount Kilimanjaro", "Mount Kenya", "Mount Stanley", "Mount Meru"),
        ("Mount Kilimanjaro is found in which country?", "Tanzania", "Kenya", "Uganda", "Ethiopia"),
        ("Which of these countries does NOT share a border with Kenya?", "Rwanda", "Ethiopia", "Somalia", "Uganda"),
        ("What is the capital city of Uganda?", "Kampala", "Kigali", "Dodoma", "Addis Ababa"),
        ("What is the capital city of Ethiopia?", "Addis Ababa", "Asmara", "Khartoum", "Mogadishu"),
        ("Which is the largest country in Africa by area?", "Algeria", "Nigeria", "South Africa", "Ethiopia"),
        ("Which is the world's largest continent?", "Asia", "Africa", "North America", "Europe"),
        ("Which is the world's largest ocean?", "Pacific Ocean", "Atlantic Ocean", "Indian Ocean", "Arctic Ocean"),
        ("Which African country has the largest population?", "Nigeria", "Ethiopia", "Egypt", "South Africa"),
        ("Lake Turkana in northern Kenya is nicknamed what?", "The Jade Sea", "The Silver Lake", "The Blue Eye", "The Red Sea"),
        ("Lamu Old Town, a UNESCO World Heritage Site, is a well-preserved settlement of which culture?", "Swahili", "Maasai", "Turkana", "Kikuyu"),
        ("Which country is known as the 'Land of a Thousand Hills'?", "Rwanda", "Malawi", "Zambia", "Botswana"),
        ("Which country is known as the 'Rainbow Nation'?", "South Africa", "Brazil", "Namibia", "Ghana"),
        ("Where does Mount Kenya rank among Africa's highest mountains?", "Second highest", "Highest", "Third highest", "Fifth highest"),
        ("Which is Kenya's longest river?", "The Tana", "The Athi", "The Nzoia", "The Mara"),
        ("Which is the smallest continent by land area?", "Australia (Oceania)", "Europe", "Antarctica", "South America"),
        ("The Prime Meridian, which divides the Eastern and Western hemispheres, passes through which place?", "Greenwich, London", "Paris", "Nairobi", "New York"),
    ],

    "Football": [
        ("What is the nickname of Kenya's national football team?", "Harambee Stars", "Super Eagles", "Indomitable Lions", "Black Stars"),
        ("Which Kenyan club, nicknamed 'K'Ogalo', has won the most league titles?", "Gor Mahia", "AFC Leopards", "Tusker FC", "Bandari FC"),
        ("Which Kenyan club is nicknamed 'Ingwe'?", "AFC Leopards", "Gor Mahia", "Kakamega Homeboyz", "Sofapaka"),
        ("The match between Gor Mahia and AFC Leopards is known as what?", "Mashemeji Derby", "Nairobi Derby", "Lake Derby", "Coast Derby"),
        ("Victor Wanyama played for Southampton and which London club?", "Tottenham Hotspur", "Arsenal", "Chelsea", "West Ham United"),
        ("Which Kenyan footballer won the UEFA Champions League with Inter Milan in 2010?", "McDonald Mariga", "Dennis Oliech", "Victor Wanyama", "Michael Olunga"),
        ("In which Nairobi area is the Moi International Sports Centre?", "Kasarani", "Westlands", "Karen", "Embakasi"),
        ("Which country won the 2023 Africa Cup of Nations, played in early 2024?", "Ivory Coast", "Nigeria", "Egypt", "Senegal"),
        ("Kenya will co-host the 2027 Africa Cup of Nations with which two countries?", "Uganda and Tanzania", "Ethiopia and Somalia", "Rwanda and Burundi", "Uganda and South Sudan"),
        ("How many players from each team are on the pitch at once in football?", "11", "9", "10", "12"),
        ("Which country won the 2022 FIFA World Cup?", "Argentina", "France", "Brazil", "Croatia"),
        ("Which country has won the most men's FIFA World Cups?", "Brazil", "Germany", "Italy", "Argentina"),
        ("Which English club is nicknamed 'The Gunners'?", "Arsenal", "Manchester United", "Everton", "Tottenham Hotspur"),
        ("In 2020, Michael Olunga won the top-scorer award in the top league of which country?", "Japan", "Qatar", "Spain", "Sweden"),
        ("Which CAF trophy did Gor Mahia win in 1987?", "African Cup Winners' Cup", "CAF Champions League", "CAF Super Cup", "CECAFA Nile Basin Cup"),
        ("Which footballer is known as 'CR7'?", "Cristiano Ronaldo", "Kylian Mbappé", "Luka Modrić", "Karim Benzema"),
        ("Lionel Messi captained which national team to the 2022 World Cup title?", "Argentina", "Spain", "Portugal", "Uruguay"),
        ("How long is a standard football match, not counting added time?", "90 minutes", "80 minutes", "100 minutes", "120 minutes"),
        ("Which three countries co-hosted the 2026 FIFA World Cup?", "USA, Canada and Mexico", "USA, Brazil and Canada", "Mexico, Argentina and USA", "Canada, Mexico and Colombia"),
        ("In football, which colour of card sends a player off the pitch?", "Red", "Yellow", "Green", "Blue"),
    ],

    "Basketball": [
        ("How many players from each team are on the court at once?", "5", "6", "7", "4"),
        ("How high is a standard basketball hoop?", "10 feet (3.05 m)", "8 feet (2.4 m)", "12 feet (3.7 m)", "9 feet (2.7 m)"),
        ("Michael Jordan won six NBA titles with which team?", "Chicago Bulls", "Los Angeles Lakers", "Boston Celtics", "Detroit Pistons"),
        ("How many points is a shot from behind the three-point line worth?", "3", "2", "4", "1"),
        ("How many points is a free throw worth?", "1", "2", "3", "5"),
        ("Who invented basketball in 1891?", "James Naismith", "Michael Jordan", "Phil Jackson", "Magic Johnson"),
        ("The NBA's Lakers play in which city?", "Los Angeles", "Chicago", "Houston", "Miami"),
        ("Kobe Bryant spent his entire NBA career with which team?", "Los Angeles Lakers", "Chicago Bulls", "Miami Heat", "Boston Celtics"),
        ("The Basketball Africa League (BAL) is run in partnership with which league?", "The NBA", "The NFL", "The Premier League", "FIBA Asia"),
        ("How long is each quarter in an NBA game?", "12 minutes", "10 minutes", "15 minutes", "20 minutes"),
        ("Which NBA legend is nicknamed 'Shaq'?", "Shaquille O'Neal", "Charles Barkley", "Tim Duncan", "Dennis Rodman"),
        ("Stephen Curry and Klay Thompson, the 'Splash Brothers', won NBA titles with which team?", "Golden State Warriors", "Brooklyn Nets", "Dallas Mavericks", "Phoenix Suns"),
        ("Which country won the men's Olympic basketball gold medal at Paris 2024?", "United States", "France", "Serbia", "Spain"),
        ("What is it called when a player takes too many steps without dribbling?", "Travelling", "Fouling", "Blocking", "Charging"),
        ("What is a 'triple-double'?", "Reaching double figures in three stat categories", "Scoring three three-pointers in a row", "Winning three games in a day", "Three players scoring 10 points each"),
        ("Which jersey number is Michael Jordan best known for wearing with the Bulls?", "23", "6", "33", "45"),
        ("How many teams play in the NBA?", "30", "24", "32", "28"),
        ("How many points is a basket from inside the three-point line worth?", "2", "1", "3", "4"),
        ("What is the nickname of Kenya's national men's basketball team?", "The Morans", "The Lions", "The Cheetahs", "The Giants"),
        ("Which country hosted the first Basketball Africa League season in 2021?", "Rwanda", "Kenya", "Nigeria", "Senegal"),
    ],

    "Music": [
        ("Which Kenyan group sang 'Suzanna' and 'Sura Yako'?", "Sauti Sol", "Elani", "Just a Band", "Kleptomaniax"),
        ("Which Kenyan singer is known for the songs 'Daima' and 'Nchi ya Kitu Kidogo'?", "Eric Wainaina", "Ben Githae", "Jaguar", "Khaligraph Jones"),
        ("Which duo sang the 2002 hit 'Unbwogable'?", "Gidi Gidi Maji Maji", "Necessary Noize", "Kleptomaniax", "Wakadinali"),
        ("Ayub Ogada's song 'Kothbiro' was famously featured in which 2005 film?", "The Constant Gardener", "Out of Africa", "Black Hawk Down", "Hotel Rwanda"),
        ("Which Kenyan band is famous for the hit 'Jambo Bwana'?", "Them Mushrooms", "Sauti Sol", "Elani", "Safari Sound"),
        ("Gengetone is a music genre that emerged in which Kenyan city?", "Nairobi", "Mombasa", "Kisumu", "Eldoret"),
        ("Which artist sang the 2016 Kenyan hit 'Mungu Pekee'?", "Nyashinski", "Bahati", "Otile Brown", "Willy Paul"),
        ("The nyatiti is a traditional lyre from which Kenyan community?", "The Luo", "The Kamba", "The Kalenjin", "The Mijikenda"),
        ("Taarab music is especially popular along which part of Kenya?", "The coast", "The northern desert", "The Rift Valley highlands", "The Lake Victoria shore"),
        ("Who is known as the 'King of Pop'?", "Michael Jackson", "Elvis Presley", "Prince", "Usher"),
        ("How many keys does a standard piano have?", "88", "76", "100", "64"),
        ("Which band sang 'Bohemian Rhapsody'?", "Queen", "The Beatles", "Led Zeppelin", "Pink Floyd"),
        ("Which Nigerian star is nicknamed 'African Giant'?", "Burna Boy", "Davido", "Wizkid", "Rema"),
        ("Which Tanzanian star is known for the hit 'Jeje'?", "Diamond Platnumz", "Harmonize", "Ali Kiba", "Rayvanny"),
        ("Which South African singer won the first Grammy for Best African Music Performance with 'Water'?", "Tyla", "Tems", "Ayra Starr", "Nasty C"),
        ("Which telecom company sponsors the International Jazz Festival held in Nairobi?", "Safaricom", "Airtel", "Telkom", "Faiba"),
        ("Which Nigerian artist sang 'Essence' with Tems?", "Wizkid", "Burna Boy", "Davido", "Fireboy DML"),
        ("Bongo Flava is a popular music style from which country?", "Tanzania", "Kenya", "Uganda", "Zambia"),
        ("Which instrument has six strings and is usually played with a pick or the fingers?", "Guitar", "Drum", "Flute", "Violin"),
        ("Which of these is a member of Sauti Sol?", "Chimano", "Nameless", "Nyashinski", "Khaligraph Jones"),
    ],

    "Movies": [
        ("Which Kenyan actress won an Academy Award for '12 Years a Slave'?", "Lupita Nyong'o", "Danai Gurira", "Viola Davis", "Zoe Saldaña"),
        ("In which country was Lupita Nyong'o born?", "Mexico", "Kenya", "Uganda", "United States"),
        ("Which 2018 Kenyan film is about a young girl who dreams of being a superhero?", "Supa Modo", "Rafiki", "Nairobi Half Life", "Kati Kati"),
        ("Rafiki (2018) was the first Kenyan film selected for which international festival?", "Cannes", "Venice", "Sundance", "Berlin"),
        ("Which Kenyan film follows a young actor trying to make it in Nairobi?", "Nairobi Half Life", "Supa Modo", "Kati Kati", "Rafiki"),
        ("Which 2005 film starring Ralph Fiennes and Rachel Weisz was partly shot in Kenya?", "The Constant Gardener", "Hotel Rwanda", "Blood Diamond", "The Last King of Scotland"),
        ("Which Best Picture winner starring Meryl Streep and Robert Redford was set in colonial Kenya?", "Out of Africa", "The English Patient", "Gandhi", "Titanic"),
        ("In Swahili, what does 'simba' mean?", "Lion", "Elephant", "King", "Brave"),
        ("Which fictional African nation is home to Black Panther?", "Wakanda", "Zamunda", "Genovia", "Narnia"),
        ("The Churchill Show is a popular Kenyan what?", "Stand-up comedy show", "Cooking show", "Music competition", "News programme"),
        ("Which film features the song 'My Heart Will Go On'?", "Titanic", "Avatar", "The Bodyguard", "Ghost"),
        ("Who directed 'Jurassic Park' and 'E.T.'?", "Steven Spielberg", "James Cameron", "George Lucas", "Christopher Nolan"),
        ("Which South Korean film won Best Picture at the 2020 Oscars?", "Parasite", "Minari", "Train to Busan", "Oldboy"),
        ("Leonardo DiCaprio finally won his first Best Actor Oscar for which film?", "The Revenant", "Titanic", "Inception", "The Wolf of Wall Street"),
        ("Who directed 'Avatar' (2009)?", "James Cameron", "Ridley Scott", "Peter Jackson", "Michael Bay"),
        ("Which school of magic does Harry Potter attend?", "Hogwarts", "Beauxbatons", "Durmstrang", "Ilvermorny"),
        ("Which actor played Captain Jack Sparrow?", "Johnny Depp", "Orlando Bloom", "Brad Pitt", "Tom Cruise"),
        ("Nollywood is the film industry of which country?", "Nigeria", "Ghana", "Kenya", "South Africa"),
        ("Kenya's local film industry, centred on River Road in Nairobi, is nicknamed what?", "Riverwood", "Kenyawood", "Nairobiwood", "Savannahwood"),
        ("Which film won Best Picture at the 2024 Oscars?", "Oppenheimer", "Barbie", "Poor Things", "Killers of the Flower Moon"),
    ],

    "Business": [
        ("What is Nairobi's stock exchange called?", "Nairobi Securities Exchange", "Nairobi Stock Market Board", "East African Exchange", "Kenya Trading Floor"),
        ("KCB stands for what?", "Kenya Commercial Bank", "Kenya Central Bank", "Kenya Credit Board", "Kenya Cooperative Bank"),
        ("Kenya is among the world's largest exporters of which drink?", "Tea", "Wine", "Cocoa", "Orange juice"),
        ("Which flowers are among Kenya's biggest horticultural exports?", "Roses", "Tulips", "Daffodils", "Lilacs"),
        ("Naivasha is famous for flower farming around which lake?", "Lake Naivasha", "Lake Baringo", "Lake Bogoria", "Lake Victoria"),
        ("What does KRA stand for?", "Kenya Revenue Authority", "Kenya Roads Agency", "Kenya Retail Association", "Kenya Rates Authority"),
        ("What does 'SME' stand for?", "Small and Medium Enterprises", "Simple Money Exchange", "Smart Market Economy", "Standard Monthly Earnings"),
        ("What does 'jua kali' refer to in Kenya's economy?", "The informal sector of artisans and small traders", "Large banks", "Government ministries", "Foreign investors"),
        ("Which airline is Kenya's national carrier?", "Kenya Airways", "Jambojet", "Safarilink", "Fly540"),
        ("What is the name of Nairobi's main international airport?", "Jomo Kenyatta International Airport", "Wilson Airport", "Moi International Airport", "Eldoret International Airport"),
        ("Kenya Vision 2030 is a long-term plan for what?", "National development", "A new capital city", "Space exploration", "School uniforms"),
        ("What is profit?", "Revenue minus costs", "Revenue plus costs", "Total debts", "Money borrowed"),
        ("What is inflation?", "A general rise in prices over time", "A fall in unemployment", "A rise in interest rates only", "A type of tax"),
        ("What does 'CEO' stand for?", "Chief Executive Officer", "Central Economic Order", "Company Equity Owner", "Chief Estate Operator"),
        ("What does SACCO stand for?", "Savings and Credit Co-operative", "Small And Commercial Company", "Society of Accountants and Commerce Officers", "Savings Account Card Organisation"),
        ("In Kenya, what are 'mitumba'?", "Second-hand clothes", "Wooden carvings", "Roasted maize", "Taxi stands"),
        ("What does 'ROI' stand for?", "Return on Investment", "Rate of Income", "Revenue of Industry", "Record of Interest"),
        ("What does 'GDP' stand for?", "Gross Domestic Product", "General Domestic Price", "Gross Daily Profit", "Global Development Plan"),
        ("Kenya is a member of which regional bloc headquartered in Arusha?", "East African Community", "African Union", "ECOWAS", "SADC"),
        ("Which Kenyan mobile money service, launched in 2007, lets people send money by phone?", "M-Pesa", "Airtel Money", "T-Kash", "PesaPal"),
    ],

    "Finance": [
        ("What is the name of Kenya's central bank?", "Central Bank of Kenya", "Bank of Africa Kenya", "Treasury Bank of Kenya", "National Reserve Bank"),
        ("Short-term government debt that matures in under a year is called what?", "Treasury bills", "Corporate bonds", "Mortgages", "Shares"),
        ("What is a dividend?", "A share of company profits paid to shareholders", "A bank fee", "A type of tax", "A loan repayment"),
        ("What does owning a 'share' in a company mean?", "You own a small part of the company", "You are the company's boss", "You lent the company money", "You work for the company"),
        ("What is the ISO currency code for the Kenyan shilling?", "KES", "KEN", "KSD", "KNS"),
        ("What is compound interest?", "Interest earned on both the original amount and past interest", "Interest charged only once", "A fixed bank fee", "Interest paid only by banks"),
        ("M-Shwari offers savings and loans through which mobile money service?", "M-Pesa", "Airtel Money", "PayPal", "Western Union"),
        ("What is a mortgage?", "A loan used to buy property", "A type of insurance", "A savings account", "A tax on land"),
        ("What does 'diversification' mean in investing?", "Spreading money across different investments", "Putting all money in one stock", "Selling everything at once", "Borrowing to invest"),
        ("What is a 'bull market'?", "A market where prices are rising", "A market where prices are falling", "A market for livestock", "A market that is closed"),
        ("What does 'liquidity' mean?", "How quickly an asset can be turned into cash", "How much debt you have", "How old a company is", "How big a bank is"),
        ("Which Kenyan body regulates the capital markets?", "Capital Markets Authority", "Kenya Bureau of Standards", "Kenya Revenue Authority", "Communications Authority"),
        ("What does 'IPO' stand for?", "Initial Public Offering", "International Payment Order", "Internal Profit Option", "Investment Policy Outline"),
        ("In Kenya, what does CRB stand for in lending?", "Credit Reference Bureau", "Central Reserve Board", "Customer Rating Branch", "Cash Registry Bank"),
        ("What is a budget deficit?", "When spending is more than income", "When income is more than spending", "When taxes are zero", "When a budget is balanced"),
        ("What is 'collateral'?", "An asset pledged to secure a loan", "Interest on a loan", "A bank statement", "A tax refund"),
        ("What does 'APR' stand for?", "Annual Percentage Rate", "Average Payment Record", "Applied Profit Ratio", "Approved Purchase Receipt"),
        ("What does NSSF stand for in Kenya?", "National Social Security Fund", "National Savings and Stocks Foundation", "Nairobi Shares and Securities Fund", "National Salary Support Facility"),
        ("How is 'net worth' calculated?", "Assets minus liabilities", "Income plus expenses", "Savings plus loans", "Assets plus liabilities"),
        ("What does a 'bear market' mean?", "Prices are falling", "Prices are rising", "Trading has stopped", "Interest rates are zero"),
    ],

    "Space and Astronomy": [
        ("Which planet is known as the Red Planet?", "Mars", "Venus", "Jupiter", "Mercury"),
        ("What is the largest planet in our solar system?", "Jupiter", "Saturn", "Neptune", "Earth"),
        ("What is the closest star to Earth?", "The Sun", "Proxima Centauri", "Sirius", "Polaris"),
        ("Which galaxy is Earth in?", "The Milky Way", "Andromeda", "Triangulum", "Whirlpool"),
        ("Who was the first person to walk on the Moon?", "Neil Armstrong", "Buzz Aldrin", "Yuri Gagarin", "Michael Collins"),
        ("What is Kenya's national space agency called?", "Kenya Space Agency", "Kenya Aerospace Authority", "Nairobi Orbital Board", "East Africa Space Council"),
        ("Which Italian-run space centre is located near Malindi on Kenya's coast?", "Broglio Space Centre", "Kennedy Space Center", "Baikonur Cosmodrome", "Kourou Space Centre"),
        ("What is the name of Kenya's first operational Earth-observation satellite, launched in 2023?", "Taifa-1", "Harambee-1", "Simba-1", "Mara-1"),
        ("Which planet is famous for its prominent rings?", "Saturn", "Mars", "Mercury", "Venus"),
        ("How many planets are in our solar system?", "8", "9", "7", "10"),
        ("What mainly causes ocean tides on Earth?", "The Moon's gravity", "Wind", "Earth's rotation only", "Ocean temperature"),
        ("Which planet is the hottest in our solar system?", "Venus", "Mercury", "Mars", "Jupiter"),
        ("About how long does sunlight take to reach Earth?", "About 8 minutes", "About 8 seconds", "About 8 hours", "About 8 days"),
        ("What was the name of the first artificial satellite, launched in 1957?", "Sputnik 1", "Explorer 1", "Apollo 1", "Vostok 1"),
        ("Who was the first human in space, in 1961?", "Yuri Gagarin", "Neil Armstrong", "Alan Shepard", "Valentina Tereshkova"),
        ("Which space telescope was launched in 1990?", "Hubble Space Telescope", "James Webb Space Telescope", "Kepler", "Spitzer"),
        ("Which space telescope launched in December 2021?", "James Webb Space Telescope", "Hubble Space Telescope", "Chandra", "Gaia"),
        ("About how long does the Moon take to cycle through all its phases?", "About a month", "About a week", "About a year", "About a day"),
        ("What is the largest moon of Saturn?", "Titan", "Europa", "Ganymede", "Io"),
        ("Which world, once counted as the ninth planet, was reclassified as a dwarf planet in 2006?", "Pluto", "Neptune", "Mercury", "Titan"),
    ],

    "Mathematics": [
        ("What is 12 × 12?", "144", "124", "132", "156"),
        ("What is the square root of 81?", "9", "8", "7", "11"),
        ("Pi is approximately equal to what?", "3.14", "2.71", "1.62", "4.13"),
        ("What do the angles of a triangle add up to?", "180°", "90°", "270°", "360°"),
        ("What is 15% of 200?", "30", "15", "25", "35"),
        ("Which of these numbers is prime?", "17", "15", "21", "27"),
        ("A matatu charges KSh 50 per passenger. How much does it collect from 14 passengers?", "KSh 700", "KSh 640", "KSh 560", "KSh 750"),
        ("If 1 kg of sukuma wiki costs KSh 40, how much do 2.5 kg cost?", "KSh 100", "KSh 80", "KSh 120", "KSh 90"),
        ("A square has sides of 6 cm. What is its perimeter?", "24 cm", "12 cm", "36 cm", "30 cm"),
        ("A rectangle is 8 m long and 5 m wide. What is its area?", "40 m²", "26 m²", "13 m²", "45 m²"),
        ("What comes next in the sequence 2, 4, 8, 16, ...?", "32", "24", "30", "20"),
        ("What is 7 × 8?", "56", "54", "63", "48"),
        ("What is 1,000 ÷ 8?", "125", "120", "150", "112"),
        ("Solve for x: x + 9 = 20", "11", "29", "9", "12"),
        ("What is 0.5 as a fraction?", "1/2", "1/5", "1/4", "2/3"),
        ("Which Roman numeral represents 50?", "L", "C", "D", "X"),
        ("How many degrees are in a right angle?", "90°", "45°", "180°", "60°"),
        ("What is 25 squared (25²)?", "625", "525", "250", "725"),
        ("What is the median of 3, 7 and 9?", "7", "3", "9", "6"),
        ("What is the mean (average) of 4, 6 and 8?", "6", "4", "8", "18"),
    ],
}


# Extra words that should lead to a topic, because hosts type things like
# "soccer", "maths" or "Kenyan history" rather than the exact dropdown names.
# Matching prefers the longest phrase found, so "Kenyan football" goes to
# Football (the longer, more specific word) instead of General Knowledge
# (which only matched on "kenyan").
TOPIC_ALIASES = {
    "General Knowledge": ["general knowledge", "general", "gk", "kenya", "kenyan", "trivia", "random"],
    "Science": ["science", "biology", "chemistry", "physics", "nature"],
    "Artificial Intelligence": ["artificial intelligence", "ai", "chatgpt"],
    "Machine Learning": ["machine learning", "ml", "data science", "deep learning"],
    "Technology": ["technology", "tech", "computers", "computer", "internet"],
    "History": ["history", "independence", "mau mau"],
    "World Geography": ["world geography", "geography", "countries", "africa", "maps"],
    "Football": ["football", "soccer", "premier league", "harambee stars", "epl"],
    "Basketball": ["basketball", "nba"],
    "Music": ["music", "songs", "bongo", "gengetone", "artists"],
    "Movies": ["movies", "movie", "films", "film", "cinema", "nollywood"],
    "Business": ["business", "entrepreneurship", "startups", "economy", "trade"],
    "Finance": ["finance", "money", "banking", "investing", "investment", "stocks", "savings"],
    "Space and Astronomy": ["space and astronomy", "space", "astronomy", "planets", "stars", "nasa"],
    "Mathematics": ["mathematics", "math", "maths", "numbers", "arithmetic"],
}


def _normalise(text):
    # Lower-case and strip punctuation so "Kenyan Football!" and "kenyan football"
    # are treated the same.
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", text.lower()).split())


def resolve_topic(topic):
    """Return the bank topic that best matches what the host typed, or None."""

    text = _normalise(topic)

    if not text:
        return None

    # Every canonical name is also an alias of itself.
    candidates = []
    for name, aliases in TOPIC_ALIASES.items():
        for alias in set(aliases + [_normalise(name)]):
            candidates.append((alias, name))

    # Longest alias first, so the most specific phrase wins.
    candidates.sort(key=lambda pair: len(pair[0]), reverse=True)

    # The padding spaces make this a whole-word match. Without them, "ai" would
    # match inside "maintenance" and "ml" inside "html".
    padded = f" {text} "
    for alias, name in candidates:
        if f" {alias} " in padded:
            return name

    return None


def _to_game_question(entry):
    question, correct, *wrong = entry

    options = [correct, *wrong]

    # Shuffle every time a game is built so the right answer is not always in
    # the slot the question was typed with. Players notice patterns fast.
    random.shuffle(options)

    return {
        "question": question,
        "options": options,
        "correct_answer": options.index(correct),
    }


def pick_questions(topic, count):
    """Pick up to `count` questions for a topic, in random order.

    Returns (matched_topic_or_None, list_of_question_dicts) where each dict
    has the same shape main.py already uses: question, options, correct_answer.
    """

    matched = resolve_topic(topic)

    if matched is not None:
        pool = list(KENYAN_QUESTION_BANK[matched])
    else:
        # A topic we have no bank for (say, "Cooking") gets a mix from every
        # topic rather than an error, so the game can always start.
        pool = [q for qs in KENYAN_QUESTION_BANK.values() for q in qs]

    # Never ask for more than exist. The caller reports the real total back to
    # the browser, so the "Question 3 / 12" counter stays honest.
    chosen = random.sample(pool, min(count, len(pool)))

    return matched, [_to_game_question(entry) for entry in chosen]
