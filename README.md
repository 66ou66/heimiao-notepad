# 时简便签（Shijian Notepad）

极简黑白灰的 Android 便签：**写完一行按回车，行末右下角自动盖时间**；笔记列表 + 纯文本多行编辑，纯本地、不联网、不申请任何权限。

原生 Java 写的单模块 Android 应用，**没有 AndroidX / Gradle / 任何第三方依赖**，一个 72 KB 的 APK。

<p>
  <img src="docs/screenshots/list.jpg" width="240" alt="笔记列表">
  <img src="docs/screenshots/editor-view.jpg" width="240" alt="笔记详情（非编辑态）">
  <img src="docs/screenshots/editor-edit.jpg" width="240" alt="编辑中">
</p>

## 功能

### 笔记列表
- 顶栏左侧：便签图标 + 分类（全部 / 今天 / 近7天 / 本月，点开切换）+ 当前篇数
- 顶栏右侧：眼睛（一键显示/隐藏列表每行右下角时间）、搜索（实时按标题和正文过滤）、排序
- 排序 5 项：更新时间 新→旧（默认）/ 旧→新、创建时间 新→旧 / 旧→新、标题 A→Z
- 每条：加粗标题（首行）+ 灰色摘要（其余行，最多两行）+ 右下角完整时间 `yyyy-MM-dd HH:mm`
- 右下角白色悬浮「+」：新建笔记

### 笔记编辑页（纯文本多行编辑器）
- 顶栏随是否在编辑正文**直接切换**（无动画）：
  - 非编辑：`← 返回 | 标题 | 眼睛 | 垃圾桶`（新建页无垃圾桶；点返回保存回列表）
  - 编辑中（点正文或弹出键盘）：`← 返回 | 标题 | 撤销 | 重做 | ✓`
- **写完一行按回车**：该行右下角自动显示灰色时间戳（不进入正文，按行存在 `lineTimes` 字段），同时立即保存
- **第一行不写字直接按回车**：首行替换为当天日期 `yyyy-MM-dd` 作为标题，光标落到第二行
- 输入时实时自动保存（0.6s 防抖 + 切后台立即存）；点 ✓ 保存后提示「已保存」并收起键盘回到非编辑态（不退出，点正文继续编辑）
- 编辑中按系统返回：同样保存并收起键盘；非编辑态按返回：保存并回到列表
- 撤销 / 重做基于文本快照；删除弹窗确认
- 保存失败自动写草稿 `draft.json`，下次打开自动恢复

### 数据
- 保存在 App 私有目录 `filesDir/entries.json`，纯本地，不联网、不申请任何权限
- JSON 结构：`[{ text, time, updateTime, lineTimes }]`
  - `time`：创建时间；`updateTime`：最近一次内容变化的时间；`lineTimes`：每行右侧时间戳
- 没有导出/导入（按需未加）；卸载或清除数据会清空记录

## 下载

到 [Releases](../../releases) 页下载最新的 `shijian-notepad-android-v*.apk`，传到手机点开安装（首次需允许「安装未知应用」）。

## 构建

依赖：JDK 17+（本项目用 JDK 24 测试）、Android SDK（`platforms;android-34`、`build-tools;34.0.0`）。**不需要 Android Studio / Gradle**。

```bash
set ANDROID_HOME=P:\02_开发工具\Android模拟器\sdk
set JAVA_HOME=C:\Program Files\Java\jdk-24
python build_apk.py
# 产物：dist/shijian-notepad-android-v3.1.apk
```

脚本流程：`aapt2 compile/link` 资源与 Manifest → `javac --release 11` → `d8` 生成 dex → 合并进 APK → `zipalign` → `apksigner` 自签（首次自动生成 `build/debug.keystore`，alias `shijian`）。

脚本里所有命令都以相对路径 + `cwd=项目根目录` 运行：Windows 下 aapt2 解析不了含中文的绝对路径（会报“系统找不到指定的文件”）。

图标由 `tools/make_icons.py` 生成（白底黑字「简」，黄金分割比例：字高 0.618、圆角 0.236、自适应前景 0.382；需要 Pillow 和系统字体 `msyhbd.ttc`）。

## 目录结构

```
时简便签/
├── AndroidManifest.xml         # 包名 com.ou66.shijian，minSdk 23，targetSdk 34
├── build_apk.py                # 不用 Gradle 的手工构建脚本
├── src/com/ou66/shijian/
│   ├── MainActivity.java       # 笔记列表（分类/搜索/排序/眼睛开关/悬浮+）
│   ├── EditActivity.java       # 编辑页（撤销重做/行末时间戳/实时保存/草稿/顶栏切换）
│   ├── LineTimeEditText.java   # 在 EditText 上叠加每行灰色时间戳
│   ├── EntryStore.java         # entries.json 存储 + 草稿 + 行/标题拆分
│   └── NoteRow.java
├── res/
│   ├── drawable/               # 图标（Vector Drawable）
│   ├── mipmap-*/               # 应用图标（白底黑字「简」，黄金分割排版）
│   └── values/                 # strings / styles（黑白主题）
├── tools/make_icons.py         # 生成图标 PNG
└── docs/screenshots/           # 截图
```

## 许可

[MIT](./LICENSE) © 2026 66ou66
