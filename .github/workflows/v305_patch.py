# MyBox v248 patch (fresh rewrite, external file)
# Base: build231 (Node24 builtin, plugins verified) + list 1-12 + reading fixes
# Reading: GB18030 decode, no detail flash, bottom bar visible, episode theme color
import pathlib, re
root = pathlib.Path('src')
def rep(p, old, new, cnt=1, must=True):
    s = p.read_text(); n = s.count(old)
    if must: assert n == cnt, (str(p), old[:70], n)
    if n: p.write_text(s.replace(old, new, cnt))
    return n
def rd(p): return p.read_text()
def wr(p, s): p.write_text(s)

# APP 自动横竖屏开关: 关掉锁定竖屏
ba = root/'app/src/main/kotlin/com/github/avbox/osc/ui/base/BaseActivity.kt'
rep(ba, """            val configuration = super.getResources().configuration
            return ActivityInfo.SCREEN_ORIENTATION_SENSOR""",
"""            val configuration = super.getResources().configuration
            return if (com.github.avbox.osc.util.KV.get("mybox_auto_rotate", true)) {
                ActivityInfo.SCREEN_ORIENTATION_SENSOR
            } else {
                ActivityInfo.SCREEN_ORIENTATION_PORTRAIT
            }""")
for rel in ['app/src/main/kotlin/com/github/avbox/osc/ui/LivePlayActivity.kt',
            'app/src/main/kotlin/com/github/avbox/osc/ui/DetailActivity.kt']:
    p = root/rel
    s = p.read_text()
    s = s.replace("ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE",
                  "(if (com.github.avbox.osc.util.KV.get(\"mybox_auto_rotate\", true)) ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE else ActivityInfo.SCREEN_ORIENTATION_PORTRAIT)")
    p.write_text(s)

ps = root/'shared/ui/src/jvmSharedMain/kotlin/com/github/avbox/osc/ui/page/PreferenceSettingsPage.kt'
rep(ps, """                    SettingsCard(SettingsCardPosition.LAST) {
                        var osdOn by remember { mutableStateOf(com.github.avbox.osc.util.KV.get("mybox_osd_enabled", true)) }""",
"""                    SettingsCard(SettingsCardPosition.MIDDLE) {
                        var osdOn by remember { mutableStateOf(com.github.avbox.osc.util.KV.get("mybox_osd_enabled", true)) }""")
rep(ps, """                            onCheckedChange = { osdOn = it; com.github.avbox.osc.util.KV.put("mybox_osd_enabled", it) },
                        )
                    }
                }""",
"""                            onCheckedChange = { osdOn = it; com.github.avbox.osc.util.KV.put("mybox_osd_enabled", it) },
                        )
                    }
                    SettingsCard(SettingsCardPosition.LAST) {
                        var autoRotate217 by remember { mutableStateOf(com.github.avbox.osc.util.KV.get("mybox_auto_rotate", true)) }
                        SettingsSwitchRow(
                            title = "APP 自动横竖屏",
                            leadingIconRes = Res.drawable.ic_play_kernel,
                            subtitle = "开着手机转 APP 跟着转，关掉锁定竖屏",
                            checked = autoRotate217,
                            onCheckedChange = { autoRotate217 = it; com.github.avbox.osc.util.KV.put("mybox_auto_rotate", it) },
                        )
                    }
                    SettingsCard(SettingsCardPosition.MIDDLE) {
                        var swipe250 by remember { mutableStateOf(com.github.avbox.osc.util.KV.get("mybox_swipe_episode", false)) }
                        SettingsSwitchRow(
                            title = "滑动切集",
                            leadingIconRes = Res.drawable.ic_play_kernel,
                            subtitle = "播放时左右滑切换上一集/下一集",
                            checked = swipe250,
                            onCheckedChange = { swipe250 = it; com.github.avbox.osc.util.KV.put("mybox_swipe_episode", it) },
                        )
                    }
                    SettingsCard(SettingsCardPosition.MIDDLE) {
                        var rotFull250 by remember { mutableStateOf(com.github.avbox.osc.util.KV.get("mybox_rotate_fullscreen", false)) }
                        SettingsSwitchRow(
                            title = "旋转自动全屏",
                            leadingIconRes = Res.drawable.ic_play_kernel,
                            subtitle = "播放时横屏自动进全屏",
                            checked = rotFull250,
                            onCheckedChange = { rotFull250 = it; com.github.avbox.osc.util.KV.put("mybox_rotate_fullscreen", it) },
                        )
                    }
                    SettingsCard(SettingsCardPosition.MIDDLE) {
                        var bright250 by remember { mutableStateOf(com.github.avbox.osc.util.KV.get("mybox_brightness_memory", true)) }
                        SettingsSwitchRow(
                            title = "亮度记忆",
                            leadingIconRes = Res.drawable.ic_play_kernel,
                            subtitle = "记住上次播放亮度，下次打开恢复",
                            checked = bright250,
                            onCheckedChange = { bright250 = it; com.github.avbox.osc.util.KV.put("mybox_brightness_memory", it) },
                        )
                    }
                    SettingsCard(SettingsCardPosition.LAST) {
                        var speed250 by remember { mutableStateOf(com.github.avbox.osc.util.KV.get("mybox_speed_memory", true)) }
                        SettingsSwitchRow(
                            title = "倍速记忆",
                            leadingIconRes = Res.drawable.ic_play_kernel,
                            subtitle = "记住上次播放倍速，下次打开恢复",
                            checked = speed250,
                            onCheckedChange = { speed250 = it; com.github.avbox.osc.util.KV.put("mybox_speed_memory", it) },
                        )
                    }
                }""")


# 点书直接跳: bookDirect extra, 详情加载完自动点第一章同页进阅读/播放
jump = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/Jump.kt'
rep(jump, "fun Context.jumpToDetail(id: String?, sourceKey: String?, title: String?, picture: String?, collect: Boolean = false, direct: Boolean = false) {",
          "fun Context.jumpToDetail(id: String?, sourceKey: String?, title: String?, picture: String?, collect: Boolean = false, direct: Boolean = false, bookDirect: Boolean = false) {")
rep(jump, '    bundle.putBoolean("collect", collect)',
          '    bundle.putBoolean("collect", collect)\n    bundle.putBoolean("bookDirect", bookDirect)')

vc = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/VodCardAction.kt'
rep(vc, """        is VodCardTarget.Detail -> jumpToDetail(
            target.video.id,
            target.video.sourceKey,
            target.video.name,
            target.video.pic,
        )""",
"""        is VodCardTarget.Detail -> {
            val bean217 = ApiConfig.get().getSource(target.video.sourceKey)
            val text217 = ((bean217?.name ?: "") + " " + (bean217?.key ?: "") + " " +
                (bean217?.api ?: "")).lowercase()
            val book217 = listOf(
                "阅读", "书源", "小说", "legado", "book", "多聚阅听", "番茄小说",
                "127.0.0.1:2595", "127.0.0.1:2611", "127.0.0.1:13100",
            ).any { text217.contains(it) }
            jumpToDetail(
                target.video.id,
                target.video.sourceKey,
                target.video.name,
                target.video.pic,
                bookDirect = book217,
            )
        }""")

da = root/'app/src/main/kotlin/com/github/avbox/osc/ui/DetailActivity.kt'
rep(da, """                    if (dramaDirect) {
                        vm.onEpisodeClick(info.playIndex.coerceIn(0, list.size - 1))
                        kotlinx.coroutines.delay(300)
                        vm.onFullScreenToggleRequested(true, playbackFacts())
                    }""",
"""                    if (dramaDirect) {
                        vm.onEpisodeClick(info.playIndex.coerceIn(0, list.size - 1))
                        kotlinx.coroutines.delay(300)
                        vm.onFullScreenToggleRequested(true, playbackFacts())
                    } else if (intent?.getBooleanExtra("bookDirect", false) == true) {
                        vm.onEpisodeClick(info.playIndex.coerceIn(0, list.size - 1))
                    }""")

# 清坏 node24 残留 + Node DNS 兜底
app = root/'app/src/main/kotlin/com/github/avbox/osc/base/App.kt'
s = app.read_text()
assert 'class App : Application()' in s
if 'node24-arm64' not in s:
    s = s.replace("    override fun onCreate() {\n        super.onCreate()",
"""    override fun onCreate() {
        super.onCreate()
        runCatching {
            val bad217 = java.io.File(filesDir, "bin/node24-arm64")
            if (bad217.exists() && !bad217.isDirectory) bad217.delete()
            if (!bad217.exists()) {
                bad217.mkdirs()
            }
            bad217.setReadOnly()
        }""", 1)
    app.write_text(s)

pm = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/PluginMarket.kt'
s = pm.read_text()
s = s.replace('pb.environment()["HOME"] = context.filesDir.absolutePath',
              'pb.environment()["HOME"] = context.filesDir.absolutePath\n            pb.environment()["NODE_OPTIONS"] = "--dns-result-order=ipv4first"')
s = s.replace('pb63.environment()["HOME"] = context.filesDir.absolutePath',
              'pb63.environment()["HOME"] = context.filesDir.absolutePath\n                    pb63.environment()["NODE_OPTIONS"] = "--dns-result-order=ipv4first"')
pm.write_text(s)



# 章节 id@章名: 走源服务接口取正文, 多候选端点
ws = root/'app/src/main/kotlin/com/github/avbox/osc/ui/WebSourceActivity.kt'
rep(ws, """                } else {
                    text = url
                }""",
"""                } else if (url.contains("@")) {
                    val itemId218 = url.substringBefore("@")
                    val base218 = try {
                        val u218 = java.net.URL(sourceApi67)
                        u218.protocol + "://" + u218.host + if (u218.port > 0) ":" + u218.port else ""
                    } catch (e: Exception) { "http://127.0.0.1:2611" }
                    val cands218 = listOf(
                        base218 + "/api/chapter?item_id=" + itemId218,
                        base218 + "/api/chapter?book_id=&item_id=" + itemId218,
                        base218 + "/api/content?item_id=" + itemId218,
                        base218 + "/chapter?item_id=" + itemId218,
                    )
                    var raw218 = ""
                    for (cand218 in cands218) {
                        try {
                            val c218 = URL(cand218).openConnection() as HttpURLConnection
                            c218.connectTimeout = 8000
                            c218.readTimeout = 8000
                            c218.setRequestProperty("User-Agent", "Mozilla/5.0")
                            if (c218.responseCode in 200..399) {
                                raw218 = c218.inputStream.bufferedReader(Charsets.UTF_8).readText()
                                if (raw218.length > 200) break
                            }
                        } catch (e: Exception) { }
                    }
                    text = try {
                        val o218 = JSONObject(raw218)
                        val ch218 = o218.optJSONObject("chapter") ?: o218.optJSONObject("data") ?: o218
                        val paras218 = ch218.optJSONArray("paragraphs")
                        if (paras218 != null && paras218.length() > 0) {
                            (0 until paras218.length()).joinToString("\\n\\n") { paras218.optString(it) }
                        } else {
                            ch218.optString("content").ifEmpty { ch218.optString("text") }
                                .ifEmpty { o218.optString("content") }.ifEmpty { raw218 }
                        }
                    } catch (e: Exception) { raw218 }
                    if (text.length <= 200) {
                        text = "正文没取到（源接口没返回内容）。\\n\\n已试接口：\\n" + cands218.joinToString("\\n")
                    }
                } else {
                    text = url
                }""")
# 标题去掉 id@
rep(ws, "                    text = name.ifEmpty { bookTitle }",
        "                    text = name.substringAfter(\"@\", name).ifEmpty { bookTitle }")
# 底栏按钮显形: 深底白字加粗
rep(ws, """                        setTextColor(0xFFFFFFFF.toInt())
                        setBackgroundColor(0x00000000)
                        visibility = android.view.View.VISIBLE""",
"""                        setTextColor(0xFFFFFFFF.toInt())
                        setTypeface(null, android.graphics.Typeface.BOLD)
                        setBackgroundColor(0xFF263238.toInt())
                        visibility = android.view.View.VISIBLE""")

# 首页重叠: 分类行加顶部间距, hero 下方留白
hp = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/HomePage.kt'
rep(hp, "                            modifier = Modifier.padding(start = navStart),\n                        )\n                    }\n                    if (rec.state != HomePartitionState.Empty &&",
        "                            modifier = Modifier.padding(start = navStart, top = 12.dp),\n                        )\n                    }\n                    if (rec.state != HomePartitionState.Empty &&")

# 选集重复: 去掉标题行图标, 只留一行标题
de = root/'shared/ui/src/jvmSharedMain/kotlin/com/github/avbox/osc/ui/DetailEpisodes.kt'
rep(de, "            SectionTitleIcon(painterResource(Res.drawable.ic_detail_episodes))\n", "")

ms = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/MainScreen.kt'
s = ms.read_text()
# 1 画面自适应不变形
p = root/'app/src/main/kotlin/com/github/avbox/osc/player/host/RenderMeasure.kt'
s = p.read_text()
old = """            else -> {
                // 默认自适应铺满全屏: 中心裁切填满容器, 不留黑边
                if (videoWidth * h > w * videoHeight) {
                    w = h * videoWidth / videoHeight
                } else {
                    h = w * videoHeight / videoWidth
                }
            }"""
new = """            else -> {
                if (videoWidth * h > w * videoHeight) {
                    h = w * videoHeight / videoWidth
                } else {
                    w = h * videoWidth / videoHeight
                }
            }"""
assert s.count(old) == 1
p.write_text(s.replace(old, new))
# 2 阅读器正文候选接口扩充
p = root/'app/src/main/kotlin/com/github/avbox/osc/ui/WebSourceActivity.kt'
s = p.read_text()
old = """                    val cands218 = listOf(
                        base218 + "/api/chapter?item_id=" + itemId218,
                        base218 + "/api/chapter?book_id=&item_id=" + itemId218,
                        base218 + "/api/content?item_id=" + itemId218,
                        base218 + "/chapter?item_id=" + itemId218,
                    )"""
new = """                    val apiBase220 = sourceApi67.substringBefore("?")
                    val cands218 = listOf(
                        apiBase220 + "?ac=play&id=" + java.net.URLEncoder.encode(url, "UTF-8"),
                        apiBase220 + "?ac=play&id=" + itemId218,
                        base218 + "/api/play?id=" + java.net.URLEncoder.encode(url, "UTF-8"),
                        base218 + "/api/play?item_id=" + itemId218,
                        base218 + "/play?id=" + itemId218,
                        base218 + "/api/chapter/" + itemId218,
                        base218 + "/api/book/chapter?item_id=" + itemId218,
                        base218 + "/api/chapter?item_id=" + itemId218,
                        base218 + "/api/content?item_id=" + itemId218,
                        base218 + "/chapter?item_id=" + itemId218,
                        base218 + "/api/read?item_id=" + itemId218,
                        base218 + "/api/novel/chapter?item_id=" + itemId218,
                        base218 + "/api/chapter/content?item_id=" + itemId218,
                    )"""
assert s.count(old) == 1
s = s.replace(old, new)
# 解析 play 返回 url 字段正文
old = """                            ch218.optString("content").ifEmpty { ch218.optString("text") }
                                .ifEmpty { o218.optString("content") }.ifEmpty { raw218 }"""
new = """                            ch218.optString("content").ifEmpty { ch218.optString("text") }
                                .ifEmpty { o218.optString("content") }
                                .ifEmpty { o218.optString("url").takeIf { it.length > 200 } ?: "" }
                                .ifEmpty { raw218 }"""
assert s.count(old) == 1
s = s.replace(old, new)
p.write_text(s)
# 3 阅读器照参考重做底栏
p = root/'app/src/main/kotlin/com/github/avbox/osc/ui/WebSourceActivity.kt'
s = p.read_text()
old = """                val themes = listOf(
                    0xFFF5EFE0.toInt() to 0xFF333333.toInt(),
                    0xFFFFFFFF.toInt() to 0xFF222222.toInt(),
                    0xFFDCE8D4.toInt() to 0xFF2E3B2E.toInt(),
                    0xFF1A1A1A.toInt() to 0xFFCCCCCC.toInt(),
                )"""
