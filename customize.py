import os, re, subprocess, urllib.request
from PIL import Image, ImageDraw

URL = 'https://alphapost.io/uploads/downloads/YOUR_VPN_Source_Code.txt'
ROOT = 'ics'
APP = 'main/src/yourvpn'
J = APP + '/java/com/yourvpn/app/'
RES = APP + '/res/'

if os.path.exists('YOUR_VPN_Source_Code.txt'):
    text = open('YOUR_VPN_Source_Code.txt', encoding='utf-8').read()
else:
    req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
    text = urllib.request.urlopen(req, timeout=60).read().decode('utf-8')
text = text.replace('\r\n', '\n')

def write(path, data):
    path = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(data)

def read(path):
    return open(os.path.join(ROOT, path), encoding='utf-8').read()

def sub(path, old, new):
    s = read(path)
    assert old in s, f'Not found in {path}: {old}'
    write(path, s.replace(old, new))

body, patch = re.split(r'^===== PATCH:.*\n', text, flags=re.M)
parts = re.split(r'^===== FILE: (.+?) =====\n', body, flags=re.M)
for name, data in zip(parts[1::2], parts[2::2]):
    write(name, data.rstrip() + '\n')
open('fix.patch', 'w').write(patch.rstrip() + '\n')
subprocess.run(['git', '-C', ROOT, 'apply', '--recount', '--ignore-whitespace', '../fix.patch'], check=True)

# Name, package ID
for f in ['Engine.kt', 'MainActivity.kt', 'ui/About.kt', 'ui/Home.kt']:
    write(J + f, read(J + f).replace('YOUR VPN', 'Rajnix VPN'))
sub(RES + 'values/yv.xml', 'YOUR VPN', 'Rajnix VPN')
sub('main/build.gradle.kts', 'applicationId = "com.yourvpn.app"', 'applicationId = "com.rajnix.vpn"')

# Gold + blue theme
sub(RES + 'values/yv.xml', '#070B14', '#050B2E')
for old, new in [('070B14', '050B2E'), ('0B1222', '0A1650'), ('111A2E', '0F1D55'), ('17223A', '152668'), ('1E2B47', '1D327D'), ('243352', '2B46A0')]:
    sub(J + 'ui/Theme.kt', '0xFF' + old, '0xFF' + new)

