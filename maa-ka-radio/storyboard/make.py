"""Lays the rendered stills out as phone-sized pages. make.py PANELS_DIR LOOK_DIR OUT_DIR (3D cartoon look, set K)"""
import sys, base64; P, L, O = sys.argv[1:4]
im = lambda f: "data:image/jpeg;base64," + base64.b64encode(open(f, "rb").read()).decode()
C = dict(m="#7fe6ee", a="#ffc94d", p="#ffffff", r="#ff9a5a")
# time, caption on the picture (colour, words), what happens, why people stay
A = [("0–4 s","m","आरव... बेटा, सुन रहा है?","Band radio apne aap jal uthta hai. Sunehri awaaz ki lehrein nikalti hain.","Pehle 2 second mein sawaal: kaun bol raha hai?"),
("4–8 s","a","ये तो माँ की आवाज़ है!","Aarav ka chehra, badi dari hui aankhein.","Seedhi nazar, dar mehsoos hota hai"),
("8–12 s","a","पर माँ को गए तो एक साल हो गया।","Haar wali photo mein doosra chehra: safed aankhein.","Pehla jhatka"),
("12–18 s","r","रात के नौ बजे हैं। बैटरी, छह रातें बाकी।","Sui 9 par. Chhah battiyan, chhah raatein.","Ginti shuru: 6 episodes ka wajah"),
("18–24 s","m","बेटा, खाना ठंडा हो रहा है। जल्दी घर आ जा।","Maa radio ke peeche. Paani ki boondein upar tair rahi hain.","Is series ka khaas nishaan"),
("24–28 s","a","माँ, मैं तो घर पर ही हूँ!","Ab Maa uske peeche hai. Use pata nahi.","Dekhne wala jaanta hai, Aarav nahi"),
("28–33 s","m","बाहर बारिश है। स्वेटर पहन लेना।","Maa uske kaan ke paas jhukti hai. Pyaar bhi, dar bhi.","Sabse bada scene, thumbnail yahi"),
("33–36 s","a","नहीं माँ, मत जाओ!","Ek minute khatam. Dial bujhta hai, Maa doobne lagti hai.","Emotional jhatka"),
("36–42 s","p","आरव, इतनी रात को किससे बात कर रहे हो?","Darwaze par kaali parchhai.","Kaun hai?"),
("42–45 s","a","पापा, रेडियो में माँ थीं।","Parchhai Papa ki thi. Aarav ki aankhein upar.","Saans lene ka pal"),
("45–51 s","p","बेटा, ये रेडियो तो एक साल से बंद पड़ा है।","Radio ke peeche jaale aur kata hua taar.","Twist"),
("51–56 s","","","Radio phir jalta hai. Maa ab Papa ke peeche hai.","Aakhri jhatka, agla episode dekhna padega")]
B = "../node_modules/@fontsource/baloo-2/files/baloo-2-"
font = "".join(f"@font-face{{font-family:Baloo;font-weight:{w};src:url({B}devanagari-{w}-normal.woff2);unicode-range:U+0900-097F,U+200C-200D}}@font-face{{font-family:Baloo;font-weight:{w};src:url({B}latin-{w}-normal.woff2);unicode-range:U+0000-00FF,U+2013}}" for w in (400, 700, 800))
css = """*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;overflow:hidden;background:#0a0c10;color:#f2e9da;font-family:Baloo,sans-serif}
.pg{padding:26px 34px 0;display:grid;grid-template-columns:1fr 1fr;gap:20px 30px}.pg h1{grid-column:1/3;font-size:38px;line-height:1.1;color:#ffb648;font-weight:700}
.f{position:relative;height:752px;border-radius:14px;overflow:hidden}.f img{width:100%;height:100%;object-fit:cover;object-position:50% 40%}.f b{position:absolute;left:0;top:0;background:#ffb648;color:#14100a;font-size:30px;line-height:1;padding:12px 16px 8px;border-radius:0 0 14px 0;font-weight:800}
.c{position:absolute;left:16px;right:16px;bottom:18px;text-align:center;font-weight:800;font-size:40px;line-height:1.22;text-wrap:balance;-webkit-text-stroke:9px #0a0c10;paint-order:stroke fill}
.t{margin-top:10px;font-size:28px;line-height:1.26}.w{color:#7fe6ee;font-size:25px;line-height:1.25;margin-top:4px}.s{color:#9c927f;font-size:24px}
.cv{position:relative;height:1290px}.cv img{width:1080px;height:1290px;object-fit:cover;object-position:50% 30%}.cv:after{content:'';position:absolute;inset:0;background:linear-gradient(transparent 62%,#0a0c10 97%)}.cv div{position:absolute;z-index:2;left:0;right:0;text-align:center}
.who{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;padding:0 34px}.who img{width:100%;height:400px;object-fit:cover;border-radius:14px;object-position:50% 42%}.who h3{font-size:34px;color:#ffb648;line-height:1.1;margin-top:10px}.who p{font-size:25px;line-height:1.28}"""
who = [("0000.jpg", "Aarav, 10", "Peela kurta, gaal par patti, Maa ka diya taaveez"), ("0002.jpg", "Maa, 32", "Safed aankhein, laal bindi, nath, jhumke, mangalsutra"), ("0001.jpg", "Papa, 38", "Ghani moochh, jeb mein pen. Kuch chhupa rahe hain")]
out = [f"<div class=cv><img src='{im(f'{P}/0006.jpg')}'><div style='bottom:96px;font-size:128px;line-height:1;font-weight:800;color:#ffb648;-webkit-text-stroke:12px #0a0c10;paint-order:stroke fill'>माँ का रेडियो</div><div style='bottom:30px;font-size:42px;font-weight:700'>मरी हुई माँ. रोज़ रात. सिर्फ़ एक मिनट.</div></div><div class=who>".replace('. रोज़', '। रोज़').replace('रात. ', 'रात। ').replace('मिनट.', 'मिनट।') + "".join(f"<div><img src='{im(f'{L}/{f}')}'><h3>{n}</h3><p>{d}</p></div>" for f, n, d in who) + "</div>"]
for k in range(3): out.append(f"<div class=pg><h1>Episode 1: पहली रात &nbsp;{k+1}/3</h1>" + "".join(f"<div><div class=f><img src='{im(f'{P}/{i:04d}.jpg')}'><b>{i+1}</b>" + (f"<div class=c style='color:{C[A[i][1]]}'>{A[i][2]}</div>" if A[i][2] else "") + f"</div><div class=t><span class=s>{A[i][0]}</span>&nbsp; {A[i][3]}</div><div class=w>{A[i][4]}</div></div>" for i in range(k*4, k*4 + 4)) + "</div>")
for i, b in enumerate(out): open(f"{O}/page{i+1}.html", "w").write(f"<!doctype html><meta charset=utf-8><style>{font}{css}</style>{b}")