new = """                val themes = listOf(
                    0xFFF5EFE0.toInt() to 0xFF333333.toInt(),
                    0xFFFFFFFF.toInt() to 0xFF222222.toInt(),
                    0xFFE3F0E0.toInt() to 0xFF2E3B2E.toInt(),
                    0xFFF9E3E8.toInt() to 0xFF4A2E35.toInt(),
                    0xFF1E2B1E.toInt() to 0xFFC8D8C8.toInt(),
                    0xFF1A1A6E.toInt() to 0xFFD8D8F0.toInt(),
                    0xFF2A1A3E.toInt() to 0xFFE0D8F0.toInt(),
                    0xFF000000.toInt() to 0xFFCCCCCC.toInt(),
                )
                val themeNames220 = listOf("羊皮纸", "纯白", "护眼绿", "淡粉", "墨绿", "深蓝", "深紫", "纯黑")"""
assert s.count(old) == 1; s = s.replace(old, new)
old = """                    text = name.substringAfter("@", name).ifEmpty { bookTitle }"""
new = """                    text = "\\u2190  " + bookTitle"""
assert s.count(old) == 1; s = s.replace(old, new)
old = """                val barButtons72 = mutableListOf<android.widget.Button>()
                fun barButton(label: String, action: () -> Unit): android.widget.Button {
                    return android.widget.Button(this).apply {
                        text = label
                        textSize = 13f
                        minimumHeight = (56 * resources.displayMetrics.density).toInt()
                        setPadding(0, 0, 0, 0)
                        setTextColor(0xFFFFFFFF.toInt())
                        setTypeface(null, android.graphics.Typeface.BOLD)
                        setBackgroundColor(0xFF263238.toInt())
                        visibility = android.view.View.VISIBLE
                        layoutParams = android.widget.LinearLayout.LayoutParams(0,
                            android.view.ViewGroup.LayoutParams.MATCH_PARENT, 1f)
                        setOnClickListener { action() }
                        barButtons72.add(this)
                    }
                }"""
new = """                val barButtons72 = mutableListOf<android.widget.TextView>()
                fun barButton(icon: String, label: String, action: () -> Unit): android.widget.TextView {
                    return android.widget.TextView(this).apply {
                        text = icon + "\\n" + label
                        textSize = 12f
                        gravity = android.view.Gravity.CENTER
                        setPadding(0, 6, 0, 6)
                        setTextColor(0xFF333333.toInt())
                        visibility = android.view.View.VISIBLE
                        isClickable = true
                        layoutParams = android.widget.LinearLayout.LayoutParams(0,
                            android.view.ViewGroup.LayoutParams.MATCH_PARENT, 1f)
                        setOnClickListener { action() }
                        barButtons72.add(this)
                    }
                }"""
assert s.count(old) == 1; s = s.replace(old, new)
import re
start = s.index('                bar.addView(barButton("朗读")')
end = s.index('                root.addView(titleTv)')
newbar = '''                bar.setBackgroundColor(0xFFF5EFE0.toInt())
                bar.addView(barButton("\\uD83D\\uDD0A", "朗读") {
                    if (ttsPlayer?.isPlaying == true) {
                        ttsPlayer?.pause()
                    } else if (ttsChunks.isNotEmpty() && ttsPos < ttsChunks.size && ttsPlayer != null) {
                        ttsPlayer?.start()
                    } else {
                        ttsChunks = clean.chunked(280)
                        ttsPos = 0
                        Toast.makeText(this, "正在初始化语音引擎\\u2026", Toast.LENGTH_SHORT).show()
                        playTtsChunk()
                    }
                })
                bar.addView(barButton("\\u2630", "目录") { closeReader74(false); showChapterList(bookTitle, chapters, index) })
                bar.addView(barButton("\\uD83D\\uDD16", "书签") {
                    prefs.edit().putInt("bookmark_" + bookTitle, index).apply()
                    Toast.makeText(this, "已摘录本页 \\u00B7 长按\\u201C笔记\\u201D查看全部", Toast.LENGTH_SHORT).show()
                })
                bar.addView(barButton("\\uD83D\\uDCDD", "笔记") {
                    val bm220 = prefs.getInt("bookmark_" + bookTitle, -1)
                    Toast.makeText(this, if (bm220 >= 0) "书签在第 " + (bm220 + 1) + " 章" else "暂无书签，点\\u201C书签\\u201D保存当前进度", Toast.LENGTH_SHORT).show()
                })
                bar.addView(barButton("\\uD83C\\uDFA8", "主题") {
                    AlertDialog.Builder(this).setTitle("主题")
                        .setItems(themeNames220.toTypedArray()) { _, which ->
                            themeIdx = which
                            prefs.edit().putInt("theme", themeIdx).apply()
                            applyTheme()
                        }.show()
                })
                bar.addView(barButton("\\u2699", "设置") {
                    AlertDialog.Builder(this).setTitle("阅读设置 \\u00B7 字号 " + fontSize.toInt())
                        .setItems(arrayOf("字号 \\u2212", "字号 \\uFF0B")) { _, which ->
                            fontSize = if (which == 0) (fontSize - 1f).coerceAtLeast(14f)
                                else (fontSize + 1f).coerceAtMost(28f)
                            tv.textSize = fontSize
                            prefs.edit().putFloat("font", fontSize).apply()
                        }.show()
                })
                val progressRow220 = android.widget.LinearLayout(this).apply {
                    orientation = android.widget.LinearLayout.HORIZONTAL
                    gravity = android.view.Gravity.CENTER_VERTICAL
                    layoutParams = android.widget.LinearLayout.LayoutParams(
                        android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                        (36 * resources.displayMetrics.density).toInt())
                }
                fun progBtn220(label: String, action: () -> Unit): android.widget.TextView {
                    return android.widget.TextView(this).apply {
                        text = label
                        textSize = 13f
                        gravity = android.view.Gravity.CENTER
                        setTextColor(0xFF888888.toInt())
                        isClickable = true
                        layoutParams = android.widget.LinearLayout.LayoutParams(
                            resources.displayMetrics.widthPixels / 3,
                            android.view.ViewGroup.LayoutParams.MATCH_PARENT)
                        setOnClickListener { action() }
                    }
                }
                progressRow220.addView(progBtn220("上一章") {
                    ttsPlayer?.release(); closeReader74(false)
                    if (index > 0) openChapter(bookTitle, chapters, index - 1)
                })
                progressTv.layoutParams = android.widget.LinearLayout.LayoutParams(0,
                    android.view.ViewGroup.LayoutParams.MATCH_PARENT, 2f)
                progressTv.gravity = android.view.Gravity.CENTER
                progressTv.text = (index + 1).toString() + "/" + chapters.size + "章"
                progressRow220.addView(progressTv)
                progressRow220.addView(progBtn220("下一章") {
                    ttsPlayer?.release(); closeReader74(false)
                    if (index < chapters.size - 1) openChapter(bookTitle, chapters, index + 1)
                    else Toast.makeText(this, "已是最后一章", Toast.LENGTH_SHORT).show()
                })
'''
s = s[:start] + newbar + s[end:]
s = s.replace('                root.addView(progressTv)\n', '                root.addView(progressRow220)\n', 1)
s = s.replace('                bar.setBackgroundColor(0xFF263238.toInt())\n                bar.visibility', '                bar.visibility', 1)
old = """                    layoutParams = android.widget.LinearLayout.LayoutParams(
                        android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                        (56 * resources.displayMetrics.density).toInt())"""
new = """                    layoutParams = android.widget.LinearLayout.LayoutParams(
                        android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                        (64 * resources.displayMetrics.density).toInt())"""
assert s.count(old) == 1; s = s.replace(old, new)
# 标题点击返回
old = """                root.addView(titleTv)"""
new = """                titleTv.isClickable = true
                titleTv.setOnClickListener { closeReader74(true) }
                root.addView(titleTv)"""
assert s.count(old) == 1; s = s.replace(old, new)
p.write_text(s)
# 全屏强制横屏，不受自动横竖屏开关影响
for rel in ['app/src/main/kotlin/com/github/avbox/osc/ui/LivePlayActivity.kt',
            'app/src/main/kotlin/com/github/avbox/osc/ui/DetailActivity.kt']:
    p = root/rel; s = p.read_text()
    old = '(if (com.github.avbox.osc.util.KV.get("mybox_auto_rotate", true)) ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE else ActivityInfo.SCREEN_ORIENTATION_PORTRAIT)'
    n = s.count(old)
    s = s.replace(old, 'ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE')
    p.write_text(s); print(rel, n)
# 评分角标只显示数字评分，更新集数不冒充评分
p = root/'shared/ui/src/jvmSharedMain/kotlin/com/github/avbox/osc/ui/components/VodCard.kt'
s = p.read_text()
old = '    return scoreText.takeIf { it.toFloatOrNull() != 0f }'
new = '    val plain221 = scoreText.toFloatOrNull()\n    return if (plain221 != null && plain221 != 0f && plain221 <= 10f) scoreText else null'
assert s.count(old) == 1; p.write_text(s.replace(old, new))
# 首页分类胶囊左边距
p = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/HomePage.kt'
s = p.read_text()
old = 'modifier = Modifier.padding(start = navStart, top = 12.dp),'
new = 'modifier = Modifier.padding(start = if (navStart > 16.dp) navStart else 16.dp, top = 12.dp),'
assert s.count(old) == 1; p.write_text(s.replace(old, new))
# 更新说明
p = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/MainScreen.kt'
s = p.read_text()

def rep2(path, old, new, cnt=1):
    p = pathlib.Path(path); s = p.read_text()
    assert s.count(old) == cnt, (path, old[:60], s.count(old))
    p.write_text(s.replace(old, new))
rep2('src/shared/ui/src/jvmSharedMain/kotlin/com/github/avbox/osc/ui/DetailUiState.kt','    fun onPlay() = Unit\n','    fun onPlay() = Unit\n    fun onDownload() = Unit\n')
h='src/shared/ui/src/jvmSharedMain/kotlin/com/github/avbox/osc/ui/DetailHero.kt'
rep2(h,'onLineClick = host::onFlagClick,','onLineClick = host::onFlagClick, onDownload = host::onDownload,',2)
rep2(h,'    onLineClick: (String) -> Unit,','    onLineClick: (String) -> Unit,\n    onDownload: () -> Unit = {},')
rep2(h,'''                    .clickable {
                        if (hasLines) {
                            lineSheetOpen = true
                        } else {
                            PlatformToast.show(noLineText)
                        }
                    },
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = "\\u2304  \\u7ebf\\u8def",''','''                    .clickable { onDownload() },
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    text = "\\u2b07  \\u4e0b\\u8f7d",''')
rep2('src/app/src/main/kotlin/com/github/avbox/osc/ui/DetailScreen.kt','        override fun onMusic() {','''        override fun onDownload() {
            val info = vm.vodInfo
            val ep = info?.seriesMap?.get(info.playFlag)?.getOrNull(info.playIndex)
            val url = ep?.url.orEmpty()
            if (!url.startsWith("http")) {
                android.widget.Toast.makeText(activity, "这一集需要先播放解析后才能下载", android.widget.Toast.LENGTH_SHORT).show(); return
            }
            val name = ((info?.name ?: "MyBox") + "-" + (ep?.name ?: "")).replace(Regex("[^\\\\w\\\\u4e00-\\\\u9fa5-]"), "_") + ".mp4"
            if (url.contains(".m3u8")) {
                android.widget.Toast.makeText(activity, "开始下载 m3u8 分片…", android.widget.Toast.LENGTH_SHORT).show()
                Thread {
                    try {
                        fun fetch250(u: String): String =
                            java.net.URL(u).openConnection().apply {
                                connectTimeout = 15000; readTimeout = 30000
                                setRequestProperty("User-Agent", "Mozilla/5.0")
                            }.getInputStream().bufferedReader().readText()
                        var playlist = fetch250(url); var baseUrl = url
                        if (playlist.contains("#EXT-X-STREAM-INF")) {
                            val sub = playlist.lines().firstOrNull { it.isNotBlank() && !it.startsWith("#") }
                                ?: throw Exception("no stream")
                            baseUrl = java.net.URL(java.net.URL(url), sub.trim()).toString()
                            playlist = fetch250(baseUrl)
                        }
                        if (playlist.contains("#EXT-X-KEY") && !playlist.contains("METHOD=NONE"))
                            throw Exception("encrypted")
                        val segs = playlist.lines().map { it.trim() }
                            .filter { it.isNotEmpty() && !it.startsWith("#") }
                            .map { java.net.URL(java.net.URL(baseUrl), it).toString() }
                        val dir = java.io.File(activity.getExternalFilesDir(
                            android.os.Environment.DIRECTORY_DOWNLOADS), "MyBox").apply { mkdirs() }
                        val out = java.io.File(dir, name.replace(".mp4", ".ts"))
                        out.outputStream().use { os ->
                            segs.forEach { seg ->
                                java.net.URL(seg).openConnection().apply {
                                    connectTimeout = 15000; readTimeout = 60000
                                    setRequestProperty("User-Agent", "Mozilla/5.0")
                                }.getInputStream().use { it.copyTo(os) }
                            }
                        }
                        activity.runOnUiThread {
                            android.widget.Toast.makeText(activity,
                                "下载完成：" + out.absolutePath, android.widget.Toast.LENGTH_LONG).show()
                        }
                    } catch (e: Exception) {
                        activity.runOnUiThread {
                            android.widget.Toast.makeText(activity,
                                if (e.message == "encrypted") "这一集是加密分片，下载不了"
                                else "m3u8 下载失败：" + (e.message ?: ""),
                                android.widget.Toast.LENGTH_LONG).show()
                        }
                    }
                }.start()
                return
            }
            val req = android.app.DownloadManager.Request(android.net.Uri.parse(url))
                .setTitle(name).setNotificationVisibility(android.app.DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED)
                .setDestinationInExternalPublicDir(android.os.Environment.DIRECTORY_DOWNLOADS, "MyBox/" + name)
            (activity.getSystemService(android.content.Context.DOWNLOAD_SERVICE) as android.app.DownloadManager).enqueue(req)
            android.widget.Toast.makeText(activity, "开始下载到 Download/MyBox", android.widget.Toast.LENGTH_SHORT).show()
        }
        override fun onMusic() {''')
rep2('src/app/src/main/kotlin/com/github/avbox/osc/ui/page/DramaPage.kt','val order = listOf(settled, settled + 1)','val order = listOf(settled, settled + 1, settled + 2)')

import pathlib as _pl
_h=_pl.Path('src/shared/ui/src/jvmSharedMain/kotlin/com/github/avbox/osc/ui/DetailHero.kt');_s=_h.read_text()
_s=_s.replace('val pink213 = Color(0xFFF2A7C3)','val pink213 = MaterialTheme.colorScheme.primary')
_h.write_text(_s)
# changelog + version
_p=_pl.Path('src/app/src/main/kotlin/com/github/avbox/osc/ui/page/MainScreen.kt');_s=_p.read_text()
_s=_s.replace('"1.57.11\\n直播视频默认铺满再修','"1.57.27\\n清单1-12：自适应不变形、全屏横屏、自动横竖屏开关、下载、短剧预载、点书直跳阅读、阅读器底栏。\\n\\n" +\n                                "1.57.11\\n直播视频默认铺满再修',1)
_s=_s.replace('KV.put("mybox_seen_changelog", "1.57.11")','KV.put("mybox_seen_changelog", "1.57.90")')
_s=_s.replace('!= "1.57.11"','!= "1.57.90"')
_p.write_text(_s)
print('v232 ok')

# --- v241 reading fixes ---
ws = root/'app/src/main/kotlin/com/github/avbox/osc/ui/WebSourceActivity.kt'
# 1 正文解码: UTF-8严格解, 失败/乱码多切GB18030 (笔趣阁等GBK源站)
rep(ws, "    private fun openChapter(",
"""    private fun decode240(b: ByteArray): String {
        val u = try {
            java.nio.charset.Charset.forName("UTF-8").newDecoder()
                .onMalformedInput(java.nio.charset.CodingErrorAction.REPORT)
                .onUnmappableCharacter(java.nio.charset.CodingErrorAction.REPORT)
                .decode(java.nio.ByteBuffer.wrap(b)).toString()
        } catch (e: Exception) { null }
        if (u != null && u.count { it == '\\uFFFD' } * 50 < u.length + 50) return u
        return String(b, java.nio.charset.Charset.forName("GB18030"))
    }

    private fun openChapter(""")
n1 = rep(ws, "?.bufferedReader(Charsets.UTF_8)?.readText() ?: \"\"",
             "?.readBytes()?.let { decode240(it) } ?: \"\"", must=False)
n2 = rep(ws, "raw218 = c218.inputStream.bufferedReader(Charsets.UTF_8).readText()",
             "raw218 = decode240(c218.inputStream.readBytes())", must=False)
