"""Episode 6 dialogue: text, longest allowed seconds, pitch, direction (see voices_ep1.py). Dadi's lines are in voices_dadi.py."""
def lines(TARA, TELL, SIR):
    GOLU = "Divya speaks with a very high pitch in a {} tone at a slow pace. Her voice is clear, tiny and young."
    return {
     "s_last":   ("आज, आख़िरी हाज़िरी है।",2.8,.92,SIR),
     "g_you":    ("दादी, क्या आप ही कमला हो?",2.5,1.1,GOLU.format("worried, childlike, questioning")),
     "s_call":   ("बत्तीस नंबर, कमला।",2.6,.92,SIR),
     "s_done":   ("हाज़िरी पूरी हुई, अब सबकी छुट्टी।",3.6,.92,"Rohit speaks in a deep, warm, gentle and relieved voice at a slow pace."),
     "g_didi":   ("तारा दीदी, आप सच में आ गईं!",2.6,1.1,GOLU.format("very happy, excited, childlike")),
     "t_home":   ("हाँ गोलू, अब मैं घर आ गई हूँ।",2.9,1,TARA("happy, warm, loving")),
     "g_who":    ("दीदी, ये नया नंबर किसका है?",2.7,1.1,GOLU.format("worried, childlike, questioning")),
     "s_new":    ("तैंतीस नंबर, गोलू।",2.6,.92,SIR),
    }
