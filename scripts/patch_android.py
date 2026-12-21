#!/usr/bin/env python3
"""Patch the Capacitor-generated android/ project for Aurelia (pure stdlib).

Run after:
    npm install
    npx cap add android
    npx cap sync android

What it does:
  1. Copies the pre-generated launcher icons (res/mipmap-*) and splash screens
     (res/drawable*/splash.png) into android/app/src/main/res/.
  2. Writes the adaptive-icon background colour + anydpi-v26 XML.
  3. AndroidManifest.xml: ensures INTERNET permission, usesCleartextTraffic="true"
     (so self-hosted HTTP API endpoints work) and windowSoftInputMode="adjustResize"
     (so the WebView resizes above the Android keyboard).
  4. android/app/build.gradle: pins namespace/applicationId/versionCode/versionName.
  5. strings.xml: pins app_name / title_activity_main / package_name / custom_url_scheme.
"""
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ANDROID = ROOT / 'android'
APP = ANDROID / 'app'
MAIN = APP / 'src' / 'main'
RES_DST = MAIN / 'res'
RES_SRC = ROOT / 'res'

APP_ID = 'com.fsskystudio.aurelia'
APP_NAME = 'Aurelia'
VERSION_NAME = '1.0.0'
VERSION_CODE = '1'
ICON_BG = '#C9B4FF'
# Official characters live in www/characters/ as data files under the Aurelia brand.
REQUIRED_WEB_FILES = (
    'characters/registry.js',
    'characters/lili.js',
    'characters/coming-soon.js',
)


def die(msg):
    print('patch_android: ERROR: ' + msg, file=sys.stderr)
    sys.exit(1)


def info(msg):
    print('patch_android: ' + msg)


def copy_resources():
    if not RES_SRC.is_dir():
        die('missing pre-generated resource dir: %s' % RES_SRC)
    if not RES_DST.is_dir():
        die('missing Capacitor res dir (did `npx cap add android` run?): %s' % RES_DST)
    copied = 0
    for src_dir in sorted(RES_SRC.iterdir()):
        if not src_dir.is_dir():
            continue
        for f in sorted(src_dir.iterdir()):
            if not f.is_file() or f.suffix.lower() != '.png':
                continue
            dst_dir = RES_DST / src_dir.name
            dst_dir.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, dst_dir / f.name)
            copied += 1
    if copied < 15:
        die('too few resource files copied (%d) - expected mipmap + splash PNGs' % copied)
    info('copied %d icon/splash PNGs into android/app/src/main/res' % copied)


def write_adaptive_icons():
    values = RES_DST / 'values'
    values.mkdir(parents=True, exist_ok=True)
    (values / 'ic_launcher_background.xml').write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<resources>\n'
        '    <color name="ic_launcher_background">%s</color>\n'
        '</resources>\n' % ICON_BG, encoding='utf-8')
    anydpi = RES_DST / 'mipmap-anydpi-v26'
    anydpi.mkdir(parents=True, exist_ok=True)
    adaptive = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@color/ic_launcher_background"/>\n'
        '    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n'
        '</adaptive-icon>\n')
    for name in ('ic_launcher.xml', 'ic_launcher_round.xml'):
        (anydpi / name).write_text(adaptive, encoding='utf-8')
    info('wrote adaptive icon xml + background colour %s' % ICON_BG)


def patch_manifest():
    path = MAIN / 'AndroidManifest.xml'
    if not path.is_file():
        die('AndroidManifest.xml not found: %s' % path)
    text = path.read_text(encoding='utf-8')

    # INTERNET permission
    if 'android.permission.INTERNET' not in text:
        if '</manifest>' not in text:
            die('malformed AndroidManifest.xml (no </manifest>)')
        text = text.replace(
            '</manifest>',
            '    <uses-permission android:name="android.permission.INTERNET" />\n</manifest>')

    # <application ... android:usesCleartextTraffic="true">
    m = re.search(r'<application\b[^>]*>', text)
    if not m:
        die('AndroidManifest.xml has no <application> tag')
    tag = m.group(0)
    if 'usesCleartextTraffic' in tag:
        new_tag = re.sub(r'android:usesCleartextTraffic\s*=\s*"[^"]*"',
                         'android:usesCleartextTraffic="true"', tag)
    else:
        new_tag = tag[:-1].rstrip() + '\n        android:usesCleartextTraffic="true">'
    text = text.replace(tag, new_tag, 1)

    # <activity ... android:windowSoftInputMode="adjustResize">
    m = re.search(r'<activity\b[^>]*>', text)
    if not m:
        die('AndroidManifest.xml has no <activity> tag')
    tag = m.group(0)
    if 'windowSoftInputMode' in tag:
        new_tag = re.sub(r'android:windowSoftInputMode\s*=\s*"[^"]*"',
                         'android:windowSoftInputMode="adjustResize"', tag)
    else:
        new_tag = tag[:-1].rstrip() + '\n            android:windowSoftInputMode="adjustResize">'
    text = text.replace(tag, new_tag, 1)

    if 'android:usesCleartextTraffic="true"' not in text:
        die('failed to inject usesCleartextTraffic')
    if 'android:windowSoftInputMode="adjustResize"' not in text:
        die('failed to inject windowSoftInputMode')
    if 'android.permission.INTERNET' not in text:
        die('failed to inject INTERNET permission')
    path.write_text(text, encoding='utf-8')
    info('patched AndroidManifest.xml (INTERNET + cleartext + adjustResize)')


