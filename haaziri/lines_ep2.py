"""Episode 2 dialogue: text, longest allowed seconds, pitch, direction (see voices_ep1.py). Dadi's lines are in voices_dadi.py."""
def lines(TARA, TELL, SIR):
    GOLU = "Divya speaks with a very high pitch in a {} tone at a slow pace. Her voice is clear, tiny and young."
    return {
     "narr1":    ("कल रात तक, मेरा एक भाई था।",3.0,1,TELL),
     "narr2":    ("आज वो किसी को याद नहीं।",2.4,1,TELL),
     "plate":    ("दादी, गोलू की थाली कहाँ है?",2.1,1,TARA("scared, expressive")),
     "remember": ("पर मुझे सब याद है।",2.0,1,TARA("sad, determined")),
     "inside":   ("ये निशान, अंदर से है!",2.4,1,TARA("shocked, frightened")),
     "promise":  ("मैं तुम्हें वापस लाऊँगी।",2.2,1,TARA("crying, determined")),
     "g_didi":   ("दीदी!",1.2,1.1,GOLU.format("sad, childlike")),
     "g_cold":   ("मुझे ठंड लग रही है।",2.2,1.1,GOLU.format("sad, childlike, shivering")),
     "g_wrote":  ("उसने मेरा नाम लिख लिया।",2.4,1.1,GOLU.format("frightened, childlike")),
     "g_look":   ("दीदी, पीछे मत देखना।",2.3,1.1,GOLU.format("terrified, childlike")),
     "g_turn":   ("दीदी, अब तुम्हारी बारी है।",2.6,1.1,GOLU.format("sad, eerie, childlike")),
     "roll":     ("बत्तीस नंबर, कौन है?",2.6,.92,SIR),
    }