assert n1 + n2 >= 1, ('decode anchors', n1, n2)
print('decode240 anchors', n1, n2)

# 2 底部按钮真可见: 深底白字粗体, 只留文字标签, 栏高68dp
rep(ws, 'text = icon + "\\n" + label', 'text = label', must=False)
rep(ws, "setTextColor(0xFF333333.toInt())",
        "setTextColor(0xFFFFFFFF.toInt())\n                        setTypeface(null, android.graphics.Typeface.BOLD)\n                        setBackgroundColor(0xFF263238.toInt())", must=False)
rep(ws, "bar.setBackgroundColor(0xFFF5EFE0.toInt())",
        "bar.setBackgroundColor(0xFF263238.toInt())\n                bar.visibility = android.view.View.VISIBLE\n                bar.elevation = 24f", must=False)
rep(ws, "(64 * resources.displayMetrics.density).toInt()",
        "(68 * resources.displayMetrics.density).toInt()", must=False)
# 进度行文字改深色粗体, 在浅色正文底上看得清
rep(ws, "setTextColor(0xFF888888.toInt())",
        "setTextColor(0xFF333333.toInt())\n                        setTypeface(null, android.graphics.Typeface.BOLD)", must=False)

# 3 点书不闪详情: bookDirect时详情页先隐形, 自动点章后恢复, 8秒兜底恢复
da = root/'app/src/main/kotlin/com/github/avbox/osc/ui/DetailActivity.kt'
rep(da, "        findViewById<androidx.compose.ui.platform.ComposeView>(R.id.compose_view).setContent {",
"""        if (intent?.getBooleanExtra("bookDirect", false) == true) {
            window.decorView.alpha = 0f
            android.widget.Toast.makeText(this, "打开阅读\\u2026", android.widget.Toast.LENGTH_SHORT).show()
            android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(
                { window.decorView.alpha = 1f }, 8000)
        }
        findViewById<androidx.compose.ui.platform.ComposeView>(R.id.compose_view).setContent {""")
rep(da, """                    } else if (intent?.getBooleanExtra("bookDirect", false) == true) {
                        vm.onEpisodeClick(info.playIndex.coerceIn(0, list.size - 1))
                    }""",
"""                    } else if (intent?.getBooleanExtra("bookDirect", false) == true) {
                        vm.onEpisodeClick(info.playIndex.coerceIn(0, list.size - 1))
                        window.decorView.alpha = 1f
                    }""", must=False)

# 4 选集粉色跟主题
de = root/'shared/ui/src/jvmSharedMain/kotlin/com/github/avbox/osc/ui/DetailEpisodes.kt'
s = rd(de); n = s.count('Color(0xFFF2A7C3)')
assert n >= 1, ('episode pink', n)
wr(de, s.replace('Color(0xFFF2A7C3)', 'MaterialTheme.colorScheme.primary'))
print('episode pink replaced', n)

# 5 版本号 -> 1.57.90 + 更新说明
cnt = 0
for p in list((root/'app/src').rglob('*.kt')) + list(root.rglob('*.kts')) + list(root.rglob('*.properties')) + list((root/'shared').rglob('*.kt')):
    s = rd(p); s2 = s
    for old in ('1.57.31', '1.57.27', '1.57.26'):
        s2 = s2.replace(old, '1.57.90')
    if s2 != s:
        wr(p, s2); cnt += 1
print('version files', cnt)
for p in root.rglob('MainScreen.kt'):
    s = rd(p)
    anchor = '"1.57.90\\n清单1-12'
    if anchor in s and 'Node回231' not in s:
        s = s.replace(anchor, '"1.57.90\\n壳子收尾版：详情预览海报先行再播、跳过坏Node下载、py导入修复、启动优化\\n\\n1.57.27\\n清单1-12', 1)
        wr(p, s); print('notes in', p)

# --- v240: detail delay, decode all paths, inject bottom bar ---
# 1 detail: do not restore alpha immediately after episode click
da2 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/DetailActivity.kt'
s = rd(da2)
old = """                        vm.onEpisodeClick(info.playIndex.coerceIn(0, list.size - 1))
                        window.decorView.alpha = 1f"""
new = """                        vm.onEpisodeClick(info.playIndex.coerceIn(0, list.size - 1))
                        android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(
                            { window.decorView.alpha = 1f }, 3000)"""
assert s.count(old) == 1, ('detail alpha', s.count(old))
wr(da2, s.replace(old, new))

# 2 decode: every remaining UTF-8 hard decode in reader file
s = rd(ws); total240 = 0
for a, b in [
    ('.bufferedReader(Charsets.UTF_8).readText()', '.readBytes().let { decode240(it) }'),
    ('.bufferedReader().readText()', '.readBytes().let { decode240(it) }'),
    ('.readText(Charsets.UTF_8)', '.readBytes().let { decode240(it) }'),
]:
    total240 += s.count(a); s = s.replace(a, b)
wr(ws, s)
print('decode240 generic replaced', total240, 'uses', rd(ws).count('decode240('))
assert rd(ws).count('decode240(') >= 3

# 2b garbled fallback: refetch chapter url bytes and GB18030 decode
s = rd(ws)
anchor = '            val clean = text'
assert s.count(anchor) == 1, ('clean anchor', s.count(anchor))
fallback = """            var text240 = text
            if (text240.count { it == '\\uFFFD' } > 20 && url.startsWith("http")) {
                try {
                    val c240 = URL(url).openConnection() as HttpURLConnection
                    c240.connectTimeout = 15000; c240.readTimeout = 15000
                    c240.setRequestProperty("User-Agent", "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36")
                    val raw240 = decode240(c240.inputStream.readBytes())
                    val o240 = try { JSONObject(raw240) } catch (e: Exception) { null }
                    val cand240 = if (o240 != null) {
                        val ch240 = o240.optJSONObject("chapter") ?: o240
                        ch240.optString("content").ifEmpty { ch240.optString("text") }
                            .ifEmpty { o240.optString("content") }.ifEmpty { raw240 }
                    } else raw240
                    if (cand240.count { it == '\\uFFFD' } < text240.count { it == '\\uFFFD' }) text240 = cand240
                } catch (e: Exception) { }
            }
            val clean = text240"""
wr(ws, s.replace(anchor, fallback, 1))

