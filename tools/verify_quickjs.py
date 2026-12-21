#!/usr/bin/env python3
"""QuickJS verification for Aurelia's official multi-character roster app.

Loads www/characters/*.js + the inline app script from www/index.html into
QuickJS with a small DOM stub, then checks:
  - official roster loads (狸哩 playable + coming-soon previews)
  - switching official characters updates header/chat/room/moments/diary/theme
  - adding a character = registering one more official card (no app code change)
  - each character keeps independent chat/feed/moments/diary progress
  - old single-character localStorage (name "Lumi") migrates to official 狸哩
  - no JS errors / syntax errors (0 errors)

Run: python3 tools/verify_quickjs.py
"""
import json
import pathlib
import re
import sys

try:
    import quickjs
except Exception as exc:  # pragma: no cover
    print('quickjs python module not available:', exc)
    sys.exit(2)

ROOT = pathlib.Path(__file__).resolve().parent.parent
WWW = ROOT / 'www'

DOM_STUB = r"""
(function(){
  var elements = {};
  function mkStyle(){
    var specs = {};
    return {
      _specs: specs,
      setProperty: function(k, v){ specs[k] = String(v); },
      getPropertyValue: function(k){ return specs[k] || ''; }
    };
  }
  function ClassList(){
    this.set = {};
  }
  ClassList.prototype.add = function(c){ this.set[c] = true; };
  ClassList.prototype.remove = function(c){ delete this.set[c]; };
  ClassList.prototype.contains = function(c){ return !!this.set[c]; };
  ClassList.prototype.toggle = function(c, force){
    if (force === undefined) { if (this.set[c]) delete this.set[c]; else this.set[c] = true; }
    else if (force) this.set[c] = true; else delete this.set[c];
    return !!this.set[c];
  };
  function Element(id){
    this.id = id || '';
    this._innerHTML = '';
    this.textContent = '';
    this.value = '';
    this.type = '';
    this.dataset = {};
    this.style = mkStyle();
    this.classList = new ClassList();
    this.children = [];
    this.parentNode = null;
    this.attrs = {};
    this.scrollTop = 0;
    this.scrollHeight = 100;
    this.offsetParent = {};
    this.tagName = '';
  }
  Object.defineProperty(Element.prototype, 'innerHTML', {
    get: function(){ return this._innerHTML; },
    set: function(v){ this._innerHTML = String(v); }
  });
  Element.prototype.appendChild = function(n){ n.parentNode = this; this.children.push(n); return n; };
  Element.prototype.removeChild = function(n){ var i = this.children.indexOf(n); if (i >= 0) this.children.splice(i, 1); n.parentNode = null; return n; };
  Element.prototype.querySelector = function(){ return null; };
  Element.prototype.querySelectorAll = function(){ return []; };
  Element.prototype.setAttribute = function(k, v){ this.attrs[k] = String(v); };
  Element.prototype.getAttribute = function(k){ return this.attrs[k] !== undefined ? this.attrs[k] : null; };
  Element.prototype.closest = function(){ return null; };
  Element.prototype.addEventListener = function(){};
  Element.prototype.focus = function(){};
  Element.prototype.blur = function(){};
  Element.prototype.scrollIntoView = function(){};
  function getEl(id){ if (!elements[id]) elements[id] = new Element(id); return elements[id]; }
  ['toast','charBar','charScroll','chatName','chatStatus','outfitPill','moodPill','modePill','chatAvatar','chatList','chatScroll',
   'roomBody','momentsScroll','diaryScroll','memoryScroll','settingsScroll','setName','setUser','setWeather','setBase','setKey',
   'setModel','modelList','swatchRow','apiStatus','modeStatus','rosterSummary','profileAvatar','profileName','profileSub',
   'mobileSeg','chatInput','composer'].forEach(getEl);
  var docEl = getEl('__html');
  var meta = new Element('meta');
  var doc = {
    documentElement: docEl,
    body: new Element('body'),
    activeElement: null,
    getElementById: getEl,
    createElement: function(tag){ var e = new Element(''); e.tagName = String(tag || '').toUpperCase(); return e; },
    querySelector: function(sel){ if (sel === 'meta[name="theme-color"]') return meta; return null; },
    querySelectorAll: function(){ return []; },
    addEventListener: function(){}
  };
  var storage = {};
  var localStorage = {
    getItem: function(k){ return Object.prototype.hasOwnProperty.call(storage, k) ? storage[k] : null; },
    setItem: function(k, v){ storage[k] = String(v); },
    removeItem: function(k){ delete storage[k]; }
  };
  var timerId = 0;
  var consoleErrors = [];
  globalThis.window = { addEventListener: function(){}, visualViewport: null, Capacitor: undefined };
  globalThis.document = doc;
  globalThis.localStorage = localStorage;
  globalThis.setTimeout = function(fn){ Promise.resolve().then(fn); return ++timerId; };
  globalThis.clearTimeout = function(){};
  globalThis.requestAnimationFrame = function(fn){ Promise.resolve().then(fn); return ++timerId; };
  globalThis.confirm = function(){ return true; };
  globalThis.fetch = function(){ return Promise.reject(new Error('offline test')); };
  globalThis.AbortController = function(){ this.signal = {}; this.abort = function(){}; };
  globalThis.console = {
    log: function(){},
    warn: function(){},
    error: function(){ consoleErrors.push(Array.prototype.join.call(arguments, ' ')); }
  };
  globalThis.__DOM__ = { elements: elements, storage: storage, meta: meta, docEl: docEl, consoleErrors: consoleErrors };
})();
"""

