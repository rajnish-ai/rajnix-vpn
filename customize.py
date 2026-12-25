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
Cancel|Cancel|रद्द करें
Home|Home|होम
Servers|Servers|सर्वर
Share app|App share karo|ऐप शेयर करें
Privacy Policy|Privacy Policy|प्राइवेसी पॉलिसी
Speed test|Speed test|स्पीड टेस्ट
Favorite server|Pasandida server|पसंदीदा सर्वर
Auto-reconnect|Auto-reconnect|ऑटो-रीकनेक्ट"""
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
V2_KT = '''
package com.yourvpn.app.ui

import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.yourvpn.app.tr
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.net.HttpURLConnection
import java.net.URL

// v2: neeche sliding glass pill tab bar (Liquid Glass style, sirf tab bar par)
@Composable
fun GlassTabNav(current: String, onSelect: (String) -> Unit) {
    val tabs = listOf(Triple("home", I.SHIELD, tr("Home")), Triple("servers", I.GLOBE, tr("Servers")), Triple("about", I.GEAR, tr("Settings")))
    val index = tabs.indexOfFirst { it.first == current }.coerceAtLeast(0)
    BoxWithConstraints(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(28.dp))
            .background(Brush.verticalGradient(listOf(Color.White.copy(alpha = .16f), C.s1.copy(alpha = .92f))))
            .border(1.dp, Color.White.copy(alpha = .25f), RoundedCornerShape(28.dp))
            .padding(6.dp)
    ) {
        val tabW = (maxWidth - 12.dp) / 3
        val offsetX by animateDpAsState(tabW * index, tween(380, easing = FastOutSlowInEasing), label = "tab")
        Box(
            Modifier.offset(x = offsetX).width(tabW).height(54.dp).clip(RoundedCornerShape(22.dp))
                .background(Brush.verticalGradient(listOf(C.gold1, C.gold2)))
                .border(1.dp, Color.White.copy(alpha = .55f), RoundedCornerShape(22.dp))
        )
        Row {
            tabs.forEach { (id, icon, label) ->
                val on = id == current
                Box(Modifier.width(tabW).height(54.dp).clickable { onSelect(id) }, contentAlignment = Alignment.Center) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally) {
                        Ico(icon, if (on) Color(0xFF1B1300) else C.mute, 20.dp)
                        Spacer(Modifier.height(2.dp))
                        Text(label, color = if (on) Color(0xFF1B1300) else C.mute, fontSize = 11.sp, fontWeight = FontWeight.Black)
                    }
                }
            }
        }
    }
}

// v2: connect hote time Rajnix shield brand loader (pulse rings)
@Composable
fun BrandLoader() {
    val inf = rememberInfiniteTransition(label = "brand")
    val pulse by inf.animateFloat(0f, 1f, infiniteRepeatable(tween(1600, easing = LinearEasing)), label = "p")
    val breathe by inf.animateFloat(.92f, 1.08f, infiniteRepeatable(tween(800, easing = FastOutSlowInEasing), RepeatMode.Reverse), label = "b")
    Box(Modifier.size(104.dp), contentAlignment = Alignment.Center) {
        Canvas(Modifier.size(104.dp)) {
            val c = Offset(size.width / 2, size.height / 2)
            for (k in 0..2) {
                val t = (pulse + k / 3f) % 1f
                val col = if (k % 2 == 0) C.gold2 else C.blue2
                drawCircle(col.copy(alpha = (1 - t) * .5f), size.width * (.22f + t * .28f), c, style = Stroke(3.dp.toPx()))
            }
        }
        Box(Modifier.scale(breathe)) { Logo(52.dp) }
    }
}

// v2: server list skeleton shimmer
@Composable
fun SkeletonRows() {
    val inf = rememberInfiniteTransition(label = "skel")
    val alpha by inf.animateFloat(.35f, .85f, infiniteRepeatable(tween(900, easing = FastOutSlowInEasing), RepeatMode.Reverse), label = "a")
    Column(verticalArrangement = Arrangement.spacedBy(10.dp), modifier = Modifier.padding(top = 6.dp)) {
        repeat(5) {
            Row(
                Modifier.fillMaxWidth().height(68.dp).clip(RoundedCornerShape(18.dp))
                    .background(C.s2.copy(alpha = alpha)).border(1.dp, C.line, RoundedCornerShape(18.dp))
                    .padding(12.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Box(Modifier.size(44.dp).clip(CircleShape).background(C.s3.copy(alpha = alpha)))
                Spacer(Modifier.width(12.dp))
                Column {
                    Box(Modifier.width(130.dp).height(14.dp).clip(RoundedCornerShape(7.dp)).background(C.s3.copy(alpha = alpha)))
                    Spacer(Modifier.height(8.dp))
                    Box(Modifier.width(90.dp).height(11.dp).clip(RoundedCornerShape(6.dp)).background(C.s3.copy(alpha = alpha)))
                }
            }
        }
    }
}

// v2: speed test (connected server ki download speed)
@Composable
fun SpeedTestCard(connected: Boolean) {
    var result by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    Slab(Modifier.fillMaxWidth(), border = C.blue2.copy(alpha = .45f), onClick = {
        if (connected && !busy) {
            busy = true; result = "Testing…"
            scope.launch {
                result = withContext(Dispatchers.IO) {
                    try {
                        val url = URL("https://speed.cloudflare.com/__down?bytes=5000000")
                        val conn = url.openConnection() as HttpURLConnection
                        conn.connectTimeout = 15000; conn.readTimeout = 30000
                        val start = System.currentTimeMillis()
                        var total = 0L
                        conn.inputStream.use { input ->
                            val buf = ByteArray(65536)
                            while (true) { val n = input.read(buf); if (n < 0) break; total += n }
                        }
                        conn.disconnect()
                        val secs = (System.currentTimeMillis() - start).coerceAtLeast(1) / 1000.0
                        String.format("%.1f Mbps", total * 8 / secs / 1_000_000)
                    } catch (e: Exception) { "Speed test nahi hua, dobara try karo" }
                }
                busy = false
            }
        }
    }) {
        Row(Modifier.fillMaxWidth().padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
            Ico(I.BOLT, C.blue2, 22.dp)
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(tr("Speed test"), color = C.ink, fontSize = 15.sp, fontWeight = FontWeight.Black)
                Text(
                    when {
                        busy -> "Speed naap rahe hain…"
                        result.isNotEmpty() -> result
                        connected -> "Tap karke connected server ki speed dekho"
                        else -> "Pehle VPN connect karo, phir speed test chalega"
                    },
                    color = C.mute, fontSize = 12.sp, fontWeight = FontWeight.SemiBold,
                )
            }
            if (result.isNotEmpty() && !busy) Pill(result, C.blue2)
        }
    }
}
'''

# ================= Rajnix VPN v2 (22 Dec 2026) =================
# Version bump
sub('main/build.gradle.kts', 'versionCode = 1\n            versionName = "1.0.0"', 'versionCode = 2\n            versionName = "2.0.0"')

# --- Prefs: auto-reconnect ---
sub(J + 'Model.kt', '''    var smart: Boolean
        get() = p.getBoolean("smart", true)
        set(v) { p.edit().putBoolean("smart", v).apply() }''', '''    var smart: Boolean
        get() = p.getBoolean("smart", true)
        set(v) { p.edit().putBoolean("smart", v).apply() }
    var autoReconnect: Boolean
        get() = p.getBoolean("reconnect", false)
        set(v) { p.edit().putBoolean("reconnect", v).apply() }''')

# --- Server cache: purani list turant, fresh peeche ---
sub(J + 'Sources.kt', 'fun vpnGate(ctx: Context, force: Boolean = false): List<Server> {',
    'fun vpnGate(ctx: Context, force: Boolean = false, cacheOnly: Boolean = false): List<Server> {')
sub(J + 'Sources.kt', 'val csv = if (fresh && !force) cache.readText() else try {',
    'val csv = if (cacheOnly) { if (cache.exists()) cache.readText() else return emptyList() } else if (fresh && !force) cache.readText() else try {')
sub(J + 'Repo.kt', '''        scope.launch {
            val gate = async''', '''        scope.launch {
            // v2 cache: purani list turant dikhao, fresh list peeche aayegi
            if (state.value.servers.isEmpty()) runCatching {
                val cached = Sources.vpnGate(app, cacheOnly = true)
                if (cached.isNotEmpty()) {
                    val seed = (listOf(Sources.WARP_SERVER) + cached + Sources.mine(app)).distinctBy { it.id }
                    state.value = ListState(servers = seed, loading = true, counts = seed.groupingBy { it.source }.eachCount())
                }
            }
            val gate = async''')

# --- About: Source Code card Rajnish ke GitHub par, Privacy + Share + auto-reconnect ---
sub(J + 'ui/About.kt', '// Source code AlphaPost ke blog par share hota hai (Naveed, 28 Nov)\nconst val REPO = "https://alphapost.io/blog"', '// Rajnix VPN ka source code Rajnish ke apne GitHub par\nconst val REPO = "https://github.com/rajnishsakh253332-sudo/rajnix-vpn"')
sub(J + 'ui/About.kt', 'fun AboutScreen(version: String, onBack: () -> Unit, open: (String) -> Unit, openVpnSettings: () -> Unit) {',
    'fun AboutScreen(version: String, onBack: () -> Unit, open: (String) -> Unit, openVpnSettings: () -> Unit, share: () -> Unit) {')
sub(J + 'ui/About.kt', 'var auto by remember { mutableStateOf(Prefs.autoConnect) }',
    'var auto by remember { mutableStateOf(Prefs.autoConnect) }\n    var recon by remember { mutableStateOf(Prefs.autoReconnect) }')
sub(J + 'ui/About.kt', 'Toggle(tr("Connect when I open the app"), tr("Uses your last server"), auto) { auto = it; Prefs.autoConnect = it }',
    '''Toggle(tr("Connect when I open the app"), tr("Uses your last server"), auto) { auto = it; Prefs.autoConnect = it }
        Spacer(Modifier.height(10.dp))
        Toggle(tr("Auto-reconnect"), "Connection toot jaye to khud dobara connect karega", recon) { recon = it; Prefs.autoReconnect = it }''')
sub(J + 'ui/About.kt', '''        Head(tr("Open source"))
        Row1(I.CODE, C.gold2, tr("Source code"), "Free under GPL. Get it on the AlphaPost blog. Built on OpenVPN for Android and WireGuard.", { open(REPO) })''',
    '''        Head(tr("Privacy Policy"))
        Note("Rajnix VPN me koi account nahi hai, koi login nahi, aur app koi log ya personal data collect nahi karta. Isliye bachcho ke data wala koi risk bhi nahi hai.")
        Spacer(Modifier.height(8.dp))
        Note("Free public servers dusre log chalate hain. Jo server aap chunenge, wo aapka traffic dekh sakta hai, jaise har VPN me hota hai. Banking ke liye hamesha HTTPS wali site/app use karein.")
        Spacer(Modifier.height(8.dp))
        Note("App sirf VPN permission mangta hai. Always-on aur kill switch ke liye upar Connection wala option use karein.")
        Head(tr("Share app"))
        Row1(I.BOLT, C.green2, tr("Share app"), "WhatsApp par doston ko Rajnix VPN bhejo", share)
        Head(tr("Open source"))
        Row1(I.CODE, C.gold2, tr("Source code"), "Rajnix VPN ka source code mere GitHub par hai. Free under GPL. Built on OpenVPN for Android and WireGuard.", { open(REPO) })''')

# --- MainActivity: glass tab nav, share, auto-reconnect ---
sub(J + 'MainActivity.kt', 'import androidx.compose.ui.Modifier',
    'import androidx.compose.ui.Alignment\nimport androidx.compose.ui.Modifier')
sub(J + 'MainActivity.kt', 'import com.yourvpn.app.ui.ServersScreen',
    'import com.yourvpn.app.ui.GlassTabNav\nimport com.yourvpn.app.ui.ServersScreen\nimport kotlinx.coroutines.delay')
sub(J + 'MainActivity.kt', 'Box(Modifier.fillMaxSize().safeDrawingPadding()) {',
    'Box(Modifier.fillMaxSize().safeDrawingPadding().padding(bottom = 92.dp)) {')
sub(J + 'MainActivity.kt', '"about" -> AboutScreen(versionName(), onBack = { screen = "home" }, open = ::open, openVpnSettings = ::openVpnSettings)',
    '"about" -> AboutScreen(versionName(), onBack = { screen = "home" }, open = ::open, openVpnSettings = ::openVpnSettings, share = ::shareApp)')
sub(J + 'MainActivity.kt', '''                if (pasteOpen) PasteDialog''',
    '''                Box(Modifier.align(Alignment.BottomCenter).safeDrawingPadding().padding(horizontal = 18.dp, vertical = 12.dp)) {
                    GlassTabNav(screen) { screen = it }
                }
                if (pasteOpen) PasteDialog''')
sub(J + 'MainActivity.kt', '''            var autoDone by remember { mutableStateOf(false) }''',
    '''            // v2 auto-reconnect: chalta connection toote to dobara jodo
            var wasOn by remember { mutableStateOf(false) }
            LaunchedEffect(st.phase) {
                if (st.phase == Phase.ON) wasOn = true
                if (st.phase == Phase.ERROR && wasOn && Prefs.autoReconnect) {
                    wasOn = false; delay(3000); power(st.copy(phase = Phase.OFF))
                }
            }
            var autoDone by remember { mutableStateOf(false) }''')
sub(J + 'MainActivity.kt', '''    private fun open(url: String) {''',
    '''    private fun shareApp() {
        val msg = "Rajnix VPN \\uD83D\\uDC51 Free VPN by Rajnish Kumar\\nYouTube: https://youtube.com/@aidevlove"
        val send = Intent(Intent.ACTION_SEND).apply { type = "text/plain"; putExtra(Intent.EXTRA_TEXT, msg) }
        try { startActivity(Intent(send).setPackage("com.whatsapp")) }
        catch (_: Exception) { try { startActivity(Intent.createChooser(send, "Share Rajnix VPN")) } catch (_: Exception) { toast("No app found to share") } }
    }

    private fun open(url: String) {''')

# --- Home: brand loader, favorite, speed test ---
sub(J + 'ui/Home.kt', '        // ---- power ----',
    '''        if (st.phase == Phase.CONNECTING) {
            Box(Modifier.fillMaxWidth().padding(top = 6.dp), contentAlignment = Alignment.Center) { BrandLoader() }
        }

        // ---- power ----''')
sub(J + 'ui/Home.kt', '''            StatCard(Modifier.weight(1f), I.UP, tr("Upload"), rateText(st.txRate), bytesText(st.tx), C.blue2)
        }

        Spacer(Modifier.height(12.dp))''',
    '''            StatCard(Modifier.weight(1f), I.UP, tr("Upload"), rateText(st.txRate), bytesText(st.tx), C.blue2)
        }

        Spacer(Modifier.height(12.dp))
        SpeedTestCard(st.phase == Phase.ON)
        val favServer = list.servers.firstOrNull { it.id in com.yourvpn.app.Prefs.favs }
        if (favServer != null) {
            Spacer(Modifier.height(12.dp))
            Slab(Modifier.fillMaxWidth(), border = C.gold2.copy(alpha = .5f), onClick = { onQuick(favServer) }) {
                Row(Modifier.fillMaxWidth().padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                    Ico(I.STAR_ON, C.gold2, 22.dp)
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text(tr("Favorite server"), color = C.mute, fontSize = 11.5.sp, fontWeight = FontWeight.Bold)
                        Text(favServer.country + "  ·  " + favServer.name, color = C.ink, fontSize = 15.sp, fontWeight = FontWeight.Black, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    }
                    Text(tr("Quick connect"), color = C.gold2, fontWeight = FontWeight.Black, fontSize = 13.sp)
                }
            }
        }
        Spacer(Modifier.height(12.dp))''')

# --- Servers: skeleton shimmer ---
sub(J + 'ui/Servers.kt', '''            if (list.loading && list.servers.size <= 1) item(key = "load") {
                Text("Loading free servers from VPN Gate and VPNBook…", color = C.mute, fontSize = 13.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(8.dp))
            }''',
    '''            if (list.loading && list.servers.size <= 1) item(key = "load") {
                Column {
                    Text("Loading free servers from VPN Gate and VPNBook…", color = C.mute, fontSize = 13.sp, fontWeight = FontWeight.Bold, modifier = Modifier.padding(8.dp))
                    SkeletonRows()
                }
            }''')

# --- V2 UI file: glass tab nav, brand loader, skeleton, speed test ---
write(J + 'ui/V2.kt', V2_KT)
print('Rajnix VPN v2 ready')


# ================= Rajnix VPN v3 (24 Dec 2026) =================
# Rajnish: sare problem fix + secure. Ads abhi nahi.
sub('main/build.gradle.kts', 'versionCode = 2\n            versionName = "2.0.0"', 'versionCode = 3\n            versionName = "3.0.0"')

# --- Dead server yaad rakho: band server dobara pehle nahi aayega ---
sub(J + 'Model.kt', '''    var autoReconnect: Boolean
        get() = p.getBoolean("reconnect", false)
        set(v) { p.edit().putBoolean("reconnect", v).apply() }''', '''    var autoReconnect: Boolean
        get() = p.getBoolean("reconnect", false)
        set(v) { p.edit().putBoolean("reconnect", v).apply() }
    // v3: jo server jawab na de, use 6 ghante ke liye peeche rakho
    fun markDead(id: String) {
        val now = System.currentTimeMillis()
        val keep = p.getStringSet("dead", emptySet()).orEmpty()
            .filter { (it.substringAfterLast('@').toLongOrNull() ?: 0) > now - 6 * 3600_000 }
            .filter { it.substringBeforeLast('@') != id }
        p.edit().putStringSet("dead", (keep + "$id@$now").toSet()).apply()
    }
    fun isDead(id: String): Boolean {
        val now = System.currentTimeMillis()
        return p.getStringSet("dead", emptySet()).orEmpty().any {
            it.substringBeforeLast('@') == id && (it.substringAfterLast('@').toLongOrNull() ?: 0) > now - 6 * 3600_000
        }
    }''')

# --- Backups: same country, phir best dusra, aakhir me WARP hamesha ---
sub(J + 'Repo.kt', '''    fun backupsFor(s: Server): List<Server> = when (s.source) {
        Source.VPNGATE -> state.value.servers.filter { it.source == Source.VPNGATE && it.cc == s.cc && it.id != s.id }.sortedByDescending { it.score }
        Source.VPNBOOK -> state.value.servers.filter { it.source == Source.VPNBOOK && it.cc == s.cc && it.id != s.id }
        else -> emptyList()
    }''', '''    fun backupsFor(s: Server): List<Server> {
        if (s.source == Source.WARP || s.source == Source.MINE) return emptyList()
        val all = state.value.servers.filter { it.id != s.id && !Prefs.isDead(it.id) }
        val same = all.filter { it.source == s.source && it.cc == s.cc }.sortedByDescending { it.score }
        val other = all.filter { it.source == Source.VPNGATE && it.cc != s.cc }.sortedByDescending { it.score }
        return (same + other).distinctBy { it.id }.take(4) + Sources.WARP_SERVER
    }''')
sub(J + 'Repo.kt', 'val pool = list.filter { it.source == Source.VPNGATE && (cc == null || it.cc == cc) }',
    'val pool = list.filter { it.source == Source.VPNGATE && (cc == null || it.cc == cc) && !Prefs.isDead(it.id) }')

# --- Engine: lambi chain, WARP aakhri sahara, band server mark, saaf message ---
sub(J + 'Engine.kt', 'val chain = listOf(first) + if (Prefs.smart) backups.take(2) else emptyList()',
    'val chain = (listOf(first) + if (Prefs.smart) backups.take(5) else listOf(Sources.WARP_SERVER)).distinctBy { it.id }')
sub(J + 'Engine.kt', 'msg = if (i == 0) "Connecting" else "Trying ${s.name}"',
    'msg = if (i == 0) "Connecting" else "Server band tha, dusra try kar rahe hain: ${s.country}"')
sub(J + 'Engine.kt', 'while (isActive && System.currentTimeMillis() - t0 < 25_000) {',
    'while (isActive && System.currentTimeMillis() - t0 < 20_000) {')
sub(J + 'Engine.kt', '''            if (ui.value.phase != Phase.ON) {
                stopAll()
                ui.update { it.copy(phase = Phase.ERROR, msg = "This server did not answer. Pick another one, or try WARP.") }
            }''', '''            if (ui.value.phase != Phase.ON) {
                stopAll()
                chain.forEach { if (it.source != Source.WARP) Prefs.markDead(it.id) }
                ui.update { it.copy(phase = Phase.ERROR, msg = "Server jawab nahi de raha. Dusra server chunein, ya WARP try karein.") }
            }''')
sub(J + 'Engine.kt', 'ui.update { it.copy(phase = Phase.ERROR, msg = "The server did not accept the login. Try another server.") }',
    'ui.update { it.copy(phase = Phase.ERROR, msg = "Server ne login nahi liya, dusra server try hoga.") }')

# --- Secure: VPN Gate list HTTPS se (pehle HTTP tha) ---
sub(J + 'Sources.kt', 'http("http://www.vpngate.net/api/iphone/"', 'http("https://www.vpngate.net/api/iphone/"')

print('Rajnix VPN v3 ready')


# ================= Rajnix VPN v4 (25 Dec 2026) =================
# Rajnish: pura working upgrade, latest features. Ads abhi bhi NAHI.
# Real: recent servers, secure DNS toggle, UPI split tunneling, fastest
# badge + smart sorting, session stats, fastest quick connect, upload
# speed test. Kill switch Android system setting hai (guide row pehle se).
sub('main/build.gradle.kts', 'versionCode = 3\n            versionName = "3.0.0"', 'versionCode = 4\n            versionName = "4.0.0"')

# Source Code link naya GitHub username par
sub(J + 'ui/About.kt', 'https://github.com/rajnishsakh253332-sudo/rajnix-vpn', 'https://github.com/rajnish-ai/rajnix-vpn')

# --- Prefs: secure DNS, UPI split, recent servers ---
sub(J + 'Model.kt', '''    fun isDead(id: String): Boolean {
        val now = System.currentTimeMillis()
        return p.getStringSet("dead", emptySet()).orEmpty().any {
            it.substringBeforeLast('@') == id && (it.substringAfterLast('@').toLongOrNull() ?: 0) > now - 6 * 3600_000
        }
    }
}''', '''    fun isDead(id: String): Boolean {
        val now = System.currentTimeMillis()
        return p.getStringSet("dead", emptySet()).orEmpty().any {
            it.substringBeforeLast('@') == id && (it.substringAfterLast('@').toLongOrNull() ?: 0) > now - 6 * 3600_000
        }
    }
    // v4: secure DNS (Cloudflare 1.1.1.1), default ON
    var secureDns: Boolean
        get() = p.getBoolean("secureDns", true)
        set(v) { p.edit().putBoolean("secureDns", v).apply() }
    // v4: split tunneling — UPI apps VPN se bahar, default OFF
    var splitUpi: Boolean
        get() = p.getBoolean("splitUpi", false)
        set(v) { p.edit().putBoolean("splitUpi", v).apply() }
    val upiApps = listOf(
        "com.google.android.apps.nbu.paisa.user", // Google Pay
        "com.phonepe.app",                        // PhonePe
        "net.one97.paytm",                        // Paytm
        "in.org.npci.upiapp",                     // BHIM
    )
    // v4: recent servers, sabse naya pehle, zyada se zyada 5
    val recent: List<String>
        get() = p.getString("recent", "").orEmpty().split('\\n').filter { it.isNotBlank() }
    fun addRecent(id: String) {
        val next = (listOf(id) + recent.filter { it != id }).take(5)
        p.edit().putString("recent", next.joinToString("\\n")).apply()
    }
}''')

# --- Engine: recent yaad rakho, secure DNS, UPI split ---
sub(J + 'Engine.kt', 'ui.update { it.copy(phase = Phase.ON, server = srv, msg = "Connected", since = System.currentTimeMillis()) }',
    'ui.update { it.copy(phase = Phase.ON, server = srv, msg = "Connected", since = System.currentTimeMillis()) }\n                    srv?.let { Prefs.addRecent(it.id) }')
sub(J + 'Engine.kt', 'vp.mName = "Rajnix VPN · ${s.name}"',
    '''vp.mName = "Rajnix VPN · ${s.name}"
        if (Prefs.secureDns) { vp.mOverrideDNS = true; vp.mDNS1 = "1.1.1.1"; vp.mDNS2 = "1.0.0.1" }
        if (Prefs.splitUpi) { vp.mAllowedAppsVpnAreDisallowed = true; vp.mAllowedAppsVpn.addAll(Prefs.upiApps) }''')
sub(J + 'Engine.kt', 'val text = if (s.source == Source.WARP) Sources.warpConfig() else s.config ?: error("No config")',
    '''var text = if (s.source == Source.WARP) Sources.warpConfig() else s.config ?: error("No config")
        if (Prefs.splitUpi && !text.contains("ExcludedApplications")) {
            text = text.replaceFirst("[Interface]", "[Interface]\\nExcludedApplications = " + Prefs.upiApps.joinToString(", "))
        }''')
sub(J + 'Engine.kt', 'ui.update { it.copy(phase = Phase.ON, server = s, msg = "Connected", since = System.currentTimeMillis()) }',
    'ui.update { it.copy(phase = Phase.ON, server = s, msg = "Connected", since = System.currentTimeMillis()) }\n        Prefs.addRecent(s.id)')

# --- Servers: smart sorting (pasandida, band server peeche, score upar) + Fastest badge ---
sub(J + 'ui/Servers.kt', '.sortedWith(compareByDescending<Server> { it.id in favs }.thenBy { it.source.ordinal })',
    '.sortedWith(compareByDescending<Server> { it.id in favs }.thenBy { Prefs.isDead(it.id) }.thenBy { it.source.ordinal }.thenByDescending { it.score })')
sub(J + 'ui/Servers.kt', '    val shown = remember(list.servers, tab, q, favs) {',
    '''    val fastestId = remember(list.servers) {
        list.servers.filter { it.source == Source.VPNGATE && !Prefs.isDead(it.id) }.maxByOrNull { it.score }?.id
    }
    val shown = remember(list.servers, tab, q, favs) {''')
sub(J + 'ui/Servers.kt', '                ServerRow(s, s.id == current, s.id in favs,',
    '                ServerRow(s, s.id == current, s.id in favs, s.id == fastestId,')
sub(J + 'ui/Servers.kt', 'private fun ServerRow(s: Server, on: Boolean, fav: Boolean, onPick: () -> Unit, onFav: () -> Unit, onDelete: (() -> Unit)?) {',
    'private fun ServerRow(s: Server, on: Boolean, fav: Boolean, fastest: Boolean, onPick: () -> Unit, onFav: () -> Unit, onDelete: (() -> Unit)?) {')
sub(J + 'ui/Servers.kt', '                Text(s.country, color = C.ink, fontSize = 15.sp, fontWeight = FontWeight.Black, maxLines = 1, overflow = TextOverflow.Ellipsis)',
    '''                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(s.country, color = C.ink, fontSize = 15.sp, fontWeight = FontWeight.Black, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    if (fastest) { Spacer(Modifier.width(6.dp)); Pill("⚡ Fastest", C.gold2) }
                    if (Prefs.isDead(s.id)) { Spacer(Modifier.width(6.dp)); Pill("Band tha", C.red2) }
                }''')

# --- Home: v4 cards (session stats, fastest connect, recent) ---
sub(J + 'ui/Home.kt', '        SpeedTestCard(st.phase == Phase.ON)',
    '        SpeedTestCard(st.phase == Phase.ON)\n        V4HomeCards(st, list.servers, onQuick)')

# --- About: secure DNS + UPI split toggle, kill switch guide saaf ---
sub(J + 'ui/About.kt', '    var recon by remember { mutableStateOf(Prefs.autoReconnect) }',
    '''    var recon by remember { mutableStateOf(Prefs.autoReconnect) }
    var dns by remember { mutableStateOf(Prefs.secureDns) }
    var split by remember { mutableStateOf(Prefs.splitUpi) }''')
sub(J + 'ui/About.kt', '        Row1(I.LOCK, C.green2, tr("Always on and kill switch"), "Open Android VPN settings, pick Rajnix VPN, turn on Always on and Block connections without VPN", openVpnSettings)',
    '''        Toggle("Secure DNS (1.1.1.1)", "DNS leak rokne ke liye Cloudflare DNS use hoga. WARP par pehle se hai. Agle connect se lagu.", dns) { dns = it; Prefs.secureDns = it }
        Spacer(Modifier.height(10.dp))
        Toggle("UPI apps VPN se bahar", "Split tunneling: Google Pay, PhonePe, Paytm, BHIM seedha internet use karenge. Agle connect se lagu.", split) { split = it; Prefs.splitUpi = it }
        Spacer(Modifier.height(10.dp))
        Row1(I.LOCK, C.green2, tr("Always on and kill switch"), "Android settings khulegi: Rajnix VPN chuno, Always-on aur Block connections without VPN ON karo. VPN toote to internet ruk jayega, IP leak nahi hoga.", openVpnSettings)''')

# --- Speed test: download ke saath upload bhi ---
sub(J + 'ui/V2.kt', '''                        val secs = (System.currentTimeMillis() - start).coerceAtLeast(1) / 1000.0
                        String.format("%.1f Mbps", total * 8 / secs / 1_000_000)''',
    '''                        val secs = (System.currentTimeMillis() - start).coerceAtLeast(1) / 1000.0
                        val down = total * 8 / secs / 1_000_000
                        val up = try {
                            val uc = URL("https://speed.cloudflare.com/__up").openConnection() as HttpURLConnection
                            uc.requestMethod = "POST"; uc.doOutput = true
                            uc.connectTimeout = 15000; uc.readTimeout = 30000
                            val payload = ByteArray(2_000_000)
                            val us = System.currentTimeMillis()
                            uc.outputStream.use { it.write(payload) }
                            uc.responseCode
                            val usecs = (System.currentTimeMillis() - us).coerceAtLeast(1) / 1000.0
                            uc.disconnect()
                            payload.size * 8 / usecs / 1_000_000
                        } catch (e: Exception) { 0.0 }
                        if (up > 0) String.format("⬇ %.1f  ⬆ %.1f Mbps", down, up) else String.format("%.1f Mbps", down)''')

# --- V4 UI file: session stats, fastest quick connect, recent servers ---
V4_KT = '''
package com.yourvpn.app.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.yourvpn.app.Kind
import com.yourvpn.app.Phase
import com.yourvpn.app.Prefs
import com.yourvpn.app.Server
import com.yourvpn.app.Source
import com.yourvpn.app.VpnUi
import com.yourvpn.app.bytesText

// v4: home par session stats, fastest quick connect aur recent servers
@Composable
fun V4HomeCards(st: VpnUi, servers: List<Server>, onQuick: (Server) -> Unit) {
    // Connected ho to session ki jaankari
    if (st.phase == Phase.ON) {
        val s = st.server
        if (s != null) {
            Spacer(Modifier.height(12.dp))
            Slab(Modifier.fillMaxWidth(), border = C.green2.copy(alpha = .45f)) {
                Column(Modifier.fillMaxWidth().padding(14.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Ico(I.SHIELD, C.green2, 20.dp)
                        Spacer(Modifier.width(10.dp))
                        Text("Session chal raha hai", color = C.ink, fontSize = 15.sp, fontWeight = FontWeight.Black)
                        Spacer(Modifier.weight(1f))
                        Pill(if (s.kind == Kind.WIREGUARD) "WireGuard" else "OpenVPN", C.green2)
                    }
                    Spacer(Modifier.height(8.dp))
                    Text(
                        listOfNotNull(
                            s.country,
                            s.name.takeIf { s.source != Source.WARP },
                            if (s.ping > 0) "${s.ping} ms ping" else null,
                        ).joinToString("  ·  "),
                        color = C.mute, fontSize = 12.5.sp, fontWeight = FontWeight.SemiBold,
                        maxLines = 1, overflow = TextOverflow.Ellipsis,
                    )
                    Spacer(Modifier.height(4.dp))
                    Text(
                        "Total data ${bytesText(st.rx + st.tx)}  ·  ⬇ ${bytesText(st.rx)}  ·  ⬆ ${bytesText(st.tx)}",
                        color = C.ink2, fontSize = 12.5.sp, fontWeight = FontWeight.Bold,
                    )
                    if (st.ip.isNotEmpty()) {
                        Spacer(Modifier.height(4.dp))
                        Text(
                            "IP ${st.ip}" + if (st.ipWhere.isNotEmpty()) "  ·  ${st.ipWhere}" else "",
                            color = C.mute, fontSize = 12.sp, fontWeight = FontWeight.SemiBold,
                            maxLines = 1, overflow = TextOverflow.Ellipsis,
                        )
                    }
                }
            }
        }
    }

    // Band ho to ek tap me sabse tez server
    if (st.phase == Phase.OFF || st.phase == Phase.ERROR) {
        val fastest = servers.filter { it.source == Source.VPNGATE && !Prefs.isDead(it.id) }.maxByOrNull { it.score }
            ?: servers.firstOrNull { it.source == Source.WARP }
        if (fastest != null) {
            Spacer(Modifier.height(12.dp))
            Slab(Modifier.fillMaxWidth(), border = C.gold2.copy(alpha = .55f), onClick = { onQuick(fastest) }) {
                Row(Modifier.fillMaxWidth().padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                    Ico(I.BOLT, C.gold2, 22.dp)
                    Spacer(Modifier.width(12.dp))
                    Column(Modifier.weight(1f)) {
                        Text("⚡ Fastest server se connect", color = C.ink, fontSize = 15.sp, fontWeight = FontWeight.Black)
                        Text(
                            listOfNotNull(
                                fastest.country,
                                fastest.name.takeIf { fastest.source != Source.WARP },
                                if (fastest.ping > 0) "${fastest.ping} ms" else null,
                            ).joinToString("  ·  "),
                            color = C.mute, fontSize = 12.sp, fontWeight = FontWeight.SemiBold,
                            maxLines = 1, overflow = TextOverflow.Ellipsis,
                        )
                    }
                    Text("Connect", color = C.gold2, fontWeight = FontWeight.Black, fontSize = 13.sp)
                }
            }
        }
    }

    // Haal me use kiye server
    val recent = Prefs.recent.mapNotNull { id -> servers.firstOrNull { it.id == id } }.take(4)
    if (recent.isNotEmpty()) {
        Spacer(Modifier.height(14.dp))
        Row(verticalAlignment = Alignment.CenterVertically) {
            Ico(I.CLOCK, C.mute, 15.dp)
            Spacer(Modifier.width(6.dp))
            Text("Recent servers", color = C.ink2, fontSize = 13.sp, fontWeight = FontWeight.Black)
        }
        Spacer(Modifier.height(8.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            recent.forEach { q ->
                Slab(Modifier.weight(1f), radius = 16.dp, depth = 5.dp, onClick = { onQuick(q) }) {
                    Column(Modifier.fillMaxWidth().padding(vertical = 10.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                        ServerFlag(q, 34.dp)
                        Spacer(Modifier.height(5.dp))
                        Text(
                            if (q.source == Source.WARP) "WARP" else q.cc.ifEmpty { q.country.take(2).uppercase() },
                            color = C.ink, fontSize = 12.5.sp, fontWeight = FontWeight.Black, maxLines = 1,
                        )
                        if (q.ping > 0) Text("${q.ping} ms", color = C.mute, fontSize = 10.5.sp, fontWeight = FontWeight.Bold)
                    }
                }
            }
            repeat(4 - recent.size) { Spacer(Modifier.weight(1f)) }
        }
    }
}
'''
write(J + 'ui/V4.kt', V4_KT)
print('Rajnix VPN v4 ready')
