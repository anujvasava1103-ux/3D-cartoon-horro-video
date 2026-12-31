"""Episode 3 dialogue: text, longest allowed seconds, pitch, direction (see voices_ep1.py). Dadi's lines are in voices_dadi.py."""
def lines(TARA, TELL, SIR):
    GOLU = "Divya speaks with a very high pitch in a {} tone at a slow pace. Her voice is clear, tiny and young."
    return {
     "narr1":   ("मेरी दादी, मुझे भूल गई।",2.6,1,TELL),
     "me":      ("दादी, मैं तारा हूँ!",2.0,1,TARA("scared, expressive")),
     "narr2":   ("अब मुझे कोई देख नहीं सकता।",2.6,1,TELL),
     "coming":  ("गोलू, मैं आ रही हूँ।",2.2,1,TARA("fearful, expressive")),
     "erase":   ("गोलू का नाम, मिटाना होगा!",2.6,1,TARA("frightened, urgent")),
     "g_came":  ("दीदी, मुझे पता था तुम आओगी।",2.3,1.1,GOLU.format("sad, childlike")),
     "run":     ("गोलू, जल्दी भागो!",2.0,1,TARA("frightened, urgent")),
     "sit":     ("तारा, अपनी जगह पर बैठो।",3.2,.92,SIR),
     "present": ("हाज़िर हूँ!",1.2,1,TARA("sad, fearful")),
     "g_where": ("दादी, तारा दीदी कहाँ है?",2.5,1.1,GOLU.format("worried, childlike, questioning")),
    }
