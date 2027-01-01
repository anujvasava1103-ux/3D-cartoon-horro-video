"""Episode 4 dialogue: text, longest allowed seconds, pitch, direction (see voices_ep1.py). Dadi's lines are in voices_dadi.py."""
def lines(TARA, TELL, SIR):
    GOLU = "Divya speaks with a very high pitch in a {} tone at a slow pace. Her voice is clear, tiny and young."
    return {
     "g_sleep": ("दादी, नींद में बातें करती हैं।",2.5,1.1,GOLU.format("fearful, childlike")),
     "g_find":  ("तारा दीदी, मैं तुम्हें वापस लाऊँगा।",2.9,1.1,GOLU.format("sad, childlike")),
     "g_box":   ("इस संदूक के अंदर, कोई है!",2.5,1.1,GOLU.format("frightened, childlike")),
     "g_see":   ("दीदी, तुम इस फ़ोटो में हो?",2.6,1.1,GOLU.format("surprised, childlike")),
     "t_alive": ("गोलू, बत्तीस नंबर ज़िंदा है!",2.7,1,TARA("frightened, urgent")),
     "t_home":  ("वो, हमारे ही घर में है।",2.3,1,TARA("fearful, expressive")),
     "t_hide":  ("गोलू, वो बाहर आ गया है!",2.3,1,TARA("frightened, urgent")),
     "call":    ("बत्तीस नंबर, कमला।",3.2,.92,SIR),
     "lie":     ("तुम झूठ बोल रही हो।",2.6,.92,SIR),
     "g_ask":   ("दादी, ये कमला कौन है?",2.4,1.1,GOLU.format("worried, childlike, questioning")),
    }