# Icons from logo.png
src = Image.open('logo.png').convert('RGBA')
w, h = src.size
art = src.crop((int(w*.028), int(h*.012), int(w*.972), int(h*.962))).resize((1024, 1024))
mask = Image.new('L', art.size, 0)
ImageDraw.Draw(mask).rounded_rectangle((8, 8, 1015, 1015), 190, fill=255)
art.putalpha(mask)
def png(path, img):
    path = os.path.join(ROOT, RES + path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
for d, s in dict(mdpi=48, hdpi=72, xhdpi=96, xxhdpi=144, xxxhdpi=192).items():
    png(f'mipmap-{d}/ic_yv.png', art.resize((s, s)))
    n = s * 108 // 48
    i = int(n * .72)
    c = Image.new('RGBA', (n, n))
    c.alpha_composite(art.resize((i, i)), ((n-i)//2, (n-i)//2))
    png(f'mipmap-{d}/ic_yv_logo.png', c)
png('drawable-nodpi/rajnix.png', art.resize((512, 512)))
write(RES + 'mipmap-anydpi-v26/ic_yv.xml', '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/yv_bg" />
    <foreground android:drawable="@mipmap/ic_yv_logo" />
</adaptive-icon>
''')

# In-app logo, credits
parts_kt = J + 'ui/Parts.kt'
s = read(parts_kt)
a = s.index('@Composable\nfun Logo(')
b = s.index('// ---------------- SHAHG channel', a)
s = s[:a] + '@Composable\nfun Logo(size: Dp = 40.dp) {\n    Image(painterResource(R.drawable.rajnix), "Rajnix VPN", Modifier.size(size))\n}\n\n' + s[b:]
s = s.replace('R.drawable.shahg', 'R.drawable.rajnix').replace('Text("SHAHG", color = C.gold2', 'Text("Rajnish Kumar", color = C.gold2')
s = s.replace('.clickable { open(CHANNEL) }.padding', '.padding').replace('Text("  ·  Free and open source"', 'Text(""')
s = s.replace('https://www.youtube.com/@shahgideas?sub_confirmation=1', 'https://youtube.com/@aidevlove?sub_confirmation=1')
s = s.replace('"SHAHG"', '"Rajnish Kumar"')
s = s.replace('Text("SHAHG on YouTube"', 'Text("Rajnish Kumar Official Channel"')
s = s.replace('Text("Free videos on AI tools, apps and ways to earn online"', 'Text("AI Tools & Latest AI Updates, Professional Video Editing"')
write(parts_kt, s)
sub(J + 'ui/About.kt', 'ChannelCard(open)', '''Head("Rajnish Kumar ke channels")
        Source1("YouTube @aidevlove", "Rajnish Kumar Official Channel — AI Tools & Latest AI Updates, Professional Video Editing", C.yt) { open("https://youtube.com/@aidevlove") }
        Spacer(Modifier.height(10.dp))
        Source1("Telegram @Aidevlove", "t.me/Aidevlove", C.blue2) { open("https://t.me/Aidevlove") }
        Spacer(Modifier.height(10.dp))
        Source1("WhatsApp Channel", "Rajnish Kumar WhatsApp Channel", C.green2) { open("https://whatsapp.com/channel/0029VbEF9U5FcowCyIIdCO28") }
        Spacer(Modifier.height(10.dp))
        Source1("Instagram @rajnishsakh9693", "instagram.com/rajnishsakh9693", C.cyan) { open("https://www.instagram.com/rajnishsakh9693") }
        Spacer(Modifier.height(18.dp))
        Note("Based on YOUR VPN by SHAHG, OpenVPN for Android (GPL v2)")''')

# Languages: English, Hinglish, Hindi
T = """Protected|Aap safe hain|आप सुरक्षित हैं
Connecting|Connect ho raha hai|कनेक्ट हो रहा है
Not connected|Connect nahi hua|कनेक्ट नहीं हुआ
Not protected|Safe nahi hain|सुरक्षित नहीं
Tap to try again|Dobara try karein|दोबारा कोशिश करें
Tap to connect|Connect karne ke liye dabayein|कनेक्ट करने के लिए दबाएँ
Disconnected|Disconnect ho gaya|डिस्कनेक्ट हो गया
Download|Download|डाउनलोड
Upload|Upload|अपलोड
Fastest server|Sabse tez server|सबसे तेज़ सर्वर
We pick the best one for you|Best server hum chunenge|सबसे अच्छा सर्वर हम चुनेंगे
Change|Badlein|बदलें
Quick connect|Jaldi connect|तुरंत कनेक्ट
Free servers|Free servers|मुफ़्त सर्वर
Countries|Desh|देश
Free sources|Free sources|मुफ़्त स्रोत
Settings|Settings|सेटिंग्स
Connection|Connection|कनेक्शन
Smart connect|Smart connect|स्मार्ट कनेक्ट
Connect when I open the app|App khulte hi connect karein|ऐप खुलते ही कनेक्ट करें
Uses your last server|Pichhla server use hoga|पिछला सर्वर इस्तेमाल होगा
Always on and kill switch|Always on aur kill switch|हमेशा चालू और किल स्विच
Free sources inside|Andar ke free sources|अंदर के मुफ़्त स्रोत
Good to know|Jaan lijiye|जान लें
Open source|Open source|ओपन सोर्स
Source code|Source code|सोर्स कोड
Pick a server|Server chunein|सर्वर चुनें
Search a country|Desh search karein|देश खोजें
All|Sab|सभी
Favorites|Pasandida|पसंदीदा
Add a file|File add karein|फ़ाइल जोड़ें
Paste a config|Config paste karein|कॉन्फ़िग पेस्ट करें
Name|Naam|नाम
Add|Add karein|जोड़ें
Cancel|Cancel|रद्द करें"""
rows = ',\n'.join('    "{}" to arrayOf("{}", "{}")'.format(*r.split('|')) for r in T.split('\n'))
write(J + 'I18n.kt', '''package com.yourvpn.app

import androidx.compose.runtime.mutableIntStateOf

object L {
    val lang = mutableIntStateOf(0)
    fun load() { lang.intValue = Prefs.p.getInt("lang", 0) }
    fun set(i: Int) { lang.intValue = i; Prefs.p.edit().putInt("lang", i).apply() }
}

private val words = mapOf(
''' + rows + '''
)

fun tr(en: String): String {
    val i = L.lang.intValue
    return if (i == 0) en else words[en]?.get(i - 1) ?: en
}
''')
sub(J + 'App.kt', 'Prefs.init(this)', 'Prefs.init(this)\n        L.load()')
for f in ['MainActivity.kt', 'ui/Home.kt', 'ui/About.kt', 'ui/Servers.kt']:
    s = read(J + f)
    for row in T.split('\n'):
        en = row.split('|')[0]
        s = s.replace(f'"{en}"', f'tr("{en}")')
    s = s.replace('import ', 'import com.yourvpn.app.tr\nimport ', 1)
    write(J + f, s)
sub(J + 'ui/Home.kt', 'Phase.ERROR -> st.msg', 'Phase.ERROR -> tr(st.msg)')
s = read(J + 'ui/About.kt').replace('import ', 'import com.yourvpn.app.L\nimport ', 1)
write(J + 'ui/About.kt', s)
sub(J + 'ui/About.kt', 'Head(tr("Connection"))', '''Head("Language / भाषा")
        Row(horizontalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(8.dp)) {
            listOf("English", "Hinglish", "हिंदी").forEachIndexed { i, n ->
                val on = L.lang.intValue == i
                Slab(Modifier.weight(1f), top = if (on) C.gold2 else C.s2, bottom = if (on) C.gold3 else C.s1, radius = 14.dp, depth = 4.dp, onClick = { L.set(i) }) {
                    Box(Modifier.fillMaxWidth().padding(12.dp), contentAlignment = Alignment.Center) {
                        Text(n, color = if (on) Color.Black else C.ink, fontWeight = FontWeight.Black, fontSize = 13.sp)
                    }
                }
            }
        }
        Head(tr("Connection"))''')
print('Rajnix VPN ready')