TEST_CHARACTER = r"""
window.AureliaCharacters.register({
  id: 'testing',
  status: 'playable',
  name: '测试酱',
  title: '测试用官方角色',
  tagline: '元气满满的测试角色，用来验证多角色平台。',
  tags: ['测试', '元气'],
  accentColor: '#2FCB86',
  personality: 'energetic',
  avatar: '',
  systemPrompt: '你是测试酱，一个拿来验证多角色平台的官方角色。',
  greeting: '测试开场白：你终于来啦！',
  favoriteFoods: ['草莓蛋糕'],
  dislikedFoods: ['香菜'],
  presetMoments: [],
  presetDiary: []
});
"""


def read_main_script():
    html = (WWW / 'index.html').read_text(encoding='utf-8')
    blocks = re.findall(r'<script(?:\s+[^>]*)?>(.*?)</script>', html, re.S)
    main = [b for b in blocks if len(b) > 1000]
    assert main, 'inline main script not found in index.html'
    return main[-1], html


def new_ctx(with_test_char=True, with_stub=True, preset_ls=None):
    ctx = quickjs.Context()
    if with_stub:
        ctx.eval(DOM_STUB)
        if preset_ls is not None:
            ctx.eval("localStorage.setItem('aurelia_state_v1', %s);" % json.dumps(json.dumps(preset_ls)))
        for name in ('registry.js', 'lili.js', 'coming-soon.js'):
            ctx.eval((WWW / 'characters' / name).read_text(encoding='utf-8'))
        if with_test_char:
            ctx.eval(TEST_CHARACTER)
        main, _ = read_main_script()
        ctx.eval(main)
        drain(ctx)
    return ctx


def drain(ctx):
    while ctx.execute_pending_job():
        pass


def ev(ctx, expr):
    val = ctx.eval(expr)
    drain(ctx)
    return val


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)
    print('  ok -', msg)


