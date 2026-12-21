# Aurelia · 安卓版

Aurelia 是一款移动端优先的 **官方多角色 AI 陪伴平台**：聊天、房间养成、朋友圈／秘密日记／记忆、BYOK 大模型接口，全部离线可用（不填 Key 也能玩内置的离线智能演示模式）。

- 应用名：**Aurelia**
- 包名：`com.fsskystudio.aurelia`
- 官方角色阵容：加载自 `www/characters/`（数据与逻辑分离）
  - 已上线（playable）：**狸哩**（`id: "lili"`，首位官方角色）
  - 即将上线（coming soon）：雪见、星野（角色大厅里的预览卡）
- 默认角色名：**狸哩**（可在「设置 → 关于你们」里改本机昵称，房间 / 聊天 / 朋友圈 / 日记 / 记忆 / AI 提示词实时跟着变）
- 使用方式：玩家只从 **角色大厅** 选择官方角色，并可在「设置 → AI 接口」填入自己的 API Key；角色卡由开发者（Ryne）统一在 `www/characters/` 上架，App 内不提供用户自建角色 / 上传图片 / 导入角色卡入口。
- 技术栈：Capacitor 6 + 单页 Web 应用（`www/`）+ GitHub Actions 云端编译

## 特性

- **官方角色大厅（官方角色阵容 roster）**：底部「角色」Tab 展示官方角色阵容（已上线角色 + 「即将上线」预览卡），顶部还有一条角色切换栏；切换角色后聊天、房间、状态、朋友圈、日记、记忆、主题色全部即时切换。
- **多角色独立进度**：每个官方角色在 `localStorage` 中拥有独立的 `messages / moments / diary / timeline / energy / satiety / affinity / outfit / stats`，互不串数据。
- **角色即数据**：`www/characters/lili.js` 只是预置的官方角色卡之一（头像、房间图、贴纸、System Prompt、开场白、喜欢的食物、预设朋友圈/日记等都在角色卡里）；App 逻辑不写死任何角色。没有房间背景图的角色会自动显示磨砂渐变房间卡 + 角色头像。
- **纯移动端单列界面 + 底部 5 Tab**：聊天 / 房间 / 角色 / 动态 / 设置（动态内分段切换 朋友圈・秘密日记・记忆）。
- **安全区适配**：`viewport-fit=cover` + `env(safe-area-inset-top/bottom)`，状态栏与手势导航条不会遮挡顶栏和底部 Tab。
- **键盘适配**：`interactive-widget=resizes-content` + Manifest `adjustResize`，弹出键盘时聊天输入框始终在键盘上方。
- **原生手感**：`overscroll-behavior: none`、无点击高亮、输入框 16px 字号防缩放、Android 物理返回键（非聊天页返回聊天页，聊天页再按退出）。
- **磨砂玻璃 UI**：5 款狸色主题（星紫 / 瞳紫 / 鳍蓝 / 珊瑚 / 薄荷）+ 浅色 / 深色模式；每个角色卡还可以带自己的 `accentColor` 作为默认主题色。
- **房间养成**：投喂 / 礼物 / 衣橱 / 戳一戳 / 精力・饱食・亲近三条状态条 / 今日时间线；对食物的喜好由角色卡的 `favoriteFoods` / `dislikedFoods` 驱动。
- **朋友圈 / 秘密日记 / 记忆**：预置内容（`presetMoments` / `presetDiary`）+ 投喂、聊天、换装、好感阈值动态生成；点赞、评论她会回复。
- **BYOK 真实模型**：DeepSeek / 硅基流动 / OpenAI / 自定义 Base URL（所有角色共用一份 API 设置），允许 HTTP 自建接口（`usesCleartextTraffic="true"` + `allowMixedContent`）；Key 只保存在本机 `localStorage`（键 `aurelia_state_v1`）。
- **旧数据自动迁移**：旧版单角色存档（默认名 `Lumi`）首次启动新版会自动升级为多角色结构并立即显示官方角色 **狸哩**；旧聊天/动态/日记/API Key/主题色保留。

## 官方角色卡（CharacterCard）

