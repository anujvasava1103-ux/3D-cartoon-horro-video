"""Episode 5 dialogue: text, longest allowed seconds, pitch, direction (see voices_ep1.py). Dadi's line is in voices_dadi.py; "call" is the Episode 4 take."""
def lines(TARA, TELL, SIR):
    GOLU = "Divya speaks with a very high pitch in a {} tone at a slow pace. Her voice is clear, tiny and young."
    return {
     "t_hook":   ("इस दरवाज़े के पीछे, पूरे इकतीस बच्चे बंद थे।",3.6,1,TELL),
     "g_what":   ("दीदी, उस रात क्या हुआ था?",2.5,1.1,GOLU.format("worried, childlike, questioning")),
     "t_daily":  ("मास्टर जी, रोज़ रात को हाज़िरी लेते थे।",3.3,1,TELL),
     "t_play":   ("पर कमला, बाहर खेल रही थी।",2.6,1,TELL),
     "k_lock":   ("अब कोई बाहर नहीं आएगा!",2.4,1.05,TARA("playful, happy, teasing")),
     "t_dam":    ("तभी, नदी का बाँध टूट गया।",2.6,1,TELL),
     "s_rule":   ("हाज़िरी पूरी होने तक, कोई बाहर नहीं जाएगा।",4.2,.92,SIR),
     "s_open":   ("कमला, दरवाज़ा खोलो!",2.6,.92,"Rohit speaks in a loud, deep, desperate and fearful voice."),
     "k_fail":   ("मुझसे ताला नहीं खुल रहा है!",2.6,1.05,TARA("terrified, crying")),
     "t_quiet":  ("और फिर, सब चुप हो गए।",2.7,1,TARA("sad, slow")),
     "g_alive":  ("दीदी, फिर कमला का क्या हुआ?",2.4,1.1,GOLU.format("worried, childlike, questioning")),
     "t_behind": ("हाँ गोलू, वो तुम्हारे पीछे खड़ी है।",3.0,1,TARA("fearful, expressive")),
     "g_key":    ("दादी के गले में, वही चाबी थी।",2.9,1.1,GOLU.format("frightened, childlike")),
    }