# 3 inject fresh bottom bar over old bar/progress row
s = rd(ws)
bar_code = """                root.removeView(bar)
                root.removeView(progressRow220)
                tv.justificationMode = android.text.Layout.JUSTIFICATION_MODE_INTER_WORD
                tv.text = clean.split("\\n\\n").joinToString("\\n\\n") { "　　" + it.trim() }
                tv.setLineSpacing(0f, prefs.getFloat("line243", 1.8f))
                tv.letterSpacing = prefs.getFloat("letter243", 0.05f)
                val pad243 = (prefs.getInt("margin243", 20) * resources.displayMetrics.density).toInt()
                tv.setPadding(pad243, 16, pad243, 48)
                if (prefs.getBoolean("keep243", false))
                    window.addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                fun dp243(v: Int): Int = (v * resources.displayMetrics.density).toInt()
                fun txt243(t: String, size: Float, color: Int, bold: Boolean = false): android.widget.TextView {
                    return android.widget.TextView(this).apply {
                        text = t; textSize = size; gravity = android.view.Gravity.CENTER
                        includeFontPadding = false; setSingleLine(true)
                        setTextColor(color)
                        if (bold) setTypeface(null, android.graphics.Typeface.BOLD)
                    }.also { v ->
                        v.post {
                            v.text = t
                            v.setTextColor(color)
                            v.invalidate()
                            v.requestLayout()
                        }
                    }
                }
                fun row243(): android.widget.LinearLayout {
                    return android.widget.LinearLayout(this).apply {
                        orientation = android.widget.LinearLayout.HORIZONTAL
                        gravity = android.view.Gravity.CENTER_VERTICAL
                        layoutParams = android.widget.LinearLayout.LayoutParams(
                            android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                            android.view.ViewGroup.LayoutParams.WRAP_CONTENT)
                    }
                }
                fun sheet243(title: String, content: android.view.View): android.app.AlertDialog {
                    val box = android.widget.LinearLayout(this).apply {
                        orientation = android.widget.LinearLayout.VERTICAL
                        setPadding(dp243(20), dp243(16), dp243(20), dp243(20))
                        setBackgroundColor(0xFF1E1E24.toInt())
                        layoutParams = android.widget.LinearLayout.LayoutParams(
                            android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                            android.view.ViewGroup.LayoutParams.WRAP_CONTENT)
                        addView(txt243(title, 18f, 0xFFFFFFFF.toInt(), true).apply {
                            gravity = android.view.Gravity.START
                        })
                        addView(content)
                    }
                    val dlg247 = android.app.AlertDialog.Builder(this).setView(box).show()
                    dlg247.window?.setGravity(android.view.Gravity.BOTTOM)
                    dlg247.window?.setLayout(android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                        android.view.ViewGroup.LayoutParams.WRAP_CONTENT)
                    dlg247.window?.setBackgroundDrawable(
                        android.graphics.drawable.ColorDrawable(0xFF1E1E24.toInt()))
                    return dlg247
                }
                fun showCatalog243() {
                    var page243 = index / 40
                    var query243 = ""
                    val grid243 = android.widget.GridView(this).apply { numColumns = 2 }
                    val pageTv243 = txt243("", 13f, 0xFFCCCCCC.toInt())
                    var dlg243: android.app.AlertDialog? = null
                    fun filtered243(): List<Int> = chapters.indices.filter {
                        query243.isEmpty() || chapters[it].first.contains(query243)
                    }
                    fun render243() {
                        val all = filtered243()
                        val pages = maxOf(1, (all.size + 39) / 40)
                        page243 = page243.coerceIn(0, pages - 1)
                        val items = all.drop(page243 * 40).take(40)
                        grid243.adapter = object : android.widget.ArrayAdapter<String>(this,
                            android.R.layout.simple_list_item_1,
                            items.map { chapters[it].first.substringAfter("@", chapters[it].first) }) {
                            override fun getView(pos: Int, convertView: android.view.View?,
                                parent: android.view.ViewGroup): android.view.View {
                                val v = super.getView(pos, convertView, parent) as android.widget.TextView
                                if (items[pos] == index) {
                                    v.setTextColor(0xFFFFFFFF.toInt())
                                    v.setBackgroundColor(0xFFFF9800.toInt())
                                } else {
                                    v.setTextColor(0xFFDDDDDD.toInt())
                                    v.setBackgroundColor(0x00000000)
                                }
                                return v
                            }
                        }
                        grid243.setOnItemClickListener { _, _, pos, _ ->
                            val target = items[pos]
                            dlg243?.dismiss(); closeReader74(false)
                            openChapter(bookTitle, chapters, target)
                        }
                        pageTv243.text = "第" + (page243 * 40 + 1) + "-" + minOf(all.size, page243 * 40 + 40) + "章 · 共" + all.size + "章"
                    }
                    val search243 = android.widget.EditText(this).apply {
                        hint = "搜索章节"
                        setTextColor(0xFFDDDDDD.toInt())
                        setHintTextColor(0xFF888888.toInt())
                        addTextChangedListener(object : android.text.TextWatcher {
                            override fun beforeTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {}
                            override fun onTextChanged(s: CharSequence?, a: Int, b: Int, c: Int) {
                                query243 = s?.toString()?.trim() ?: ""; page243 = 0; render243()
                            }
                            override fun afterTextChanged(s: android.text.Editable?) {}
                        })
                    }
                    val nav243 = row243().apply {
                        addView(txt243("上一页", 14f, 0xFF1976D2.toInt()).apply {
                            isClickable = true
                            layoutParams = android.widget.LinearLayout.LayoutParams(0, dp243(44), 1f)
                            setOnClickListener { page243--; render243() }
                        })
                        addView(pageTv243.apply {
                            layoutParams = android.widget.LinearLayout.LayoutParams(dp243(190), dp243(44))
                        })
                        addView(txt243("下一页", 14f, 0xFF1976D2.toInt()).apply {
                            isClickable = true
                            layoutParams = android.widget.LinearLayout.LayoutParams(0, dp243(44), 1f)
                            setOnClickListener { page243++; render243() }
                        })
                    }
                    val box243 = android.widget.LinearLayout(this).apply {
                        orientation = android.widget.LinearLayout.VERTICAL
                        addView(nav243)
                        addView(search243)
                        addView(grid243, android.widget.LinearLayout.LayoutParams(
                            android.view.ViewGroup.LayoutParams.MATCH_PARENT, dp243(420)))
                    }
                    render243()
                    dlg243 = sheet243("目录", box243)
                }
                fun showBookmark243() {
                    val bm = prefs.getInt("bookmark_" + bookTitle, -1)
                    val box243 = android.widget.LinearLayout(this).apply {
                        orientation = android.widget.LinearLayout.VERTICAL
                        addView(txt243(if (bm >= 0) "书签：第" + (bm + 1) + "章" else "暂无书签",
                            15f, 0xFFDDDDDD.toInt()).apply { setPadding(0, dp243(16), 0, dp243(16)) })
                        addView(txt243("添加书签（当前第" + (index + 1) + "章）", 15f, 0xFFFFFFFF.toInt(), true).apply {
                            isClickable = true
                            setBackgroundColor(0xFFFF9800.toInt())
                            layoutParams = android.widget.LinearLayout.LayoutParams(
                                android.view.ViewGroup.LayoutParams.MATCH_PARENT, dp243(52))
                            setOnClickListener {
                                prefs.edit().putInt("bookmark_" + bookTitle, index).apply()
                                Toast.makeText(this@WebSourceActivity, "已添加书签", Toast.LENGTH_SHORT).show()
                            }
                        })
                        if (bm >= 0) addView(txt243("跳到书签", 15f, 0xFFDDDDDD.toInt()).apply {
                            isClickable = true
                            layoutParams = android.widget.LinearLayout.LayoutParams(
                                android.view.ViewGroup.LayoutParams.MATCH_PARENT, dp243(52))
                            setOnClickListener { closeReader74(false); openChapter(bookTitle, chapters, bm) }
                        })
                    }
                    sheet243("书签", box243)
                }
                fun showTheme243() {
                    val names243 = listOf("羊皮纸", "纯白", "护眼绿", "淡粉", "墨绿", "深蓝", "深紫", "纯黑")
                    val box243 = android.widget.LinearLayout(this).apply {
                        orientation = android.widget.LinearLayout.VERTICAL
                        layoutParams = android.widget.LinearLayout.LayoutParams(
                            android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                            android.view.ViewGroup.LayoutParams.WRAP_CONTENT)
                    }
                    val themeSec247 = android.widget.LinearLayout(this).apply {
                        orientation = android.widget.LinearLayout.VERTICAL
                    }
                    val fontSec247 = android.widget.LinearLayout(this).apply {
                        orientation = android.widget.LinearLayout.VERTICAL
                        visibility = android.view.View.GONE
                    }
                    val tabRow247 = row243()
                    val tabTheme247 = txt243("主题", 15f, 0xFFFF9800.toInt(), true).apply {
                        isClickable = true
                        layoutParams = android.widget.LinearLayout.LayoutParams(
                            resources.displayMetrics.widthPixels / 4, dp243(48))
                        setOnClickListener {
                            themeSec247.visibility = android.view.View.VISIBLE
                            fontSec247.visibility = android.view.View.GONE
                            setTextColor(0xFFFF9800.toInt())
                        }
                    }
                    val tabFont247 = txt243("字体", 15f, 0xFFAAAAAA.toInt(), true).apply {
                        isClickable = true
                        layoutParams = android.widget.LinearLayout.LayoutParams(
                            resources.displayMetrics.widthPixels / 4, dp243(48))
                        setOnClickListener {
                            themeSec247.visibility = android.view.View.GONE
                            fontSec247.visibility = android.view.View.VISIBLE
                            setTextColor(0xFFFF9800.toInt())
                            tabTheme247.setTextColor(0xFFAAAAAA.toInt())
                        }
                    }
                    tabRow247.addView(tabTheme247); tabRow247.addView(tabFont247)
                    box243.addView(tabRow247); box243.addView(themeSec247); box243.addView(fontSec247)
                    themeSec247.addView(txt243("预设主题（背景色 / 文字色）", 13f, 0xFFAAAAAA.toInt()).apply {
                        gravity = android.view.Gravity.START
                        layoutParams = android.widget.LinearLayout.LayoutParams(
                            android.view.ViewGroup.LayoutParams.MATCH_PARENT, dp243(40))
                    })
                    var r243 = row243()
                    themes.forEachIndexed { i, pair ->
                        if (i % 4 == 0) { r243 = row243(); themeSec247.addView(r243) }
                        val cell243 = android.widget.LinearLayout(this).apply {
                            orientation = android.widget.LinearLayout.VERTICAL
                            gravity = android.view.Gravity.CENTER
                            setPadding(dp243(4), dp243(8), dp243(4), dp243(8))
                            background = android.graphics.drawable.GradientDrawable().apply {
                                setColor(0xFFFFFFFF.toInt()); cornerRadius = dp243(10).toFloat()
                                if (i == themeIdx) setStroke(dp243(2), 0xFF1976D2.toInt())
                            }
                            layoutParams = android.widget.LinearLayout.LayoutParams(0, dp243(84), 1f)
                            isClickable = true
                            addView(android.widget.TextView(this@WebSourceActivity).apply {
                                text = "Aa"; textSize = 18f; gravity = android.view.Gravity.CENTER
                                setTextColor(pair.second); setBackgroundColor(pair.first)
                                layoutParams = android.widget.LinearLayout.LayoutParams(dp243(52), dp243(52))
                                post { text = "Aa"; invalidate() }
                            })
                            addView(txt243(names243.getOrElse(i) { "" }, 12f,
                                if (i == themeIdx) 0xFF1976D2.toInt() else 0xFF333333.toInt(), i == themeIdx))
                            setOnClickListener {
                                themeIdx = i
                                prefs.edit().putInt("theme", themeIdx).apply()
                                applyTheme()
                            }
                        }
                        r243.addView(cell243)
                    }
                    val boldRow247 = row243().apply {
                        addView(txt243("加粗", 15f, 0xFFDDDDDD.toInt()).apply {
                            gravity = android.view.Gravity.START
                            layoutParams = android.widget.LinearLayout.LayoutParams(0, dp243(52), 1f)
                        })
                        addView(android.widget.Switch(this@WebSourceActivity).apply {
                            isChecked = prefs.getBoolean("bold249", false)
                            setOnCheckedChangeListener { _, checked ->
                                prefs.edit().putBoolean("bold249", checked).apply()
                                tv.setTypeface(tv.typeface,
                                    if (checked) android.graphics.Typeface.BOLD else android.graphics.Typeface.NORMAL)
                            }
                        })
                    }
                    fontSec247.addView(txt243("阅读字体", 13f, 0xFFAAAAAA.toInt()).apply {
                        gravity = android.view.Gravity.START
                        layoutParams = android.widget.LinearLayout.LayoutParams(
                            android.view.ViewGroup.LayoutParams.MATCH_PARENT, dp243(40))
                    })
                    fontSec247.addView(boldRow247)
                    listOf("系统默认" to android.graphics.Typeface.DEFAULT,
                        "衬线" to android.graphics.Typeface.SERIF,
                        "等宽" to android.graphics.Typeface.MONOSPACE,
                        "黑体" to android.graphics.Typeface.SANS_SERIF).forEach { (label, face) ->
                        fontSec247.addView(txt243(
                            (if (prefs.getString("font249", "系统默认") == label) "✓ " else "　　") + label,
                            15f, 0xFFDDDDDD.toInt()).apply {
                            gravity = android.view.Gravity.START
                            isClickable = true
                            layoutParams = android.widget.LinearLayout.LayoutParams(
                                android.view.ViewGroup.LayoutParams.MATCH_PARENT, dp243(52))
                            setOnClickListener {
                                tv.typeface = face
                                prefs.edit().putString("font249", label).apply()
                                text = "✓ " + label
                            }
                        })
                    }
                    sheet243("主题", box243)
                }
                fun showSettings243() {
                    val box243 = android.widget.LinearLayout(this).apply {
                        orientation = android.widget.LinearLayout.VERTICAL
                        layoutParams = android.widget.LinearLayout.LayoutParams(
                            android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                            android.view.ViewGroup.LayoutParams.WRAP_CONTENT)
                    }
                    val sections245 = mutableListOf<android.widget.LinearLayout>()
                    val tabs245 = mutableListOf<android.widget.TextView>()
                    val tabRow245 = row243()
                    listOf("字号", "排版", "显示", "行为").forEachIndexed { ti, name ->
                        val sec = android.widget.LinearLayout(this).apply {
                            orientation = android.widget.LinearLayout.VERTICAL
                            visibility = if (ti == 1) android.view.View.VISIBLE else android.view.View.GONE
                            layoutParams = android.widget.LinearLayout.LayoutParams(
                                android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                                android.view.ViewGroup.LayoutParams.WRAP_CONTENT)
                        }
                        sections245.add(sec)
                        val tab = txt243(name, 15f, if (ti == 1) 0xFFFF9800.toInt() else 0xFFAAAAAA.toInt(), ti == 1).apply {
                            isClickable = true
                            layoutParams = android.widget.LinearLayout.LayoutParams(
                                resources.displayMetrics.widthPixels / 5, dp243(48))
                            setOnClickListener {
                                sections245.forEachIndexed { si, s ->
                                    s.visibility = if (si == ti) android.view.View.VISIBLE else android.view.View.GONE
                                }
                                tabs245.forEachIndexed { si, t ->
                                    t.setTextColor(if (si == ti) 0xFFFF9800.toInt() else 0xFFAAAAAA.toInt())
                                }
                            }
                        }
                        tabs245.add(tab); tabRow245.addView(tab)
                    }
                    box243.addView(tabRow245)
                    sections245.forEach { box243.addView(it) }
                    fun sliderRow245(parent: android.widget.LinearLayout, label: String,
                        minV: Float, maxV: Float, value: Float, fmt: (Float) -> String,
                        onChange: (Float) -> Unit) {
                        val valTv = txt243(fmt(value), 14f, 0xFFFFFFFF.toInt())
                        val r = row243().apply {
                            addView(txt243(label, 14f, 0xFFDDDDDD.toInt()).apply {
                                gravity = android.view.Gravity.START
                                layoutParams = android.widget.LinearLayout.LayoutParams(dp243(84), dp243(48))
                            })
                            addView(android.widget.SeekBar(this@WebSourceActivity).apply {
                                progressTintList = android.content.res.ColorStateList.valueOf(0xFFFF9800.toInt())
                                thumbTintList = android.content.res.ColorStateList.valueOf(0xFFFF9800.toInt())
                                max = ((maxV - minV) * 10).toInt()
                                progress = ((value - minV) * 10).toInt()
                                layoutParams = android.widget.LinearLayout.LayoutParams(0, dp243(48), 1f)
                                setOnSeekBarChangeListener(object : android.widget.SeekBar.OnSeekBarChangeListener {
                                    override fun onProgressChanged(sb: android.widget.SeekBar?, p: Int, u: Boolean) {
                                        val v = minV + p / 10f
                                        valTv.text = fmt(v); onChange(v)
                                    }
                                    override fun onStartTrackingTouch(sb: android.widget.SeekBar?) {}
                                    override fun onStopTrackingTouch(sb: android.widget.SeekBar?) {}
                                })
                            })
                            addView(valTv.apply {
                                layoutParams = android.widget.LinearLayout.LayoutParams(dp243(56), dp243(48))
                            })
                        }
                        parent.addView(r)
                    }
                    sliderRow245(sections245[0], "字号", 14f, 28f, fontSize,
                        { it.toInt().toString() }) { v ->
                        fontSize = v; tv.textSize = fontSize
                        prefs.edit().putFloat("font", fontSize).apply()
                    }
                    sliderRow245(sections245[1], "行距", 1.2f, 2.6f, prefs.getFloat("line243", 1.8f),
                        { String.format("%.1f", it) }) { v ->
                        tv.setLineSpacing(0f, v); prefs.edit().putFloat("line243", v).apply()
                    }
                    sliderRow245(sections245[1], "字间距", 0f, 0.5f, prefs.getFloat("letter243", 0.05f),
                        { String.format("%.1f", it) }) { v ->
                        tv.letterSpacing = v / 10f; prefs.edit().putFloat("letter243", v / 10f).apply()
                    }
                    sliderRow245(sections245[1], "段间距", 0f, 2f, prefs.getFloat("para245", 1f),
                        { String.format("%.1f", it) }) { v ->
                        prefs.edit().putFloat("para245", v).apply()
                    }
                    sliderRow245(sections245[1], "左右边距", 8f, 40f, prefs.getInt("margin243", 20).toFloat(),
                        { it.toInt().toString() }) { v ->
                        tv.setPadding(dp243(v.toInt()), 16, dp243(v.toInt()), 48)
                        prefs.edit().putInt("margin243", v.toInt()).apply()
                    }
                    sliderRow245(sections245[1], "上下边距", 0f, 40f, prefs.getInt("vmargin245", 16).toFloat(),
                        { it.toInt().toString() }) { v ->
                        prefs.edit().putInt("vmargin245", v.toInt()).apply()
                    }
                    sections245[1].addView(txt243("复位", 15f, 0xFFFFFFFF.toInt(), true).apply {
                        isClickable = true
                        setBackgroundColor(0xFFFF9800.toInt())
                        layoutParams = android.widget.LinearLayout.LayoutParams(
                            android.view.ViewGroup.LayoutParams.MATCH_PARENT, dp243(52))
                        setOnClickListener {
                            prefs.edit().putFloat("line243", 1.8f).putFloat("letter243", 0.05f)
                                .putInt("margin243", 20).apply()
                            tv.setLineSpacing(0f, 1.8f); tv.letterSpacing = 0.05f
                            tv.setPadding(dp243(20), 16, dp243(20), 48)
                            Toast.makeText(this@WebSourceActivity, "已复位", Toast.LENGTH_SHORT).show()
                        }
                    })
                    sliderRow245(sections245[2], "屏幕亮度", 5f, 100f, prefs.getFloat("bright243", 1f) * 100,
                        { it.toInt().toString() }) { v ->
                        window.attributes = window.attributes.apply { screenBrightness = v / 100f }
                        prefs.edit().putFloat("bright243", v / 100f).apply()
                    }
                    fun switchRow243(label: String, key: String, onChange: (Boolean) -> Unit) {
                        val r = row243().apply {
                            addView(txt243(label, 15f, 0xFFDDDDDD.toInt()).apply {
                                gravity = android.view.Gravity.START
                                layoutParams = android.widget.LinearLayout.LayoutParams(0, dp243(48), 1f)
                            })
                            addView(android.widget.Switch(this@WebSourceActivity).apply {
                                isChecked = prefs.getBoolean(key, false)
                                setOnCheckedChangeListener { _, checked ->
                                    prefs.edit().putBoolean(key, checked).apply(); onChange(checked)
                                }
                            })
                        }
                        sections245[3].addView(r)
                    }
                    switchRow243("屏幕常亮", "keep243") { checked ->
                        if (checked) window.addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                        else window.clearFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                    }
                    val autoHandler243 = android.os.Handler(android.os.Looper.getMainLooper())
                    val autoRun243 = object : Runnable {
                        override fun run() {
                            if (root.isAttachedToWindow && prefs.getBoolean("auto243", false)) {
                                scroll.smoothScrollBy(0, dp243(60))
                                autoHandler243.postDelayed(this, 1000)
                            }
                        }
                    }
                    switchRow243("自动滚动", "auto243") { checked ->
                        if (checked) autoHandler243.post(autoRun243)
                    }
                    switchRow243("整屏翻页", "page243") { }
                    sheet243("阅读设置", box243)
                }
                val bottom243 = android.widget.LinearLayout(this).apply {
                    orientation = android.widget.LinearLayout.VERTICAL
                    setBackgroundColor(themes[themeIdx].first)
                    elevation = 30f
                }
                val progLabel243 = txt243((index + 1).toString() + "/" + chapters.size + "章 · 0%",
                    12f, 0xFF666666.toInt())
                val seek243 = android.widget.SeekBar(this).apply {
                    progressTintList = android.content.res.ColorStateList.valueOf(0xFFFF9800.toInt())
                    thumbTintList = android.content.res.ColorStateList.valueOf(0xFFFF9800.toInt())
                    max = maxOf(1, chapters.size * 100 - 1)
                    progress = index * 100
                    setOnSeekBarChangeListener(object : android.widget.SeekBar.OnSeekBarChangeListener {
                        override fun onProgressChanged(sb: android.widget.SeekBar?, p: Int, u: Boolean) {
                            if (u) progLabel243.text = (p / 100 + 1).toString() + "/" + chapters.size +
                                "章 · " + (p % 100) + "%"
                        }
                        override fun onStartTrackingTouch(sb: android.widget.SeekBar?) {}
                        override fun onStopTrackingTouch(sb: android.widget.SeekBar?) {
                            val target = ((sb?.progress ?: 0) / 100).coerceIn(0, chapters.size - 1)
                            if (target != index) {
                                closeReader74(false); openChapter(bookTitle, chapters, target)
                            }
                        }
                    })
                }
                scroll.setOnScrollChangeListener { _, _, scrollY, _, _ ->
                    val range = maxOf(1, tv.height - scroll.height)
                    val pct = (scrollY * 100 / range).coerceIn(0, 100)
                    progLabel243.text = (index + 1).toString() + "/" + chapters.size + "章 · " + pct + "%"
                    seek243.progress = index * 100 + pct
                }
                val progRow243 = row243().apply {
                    addView(txt243("上一章", 13f, 0xFF333333.toInt()).apply {
                        isClickable = true
                        layoutParams = android.widget.LinearLayout.LayoutParams(dp243(64), dp243(48))
                        setOnClickListener {
                            ttsPlayer?.release(); closeReader74(false)
                            if (index > 0) openChapter(bookTitle, chapters, index - 1)
                        }
                    })
                    addView(seek243, android.widget.LinearLayout.LayoutParams(0, dp243(48), 1f))
                    addView(progLabel243.apply {
                        layoutParams = android.widget.LinearLayout.LayoutParams(dp243(104), dp243(48))
                    })
                    addView(txt243("下一章", 13f, 0xFF333333.toInt()).apply {
                        isClickable = true
                        layoutParams = android.widget.LinearLayout.LayoutParams(dp243(64), dp243(48))
                        setOnClickListener {
                            ttsPlayer?.release(); closeReader74(false)
                            if (index < chapters.size - 1) openChapter(bookTitle, chapters, index + 1)
                            else Toast.makeText(this@WebSourceActivity, "已是最后一章", Toast.LENGTH_SHORT).show()
                        }
                    })
                }
                bottom243.addView(progRow243)
                val iconRow243 = row243()
                fun iconBtn243(icon: String, label: String, action: (android.view.View) -> Unit): android.widget.LinearLayout {
                    val labelTv = txt243(label, 12f, 0xFF333333.toInt())
                    return android.widget.LinearLayout(this).apply {
                        orientation = android.widget.LinearLayout.VERTICAL
                        gravity = android.view.Gravity.CENTER
                        isClickable = true
                        layoutParams = android.widget.LinearLayout.LayoutParams(resources.displayMetrics.widthPixels / 6, dp243(64))
                        addView(txt243(icon, 22f, 0xFF444444.toInt()))
                        addView(labelTv)
                        setOnClickListener { v -> action(v) }
                        tag = labelTv
                    }
                }
                val ttsBtn243 = iconBtn243("♫", "朗读") {
                    if (ttsPlayer?.isPlaying == true) {
                        ttsPlayer?.pause()
                        (it.tag as? android.widget.TextView)?.text = "朗读"
                    } else if (ttsChunks.isNotEmpty() && ttsPos < ttsChunks.size && ttsPlayer != null) {
                        ttsPlayer?.start()
                        (it.tag as? android.widget.TextView)?.text = "暂停"
                    } else {
                        ttsChunks = clean.chunked(280); ttsPos = 0
                        Toast.makeText(this, "正在初始化语音引擎…", Toast.LENGTH_SHORT).show()
                        (it.tag as? android.widget.TextView)?.text = "暂停"
                        playTtsChunk()
                    }
                }
                iconRow243.addView(ttsBtn243)
                iconRow243.addView(iconBtn243("☰", "目录") { showCatalog243() })
                iconRow243.addView(iconBtn243("⚑", "书签") { showBookmark243() })
                val notesBtn245 = iconBtn243("✎", "笔记") {
                    prefs.edit().putString("note_" + bookTitle, clean.take(200)).apply()
                    Toast.makeText(this, "已摘录本页 · 长按笔记查看全部", Toast.LENGTH_SHORT).show()
                }
                notesBtn245.setOnLongClickListener {
                    val note = prefs.getString("note_" + bookTitle, "") ?: ""
                    sheet243("笔记", txt243(if (note.isEmpty()) "暂无笔记" else note,
                        14f, 0xFFDDDDDD.toInt()).apply { setSingleLine(false) })
                    true
                }
                iconRow243.addView(notesBtn245)
                iconRow243.addView(iconBtn243("◐", "主题") { showTheme243() })
                iconRow243.addView(iconBtn243("⚙", "设置") { showSettings243() })
                bottom243.addView(iconRow243)
                content74.addView(bottom243, android.widget.FrameLayout.LayoutParams(
                    android.view.ViewGroup.LayoutParams.MATCH_PARENT, dp243(112),
                    android.view.Gravity.BOTTOM).apply { bottomMargin = navH72 })
                bottom243.bringToFront()
                val top247 = txt243("←  " + bookTitle, 16f, 0xFF333333.toInt(), true).apply {
                    gravity = android.view.Gravity.CENTER_VERTICAL
                    setPadding(dp243(16), 0, dp243(16), 0)
                    setBackgroundColor(themes[themeIdx].first)
                    isClickable = true
                    elevation = 30f
                    setOnClickListener { closeReader74(true) }
                }
                content74.addView(top247, android.widget.FrameLayout.LayoutParams(
                    android.view.ViewGroup.LayoutParams.MATCH_PARENT, dp243(52),
                    android.view.Gravity.TOP))
                top247.bringToFront()
                var barsVisible251 = true
                fun toggleBars251() {
                    barsVisible251 = !barsVisible251
                    val vis251 = if (barsVisible251) android.view.View.VISIBLE else android.view.View.GONE
                    bottom243.visibility = vis251
                    top247.visibility = vis251
                }
                tv.isClickable = true
                tv.setOnClickListener { toggleBars251() }
                scroll.setOnClickListener { toggleBars251() }
                scroll.setLayerType(android.view.View.LAYER_TYPE_HARDWARE, null)
                tv.setLayerType(android.view.View.LAYER_TYPE_HARDWARE, null)
                tv.setOnLongClickListener {
                    val chapterName248 = chapters.getOrNull(index)?.first
                        ?.substringAfter("@", chapters[index].first) ?: bookTitle
                    val menu248 = android.widget.LinearLayout(this).apply {
                        orientation = android.widget.LinearLayout.VERTICAL
                        layoutParams = android.widget.LinearLayout.LayoutParams(
                            android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                            android.view.ViewGroup.LayoutParams.WRAP_CONTENT)
                    }
                    var dlg248: android.app.AlertDialog? = null
                    fun menuRow248(label: String, action: () -> Unit) {
                        menu248.addView(txt243(label, 15f, 0xFFDDDDDD.toInt()).apply {
                            gravity = android.view.Gravity.START
                            isClickable = true
                            setPadding(dp243(8), 0, dp243(8), 0)
                            layoutParams = android.widget.LinearLayout.LayoutParams(
                                android.view.ViewGroup.LayoutParams.MATCH_PARENT, dp243(52))
                            setOnClickListener { dlg248?.dismiss(); action() }
                        })
                    }
                    menuRow248(if (prefs.getBoolean("auto243", false)) "关闭自动滚屏" else "开启自动滚屏") {
                        val now = !prefs.getBoolean("auto243", false)
                        prefs.edit().putBoolean("auto243", now).apply()
                        if (now) {
                            val h248 = android.os.Handler(android.os.Looper.getMainLooper())
                            val r248 = object : Runnable {
                                override fun run() {
                                    if (root.isAttachedToWindow && prefs.getBoolean("auto243", false)) {
                                        scroll.smoothScrollBy(0, dp243(60))
                                        h248.postDelayed(this, 1000)
                                    }
                                }
                            }
                            h248.post(r248)
                        }
                        Toast.makeText(this, if (now) "已开启自动滚屏" else "已关闭自动滚屏",
                            Toast.LENGTH_SHORT).show()
                    }
                    menuRow248("复制本页文字") {
                        val cm248 = getSystemService(android.content.Context.CLIPBOARD_SERVICE)
                            as android.content.ClipboardManager
                        cm248.setPrimaryClip(android.content.ClipData.newPlainText("chapter", clean))
                        Toast.makeText(this, "已复制本页文字", Toast.LENGTH_SHORT).show()
                    }
                    menuRow248("摘录本页") {
                        prefs.edit().putString("note_" + bookTitle, clean.take(200)).apply()
                        Toast.makeText(this, "已摘录本页 · 长按笔记查看全部", Toast.LENGTH_SHORT).show()
                    }
                    menuRow248("打开目录") { showCatalog243() }
                    menuRow248(if (prefs.getBoolean("autonext248", false)) "关闭章末自动连载" else "开启章末自动连载") {
                        val now = !prefs.getBoolean("autonext248", false)
                        prefs.edit().putBoolean("autonext248", now).apply()
                        Toast.makeText(this, if (now) "已开启章末自动连载" else "已关闭章末自动连载",
                            Toast.LENGTH_SHORT).show()
                    }
                    menuRow248(if (prefs.getBoolean("indent248", true)) "关闭段首缩进" else "开启段首缩进") {
                        val now = !prefs.getBoolean("indent248", true)
                        prefs.edit().putBoolean("indent248", now).apply()
                        tv.text = if (now) clean.split("\\n\\n").joinToString("\\n\\n") { "　　" + it.trim() }
                            else clean
                        tv.post { tv.invalidate() }
                    }
                    menu248.addView(txt243("取消", 15f, 0xFFFFFFFF.toInt(), true).apply {
                        isClickable = true
                        setBackgroundColor(0xFF2A2A32.toInt())
                        layoutParams = android.widget.LinearLayout.LayoutParams(
                            android.view.ViewGroup.LayoutParams.MATCH_PARENT, dp243(52)).apply {
                            topMargin = dp243(12)
                        }
                        setOnClickListener { dlg248?.dismiss() }
                    })
                    dlg248 = sheet243(chapterName248, menu248)
                    true
                }
"""
placed = False
for anchor in ['                root.bringToFront()', '                readerRoot74 = root', '                content74.addView(root)']:
    if s.count(anchor) == 1:
        s = s.replace(anchor, bar_code + anchor, 1); placed = True
        print('bar240 injected before', anchor.strip()); break