每张角色卡是一个纯数据对象，由 `www/characters/registry.js` 注册：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 唯一 ID（如 `"lili"`），同时用作本机进度存档的 key |
| `name` | string | 角色名（如 **狸哩**） |
| `title` | string | 一句话称号（角色大厅 / 房间展示） |
| `tags` | string[] | 角色标签（如 `["外柔内刚", "嘴硬心软"]`） |
| `accentColor` | string | 默认主题色 `#RRGGBB`（切换角色时全局主题跟着变） |
| `avatar` | string | 头像路径或 data URL（留空则由名字首字自动生成渐变头像） |
| `roomDayImg` | string | 白天房间背景图路径（可留空 → 磨砂渐变房间卡 + 头像） |
| `roomSleepImg` | string | 夜晚/睡衣房间背景图路径（可留空） |
| `stickers` | `{ happy, pout }` | 表情贴纸图路径（可留空 → 显示 emoji 贴纸） |
| `systemPrompt` | string | 角色设定 / System Prompt 核心人设（AI 对话由平台自动拼接状态与输出规则） |
| `greeting` | string | 开场白（`\n` 分行，会成为初始聊天气泡） |
| `favoriteFoods` | string[] | 喜欢的食物 / 礼物关键词（命中时投喂加成、回复与标注不同） |
| `dislikedFoods` | string[] | 不喜欢的食物关键词（命中时扣好感并鼓脸） |
| `presetMoments` | object[] | 预置朋友圈（`time` / `tsAgoHours` / `text` / `img` / `likes` / `comments`） |
| `presetDiary` | object[] | 预置秘密日记（`dateAgo` / `mood` / `title` / `text`） |

可选字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `status` | `"playable"` \| `"coming_soon"` | 省略即 `playable`；`coming_soon` 显示为角色大厅里的「即将上线」预览卡 |
| `tagline` | string | 一段更完整的角色简介（角色大厅 / 记忆页展示） |
| `teaser` | string | `coming_soon` 预览卡上的一句话预告 |
| `personality` | `"gentle"` \| `"tsundere"` \| `"energetic"` \| `"cool"` | 离线演示模式的语气预设：温柔照顾 / 傲娇毒舌 / 元气活泼 / 高冷御姐 |
| `presetTimeline` | object[] | 预置今日时间线（`icon` / `time` / `text`） |
| `itemReplies` | object | 按物品 id 覆盖默认投喂/礼物回复（`name` / `emoji` / `lines` / `sticker` / `timeline` / `momentText` / `diary`） |
| `interactions` | object | 可选的角色专属交互台词（`poke` / `outfit`，狸哩的鲸鱼少女口癖放在这里） |
| `initialStats` | object | 初始 `energy` / `satiety` / `affinity`（默认 76 / 58 / 36） |

### 新增一位官方角色（只需加一个文件）

1. 在 `www/characters/` 下新建 `<id>.js`，调用注册 API：

```js
// www/characters/yuki.js
window.AureliaCharacters.register({
  id: 'yuki',
  name: '雪见',
  title: '清冷系雪之少女',
  tags: ['高冷御姐', '外冷内热'],
  accentColor: '#5D8BF4',
  avatar: 'assets/embed/character-yuki.svg',
  roomDayImg: '',            // 留空 → 自动磨砂渐变房间卡
  roomSleepImg: '',
  stickers: {},
  greeting: '……下雪了。进来坐吧。',
  systemPrompt: '清冷理性、话不多但很可靠的雪之少女。外冷内热，关心都放在行动里。',
  favoriteFoods: ['热茶'],
  dislikedFoods: ['辣椒'],
  personality: 'cool',
  presetMoments: [
    { time: '今天 09:20', tsAgoHours: 4, text: '初雪。窗台积了薄薄一层。', img: null, likes: 12, comments: [] }
  ],
  presetDiary: [
    { dateAgo: 0, mood: '❄️ 晴', title: '初雪', text: '今天下雪了。\n\n……不知道会不会有人来敲门。' }
  ]
});
```

2. 在 `www/index.html` 主脚本之前加一行：

```html
<script src="characters/yuki.js"></script>
```

