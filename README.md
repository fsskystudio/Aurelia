# Aurelia · 安卓版

Aurelia 是一款移动端优先的 AI 陪伴小窝：聊天、房间养成、朋友圈／秘密日记／记忆、BYOK 大模型接口，全部离线可用（不填 Key 也能玩内置的离线智能演示模式）。

- 应用名：**Aurelia**
- 包名：`com.fsskystudio.aurelia`
- 默认角色名：**Lumi**（可在「设置 → 关于你们」里改名，房间 / 聊天 / 朋友圈 / 日记 / 记忆 / AI 提示词实时跟着变）
- 技术栈：Capacitor 6 + 单页 Web 应用（`www/`）+ GitHub Actions 云端编译

## 特性

- **纯移动端单列界面 + 底部 4 Tab**：聊天 / 房间 / 动态 / 设置（动态内分段切换 朋友圈・秘密日记・记忆）。
- **安全区适配**：`viewport-fit=cover` + `env(safe-area-inset-top/bottom)`，状态栏与手势导航条不会遮挡顶栏和底部 Tab。
- **键盘适配**：`interactive-widget=resizes-content` + Manifest `adjustResize`，弹出键盘时聊天输入框始终在键盘上方。
- **原生手感**：`overscroll-behavior: none`、无点击高亮、输入框 16px 字号防缩放、Android 物理返回键（非聊天页返回聊天页，聊天页再按退出）。
- **磨砂玻璃 UI**：5 款鲸色主题（星紫 / 瞳紫 / 鳍蓝 / 珊瑚 / 薄荷）+ 浅色 / 深色模式。
- **房间养成**：投喂 / 礼物 / 衣橱 / 戳一戳 / 精力・饱食・亲近三条状态条 / 今日时间线。
- **朋友圈 / 秘密日记 / 记忆**：预置内容 + 投喂、聊天、换装、好感阈值动态生成；点赞、评论她会回复。
- **BYOK 真实模型**：DeepSeek / 硅基流动 / OpenAI / 自定义 Base URL，允许 HTTP 自建接口（`usesCleartextTraffic="true"` + `allowMixedContent`）；Key 只保存在本机 localStorage（键 `aurelia_state_v1`）。

## 目录结构

```
.
├── capacitor.config.json          # appId / appName / webDir / allowMixedContent
├── package.json                   # @capacitor/core · cli · android · app（6.x）
├── www/                           # 单页 Web 应用（Capacitor webDir）
│   ├── index.html
│   └── assets/embed/*.webp        # 头像 / 房间（白天・夜晚）/ 表情贴纸
├── res/                           # 预生成的原生资源（由 patch_android.py 拷入 android/）
│   ├── mipmap-*/ic_launcher*.png  # 5 档密度启动图标（方形 / 圆形 / 自适应前景）
│   └── drawable*/splash.png       # 启动画面（竖屏・横屏・默认）
├── scripts/patch_android.py       # CI 中修正 Manifest / 版本号 / 图标 / 字符串
├── tools/gen_icons.py             # 图标与启动图生成脚本（Pillow，本地按需运行）
└── .github/
    ├── actions/build-apk/action.yml
    └── workflows/build-android.yml
```

## 云端构建（GitHub Actions）

推送到 `main` 或手动触发 **Actions → Build Android APK → Run workflow** 即可：

1. Node 20 + Java 17（Temurin）
2. `npm install` → `npx cap add android` → `npx cap sync android`
3. `python3 scripts/patch_android.py`（拷入图标与启动图、写入 `usesCleartextTraffic="true"`、`INTERNET` 权限、`windowSoftInputMode="adjustResize"`、版本号 `1.0.0`）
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

## 重新生成图标 / 启动图

```bash
pip install pillow
python3 tools/gen_icons.py
```

图标从 `www/assets/embed/avatar.webp` 生成：星紫渐变底 + 白色圆环 + 圆形头像；自适应图标前景为 108dp 画布、主体落在 66dp 安全区内，背景色 `#C9B4FF`。

## 版本号

当前版本 `1.0.0`（`versionCode 1`）。发新版时同时修改：

- `package.json` 的 `version`
- `scripts/patch_android.py` 的 `VERSION_NAME` / `VERSION_CODE`
- `.github/actions/build-apk/action.yml` 与 `.github/workflows/build-android.yml` 中的 APK 文件名（`Aurelia-<版本>-android.apk`）