def sub_required(pattern, repl, text, label):
    new, n = re.subn(pattern, repl, text, count=1)
    if n == 0:
        die('could not find %s in build.gradle' % label)
    return new


def patch_build_gradle():
    path = APP / 'build.gradle'
    if not path.is_file():
        die('android/app/build.gradle not found: %s' % path)
    text = path.read_text(encoding='utf-8')
    text = sub_required(r'namespace\s+["\'][^"\']+["\']', 'namespace "%s"' % APP_ID, text, 'namespace')
    text = sub_required(r'applicationId\s+["\'][^"\']+["\']', 'applicationId "%s"' % APP_ID, text, 'applicationId')
    text = sub_required(r'versionCode\s+\d+', 'versionCode %s' % VERSION_CODE, text, 'versionCode')
    text = sub_required(r'versionName\s+["\'][^"\']+["\']', 'versionName "%s"' % VERSION_NAME, text, 'versionName')
    path.write_text(text, encoding='utf-8')
    info('patched android/app/build.gradle (%s, v%s / code %s)' % (APP_ID, VERSION_NAME, VERSION_CODE))


def patch_strings():
    path = RES_DST / 'values' / 'strings.xml'
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("<?xml version='1.0' encoding='utf-8'?>\n<resources>\n</resources>\n", encoding='utf-8')
    text = path.read_text(encoding='utf-8')
    values = {
        'app_name': APP_NAME,
        'title_activity_main': APP_NAME,
        'package_name': APP_ID,
        'custom_url_scheme': APP_ID,
    }
    for name, value in values.items():
        pat = r'<string name="%s">.*?</string>' % re.escape(name)
        entry = '<string name="%s">%s</string>' % (name, value)
        if re.search(pat, text):
            text = re.sub(pat, entry, text, count=1)
        elif '</resources>' in text:
            text = text.replace('</resources>', '    %s\n</resources>' % entry, 1)
        else:
            die('malformed strings.xml')
    path.write_text(text, encoding='utf-8')
    info('patched strings.xml (app_name = %s)' % APP_NAME)


def verify_web_bundle():
    index = MAIN / 'assets' / 'public' / 'index.html'
    if not index.is_file():
        die('web bundle not synced: %s missing (run `npx cap sync android` first)' % index)
    html = index.read_text(encoding='utf-8', errors='replace')
    if '<title>Aurelia' not in html or '>Aurelia</div>' not in html:
        die('synced web bundle is not branded Aurelia')
    if 'characters/registry.js' not in html:
        die('synced web bundle does not load characters/registry.js')
    web_dir = MAIN / 'assets' / 'public'
    for rel in REQUIRED_WEB_FILES:
        if not (web_dir / rel).is_file():
            die('synced web bundle is missing ' + rel)
    if not (web_dir / 'assets' / 'embed' / 'avatar.webp').is_file():
        die('synced web bundle is missing assets/embed/avatar.webp')
    info('verified synced web bundle (www -> android assets, official roster present)')


def main():
    if not ANDROID.is_dir():
        die('android/ not found in %s (run `npx cap add android` first)' % ROOT)
    copy_resources()
    write_adaptive_icons()
    patch_manifest()
    patch_build_gradle()
    patch_strings()
    verify_web_bundle()
    info('OK - ready for ./gradlew assembleDebug')


if __name__ == '__main__':
    main()