3. 把 `status: 'coming_soon'` 改成 `'playable'`（或直接省略 `status`），重新打包即可。角色大厅、顶部切换栏、独立进度存档、主题色、System Prompt 会自动接入，**不需要改任何 App 逻辑**。

> 以后如果想把角色卡放到服务器下发，把 `characters/registry.js` 的静态注册替换成 `fetch('characters.json')` 后逐个调用 `window.AureliaCharacters.register(card)` 即可，卡片 schema 完全一致。

## 目录结构

```
.
├── capacitor.config.json          # appId / appName / webDir / allowMixedContent
├── package.json                   # @capacitor/core · cli · android · app（6.x）
├── www/                           # 单页 Web 应用（Capacitor webDir）
│   ├── index.html                 # 应用壳 + 平台逻辑（不含任何角色专属数据）
│   ├── characters/
│   │   ├── registry.js            # 官方角色注册表 API
│   │   ├── lili.js                # 官方角色卡：狸哩（playable flagship）
│   │   └── coming-soon.js         # 官方阵容「即将上线」预览卡
│   └── assets/embed/*.webp|svg    # 狸哩的头像/房间/贴纸 + 预览角色头像
├── res/                           # 预生成的原生资源（由 patch_android.py 拷入 android/）
│   ├── mipmap-*/ic_launcher*.png  # 5 档密度启动图标（中性 Aurelia 品牌徽记）
│   └── drawable*/splash.png       # 启动画面（竖屏・横屏・默认）
├── scripts/patch_android.py       # CI 中修正 Manifest / 版本号 / 图标 / 字符串 / 校验官方角色目录
├── tools/gen_icons.py             # 中性品牌图标与启动图生成脚本（Pillow，本地按需运行）
├── tools/verify_quickjs.py        # QuickJS 自动化校验（角色大厅/切换/独立进度/旧数据迁移）
└── .github/
    ├── actions/build-apk/action.yml
    └── workflows/build-android.yml
```

## 云端构建（GitHub Actions）

推送到 `main` 或手动触发 **Actions → Build Android APK → Run workflow** 即可：

1. Node 20 + Java 17（Temurin）
2. `npm install` → `npx cap add android` → `npx cap sync android`
3. `python3 scripts/patch_android.py`（拷入图标与启动图、写入 `usesCleartextTraffic="true"`、`INTERNET` 权限、`windowSoftInputMode="adjustResize"`、版本号 `1.0.0`，并校验 `assets/public/characters/` 官方角色文件）
4. `cd android && ./gradlew assembleDebug`
5. 产物：`out/Aurelia-1.0.0-android.apk`，作为 Actions artifact **Aurelia-1.0.0-android** 上传。

## 本地构建

需要 Node 20、Java 17 与 Android SDK（`ANDROID_HOME`）。

```bash
npm install
npx cap add android
npx cap sync android
python3 scripts/patch_android.py
cd android && chmod +x gradlew && ./gradlew assembleDebug
# -> android/app/build/outputs/apk/debug/app-debug.apk
```

## 校验（QuickJS）

```bash
python3 tools/verify_quickjs.py
```

脚本会用 QuickJS 加载 `www/characters/*.js` 与 `www/index.html` 内联脚本（配合轻量 DOM stub），检查官方角色大厅、角色切换、多角色独立聊天/投喂/朋友圈/日记、旧版 `Lumi` 存档迁移、以及 App 逻辑不含狸哩专属硬编码数据，要求 0 errors。

## 重新生成图标 / 启动图

```bash
pip install pillow
python3 tools/gen_icons.py
```

图标与启动图使用**中性的 Aurelia 品牌徽记**（紫色渐变 + 白色圆环 + 星芒，不再使用单个角色头像），品牌保持通用，不绑定任何角色。

## 版本号

当前版本 `1.0.0`（`versionCode 1`）。发新版时同时修改：

- `package.json` 的 `version`
- `scripts/patch_android.py` 的 `VERSION_NAME` / `VERSION_CODE`
- `.github/actions/build-apk/action.yml` 与 `.github/workflows/build-android.yml` 中的 APK 文件名（`Aurelia-<版本>-android.apk`）