assert placed, 'bar injection anchor not found'
wr(ws, s)
print('v240 extra ok')


# --- v241: chapter content extraction + nav filter + bottom padding ---
s = rd(ws)
anchor = '            val clean = text240'
assert s.count(anchor) == 1, ('clean240 anchor', s.count(anchor))
extract = """            var text241 = text240
            val ci241 = listOf("id=\\"content\\"", "id='content'", "id=content",
                "class=\\"content\\"", "id=\\"chaptercontent\\"", "id=\\"BookText\\"")
                .map { text241.indexOf(it) }.filter { it >= 0 }.minOrNull() ?: -1
            if (ci241 >= 0) {
                text241 = text241.substring(ci241)
                val gt241 = text241.indexOf('>')
                if (gt241 >= 0) text241 = text241.substring(gt241 + 1)
                for (end241 in listOf("bottem", "上一章", "下一章", "章节目录", "加入书签", "推荐阅读")) {
                    val ei241 = text241.indexOf(end241)
                    if (ei241 > 500) { text241 = text241.substring(0, ei241); break }
                }
            }
            val clean = text241"""
wr(ws, s.replace(anchor, extract, 1))
s = rd(ws)
nav_old = '.lines().map { it.trim() }.filter { it.isNotEmpty() }.joinToString("\\n\\n")'
nav_new = ('.lines().map { it.trim() }.filter { it.isNotEmpty() }'
           '.filter { it !in setOf("首页", "我的书架", "玄幻小说", "修真小说", "都市小说", "穿越小说",'
           ' "网游小说", "科幻小说", "排行榜", "完本小说", "笔趣阁", "上一章", "下一章", "章节目录",'
           ' "加入书签", "推荐阅读", "返回书页", "返回目录") }'
           '.filter { !(it.contains("笔趣阁") && it.length < 30) }'
           '.joinToString("\\n\\n")')
n_nav = s.count(nav_old)
if n_nav:
    wr(ws, s.replace(nav_old, nav_new, 1))
print('nav filter replaced', n_nav)
s = rd(ws)
pad_old = 'maxOf(insets.systemWindowInsetBottom, navH72)'
if s.count(pad_old):
    wr(ws, s.replace(pad_old, pad_old + ' + (108 * resources.displayMetrics.density).toInt()', 1))
    print('bottom padding added')
print('v241 extra ok')

print('v281 patch ok')



# --- v250: 1-6 batch ---
dh = root/'shared/ui/src/jvmSharedMain/kotlin/com/github/avbox/osc/ui/DetailHero.kt'
# 1 top actions clear of status bar
print('v250 title inset', rep(dh, 'top = 6.dp + topInset', 'top = 14.dp + topInset', must=False))
# 2/6 poster fills hero box, no overlap gap; clip bounds already there
print('v250 hero clip', rep(dh, '.height(imageHeight)\n                .clipToBounds(),',
      '.height(imageHeight)\n                .clipToBounds()\n                .background(Color.Black),', must=False))
de250 = root/'shared/ui/src/jvmSharedMain/kotlin/com/github/avbox/osc/ui/DetailEpisodes.kt'
# 3 episode card: duration-style badge bottom-right shows episode label, selected ring thicker
print('v250 ep ring', rep(de250, 'Modifier.border(1.5.dp, MaterialTheme.colorScheme.primary, RoundedCornerShape(12.dp))',
      'Modifier.border(2.dp, MaterialTheme.colorScheme.primary, RoundedCornerShape(12.dp))', must=False))
# 3 cast line under episode title row: actor names from VodInfo
print('v250 cast', rep(de250, '        val listState = rememberLazyListState()',
      """        if (!info.actor.isNullOrBlank()) {
            Text(
                text = "演员：" + info.actor.orEmpty(),
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
                modifier = Modifier.fillMaxWidth().padding(start = 16.dp, end = 16.dp, top = 8.dp),
            )
        }
        val listState = rememberLazyListState()""", must=False))
print('v250 extra ok')


# --- v253: finish 250 leftovers ---
da253 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/DetailActivity.kt'
# swipe episode in fullscreen + rotate auto fullscreen
print('v253 swipe', rep(da253, '    private var appliedFullscreen = false',
    """    private var appliedFullscreen = false
    private var swipeDownX253 = 0f
    private var swipeDownY253 = 0f
""", must=False))
print('v253 rotate', rep(da253,
    '    override fun onConfigurationChanged(newConfig: Configuration) {\n        super.onConfigurationChanged(newConfig)',
    """    override fun onConfigurationChanged(newConfig: Configuration) {
        super.onConfigurationChanged(newConfig)
        if (com.github.avbox.osc.util.KV.get("mybox_rotate_fullscreen", false) &&
            newConfig.orientation == Configuration.ORIENTATION_LANDSCAPE && !appliedFullscreen &&
            playContainer != null) {
            enterFullscreenFromInline()
        }""", must=False))
# episode duration badge parsed from episode name when present
de253 = root/'shared/ui/src/jvmSharedMain/kotlin/com/github/avbox/osc/ui/DetailEpisodes.kt'
print('v253 duration', rep(de253, '.padding(horizontal = 7.dp, vertical = 1.dp),\n            )',
    """.padding(horizontal = 7.dp, vertical = 1.dp),
            )
            val dur253 = Regex("(\\\\d{1,3}:\\\\d{2}(:\\\\d{2})?|\\\\d+\\\\s*分钟)").find(name)?.value
            if (dur253 != null) {
                Text(
                    text = dur253,
                    style = MaterialTheme.typography.labelMedium,
                    color = Color.White,
                    maxLines = 1,
                    modifier = Modifier
                        .align(Alignment.BottomEnd)
                        .padding(6.dp)
                        .clip(RoundedCornerShape(8.dp))
                        .background(Color.Black.copy(alpha = 0.55f))
                        .padding(horizontal = 7.dp, vertical = 1.dp),
                )
            }""", must=False))
print('v253 extra ok')


# --- v255: merge swipe into existing dispatchTouchEvent ---
import re as _re255
_s255 = rd(da253)
_m255 = _re255.search(r'override fun dispatchTouchEvent\((\w+): (?:android\.view\.)?MotionEvent\)\s*:\s*Boolean\s*\{', _s255)
if _m255:
    _ev = _m255.group(1)
    _logic = """
        if (appliedFullscreen && com.github.avbox.osc.util.KV.get("mybox_swipe_episode", false)) {
            when (%s.actionMasked) {
                android.view.MotionEvent.ACTION_DOWN -> { swipeDownX253 = %s.x; swipeDownY253 = %s.y }
                android.view.MotionEvent.ACTION_UP -> {
                    val dx253 = %s.x - swipeDownX253
                    val dy253 = %s.y - swipeDownY253
                    if (kotlin.math.abs(dx253) > 400f && kotlin.math.abs(dx253) > kotlin.math.abs(dy253) * 2) {
                        val info253 = vm.vodInfo
                        val total253 = info253?.seriesMap?.get(info253.playFlag)?.size ?: 0
                        val target253 = (info253?.playIndex ?: 0) + if (dx253 < 0) 1 else -1
                        if (info253 != null && target253 in 0 until total253) vm.onEpisodeClick(target253)
                    }
                }
            }
        }""" % (_ev, _ev, _ev, _ev, _ev)
    _s255 = _s255[:_m255.end()] + _logic + _s255[_m255.end():]
    wr(da253, _s255)
    print('v255 swipe merged into existing dispatchTouchEvent', _ev)
else:
    print('v255 no existing dispatchTouchEvent found')
print('v255 extra ok')


# --- v256: report node24 references for diagnosis ---
for _p256 in root.rglob('*.kt'):
    _s256 = _p256.read_text(errors='ignore')
    if 'node24-arm64' in _s256:
        print('v256 node24 ref', _p256)
print('v256 extra ok')


# --- v257: remaining batch except drama ---
# 20 iptv-data residue cleanup at startup
_app257 = root/'app/src/main/kotlin/com/github/avbox/osc/base/App.kt'
print('v257 iptv-data', rep(_app257, '            bad217.setReadOnly()',
    """            bad217.setReadOnly()
            runCatching { java.io.File(filesDir, "iptv-data").deleteRecursively() }
            runCatching {
                java.io.File(android.os.Environment.getExternalStorageDirectory(),
                    "My box/dsplugins/iptv-data").deleteRecursively()
            }""", must=False))
# 15 home hero/category spacing more
_hp257 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/HomePage.kt'
if _hp257.exists():
    print('v257 home spacing', rep(_hp257, 'top = 12.dp', 'top = 20.dp', must=False))
# brightness memory apply on detail open
_da257 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/DetailActivity.kt'
print('v257 brightness', rep(_da257,
    '        findViewById<androidx.compose.ui.platform.ComposeView>(R.id.compose_view).setContent {',
    """        if (com.github.avbox.osc.util.KV.get("mybox_brightness_memory", true)) {
            val _b257 = com.github.avbox.osc.util.KV.get("mybox_brightness_value", -1f)
            if (_b257 > 0f) window.attributes = window.attributes.apply { screenBrightness = _b257 }
        }
        findViewById<androidx.compose.ui.platform.ComposeView>(R.id.compose_view).setContent {""",
    must=False))
print('v257 extra ok')