def main():
    print('1) Fresh install / official roster')
    ctx = new_ctx(with_test_char=True)
    roster = json.loads(ev(ctx, "JSON.stringify(window.__AURELIA__.roster().map(function(c){return [c.id,c.status,c.name];}))"))
    print('  roster:', roster)
    check(['lili', 'playable', '狸哩'] in roster, 'official flagship 狸哩 is playable')
    check(any(x[1] == 'coming_soon' for x in roster), 'coming soon preview cards exist')
    check(ev(ctx, "window.__AURELIA__.herName()") == '狸哩', 'fresh install default character is 狸哩')
    check(ev(ctx, "document.getElementById('chatName').textContent") == '狸哩', 'chat header shows 狸哩')
    bar = ev(ctx, "document.getElementById('charBar').innerHTML")
    check('狸哩' in bar and '测试酱' in bar and '雪见' in bar and '角色大厅' in bar, 'character switcher bar populated')
    check('新建角色' not in bar and '导入' not in bar, 'no user character-creation UI in switcher')
    hall = ev(ctx, "document.getElementById('charScroll').innerHTML")
    check('角色大厅' in hall and '即将上线' in hall and '狸哩' in hall, '角色大厅 renders playable + coming soon cards')
    check('新建角色' not in hall and '导入角色' not in hall, '角色大厅 has no DIY/import UI')
    check(ev(ctx, "document.getElementById('rosterSummary').innerHTML").find('已上线') != -1, 'settings roster summary rendered')
    check(json.loads(ev(ctx, "JSON.stringify(__DOM__.consoleErrors)")) == [], 'no console errors during init')

    print('2) Locked preview cannot be selected; official character switches cleanly')
    ev(ctx, "window.__AURELIA__.switchCharacter('yuki')")
    check(ev(ctx, "window.__AURELIA__.activeCard().id") == 'lili', 'coming_soon character is not selectable')
    check('即将上线' in ev(ctx, "document.getElementById('toast').textContent"), 'locked preview shows 即将上线 toast')
    lili_prompt = ev(ctx, "window.__AURELIA__.buildSystemPrompt()")
    check('狸哩' in lili_prompt and '鲸鱼本体' in lili_prompt and 'Aurelia' in lili_prompt, 'system prompt uses 狸哩 official card persona')
    check(ev(ctx, "__DOM__.docEl.style.getPropertyValue('--accent')") == '#9B72FF', 'theme accent follows 狸哩 card accentColor')

    ev(ctx, "window.__AURELIA__.switchCharacter('testing')")
    check(ev(ctx, "window.__AURELIA__.activeCard().id") == 'testing', 'switch to second official playable character')
    check(ev(ctx, "window.__AURELIA__.herName()") == '测试酱', 'herName updates to 测试酱')
    check(ev(ctx, "document.getElementById('chatName').textContent") == '测试酱', 'chat header swaps to 测试酱')
    check(ev(ctx, "__DOM__.docEl.style.getPropertyValue('--accent')") == '#2FCB86', 'theme accent swaps to 测试酱 accentColor')
    room = ev(ctx, "document.getElementById('roomBody').innerHTML")
    check('测试酱' in room and 'room-fallback' in room, 'room shows fallback frosted gradient card with avatar for char without room art')
    check('鲸鱼' not in room, 'room is not leaking 狸哩 hardcoded data')
    moments = ev(ctx, "document.getElementById('momentsScroll').innerHTML")
    check('测试酱' in moments and '鲸鱼玩偶' not in moments, 'moments swap to active character')
    diary = ev(ctx, "document.getElementById('diaryScroll').innerHTML")
    check('测试酱 的秘密日记' in diary, 'diary swaps to active character')
    test_prompt = ev(ctx, "window.__AURELIA__.buildSystemPrompt()")
    check('测试酱' in test_prompt and '鲸鱼本体' not in test_prompt and '狸哩' not in test_prompt, 'system prompt is decoupled from 狸哩')
    check(ev(ctx, "window.__AURELIA__.demoReply('你好').map(function(x){return x.text||''}).join('')").find('你好呀') != -1, 'offline demo reply follows 测试酱 energetic preset')

    print('3) Independent chat / feed / moments / diary per character')
    ev(ctx, "window.__AURELIA__.switchCharacter('lili')")
    l0 = ev(ctx, "window.__AURELIA__.getStore().progress.lili.messages.length")
    t0 = ev(ctx, "window.__AURELIA__.getStore().progress.testing.messages.length")
    ev(ctx, "window.__AURELIA__.sendUser('你好')")
    l1 = ev(ctx, "window.__AURELIA__.getStore().progress.lili.messages.length")
    t1 = ev(ctx, "window.__AURELIA__.getStore().progress.testing.messages.length")
    check(l1 > l0 and t1 == t0, 'chatting with 狸哩 only adds messages to 狸哩 progress')
    lili_chat = ev(ctx, "JSON.stringify(window.__AURELIA__.getStore().progress.lili.messages)")
    check('测试酱' not in lili_chat, 'lili chat has no 测试酱 messages')
    ev(ctx, "window.__AURELIA__.switchCharacter('testing')")
    t_before = ev(ctx, "window.__AURELIA__.getStore().progress.testing.messages.length")
    l_before = ev(ctx, "window.__AURELIA__.getStore().progress.lili.messages.length")
    ev(ctx, "window.__AURELIA__.sendUser('你好')")
    t_after = ev(ctx, "window.__AURELIA__.getStore().progress.testing.messages.length")
    l_after = ev(ctx, "window.__AURELIA__.getStore().progress.lili.messages.length")
    check(t_after > t_before and l_after == l_before, 'chatting with 测试酱 only adds messages to 测试酱 progress')
    test_chat = ev(ctx, "JSON.stringify(window.__AURELIA__.getStore().progress.testing.messages)")
    check('你好呀' in test_chat and '沙发有空位' not in test_chat, '测试酱 chat uses her own offline personality replies')

    print('4) Feed / gift preferences are character-driven')
    check(ev(ctx, "window.__AURELIA__.itemFxFor(window.__AURELIA__.activeCard(), window.__AURELIA__.itemCatalog.find(function(i){return i.id==='cake';})).affinity") == 7, '测试酱 likes 草莓蛋糕 (full affinity)')
    check(ev(ctx, "window.__AURELIA__.itemSubFor(window.__AURELIA__.activeCard(), window.__AURELIA__.itemCatalog.find(function(i){return i.id==='cilantro';})).indexOf('她超讨厌这个') === 0") is True, '测试酱 dislikes 香菜 (danger label)')
    check(ev(ctx, "window.__AURELIA__.itemFxFor(window.__AURELIA__.activeCard(), window.__AURELIA__.itemCatalog.find(function(i){return i.id==='cilantro';})).affinity") == -7, 'disliked food gives negative affinity')
    check(ev(ctx, "window.__AURELIA__.itemFxFor(window.__AURELIA__.activeCard(), window.__AURELIA__.itemCatalog.find(function(i){return i.id==='rice';})).affinity") == 4, 'neutral food lowered for 测试酱')
    check(ev(ctx, "window.__AURELIA__.itemPackFor(window.__AURELIA__.activeCard(), window.__AURELIA__.itemCatalog.find(function(i){return i.id==='cake';})).lines[0]").find('草莓蛋糕') != -1, 'favorite item reply mentions item name')
    ev(ctx, "window.__AURELIA__.doItem(window.__AURELIA__.itemCatalog.find(function(i){return i.id==='flower';}))")
    check(ev(ctx, "window.__AURELIA__.getStore().progress.testing.moments.some(function(m){return m.tag==='flower';})") is True, 'gifting adds moment to active character')
    check(ev(ctx, "window.__AURELIA__.getStore().progress.testing.stats.feedCount") == 1, 'feed count tracked on active character')
    ev(ctx, "window.__AURELIA__.switchCharacter('lili')")
    check(ev(ctx, "window.__AURELIA__.getStore().progress.lili.stats.feedCount") == 0, 'feeding 测试酱 did not change 狸哩 stats')
    check(ev(ctx, "window.__AURELIA__.itemDisplayName(window.__AURELIA__.activeCard(), window.__AURELIA__.itemCatalog.find(function(i){return i.id==='hairpin';}))") == '小鲸鱼发夹', '狸哩 official card keeps her item name override (小鲸鱼发夹)')
    check(ev(ctx, "window.__AURELIA__.itemFxFor(window.__AURELIA__.activeCard(), window.__AURELIA__.itemCatalog.find(function(i){return i.id==='rice';})).affinity") == 6, '狸哩 favorite food full affinity')
    check(ev(ctx, "window.__AURELIA__.itemSubFor(window.__AURELIA__.activeCard(), window.__AURELIA__.itemCatalog.find(function(i){return i.id==='rice';})).indexOf('她很喜欢') !== -1") is True, '狸哩 favorite food marked on item card')
    check(ev(ctx, "window.__AURELIA__.itemFxFor(window.__AURELIA__.activeCard(), window.__AURELIA__.itemCatalog.find(function(i){return i.id==='cilantro';})).affinity") == -7, '狸哩 disliked food negative affinity')
    check(ev(ctx, "window.__AURELIA__.itemPackFor(window.__AURELIA__.activeCard(), window.__AURELIA__.itemCatalog.find(function(i){return i.id==='hairpin';})).lines[0]").find('摸了摸头顶') != -1, '狸哩 custom item reply preserved from card data')

    print('5) Persistence round-trip (reload keeps both characters independently)')
    expected_t = ev(ctx, "window.__AURELIA__.getStore().progress.testing.messages.length")
    stored = ev(ctx, "localStorage.getItem('aurelia_state_v1')")
    ctx2 = new_ctx(with_test_char=True, preset_ls=json.loads(stored))
    check(ev(ctx2, "window.__AURELIA__.herName()") == '狸哩', 'reload restores active character 狸哩')
    check(ev(ctx2, "window.__AURELIA__.getStore().progress.testing.messages.length") == expected_t, 'reload preserves 测试酱 chat independently')
    check(ev(ctx2, "window.__AURELIA__.getStore().progress.testing.stats.feedCount") == 1, 'reload preserves 测试酱 feed stats')

    print('6) Legacy single-character state migration (name "Lumi" -> official 狸哩)')
    legacy = {
        'version': 1, 'name': 'Lumi', 'userName': '阿狸', 'cityWeather': '上海 · 雨', 'energy': 50,
        'satiety': 40, 'affinity': 20, 'outfit': 'sleep', 'theme': 'coral', 'dark': True,
        'api': {'preset': 'deepseek', 'base': 'https://api.deepseek.com/v1', 'key': 'sk-test', 'model': 'deepseek-chat'},
        'stats': {'feedCount': 3, 'chatCount': 5, 'outfitCount': 1, 'pokeCount': 2, 'firstMeet': '2026.12.01'},
        'demo': {'rota': {}},
        'messages': [{'id': 'x', 'from': 'me', 'type': 'text', 'text': '旧消息', 'time': '12:00', 'ts': 1}],
        'moments': [{'id': 'm1', 'author': '{name}', 'time': '昨天', 'ts': 1, 'text': '旧动态', 'img': None, 'likes': 1, 'liked': False, 'comments': []}],
        'diary': [{'id': 'd1', 'date': '2026.12.01', 'mood': '🌤 晴', 'title': '旧日记', 'text': '旧内容', 'tag': None}],
        'timeline': [{'icon': '✨', 'time': '09:00', 'text': '旧时间线'}],
        'ui': {'view': 'settings', 'roomTab': 'gift', 'mobileSeg': 'diary'}
    }
    ctx3 = new_ctx(with_test_char=False, preset_ls=legacy)
    check(ev(ctx3, "window.__AURELIA__.herName()") == '狸哩', 'legacy Lumi state migrates to official 狸哩 immediately')
    check(ev(ctx3, "window.__AURELIA__.getStore().version") == 2, 'legacy state upgraded to version 2')
    check(ev(ctx3, "window.__AURELIA__.getStore().userName") == '阿狸', 'legacy userName preserved')
    check(ev(ctx3, "window.__AURELIA__.getStore().api.key") == 'sk-test', 'legacy API key preserved')
    check(ev(ctx3, "JSON.stringify(window.__AURELIA__.getStore().progress.lili.messages).indexOf('旧消息') !== -1") is True, 'legacy chat preserved')
    check(ev(ctx3, "window.__AURELIA__.getStore().progress.lili.moments[0].text") == '旧动态', 'legacy moments preserved')
    check(ev(ctx3, "window.__AURELIA__.getStore().progress.lili.diary[0].title") == '旧日记', 'legacy diary preserved')
    check(ev(ctx3, "window.__AURELIA__.getStore().progress.lili.energy") == 50, 'legacy stats preserved')
    check(ev(ctx3, "window.__AURELIA__.getStore().progress.lili.outfit") == 'sleep', 'legacy outfit preserved')
    check(ev(ctx3, "window.__AURELIA__.activeAccent()") == '#FF7A66', 'legacy palette theme carried over as progress accentColor')
    check(ev(ctx3, "document.getElementById('rosterSummary').innerHTML").find('已上线') != -1, 'settings view rendered on restored legacy state')
    check(json.loads(ev(ctx3, "JSON.stringify(__DOM__.consoleErrors)")) == [], 'no console errors during migration')
    # legacy custom (non-Lumi) name is preserved as user override
    legacy2 = dict(legacy)
    legacy2['name'] = '我的狸'
    ctx4 = new_ctx(with_test_char=False, preset_ls=legacy2)
    check(ev(ctx4, "window.__AURELIA__.herName()") == '我的狸', 'legacy custom name kept as user override')

    print('7) Static checks on shipped files')
    _, html = read_main_script()
    for forbidden in ('新建角色', '上传头像', '上传房间', '导入角色', '导出角色', 'type="file"', '新建角色'):
        check(forbidden not in html, 'index.html has no user DIY/import UI marker: %s' % forbidden)
    check('<title>Aurelia' in html and '>Aurelia</div>' in html, 'App brand remains Aurelia in title/header')
    check('狸色主题' in html and '鲸色主题' not in html, 'theme label restored to 狸色主题')
    main_js = main_script_only()
    check('鲸鱼' not in main_js and '小鲸鱼' not in main_js and 'Gizmo' not in main_js, 'app logic has no hardcoded 狸哩 persona data (lives in www/characters/lili.js)')
    check('Lumi' not in main_js and main_js.count("=== 'lumi'") == 1, 'legacy Lumi name appears only in the migration check')
    check('狸哩' not in main_js, 'app logic does not hardcode the flagship name 狸哩')
    check((WWW / 'characters' / 'lili.js').is_file() and (WWW / 'characters' / 'registry.js').is_file(), 'official roster files exist under www/characters/')
    lili_src = (WWW / 'characters' / 'lili.js').read_text(encoding='utf-8')
    for field in ('id:', 'name:', 'title:', 'tags:', 'accentColor:', 'avatar:', 'roomDayImg:', 'roomSleepImg:',
                  'stickers:', 'systemPrompt:', 'greeting:', 'favoriteFoods:', 'dislikedFoods:', 'presetMoments:', 'presetDiary:'):
        check(field in lili_src, 'lili.js includes CharacterCard field %s' % field)
    check('狸哩' in lili_src, 'lili.js defines 狸哩')
    check('即将上线' in (WWW / 'characters' / 'coming-soon.js').read_text(encoding='utf-8') or 'coming_soon' in (WWW / 'characters' / 'coming-soon.js').read_text(encoding='utf-8'), 'coming-soon preview cards present')
    print('\nALL QUICKJS CHECKS PASSED (0 errors)')


def main_script_only():
    blocks = re.findall(r'<script(?:\s+[^>]*)?>(.*?)</script>', (WWW / 'index.html').read_text(encoding='utf-8'), re.S)
    return [b for b in blocks if len(b) > 1000][-1]


if __name__ == '__main__':
    try:
        main()
    except AssertionError as exc:
        print('\nFAILED:', exc)
        sys.exit(1)
    except quickjs.JSException as exc:
        print('\nQUICKJS ERROR:', exc)
        sys.exit(1)
