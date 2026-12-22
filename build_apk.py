# -*- coding: utf-8 -*-
"""时简便签（Android）手工构建脚本：aapt2 + javac + d8 + zipalign + apksigner。

用法：
    set ANDROID_HOME=P:\\02_开发工具\\Android模拟器\\sdk
    python build_apk.py

注意：所有命令都以相对路径 + cwd=ROOT 运行——aapt2 在 Windows 下解析不了含中文的
绝对路径参数（会报“系统找不到指定的文件”），相对路径没事。
"""
import os
import shutil
import subprocess
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(ROOT)
SDK = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT") or os.path.join(WORK, ".android-sdk")
BT = os.path.join(SDK, "build-tools", "34.0.0")
PLATFORM = os.path.join(SDK, "platforms", "android-34", "android.jar")
JAVA_HOME = os.environ.get("JAVA_HOME") or r"C:\Program Files\Java\jdk-24"
JDK_BIN = os.path.join(JAVA_HOME, "bin")
JAVA = os.path.join(JDK_BIN, "java.exe")
JAVAC = os.path.join(JDK_BIN, "javac.exe")
JAR = os.path.join(JDK_BIN, "jar.exe")
KEYTOOL = os.path.join(JDK_BIN, "keytool.exe")
AAPT2 = os.path.join(BT, "aapt2.exe")
AAPT = os.path.join(BT, "aapt.exe")
ZIPALIGN = os.path.join(BT, "zipalign.exe")
D8_JAR = os.path.join(BT, "lib", "d8.jar")
APKSIGNER_JAR = os.path.join(BT, "lib", "apksigner.jar")

BUILD = "build"
DIST = "dist"
GEN = "build/gen"
CLASSES = "build/classes"
DEX = "build/dex"
RES_ZIP = "build/res.zip"
UNSIGNED = "build/unsigned.apk"
CLASSES_JAR = "build/classes.jar"
UNALIGNED = "build/unaligned.apk"
ALIGNED = "build/aligned.apk"
KEYSTORE = "build/debug.keystore"
SIGNED = "build/app-signed.apk"
FINAL = os.path.join(DIST, "shijian-notepad-android-v3.1.apk")


def run(cmd):
    print(">>", " ".join(cmd))
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    out = (r.stdout or "").strip()
    err = (r.stderr or "").strip()
    if out:
        print(out[-2500:])
    if err:
        print("[stderr]", err[-2500:])
    if r.returncode != 0:
        raise SystemExit(f"FAILED ({r.returncode}): {cmd[0]}")


for d in (GEN, CLASSES, DEX, DIST):
    if os.path.isdir(os.path.join(ROOT, d)):
        shutil.rmtree(os.path.join(ROOT, d))
    os.makedirs(os.path.join(ROOT, d), exist_ok=True)

# 1. 编译资源
run([AAPT2, "compile", "--dir", "res", "-o", RES_ZIP])
# 2. 链接资源 + manifest，生成 R.java 与未签名 APK
run([
    AAPT2, "link",
    "-o", UNSIGNED,
    "-I", PLATFORM,
    "--manifest", "AndroidManifest.xml",
    "-R", RES_ZIP,
    "--java", GEN,
    "--auto-add-overlay",
])
# 3. 编译 Java
src_dir = os.path.join(ROOT, "src", "com", "ou66", "shijian")
java_files = sorted(
    os.path.join("src", "com", "ou66", "shijian", name)
    for name in os.listdir(src_dir)
    if name.endswith(".java")
) + [os.path.join(GEN, "com", "ou66", "shijian", "R.java")]
run([JAVAC, "--release", "11", "-encoding", "UTF-8", "-classpath", PLATFORM, "-d", CLASSES] + java_files)
# 4. 打成 jar，交给 d8 转 dex
run([JAR, "cf", CLASSES_JAR, "-C", CLASSES, "."])
run([
    JAVA, "-cp", D8_JAR, "com.android.tools.r8.D8",
    "--release", "--min-api", "23",
    "--lib", PLATFORM,
    "--output", DEX, CLASSES_JAR,
])
# 5. 把 classes.dex 合进 APK
with zipfile.ZipFile(os.path.join(ROOT, UNSIGNED)) as zin, \
        zipfile.ZipFile(os.path.join(ROOT, UNALIGNED), "w") as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        zi = zipfile.ZipInfo(item.filename, date_time=item.date_time)
        zi.compress_type = item.compress_type
        zi.external_attr = item.external_attr
        zout.writestr(zi, data)
    with open(os.path.join(ROOT, DEX, "classes.dex"), "rb") as f:
        dex_data = f.read()
    zi = zipfile.ZipInfo("classes.dex", date_time=(2026, 1, 1, 0, 0, 0))
    zi.compress_type = zipfile.ZIP_DEFLATED
    zout.writestr(zi, dex_data)
# 6. 对齐
run([ZIPALIGN, "-f", "4", UNALIGNED, ALIGNED])
# 7. 生成调试签名证书（没有就建一个）
if not os.path.exists(os.path.join(ROOT, KEYSTORE)):
    run([
        KEYTOOL, "-genkeypair", "-keystore", KEYSTORE,
        "-alias", "shijian", "-storepass", "shijian123", "-keypass", "shijian123",
        "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
        "-dname", "CN=Shijian Notepad, OU=Personal, O=Shijian, C=CN",
    ])
# 8. 签名
run([
    JAVA, "-jar", APKSIGNER_JAR, "sign",
    "--ks", KEYSTORE,
    "--ks-pass", "pass:shijian123",
    "--key-pass", "pass:shijian123",
    "--out", SIGNED,
    ALIGNED,
])
# 9. 校验
run([JAVA, "-jar", APKSIGNER_JAR, "verify", "--verbose", SIGNED])
run([AAPT, "dump", "badging", SIGNED])

shutil.copyfile(os.path.join(ROOT, SIGNED), os.path.join(ROOT, FINAL))
print("APK:", os.path.join(ROOT, FINAL), os.path.getsize(os.path.join(ROOT, FINAL)), "bytes")