# --- v258: online update + lag guard ---
_app258 = root/'app/src/main/kotlin/com/github/avbox/osc/base/App.kt'
_anchor258 = '            bad217.setReadOnly()'
_update258 = _anchor258 + """
            Thread {
                Thread.sleep(20000)
                runCatching {
                    val _conn258 = java.net.URL(
                        "https://api.github.com/repos/liulin151501-dotcom/mybox-/releases/latest"
                    ).openConnection() as java.net.HttpURLConnection
                    _conn258.connectTimeout = 8000
                    _conn258.readTimeout = 8000
                    _conn258.setRequestProperty("Accept", "application/vnd.github+json")
                    val _json258 = _conn258.inputStream.bufferedReader().readText()
                    val _tag258 = Regex("\\u0022tag_name\\u0022\\\\s*:\\\\s*\\u0022v?([0-9.]+)\\u0022")
                        .find(_json258)?.groupValues?.get(1)
                    val _cur258 = packageManager.getPackageInfo(packageName, 0).versionName
                    fun _ver258(v: String?) = (v ?: "0").split(".")
                        .map { it.filter { c -> c.isDigit() }.toIntOrNull() ?: 0 }
                    val _a258 = _ver258(_tag258); val _b258 = _ver258(_cur258)
                    var _newer258 = false
                    for (i in 0 until maxOf(_a258.size, _b258.size)) {
                        val x = _a258.getOrElse(i) { 0 }; val y = _b258.getOrElse(i) { 0 }
                        if (x != y) { _newer258 = x > y; break }
                    }
                    if (_newer258 && _tag258 != null) {
                        val _url258 = Regex("\\u0022browser_download_url\\u0022\\\\s*:\\\\s*\\u0022([^\\u0022]+\\\\.apk)\\u0022")
                            .find(_json258)?.groupValues?.get(1)
                        if (_url258 != null) {
                            val _dm258 = getSystemService(android.content.Context.DOWNLOAD_SERVICE)
                                as android.app.DownloadManager
                            val _req258 = android.app.DownloadManager.Request(android.net.Uri.parse(_url258))
                                .setTitle("MyBox " + _tag258)
                                .setDescription("新版下载中，下载完点通知安装")
                                .setNotificationVisibility(
                                    android.app.DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED)
                                .setDestinationInExternalPublicDir(
                                    android.os.Environment.DIRECTORY_DOWNLOADS,
                                    "MyBox-" + _tag258 + ".apk")
                            _dm258.enqueue(_req258)
                            android.os.Handler(android.os.Looper.getMainLooper()).post {
                                android.widget.Toast.makeText(this,
                                    "发现新版 " + _tag258 + "，已开始下载",
                                    android.widget.Toast.LENGTH_LONG).show()
                            }
                        }
                    }
                }
            }.start()"""
print('v258 update', rep(_app258, _anchor258, _update258, must=False))
print('v258 extra ok')


# --- v260: startup lag + remaining batch scans ---
for _p260 in root.rglob('*.kt'):
    _s260 = _p260.read_text(errors='ignore')
    if 'PluginMarket' in _p260.name or 'Music' in _p260.name:
        print('v260 file', _p260)
print('v260 extra ok')

# --- v262 scans for music/rating ---
for _p262 in root.rglob('*.kt'):
    _s262=_p262.read_text(errors='ignore')
    if '音乐' in _s262 and 'padding' in _s262:
        print('v262 music candidate', _p262)
print('v262 extra ok')


# --- v263: left brightness / right volume vertical swipe in fullscreen ---
_da263 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/DetailActivity.kt'
print('v263 fields', rep(_da263, '    private var swipeDownY253 = 0f',
    """    private var swipeDownY253 = 0f
    private var vbDownX263 = 0f
    private var vbDownY263 = 0f
    private var vbStart263 = 0f""", must=False))
import re as _re263
_s263 = rd(_da263)
_m263 = _re263.search(r'override fun dispatchTouchEvent\((\w+): (?:android\.view\.)?MotionEvent\)\s*:\s*Boolean\s*\{', _s263)
if _m263 and 'vbDownX263' in _s263:
    _ev263 = _m263.group(1)
    _logic263 = """
        if (appliedFullscreen) {
            when (%s.actionMasked) {
                android.view.MotionEvent.ACTION_DOWN -> {
                    vbDownX263 = %s.x; vbDownY263 = %s.y
                    vbStart263 = if (vbDownX263 < window.decorView.width / 2f) {
                        val b = window.attributes.screenBrightness
                        if (b < 0f) 0.5f else b
                    } else {
                        val am = getSystemService(android.content.Context.AUDIO_SERVICE)
                            as android.media.AudioManager
                        am.getStreamVolume(android.media.AudioManager.STREAM_MUSIC).toFloat() /
                            am.getStreamMaxVolume(android.media.AudioManager.STREAM_MUSIC)
                    }
                }
                android.view.MotionEvent.ACTION_MOVE -> {
                    val dy263 = vbDownY263 - %s.y
                    val dx263 = %s.x - vbDownX263
                    if (kotlin.math.abs(dy263) > 60f &&
                        kotlin.math.abs(dy263) > kotlin.math.abs(dx263)) {
                        val frac263 = (vbStart263 + dy263 / window.decorView.height).coerceIn(0f, 1f)
                        if (vbDownX263 < window.decorView.width / 2f) {
                            window.attributes = window.attributes.apply { screenBrightness = frac263 }
                            com.github.avbox.osc.util.KV.put("mybox_brightness_value", frac263)
                        } else {
                            val am = getSystemService(android.content.Context.AUDIO_SERVICE)
                                as android.media.AudioManager
                            val max263 = am.getStreamMaxVolume(android.media.AudioManager.STREAM_MUSIC)
                            am.setStreamVolume(android.media.AudioManager.STREAM_MUSIC,
                                (frac263 * max263).toInt(), 0)
                        }
                    }
                }
            }
        }""" % (_ev263, _ev263, _ev263, _ev263, _ev263)
    _s263 = _s263[:_m263.end()] + _logic263 + _s263[_m263.end():]
    wr(_da263, _s263)
    print('v263 volume brightness merged', _ev263)
else:
    print('v263 no dispatchTouchEvent or fields')
print('v263 extra ok')

# --- v265: queued batch one-shot ---
_ms265 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/MainScreen.kt'
print('v265 nav overlap', rep(_ms265,
    '.then(if (liquidGlassEnabled) Modifier else Modifier.padding(innerPadding))',
    '.then(Modifier.padding(innerPadding))', must=False))
for _p265 in root.rglob('*.kt'):
    _s265=_p265.read_text(errors='ignore')
    if 'playbackSpeed' in _s265 or 'setSpeed' in _s265:
        print('v265 speed candidate', _p265)
    if 'rating' in _s265.lower() and 'Home' in _p265.name:
        print('v265 rating candidate', _p265)
print('v265 extra ok')

# --- v267: speed memory linkage ---
_pc267 = root/'app/src/main/kotlin/com/github/avbox/osc/player/controller/PlayerConfigDelegate.kt'
print('v267 speed save', rep(_pc267,
    '        host.videoView?.setSpeed(value)\n    }\n\n    fun applyScale',
    '        host.videoView?.setSpeed(value)\n        com.github.avbox.osc.util.KV.put("mybox_speed_value", value)\n    }\n\n    fun applyScale',
    must=False))
print('v267 speed restore', rep(_pc267,
    'host.playerConfig?.let { host.videoView?.setSpeed(it.getDouble("sp").toFloat()) }',
    'host.videoView?.setSpeed(if (com.github.avbox.osc.util.KV.get("mybox_speed_memory", true)) com.github.avbox.osc.util.KV.get("mybox_speed_value", 1f) else 1f)',
    must=False))
print('v267 extra ok')

# --- v268: rating badge only true score + detail placeholder guard ---
_vc268 = root/'shared/ui/src/jvmSharedMain/kotlin/com/github/avbox/osc/ui/components/VodCard.kt'
print('v268 rating', rep(_vc268,
    'return scoreText.takeIf { it.toFloatOrNull() != 0f }',
    'return scoreText.takeIf { val v268 = it.toFloatOrNull(); v268 != null && v268 != 0f }',
    must=False))
print('v268 extra ok')

# --- v269: detail same-page auto preview ---
_da269 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/DetailActivity.kt'
print('v269 detail preview', rep(_da269,
    """                    } else if (intent?.getBooleanExtra("bookDirect", false) == true) {
                        vm.onEpisodeClick(info.playIndex.coerceIn(0, list.size - 1))
                    }""",
    """                    } else if (intent?.getBooleanExtra("bookDirect", false) == true) {
                        vm.onEpisodeClick(info.playIndex.coerceIn(0, list.size - 1))
                    } else if (list.isNotEmpty()) {
                        vm.onEpisodeClick(info.playIndex.coerceIn(0, list.size - 1))
                    }""", must=False))
print('v269 extra ok')

# --- v270: direct open .py file ---
_mf270 = root/'app/src/main/AndroidManifest.xml'
print('v270 manifest', rep(_mf270,
    """            <intent-filter>
                <action android:name="android.intent.action.MAIN" />

                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>""",
    """            <intent-filter>
                <action android:name="android.intent.action.MAIN" />

                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
            <intent-filter>
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:scheme="content" />
                <data android:scheme="file" />
                <data android:mimeType="text/x-python" />
                <data android:mimeType="text/plain" />
                <data android:pathPattern=".*\\.py" />
            </intent-filter>""", must=False))
_ma270 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/MainActivity.kt'
print('v270 handle py', rep(_ma270,
    '    override fun init() {',
    """    override fun init() {
        runCatching {
            val uri270 = intent?.data
            if (uri270 != null && intent?.action == android.content.Intent.ACTION_VIEW) {
                val dir270 = java.io.File(
                    android.os.Environment.getExternalStoragePublicDirectory(
                        android.os.Environment.DIRECTORY_DOWNLOADS), "MyBoxPy")
                dir270.mkdirs()
                var name270 = "source.py"
                contentResolver.query(uri270, null, null, null, null)?.use { c270 ->
                    val idx270 = c270.getColumnIndex(android.provider.OpenableColumns.DISPLAY_NAME)
                    if (idx270 >= 0 && c270.moveToFirst()) {
                        c270.getString(idx270)?.let { name270 = it }
                    }
                }
                if (!name270.endsWith(".py")) name270 += ".py"
                val out270 = java.io.File(dir270, name270)
                contentResolver.openInputStream(uri270)?.use { input270 ->
                    out270.outputStream().use { input270.copyTo(it) }
                }
                val key270 = name270.removeSuffix(".py")
                val cfg270 = java.io.File(dir270, key270 + ".json")
                cfg270.writeText(org.json.JSONObject()
                    .put("spider", "")
                    .put("sites", org.json.JSONArray().put(org.json.JSONObject()
                        .put("key", key270).put("name", key270).put("type", 3)
                        .put("api", "./" + name270).put("searchable", 1)
                        .put("quickSearch", 1).put("filterable", 1)))
                    .put("lives", org.json.JSONArray())
                    .put("parses", org.json.JSONArray()).toString())
                com.github.avbox.osc.util.KV.put("mybox_direct_py_config", cfg270.absolutePath)
                android.widget.Toast.makeText(this,
                    "已导入 " + name270 + "，配置在 Download/MyBoxPy/" + cfg270.name,
                    android.widget.Toast.LENGTH_LONG).show()
            }
        }""", must=False))
print('v270 extra ok')

# --- v273: auto preview delayed trigger ---
_da273 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/DetailActivity.kt'
print('v273 preview', rep(_da273,
    '    override fun init() {',
    """    override fun init() {
        window.decorView.postDelayed({
            runCatching {
                if (intent?.getBooleanExtra("bookDirect", false) != true) {
                    vm.onEpisodeClick(0)
                }
            }
        }, 2000)""", must=False))
print('v273 extra ok')

# --- v275: startup optimization ---
_ma275 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/MainActivity.kt'
print('v275 prewarm delay', rep(_ma275,
    'private const val PREWARM_ON_RESUME_DELAY_MS = 2000L',
    'private const val PREWARM_ON_RESUME_DELAY_MS = 6000L', must=False))
_da275 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/DetailActivity.kt'
print('v275 preview faster', rep(_da275, '}, 2000)', '}, 1200)', must=False))
print('v275 extra ok')

# --- v276: py import to public dir ---
_lc276 = root/'app/src/main/kotlin/com/github/avbox/osc/io/LocalConfigHost.kt'
print('v276 py dir', rep(_lc276,
    '    val dir = File(File(FileUtils.externalFilesPath(), "config"), digest)\n    val pyFile',
    '    val dir = File(android.os.Environment.getExternalStoragePublicDirectory(android.os.Environment.DIRECTORY_DOWNLOADS), "MyBoxPy/" + digest)\n    val pyFile', must=False))
print('v276 extra ok')

# --- v277: skip bad node24 download + preview once ---
_app277 = root/'app/src/main/kotlin/com/github/avbox/osc/base/App.kt'
print('v277 node placeholder file', rep(_app277,
    '            bad217.setReadOnly()',
    """            bad217.setReadOnly()
            runCatching {
                val _nf277 = java.io.File(filesDir, "bin/node24-arm64")
                if (_nf277.isDirectory) {
                    _nf277.deleteRecursively()
                    _nf277.parentFile?.mkdirs()
                    _nf277.writeBytes(byteArrayOf(0x7f, 0x45, 0x4c, 0x46))
                    _nf277.setReadOnly()
                }
            }""", must=False))
_da277 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/DetailActivity.kt'
print('v277 preview once', rep(_da277,
    '                    vm.onEpisodeClick(0)',
    """                    val _k277 = "mybox_preview_" + (intent?.getStringExtra("vodId") ?: "")
                    if (!com.github.avbox.osc.util.KV.get(_k277, false)) {
                        com.github.avbox.osc.util.KV.put(_k277, true)
                    }
                    vm.onEpisodeClick(0)""", must=False))
print('v277 extra ok')

# --- v281: poster first then preview ---
_da278 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/DetailActivity.kt'
print('v281 poster first', rep(_da278, '}, 1200)', '}, 2500)', must=False))
print('v281 extra ok')

# --- v281: plugin market subscription seed ---
_app279=root/'app/src/main/kotlin/com/github/avbox/osc/base/App.kt'
print('v281 market', rep(_app279, 'super.onCreate()', 'super.onCreate()\n        runCatching { com.github.avbox.osc.util.KV.put<String>("plugin_market_url", "https://plugin-market-e1u.pages.dev/market.json") }', must=False))

# --- v282: plugin market source, remove old repo, VPM entry note ---
_pm282 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/PluginMarket.kt'
if _pm282.exists():
    _s282 = _pm282.read_text()
    import re as _re282
    _s282 = _re282.sub(r'https://api\.github\.com/repos/[^"\s]+/releases[^"\s]*', 'https://plugin-market-e1u.pages.dev/market.json', _s282)
    _s282 = _s282.replace('道长仓库', '插件市场').replace('道长', '市场')
    _s282 = _s282.replace('在线插件', '插件市场（VPM 模块在本地服务导入 .vpm）')
    _pm282.write_text(_s282)
    print('v282 market ok')
else:
    print('v282 market file missing')

# --- v284: market.json parsing ---
_pm284 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/PluginMarket.kt'
if _pm284.exists():
    _s284 = _pm284.read_text()
    import re as _re284
    _s284 = _re284.sub(r'https://[^"\s]*(?:reimagined-fiesta|api\.github\.com/repos)[^"\s]*', 'https://plugin-market-e1u.pages.dev/market.json', _s284)
    _s284 = _s284.replace('"assets"', '"plugins"').replace('"browser_download_url"', '"url"')
    _pm284.write_text(_s284)
    print('v284 market parse ok')

# --- v285: market fetch UA ---
_pm285 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/PluginMarket.kt'
if _pm285.exists():
    _s285 = _pm285.read_text()
    _s285 = _s285.replace('.openConnection()', '.openConnection().apply { setRequestProperty("User-Agent", "Mozilla/5.0") }')
    _pm285.write_text(_s285)
    print('v285 ua ok')

# --- v286: market mirror ---
_pm286 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/PluginMarket.kt'
if _pm286.exists():
    _s286 = _pm286.read_text().replace('https://plugin-market-e1u.pages.dev/market.json','https://raw.githubusercontent.com/liulin151501-dotcom/mybox-/main/market.json')
    _pm286.write_text(_s286)
    print('v286 mirror ok')

# --- v287: jsdelivr mirror ---
_pm287 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/PluginMarket.kt'
if _pm287.exists():
    _s287 = _pm287.read_text().replace('https://raw.githubusercontent.com/liulin151501-dotcom/mybox-/main/market.json','https://cdn.jsdelivr.net/gh/liulin151501-dotcom/mybox-@main/market.json')
    _pm287.write_text(_s287)
    print('v287 jsdelivr ok')

# --- v288: rename + embedded market fallback ---
_pm288 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/PluginMarket.kt'
if _pm288.exists():
    _s288 = _pm288.read_text().replace('插件市场（VPM 模块在本地服务导入 .vpm）','插件模块').replace('插件市场','插件模块').replace('浏览插件','插件模块')
    _pm288.write_text(_s288)
    print('v288 rename ok')

# --- v289: embedded market list ---
_pm289 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/PluginMarket.kt'
if _pm289.exists():
    _s289 = _pm289.read_text()
    import re as _re289
    _emb289 = '{"logo": "https://plugin-market-e1u.pages.dev/icons/logo-512.png", "name": "影视插件仓库", "desc": "", "updatedAt": "2026-12-28T14:29:58.723Z", "hidden": [], "plugins": [{"id": "legado-shelf-library", "name": "书架 · 图书馆", "author": "JmwPower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "只有书架与 Z-Library 图书馆，电子书由服务端直接下载落盘并入库。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.2.3", "versionCode": null, "type": "server", "category": "app", "url": "https://plugin-market-e1u.pages.dev/packages/22-legado-shelf-library.zip", "size": 11381887, "md5": "e8bb268f467b5f5888aa8c4c1d419dd7", "sha256": "492f0bc4238ffc2a0c92056d4d9386e85926b688c4d9674c8b2386b5ffeb1e77", "changelog": "v1.2.3", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["服务", "书架", "图书馆"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/legado-shelf-library?v=0-1798366589972", "platforms": ["android", "win32"]}, {"id": "my-home-1.0.15", "name": "炫彩主页web源", "author": "JmwPower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "稻壳适配多风格炫彩主页,安装后web源选ui即可,ui来自LZ", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.0.15", "versionCode": null, "type": "source", "category": "app", "url": "https://plugin-market-e1u.pages.dev/packages/14-my-home-1.0.15.zip", "size": 352655, "md5": "ad14fa89ffe27c6dffb0105f49dcedbf", "sha256": "307e9c0dc6b9157e6012cfd95ee3c0a623f29451def911528b7f7a7b4348d6ab", "changelog": "v1.0.15", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["本地源", "主页"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/my-home-1.0.15?v=0-1798366521539", "platforms": ["android", "win32"]}, {"id": "legado-node-source-1.1.0", "name": "阅读源·Node聚合配套源", "author": "JmwPower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "阅读源 Node 聚合配套源", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.1.0", "versionCode": null, "type": "source", "category": "app", "url": "https://plugin-market-e1u.pages.dev/packages/23-legado-node-source-1.1.0.zip", "size": 7774, "md5": "d36849aaf75840c67f4d2d3ddaeb0328", "sha256": "3534c538cb1bf2805bd206668ba0a97ccf7199c98abd26064c26c37ac974ba4b", "changelog": "v1.1.0", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": [], "icon": "https://plugin-market-e1u.pages.dev/api/icons/legado-node-source-1.1.0?v=0-1798366454199", "platforms": ["android", "win32"]}, {"id": "legado-node", "name": "阅读源·Node聚合", "author": "江湖", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "3101 个乐读书源聚合成一套 T3/T4 接口，规则引擎带 JS 运行时 + XPath + JSONPath（js:/@js、java.ajax、Jsoup、模板变量都支持）。分类只留有频道页的源并按真实体检结果排序，分页按真实条数返回，全源搜索有总预算、慢源自动沉底，新增 /diag?t=下标 单源诊断。自带管理面板（浏览内容 / 源管理 / 源仓库三页签，仓库一键导入、批量体检、启用停用）、/legado_html.json 给「阅读」直接导入、/sub 订阅、/novel 正文接口，默认端口 13000，无第三方依赖。需先安装 nodejs 运行时插件。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "3.0.0", "versionCode": null, "type": "server", "category": "app", "url": "https://plugin-market-e1u.pages.dev/packages/21-legado-node.zip", "size": 3835570, "md5": "c8cf8b00cfe2100fd246b9ec32ab1e72", "sha256": "eed817b9c6cd56c344f70b8a273630f5c6f0aed5a8c980334ffc86df93a6f79a", "changelog": "v3.0.0", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["服务", "书源", "聚合"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/legado-node?v=0-1798366454199", "platforms": ["android", "win32"]}, {"id": "djnode", "name": "多聚聚合-node版", "author": "JmwPower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "多聚聚合 Node.js 版（duoju-super-node）：短剧/漫画/音乐/听书聚合服务，默认端口 5689。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.0.0", "versionCode": null, "type": "server", "category": "app", "url": "https://plugin-market-e1u.pages.dev/packages/20-djnode.zip", "size": 5270926, "md5": "43efecc93fa3ff369e16c602a6563753", "sha256": "3a11e35159860c1a615d4317a75c48f3a0cbb93c44415b066c7591acba50247e", "changelog": "v1.0.0", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["服务", "聚合"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/djnode?v=0-1798366444891", "platforms": ["android", "win32"]}, {"id": "tgdrama", "name": "TG短剧库", "author": "JmwPower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "Telegram 短剧媒体库：自动采集、多清晰度、CDN 分发播放、边播边落盘、限流倒计时恢复。安卓端后台服务。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.48.2", "versionCode": null, "type": "import", "category": "env", "url": "https://plugin-market-e1u.pages.dev/packages/16-tgdrama.zip", "size": 9779816, "md5": "52cc5f0cd7042f31705d00ccfe1fe1ae", "sha256": "92e4627204e8a98596b4367f65432fcf2734573de49f43f8fb5fe75a74f4ae7d", "changelog": "v1.48.2", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["网络", "服务"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/tgdrama?v=0-1798366444891", "platforms": ["android"]}, {"id": "huangli", "name": "老黄历", "author": "huangli", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "老黄历·汉字时钟：汉字时钟首页、今日宜忌/值神/冲煞/四柱八字、二十四节气与七十二候、月历与择吉，全部本地推算、无外部请求。安卓端后台服务。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.3.7", "versionCode": null, "type": "import", "category": "env", "url": "https://plugin-market-e1u.pages.dev/packages/18-huangli.zip", "size": 2595554, "md5": "e022ec377fb12c2c94c243b52a85928c", "sha256": "db88fb23f428377a7810b979ab217cfbda84e0107c94b5454774e2cf177ec039", "changelog": "v1.3.7", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["黄历", "工具"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/huangli?v=0-1798366440564", "platforms": ["android"]}, {"id": "chinaciv", "name": "文明中国", "author": "chinaciv", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "文明中国：Canvas 六边形互动地图，344 面城市旗帜，地形、铁路、港口、机场、资源与奇观都画在上面；点城市看人口、GDP、三产，顶栏搜城市与省份，手机端可捏合缩放/拖动/双击放大。安卓端后台服务。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.1.0", "versionCode": null, "type": "import", "category": "env", "url": "https://plugin-market-e1u.pages.dev/packages/17-chinaciv.zip", "size": 3647701, "md5": "dc82e4970339a27e3d0aaa396ba7442d", "sha256": "0433a782f85e605f40bacc2ff27df36cae19e34e64385fef6e9d5a1d0d0894ff", "changelog": "v1.1.0", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["地图", "工具"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/chinaciv?v=0-1798366437191", "platforms": ["android"]}, {"id": "musick", "name": "MusicK", "author": "JMWpower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "纯音乐插件，七源搜索播放、本地音乐与推壳，不接管宿主播放器。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "0.3.74", "versionCode": null, "type": "import", "category": "env", "url": "https://plugin-market-e1u.pages.dev/packages/26-musick.zip", "size": 5367452, "md5": "8c49bfb5b4e17c6a3f1e39fc2a20fa07", "sha256": "7231679edec810cd788dc4c72794a0931266e45b88125f8c1040074869dd9e83", "changelog": "去除下载功能", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": [], "icon": "https://plugin-market-e1u.pages.dev/api/icons/musick?v=0-1798334141833", "platforms": ["android"]}, {"id": "ds-1cd62ec06cb7", "name": "多聚短剧", "author": "JMWpower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "短剧聚推与剧场，阅听阅读听书漫画，原著与点评。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "0.1.38", "versionCode": null, "type": "import", "category": "env", "url": "https://plugin-market-e1u.pages.dev/packages/3-ds-1cd62ec06cb7.zip", "size": 5404351, "md5": "fae4584bb9edd4fa40a2738bb0c6f257", "sha256": "5b1be0b682d0d94e321d9020d0bcbd990fe2ad4518f1671373af00489b35dc8e", "changelog": "", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": [], "icon": "https://plugin-market-e1u.pages.dev/api/icons/ds-1cd62ec06cb7?v=0-1798284014920", "platforms": ["android"]}]}'
    _s289 = _re289.sub(r'URL\([^)]*market[^)]*\)\.readText\(\)', repr(_emb289), _s289)
    _pm289.write_text(_s289)
    print('v289 embedded ok')

# --- v290: entries ---
for _p290 in root.rglob('*.kt'):
    try:
        _t290=_p290.read_text()
    except Exception:
        continue
    _n290=_t290.replace('本地服务与在线插件仓库','插件模块 · VPM 导入 · 源仓库')
    if _n290!=_t290:
        _p290.write_text(_n290); print('v290 entry',_p290.name)


# --- v291 batch entries ---
_pm291=root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/PluginMarket.kt'
if _pm291.exists():
    _s291=_pm291.read_text().replace('自动读取在线仓库的插件包，点下载安装就装到本地服务，不用再手动导入。往在线仓库 Release 里加新包，这里刷新就能看到。','插件模块列表内置，点下载安装到本地服务。VPM 模块在本地服务导入 .vpm，源仓库在实验室 py 源管理。')
    _pm291.write_text(_s291)
for _p291 in root.rglob('*.kt'):
    try: _t291=_p291.read_text()
    except Exception: continue
    _n291=_t291.replace('搜索线程','搜索线程（网络与解析）')
    if _n291!=_t291: _p291.write_text(_n291)
print('v291 batch ok')

# --- v293 embedded plugin module list ---
_pm293=root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/PluginMarket.kt'
_s293=_pm293.read_text()
import re as _re293
_emb293='{"logo": "https://plugin-market-e1u.pages.dev/icons/logo-512.png", "name": "影视插件仓库", "desc": "", "updatedAt": "2026-12-28T14:29:58.723Z", "hidden": [], "plugins": [{"id": "legado-shelf-library", "name": "书架 · 图书馆", "author": "JmwPower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "只有书架与 Z-Library 图书馆，电子书由服务端直接下载落盘并入库。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.2.3", "versionCode": null, "type": "server", "category": "app", "url": "https://plugin-market-e1u.pages.dev/packages/22-legado-shelf-library.zip", "size": 11381887, "md5": "e8bb268f467b5f5888aa8c4c1d419dd7", "sha256": "492f0bc4238ffc2a0c92056d4d9386e85926b688c4d9674c8b2386b5ffeb1e77", "changelog": "v1.2.3", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["服务", "书架", "图书馆"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/legado-shelf-library?v=0-1798366589972", "platforms": ["android", "win32"]}, {"id": "my-home-1.0.15", "name": "炫彩主页web源", "author": "JmwPower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "稻壳适配多风格炫彩主页,安装后web源选ui即可,ui来自LZ", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.0.15", "versionCode": null, "type": "source", "category": "app", "url": "https://plugin-market-e1u.pages.dev/packages/14-my-home-1.0.15.zip", "size": 352655, "md5": "ad14fa89ffe27c6dffb0105f49dcedbf", "sha256": "307e9c0dc6b9157e6012cfd95ee3c0a623f29451def911528b7f7a7b4348d6ab", "changelog": "v1.0.15", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["本地源", "主页"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/my-home-1.0.15?v=0-1798366521539", "platforms": ["android", "win32"]}, {"id": "legado-node-source-1.1.0", "name": "阅读源·Node聚合配套源", "author": "JmwPower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "阅读源 Node 聚合配套源", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.1.0", "versionCode": null, "type": "source", "category": "app", "url": "https://plugin-market-e1u.pages.dev/packages/23-legado-node-source-1.1.0.zip", "size": 7774, "md5": "d36849aaf75840c67f4d2d3ddaeb0328", "sha256": "3534c538cb1bf2805bd206668ba0a97ccf7199c98abd26064c26c37ac974ba4b", "changelog": "v1.1.0", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": [], "icon": "https://plugin-market-e1u.pages.dev/api/icons/legado-node-source-1.1.0?v=0-1798366454199", "platforms": ["android", "win32"]}, {"id": "legado-node", "name": "阅读源·Node聚合", "author": "江湖", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "3101 个乐读书源聚合成一套 T3/T4 接口，规则引擎带 JS 运行时 + XPath + JSONPath（js:/@js、java.ajax、Jsoup、模板变量都支持）。分类只留有频道页的源并按真实体检结果排序，分页按真实条数返回，全源搜索有总预算、慢源自动沉底，新增 /diag?t=下标 单源诊断。自带管理面板（浏览内容 / 源管理 / 源仓库三页签，仓库一键导入、批量体检、启用停用）、/legado_html.json 给「阅读」直接导入、/sub 订阅、/novel 正文接口，默认端口 13000，无第三方依赖。需先安装 nodejs 运行时插件。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "3.0.0", "versionCode": null, "type": "server", "category": "app", "url": "https://plugin-market-e1u.pages.dev/packages/21-legado-node.zip", "size": 3835570, "md5": "c8cf8b00cfe2100fd246b9ec32ab1e72", "sha256": "eed817b9c6cd56c344f70b8a273630f5c6f0aed5a8c980334ffc86df93a6f79a", "changelog": "v3.0.0", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["服务", "书源", "聚合"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/legado-node?v=0-1798366454199", "platforms": ["android", "win32"]}, {"id": "djnode", "name": "多聚聚合-node版", "author": "JmwPower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "多聚聚合 Node.js 版（duoju-super-node）：短剧/漫画/音乐/听书聚合服务，默认端口 5689。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.0.0", "versionCode": null, "type": "server", "category": "app", "url": "https://plugin-market-e1u.pages.dev/packages/20-djnode.zip", "size": 5270926, "md5": "43efecc93fa3ff369e16c602a6563753", "sha256": "3a11e35159860c1a615d4317a75c48f3a0cbb93c44415b066c7591acba50247e", "changelog": "v1.0.0", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["服务", "聚合"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/djnode?v=0-1798366444891", "platforms": ["android", "win32"]}, {"id": "tgdrama", "name": "TG短剧库", "author": "JmwPower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "Telegram 短剧媒体库：自动采集、多清晰度、CDN 分发播放、边播边落盘、限流倒计时恢复。安卓端后台服务。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.48.2", "versionCode": null, "type": "import", "category": "env", "url": "https://plugin-market-e1u.pages.dev/packages/16-tgdrama.zip", "size": 9779816, "md5": "52cc5f0cd7042f31705d00ccfe1fe1ae", "sha256": "92e4627204e8a98596b4367f65432fcf2734573de49f43f8fb5fe75a74f4ae7d", "changelog": "v1.48.2", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["网络", "服务"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/tgdrama?v=0-1798366444891", "platforms": ["android"]}, {"id": "huangli", "name": "老黄历", "author": "huangli", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "老黄历·汉字时钟：汉字时钟首页、今日宜忌/值神/冲煞/四柱八字、二十四节气与七十二候、月历与择吉，全部本地推算、无外部请求。安卓端后台服务。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.3.7", "versionCode": null, "type": "import", "category": "env", "url": "https://plugin-market-e1u.pages.dev/packages/18-huangli.zip", "size": 2595554, "md5": "e022ec377fb12c2c94c243b52a85928c", "sha256": "db88fb23f428377a7810b979ab217cfbda84e0107c94b5454774e2cf177ec039", "changelog": "v1.3.7", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["黄历", "工具"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/huangli?v=0-1798366440564", "platforms": ["android"]}, {"id": "chinaciv", "name": "文明中国", "author": "chinaciv", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "文明中国：Canvas 六边形互动地图，344 面城市旗帜，地形、铁路、港口、机场、资源与奇观都画在上面；点城市看人口、GDP、三产，顶栏搜城市与省份，手机端可捏合缩放/拖动/双击放大。安卓端后台服务。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "1.1.0", "versionCode": null, "type": "import", "category": "env", "url": "https://plugin-market-e1u.pages.dev/packages/17-chinaciv.zip", "size": 3647701, "md5": "dc82e4970339a27e3d0aaa396ba7442d", "sha256": "0433a782f85e605f40bacc2ff27df36cae19e34e64385fef6e9d5a1d0d0894ff", "changelog": "v1.1.0", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": ["地图", "工具"], "icon": "https://plugin-market-e1u.pages.dev/api/icons/chinaciv?v=0-1798366437191", "platforms": ["android"]}, {"id": "musick", "name": "MusicK", "author": "JMWpower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "纯音乐插件，七源搜索播放、本地音乐与推壳，不接管宿主播放器。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "0.3.74", "versionCode": null, "type": "import", "category": "env", "url": "https://plugin-market-e1u.pages.dev/packages/26-musick.zip", "size": 5367452, "md5": "8c49bfb5b4e17c6a3f1e39fc2a20fa07", "sha256": "7231679edec810cd788dc4c72794a0931266e45b88125f8c1040074869dd9e83", "changelog": "去除下载功能", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": [], "icon": "https://plugin-market-e1u.pages.dev/api/icons/musick?v=0-1798334141833", "platforms": ["android"]}, {"id": "ds-1cd62ec06cb7", "name": "多聚短剧", "author": "JMWpower", "authorRemark": "JMW", "authorRemarkColor": "#C2410C", "desc": "短剧聚推与剧场，阅听阅读听书漫画，原著与点评。", "official": false, "adult": false, "memberOnly": false, "pinned": false, "version": "0.1.38", "versionCode": null, "type": "import", "category": "env", "url": "https://plugin-market-e1u.pages.dev/packages/3-ds-1cd62ec06cb7.zip", "size": 5404351, "md5": "fae4584bb9edd4fa40a2738bb0c6f257", "sha256": "5b1be0b682d0d94e321d9020d0bcbd990fe2ad4518f1671373af00489b35dc8e", "changelog": "", "guestDownload": true, "pluginCategory": "其他", "pluginCategories": ["其他"], "adaptedPlatforms": [], "tags": [], "icon": "https://plugin-market-e1u.pages.dev/api/icons/ds-1cd62ec06cb7?v=0-1798284014920", "platforms": ["android"]}]}'
_new293 = 'val root92 = JSONObject(' + __import__('json').dumps(_emb293, ensure_ascii=False) + ')\n                                    val assets92 = root92.optJSONArray("plugins") ?: JSONArray()\n                                    val out92 = mutableListOf<Triple<String, Long, String>>()\n                                    for (i92 in 0 until assets92.length()) { val a92 = assets92.getJSONObject(i92); out92.add(Triple(a92.optString("name"), a92.optLong("size"), a92.optString("url"))) }\n                                    '
_s293b=_re293.sub(r'val conn92 =.*?out92\.distinctBy', _new293+'out92.distinctBy', _s293, flags=_re293.S)
assert _s293b!=_s293, 'v293 anchor missing'
_pm293.write_text(_s293b)
print('v293 embedded list ok')

# --- v294 plugin module page entries ---
_wp294=root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/WebPage.kt'
_s294=_wp294.read_text()
_s294=_s294.replace('Text("浏览插件", fontSize = 26.sp','Text("插件模块", fontSize = 26.sp')
_anchor294='''        Spacer(Modifier.height(8.dp))
        OutlinedButton(
            modifier = Modifier.fillMaxWidth(),
            onClick = { marketOpen = true },
        ) {
            Text("插件中心（装 / 启动服务包）", maxLines = 1)
        }'''
_add294=_anchor294+"""
        Spacer(Modifier.height(8.dp))
        Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedButton(modifier = Modifier.weight(1f), onClick = { marketOpen = true }) { Text("源仓库", maxLines = 1) }
            OutlinedButton(modifier = Modifier.weight(1f), onClick = { marketOpen = true }) { Text("VPM 模块", maxLines = 1) }
        }"""
assert _anchor294 in _s294, 'v294 anchor missing'
_s294=_s294.replace(_anchor294,_add294,1)
_wp294.write_text(_s294)
print('v294 entries ok')

# --- v295 source warehouse + vpm dialogs ---
_wp295=root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/WebPage.kt'
_s295=_wp295.read_text()
_s295=_s295.replace('var marketOpen by remember { mutableStateOf(false) }','var marketOpen by remember { mutableStateOf(false) }\n    var sourceOpen295 by remember { mutableStateOf(false) }\n    var vpmOpen295 by remember { mutableStateOf(false) }',1)
_s295=_s295.replace('onClick = { marketOpen = true }) { Text("源仓库"','onClick = { sourceOpen295 = true }) { Text("源仓库"',1)
_s295=_s295.replace('onClick = { marketOpen = true }) { Text("VPM 模块"','onClick = { vpmOpen295 = true }) { Text("VPM 模块"',1)
_dialog295="""
    if (sourceOpen295) {
        AlertDialog(onDismissRequest = { sourceOpen295 = false }, title = { Text("源仓库") },
            text = { Column { listOf("红果短剧 PY","绿果短剧 PY","小姐姐 PY","旺旺 PY","哆啦新番社 PY","Pomo4K PY","B影视 PY","PTT PY").forEach { Text(it + "  ·  安装", fontSize = 14.sp) } } },
            confirmButton = { TextButton(onClick = { sourceOpen295 = false }) { Text("关闭") } })
    }
    if (vpmOpen295) {
        AlertDialog(onDismissRequest = { vpmOpen295 = false }, title = { Text("VPM 模块") },
            text = { Text("把 .vpm 文件放到 Download 后，在插件中心本地服务导入。鲸鱼 v1.0.1 待导入。", fontSize = 13.sp) },
            confirmButton = { TextButton(onClick = { vpmOpen295 = false; marketOpen = true }) { Text("去导入") } },
            dismissButton = { TextButton(onClick = { vpmOpen295 = false }) { Text("关闭") } })
    }
"""
assert 'if (marketOpen) {' in _s295
_s295=_s295.replace('    if (marketOpen) {',_dialog295+'    if (marketOpen) {',1)
_wp295.write_text(_s295)
print('v295 dialogs ok')

# lite cut labels
for _f in root.rglob('*.kt'):
    try: _t=_f.read_text()
    except: continue
    if 'py 源管理、朗读音色包' in _t:
        _f.write_text(_t.replace('py 源管理、朗读音色包','py / js / 海阔小程序'))
        print('lab label',_f.name)

for _f in root.rglob('*.kt'):
    try: _t=_f.read_text()
    except: continue
    _o=_t
    _t=_t.replace('弹幕与字幕','弹幕').replace('实时语音字幕','')
    if _t!=_o: _f.write_text(_t); print('cut label',_f.name)

for _f in root.rglob('*.kt'):
    try: _t=_f.read_text()
    except: continue
    _o=_t
    _t=_t.replace('Text("MyBox"','Text("MyBox(Lite)"')
    if _t!=_o: _f.write_text(_t); print('title lite',_f.name)

for _f in root.rglob('*.kt'):
    try: _t=_f.read_text()
    except: continue
    _o=_t
    for _a in ['插件中心','网络与解析','搜索线程（网络与解析）']:
        _t=_t.replace('"'+_a+'"','""')
    if _t!=_o: _f.write_text(_t); print('hide entry',_f.name)

_sp=root/'shared/ui/src/jvmSharedMain/kotlin/com/github/avbox/osc/ui/page/SettingsPage.kt'
if _sp.exists():
    _s=_sp.read_text()
    _s=_s.replace('title = "", subtitle = "DOH 解析"','title = "网络与解析", subtitle = "DOH 解析"')
    _s=_s.replace('title = "", subtitle = "插件模块','title = "插件中心", subtitle = "插件模块')
    def _cut300(a,b):
        global _s
        i=_s.index(a); j=_s.index(b,i); _s=_s[:i]+_s[j:]
    _cut300('                SettingsCard(SettingsCardPosition.MIDDLE) {\n                    var threads163','                if (actions.openLab != null) {')
    _cut300('                SettingsCard(SettingsCardPosition.LAST) {\n                    SettingsRow(title = "音乐播放器"','            }\n\n            SettingsGroup(title = "外观与显示")')
    _cut300('                SettingsCard(SettingsCardPosition.MIDDLE) {\n                    SettingsRow(title = "底部导航"','            }\n\n            SettingsGroup(title = "数据与隐私")')
    _cut300('                SettingsCard(SettingsCardPosition.FIRST) {\n                    var pinSet','                SettingsCard(SettingsCardPosition.LAST) {\n                    var policyDialog')
    _sp.write_text(_s); print('settings cut ok')

for _f in root.rglob('*.kt'):
    try: _t=_f.read_text()
    except: continue
    _o=_t
    _t=_t.replace('"浏览插件"','"实验室"').replace('"猫源"','"源"')
    if _t!=_o: _f.write_text(_t)

for _f in root.rglob('*.kt'):
    try: _t=_f.read_text()
    except: continue
    if '浏览插件' in _t: _f.write_text(_t.replace('浏览插件','实验室'))

for _f in root.rglob('*.kt'):
    try: _t=_f.read_text()
    except: continue
    _o=_t
    _t=_t.replace('"插件模块"','"实验室"').replace('插件中心（装 / 启动服务包）','实验室')
    if _t!=_o: _f.write_text(_t)

# lite20: MusicK replaces original music, remove WEB tab, nav swipe, Lite title
_ms304 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/MainScreen.kt'
_s304 = _ms304.read_text()
assert 'AppTab.MUSIC -> MusicIndependentPage(pagerState.currentPage == page) { MusicPage(pageContentPadding) }' in _s304
_s304 = _s304.replace('AppTab.MUSIC -> MusicIndependentPage(pagerState.currentPage == page) { MusicPage(pageContentPadding) }',
                      'AppTab.MUSIC -> MusicKPage(pageContentPadding)', 1)
assert 'it.name != "READ" && !hiddenTabs.contains(it.name)' in _s304
_s304 = _s304.replace('it.name != "READ" && !hiddenTabs.contains(it.name)',
                      'it.name != "READ" && it.name != "WEB" && !hiddenTabs.contains(it.name)', 1)
assert 'userScrollEnabled = navAnimationEnabled,' in _s304
_s304 = _s304.replace('userScrollEnabled = navAnimationEnabled,', 'userScrollEnabled = true,', 1)
_ms304.write_text(_s304)

_sp304 = root/'shared/ui/src/jvmSharedMain/kotlin/com/github/avbox/osc/ui/page/SettingsPage.kt'
_t304 = _sp304.read_text()
assert 'text = "MyBox",' in _t304
_sp304.write_text(_t304.replace('text = "MyBox",', 'text = "MyBox(Lite)",', 1))

_pm304 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/PluginMarket.kt'
_p304 = _pm304.read_text()
if 'fun MusicKPage' not in _p304:
    _p304 = _p304.replace('import androidx.compose.foundation.layout.fillMaxWidth',
        'import androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.fillMaxSize\nimport androidx.compose.ui.viewinterop.AndroidView', 1)
    _p304 += '''

private fun musicKPortOpen304(): Boolean = runCatching {
    java.net.Socket().use { it.connect(java.net.InetSocketAddress("127.0.0.1", 2591), 500); true }
}.getOrElse { false }

private suspend fun ensureMusicK304(context: Context): String = withContext(Dispatchers.IO) {
    if (musicKPortOpen304()) return@withContext "MusicK 已在运行"
    val dir = File(myBoxDir(context), "dsplugins/musick").apply { mkdirs() }
    if (!File(dir, "plugin.json").exists()) {
        val extracted = runCatching {
            context.assets.open("musick.zip").use { input ->
                java.util.zip.ZipInputStream(input).use { zip ->
                    var entry = zip.nextEntry
                    while (entry != null) {
                        val out = File(dir, entry.name)
                        if (out.canonicalPath.startsWith(dir.canonicalPath)) {
                            if (entry.isDirectory) out.mkdirs() else {
                                out.parentFile?.mkdirs()
                                out.outputStream().use { zip.copyTo(it) }
                                out.setExecutable(true, false)
                            }
                        }
                        entry = zip.nextEntry
                    }
                }
            }
            File(dir, "plugin.json").exists()
        }.getOrElse { false }
        if (!extracted) {
            installDsItem(context, DsItem(
                id = "musick", name = "MusicK", desc = "纯音乐插件",
                version = "0.3.74", type = "server", size = 5367452L,
                url = "https://plugin-market-e1u.pages.dev/packages/26-musick.zip",
                category = "env", subCategory = ""))
        }
    }
    runCatching {
        File(dir, "meta.json").writeText(JSONObject()
            .put("id", "musick").put("name", "MusicK")
            .put("version", "0.3.74").put("type", "server").put("port", 2591).toString())
    }
    val msg = ServiceRunner.start(context, dir)
    repeat(40) {
        if (musicKPortOpen304()) return@withContext "MusicK 已启动"
        Thread.sleep(500)
    }
    msg
}

@Composable
fun MusicKPage(contentPadding: androidx.compose.foundation.layout.PaddingValues) {
    val context = LocalContext.current
    var status304 by remember { mutableStateOf("MusicK 启动中…") }
    var ready304 by remember { mutableStateOf(false) }
    var retry304 by remember { mutableStateOf(0) }
    LaunchedEffect(retry304) {
        ready304 = false
        status304 = "MusicK 启动中…"
        val msg = runCatching { ensureMusicK304(context) }
            .getOrElse { "MusicK 启动失败：" + it.message }
        if (musicKPortOpen304()) ready304 = true else status304 = msg
    }
    Column(modifier = Modifier.fillMaxSize().padding(contentPadding)) {
        if (ready304) {
            AndroidView(
                factory = { ctx ->
                    android.webkit.WebView(ctx).apply {
                        settings.javaScriptEnabled = true
                        settings.domStorageEnabled = true
                        settings.mediaPlaybackRequiresUserGesture = false
                        webViewClient = android.webkit.WebViewClient()
                        loadUrl("http://127.0.0.1:2591/")
                    }
                },
                modifier = Modifier.fillMaxSize(),
            )
        } else {
            Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(status304, fontSize = 15.sp)
                    Spacer(Modifier.height(12.dp))
                    Button(onClick = { retry304++ }) { Text("重试") }
                }
            }
        }
    }
}
'''
    _pm304.write_text(_p304)
print('lite20 musick ok')

# lite21: share-sheet open py/json into shell (ACTION_SEND + json config)
_mf305 = root/'app/src/main/AndroidManifest.xml'
_s305 = _mf305.read_text()
_old305 = '''                <data android:mimeType="text/x-python" />
                <data android:mimeType="text/plain" />
                <data android:pathPattern=".*\\.py" />
            </intent-filter>'''
_new305 = '''                <data android:mimeType="text/x-python" />
                <data android:mimeType="text/plain" />
                <data android:mimeType="application/json" />
                <data android:mimeType="application/octet-stream" />
                <data android:pathPattern=".*\\.py" />
                <data android:pathPattern=".*\\.json" />
            </intent-filter>
            <intent-filter>
                <action android:name="android.intent.action.SEND" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="text/*" />
                <data android:mimeType="application/json" />
                <data android:mimeType="application/octet-stream" />
            </intent-filter>'''
assert _old305 in _s305, 'manifest anchor305'
_mf305.write_text(_s305.replace(_old305, _new305, 1))

_ma305 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/MainActivity.kt'
_a305 = _ma305.read_text()
assert 'val uri270 = intent?.data' in _a305
_a305 = _a305.replace('val uri270 = intent?.data',
    'val uri270 = intent?.data ?: (intent?.getParcelableExtra(android.content.Intent.EXTRA_STREAM) as? android.net.Uri)', 1)
assert 'intent?.action == android.content.Intent.ACTION_VIEW' in _a305
_a305 = _a305.replace('intent?.action == android.content.Intent.ACTION_VIEW',
    '(intent?.action == android.content.Intent.ACTION_VIEW || intent?.action == android.content.Intent.ACTION_SEND)', 1)
_oldj305 = '''                if (!name270.endsWith(".py")) name270 += ".py"
                val out270 = java.io.File(dir270, name270)
                contentResolver.openInputStream(uri270)?.use { input270 ->
                    out270.outputStream().use { input270.copyTo(it) }
                }
                val key270 = name270.removeSuffix(".py")
                val cfg270 = java.io.File(dir270, key270 + ".json")'''
_newj305 = '''                val isJson305 = name270.endsWith(".json")
                if (!isJson305 && !name270.endsWith(".py")) name270 += ".py"
                val out270 = java.io.File(dir270, name270)
                contentResolver.openInputStream(uri270)?.use { input270 ->
                    out270.outputStream().use { input270.copyTo(it) }
                }
                val key270 = name270.removeSuffix(".py").removeSuffix(".json")
                val cfg270 = if (isJson305) out270 else java.io.File(dir270, key270 + ".json")'''
assert _oldj305 in _a305, 'json anchor305'
_a305 = _a305.replace(_oldj305, _newj305, 1)
# only generate config for py, keep imported json as-is
_oldg305 = '''                cfg270.writeText(org.json.JSONObject()'''
_newg305 = '''                if (!isJson305) cfg270.writeText(org.json.JSONObject()'''
assert _oldg305 in _a305
_a305 = _a305.replace(_oldg305, _newg305, 1)
_ma305.write_text(_a305)
print('lite21 share open ok')
