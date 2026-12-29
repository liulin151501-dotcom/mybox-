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

# share open py/json v3: filters on MainActivity itself
_mf309 = root/'app/src/main/AndroidManifest.xml'
_s309 = _mf309.read_text()
if 'android.intent.action.SEND' not in _s309:
    _old309 = '''        <activity
            android:name=".ui.MainActivity"
            android:exported="true"
            android:banner="@mipmap/ic_launcher"
            android:theme="@style/AppTheme.Splash"
            android:windowSoftInputMode="adjustResize" />'''
    assert _old309 in _s309, 'mainactivity anchor309'
    _new309 = '''        <activity
            android:name=".ui.MainActivity"
            android:exported="true"
            android:banner="@mipmap/ic_launcher"
            android:theme="@style/AppTheme.Splash"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:scheme="content" />
                <data android:scheme="file" />
                <data android:mimeType="text/x-python" />
                <data android:mimeType="text/plain" />
                <data android:mimeType="application/json" />
                <data android:mimeType="application/octet-stream" />
            </intent-filter>
            <intent-filter>
                <action android:name="android.intent.action.SEND" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="text/*" />
                <data android:mimeType="application/json" />
                <data android:mimeType="application/octet-stream" />
            </intent-filter>
        </activity>'''
    _mf309.write_text(_s309.replace(_old309, _new309, 1))
_ma309 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/MainActivity.kt'
_a309 = _ma309.read_text()
_a309 = _a309.replace('val uri270 = intent?.data',
    'val uri270 = intent?.data ?: (intent?.getParcelableExtra(android.content.Intent.EXTRA_STREAM) as? android.net.Uri)', 1)
_a309 = _a309.replace('intent?.action == android.content.Intent.ACTION_VIEW',
    '(intent?.action == android.content.Intent.ACTION_VIEW || intent?.action == android.content.Intent.ACTION_SEND)', 1)
_a309 = _a309.replace('if (!name270.endsWith(".py")) name270 += ".py"',
    'val isJson309 = name270.endsWith(".json")\n                if (!isJson309 && !name270.endsWith(".py")) name270 += ".py"', 1)
_a309 = _a309.replace('val key270 = name270.removeSuffix(".py")',
    'val key270 = name270.removeSuffix(".py").removeSuffix(".json")', 1)
_a309 = _a309.replace('val cfg270 = java.io.File(dir270, key270 + ".json")',
    'val cfg270 = if (isJson309) out270 else java.io.File(dir270, key270 + ".json")', 1)
_a309 = _a309.replace('cfg270.writeText(org.json.JSONObject()',
    'if (!isJson309) cfg270.writeText(org.json.JSONObject()', 1)
assert 'EXTRA_STREAM' in _a309 and 'isJson309' in _a309, 'activity anchor309'
_ma309.write_text(_a309)
print('share open v3 ok')

# lite26 icon
import base64 as _b64
_icon = _b64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAgAAAAIACAIAAAB7GkOtAAEAAElEQVR42tz9aa8tSXYliO21zfwMd3jze/EyhozMyIFJJpNMMtkcuppV3TWwyK4uSSgJaqi7GmhA3wQB9bdUHwUIEqCG6kNLVQ1WoVickplkjpExvYg33umc4+5me+uDmbubT+f4ucOLyL4ggjfvO4O7uQ17r732WsA3HlP7R5mJiJmbv6h2XxP+AtP8CdJ5DYDuX5TDBym6Lx38HFaO/wMEEiViQEBcXY6AiEFEAPe+kYlIGUSk0r3+7tcpty/HEIRIiEDKRKguWOhqP2DtjZKpx1MhpAwGKQMQxHsn5fjVEFImYhgQfHwsIkQEZiLSdDwZRMRkidA8kXhfcXz6P95T812k9UfG1zO6w4VtYxKeSPpcxCdzI33W0nxmuPEwJhCt74vTz2FJp2zyneGBKtW3TdWcgyiDyKTjCd+8SqvJXX8OwvzR3ljF1yR/F9+5r7hGkve2nr6mM5aJJI5GuF8VIiiZ6mEJlIlIJVw2N0PJIK3GLJnnSty9HumOSbic1tNJVnqck+Ezw3jq1HmuKv21T/CqjojjmMTxoWSymfqyWs89+V5J9o70etL7al0mfP0dRFDR+FIdnv/hM8HNvB3bPeL4aL1FETS+XdHaKdLPrJ5geCIgkrDeR9dROn+UCKKqRDK2fls/ov09HEosTBARIRJ7tf3sqhvi9hum3kOV5DkL6KZ+kGyR0M6MGvthwwNnW3sJUf+a0TkIUW/X7bsPezfi/6kSaTWxUf8XrY0sfGtz/dI6yGX3g4jfePnnHu+92mK0vYEiuR6fDrI2rwlHeGvX3fUcmptP7xFKBFJ0nqb2HoUm/0Np+KHpxDHcvVFqvPt66mhyeDTPTquQq3lN9dy5+culftJZIelmFzdoacZg+orrLwPocNiB6tEQWlMAIxv60Gu2XheSf+fdhxi6Ia/qtgOgnpRhwjX/Iwmgka4F6i7R9jtfx4+I1oeqnTZBtw3E9ImOCVF/d51VUTAT6h1fQzwHNDMAGFyj22L/JqBOfomRphKxTL/fcLZjLOpHvY7Cc06vth2zN+ECyDfjhc6NqfbGcHSatsIkGT5fx8Y/bL5hDPlS5y2Ssw9orZad+0k/gxyL8gZi8y3/GmZVvXpHnkU6tpCdAcpAvgtMverecwE4xGqdzT1kuq2DjeLTUa87juH256uEWDLm+nGFojeQ2LqRbc380jygCgWSQUizwLgMkztKLgXpQQUMR4eiO+ezqu8FCqNn+xbko/Wse+PTz4HSj2k9QVUirmK75F/T41yn7q79H5Pmdq3rb8JNu/1DNYEXBs+S3QNKe91La4GlC0/QjctaMUIvAop/MLxfnNJMNR+fDQnRjrRx0j2m1499B6XKSCZcwLbNXdL7GltOknyRXstzj9cQDwDencPp0K4/9TiW0fFXrmLqKZ+FCS8bGwdc5jEpV+Gqjt1zf55fLnIMu3+1KWt7g76xrFqriQeNawA6ej5i5ImOzI10TWFPdGH/cFaSuGZkPutlpkLYb9sbeidvUBUlKCZ8bgvQS58v6vySQF97oxvx8X7DFE97DEdDmo5KGkX28NBqmxiJAadEoCleljwYNTr8GiEiBUP6oTHibejYZqo8eFUYu84G5hMl3n1HiiRzRXsTB6EHGqbXz2hw/LROk76mHZZ07+5y8T6jxkDTiKz1qJPrQRKRSWsDTZ+jJsOvw4utH/FJUroIlQ+toTNqnwGmjiiqHSrZdvqfrIZIKeKwNH4AoHdOCKXxoxoiVfJEBDLdZV8ljNsCFyCgzagBomSpI8GyUix7LIqfEt1jQuwfNsd09cU/tqLvzr1gaJyb9dKutejO+QyS3ZGycjNX+zNnqDTY+zhH1Imhuf47mvcqSEIiroPoVz+cTSY3QzsBfj8L2YXNCBGRo974KJFerQbwS/+DYfQ0hCl4nbhc/wq4OgOUNC146U3GaVe76CSwa1UbRqIzGc2EZDAUHM8YphSlB78sjbgnJge6Lc9IYLr+8Rix/hZGGUIB6f5lUuYRqj77TVJt7fe7//5apvr2zLUNjpmkGK57JfYJ8thOQlqvv+raqh+l9GHYflI5hkFc4wX114Um/9+mEatOwvX2mx2jePf2b8Pk245sCr7EWAEQoP9kQnVB64HDDpgCE+JlRSu3uPyDZO7hxSED2/vmu3nATS90oJfBdwu8/Wyywup1OAOrT57OdKqfSGeFIcEQGVQ/ZiCUXSajGX3gfgIslowAAuOrh5XXUyrBMfsHG0+O/lqztAnwIzurF/WP/X2Pp8yDf1T11zKLdKwSMDL/MVJ53bEuwn/9rpU4GLiESl6LvSNbxkq3FvD7z3dgHbV25pF5iGH+yS97BlCxYuKt7seFSHiW3TIrps+YG/nR1oK/zIGB158rKBoaXH/QtB91Yne0MhIRowWzaMJW2ouZ1klVWt+7NTLd8S19dIhbxefmIOH2XEMvIt05PtMezOCmqLsSpNcX/veDwqQW1VoL13ORNcLUo6RfS6DdWr+qDdqjfR7jQPElzceuawn3s2QQqU2xNhBvAx77sQYnEY1GZk4XqNSIZCiqhQEML+z0YScc4cD9p0DgBQhEwr0MQ7bNed1axFZKjpDkuUT2C/dWLBFkDCVXSjjmmo6nJFOvudk+/z3+mPpdNU24WhIVQBnGVrWHOcNExFlldP6MRY4Bo9dtGzG3N01JGFk6WLcYjcgq/B3SYlYkM0GRHIHCwzBLmgEMPuvOH7l+OyoOYvVc4tj6Kj9RUuIW1swEUeU2Gl0tsITp1KbUSHJudZa41g+bKDwybcWYg2dKvdFo8plJlK2tcUKFF5FC60YH7eLpcd6mNSqkxPutXTVavX4k/8iaULf1mjqOVoJP5lgT0slIpsUM6lBX46U086q/d1Xxsq8+FWjGnzQN+yewv8bBprR+yfUsS6Gn0MEzslmj+hQZPpeTSkB7Z+bBrZ9DaKFKTb1NtrGALhn9YXDFB0LbtCO797DltUaxcm2fMG3GTLs73QYsvPafVl1//3nSS1OuI2G6TOK46zVV0XSg4Kw39Dgw6V90ZKPZNj5pQ5/uNbKD9eIOn15xzStOrpSRTJlXn08hra4F69SHfW3fq0P1IttG7vj68z8NZAWJddXhA69HP0boYk27YccCWRlDHi85F2N8N8TwCUhxb/5HfsUU5gxj95xEB84KkRFvaxdkHojow9WmLP4UPwX2mm9prHG5atAeCG9rJtzEKtw6W0Q7HSttipsMP0dJhn3wWQzN8B3ZWDry6XmjnQY3bWfDRDsRfNXAf2tmL0DAADuoH/UP1GmUJnCEAFbxE2da8xYdasgJkezYN6I64OtWIe0u2jTqb829MTbj9U72re1709fX5Sqy6Sq+tgyghnrGcOHktynRWeDnoOHgv57YfyqCjG0goPLkmgSGPwlXvIpLz1ZMiaRGuzT3/YbPj2U1IU9B03XShBdtYQy69k543T1uuv9EaWb1WCSVxlkYuCBsvdLJiRzYEJH6EZilP8dwuZ33NU6s4XvHlstCDd1dWwa8Z+bdOgh/5c3BMIZj1wwpRGHqIg206S1ttemjd2b2m6eSf+X0K3lbN0jUk1Ev7e7f6hV2923vzZDpvivGQQ3xY+DJjfKpUv2cml9cByZp7oIE2x2ZQy28Eu1AsPl7krizDneQtdSNOLnfDgQHIiFou5/Ad+OUcI++0SDaAz+NXeLtqAcJT0mT7xokaCcjj0i5JkVVdgraSimbqD37Ovc1BG5xd6BTHZt+iJgUSZgMdUU4evfeaLyE/+PYGZDi0ZrEjNoL/3s6P1XMzkQg8UFeqqNRw8pKxBrwFg51Ix081fr3uys0pSHtoFgGkF0d0e2aULWThDvl4esZC90Eg/0EEB7L/+papnrZdaC2HsboPG92CwUplFUl1gi1nrU0mL0h1JyoqSnuyAAkydEnbHud3TMpSFISsCe1er1W2my3uh81oa4BWfxczv3xSATxHR1WAzBC29qbwKO4rgioDS80RKgJlwQZPm4vX0zb+1Z0j1kjkx/v5XnZsl8EOzGQ7o/nlu6EWE6UYbWUntLOa15zN6EnduVIeR9oZa/xglYCWBHcwG6c80ZzBLsNLRrCu7uaJ3r5vVqImOvnrylMlHLbQxEZwGAcrz2llFHsdVKKiusccZhYS8SYgN/1Lbg+r5+v2tUTU68ohqEdFZdWV0cadww8JN75NTrKHtHWZhW48yxKuzV5NGm56KXA0go5B/KJEYxeRyQoW6+fgO/3I9y0ZtNDbEfl3lS3zOSIZXEvl017qrcrpOkeEqBbVlyL7Z5ej5rk/bIt9mtVrSZ3sYRRnd4tMYa/X+9BBVYEBVwdUE5NnpEiOcNp9+GEPXc8O7ZQQ38VgfqqutfyI3thqPhiwMX73nynQanZbhLd2OEMAHuHGxgCUC+Ro6Ed7Yamp33i7yEI5Yv2iGTPJb2n9lErk7vKzB1JNFuH1s6yqur4NLlKNef6M4C2BA4+j7UfQlBMR7z2ymjRKkbLFB4GttRhrjsD4Kq/UViILBFHkvmEpRKx6bTZQbdF4pHD2yyYiH2zGAnMUZZa8VxTTXa9vo2gqzsUOjbaVbaEF49GQ02085qGl81NzKXUxR/rFowBvdxOsc6Q+nCEQA0pYn8yRrpP47ML12US6eO0Q4qHcpS08EAsXNdakonHA0yY+GsSNNQH2yWqo2N9FcINpxum2g64FbTyOGuiK/EUkhpAJbCqpDMaEFYS9Cn+WqGfEw4D9VXsWSl4h6pJupYj00zbc9GgkWbjGH4leTgAVWnmlXJLsXX4xluHUCfTanQVxQ8SLto6RbIzk+M0q2ux74e7XpNMTtGI44BUQ96v4TXVFI30mfAsOJkbnrft0RAi087ekrWmHAW3ISRcl1NSHSqVKXIjY53hMlhZT2pOPDa2yfGHtGfIw4+EYMMaSmPaQQMQkOBagpfrjnqugiNf5at7E2XrtSFG/WPNbnuEIpLI6CNhru/cW3UAsodMjGQFg8cnph20N8Fq2M1E2jc00sZWZKBrRgZcEHBZPopW2bsS6b5BzITIpaUeqrTvmAwWMz+vH/Tb13pxYwcyva75dl2fIzc6KJN6hkY0lOoQv7Ot2w5mJCBQ1cE6HkWP6e+Pxft7rxvVietttAMAk8jtW2E6DN5hvLbQ98jXlJe1ej6l/ReMXvmwdIH2gbsqCNqmDVLr1yuutCgQArlr2k+qT+si40GiXBJC4Xb0s/8JrfA+KOOryGAGMGkW6fAGrU2nK3b603Xumgb16LEjf5rC5R+Z7QBU9JIuINEha/qwcf9gTsHHHc+xMz+3jgBd2cukXeO5/gBUUwMZadzoAgXuknz/gW/p5ot2JPpDg1N/UX5kZEO8RmI5BgRbWt8rI9+iTX4QiUy4zvCkFZXLjqMLGJFG6MAXZltEj33GbGD4b5xKIiqX/h7lplejEuqqbBV1KANImTbN2E4Hp7U6ARoB/Csq2QzCO3uHs+2s+gtFuesW7YeVBq5rg9r3c0agnhtGKab5iIxoKI0c58C33upcdJ/R31Jl6fDZ65fonnOJE6UjtL2+ai2dMTZrS/c/S5SktOnmhRmOAvrs/rFNrb/Jxo5frbHLKgPghA0l26KzMYCSucNICdh6gvt3aglb/dS0r43aAxnTngylpsei5f/FI2wZdLRW+nfKZGvPqbHcMe1ITPWXlFPYDa33oq20MUG3fY/oqVfbaHU5aM24r4XbJrB9RrpYB97LSiK1DkxnTVHQw1KpqhTUOwOQlmogHf9NDaPX4pgnY94dB2UCSLY7HGkyJ+t5glpkDduaHyofb27saMCk6rV2bQMRmHy42+r6054A7ayjSk+7r7EDodD3sCv9amWK0vQ8yR41RaEug2tkz5QO60mC1i9Eqkcg/f1nSnbbfG/cRWVMQdZe5vCZcL5xa17sFYLL8MIeLbzcbK2ie+gO2uReieixTTvo9TRCjOD+Y5sjBqTirikG0x2Yb/J36OcHW9/EU5GuxOlgBoy+OlaqiooJSPIe2AeBx5vjrpLg9qwiu4y1kFI3gcY0a8RrdjPQ19qJJFvkXsYMfK7+M+kA0Jb8UxMMbhmd/VieSWAQz/kAJyaxUsoiGMP9W3xqHcNqe8M6Pfc12lH6nohW7Pct1Umuw/ty0guaZjnTv2UI/e+4K2/XkQFqv/h2ZNEa214cNIJUDvwF21oNASYSSexT0IuGcC1VqC2jN0XtZ8r4p+waGd79qzsasUAZUNVV6hbJm0+eXoe43OsJALde31+zfUZQ4lnGRK6eVKpCFDqA0H6v35ZcjD1TuYKXyUiU3fY7adbgLi2m7T7P+83S/Wd7szbtvoeKom3vuSVWvVyIkPJVks5S1d3RxE1wz28+yKzqB2hHRlOi8muIxdKDc/vHpF3NO/Qqrohvbv9QFamg9NcVnqU3CqVGqfi1xYdJN1wSJA6UiW8k79UhlwLddq2YvMZ1SG69RsBAHaxHxySUb+C56GvVraoqiMrbfK2v+3qsdpghEERx/BTUN7XiX4tf3Cg3YKCoqMO4UHWvjTIqqsCSGvs0Ux+yce6lTWrUjSm06XqdxL/c3vFbqdcFashw9b/F/+m76W6Px+vPAY01JSl6xWcMDTIxqRBxq3cF24/JobVTG6Nh6F3aFuIHkbKypGL0nSfei0DrT6qpkFJhtt2NIHiixryko3ekFTt+WANd2Ji69rB3ZJToyKd+rULakt+pzas1qYW0PJm1i6+NzoGxFvH0YNZqTLgK5aMukI6f2S3lyxpW1a53t8oANwlqKGrHq9JYdOCTkZd0HWrvAkbCX+5m856IhARgjm0o8bN8bzwHWXCxeABI8uw4EeCS2KkDCbpVjcbXTtSVt/XMJRpTQh7DHeZ9JR+2TYYU9n1PBFcNeeMFggEP8OHee6Q5CmovWW7rataCZl0ISCvyrQ7v5QMb62UO2wk8uJGw49oDHf0cY/9LxJ9jO/t1ZAA6MaZH21N3z0hqOBic9K66wDkhF7zkhIBqiDq34r91/nF1opfsM1kvE71u6SRVDN9jK4TX/e4xDop+zgtGh8VTddKcfH0/KVLOoyOq+937fhlAEwt0vOd5AqVJuYuKbo25JL3K5PU64b1D+Nd+TgBp1K8jeF89CBo8VHfhiaN9ABN1/zGKPOrEHVN5ONzofeiOf9fR7WAojp6OCPM29JOJiNtKBSEqFEU1PjphQ0y0fcRP0NYf35+actcI/nuJM6UTtbUWBHpt9iMZw7hGTe+xtKsUSsRjrHCZUKvQZJ7rbp160UaNFQnbZ48B4yYzSOsEA3z8kWtO15VQ4uKnzXoZWxDTtfjbvgVdmHrH51zdvyTVU2o/gImrNFyb7af2A9oP+2ncT4gdp231r/OUjtgith0SNwCwXvn1GBc12y9mu8l8awS71OC82It9RnsRRjHQfbV9dsRPe8HdV4r+bk4LE73Aq687OeavO/r3PSoBV30SKpdfyhOw8qt0kl9b/B2xKdmaSupNXgFZNJzmCiMLBLuBDWW3EshAlNryUx1BNVoMB9O8liUJa3gw9h/vOeCh+T9+LGHL57Q3WUjlI1qVqNL7HUH/g8ZOteHaJvvrUV1TPc8qChv3UxvOABLXqj6VdsjvrMMC2jXJuIEp21W7JnKnsUJfqmtviKqeZ60XAzE4kD+6raVji9mk8e/umC5GpqxE1BJiH9FXAadRlWk8mcPzGugxNiPReo9BFOZEqggEriscVZMaj3xaNW6DN67D3xg9LRi1nlKsl4S1Jj3lUW4GrMW+Tdse00mIpOIzEv8aNipC/byE06hfY10Xoqpgg1j1SHR7qgwnqHskOw8HA1zSRMNKWSN2xx3dLU1rP+0oXjtt6GPoiHbbYqLJBVWO5UNs72q6he6rKnMiTvMDqIzUNYd7cUZZW7FIARVN17gdwAL+V/Vzc2rjuNJbdecruGk91WvseMQVrup/JT+tDGM6v/zmQl7tm93/UjwJXC4IHQMbt29EUQWvP00bsEmSSIRJdXJmPDr1r7AmBh+iEHBNifb1LFfbR4WAPR2d9p0wV+Zot1BF1eEsJM2y9bVIE0/g4AO8BWdX4PJZHfa7kh2gZn8+JH9pZ3spv3vCtbZqADfgQd26iSRCD2aEVZjdGdh+/8HomZskgi1HBO3Fs+jpdG7vHpj2iFRbNEcYUNNxzcPZRnp3UyT0O9mhXMMj6kAu4N1NuU1iAYlpwZYZlma3QgQfAe0pDJ+tS2FXN8D+BwO0v48Fae4rAF+7n+Pgo7T0xfpBO0i9crch9nX20QlbLK4PNhzz4NWGzqw8QfP95rOW3mdEf1ehX7ofxbUNxjU9Fukugem1MsXnMAeuJSvH5RCHXr0CmmBB9XiCdLqbxaV8h2XrMxoOoL9wFoegb70zfNZh7JbMnhPaJKopvsb1+ikwqkhKKw44dojoxP0RsfVR2vo2jf6GhHkCDHUmjBwASFQem+ACtMVvkzt9OoIK3I37ujIx15U0wGiXeS9d0lcvG2vVEiZFwbtjnFT9aQuDvrlQXFtGlUiGgOATWb2BJzR+1rjmqmQgEBr5WiIItp6tqq0H2M0mR9hrbf/h9AZSPcFEyz6tG6lppmKaLUnKzEzrYb6ZIT4NTcZEypDUGMbuN/le7X1XulpEe89o+xNLiCR9f2YZdz2rngNrc36AjaqP61sYGpIyjeD6GEGuh9eP+gP39rToQ5A8O0jokfIdpIS1qicMXsNWXaAdy6X/gROoBH2f4TDmkzOAwe+YBBMl9HLotg8HSGv3tr5B+cg+VlVPOgwFme4MFb+OewIWHYmVCtTD4LVVpfxEj1s7AUa9iENtKfZq1C6hJDxOwOjc15UjicvjkDcVxAzHU1+MBGOsD0avMC5j2e1IAaAVGVxFFwvTNpp6nsjOQFmmPjGesBL3jNSrZmiNoaNeJai/1LOTkXV6YyW1awW0x2sAo+dVsglOuRRgDNfr3JL2aGr7Mv23oGC6e2a1d/+2ovNQbb0jQcEDbhVtFy0oa3XjUG3oSehMZuryKLTNLNqp3DDWV8HDyGb/NdqLoGOEsoObP/IULNMwM0FFiWof3LpXc588PA1Hm11mypxR2dKFm45Sui5acT1MW4n20nnQFAWnhGFCfDX0YlTRaOh+t27F3FXkGEf2u6y8pCZRq/+OdES3xE8rZzSQatndhbbXOW6iPy1yAkGvqf1tJAmYFvvvOADGI4YR9siUDGA4PdHxyV09SEw6YLTWDOGBQGcHktpSuNTEerDqhoyqAxzxxNrQcaAMIIngfqXHXTPtWDv3HGs+PcncSvdiVwB3rRnAF4P5pe08bChg1d7W/5qA0rQPxu8Zce+JNY8ULXU0XsY+6xGTr1O7ma6O3qzukRXJ8F8uOQWTfYml/Uyuvc6DkfRCW+WH9ssDCHB9M7VWC7+2+wJ+5Z2OFlgLHWYZ3v0HM4BGc2NkkyWzW8gXtsVvbaAjO/JUTET/a0pyDJJMMr247VUyYHCaVsy19yTBXeXLmLVwjdH3+7nR99FtWEDKYNX2flc9B0PEkm40wO4NEcNZV6r1P4njj27s34nfmvXVjyLb1wOzi+lRYeJMKo0Ofnt6pFEhknzoKofW2OEhwXwTPcilfwk6PHBAd2pJz4dWEt/mNO9Ez3Uy8NNjsqhJ09wARq8qNImuw0RCSQJaQancqh+gV6sghbDqoD8wN/t4U4doPUdOa7+N3pnGmqJKIwM2ELg3NYOQJXNmlYh82TyIlI/fcSesDQqCjGD7gEyt13oB2XD9o1U/UFS6xUpqh2swE478gVpU+DtZQRTOSohm7XrmoG1tq29p1EvATghGrvsU3WIV0ddXUaL9ZCenkHl072u+XHiyJa6B9Cy6aOD4vHrMsIeq6I7YY+84cvLQSux10F3f/DpIFGF66iVHCHtMj16kATbamFy218LNCmO1mw+gvcmvkz/ncoez7vU6FZm8J2gLY73CrN82XS6ZEdJlBwp77FfR4NcPrqJEC6ij4ZTi/mlqCWxNk9t8he6VK3jI35JTD9WbGDXZuYNs1/ZRUUKbpo/UmlGT0Iy3YaCNLEmgM3B7UipBNPA+p/RMTHhNo/WPXVF/kOYZi/RFJ8yBdky5MyBFZHqhO7i73nUzgCuMUVS9tWNVBG201FvQpUy+/qgX20sZRYdF4eMooekhSsfK1xkJCDvpwmg6hOsPka5/ALU8aRv9fRVPTT1s5Av28g8AtaDXEcgX4BZBHjELae0kvfnAjDiog/NWb2BrnnJIq3Tz2uoeaagPIFAJI/mo2V5kkvR9MqRjz+U19gHEh43d45hiL7ozgN2LiXGVIxoTsMgtSinSRHWtP+JGI9wrcd5v9tKaYEXbXgijTnA33NCngzjYPon8Ptc5uBb0egb0MrG29I6KhFav068twfR3j4MOe4tOmJNTs7TaJ6DSm2Htft8k4cUJvcutpP9m5ip294fo4BmgIxPEdqLFziSulPpNeyAGnhk3Ahk8WpgKPN0BklFQp0mdcYLMPXTLYgnnfox6QBq4tyHmTQsAncjCbz2eo+uvVmSSKAcSoiHf4c5L7zRGy48XpvHTSB9OHFvTYFwpeSHmFmYssh6MKFvYNHYnjjroGAxphE4wFHf3Xx/8I2LRfltUGNTntaMuyVWisF1xdiyO7i/XHhYcv1202eTQ5V+DOVGM2obCaapcBNvkBL1NaoA7JGn8nnDqqK2nVH0COsJQ9W2OZRtp/cxTC8fv6yO3TClacTSSDhgVVK4Pce/UgYiyEbpp0diS6FuGN6ga5jLbzwDU0rkSNYu0M25olFwVPk5jCCsRVLSSBmrNgWB13rjrEEiT+YORvTHVDtJEfhTajLnqyEFCw8GNUFLyTPxOkMBySGRNR8lZ/SwQyfxMlJrCs7tEBnAD/NYogpYmxT2txNE1ya8ZI95/rH6ZRHZke4TaeZXyF+XWhvtUmvvQ8SCIPp9uAwwFENs92XjXmI/MtEt2C+uNL3y9to+tjya9RN5fx8g6OmzQ6xkKaFIi39evKNWwuy5HsHY4PdIH0MLRplypdrHaAe1s7Xxv9RpUkLpUHcK87Ya3c6hjdX6b30Aay4BHasgRJ0UPmb3ePWE/zZYhqAfXfz3bX8JTK2uqOnHhTNEwaT079T3gCMNZcT9t4CTj2UM3pKtvqi1mzoTxDAFn4ALI8PYLFWVtnAJj7C/XZn3aPzXjUVnDONpW4Z3w1FoKo2PKlNpVt1W9TodR7EmUDNZ/holIJN27QnI74s8RsgoMzfOhMmyzldTpuGyzs624T/1Y3tJlPYR3HADXC6Zij4KudjuvLmeRvG1rvNEA/xLh1Rf1J7GO24aNXos/xGu4l13ZjHyOz2TQWhnj4F2M/Xmfmbn//MSkHPCaN4vre9qTl3uX8CIa3toKI5S0dku9wk/bznYqe2m4oqiX1FAaG7RvvdvBW6oTj6fGg31diw4TGETci/5a/roND4HJajj9QBjzSmVs27xCTCptz9gGpx7WSEGCubdpxGb4KIFp6NIp7j8QIUo75ed4hsfAIul9HcD90+7W/dzHxlj/A0z/dEyMSfI209kqW90SSUEnlEokifvQ9n8eHtsJfx/bJKa/t3W1seTA25RiVa+4R7V0XVoOTejJjaTYzpB6cFfQpmbxD3x+b9OR2O28vSCpntqaP2NAR8i0UNXDGsy9Ve3wrZHsCgH0YJqeT8MujDJReO0U3lvev22oLRYAdPcESl+RcOqR1v8Uw34+LeVX3jE32vFxVTUfcdBLu/Hj6h5mDU0qp19GC2jPM/3S55OKvD4jsBZosO+bZctj3nWiy+V3l9f6I1PuimqFoqGeMP0i39fN64QrhobzC5gEDrCYtoFiNf19e+M6GyPe39R47rXuLtPccZPVO/1CTIPPWQ664Rvs3qtxlW/pzBv03LJ0Quw8BIPsd6c61u7EI7g/T+7jSuocneuvyy0Y0fEfylp6Cpe8+y8DOkLbHy26vqaR3z0lot8TXNjOT2/965X7DFKmUKUSo7v3/ZvobwjkGX9dH4Y0Yu34Jw86oHV3//49jtx1WtNCqmSZVFzaYysDTUs3OraX3IuGI/fqvqibkY/85bqcA27mANjbQekyZc/xL76cmM5Is9soPbGec5i6HdUyFfglEdHvynrvsxGn/s9ftCwAtagv3XQNo0u/HOBxf0HSgf3SkzQDuAktqTFVXMVeG0v9HvzSLLobm/TDB0DguYcVHukIGuguFfN3PM5lkkadOPFNDVr8EtDAoMmjIB04nJV8pREUEXqFTEiRtnHGo41nTzAxxL9MLAApKVpSDejh3dWwSUPST17DylJv5bCoFC50yzXX5o7KWnXYounx0z30LvqeBGMcpyp1UrSkfVvajMxj720GcEITZd87qeqYbR2DaJqEu9rxaDjyEWNtd3ty+zX1Au8ry/Y4+C2imVCdq6jp/mt1ne1PaNcMKl2ancovtfsTgTRVWFOfNFulNYle8KE9hf0knm3dYxo1q0KhqqRcBR5CSqQKje8SNHYMac0PI/cUup1Rff41VSM5GiVCwnyL1Rpt8tqhbIBDjVBFmgRncIsPKw1QTa2A20yqumsh9vtL6+MgkyFET1W/y4D6aQqWprW3EPu3vN5SRVvZkgfsTEUbokHqM4Ha/xl2HF+7fOTWYlbUcxpbbO/3JYHJ6BEHrfPSrV+3XwQ3UJ7bV+97JFJCs38N+Vlut/CdcAm6NfCZMqGuN7xDSyJCdlxXcHa93kh8fEy5KcjDd1/F/WrqFWpd2PtVeplb1qG0TEH6xWaiTbxpnZQQYEce2H5ti9qpPRn8y+dVr+FdO8dyoDB3kzUA7KfBVMVcY9H9GJe/79Exnf2Wap4Mq4HGPXYQo0cVO08xFh9D/wclVOtso/8Oo/VYhXvvVyy2uHolkcUkBqRWTP80i6KeM+rQbppIF3bkjvZpVsClOhvGPF37D1gTk4U2KxvhthV1/Smym+oDrFUFYahoZBnFWkKXYdVT28fA6dZlx48fBhNw7XZ+MAKR93SBtg+pql4Rt5qoF6RdzGcofkK0CGMEFr8fX33p52irVznpv2lnW8N1PozVPOrvmqZxRMlC1AAm35TI+ahOkU0PRO01hU+PqgYO3an13fFW6U4qjbZYAvUjGdkZlilkvx6Rq8VwO5IAjA2zTlZT2ZkFDmvUTNz96WYB/C2kUAzNhMsvj7Yi5EDq1JEWSCZbir3IKHHgJpKAK2QAOoUnOzz5vhDZgW7fYXr/qrrXdVcI6oBrZ60dpEmd7xK+3HtqHPXnOehadoAmjh0KxG26BUPQgMa1xk570rfVIrnZr4SUiDnghGkP29aEk9FAcj02fRqdxSg0YIJc09Rqom4dE4G2yqJLgqwhZa1gLKuoQUOwJo6MKlHZHJWRb/yvDKWa1RcoGmg9JhXcS1daFsQdbLfyE65mcLNPdZknrU0f/U6F5DPHNovRDgNDsTQiaXu0DuXXILTYzerr6muqQd/XOu/PmpY/7cjzGmvfRwLvRB2YMLG3OF61vwJQIhOQfGrGX4kMqYR4tuIRpcOfPBdN40duLryJ+wZdjXQ4YEpVPDEcPCEiy+m3CFGVuVbxMurraZqpKpcu4XZkKwgK+9K4Z2un56bWg+t4DHTmSUsVNQlVeFhBYGAcgo4TLFXmciFvhvr60UuyJFlrp6bOHtHuGwi1Ok03X2lDiNIsx1SXKdEI6odcyc0LgUfYSr112tKPlGZpwEZ0Fy0v5W4/R/NY+4FgrQWEPQgAsu2I2StNuHpQgNdCMakLZX0XM5584R07oSljsqcDwqVG86rsOBDpLqKnTr/0a449e4cBBtbGJZBUbM3qXkd4nKLScl0razDwat+s7BPV6mvRx9/1jLRz9Tf6M2U72msMqTOGikttq+Nbju338Q5gkTcxVLHfWPeaoNqKDvpXK2Nx0CAKufMSq99MT7dZqyZe3np3zedUzIltrKpRLaAhdn83XtDmL7pdxhnYiSuAseVfx4r6XVYSBkPpOqJpewBojzTar22kp1Y/a9kaMyr6WR1X1pzTZiyTigKAQbdfAbhBjvnYKZ3OFhnHoxNj62YbFNn1jSHFAUurbqHqVSJW0Ey81EBmEiN6ukaM7oSOtbfq22y0GztmdLc08/A0GmQipT4BkmRpN7wD27070jApiNj/5JzsVjgp6L/GzICbjvzOHaN3km8riqR2S58/zIpreXYKne4ySzt1zBkMgNTpzd8kD/gPT09DW1/w2gVfcRWXNLQuf0cVANKBPlR3ZTw6fJ0333S9G3TAtW1Yl8/KBwWgpj3rm+Bu2ciDpsCwTVLLLQ1QNU7XckSqBHgq7Cw68myfBJHZbXpRfDfGVDZD6YzQQIeq1l1XLc1R1OcekwohOMAihm9Bl1HHC4/KwvXJDJIEu090wMOOGBnNcB3VQ0Qn2No9QVr9t6FzAi1uyWDsX6HqWzVttuZzAwTBigWhzUPGgFdqhSdqDAI7uphaweuglpR5nTelsjZpUhzPVCXV5K5TB1rDiPEoVSL1qTPXQM0a1PuyKqWrHlvyD6z9+C4N0QJvJz3KmuSrrZLUi2H7iqE0koepToiCE4Z404qoY7heWF9VP0TqwWIJROp66pUNJgxBOsdqBplWz1cbNLz9AJRH2T4tjhYNvmYKrhY1tVRGIDIiIsNEoR8idn9U9z5GXtMkoeqTUzTZG3vPBdAqqQVCd4Vqd21G/ooZPjJirSgo/zBR2/oBw/vSqJdyCwLlkQPgC/Fz4xFxm+QpvYz1aheQFFG0teegroEn34NWl+wXbPh1SlQ1XvAZ/syUgYYJCf+I/oUkesOjYdR21c+t976rmWvwzbL9419DvDsBapd2FtYO0newOhPMGmmxWl/Xgr1SkSWcUxEy1ptN1H5Zuiuu+wAYgdmisjZv0+K/kccQ6ABNvN/CrFHRU7Q2flKFNolQErVtvWbeWmmIH8DN6ETOw9YIfZL+Pu+Xv6bR1oDzQXfTD2tkB/seWziGVVia6sYQhhc2mIY1ZFI1+RbNpXWObrmqvgvFCIab6sm0WfMYifJSfPl6dv9ef0B7TDABdU2vdkdnQKJFoy46oE2Kb1qY9RQuf+X1pgPTZOds387/6d1R+4lQ5y+IVY0Kam73NFzlqQ18TuNXrFfbVnvuwS0l456O75TDqacqal9nGP5F+Bk8pRVXvH2N8BFUG1pqgIPQLgAkWxxuHjbG9b1r0kfJ4J41VpSu/j7cMNI38Bog5vcBnthLbzrLY0pmo9tdn7cHyK8R4x7DiEdvoNEDQE+cG9M+P+mvTGzi95pTLYn46ZNQr229g/RmlxwGbw/XtX4TpvS13YfVhkEs0P4yG0Afg3sCMdpYmAyf8Bj2B9Y+CtbXHmlFComOjXIdF9ZaOpWRiQI8LP3K7edTa4/0Gy5Grnl8loWt35Nqqlao4LZsSLMEmi/lCcJzyWhoB69EhVcanfg540EkBiEX6unztHmCTX4DWA0C9B12TRBKAje1hMjfQMXKV6iOLNrwJSFtsQ2juWnb3MLF6szcdoQIUKrV05lvrZCuFoZIWk8qh98w+mj5AFsijQpC4SgST20qQB/iaPHi0PN5Hl6Lk5q8Qt0l9sigrknwABeo1RkrJKptv+LkeuJ8AEn1oaEoE+s3ItLqWB7Zs0YP9TbOPmij2KoRph3XPLCpKFSjqD9qfeBmbKssRyh5qjJ1HbVyOMPaMjirGqHi0that0N8UsOuz2kBfmvsH71VkIyM9jIGyOUhIIDYGH+tSt/TfySJDpTTaHpMf1KGt/UJapdDS67fUo+RttmrsDWmjEO6Feq+X7TFI3dbdL/jdJEB2HZU03pSOKggvbGSiV5GuVbHBrPaPnuvYUNE6oX2k0d5jQnila+HTTzgVVVEALQoGFd8TNea8SfPSnoLfPc6umx9Qi7zgHTi7Vw2A7g0/uW9vxzJtu+xOU7bGv4HZqjGFsek45RiUtI7Wtus/8oJoBEQn37p3IlQGrXL9nTvZR4VseAmaiExWkxxdt4yQyN62xwegZs0lHXt+XwVEkPLjtFtUD+NwdCwut72mR0rH52csuJ1VRGWbts10A8O06hWtqHJQDshqfsYmqg5ieJB9e9AK1ADdz5SRXoZTwNPNxqfeslZsdPGt4svd+Yng2R4/YbfVFRBYCD4wSkBHNpo94PXx3ywYz6RRvojjg6DYf/IPNVteZUZOSFl4s5GsWGiFwuicfSMc2OMvTOC/o+6gNHWz7mJA+AmA5IJIWGyY2iCp2PbO4YO9n0zgLRlWjnZC2T09U33+Q2EfFwJlUDbZSjZeYjuH1BrxWvashgaFdzO5mus8bG9XkcWFe8Zwd1ABnAdnwMdf9Yp4+iLQAPreCbr5aYIKPUgVtlr65+ShMi13GP3C3qxfy0BtNPIYu/6RI03XKlh8CaSRlvdkei0xVBBZX2HIx6GWVp3wE1Qwsm5XYmqVKytqCXS1ncyNfaqQcOEUanRVJ0E2sIogl2BkoISTZLUyYi2ZgCV1v/gE6hAP6mPaiAYG1CiAG9QYdaSnOdpDSP90FRrCK2ST9Nu2bYYrMGo7cbi9d9NzU0GmZ3ZJaPVcFEh4FInPUSVb3PqZxTrSS2lUnUR/Yj3CLNlfaV8fKFaO6juxWtj38rcVAUg8WWhEcSMh4A15RtNtNU6m1I/gyDB2uslayWaqHH/6HHd12QNVLMk99IeyoyqVgEk2RsIic5luzbjO+tr4LEnhYeWi1bHEnXQgxy1C3Gr1qJalZS1obo1hDdRAjFVmcH45sUEqnKd1AN8nLZrkjVY69oP7DOt8SQXM9Fq/NGrQWrYSlIfYERCD7Rds5y0E6fPwidXFUbD99i3iQcGNxprnOyZ1Y7AHW8PDNPoOkhAbz4oJxnA59ydmgq0UtNzsUv2R7fgZZDhcnZTh7zGI3VUBmkQBE2w+9blyYhZmU4CNG+gxrAlGNylw6R93D/lwWLbQSVTwh5suU5Urhc8jOjuapwBEYwZSaIb6qcM4bXo8B53yHJsvfdJDCW+tid8+RhbB+8rcvB1x7tlP26OdH/bDh5ewQd4wrq78Z+qkVbivHp9NQCdjFlPx7UjV4RpKlbDE74cigFdDhWVfa5/wFmJE10ODCvv9xWNkNzpmOk8VBL1edO5l9bkqwuK6KjZtLdRDLHCO4ht+hegpVMkw6zzdq9A82VIcQ6OWVRLGGfHohwqlG6roGCy8F+dPprIVsK4is64Hl5D4EhRV6TClqiZTh3OvlbgLhsOpku959XtF0m9iKvMj+sId2yV6cAK1V78vrubofWZIc/AkDIYkCYbQFOAafVSBEeE5PPjOPQ6fsPsktiP37s7mbxz9+fwwEvqzvmaoTfhkEDV6Fwv18ndCQO7xCjk30P8++oJYG3vhooe2HulA+Bz7gGQkbhGh1pmp20EUFUgGq0MpgoYmHDXOQ5ItkKlRo64UyHtPdSWuFuVuevQHtgk3jfy/CZ144+9cnu0O5gBTOcxYfxCo0Z3r3w6BWzGlHtvePFj3dCKkceC4a0hZS2P9iWMblg9qGGPGXojWj1dShy2Se7tH6AP1Y2uS40JXwjj+LH7bXFDr+l52Wqq9SKFKbHzWCHLMEml0uPRxezi0jBbkzVpRzEaC4yRy++bN9XWjJ2YgZlQqa+02nxrNjGqUzfwKGs/5NhPUAcqyRWO+NC2/FShjSOZNlpAEXdOtOApwcSpW1lq64kGD+EWVKu1NioxqWzR70zMiutItj0gPKyWWoHAvd5jtcFoVUCtXoohysjIRiw9rBZJo1BSFyFTvVoohkF9/Np0Z1I0l0vc/dK5HTFW08sDehtu6qXVnQMaqghx3jWcek7r4EJ99zRTj0CFfZt6F2snco3MS10sQPSb8tWdjmUJ0vRJAKi+a4s+TM85IH1SoZVj6MCAtL0NEiZT7arLlQ8o97pn0dWyHwjFdFfgiKaxH9So9yd1zZQFz2yMJBT2ihEX2HSt5wKQbIWoRv0noINRf1UfoqogjJayUzKw2/MG7jV9a99tuBVLpy7EMgECulJAL8RbPHQudcZizDd4z6O/ZX7Q+O4K9znp3HvYn6PkywBG9loCkF0qM2k9Y7r7Wy9+GfN3FTTHOalvCs2GiUi8bJsx0ImTLh5yXoajdZ2MfQ9EatPiqMEG9dSHZFR8CbvzM9AXLKzdui/gqh9yXdW960qrW1mdpHtLggr0dxuV6Vdx6SqFvV5meoOJi9Dn1Ru/Vcu+DRNxewiBVE9fp4/4CJ20p+s5fQx3oISd1/fp28PwyFam0KBPQJ3ANL640Tt0FPYBOqZk1ftAqsRdX7PO5ahopxu2WdLJncbD2HSzAYx1nnMyP3sSi3UPZ/07xzJvOwPQtidBWgWhXiTbw+gHIsmgwAqu09f0XdXVdtX8tefJPIl5ubUzIDoHYGCvutnV2qq9SRfsAlS1lRlM3gFaM1lbfuMq2ur5GCmGy/Zv3D2eg69vXejI5rKbxh3Jawn7Dr2ekiYc3wkB3VT0eMlX6ni6hyvnEzXjCH2iqnISRmi3mKnQLSf2FY/i1x2WTP4u3RJxtoQZxnFJVPoXXBlPx5E3/aeoaJXcQ/ds0562z9PWK3S6ymAQMC223PN7IT5RNe8mLUqsXW7E1BC3tsAcu57XJ5D/On/ki3ZBrTQugRAhqXr2lT5fL3lBdiwGvNxJ3sJkgyAGuOlthO/EhEO/K0VF+Lb6YOR09B1Ikh2ZG5wRLcGGVA2DFUoAq0hviycf5fqr0LfSO+KOGY0MgEWc8p27G9zYA5ZUtXRwHwFx5IYnWEGiz1PBwQl/WQ21iZg6kH/wyBOXBhJBpytSWjFaZK0YVBEU0iwB7VnR9DcIEYNZqKVjHvskgt+I+qZdxBit6g3Vl2oHLuBEo0ZbThXJ3ZlmhKvxTOzhA5csIuwNh1F7hV7mtDciZXBxL+ZC67E3laVeDYO5YZemKrNiqnhFU0U8AASDdIGIDm3uFS+fjKi2zuzQDAuTZLsytlXUbprSct0SKJOwdsUteND1MDzs+OIRwkWrxtaKzZNuGzIhCYLurYnb6dxGCwgRVSFSJa558kgetogOo5dbeVbaU0JFI5xEMmKE1a418hb0V5P5VkVW/Z7h/s5TV7/02jKAEaWXqu1iQPyyw/DR7ad4+5CTvcJjDZXDlrsRCbirOtbZHK/jqL1+hHRwlLTZGa8lq9CJY4tK6x8DkS+qkL0tAd0cezJwL1pt1hX+E7pzkLZNdNRBR5Szms2rB4IPfEaX07ONWjXELNphw0lJE+h+fbIDmPZ1aeW31MV0PF8eqUPocC6yzfMW2n1eU8o0Le1BHXtAezOadNca37feNuW5TOu3lZEBwrXvKJa5Vu/Tq6hjp52T2tCxY8ep7vACRO/+99vOKty/7ituecdDmUgISpBWVIseHqcyiCnrdhywP6MY22Y0j/tzoe24C46bbIqkD9/7hB9uZ2kYn2Nj189gJdmqxR/0cBReiYhjUtbeBLY02SfdgGAKGqKtXX6gtSJ8olDipFpf/iBRTcKodjepNJNAojuUrgtB4242xhrqd7rE72I0cWsXx6/0hZS6I5n6BNCICnwSh7ZmrAafPh3FQgkDEWuyIpBefxvLjlUZFbSt+wb9AwIVDdv7EtDq4+lfVVC/RRsy0La0AKmCtRPMba8fgLvSPWCj4jtAXaMCmR4wO7wKuqyn1l/6XdxXqbu0qkQy6YyB2FDoMOYyZ4sxTEQ+aZ5qtScE0ieE0jWTDmiz5/UntCQ0qc7hpwQdQmdbng8IBbw0AkUVE4aG710c7c8NKBwLVQbKtkFraKjous/X7Y5et8RNPasvTdrodMvbsQO5FbQZ5eN1oi0sl8HIQ/pdJbotk+h8r+7yS2hlCP2oWT/XRLKbWOgemX0nUBAiFWKm1BsAMhZe16KNYFZUQJlidxUCLRntOqtDrycm8Axa8dsUu8TBZwnsrfkz4fWT6kOpHpGaQSeFlrT45aokAZuhb787PBLaOkOTrusQTaNptY8eUrXvaJIDdvTuE7S0P1a6nScz9q8s4IrOr7YeLFCUrVeuov4IRlXoH1Kdn1ZBJrhxglVpqP82jgkS/j4nCEajFz+g9Z+i58C2xK7/vTzEKYonJQYijrRa0HovExHUdBRxUeHgbawQbT+GWmUhvh5kag0ERVssqAFupWl3aK2GpNjbiYYgkbxOTFBErFkrKQ+FcGuaDR9mu2GBUc39Ee5Ev+NUJXUk1vgaHciupOo1AaDJ50MU7UawyERSgpKoNmCL91Rx1avHwbUGUdL2QJLeVB0jK0f/atVttVLRhqeY4lYD57lHR6UqtYtBa1KG6gUaA21SVZXEJwNCpMxBT79hRnGCm6f7kxAm7H9NfQWhchD7IUxr/IlUHREpNesizLF+v0LsberNPWaIaKoOOxrpp5WbbkgHDvJK0becB/cESNWyAIl7VM/ta9dxdQU/gEno1eVhuL0+gmv1MCSHpEJHCixpGVkGr0VxlZzgsuHd5cPCS0iEJA1024JlHeL9aNVSj3pHTJpQpHtRoTVX21lL/G9340gCkbq6WBUPQ9VR+7HfSHdo9zOvp+t1Is5LGHqkFW10wLkQo3ixTp43u+P5/Z3LIh1AruT8oUlchuE5tm0/GMXNE3wPSctdCv+m6ZiOY9FNc2hqmjaezYzMPXNNuygm+mRcHbq4viJwGvuPRVvtqFZpKJXbE/ffzq9v6d5M/2T06tKYVCdtvX6QUjXGswpcqRG+f7svN+0QFlIGUOlCT/uu7dfJY/oDTbRVt7oqOpUJJQWDA8zeYPQxV6CmR5q7WYu2Rr5h1itLiMYURpsyfq3aaOr5prXGJwah/xHMK+KXbQRcq5scdGHtbDTgRslQNZpKaYQf0ML6p+q5YwDTT2JqHXx9V2q4B+tL09Yx9Pr2HKhqEmkXwlB4pxW1cWjIk3y0mlcCMlQ3u5KCVBQMrVj3MfthFvU6WiqCapsGxM3Zkprj+bE1qN31BTIqSW9QrSOw3Z0tWXey1U16S4VAVVo6ZipEgqr+d6M/VzkAMIYrTY/9r6Gs3YJWpBOF6XbS9MjVKnbD4ROuHF90bjV2hg/d6KYvC9F0R1eb+1BPdZJuGyblajuTZmuQTuk+nU6IeuFaVfegSSlIU2irOqO2LsKdmj+odks27RCHUovHFtivyf6SfPukjKGDR+s+eDHphOwEl8jOX9ePRI5gm9cpvild61D7f5NmAapS9+igY06ru7u7JVkObZeW3X0/N6OnNDn8v+YDQKfvGtoIZ2uDtIFMxdgz27fQVhA2GsXzYIxf++BWuiOoScaJDpdJAeXmYaMqw5FEFmxE/7k5lbRmsuuo1G0zeZBo7DQhLrVP9bFMJeXYMbg176rIuls4VQZEQw0mRtIVA5/Rm9OmM25BxD1wMuoANsbOqTYRjXYUN6x8IkZGjWBDuCSmikBfFYS7fsUgo9z2Wugkh4hZEZRJ+80fUnE8UdHkOVahWpugb2nCVDAEFFCJ0xhIxryGsJhMEun3dTfBCDeJaFcc9XC8gpCqhwYjch2Txkvc3CI2HapLokSCdqZSty0op1iwH1gyJIEpX22Ipv4njosn3mbPZEIa16qQ67Q6dVOmXFIaSEUPIUSacJYSL5Rk20mcDthDgrFYqn4KEqAekyZejuZHAbUnATCbZUVR9Ns2Yy2BE6JvqC0l53L4TF+7I7R4plyF8r5JdusUQ5kAUob6qk9CoyxKSorR4U71ri5TJfoUZpGGVofQ/ZCeL5QgBI0ndmTa9cs0be8QbWfYEYm1lzmddLryy2v42Zut21oqdcdQC4ra6zOvTaVbtuRXdbwT9pwkYELysHVbrEJTaOhTmDCyI3VI4qh4VdwL3wZUWrsHIxoBB0qLilRRuZDi1FDpUubBlohEpfPktbFykaZkHayH40KUDoAc840gyt24w0ibo149CMODGcD1wb80HjBJdeT6Lr9mt7GydBLDydeS1N4m9ijvSoxa85k53TS1LVNYOkc8YMiavrIVuoGa1sXtO5lyEuQNB/4azz/9Jcj4rwgBMUM6+i0cBLl8N02ehHpPwFAwmeE+Gd7pvwbRxquz+2MSlsfYlo/xNXVWJyOmLVUcUK3kOqlqEoJ8jOPI1QpBL+huIhqtBO+ZNfn2OjWEEjRR8RxI3quso6euHvlRpuY/aKSDckpGq2rICEyhcGox20HYpO+k1nRaItHirzGEwL6XoA0VteYRSSREIKqUG2LHNTWfxpG1E29OVUKz9qgnQdzUUhY84sMVbVujmerkiwAUMFIJqD9kaD1GYGXgMJCtwcPk+a+DFaa2pErbgRlggLx4EBlrvXPjZYwmuq//LirMzMyirXHu9HNElwKAKh/jkTXS6C9VmdzwU6sGgOuXp68J8qvV9dO2HbK/BgNJbGxd9+pSe1SVrqMGUFPENKWypY376v0uCP0agWzZ+/XRzndcXhSpjPNlbwNXeovuRuEw+l69LLI46OQ1Dr8KOsr+SKoxaXdCIturQiAl08kA4sLTzjMVMibxIjbNGlMTaIQgBTMRk2pg53YM3wKOn/JYWnfHWXL8OFKOXWUI0FNMu4IMCVCpn/alFyoHOkkFXiKWNd73xmO+Y72pmcILLVPMjnRzDFrbB2HKZuHpiezUub/fGoQk552JUQkpq4pItXW0hrbZWgHDUou0BVCIjUhNGh67OW0M7jE5T2lYQNodtwpYlhqHVP6iVlm2ZZp2dM/qFUmk2Vykm3JClThQApFERFohRgiK9poi/jwCfqS+o344D+AootgrQyf6NslWwsItzX0QkY8ckopfAWUlbnHhAy9MmyYkQe+adZCtL42DVnKqdCZWxf22yV41lkk0BZXEZQ9pyp/GBZp2+Qbcn1kblcqExZw8iwozRqffOLJ6UG8uXHs5tFhAqKcTV0MV3LGSnaV6Jdho3EajAivQnGma+HaCQ9Br2rW98JAMqVcy4X8qgh2XQad3N/xuTPuEDIa1BtJFbNkYcdX1RE9nSZ4ilDlE4ipECG0oQmIiFRFM4uK3xJuFkiRKol3FG7Q7ZklIVaMJRL3pa1N2bqj3RMq23uKhEj2fu3m2NoMWv9L0tvgu62lIV1LTrkQMSnEAQ+t6ePes1NFUIVDVED4m11BlCRoi4ijWVJ0ZgnqYY24bnqNP9KzISzOxoKQAs6qKcg1Qgn19qSINt7ClydM5pCGtEwK1Z1MNhGmL+tyFlYZzKa3zszodb9V7qMu03MonHicd1OHvtWkBaT+gviwe1jsMWvqR1wi27yG0PWp4su1w1e3thpcdk8EFJtszia67aYf5aViJwCpDUZSgiwcrRm6q971smCRKQKv39dbfKnEPuAe3fVnrfzKpkU5gE2n8LwK/vgJV2sAX1e1aFYIwjNFzFnB9MgapYFziD4yE+QPDSGiLROS9H8W7t3YyD0+hARXJcM1JieU1ws5sjThfq2Aorp7lqydVyBxMkJKSaKsDmzBT1RxHiZzIzhylG9OiSi9U6+M0FRxo7WCdzXR65y3aGNsXrjRQXxyuuxEsxHuVYryC+MqtBi2f3mlv6PzeZnGEI9R29k1gRE1hEps+wf5C54Fuw92mo6sDnb2tXKHX6NTS5Gm79aLGmhP0NukqkL5jbapMmXQMINHnYMTUQFIUm9D0K1RgK1srISNpFH4wOEoJq6Q2xUJit4yIcSsAppYlWR0StcdN212USc0HBl22T+XliS6aXDnKotpFUJcFarMpgAjGaqgEKBF5KJE1JC3ItO+5HduDg5ojgdDWkow9tN1tqg9m9PVnmm/RHZKLo3WvkAl5aVxO91WtEYUxA2AXSIg9kTFQghMKEXqL/xNYScyoBIVC3oZYd0GT50X5F25q8q0IWlIoqZow0YC59jSmtktz4wpX60fpHku4t4VgsB7QdqwDEZHzqJUIerqefWWhKYFsi8cFJuLrOwBaHHxcATxPydVyNUz9cjD4Fih/pOO0c1ypTuHY73FRGNPcl6mf3YnZ0XvNPqPbzwCEunc8rAKEeE5oFUHTWFkM7WvjKAxXrSeuokB0FfKg/U9AW8JBte2npwMhn6pvZOz6znviCURqQBDxzVsNBzuktBlVUWkXjzlbx31GwAiB6UB3JJKyA2NX8+zO9PQ6MOT9AhpWkaF3CRE7UgYbhkBGpOuizg8CiZeGGVaxQazmKLcFSNLfuTmKVBMTy1HZ2EuPz5X4Qdi1Aq/6Y3ceXxH7q5khqX4FBMaoSNdjNjm3g+p+y2mrt3m1tzSToGVNPBe1axiVckcdyiWfPBC/VKo+aCU+KR6HGohA46Ax0madQBCpFlD3HK6QK/Bgd3RVJWFqUVuqvJ+hUTiyftaNdzG4dV3ScIgD8s5RP6dhB5lanZGhUj9Hz82AccN9bsnRt2ZCjNYj+b1ZLw0HpsHZgUDUZFJhYliqBGsCNRPC2sl10vpQBF6gCF0FoQxhkVSXFKI9G9UYwdXPmRNoP/TnprtLGMp0PqcIeIqOt9QKgutAKCwrlEFCysyGCBII6mRiNVoUZFS9qhJLmDExDwi936GYpRS0h1SVYYWBsOJEquurdGlC7aqisNQbnI6WhTl6+TYGCdIIgEqd/sgojp8yXpLYvMqowve6IXxf2is7qYqh1q/nIM3iQR5kiQ1pGAXp9W+FIny49dDfEcQoAQREvzX1dMCM3lCtVxZIvxI2/2rcTNyuFUB8KHWNUAe0fnXbAaztjLbOVFoaUMMBUJA8UaCnpCsVHF7lnTFRaY7DqpAXuvHT7MfVMzyV7LxRR7DLINztuLfBCWoVn8t4o04LXfS6g6Sp944rjVW8VAsKvexjH9fh4htO4srhKKn/EWMKS93vUIBBIA5QRmw449qN3oc9tS/i1jgAK7EFJArMQZUYjIbJgbRHl4czj/Q4sVwjNZqSzBNFAU4O2tg9UC1y6FD2IKQqJFGXABrJs4FxpKQhZG0Y8mgqGan4hCTKuJKMWNXs48MIVJWAuNpDO8gkQHrUJwOKzxufRg0EkRefwRjDhXf9eFcq/JKJjGGhhsvfUUzSsVEwzZEPIi86JBOtYZ+RtkXb1cepn9no/nQ96F471G6EoOcIJm1PomQhDV6u1lWvPpKr+21uYNCQnb20je0Qc7Z2ZaYyHbxEkjQJTevlFmBg/BEO4dpJ1NlxPa0fKCca9JQQLkesEEPsHxk+KcSR1jNq7B6V21XdURkBigTr1xrMRyuvQhWtEEeGZ32dmrCAIipjiVQiOR9MUSk21gwqaN+TKCCB71z1tcVshgOtggkgViiHk0SjQ0D4BYlgZ0XS7Ix5FJnQGtfX0N4pSe0hGM039ZXqiXpTY+ySqlGqQd09EDqKRYiEnK+6B9RkRkTJ+4gFKVMABgUUOpA7vc0xpA5qjhAQM0SV2ag6gmk6aUMIpBJYSNBRYAB1FQqJugFz3RE6jOFvVbNpORO0MgOjKrsY7g1jPYHyKrIAIKThrg2zJaMqolJxw5obM4ZZw6ld0buYJVVoqvOZqktkcJ8BQrqGeCFB+7eu4oR2gZ73cuTLtTq9t27l23e8kS6H9jjThB1GB/feVqbbP0UGDoCEftQ/QKE3pkyEUdQ4KWCmav9V6paA0Xp9FzPlo0L3+nWVHAYBYu19DIZ6biqkKKBMPAmfrZQRdQrGiASJgrYbsojZNF38gYvHIGjggbIaRUVjjcF6wDuEmTWK/MTMDg1JVJVADAIQZOM4FP9MOAOi+IPNUsAmNnA1d4BQ2A/rOCoHqUQPTVElIVUTlHtUGTDGGGYGAA500rDMTGLF7oW8SFmWIuKciIh4Fzi0oQeYOfALvSooU4iQQFVIAR+OEq3tBuOlhcMzGhlprJTEAJ8JinDuan1IV46Ik/yBR4JjtH0RX3smEKEwTsXUSA0HGNIkAYvvkVOZuc51BVBoS7WnGls2JvT6iUhtLxmAI5EkPgWadl9IVCaCqiKp0Hz+jiFNZWivDADbVrcdkNIdUj5J9qMRTutIjlST/OrjvkrjuXdnIJK0+zFFDU2IPGMxrSaZt146RKdDhH+V+plNHSV1tsLuzguJhceEgaON6MqWUo2PmjbRtkVb9YC2xqe27QlbGkEUmPj1vbd8iZHCIGmrL6AaSAQh3jSoImVFxBMZLK3YGTrAPgq1h4q3w5HznjoNhHdxEmswYBSZNRuV6q0gQIK+vxEiZXCweBVVTS1/wQgOz2zARsCRo8UatYYgoAxBFgZKRipJIA4zJc5XGBIi75nUkGRAxrPD+cHRbHE4W9w5Or5zdOvO0dHBfH57tjzMFofzw8V8tlwsrTWeHXMwPA7jH0j+Wrpys8k3RbHJi9P1erVZX2zWr85OTl++eHVy8vLs5PTiYpMXq7Isfdlo+cMQARnUCySI4Smkot6SjUpQIqFiLCTEMAQBBZwCbEljpSDNjQGpmxoRtX04zktoM0U1SPELwOH8R5ifg5nuSNbbZjU3qy94SlWrwA1ijkFtv20TlDbzhFnHokSqJjOZh1OoxCZvEhUQMQsD4LBLV/7PAJs4ThV9ikStMd4LDIiIjYnNH00/kzLb4AOMWjIOEliLqlGOv742bayRYz0yecHOfRhb8qpd0X1dUAGRqZI+QV0PUGJjVCSQoQdYQ7FKKtTeXoKF+sQagEz4+77ymF1Ti/2rBoggqV71XL1sOaFuBjG7yg3bQjVMmz8JVXk3uicRQWkR78JeJKkr79a+3xSXVzQUDlijzeHawLgKUoKxRuNeTxuoMCobkLA6jVLo3lKtLqaRY+dQ7OGYcrIhAwKHuDhO7gCVWFaN7KCqOMZxYFQgmIkezLL7t26/dffhVx4+/vLxvUdHdx7cunX39tFskRGzMAuQU5lrkXu3KvOV+BfFqtQ890XunFMpxEmELBCiQjFqlyY74MzYmb3zwL7xVV4ckrklZokMhLOz8xcvTp48e/aLF08++vST558+ffLs2cnZ6WZdiEjVd1TxV2FqDFu1ySkBDhhH3UkcoLZY5BcZmEodvXtN7dSw1zrde+FcYQHWqr0g8irMlpgEZAwyMQIWFVYhIGPjQJ5UmCwAZQNIKK4qRXJQOAG9sGHV2HTCBqIaKaQSU3yvohKLIFptkpNv5HOS/VEm+NEtQpuwVHUHDI5KR9NugcYHkf3R86qnSpGq/2uqfCLaZs5ooj8+UhvY5ovhK8Y0LmHI0OjUj27JQsQkRPAD3cvoimBj8BpAY7RRRJfdrbWH7u9V92n6mQmvv2my1Aq8rnHPKuoPBJIBzR/u6QtV+jyRMIEulhohoAoOomgzTeF3jnkJGFCCAbwaYq5lJLSpAjbVOiJDUBgLJgXDhOyEOKJJQswSyxsa7J0WbG4tDh8e3v3qvUffvPvGe7cfvvvgwa2jY2szzqwnXVFxLptP3eplsTp1+YnP11oUvizCXu/EERVBWYwiB0NEfAX2SZB3ZfVKIr4oy7UXAhmyc8tL2AOb3Z4tl8iWt+Z3Hz36reyr/wVlC8/i3KuXLz/++MnPnnz40/d//tFHH52+fLVarYhBmSW2AVwNza4wIcyHioQQV9WTFzLgAHtHTRsiYkpFEWrtkiB6kXYIJ97CN4H3tLBsHp7nltk7VwvGiPdpG2CskAeVWYBIM8OAOlISqMQtgBlkjBAZa8l7CdUuYyOFCooqodBKLRDxOVYTk0lFRYWMqeQ8BcoqXpiq3yWSKZhJJeoyDVY1Es8AZqPe14Pc6k4Adu+fvVpCz585pJK1YLDUIle+ar6iWjE0BWVS5k/ixhg2gWkZwFgrc9J8tHd5IPUE3l2tVtpd579kCNMpne1BsUU/wsIEKHb/ECz9eJWJ9f2hKH5X7N+RrzCV1Vwk8qLSkU4S+chsMajY+rGRKcbmIZozFJitBE8KthHKT/obVBtaaqB+EisZUmYClEGsEQEwXH/WAezd+fKr9x9/540v/+a9d775pcf3D+7MsqwkOaX1StdPy7MLX6yK8ll5cerKDXRFPhdfelGoVxFx3pci5L0WpS+8dyqisild4Zzz3ouHAARjTCgBqyqMEZUiIAi+8CwCjiGmqkIMYcnZ0mYzxYHNbs0Obr29fPT13/y1P/yDpWj+6vT9X7z/k1/87Gfv/+Kzzz7b5C6OD5uAfGvIAZySEozREB5jyIY+zQCqZzE+QW4g/J/GkPG+2USl0mUKqF5NgoA1athDoFSIX9psRsZ57zhUUWKRi4nBkdKsUFUNjyYkWFrP28gLSUirUKNEhvPSx0pMnK21kEYvCDY8dWu7vkO1CqNBW6q3uzcL0nFYPiFy//q7uyP93gEQ2+sjrofuwTCQASQCJjx8XVXvaCeqDa6kARpNOe/o+3aN1QBaI4OU+5+UTPvqU9gelTNVqsxNHI06A+ieugkwKqmXWULlbnH/uRZH7/Q5hZHnmj/ebm9BE+mn0X1ES6twXJBkKoh1BW05rCnAUXqhFl5SJlYJ+VYlehwzAGPCgaG1on38V1Yiw3Gcw17mVdjagN8oYjlfI9gLJSIDCQGWYcOmVILhQBknlRnz3eXBW3cfffvRl//gwdd/4/Hbjw6PZmwd+RUV51Q8d6tnfv28uNiwK8Q78V5048q1+HNXnrty7aR0znlfliWJeu9EpHQ+4Kgq8aKgROLFiwVE1IsoiFWdSu7EKZVETomIhVWIJcAQITxXZQDMClVSwyaMxtzY28vlvYOjN2/dfXN5eE/Yvzr/6Bcf/vz993/+059/+ulnm7JgNgohkVA9AZGIqPex0CVKItDatdir+op530TiCHlLrDpJN64U3zRJtfqNewpXUzDr4LsC7TBYWk5taU2iYoWhLh2wqrWAVQhYwGxAM5NlICUq1HvvAzwYSg/WWiF1AUtgWBhVcqpC6kUssWGQkieRgBCJQtmqsJLzzouKk+gP4CRCc7E2E9kMUb8pFKu10tGSyvO5GZ9EuzT5e6tjWHgYX+ltOZr4CU9iFtWV7Kap0USdK+iAH5qmOgh9FtBlCTyvAf3apqVy+R+5wl3JOGpY40K7xXUFfT5Pr8K7szzQrzah1do28I197Z0kVwAbgJM+jEr4E43efYxMA77AHDkwShIyhsAOIjRAP0AcLCyt2hiR1QrGHA/m0D/HIAYrDEsQn/NywLOHB7d+7Utf/oM3v/ndN99959ajQ7tg8hvanNLFqeTP/fpUy1MpzqTc+HJd5CtfbLxuCu+cV1VPunZl7rxXKpwriiJ3pTpx3pFX54RKFxeQEqkwkVEl7wXw6iMPBAwSKwRVBA1iJU/eB8loESV4IRH1IGE4DgckiEDWkOVnpyc/Y/PX2SeLRXb34OCNw+Ov/MZX/uB3fvNPxJw/+ewHf/t3f/WD73/4wfur01OCFTYcSEChTcn7xCQ5Rh+kJsZH7WalxnoeA00ucn0rVyNfs9FEGtq8BnBzrS7DhI+BVt5ggOGShK3JYGYCx1zVPNWBlNWwUfUBOzKWVaEqUGUho2SIhEnIAMSqxhIU7Ln0zjFD1SKwqcQ3on1hd5TG12HKDjziNBrYpCKXUTCb5gQ38pqw74Mn7nug73zl8hAQS12KVbpCBtDS5m5358YMQKDczgDGufZ7ZADpJtt7c99WsPONEFSetEkG0EjXaSq1FDdWm1pJUDvqR4WERq5Oe+EgQVdbHmqMPp6oIGZOvL0a3lFlpmLqrCuI1sMmJVY0tYTwLsMcQnuJUKQhw5F8WffeGo69wQZ1bUBBlq1GFlIAc4IrF1lGuM7qGNCgGutBMBbixbkDnr1759Hvvf3NP3z7W7/+pTcfHNxiQkFlQf7Ur09k9cKvTihfQxwA4o3zp/n6wuW5c6uy2Di/Lpw4Eu82ZVGIbPLSexLxUnoSgRdVD1F1Hs6LiAU4tJ2RGiUSD6iEtECUmVQk+Bk4hahCIeJjyVYUykJQwIts1K/Z5EqFsieoCXVvEAwZQxnDGDufzeez5Xx+b3n48Oj4reNbj3nBr05/9MO/+/5ffv+jDz4sioJqpSAvsd9FKeQBES6Iloh+OIrsdTsj0GGraF0bJf0Rjdsmbh3gSEB7u0Rvr1DVpkM4ZAAMIrLWqvMGKiCxhoiVwYaMhQKLzC5hDJMTcSIChZJnUpC1mdeQ6ipbI4B6EVUSz+KZjAccQZmgyiIzMAnWZamq5AVeIF5ESq8he+FgLalxhFmpaW6ogumQAcRCazQBcM1eJw1duPJKDt2/2FZn7WUAY5nBaAbQ6jru1yk7+j/t2sxrLWLvm13oGCs/ET67kg+nDG/uUz4z9PUP8sAg029X+9WItCsC+2UnitHkYLDy0fbt6l5V3NABQpz/YBNpKaaKyMIxED4wFIGJYUg5HAwgkITXMJRjnUCDpaIJ+YRVUpMZpqDoKeokE7y1vPM7b3/9n7z3m997+2sPZ7cM6QWtTunsFW1OpHxZrM/dplSvmRGDXHBWlq82601Z+sI578/zzXle5mWpIuSVXCHOaynWeSMk4kVIRcvSqyg5L857derFqbKqMoGURVW8qAQcwADqg0q5FyJPBmAE4joESuo8NPDWwUIZ1ABzhRrrAAd1RCWjZBZlVaKZLc2mnNtVNn/BZz/Ck8zo4Xz+xu077/3a1//Zd7+7+fTFT370o7/7wfc/e/JpWTpiBqAuyQOqGrp2N4KRVYcB78DpP8Za7/zVwIE2xcJ7TuakxnuCF+WMPYmynWWZUa/eMwiqHNjgBgzmIB7HMIbFk1Eij0yNF1FiY40yvC+tx9KYV7nzTMaTgFzNeDcmaAupJhJwgSgJI+J1ewuAqeQltNPgyTTU/bvfyOnV9rQJAf20DGB79R/deJ+oq4FTbW2mMwtb8Dujl57QcMyb1AxITUOQTLdjmO6gBAS80vlRNGIT3SxEe+1UgzUSSMtxN63ms3TOV9hgDcWVpEVLDLn1LdtUOUEwdTccUtGxhL8f+OOoBeXr0as6hGNnUa0Jw7ZWztFAuAm1BMPNQWK0agUgZlYTOBIK5mgMx0TGBqdiGI3NX4ZRm1kZBivFIwQKsiYLfb8CzebzmXLm9YE9+O7jr/6Dd37t99/52sPDY0vs1a3VnbN7rqvn5dkrn5+XOTIzM8YpvcqLVy5/tV6dl/lKHAmREyh556wQxFtSeLFkIeTLUsrClbJxfrXZrNb5JnfeKYn4skTVShcQFS9K3pOSBjKQSIgQmREAaPHsRZ3WLBUREQ69w0HZRmMVRCvozFhLzN5w4QPJ1RTQ3BgwEzNZJma1CB12R/PDN+49+Pq9u1+ZLTZPn/3lX/3VD3/4txcvXsaOPO+iVYFoYzoWrGskquDGtKAljwtWURWQVL5XvaiTVZsPbJE+YrowFUJiCuKp1T7QrPfGUzpswlZBZEhUYEMPHxvmbIa5zY6zubVYqVMxJD4wEZwBrCUvxsDMjChKFQi0FKvIXaHM3rKCxZVHBHV07kS8Jy/kRJWcOCjBq3qJfgMiEDGJ0ICoxpdVkbhKS2GuLTIYqzLdvVt0S3CJ3msG4n2demi36j2tvYV7lQCmz0ELqI2stZvLcKmMYcy/9wvrznNFD+GqaxFDOiaI/6yoifkJAJVUBVq+vghNIREcboSjibUlnacUjwcmRgMrxV9ITdXpYzig+daa8D8DDRuQ4D1grFGQNdaDjIF35bFmv3rnzT9+7zf/4Tu/+u7texlxSUVO+Rm5U8lf+M0Lt15p6VVhbTabPy9XJxeb06JYF94Jleq9igGrqBe4ovRFeb4uNODxquSIxItzvnBMZIks6O58RtmiLP0md2snriiKvHReBGBVVnjvvHMgFVFVFQnEIRHAK2ZsLFGmvHKlJwFBxLEiNFiVSkrhBIESK8EYwIIYTDhcHii5jffIrIFhAyWCMQ4gy5RZyczZSk5fnP0k+8Xdw6Mv3bv3ld/73W//Z7/76fu/+MFf/OUH778fBPPiZ1NlZRweOYczVoL+hLaXXG0ovTfWfFnNA6Itfh6odwUVCU28pLV6o1WgIJlliyObrQsnPrZGiIGxmYgPEJBhhqpzngBybMzMRWsqzHlGpBu4MDtrvMqQES9EyhzoW0JQNoxAyVV1IobZwCiIxP8SOv5O2U2ukAG0Y88JGUDExNArCEmvEpDE+CPzEz32kW6P2ccygL476KUygDp66qL/9SiF10O40h2kjo7pQEWki+BzaHuF1Ayc1rvQMIvSLt+mgT6pVWhdliBDqHRRjKWKPR36YKNuJSts2HGCyBuIiQzDEEIpFKTGEivYkCGCUQDGgBQZB14TwxswG2ZrYQwMwdMtnv3Wg3f/xTd+7++//a1bdq7kc8rPtTyj/EKLl/n5qS825AkQk5358un69DRfbVSdcwQo2HtxXi5cuSlLXwo5US8uz7X05FWcGDa+FF+6Yl0Um8KLiCvViTqB4ZmxB/P5IgOX5emri9W6yL0vyvx4trxYr0W9kvhwAGiMPyX4xzlZQI/nM2Tm6csTBUDCqpkNXc+hUZkDBOW9ErFXcdFBxjIgbDAzYGssm8waNl6oVFEDtnaxXJh5VsAUBGEzn/G948O37z96+/hw8+TTH/75f3r/Zz9x6zw6qGnktUamEDFIoEqBQVQrripIPYmgo97TVvlt/tKnfW9HGEcygNS+j3ua+MZaD+LQ5wFVJoGCMcsyY62d2ePD+eHcevWb0omSMjvDmjG8KNRYM8+MEvJNAVEpyas6FQEp6cJa9bTa5OIUTsl5FXGi6j15MT7SbaP6ECPs/hDNlJ13wSY0iIhAQiiwXwYQ2XrdsxMMEz6OhhieA2et6E5G0PZ4H0DUQK3/8kU5AGonSeVtW+HI8dAe6u6vlfTCaz4A2h6hkSbO13AAsAx8O2MYOEo/zXBbJI7ADLYBmIp/MRUEBCgH+CK8ktiQwsSernBCWJABDAMQJjWs4XQwoaMJJjNMCsPKMAAglhnWGGPYyf3FwX/+9q/+86/+zu88+soRjFJ5oeUZlaeSn7j1SvONSkCyLqT4rFg998VKSla6nS1V/EVenBSbZ/n6vHB5UXgv3pWssELWEzuxSmVerjdFUTpf0maVu9JLIV6ldN6LaqDrOFFPDH8IzEkzVVW3KsuLIs/ArnSeFICIePHK5EovZKAwSpYpI5nZrCzLsiyDYIgjJ1ALzmDYwDIWJrPMSgrm5WKx8aWHIeGTs8156TwR2JgsI8PGGFT6fQs284UxBws+vnXuae3FQcQaO58/OD766v179mL1/t/94MMf/SQ/PWVmgldRDudV2KSDsFAlhhMMLUm9el/RK2o6zk0fANpmyFCgxoYmJgZ7JjawzErioWwtAYZhsozndjE39w4Xi6XZeF94EeLSQGdWRZTEZnZuDCuVpRcnUqjz4lSElI0xREXhXCHeOThRJ15FvJAXOIUQnAt9115FiFQkSHlbJeccAlgaDgCvVEl+X/kAoNB0FhstP68DgL/zFRmlae3a9HsNxxihHw1scwlryDALNNrvig5u9Jr8DuFGYqjFfEvVBbgLs0UWPLr9X+geSC1+/cghVEXZUERLIar0cLrjyRV7sCLrtaLyhO+Plj4iN3VaTh16G44/J8Y7KdMfiUpPPIDDNYTm0IDBwoTBZGYBKzEbCIRhAyUitk4y+5gMMJgk6M0wsWFlBHkWmNgkgIw5nHCBxwmYzBgmYQPDzIatyYhmQu8s7/yTd3/jn37tu1+/9cYBsaNyQ/6Cyhd+/bw4e1WeM9tFlq3JPys3r4r1q3J9LmUhxMQHNqNSPl1frL1be+dE2JPLSy11xpgztPCbi2Kz2pSbXLwXUXEiBeWbsiylKH2pknvNnZBXEYJXFmURq2p8mZEn9QjOvF6c87kPogzqxQvgvDNBbsw58o5VQv8b2KgXJg3NmcHAKtqbgUDwXhlqSWeZeXjr8CsP7y3t/McffnayKtakhcATYT4z1noS74WIjTGz+QzW8DLLshlldmNwBuutNczL2eLu/VuP5ublT370/g9/uD4/A6wBQoBL4mOLZgxghVSYjKonURVX54+Bv9QEbdITxpreH9A36iYQxMSGE/aqzFWVCkEQBMxcGhIlZgbDg4wx1rKqNzaz82w+M8dHy1u3l7C09q5Q9qo+47jorJllxhK70rvCa67ei4cnJrazfJW7ovSF+NKF0o16YUcQFS9aeg50n1DwFSLnoeHQ9CqhQVhin21kYTWuYS0gNsXfUw6+x85DdOwASLusW70ChmvuViotPgq+jRBbvhB+APuePy0eS+I3LqOKEm22T8P7HD6QBLKLbpOsjj0ufMdLW5ycQYVUtFj86X9jL2Wq8dkTgKkOLZMen4JwAMdqilQ8WyU1qoCYUPs1kfakBgr1lmCjOHNICIg1YzJGOeKxlNmMjcJYYQNrmJB5ent595+/973/3dd/50vL2143qvkJ+ZL0VIrnxfm5L4zhg9nBC8l/sn524fLcIYeei1s7V5RSll68N0pijSdSBZwaR4eczTPyXl68OCkL53JPXuFVSnKeilxcLsXGFaX3Xh2o9CIh0/ewXigvjKhKWXhXeud9Tt5nink2m4FFvVdRZS+6WM6XR0dFnm/ytTgPUXLqVch5UWKwVw8yquqUvGrlMVAF2eIhzoBePj3/yU+eLGzGMNEWha0hcucrZZ7P5/PZ/NQVF86v7SyzJstsPsvswiyW8wzss1kBk5v85+enH7L5yuMv/+67X3/+iw9++sO/WZ2+MtYwkQhTzHFi6A9BY1b9evRsUFfpoESiUrOZwWyYOCjJWfbqicGGiaP2qZIaWEsMYgHnRCvC8XK+BJH3ToVJObMEwPLMGsvGFI4z5wyp94YtGRI1WhQklskrUMKrB5EYVuPVifeGxFM4G0UIQV00sIJAA4LSuJQL26ULhpeSuN9Rg0kOAytdZZ4hTsskBbv96JjxBIuZTRCzoOmAT82Xbzk1j7VKp/okmjhYJQYgA3aPwJZicqA5BoM6tHrxetfMez63Ru6jpfCTsvgHYi42qPwDqgwjqnimn4B2DSDYmgMad/EQsJrwLmFjCBAmw+yJlQVslYkMkYl9wsoKZmU2hhhijLEZmNmAjDVqAJMBPPN4e3n7n773W3/0te++tbg9I9roZq35BpKTPy/zjSvmMEsz+7g4eeIuXvniQksCnOCs2Ky8K9R5AQMZW1Vab5xz5Qw0c+o2/tWmnKkcZtmc7WqzLja+2PjCudKTd1qWTgpflN45USGFkNdMhERReiPCzql3zq/LYmOg89ns+NZtqxyKwIfZnNkYk3nVovRzzjabcyodqTcgNoFLIkwwRIfLozJ3q1UeeqZD+BcQMyZ1ZakqAX8pifIyhxCsAqziwWZu5kzYbNyGL7L57MCa9SZfqbGZn8+Fcjq92GRZNpvNDhczC5DJSvZ/+zc//Whx8O5bX/rP//G7T9//8Y/+9oer9QWMCfIRoVM3akp7rRr0uPJfk6p9BbrVD2A00lefzPM29KrMrESGVCrZ8IphEJ23okOzsRlrJTQCIoaBsQxrActsbal0XpYZZkdHhyTlpiyz0C+YWTYwwMxmNM+KvCysOu+J/HwxP1875MYCgvDlARdDIOfPsixH6UHkERo+gl0wqwqEfcAlosie1p0T26nYfQ9zYN9iO427BSBttUPiYHypH3uJK9vzyLv+MKMV4WLX4VyLaA6ovo1pbqR9BrsygCtTggaGDaOrL3WVastFdbOH+DkDpyELGuCImbly3JVgm2TiJI8MWyYJpE8gxGiR428MkYIFhtiCQ72XWZnt3M6YhZlnc6t4Mzv643d+879+7zcfHRw68l7WZ6xn5C4kX6srvT82i6WdfbJ++cxfvHKbU/WO2ZI9Xa/XeVGqN9YcmJkQr/P8ZLPyohky4/Rstd6UhRQqhfi8lFLEOcmDuANvHMSJOC+iErIHISaaCxmnWjpSp95LmYv3zHS8NMu7x/mmKMU4pycnp6v1ihmLg6VhY7AR709OTlU9gNBKUIgzGtmBxthC1G8KEjgPIDPMIlEEFAB5zyJKolGqO5oTqlcm9+D+rTzfnJ2v2MwYbNj4YiXAcrHUjNZFuVqv51mGeVZav85ctiqyxXyZiTW8zJbFmfv+X/zdz+8sv/Xum//VH733s/d//KMf/qBcr4iNBvM1JTBUPQWqauoy1EoIrrm5X0TiroU2thSapYkElAFMxAYEDh6ggWKgDM2YLcESDKvhlfcHho6PD60vlEIbBhg8t2bBmSrlsyJfqPMuY4YxK3e+OFhI7j1KoZKJxbE40RLEogaGLJFANIZCTEGGo2qNh9KVbdOuy3QhXd37ftQIBAT69rvd74iRNSdXHVvlGtwKCfKCfmuvaWTqg37pQIaRWPpBRnbvFFtPjfx65c1+0SPs75H3xVFeR0f4QhjK8nirNUzN6hm8hvAHy517j4a6mhTDWzo/VPkVIu2W7NRdki5fJWIERBVNXYQb09D4LUGnk5mDJoFWhilBxifGp4YVpDAEscYSCQx7kBqQYQkF3iyAPoYQyr8EQ2wYzMZwcEPJDC9mM7Yzq3yPF3/07m/8H772e28e3iEqCy3XKEqVU8nPtCy9M8xzsusif15ebNRfaPmq3DhgJf7VasOAhcKYjXNnm/x0XXoREPJNWRSuyHNXlN6Lz70vxRVeSu8LUS9lKeLJK6uoeq9eyHkVZ1SNeM1LKh1JAbiZRWaMJfJeN0W5Wuebi8IXnnxQICLLYKiWhfeFzfi3fvO7v/jFz1ebjSuldKVzhbhCvCevFLIEr8x86/g2Ea83G1JdzmxRrFcXq0B3EfHqhGGrUyBIB/n7d+bf/vrbH3708vl5sSq9KAzbQKQCG5PNVcym8JJZs5jTLBOGtXY+n2E+88YuDg5J9eTiwqu/dfvwG9945/ZM/+4Hf/n+z3+qIiRKQlCh0MRWybHFkqA4ND0B1cFUdxHXO04i4Ag11WoSVEC4gALBoS4jh0Q/6Fx5CCPaZMfeERAbEpABwxgDMLOxMDBioAawbDLmmZ3NZ3ae8SKzB7M7t5d37xzBIieaWTMT83B5+0vHDx8sjjJrPj15+fMXn316/sLOs7Ni8+ps4zalz8uycLIpfOlc6aR0Uoo69Z5c4WwprJ68l7L0jlUg3nvvVUTFi5cgDaSiQVpD6ypIrdYdR086BdtICUkFIXoxm/b6LaacNy1rUp0A/lR9GDq5BpDi5qkIsGlutSUP3Ilrr1GrB1cOTK5bsaiTdkizk0tvINCy8tErXmqq6Fkn0rVXWsrxjxaDYIrCOkEDLvYHMCH4JZFhH43OiY2VQPE0TCBrLECOSTMmA6K6R4kJZKwJ/ishhzBsZhmDOTNsrT3G/O89/sZ/9/Xf/417b1uitRQX7F5Q/qw8Ew0bAWawK1+8chdOpISufZn7cs62LDZW6d5isXblWbF+dZ7nhc+MzRQX63yVF1qKlCLeu7wU76kkV5RSqi+9K8V7cqX3XlQMkYorIcqlg3gV78rCQjOLxWyWmWyVl6cX+eZ8U5ZOPUiEvEIUbMgLXGCNlGxofjA/vn1bhN5+822FGkvZLCOoirNMMzM7P7s4P18/f/7y1fm6kNJtnPceCszsd3/7O3lZ/NWf/2VxsQ5gHZFAoeIrG0o8e3r2709+dOf41t2FXVg+L/1msyEFsgwkfuMzNrdtVjqXr7xsjBBJNs8zLya3y0VeSDbPHh4fbqR89er03/+Hv7r78NY3v/Wdt99772/+/D+9+OwpM6kYIq+ordMTR9VWBrB78ValUMFWWhBCxy6RD6ht5etsiZXJ1W3JXM06ZgHNZmZujFrSjGlmzMza+czODS+smWXKUNCdo1vWZF+/+/YfPv71b9x/Z2kPZ5wpiVf/YnP6g6cf/PlnP/qzj38ooLXBxhJZCDNKR0VZghTiyUNlkZnARnKiAuNIfeB7JlqiSaNyd7FGS+mtUXkj4qLtQ+K1/+g+GUAa7Tbadqnefd0D3JsyqWqNjlPEujypXkRcsVxUW6yYJAMAB88TjNc9AgRZHVcdt9vBXTfE/v2F0FHdqfk/GKauRs/eEGjHiR5t6aqibaW2P0Hnh63prjQGqSEGwTObxjdGCYYD4dWy0cQAEsaAgwMaTOjPqr8xSjpbZSHDYMyYPchbiGU1sQIM6NzOichaJgYCe89mxnBmDBs7E/ra8Rv//bf+8E/e/vZtskKuUD2l4qlevPTrlRSWzVx5LcWZy0sVT5p7d15ucvGGuXSeQKcuf7JanW+KjfMZmLycF8XpxaYsnfOB3Q9XOCmdK516Eqe+8K5wRSneqwh556X0pAL1JD4rPEPmVudM5P1649Z5sclLcQpROFFP5JQNGXiId6UaVXblwWJ2+8GtkpTn8+PDo4sXq9OXJ+Kd+NIYJfLLeXZ4uLx3/87Dh/cePnxw9/69003x45988PP3P3r+4uV6nTvnDPRXfuUb2Yzf/9FPTz57oaXnbEZRhCe66oRAOTMI1JfFcsHMrpQ8L4jAyAhsQYdZRsguSDwZUVYzw2ym1vJ8PjtYZEtrD7LZYn6+Wb1andHcPv7Sg6+/++bJRx/94K/+slxfkPeoSJ+qSupJFSrqJdYDlEJ+0EjbBx8CtMMbNbXWKKe9sbFVUFXUVjqyho2AHDkwG0PixSixtSXEBzKi4ZCJGmNgYDOzyAwMY8ZmkR0czk1mzTyzS2tns6OjxeHB8lcefvmPv/n737j/bq7utDwtg6BnKB0bPbBHS5799ZOf/t//+v/7sxcfrzdFmTtX+M06d2VRrDb5ujRCMwcUzueu2LiicM4771REyHsSJS+hkTAMQtMdnVI/k99jIqSihEi4TAm1fSqnDncIj0WJo7XYPnMyrR9sZQGNHwBpFJ+eb33m+9byr46WQKccABVnAQy6xAFQd0hyd2iu9QDgpGyrN3YAwHDrX+N7TQSjmFtSJJFqB2OiILOABIBhiv69QCD2KLG1gRZirBWwQMiaIDkhTDCGrNFZqAAog+Y2I1LLbDLLhtmQNZmxvIC5RYs/efe3/9tv/sGXF7cyEiEtSc61fCoXJ7Jx5DMYL3Lu8wtfOCbn/bosSgkhu2djcueerC5OJRcy5LVY5Sfn601ROOfz0hWl805EVEKYX5au9GWp4sRVDV4i6r2oEHtHvmB1GdOhMVbkYr1e5UWeF6oGBBWlQiCkriT1VtgYYu+MOsP2YLF45/Hju/fu/uLppx989Kl35HMHERJS70mdIa9akngvzmnkOh0eH95//MYbb795/9FDns9XRfHRJ59+/MHHL558CvX3Ht6/defWxSfPTp48ywuHsDmKxAZXxfLo9mw+P3nxwhDYsDUwxopKXiIolS5NZo1xCkeWYD1UkGG2JDuTzJjFbHG44IUe3rulhl+enl6sL3iRvfe1L7957+jHf/GfPv75+0RE3kebMQmG6kLpARBUNrcfALUlao/dEaMUhgkCOYBXAbNhBMsDCV23AFkIcbASgmGTWVLlzCBjE86NuTUzu5xnx0eL5dIuj+bmYL5YLL/7xjf+99/5L+fLw0/WLy5kI0FoltQTFT4vNfckCyzeWT5eXeT/+j/8v3786sNNrpt1vlmtik2u3hsHn7t8lRerXDbeFd4770svouSFvCevKkJOGnKnHzgAWoJuoqQUKHAtU8kvxgFQbzltU4nRRrDEwzblBbW0d/oHgDSetwMHAA8g6ZWKYVpKSPkzkW+bdgMoDx8tLf39phkNwjXWP9otvLXtq3Vs9GoPXOv9BSWe5jVMJKi0UJLadcLtQWKNHRZPPIBrKmpoum1183Is2HKszQQdehs1AQyU2UTPACapHQuCWFuQcTah0SYwqeE5aO6rgomBDMGMRRnBLh0zNsbYoOhskIWOXmutyaxBZjBT+53bb/2Pv/oP/+Dh1xdERM4TOXKnsjmRcoWyUL/yGydSqr9QV5KWXvNiQ0RQ8d5l1rwsVieb9bnQuixLL6vz9fnJ+cq53IkrfVlKWToRZcUmd+rFOykK55yqVxItnBMiFe9Lp6WfwR9lWBpsiuLkZONzKb0nEBMHhUgpSymJxWcWKo5LP8uy44P54cFivjjwDuer4tNPX2zOzhkgLyQOwUU2jrjE2WugqgICSLwQSFTmy/m9h3feeudLb3/tXRzMPnv54smTT55+/KxYbe4e3/rS/Uers81nH3x8cXHxxrtvunX+5P0PxevRm+/CmOL5Uy1K9eRdqeph2MwOwYacqPPL+QxkS2KljMkosQ+sHstmudTZTDM7v3VweO9wfmuZF5unT595nx/dP/j6175iN/nf/MVfrs5OACUPFUfioOFIUzS1AR9VeKWZ7qkRJbcgz9r9AoJGkyrtp4mvNyQEzmCtoaDRAWZrI6iYMVu2WcaGs1lGTGzZzuwsy+aLbHmYHdxamOXie2//6v/w2/9sVVw8Kc4KiLFsYCwTDHnQud+sJF/J5qLIUeg7y8dLmv3rP/1/fnZxnm/WrCpOLs5Xr15cnJ6tik0huafCubIkp74kElUvpKqlI+/JexIhkUp/EtCgBtjbjqPkUygJSEuLv3cAMCCqY8100N38/W1d3NreANNgul9vGD8AuOV62DZ5GD8AukRF3U6CjIXl3hbPXWLlNRwAPCK+9vkeAClRdYw2Gg+Gqr7evN4QCTFImbXRbgPUVAcAMVGtpW6tgIxhHx4jyBqTsXVQYWjoaOIMBrBQQzDMmdUoVabWsAUx1FhjDVtr2WYGmHP2AMv/7Xu/+3/8xu++aY6ciidXwOXqSy0vpLhQufB5Lk4NFepflus1eSdCThisXoxSSe55fnFR5Ld49pNXz0/Xm7LwzvuLizx3ZemEYS9WeV46F9Q5N6peVbT04r24UryqcxvyYiFLa+YG1ssqzy8u1vnGwalVJvGqql5IgqqXLA1/6c7BvcPFi9ONscbYuQO/PDk/O83zi43Pi3A+QcVEATUvvrRgJS+qIEWQwSAfbQgRXVzIMEjAooZ5nt1+cPvRu48ffvmxybKPfvbxk7973zi+9eABMsrLYpZl64vVxdl6XdjyYj33OZPkuRPnxDkiImRsDJSsteI8KWbZgRNSnUHBBkQqhsUYXh5pNvM2M4ez+d2DozuH1uDVyxcXqzM1+vY7b7379uMPf/R37//4bytzOU/BdTJUg7V1AHCVtLJ2D4AOuzyFyPsHgIGSMjIWhLZBVSgxDOxsngW8hyyByWYzO7MhuTSZyWbZfDabHcwWx/PZ4fzuwZ1/9Q/+e3j/0eYpZ2Y5O8jILNkezOaZMRdavPTrV+78xF8835ydrdduXX7r1le50H/zw39XGvf85cnTlyevXpyvznK3KaUopfBaelc49SqliKumh/PGFaEDhESCzHIEeaR3AGjViBSrcL80B8AejWBp3RkYB3a0tvqbVHodLJ9EZI2HNfohyfGQNjhwnZa26jW1Zs5lOinSZiuk33spGepWdN9IaASzg9EDMrw+6CWTlZrFDxCZILkckH1U8RcYMaMyUdANbIDAtANAnEVntxLCzDPDylwaAhsYKBNZYGYFBMsKmltrQZlhawxbzgxlsxk4y5z8zr2v/o/f+sffu/t2Rq7wecm0oc2FLwtxpfqVL0uljE0Of+o350WRky9I2OuxsevCrVyxKjYbKc/LPC+KV+tXm01BXn3hNnleFG5dlnlRqlcSVq+uFBYyQmUppXgvKL133kPdkdHbhzNLtF4Xp+er8mLjBCLEnueqRrz4UkVIoiirsebh0eG7jx46UT2nT1+eXpy/KIpchcgbkgApSyTCsZCKYWNIISKqCP8nQqQzwyph14y9dFKKgsAkJMVqvX56/uSH788OF298+fFXf/Wbb/zebxV58erpi/X5BRHOXp6cnZwZk8lFiTz3WqiqNaxkyyAXo6KlqGrhCgMrROv1mbVzUhUFhCwDCvLsvCCbc7b0hV8Xkl+Ux7cWD2/dPZrNnz5//sHf/uzZk89+7Ve/8eDhG9//s/+4PruIHs7Ri9iErtco9QGoVMZ7GHVljeFPhGRVK+JQkLUovGdmsCqiTAhFEwiGIWONyRigbJ7NMguoySxbVgOTWTMzs5mdzbL5IpstZnO2/+xbf+9odvCjlz/17A7s8pZZPDBHD2ZHCzNj4o0WL3j1Ec9MiTwrzzbrjS//+umP//7bv/Xw8P5/+OBvT9fri8KVqgAbY02G0ufOeTaVKoN6Da0brMzklcBGBD5Ua5hqaT1mVtXG76yuBcdGi65Herqig5JXW0RBElbPtk0fSY6lI4YzlQv0WG8BXeYAGODIpyFtaOVS2bYz9hUBgbYB+TWWu7sddHpj5mVX++SkGS08+FgxkEQ3NOlSZqmzn+CQ7iuulFaGNMoQSMiUUPN/QJk1xORIAuHZG/LMxJgZS1GiRxQgC4DVsjAZY4yBNTZjZAaZYWtYmZaL2WI2v03Lf/7V7/63X/9793jJ6h1kxe5E841uSiVR2ZQbGGNt9rK4OHV5DrdRyb3M2BwasyrW58X6vChLkZUrTtYrl+fwWOXluiiLwpXeXxTFpijLstRSvYiSIUG5cXBUOvGKwm1U/NHM3J7N1Lmzs/X5el3mHqLkvQqMEruSBKrC4tk5Jraz7PBgyZytcvrLHz99+fJlUZQET0qAGmKVUmKrvar6YA4ZfFcsODjuWSYLNgJVyWKnKwWnweDYaKz1QT3AixIImb/wH3z/gw/+5n02enT39qO3Hj58+/G9uw8Mm8+evfzxD390tnq2mC8X2XJ9flGUay08OaH5DKTBaUy8OnVEDGPK0hu11syMMinUi8ZtyasTlF6FitKdrDf5xezO/dtvPv7S82efrV5c/Mc//Yu333vne//gv/zpD77/8Y9/EgW6CQkdqEaMq+invZtI6h8XqlPV29gYUQmQkYgEihgZ0aAXwsGhERmTsRDrHdQZKsXPXJYZnpMxIGPZWMxmNptZY2GYWejB7Pb33vy1pxcvYbHA7JY9eNPeeWtxf6Y2KJwuMD80BwdmkYFWPn9lLzYm35Tlj59/8M1HX/6LD348N1ZNRlkpS1tqUSqcFRYCvDhnAjKogtABxmBiERKufOFvsIl6vw+9vCzrfjTQXhoCpLi8KjERh27YRLUmdTGvFVibdDLpjAic9JRHJIMwFDQUJUNeKp1hS7XvqzRKK6q70VRttK8RRNvAn9S3IJYQuBsBNW5oXVMIJYIyAhygXUiHe41gyeHKvSJ5rVBnYknAk6+6e0UJzByiOTAoyCsxCylgyIS/GECZOXSBBkkfawwsHJSMGIaxmRoCw8xMCbKZsYZmWYjV2GRsADuzh5j9+vLt/+Ebf//3738tU/VU5lReSHnqNyWrEkpxzrm5XZxLeVZcrMkVrIV4r7I0EHWvitVFUa7yfF2Wm9I59afnG0MoC/dqU27ywomUzue5aKlWAFChVBYlW4uMzjaFE4GX4wwHxuZF8fTF2aYotUQQcYF3xjuryBgleRFR0YOFuX338GC+WJfy4uT8/OSVy0VKIVVUTG8K/4tgSJVUxasvFV5DPwzbvHRQNUw2M2SteJ/n63VJIk4VSt4weyKQclnW/szMTAwvjhnGZMR8+vzs9OnLH//F3x0cHr75tbcffuXtX/vuN1++8WB1evaNb31ztVo/P3m1WW208OJktV7nmw1t8nJVkFcho8peyDvv8tXCmlvLg8Kpl5JUVi4jNuqVfMnlTIr5Ohe/kcPbhw8fPt4crZ8/e/7h3/3i5OT8W9/5zsPHb/zNf/jTchOoFqJ1DzmZdtVQ0tIiVylCpPqBospiaCsPq56Dy0pwkBFSAc+yRWYX88Vyfvv20eJgPjs4unX31tHd24eHh8fzw8P54fHiILPZ0ljLspxlM2SszAQGfWl27252vCnz5dxa4vvZrcezu3OyIfgJwg1zsg/p+MKsP7Onz3hxbjalcS83J7/66FceLI6cL+zMws8LKSgLFsPsPNSTtxS0xKEQCv7Phoh90G9lju1hkQBSBZnKfT6+BsIcKUkQbRzu6WVmUkSROI2iSfU+0D93B3AX1P1EXiPyUbeI+oYFU0f9ke+nV8gAdrLX0W9v1Z1ZxVT3LAzgZfqafIlfmwHy7jHQlsSnIcCQ8apB2ydMS6391Dj05MfDCMZS9TszGQs1IFZrmQyTgUKUCawLa2aZZSMzy4YZlkNSftsc/tPHv/Hffe0P3sqORX1ObiPluWwcOWsyVX9RrFQVjBf+4lydEAopnSvZkFFx3heuPMvztXMbV65K9+Li3IJLJ170bJ2fF0VeFKVzznkqiZyQkjhXOnWl8+t8vphnlmdKyxnnq/Vnq9x5r0reOy2DL6MPw+DK0nlv5/bW7YPbxwslPTtdffbpy/wid4UnES19kICJaE/QhSGIBM/YYI3iIxcwm7HCHCzZGC1LX27K9Up9CfUSBBdCKVChokLkRVi9AESKYIUW9A4ZdjFfHhx4L6pabOTHf/3Tn/zwp0dHBw8eP/re7/32IZv/6f/3py9eni6PDni5UJthPn/87lubT599+qOfukJJmdlmJpPMiPGlK15e+JnNMuDecv50LasyV3EkTK4k57XIiryU3JfFwb37t9758vLZ82fnz0//7E///L1ff+/3//iP/+rf/M+vXr6gjFXDZqQVdW14/UqroKXRUwsB/xEyRNbM5tny6Nbx3ePbj+7ee/zw3r17x4dHd+/ezebzzPDCGpcXZ8WmEF+IOO82pTs7ff7Rq6cMPrDGss6zzDLPsrmx5hjz7773NY/8eDE7mt065MUSsxll/cvLlB/i+B6OjuzLp0QgWuUbT3h4596JPzdMokqlp5nhKAiFkogAz6zMGmhPqr7qlKTa82uPaB4amjqxpfknNJhpj/2DPTe1QZkDmpJSWErVPyZBN6aNQ+0NhQ80Dk9PedAUjffW2LkkQgOanJuFXLg7nsmVo62KO4L4p4PNCUoUlPhZiSyMEimLBtF/igImiZVjlPIHAwbBtkWZiQ0FYWeOap3C8IZgLTKrJMQwNmMLa0NLF1lrZ9bCsLE85+zd2d1/+Y3/6o/e+NZC2UmZsz+X/MJvPAkYZ/krKJZmcS6bM58LoxT14lXcwtqzfGWJ14U7y/N1WVx4t1F5tl6ti+KAMynFGuOclEXpylK9N0LiggMLbXJXis9UjjMui/WD5fLlyerkIlcnQcpRnFfvSYDALymLjGl5OLtz+4AN1ufFk2cn+SqX3BkPIwQNTo/eQ5lUVChYrotXBTGLj8K5zLBZBsOLw1tQXr86Kc7PSTyRqhej/nBuTjeFKhuEzicDLdlYY0xxsQqOIiFPBUjVkZJbbyQv5os52HjWQ3swt7PNuvjwhx9++INf/O7vfvd/89/803/7P/+7v/rz7xPPyFqCWX/64v7De/e+/Ha5youz1fr0fFNsyBMbY2cLm828aL4uNnmJ2YJDD7yHOAfx5DPWAxVaezrxcnT74M1HX3r+4unzV69+9Gc/PP/627/9x//ox//+P/7iJz+FNRHubwDuUECKFvOx70e0KrQJMWlmzdxmB4s7d28fP7i1vH/r4O7x8fGxzawKlfmmWBefffL0Zyc/2VysLs4vVpuVOOfKUoMZr+HgEc2GeZbZLDMGs/lsfjDLZmZ5sMiW2S178IePvp3z5unmxdFs8Xh27yvzx+AhAUjgFh1+Y/bmSbZ6lp2VZalGN/Cz+SIvfe5l4/xGtHBSlFI4n/vSeUc+lFOaOFOUCBzc3ry6gR2p6aRDZ6VH5AAcxe+H+r+kFfdykgRo03vbqwdUekSdkgwT+ag40tn+E6JNnzxqX0vMunPjTCD74QIIxhIK/QJE5TfyY3hLObqTjmh8+FV/Jhq0ihlg1mDSayEKZqhRGOJgsWqggfRpaJnNnShnJmD9xpK1PMustcbMsrmY37rz7v/5W//w1w8eG/VrKteQtbq1rB104/O8LA/ZgM1Hxasz1oI0zwvx/mg2Z+ZX56eLxfz5anWarzfO5d5tRF5tNmeb9ZLtJi82RbF2cr5e5UXpS6ciUgo5IiXnhEXvzGYgf3p+kTs9PV3fv3N8fnahjsSXKp68V+fUKRjzzB4cHR8sZ+rk1avT1fmFlkCp4hWB6B3Uf0nQtEWFIRRSH6i3ZpZls1mgyWpZuE1+evEMIjYzWQa3dqICUa9yvirtLHMuTmNjLdvMFfnscGmzbH16DkWc4xBmG9RK1Gu+2hwsl8vZ8mC+FMFGVL2Twv3b/8//8oO//MEf/aM//MbXvv4//b//zflZDuj6k+cffPKcofOD+fGd27fu3y7y4vzkfLMqinxdend85/atRw/Onp2s1zkZhTVEzGzgnXg2YCIqz/3aO8mdK/I3Hjwk1Zcnrz754c/Xr17+1n/2vUePH/3Z//LvlBkwpKHBPXQLokb5SUQNMDO8yGa3DhbHh4u7x/ZgYecZgzJlv9q8+PCzD/7mR5vVqlznrghNBkoiBIYJHeoEZmusNWzDJs5QJkuwxBawDAvMjFkeLBcHs2yR3VoezRbzjSuE/EaLDZUFdFY55HFrxxEmesDHv33r6xey+Wtf5N7NORPitZO88OvcrQrnvJTOeyUIQTkAxZrgviGIV/GN8MH+dUFMCqxRqfZvY/50d9XmK7TCpvduM7YD3rmhT0iN1Ph3gh+1gSxuAPegt6Mt3Yhqa9q5/3OcWyztXETq4YwdyFIZubSPF9XU3Zd7hV/uV4ZbmBJ6KFZzkqPxNQ3XoFxXJ2KrV/3pouEvnPi9BMX/IA8/dHc8wnSqVRsHRizY0xnYqMxkjIiQYTWxfqCoGKhMIJmxdQYCiBG2NnBAGbBzqwZqwJmBgTeUzbLMsGVYa6zlzBibGc5wSPZP3vqt/9M3/t4jXkLLQmVN7swXa3UFuVWxycCH2fLMrc/c6ozcyomokJPbs4O8yF+tzo6PDj87f/l8vSlUc1cW3p8X+emm2OTlcmlOLlZF4VertfOqTknIOylL552q98vMPrhz/PLs4snJaVmKd0JeFrPN/Xv3PvngCVTLfEPOZRnfe3QfEF+4fJ0/fXmmRamlk7wgIWY2RM4V3gUsRgnCwkHwESqqRF7A5uDObc7m6pxbbdy6dKUj8QBCkaBYlyyeVGGzQA505cYwwRotPZHmF2sGi/iL5y+Oj5eGxDklJoatgjKjbGbL2WIxY9H1Rk7PTgi4dfeO81J4VfCLF6t//X/7f/z6b33rX/yLP/mz//TX3//+j4kAT+JkfbpZn66MwfxoeXT/3sN375yfnK9Ozs9OT/OiuPXgwbLwr549V+dgmDwJqWWjaw89zsxCveTer4vybFW8/fYbhwfHHz/55OTDk/9w/h+/99u/8vf+yT/803/7b4vNhplUVY0nUWKQMWY2zw7mdp7RMsPMwhiIauEuPnueX6zdpvCbnEohH82F2CAaA1GUmQLAMNFsIhDXvKoqIDDshGjGVCoxwSjUl85x6chbq0xCpS9L0pIUkHO5WMlqaea2RzsBsYic02ZN+d3s6MHy7kbzB9mReJdlMxGd27KgwgmU2HmNKSR5ImEyBPIgRagGCUWzqi4FqtqyohZQt8EqhXOS8L+O0FV1yF+Bq8JoK6uo/QAUA1Gw1l0ZxC2gKtDffbOpRR/wkLqpwrChN27X5YwW6z/eQlLzRleTp1WUCGVg6JZTryrYon8AVG/UUUyJKX5+PbRjsFV6nUi6WICeB8CEA6BSkIhCtU3hpbmXVEYl3l3SY6w1XNY5AMC98gkSemi0XmxceRPaaG0+U9k6AozgA6ggZsuGg1OLNWSYMmuiKYk1zCADy5xZk80za00A9zl40xq2GWcZZxkbC5Nlmc0emYN/+d7f/5fv/Rf3MFd1BbkzyVdS5lpeSLEpiyO7MIZelOfnWp5ruVEv3i+I78+PXm3Oz/PV4cHBx+evXhbrdeku8rwUvy7y0/VmVZQkYojOztabvCwK552Qal64snSlcyr+3tHBwpiPn798cbYqnBfnyHt1sjo7W2SZeF9uzu8/uPeVX3n3y1/90u2j5ZMPn5y8PHe5l02B3GvuIUIiTKTea1mGvtHo467CUGMgXtiwOVgubt/TQtevXuWrtSvK0KBuwIoqItLoEKuq5J3Nstm9W6oqealVMEYiEFXvvLjFzJRlpGgpgzMzPz5c3j4ySuvT89Xpqiy9F6/eXZyfS1FAlbyEHfTTj5//4ucfffs3fu3xWw9PT16uzy+qpnGo03JTXDx/efHshTiXzWezgwMw50VxcOtYxRX5hsSDJEjaGRLKC6vCor70zikJr1abB4/uPXp0f7Mpzk8uPv7o47sP7v/Kt7/5/OXzjV/ZhTWH8+X949nDW9mD4+x4ycxS+OLVKn9+snnyovj01ebpq/zk3F/kWgh5MgqOuAwMgZVMQIpjm3/V1aikVScFCJU7JZMxLtZbQIbVsBpmA5vNMmO//ujLBweHm3IFBjFZMod2MaOsXyJ0oFfu/Bebpy/chSfctov37rzxk9NP1m7tXeGcc4VXL+pEvARaksTOBw22j6SqQsFisw4zKbVvTHUStIvJoD4RUpS/AjuY0DNl7ncm9ZzCMJX3OAa+tPqZlMAw9Oh2svXUCQhAUdGi/k/ioxLQTAxceijF63AfwOgBEPXJUW/EUZ0++enGyIO7P9cnYXWFSGNt09d8iKfCls9HJbGw5QDgOEYR5U0vtxIhjdhi64tM5BXX38jxQ4jj7+Covdy8gNkYo9W/hr8ryFoblNdhAu8OlskaAxOgf1ImMpaMZcPKbGfGWmMNwGwzY204LsCGZjObZWyssTO7NNnXzL3/67f/5E8e/8Yi+JyQf+XW51oWkLUvN6W7NTssSc78uiRaucIRGaElz4+y5WcXJyvvDufLj85OPttcbEQ2eVk4X3pflK503oljVXF6cr4uvJSlV4GoFr70Uh7OZ48OD09PLp68PFkX3otA1LuSfEml07Is1pt3vvr4y99859a9oxdPPv353/7sw59/XG4cPPlNTmUZ2ndVPQu8cxo2VhUVpxBiyrLMzixi7mu08OX5RbnZVEl1lEUR8fHYAIv3HHRdCUTiikI2K3WOKfj6skip6kORQETUMplMiexyPjteGoZfrfOTk+J8JaWGPmgSr+JJPVRUPFfUcpvN843/2x+9rxn/wT/4/Tv37j579tR5hxjFAUzqpdzk+dnKbQo4OVweOFeW5UZdGTkBsY+Vw50wCYLPvRCIN2V57/7dx48eb1b5+dnm+afPDet3fvc35dDQrTkbo4UrXl0UT8/yZ2fFi7PybCNrp0UJp4iwI0MBhLnooQohjv5EGutRlYedkjrvq+YCJWZVCaexEDxI4+RnGEtswMZaYzJrMnN0ePjVu186c2cwTCBRZc5mPDNxJcdN2KnmVBL03Lsn5cm6zN9aPFyX5Q/PP7x763AxM3mel0XhCqdCodKjokSQ2PQrIko+NHkoQh+GJF1Q2gIfQr2ks9uOHgBNOIdRJiea/edKStTahptQB/pVoUPU0Bu3ImhTgZQ1sV8r20G0zh+MEJK0ew7uewAgOQB6r9F2Z9fW2L9puGpfDzcDAW1ftg5E4p2iw5YDoNaZRs8sApWnLnr3FT9NO7F/6u5bSTgkxRwwV31tUemTgyhbpddvmRkZswnwL6uwkoEa1iwTA8wMGTYzYwxMYPgzcWaMZbbGWMxmWWatndkDyr539O6/+o1//r07X7Ekqroh98ydnqNwJKV4FbmdHa2lWPtcoCtfKEBeju3CGPvB2YucpICc5Ovn+UUu6r0WXgvnnPdedZ1vNkXBxqw3m/OL3JVeRL1479yM6fHdu0vgg0+enazWwamVVbV0Kl7Kghm3bh8c3Vkay08/fPLTP//h2au1y4Wcaim0cXAusunClh96gCX0zjibmVt3b2WzzDnxIqQqXtQJudAm0STVIBLvYoOPkopQNBuP4t4ASFWdk6Ik59nALGc2M+IdqSdAYXk+55lhEnexcutcipLjlWiQBQUkNhUHychokRSAeBDj5OXJz3/x4eP3vvKVb7+3ztcXZ6fkyhiT1n4+or7064t1sdnAUDa3mTXR0N4L1IQJ6H1pSS2rd957L8rnF+XB4eFbb71R5u78fHXy4tVqtfnOr39n/fT5J9//SXm6lk0ZMZJYnpQgER82v6gCEXZDEVSBlUZUWCOxVsMdqhJziOGrSFMBBTkiZFmQOEdgzoZZHKrDFiT6229982Rz7oLLorFeycMH2fWC/IbkVNcv/NlHxWefbV4tswWMFpv8neM3P+WT1ZF+dPZyXZbHs1mxycUJlLyTIPvMIiSOvKh4qJCohoKQD2UhHj4ARmFtJDxFbW8I1YBtOQD6UFLylw5g0exp6NUGBzGpZm8kQ49uJwJwFfUUtfG9Nl2ASqQKtgmMJXXdGbVuTWSmYuhA4monl1RAAtUmCAJggMBF04F4ufm/iOewIvhCBFm2KHFAAXvUqsGFgxt7c8iFl4WCezwAkuvhJL/h6kAO5GZU45NATCBT3YIgofJoGtenjzZG+hrRxfC5UNIo4la3LpPhyiIcxCbkGlqxMtiEkWYN1H5SYwyDgjC/GITYH8aa2cwZkDVkSS2TZTUMy9nMGAO2lq0xmcmsybIsy7LD2fyIFv/o/rf/1Xf+5BvL+6RCMKeyfuJO1uyCmkKmOMhm58XaackGa3UC9l5uZQdK+GD1ojBUeLfg7Nl6tRZXeMmL3Dlfel+SXOTri7IoSnc0nz8/PSsK50UAsJT3D+dv3rn99MWrnz/5LC88FOI8QdV7XxSW8ejRgzv3jlTc6bOT57/4JMsW5emaiOBUS2FXSbioJyESJee03JAvOTMHtw4P799hovxstTk5k9xrUUhZkoBEuaK2BfvmKgYkEoWA2YgSNzzwUBxCaHJlQLxo4fw6J698uFw8up/duk3GyCb3+UY2BTxEogNbCH6rIh6F0nS0hAAFICWosIUdoyz8hz/7+dOnL249unv3zYdlvinPzsgTkZL3les4rDUq4jcbVxTWmuxoWeY5EVSceGeYDEO8h7jjObwr80J8QflGDw8Ovvr2m6R0frY+e7X69LMXX/36Nx/df/Dkw48CkSWaWcRNEM3/Jc6PQSRfASEINBiraBPhVIU1Duk6YjIbTOiMlSYkYiFhwwxjjTGGeWY9yePjh1+69egkP/HGOyZhysmvpHghq2d6/sSffly8+GTz6QerZx+cf/rJ+und+a33Dt5SIx/gOR/Nb9+/d7K++PjjT1kBkdKV6h2JqIsiqUGfm0PRnsIDSnATVYSYQlv1YkqrBI1rWNNCkcDsaFN3OGZyWrM36s1c0H59ZR2hDeQTP7LZD0PzZy0VmWyhYQ8JE9xEq0tI5wAY57XWMW6raNyShVDslH9oounWAZBWFNCoDAIYaTVok4JY4i7ZaljjXuSuCVTY7rJAuxg7RS8oPQDQq2EgGQ0Mo/ztr0ZcJhWk03CB0CaJhloyM8UIioRZozGvzm1mrSEDNRAmIKj6cGHIR3sNA8NmZsjAZMZmbIzJ5pnNTDazs5mZz2fzWXbbz/+bx7/zf/m1f/zYHpCIMr2U1RN3JkZFvFU6zBZEeuGLgpSt2YjLIXnpD7Jlrv5JfuKYRYWVvOrz1cVGyo13uSvz0nnSwpVBw02JZpl9cX7uhaB0yPjGw3vHdva3Hz759NV5qcSiUHjvfJFnlt94496X3niQX6yffPDJxcszBvt1btnM5rY4W5EXKl00PAnRqIp4RyS37x4+eHzfzDN1ev7sVX628oXXWMIjApuZrUJVrYI2hVBUgwm9YWCoB1EgEsUQjkO2rGBWERjOFgc4WErp9SInT2DSoqj8xBVJYBh0x6IZC6VbJFREa8+RAEF4z4TifH3yydPiYn378YPjN+4V65XP82o/Qui9UhVSQKks8mK1AXFY9Jk1znuKMK0672bGkhcptCi0KMUY8+aX3jAme3lysrpYPXv2/I233/7ae1/56Gc/Fe9BPLUlJu6ZXemCKlhUg7hpBeimDqwlohEE5tClmFmTZZxlJssMz83pxcv/P3X/9TRJlt0Hgkfc6x7ik6kzqypLV1d1V6E1utEE0A00FCGaIMAhKAZDgtjFLNeWu2u2j2v7b8zT2jxwbY0Ps+QQZuRwiAGh0VpWV3WXrqzUmZ8O5e733nPOPlz3iPhUVlZDcDctOzsr88uI+CLc7znnd37io1eeJ8RRqCpLYtZImkKzn6bbzWirObhf7e3Mdneq0X6YTZpqHVceW78IrEow1WBsV86fJ9975+atNilIlQ3ILIaoamBtH0BtPcNDCI8tDGhwGV+w4y6by4Gy8zMHj0E0BidvAxaWQO//nh86D20O9ZyAwCyEY+159YELQCtymHvO4GFn0OVy/8ACMLfXmdfK+SCwUP8eWu+fXACI8mXFR7gAH6AAUNdiH1m/5O8O4SELQPdm4KL3P2Wxc1IBAEBD5nlab7vPOPRKOuPodiIBQ8sQvxEx5u4fKOu7CImZySljcqgOkYkKB4zkmJmQM8+H2ZMrXFEUheOyLEvnzlr/Hz72E//s2Z/aRGegQraTJnfigZISmDNbdX0RmaZgCAxkhAdS1yFs+OFU416cKZGYVaFZ7w9vjnenkuoUqxBiiqAWU0qSzKyJyRDIdDqeDtCvMjxzfsNEv/fujb0qiCYzRVWR2Cv58sXNc2fXpqPJnRt393cOLAkCOkdS1alpVs+sN5PKkmDK17+ZCWgi0JW1wfknLmyeXT24u71/b7+Z1aZZD8F5NUOFz4Zf5BnMTAS1wyZU2gYcwUzNxLoDO3vadOaR2Y0JuV+SdxDVqqBRLEmazkyEyx4hAyJmZzFQ0zyjtLBPXh0Rs7XrR80kjXytGAK2DbiiAYqGaT3Z2Texs89dLdcH1f4IkkKX0NLdlkqZvG+WKedlr+e9lyRZN64GKUWHSAApakoQgyRLm2c2i6I3HU+aqrl98/7g7JmPvfjirXffSSEsQ6CnnEVLGztcbhCNOmYzoctG1JhxKzBFMiTNPhzIjMREninTkTPcxJ6RsLGwO9n/1CMvmeBeNZ5piBqjpVGq9+N0txrt1tNRM6ubyEKPr11ZLzf+89tf6a/2rvQueuRGY8R06cw5cviDt95KTUpJTQwFesiAkJIgmDNAFbKWLgw29+vtlqIdzjDvx5eYIDgH+C2zmOcdeRfDibi0BO52h4h4mNujR3jueOx9PnRGLauRj6c6IywhM+0ZjggftAC0Jkcn7QCW1wQPUQDmgYg4n09y5zsvqfhQEwDNVwSHx6VTCwAcLQDH2E2wjNc/dAFoWxnEo+/n+xeA9sUgZbYcnsAIWpKS5XuoRRK7emBMSOCIkUnzZIkITMIQGNh79g4csmdfOHbkPXl23rmicK5g73hQFmXhz0Dvd57+mX/4+KcHYAqaUO7G/S0dk2dCILUV1xdNVWqMCERLKrbiZKZx4HqNyUgaQxTQumnKohiHereaVjGEGFGNAVEAEUW1CVFVCQDNOEGP7fL6cHdSffv6zYmoqGkKYGG133viyvnN4WB3b3Trxp3paKZRTRKagJgrnVYNGEiI5aAM4ylAjr0N5Gzz7Pr6hbPseP/2/Xvv3q5nMXuctoyy+cpKgAAtBkuJHflBqTG2t60uc7wM0NARYsYntO3fmZ33Oa7HQpSq0ZTytqF1OUkqIVlIjNhfGZJJSqET5sz9bREBIAngEgiZ8xrzKtWWeiRANDSFWDXTnd3VM5ubV6+Eapaqej73GxnmvBdCarkGGJrGkhRlUXgvImoJAFUFUIkphhTFgqqIbWycKYpyPB5Dwntbe8Xmxqc+9clb774TmxrapLmHEUYuFYCWuI5mJiaWXyEhIRqgmOUplgE8cg7KIUQz1czUV9W8HEGdpGpvNv3w5WfODTcns2pWz4KkaDqpm2lV1XWNwS70Nj9++UMD7v/bV//0e/ffunGwdWZt89H+hZJcg6mGePnc5Zt7927fuSu1NnVV100QZXQmhgoeANXQFLET89qR9LR5s2onTwC2RD8xWpoADhXFObOxPS/s+A731AJwCmKhLSB1xCMBl+eS5Qng/CbynAL0gOUqtkj68ac/vN02zF43dvwxW3uCvOLvWgVcltEaZMi8RbXyBNzSoeYH6+GBJ38lHhcE5qwT7Kx6sA3jbfGW+cmbd6xIyxzbQ+Nqu2uYEznbp8PlOJeld+lQ738o8gXn+wDrfPwzZIQLatUSVdR177lR929z/zE/95GYyOWZwCG47HSf/SopJ3kheEZHXHhzhB6dyyAQOCbvXK9wPe+H3pXeD31xDge/++zP//KlH3MqQFhDvFXvT6z2ntkI1FZ931RriQlMUvLe71o9Sc2A+gl1J0wEJFqaSZg1zbDovbV7bxwDRvGIEmNdVyFK1YQY09rKqsQ47JWzuioQ1ob969u7b27tzRRSDKZpte8fv3T+3Nr63fvb7167NZs2JgopmQiqgJGFxOSYKNUx1WFtY01ikBBcyYONwer6QKLs3dmebB+kBgm8IePSEgYktUtU05ZTC6BRGLG3NgAQjZGQ2pgpEGRAUjQziaACYuy9Hw64HEBCqWoNwdQADclljyYGQiWVtrHRFFJoXOHZUSafIwBp624OqoDW5jMYgFoLOxm2iLBh1iS1M2Zm/kYd39vVmC6/8PRg2JsejC07wil3PSp0CicjRDJIMYAKkgGSiokKoDmzgl2I0kQL6iuzjbMbhNZMKwC+vz2CQf+nfvqnb157u6lnwL5ljCHmW2dxZxxehLZ9iiEiWS5JiEyZxMYm4MhluMoRFkRkwNkurrv7rbv3sYUwXb/w/bXyh3ffCTE9e+6xK8NzRVGu+H4fivVy5dGV88+vXT0zWPv2zdf/w6t/dmu6E1R3x6Pr23cunNm41D+jYPsyVYRz5zdfef11nmlpxIBRrYqBBUHVRAw0O6egGiKgMQBBxs9MFi2xGi6LAqA1EMQly7Bu75vNw1uMvuvgcF4X7XB1yWui5YkKl3p/s+6sX97BzA8de5CZRDceGBgyXNjozi97wGB3tO8+qQAcLQUn9czL3PnjFhGdjuwQpxXnHXp3OB4/rE+dNnB+VeKhb/AYyr/w0jhcAJb/hJbf5BNmBTx5Z3DC19iiYMwHl7wXwXm55bn+YPFvO05RZxWHHXxljEiIRgQOkTLiz+CIHLrCZYYPOWqD9rxzzvW8KwvX81w67hfFJVr93ed+/ufOvVCAAcLUwu16v8bgncveMKvcU5UQQzIVU8durGE3TktXeufv1weCJqYhxZDiiu/vV9NxaFDBUooxVKGZhRgE65jEYH82bSQWnpNBr9e/dn/75sGkDgZJ1leHTz1yfrXfu7+1d/321mg0g2hggiKYPcUELCaIgopFrxdnDSRJ9eziU48U/YI9h8lssrNfj6cgLXnWOio6IKAYqGRhTGumR63JO5hJaCSG4eYaOWqmU0REAnQMGi0bgqL5oijWVrgspElp2khOmc3dBhrmuHfT9iZDM1EEzZqgVNUgWqyt+/5AQoJW79fNkAtjwVyc8qmZqTSQl70IBqqIiDnJSy3MqoN7W5sXL1x65vF6MmmqGphbglBWO2QwOz9a9uM0VdHceImaaiLIdVqbECPgTOzSpYsF2mwyBeSt/RGtrvzdn/vC9Wtvz2azbhd4lBDzAGhoqdPLqjuDHKmD6BA9sYd2N2losc2cz4GwQgQuU4IQB8NhI/H+ZO+d7Rs/uPf23el24XiDVnykVMeD2fg711/7z6997dW77000NnVITdSko9n07sH21UceG7hiZFVlYX2wNo7V7Xdu98yBmhgk0yBKBqZiOSRH25NZW1xRoUuAOFIAjgi0cE54OSzlNMP3N0mw9ztjD0PZ+AH9lJe//uEKANKRc/Z9CsDD0EB10d0f8rg4nAl8aIuNpx7WrWn7oWfM7yJ3k/6JBWAxLuU75dQCAO2YZsslYaE5OG3ZexiPm9uzzYfiViCQKRGd+IvYME8qhpTTM9A6WAmZiLjtDICAgBgLZk/MzMBEjETOmNE5ZDKH4Mh7R0TE4B2V3hWevede4UvvCuf6Zf8Srf7Os1/8mbPPezAAnVi4UW9HNo8MYh7c0BWmGjR1xxwmhPvVCB0Xzm0300iqYNndDA2Gvn9t566YQtQqhiqlWUpJtAoiBkFEkWqJg8JNm7g7nd05GEuys8PhC088ttJzN27euX7jXjULg/4wzWqLAmaOGBEhCIhAUhCzGASN0M5cOLN2Yb2/Mti7tTO+vydVzGZ37fQGxkZGaG3kYeZWWttetSxJwDwKeAaiWDe99RUuXQoNgJkkECXmcm3gVleIXJxUcVzlM5QAM3Ewf8SYTYSsNYY7hKQicuFVRKqG2PU21xTMUspS0mWadYaA2nipDOYs0AZDQzFBS6b5ORCS7N/bDU147Mc+zD0/2duHDuWaG052Q7OCqaEx5owXZOeAGMRIkyMxTalujPxM7dLFSx7jbDxFLu7tHbj19V/7hV9494c/nFUV4nzdYEe61NMOHSQyRNOUqU7ZToeRmFBUM+VJwYwQmBHUIRFA4ZiZSNUxcVlGs4PZLLsF1iHe39+9tb91r9n/xrVXvn3jBz+4/c710c4oNlFSbIIEsSigoEnu7WxHZ49feSRhmlkjCBsbGz949Q2oAiiEJFE1iokpIlnS+byl0pbP7IKUia8IbaTzCQWg3WPqMiF07tQFxwwVFtz/DuE48Uw/bQew7DN6TD5lJ2i2DnErH7IAnF5DTpoAtOth8Uh3YIcwwZMeZ07MP8wUWi4Ah9ymEZeL5mFu7LybtlMKwJJN2/sUgE6tACdMHoe7+1MKwNHCgAt/Z+yy5VvFQHZfoRZBRlvWBxDznCSac1YLZsc53NHQoRKCQ2Ewj+YQPYGn3GJ5R4VzZeEK7wvvysL1Cz8oy4s4/N8/+wtfOPu8B1WAsdU36p0IyRF6QKe46voIFiVmHC4lAaa79UjQBkV5UFcJwNBUNEiKKa76/o3J7ijWiBRFRlVTxdCklMQaMMn3kyVEYOe29g+m1WxzuPKhK5dWyuKdGzffvXazqgIa56YZompMDGAqFqIlwWQmCUzK1f6jTz+2emFTQty7eW/r7RuArDF1jRa192Lu4zKcjoaMnWa+Ff4QISJyr0dFgYQakobUjCfFar+3MWhGY0QshwM/XLGY4v4kTivLrBiFrLZtn0J1juuCAbW7TkOHXDj2HqBd8JqIhCZOJq5wRb9vZhoiZO/uRXOg3d1koDp3e+qkAi0CMAc1Canen+zcuXfu0YurZzame/uWpN1MZUAlW1prS+FHUCICJFVgZgRQVQJxkFA1hBCMZ2JPPvGYQxmPJmru9v5BubH+qz/zs2/+4NXJdNzdI/qwE0CeafCYaZqZEWg74CIiGuWXbMwEoA5xUJTqMCJUIVVNMFGNClFTEPLeCLYP9qvQNCnN8lkuZsliE6SOoW5CjEnS9t7O1auPrg5XZtBE0JXe8OatO/u3tkAtikZJKpbUckRTjKJqJqaiLSdXNW8m2s8xu+O1B3rnEN3KaY8rAt5nQfoA7v8p7+0J0QTHTlR78HzAcHn9/Zldhzj7y/Vksdywjr/VghnQnXF4RAfQXoqnqnmXOa2HErhssdw4tHG2E6VnOZ2zm67hQQWg1bLQEQ3w4fj4jo/xgQpAO/HyXCe80B8bGS5NLfnX7OI5D4akueqDAAnZIzFg9nggJCBmZmbH2IY+KpNTh5FZCrYC0WNZMDKSZ++cd1wWXOTfeNcry2FRXuH133vmF3/q7LNsZggTrW82+0rASF7BAZfswSCZEBIjiak52I7TcazXeoNJaCIkBUuqyWIAncbo0b99sBUIa4nTppmFGA0aCdMUBSxKUtP1fnl2Y3VW1c7zU5cfLZDfvnbzrRt3ZnVCJRQiIFCQKiCBNgGiQAqQxKJaDN7T2SsXzlw8NxtP7t+4Nd7ak2SQ1LEjTxpbC3o0QDVUafc2qAjS+v6LAhghcdmDsiRylpJWlYaApmgGpnEyJqaVK+cVQesUR7NUR9N5h45guYQYKmWAhbDV2WbMHYmgcGBmIapIa/po7bKXzKQOoLL5xKMrF84047ElBaR2PTCnA7UWze0knoVL3ZWdV7I5MoKRyKLu37nLpT/zyMXYzGJdWdurGpgScEceIAATM2ByzmVWVRahgClb8imZBHH9cYDnP/xcNZtMp5UA3Rzv98+f/7XPf/4H3/vOtJoaUbfrzSl0i42nHbcqaEF9avU5Bq1+xTMAILmsttGMuAA4RDDNsvRo1phFAY0CoppURVOMmoS9E5Hx/jjWITapnsYkqmLNLKQ6NHWIMYGYJguTMBgOn7j6WA1xBgnQJuPR9Tfeo2QxpJDZaWKkgGaW1ERN1PIv0EmGrRW7ZbN1bL/jlqnVYRv5nJybAMwPDloyp5kfZXqCRc2xncpikZwj3OZkk25JOYcRl3YJeHIlwVY+lr2A3rck0SkVBk8sWwsukOFJZhb2cGreUwMQDheAB/BhWzedQ3PA8QJwSJd7/FiHI+rfD1wA6IT5SedCMKS5hxDSsh54ifuf9dhMmS9oBIRYOMecSZjZZMYcM7JLnpJ36IkYCt86OTvnC+dKz977XuEL7/qF7/XKi27tnz3zs1848yybAtpEmtv1npIpGAMOuRhwkTvbvG4WswA6hbhTT9b6wzqFSgVATYAQA9lePVt1g9vTvb3UNCk1EqvQVKGZxqZSqU2jxH7Z2xz0VEKfi09cfTpEffXd6+/cujNpRJFQjZKBKIhaFEtCZlY1FgKIgsRB3z/69KNnLp6b7k/uvntzuntAzlkyQARRjalcGaSQwBQ033ALXr+1+gBDBFd67pXEzpJoXWmMkOamjwqgVLjB2U0qfKpCubbS7I0tClCO+8oc9wzNK2YsmFohVEsKZQIkVNMQc5HI7h2u8JpfBkLWKEoM1fZeURYbV6+kuklRoG2IF/y2FvNtD0aFxe6PWq0p5ZbBct9U7U+a2ez8E4+gg2Y6AwIiQuJFuikiIRmQqlkOv2r9GLRwhUckS6UmU4jQ36/k8Scfm4wPQggienc6vnT1kS988lPf+cbXYop42PzcTjamOd3xBo3yJpkpv00KJqbM4NEcoSE2oDHLLZJmMyjIR3NSVUXvJcbReCQhpiaGKtRVE2OIdZOaqCkHu5umZEFA5MMvPq8OZhLMTGN6/eU319DVdV2JaMp50eqBLInKHNlbEnl1B32r1+4ur46Dr4BHl8CwIMsvsRNhLhs6FX053VaNDiuS6dBC8cE7hqXT79QCcAhIsmPLzIcsAPABCsBhxP9YATg0MeDC+Wf552ELhkUBmEvzsvp37olBy/8W/3oKwPIMQQv+/qFmKJtlZYSM5i4mQHO/FGyJTUSU1wKYpabtYwIT+3z6E2WCEhGR4+i48QjekcuAT3Ymdo7Zey4855LQK4uiLM/zyj964id/4eyHM2W00XSj3u4XBYCpSd8VA/ZJxBH3XOGQEXEmoTG9M91b7fURsUpBEVXFsVOz7XosBmd6a3dn+5WmJsU6xVkMQWUqqdakBmu9vgMUlLppVocrr167/uVXfjANAuA1KkZBEZKkTdAYTRLESCoQxVIo++XVJ69cvnrxYGv/9tu3pgdTEAPDotfXKmZtp6WUQmTOEbRo2flTO8kVAZfe9T0WDhC0CTKrLSVEI0JQMUnA5vq+WOlT4dKsqXfHcVyhwdqls81karHVc9H8XLaFmC/HqBChSbanjvmIAGIgIgMUsJSyvLxdP0DOFtZq/6AeTX2/r4odVgKAAExZe9CSxQm75s46FWjHSLc5HG+okJpmuj+6+PgjgzPr4909VETtwJr85YamhsTWPqV4z4jWNKlX9kvHDgxiIqJaXZ102C/GB3sgGprw7s7W1aef+MxHXvzuN76hsGQA/DBRhYd3ddTe+OaZc+ynWg6sQyIMKgKWzKwd5lrUDlRBcgqzond1XdfjmTRJg6aQUoyOGA1i00gSFZGUTAUFNMVnX3h2sDIIGoMJCPzg26+9dOkRU7u3v09K+dB3CASY6pANlNqA6JwJlvXKc432nMyTFQOL+Wd+7ushI4hFAYCTC8DyPsBOQPbxUG+99DhHqPCAJ+M/D1kATuG8n1YA4IQCgHgC+/60AvDgPznl9ZyuXFgqALDMBXrAfPXXMgGc8udHFz4tvJOtI9rHo05ElqlOiIA5871j/iAAsSd0xMSU95rETIzoSB0nT+IJHbLDwqFnYsfeO2Jyjr2jXsG9shgO+hs8+AePfe6XLr7UA1CwYOn6bAu8AYKA9divYmGqBdHAlZ4IACqNU0tbYZpTWqsUEBDUCucqSdvNNEp6bPXi9cn2VjOZhtCY1CKVxGkTgqT14WC9HEgM5zfX9+vqndv3vC+29vanTRBTSRGaSAksJQgRzSwJJEFRTcH1izMXz166cn60u33j7ZujvakKtDuSnLaZFERUU347Ny+dT02UEOdsYFd66vewcGAiTbQkGpPNSTUApok8lBtDv9pD1TSp06SSKKCI6NJsBiqbj16q9ieWlNqwXIUcIJlJloxEaKaQhGCJ5JwLgyqKtY4KhADg2HXOQq1TuMQUqoacH5zbVAkiSlmEzEyZJJ2/kAiZkR06R+zaBs06bY1l3UBmHNjB1t6ZS+fWr1zY394xOeS1lRXCeaQgMzBJEj1zUfbqEIyLsuh5RhdqQKgV0JHFGKoZpdTEdFdmH/3Exx7bOPPKy99trQk7lvtRuvYpBcAAnPfEqKoGmkwWwk6HKcc3ELUaAUVIaiKoRnnlLgAqZoDeVbO6nsykjhKSJA0hkgGqNSGKiImpZpUxxtRcfvyRS5cuBQ21Jg/8/a9/f4P8wWy6O5o4cCkmNAARie3oMPcBXdb9dlVv2ZNBlxyL8QRXtvnaA2FxLj14AjCA99kI2OGS8zDK4QcWgLbEKOZuZu6XedI2OfdC+SNvScGQdQBIS/5Cc0yfW9UbndD7zyUx+bnypbBULZctgBbPjsBzmflRa6SMq2SODc3nJgKg9tUeem1z384FdGOHMfqFYRAeH2NbIVv7GJnojNmrHC2b4CICExBSFva0soGOhthqGiB7fLbvNnOOpSNmJDRAJiSXA35VyRwzO04OkmPxTpyRQy7YO/KOnXfsHTMXnn3het71C+r3y3Xs/8qlT/+9Rz4+BDKwaOF2vZe8eKakSgSr5J1CD4s+9zyxgk0tHEi9L3VMcbXsT0OFAAMuDG2nHlcak0oPy8b0rYPtSlIyqCVNqpqBzq6vrA17k/HkTG/4yJkzr929/fb9nSC2OVydjKumCiaK0SyppQQiKGIikBKk4B0OV/sbF89Uo4O7792ajivIzkvzkUhEm4CMaoqOET0ASBPYc6oaJOJ+SYMBKUjdaBMtpuyfg5ijSAXYitVy/Ynz/fMb2oRq+yBNahBA4KWbHNIsSJTVC2eaydRsblvQnrlE1N9Yi1VtUVEXdinkGQFMu8AeR0BoKWFKJrFt7b3LjCHODsohpqpyvdL7njQhjzWmZtmHCMAEMcvQREGVmPLxiASE1LpJqc4vxL2tnZX1lfOPXx7t7qIAgSEx5tdvlmOBrPUnQlAbFnhuWIQYpkrA5arDIgUCi2K91TP1aKp1xGS1x/t9/OxnPyuT6a1336DSY+sz47oBBxFP2ghYRwbJHmN5OjNDcpaX9jkjIHtLQ04ScNnIjwBZ1SGaCANRPgOcq8dTqyIkjUlDMknKah6trpMkZEFLqpYXJ7B5/syHnnlWUWsLbPDqd165c3trbzSNSSQICLKqU7OUVCQnBUH+piwXa22JG3jUAhoX3j7L5g9HTCLa8f6EdKdj+YyHLUMPmbDNhwxsIQU76kU5F6iSzSUFi30kEiCdXAC6yfaQogzxgTKxpRCUU6sZzrVqp3b67VG6UNIuF4DDR/wc2TkSQrBk+YALt+flYmsnpcjh0nigrTEJHol4pPYKOGoRgd3rPqTjRQKbZ0EtF5JlyRh2Ul5c6vQ7rVL7EQIiU1YAUOa1MykCOpcQI6I6NofiEByyz5gPeeecZ3bkPDrvCu963pc9v8K9z5998Z88/rk19AaQwG7XW4lS4XwSBaAVKnvgPHLJBSFoBv3TbGZxHOpLvdVZUyNAwW6m8f50JKSOXZ3CWn/lu9s39iRWKc3qmQFe3Tz71Nnzk3p2+979p85fbix94623t6sYkSzGzZWV/cmkqgMKUEJLChk5iQFiU5Zu49zGcGOjmdUH93ZSEzUKMhFnGZdatv0BREI36AEBiFkjKCIp+UHp+iU7pzFJXUsdOltHgJb9CK6ktUsba09cKNd7YWc8ur4d9ioU7AJMjAgX3lSIaVZBsrVL5+vReHFtEqJz3vlmNLWYWtETmC8LMDU1UwFEKgpgsuz1bwsCQpbGIjug+arWQFKqGyTqbWyImkaBLo0LFQjI0CCb1ktmK2r+WzAFIlf4bAlEeScpNtre94W/9OSVg4N9CclUaaE9VQNFYmxjclBFC5VHzwwBoGqUiQaMGio0bRSGa5vN+IDVxHi6XoyHxZd+5uf2bl+/c+cmcpHddMDm6oaFBPjQ4N3e43OQIFO7af4OdCIwIwAHJqYKCGpsxgCgmpfF2bMvIaRZBUlTpv8oqKJKcgAeyVJ+l9RMWA0MVjbXPvaRDxukyqKpfedr39vfGcUoJpqioAKbObMkQTPFK0/j2nlMLcv91Y5Zi9lJnP2T+vKHcgNddsBsF1lHaZl4stXQSc4LR7+G4cLaqYAMzbEcfhCX6KELANBy7D1+sAKw2JoeiZynBU2zo74ufc/H1gN4+sJ5yY4a2uYlh5QtfcYLlirPmQ8wbwXb6QeRHBB1LIGO2LPkHprTegGRgBFygBehI5hvjFuzREZEIjZsOULI1IqKGcGxOlLH6Bw4BJdD9pwr2DMXnp13vuCiKIqyLJwbFH61HHxq/el//vTPnqMSwSLI/Xq/wVQWPmOaa37QB89AnhwRSrZaTLMadCphzfWTpKjiyAXUe9U4mQ56PTETg/upeXPvftTEoE+cObc56O2N9966d/fW1tYT56/MRL7x9tsTZQVHBhbCsN/bG41SnSAmCEljghRAdTjsnb9yYbgynE2q/Xv7oUogykUBqugJU5KqwaRESM6ho2y9JHUCUUTiwlFZcs+T983OgcaU/XPaiDQTIOOBO/PExbPPXNEYD67fH9/YCXsVGCM5cA6dy17GRgRAqK1Sn5BS1YBZsTII1YzZsfeAYDFJlSDqkqTbVFRFyPGFZ55o6tpS0hQBFEzba1hba83cghNSno3RwBDRQFKUJvRXVgwg59i0PajhnIm+YJVYm7RiKVmIYJAZK+1kajjd3lWNlz78ZDWdpTpAtzbOeHK2mWWibMVsIhbT1Y2VgmBcJSCPACnWJWpiKvuDVAdU0p6v1/sr/f5v/+TPvvLyKzvjUV5stP42hzzgbEnfkM1t2ZZ1ka3fcOuN6hxja9uL2LGy2pElc3vVTC2aGWESCXVIUTJtxxRQjUQdWgEwq2sxU1DKNsdo5erqZz/5CUKrQSZV/fU//2Z9UKuSSev95xEcWIjSbdwBLecPIHYaprmVQ0fqUVj4RTxUAaC5pvcI+n9kGlgUTpvbBR73XDrJkWnh+XOaMLibAI6f77REY0V6v5UOHsOkTge02gngAxUAOCbyai1TcZFEdmjzvuRKjYcdN5d+HmE3HZ4AEJfiLY/4BXXia1zKKcM5H6v1qFt8YLbYEhIAAs+NoNtzpn2QRaZ8OwF02mDqDOYAMteO2yIChOrAHKEncESevXc5zbEsXOEdMnnvvOdBvxyWxUeGj/3u0z//mFsBsATpfr1TQV14L5IAaJ0HQ3Bk2VYaBaWxtJdmWViloqtcjMMMmQRsL1aCVvrCEG6Nd3v9wddvXatNLq6uX1lZ356Mr2/fnzXNtK42hmv9cvCta9cmYGKoSTQEEOkVbrS1b3W0urEY0WRzfXjl8vler9jb3tu9vxeqkHnVXf6Z6bRCwKLf47I0M0iqMTv4s++V6D0igKjWTawq1yuliSbSLuhAwFlvY2X96sXemVWZ1dtv3Zrc3NHaoLVOzWoQQvItYUMBgVBlufeITUOeNy5fqKczqYOGBJIl/tSamXeNAntHhbcYm8nMJB09DTqsGInbWcE0f9TthScGKYbpxHkPnjWlueYfs3OcpA50zQeGtukCAAqaQ587zBoZYTae1dP60Y88mVJoqjpjNV17ZaDGlBsQYwJUnFZN3xcrRX+aEjunqiCKaA0y+VJjAiLeLKnAq2fO/fzHP/uXX/9yHZq2BsDcj2AJMs9QK7Um53b0/FqCctHAcoJB5mQCZ4P+lhaFChABBA2IkmqIsTX2zwIJMVIzkzVfppiqlHPGclYZDs+f+clPf4bIDqy5v3vwjT/9ZpolMDA1EwHVApDNQhJtldhZOKGIANqyy7rlztLHeSj4Bd+3AODDbM2XSCv4gHN1TgA9fqLOZ6wTJwC8sLmwZV3aLKO5bvo4tEo2XObe2JI4a258Ssf8r7OTvi4FMOJyitaynmDOBVr8Dw8FABxd5NLRwtDJ42iR6rFsDPcAgZvNaZf5kV331Id3D2TA3cfRlo2cUMdtLkFbDNrlnrXxjdkSyubCrpwV0D7qkvdn7vTnABExAaMxACMwADEwAiMwOU/mAZjAMTh0novCe0+Fc86xL5zz3nvXK9ywLIa9/mXe+J2nfu6FwXk0E4SdeDCx2cD3RAUMBlQO2RtormQJtNE40mYrTBu0KqQzfjgLtZoi2ihVB1JXKnuhur2/U5aDu7PRKIYnL1yZNfV7O/f36zqozkIAo0ubF77y1ptj0KigCTQEiwFNCNzs3i4EcWRnz65dvHTOMd2/v72ztZ+StpIRJGI0TZZC4diVJTJLSClEjQmIfVG6QR89g4qMJ9rUlhttETTtbazE2QzMuO/XHzu78cQl53l2b298c6venVhSJJ9n3HbHDoCqJgkVh5sXGEmqGrJlJRAVhSs9FU5UV3p9UGhmNSAjOMuWa4gASkzoHBKaqIYQJlNQRcdLi0REYFBtyXyd0TuAtbl1iEDcni9mKSb2nr3X0IAKLJoVarvR1qJgOYeE89KBnCNiU0FEJI7jerJ/8PRLLyDoeG+ExK2JTbbl67q3bE9v5Pcr9aBnB2VjEM1SjI5dABQuvGeJgYdluT4UjS9dffzq2Utf+c43DYmIEQm77EME63IGCcDmyX1tdqYtRuiuNSbTzEwly4HfSRgRzQg4YwhJLXU0lyZFiWaQoR/zimwmZirWQ1wfDsdVBaqMjEjRYPPKuZ/5zGcVZRdmb11/79W/eJmTqQiIkCIq9BhNJMbU8n2te3Ftm08ZDTbEjtlJgIxAbQQyINCS0ZtxF/JHyweZnjIvHOUCtRsFPNV7tRMiZAflhTZ4CSo/5Cqae0lTMGC8sLEYNJaOSJzrVB/ExrHD/jYnJRYvjmw7NU/41JzhU6Rz+KB0sO4RaOkRHq4AHHk0otMIuC1iiUvof8fZN1xkCCMcy/Y64iBkBHTMJXRZDdAhRe1MkIsR53xHJCZgAOcwO7458p4Kn1e/rtcvS+9K74b9YmUwOGODf/r45z+7+SSaKcJemu7LdKXXSyKk1CM/4AK6WIqoUmuaWtiL1YGEBNYHXxCN40zQGotbYXoQqmls9pvGCB7ZOP/eaJd9cWfn/sFsGkGaGKcxzEJ94dz5t+7d3W6aKGLJQAxSAomoiqIY0yNXH7306IVQN/fu7uztjsQM0Zsq5e2kGGgq+6Uf9gih2R+nWWMGhOT7PdcrETBNG60qbaKlCDKn4oGGGa343urwzKOXNp64ZFWz9/atya1tmQVQRqRWeTHnz2ArUMyNhCYZbJ5LkgCM+z0e9Fyv1CakurEmTHZ2z168xIVvxlPg9kMnRvSMiNo0lsVoIohEvGQAYPlzZaQuAWxJEwva3UoqpjoXEmmK7Ih9oSFBNrQQOeRUetS4tuv+TQmJCmc5jAtRmrR/f+uJDz1Njsd7e9i+OIbO6pgRS18EoUYoIVfRkih7jwgiElPqFQ4NiJkkhaS0NqCeT6n+6Y9+kkJ6+Y0f5G8trwDy90htkJQd1aYuN8CU+x82y9tHbMPRDCkDZNA55majVG3Xn0mSmoIKmqIiqqqpApChxuiYkbBOyTkPRAH0kScf/fwnfnwk022bfOub373z3Xd67AtATZLXQ95MkyZNrSFr9q0AxVZcMvenNFjIHqyzDNWjtPilw9cOJbA/jHHPg7lAR7F+PJRrctrksWBjOlu0vYe7YbP31y1/QBOihekbQMYnjz+1nRrGou9rb2T20AGahA9YwhxSIB9+5TbXt7W/X2R/togr09xSwpZM3HT5ebkjzNnS4b589M81ftQmnnXBZLkMIDsHDoSBHINncMQFOc/esSNiR77IXv9cljzo9frQ+8KFl75w7nlnJigTqffjaFj0VEVNS/I9VyRTUTVNAJDQGtCD1OyEmRA0Tby4un5/spPXBvupHmkIKmK24kvv+fZkf3uy30ju1iw0oQqpiXHYW5nUzd3pJAECMbJqEwAUQAbD3vlz56t+vxqP71zfiY0gl+TLztceLAmq9FeG5Eia2IwnUM0IoVgdgHcqBnWMk4mGBMAMSI6jRCJWUwApVgeXH3t89fIZM7z1zTe3frCvIaBhpgl1AU9glro2o2X2m1HrzwgWydZfeH5y41052E+zGFO2ic4pc3z/xs2LTz1uDOOdPSIPppaShZQTvawV5zIaZGPjzgIaINv22wmYbzsJqDoicyhNmOt7YlWz934wkHqmScDxHMZsj3uxpft3EWEvKaFSMeiJRGkCMIdZePWb3/3E5z4xWFt5+5W30QBIAajn/GrPA+LBTJrE5DwaJgOIqZg1w8FgWFBNWs0mw4EXqaXn4t7k4J3bt3q8VriLd9777d/6x29ee/vrr34PmcgUNO/SDvVSeWWNRKc5oc0XkKoKAI4YVJMmpDbWsl2AEGYWAIhAdm9WYcz5LgBmiWBmFsaTlZUeIomqqkkBZzY2elhMUl1LuP/2TRQENM+ePU5SY6pAlB2BIJ/3+e42bFMKtXOpO6mM5Vyg007UD3xS/Ug/lgnoD34uhgsbhyWsdqgcn5Bke9pCFR5yAlj2AjrNi/+k39sDihCeoB/GB00Ax5/3+KOdMlt0awU8tDlYHNy8lLFMR4oc5Tz3wzvskyeALgEYu31AOwE4IodIaA6NCZiRc7wXOqbSO+eYHfV6RVmWhedh2Ru6wafWn/6nj//kCrAC1Bbuh51+WTK6JqaCuccumETLOiiJoDMNe3G6l+rKZJbi+XIlpDBOtaIdxOl2UwUUYp6kcGdysNLr//Du9SpFBJKQYt3UTTMLqY7x3Orm67dvzhSSAYiqJIxNWfLFi2dXV/opNLdff6eaNKqIueEXNVNrIhsOB4PB2opIqvYPklrh3KNPP7K6vlIfjJtJlaogMaHowpbEsZpgSRuPnPvQp1+8+vwTFu3mD965/87tenekQZEKW+hCFiRunLcjYACM6Pobm8XZ8zwYajWbbm/1e/0wnlmIi0sZzYhMrZpVZ556tBodaJM0BBBtw3CXDzTs7ABsYR0OHedmcbNQqwlBA+hOEDu00wJLCUDdoJ+zy5Zyum3pq1sFwOL+8wRMAonLgkpfrA4MzNjt3N+68siltXNndvd2Vgb9jUG/74uqkYNZiMrAhSKYkeadLXFQdUxJIvsihLTii6jJ0GYhqmMcugBhyP5XP/m5v/jGV8f1jAy1NdM+AQ3H46El1JWunAprS39hlqniCOiYTAxAkcghsKgkUVVWZVHqnF8L5xOoAChpnSIyCRIgm8cv/PTnnn/s6bfDvVt797/1B1/FmYCiqJTORRGVxAYhBDU1MVAl5BzGk8vBsiQA7JjMNVu3Hjq6jghaP+BpDu87L/zoEwDDpc12a7/429yb88nc/+yldUj+iMdUD0f+3BCXNhhLPEw8dhAvVLl43P5hyY4/m83NWcbLejxcdvxvryvDJXeK+dcfLhvzzfNyAaD2ts3rZu3+siXVGi6plKnlPaNR69J1TCFs1lK5W6BzDhwTAiFlt0tCRENiREYGZgRmcoSE4Jmdc8zAqA6pKMgX7NkT9LLbj2dyVPZ8WbiCufBcOP9Uee5fPPnFR9zQDARlq9krXY/ZNTF44J7zUWPUlEyipSDSqMw07aR6T2pAE0nneyt3x7tIvJ+q3WYaACYSb04P7lUTJA9q13a2DLCumqppZiHOYhiHSIXfnU0OUjD20jQQQ4/p4vmzRVHsb23v3tnqMc/2p4geASBLZEUdwdraytr6atM044N9CGF1dXVtZQVNZ3vT6fbudGffDEmxnbgpw5mKrGevnLn60tOXHr18/50bb379lXtv3mhGVcFu7cK5am9q82O3bXhtafYiLHplb+iGazxYIXTNeBwODqSaWghkXAyHqZrlpDBDJOcMCZi1TrO9se+VsaoWXIL5YNfixdiRfYh9kVNm0bQzfeyuyZYatMQ2a0cEonzkGRCxJlHT/vmzoGYxtJmhbdY6ACN65n7pez0/KIrN1f759cGVzd6FVV7vQd9xWZYrA0tqTbKE927dfuHDzz/7/LPX37pWTZrxpApRgTygM2TkglzfuYLIGaRsFXRutZdSAMQYU48tqQaiUAdac1r6WZQPPfrYxx9/6o++8hcJl+EoMsK8QcTWH0GPLkDbnjPHZJNkjw3MekcEhZyqlnm0CorIOVosiXXo/CJRWw1U1UyJSJCUkJxTU9f3v/FLv9xfG17T7dfeeOPNL/+gTAwGopoBqyxClKCQDTvaYmTYiTnQFnvLY6FbsHChn/9cQuSJ3Dxg8vgjnDBPwIms9ePLgs4e+Bg/tN1QHvJ3gDZoCM2dsHR+sDHcoR/61zSyLLsJHnXP6xBSeohaufziCT6Iucbf5g87BAIsI33YWsxkA/uFWlAJGIiUu0weJmLiLAsj8h6dZ+eYmNkxE3kgj+QLvwLllx75zJPlupkl1P0wMiByPG2mTOyY69Q0FhUsqiSVpBJQpxL20iwxjZvqqf6Zu9N9IfMOx6E5QNkaj+qUAllM6cLqyvXde0qoajNJ0xiqmMapaQzXi3J3f9f5Ik6qAeL62U0CGO+NRrv7psrsgRmRwchEMSVfcn84cABh2uxPZ6srw0uXzs3G48nOaPfedqoqTrZx6dxs/yDfoy0fRMX3i0uPX9q8fC4eTG+/+vbBzj40BkDIHgCqul6jM/3V3mzSELMKgAqyb6FlZvYefQEJIKQ4GpuYqbZUFiI0DNOaI3O/n2Yz9gwGmQ8DhMisQRLHcm3Y7I0Bj9t6abvKARAFaYF7BPtR2kBTBccIUO/u+X4J6jQmdOR8z630y5W+mRqTJUUlVNWUZNbEySw1IdP/TalGQOdUEoCA2pf/wx/+2m/+2s/+1Of/w//8HwE9eiWNBgTkjbxyQ+Uq9spB6VMSgTQJ6CylJAkSsm0WnGYyRdt7d6cYDNT8V26891sf/eRv//Kv/T9///+DxIBGhkiUJD48aGwL43w0BNJuzFEQM58LpIgRJVAzK5wPMSQTAnIECLhSFgezWea65r2OBokil5+6fPX8lb04CdZce+UtipD3GSAEqmxiADEt8DpTM1VcHqr+9g+Lv5HHNQBwJxygRg86KBFNP/CLOg3xP+lL6ZjU+WEvmtOw+45I2LEjjmwClt9nxIV1UxdbsCRm6XxPT1QSLKTwp36n2fLNTLu1MC4W3d2eAAEJiYgyN8NA2/90bESGoIzmiRwxAhE6R8zEhJx/n5dlbK6gnuIXL774uc2nCSChTmU2tTAsh3thxIje+0ZSrTFAiCZJJJpGldrSSMIMZO43c1BPL6yfuXawc6ueHIS6FokiqoiGDnC/niVyQXQ/pZnKJAUri7K/cntvp64nG1o+ef6sRr1/b3synhoBEIKCiSaV/H33VwelZ5GU6iaZra4OCUCbtHXrbjUexZAgSVaIFqXrrfSrWWWggLZyZuPKU4/0NwYH93bf+c5r1dYIgNBcBsa1DVTh6Xhy8ZlH3335rRyTCY6o8OQ9EENSDcmaxkQtSOvnhWqaOyXOSVQp1r31FY3BzFSk/TRFM089xVj6wg/7sarnZvCYpxNmEEMzEQFyXRsGhGCqugwWq53cobR8fm2VLqIKCBISycqFs9QrDZAL3x/042h2cHtLZrXE2E4SsGRL0LFCWxdO50yMTDXp7/+bf/cP/9t//Ot/7+/9+//594E9+Ix1qkECkFjtaXKl9nqFT0mbKnC7pbJZ4y6yXFK7w25yZ3d8ZjWh/3Zx98UzF/4v//iff+MHr3zvrdeBSUQ5g+Nd1lUnZz2GmC8WImIdmJazGR1zypYb+aLMQV2MoiamFqQ1+FZVRSaNTUQ0zuK7HI5paCaPP/vU+sraa5Nb97bv3X39Zh9LzyBATFYIkPezGJK0Nm/YKeysa8ytE7e1IQtLjabZ+zfE7cUzD5n5EU7uY7kpH2ArsDiNca4D2DjM5HmA889JuPzJ3hd4ciFDPEbwwUPmDa185PBjnJI/fFLgzMnxkLicj0a0bABx8nL4yPPO2T5LttJ43DtosdTCE+Rm80Tf+UKCaaFjw05phOadK7wTACXUzCkkMkfqnCIRMzgCx8SMjsi7olc4T96x967w3jkuvCtK36fixeGV333mixtUGGhtcafZ7xf9qVSC1vdF0lhJqC3WGhqNtcZa00TTWNKuNMK0PRs9sXr+7njbl/7aZO+dyd5eijORoFJJCpIK54PIVjWZAu7X9e50OkupXF1V4vv37zvQDz366KXV9Vu379++dTeESMSQC50BoK1sDgi4NxyY6mxW13VDYlI3s4PJZP9gOpqEupYkqAZqAIqg9XgaSYngynNXn/3Ei+cfuTje2nn35Td3rm9pbYTemHOMn3aXAROHZrZ6fr1uAnDhVoY06BM7bUSmjYRgIYAikINsFYAIzACA4DIVzEjQBCRZaCxJ1wkaGpChmpFjbQIVXlVBjQizS0UOz2lB4SwbXKCZLcPlGJyMp7SBkq8xXxbl6sCt9XyvIIMwrpt7+9W9nfGNO7OtXWkCZu4s+pbbPQ9SRbJFeKChY2qXCmgAP3j55c9+9icuP/bIm6/90JhskQKFaMKMSZNYZBBQyYpOM9eoJdVzBWMKM6AaU7E2rM2Y6SOXH/nEk8/9py//aZB4yPt/cS9qx4WzhXNBZyeKYDYX8SACguSjt6XatR6iOXlZuyienMBjZqpmYJSbIWj3B6JGQ/7NX//7Fy5svmV3vvGX37j1tbcGVDBRUk0xrgCteD+ZNVEM1HSur1ZtXRjtuMr3FEbT8S5+QV7/gJPfycbH+FeeKgwAmC5tLi0SsNPTdnLTkwg0h/H9EzXIS2vPFgzPGtdDCx9ciLOotbiaN8UnHKDULVf1NDO4k2LccWHLgcdfqh7LGMi/uoVl9jLdcx4uP1+2HNoTkHXfGKABWXsPUefq1y4DDch3rJ5s7by0rGCXQ2CUMFtgERMQmXPm2RiJEJmIGR2TZ3BUeiaP5Mh7ztZAvbIovLvk1v4Pz/7dZ/pnzUBQ9+KInQsgk1ANfa/RMJOm0lBprCXWmipJtelEdZRCQzCW4Ix65Hab8bbWN6vRvsZgFlRmqVGgWQor/d7b44OtFHbrqgmyPhyeOXtmZzoeHRw8c+WRpy5cuXP7/pvXrk9D6Jf9i+ubs2qqapZiwc71eO3McLY7mY3qZtbIrNYqxGklIgZqoi0tR9VSRI2IZmE23Bh+9Gc++/HP//jKxtq7r7711rd/sHd3RxPnzbiiITli1tT5o5kBAxF5X25evTwZTSyBzGqpGxRrI6mIkXgJcEUwJWIkyPHVFoOJWIqE82yVPAeStbsh0yQaxfV6kCTnWoFmhApzhmC7PUBuvb2RuuhXyM+Oc/R7HrGRU7RNEcWVvjyzRoOSTGPVpGkVplUznkkNSGwJEJg6dRXOqehdsV00N5qveUJHAAASzQyRTfGVl7/7+S/81MVLl9/64WvgOTuMtp41BIYomYipuRp7MALiSlFiuLxeqNpE1HrOBv2ZwoovfvnFj8ZQfeV73yZi69KvM/RvKFnamkPPiBlMWpX0AjqnPAzjXFaWGaUIbNi14Sia72CiznuCEbhzEzUyVUEzRtfEePm5x//xl37jLu++tnftm7//536r2ej1VVUsOtOzvaKuwrhukmQT9KyxaP12ILvDZBvtlj2Ah2B4WHIiOIpqdHIBhaUoYHsA+r/U1BouuScsa4CPZIE97PnfBnYh0PEdQLu6fEA+sH4gQL01Nf9AZtf///xjbj591JobOxaQHYnwWQaEKWPICmzZBkLBMQtlsT4ggiN1XYasOfCFK7ICoKDCO89cFL7X8wPwf/fRT7609ogBCNp+nCYTArc/m6wNVmpNlTRBY6MpidaWGpPGUmO2n1IloSj7Owfjj208emt/a2TNblNNYoiiwaCRKKYiEkDV+eujUQ16rr/y6MUz9/d33rt9c21t/UMvPL61t/ONV1+JVUT0YNDU4d54O2kqhv1yfRXBZuN9rWOc1lqpNglChLzGJDQFpIw0Zqw/gscrFy9/6KUXzj5y4e7Wva/+wZ9svXsHzCEwerJOUYOaQXgAFABkx0WvR6VHwPH2eOPcOQiqUedntzlAZUMw1daMiZ2qIDs01BhNsk+yticnam5TT6akiWlIVBRaxyy2mK/4uiOeiEAUADQrfw/R5FpU1tp+HwEZfOGwdIZA0eKokjrM8wGQOdcqU6Ky0BAyoemY14ydmCVlISEAusJiY6bgKan86//xX/+r/+v/OTbhD//ov8CgDyhtzohozsGKDEDsJSGigAmgIO9LKsfTZy5tzqpqfG9Urazecv6P3nnrhc3Nf/kP/smffetb33j9+8Bu2bby5DfQDgO/CISoakekR3P2kCOSFjY10zapF8E8kyFqLiJq2S4WzQD1E5/8xObK2rdHr732/ddHb29d8INVV8ZQOcWN0hcI9+o65gwAUch0rO7Vzge/D35u6d8GqP+BoSEEAMaLmx02vWRz9gAzV1xSqb3P4JIvfVsAj3BEqZJZknZ42sBDKjhcdtGxHBgEcEJG8dEEx9NIq4dAG1hi/tDCfyKjNDgPap+b+kIO6V3Iuo5sHawNdu+6u8NU2jZfHCj3L0uZqp1zIhKiI2wNQQmZnRGY98hAjM6hI2JG9o49Q+HYtfmO3rvC+dL7XlEU7F4cPvY7T//sKhIAzrQax3FZlDuz0aDsGcI4Vg2kSmIjqbFUWZppHKdmnOKBpehwt5mtcDkkvjXb3U31QWxmKSnSJIU2jFVi2e+PQrq5f/DkxYtrvfKtm9eiwUtPPuML/8Mb1+7u7ErU3FpiEkvJFf7MmTPoqB5Pqr0DreqNtdXJ/X0JCdoA0OwRgKaSY7PUYrlavvBjH/nSL//Kpz75ybdv3/izP/zT229eW9/YGO1MCF0HH7d3uKoZChMOVofD9dWcE9JMq2Y6S00aDocraysHe/tABGadMFMRlJnAE1Jn3Z496drclVYeQExACIaYM2Fa0kUL4xAyEZlAZnOZSMfO7Ci8WQuQbY87t/+lts/QwCQBIjoshr3e+tANSkQI02kaz9IsqmbTiHwmd4lxyKiQlcYGspSWhwCt6YJ1E0amyrR2oaIAhkyYSwoTMIvay9/77q/86i8Gszu3bjP5/M7mApZz7hUUUfNErIAGRs6FmFb7/sxKf1RbJDSHe7H2DJ+++vgLj139T1/5s6adbVpqercVzNN/VqhZl4ORIzDICHOw2vK9TJg/vLkEi1qqT96qmAEYMyMjO2fQxk8iUhLtnVv97/7xb+uKfuPu9175g2/Fa6O+YyOapUSgX/jQM9du3rs/bUQQBEBkPurh3OVBl4C7Exk7Jx7xy8DHcf+fY4Seo8dkOwFY5/hxGtBk7wsTdequ+WVyfAIAfD/VlX2gFt7e/wvx//dGgR+BojFnvEIbGYcnCNzmph4L/Izme+NFVrDlNYMRMIkzRWMiImJCJDPOHFFANMfETMyEjMToHLnCbdLgNx7/iXNUKkiEOArTflHuNzMmRKTdMJtBiCnWKURJwaQ2rTROJE4tTU2dK3cnow9devbG3u2RNNMUq5AMaRabJiRJSoSguFmuvrx198rF8009G89mH7v6XCJ+9dZ79w8ORLIgE/P2EkHXNlfLws8ORtWskRAgJFRpZk2eqYEMC4KYTJKZQYoGcmZz46MvvfixF35sWtXf+Pa3Xn/1tdn+ASQkUP94UZZFrKSV4+QMEcfFoBgMBwVyCnGyfxCaCN0yzzxs399+7hMv3L51S4wBDVWZHTqHiNIEC+0Xt/YL2dAkZ3C15iaG8+RXQhNZbgWt5W2ZRRturtSaUowLasCi2Ze2YwXrrFZaQRoguOGgGJRWMCUNk5k02Y4YAF0uV6bWzUbzTt4UsgmQsWdVAVVDZHaIi331fOU1HzOyIMuCseOFp6XHSRP/x3/9//6N3/z17a3t927eYZ9FcWJtqeOcI5MJJI5JENRY2d3bmz42GGyqbO2Mk4NR03x99d2X71/96Y99/L/95S/9D//+fwJmU0ECJieNdOxze/97ERe/oY4qaABiWZ0LzrmY2sRGZBSywnOuV90+DiPKZz736Wceu/qno29ev3Z9/417q65XQJGSNJK82Q/fvX13VCUBzKZMmMeK91XhPsz5oMf2AfawzMa/keNtcd06MFp6j3PLQwB8+r/ipRNdP9CJinRYEDH3c7Ylq2fCTkt9GGtaaCvohL32w4w/R/LFsm2DnbR7Q+nkJ13uU/5KNgPJOKsdc8To/kQX91tn8WLYvm8GtDgqsHN4IiIiUXXECKCEQIREQJSyAKblFxkgalcIjNATU25jc7Y3ETP3lH7uwkc/uf4EAgjgJFVAEFQrCSu93n6YzDTMNMQkVYrBpDGJYjPTmek4NMVgcHf/4HK5UVfVvel4JGHWBGM3E5lUjTcE0ag0E91UqVIK4+mjw8HTTz/9yq2b37/2XmJ0vtB6lo8klOTLgvuumc1G9yeQDARQExEgOlYyEZAs9xewCKkpvX/yuSc+9fGXrlw6/96NO//u93//5rWbYkLoCjeUFEXC7KC6+OjlG2/dACJIkckNN9f8at9E4mi2Mx6JCBqAK1pQTgQUqvG0ms7OXbl47+627/fYNNVRmgaSmSJ1V4NaxngIGCElQPPsUsh4OiGRqrargOWrLpciAwBtpjM/HKb9fVAAkg4J7W40cmSmIDlEysyInS97WHhClGoW9iamXQIwupbC4BREWxXagkWDSx4Qasl8r0ghmhh7R0wxzbTzq1k4SYKCaebR5vEGHZtiK0ghONiv/u3/9O9//hd/7mD0X/ZHEyACEUABYkRTwySIIIyp4BSBgEnRotHdnbEfbgwpNXuzqppdd/LdrRsvXbr4f/yN3/ov3/rG69evI7h29mGPKgAK2gnajGDJ9rddNCBCjjHD1kJbCSlvVhBXy/4sBgFRaS3yGdExl8QFYmMpAeTJwICGF9a++DOf37HtG6Ob1772po0SE0WVprGkZmJvbu3PhNDEVHGOUyGq6Vxq16q7ZSFhO1weaM5xAk0LHmt77wsA6LJFjb3/DqCVHefnNjvK1TztfGs3mGj5ny9YtNB2lt2px3jxzELFCg88RhGOcITeN3TyOCCDJ79cPOzQeZJvzxIf4LQB5+Ql8AN+j6f8Wzz+XeCSUAWPvQ9H2T5z9oXhQtO7gIwQ5rFQWdoISK0TGBEwGhERWWcDZwRIwD77ejlXevPMnrlgLpgd9wpfMHnmXlE+U1783We/eJYLAZhaPUu1Y78dRoOyf5CqkYVKQp1SI6HSkJk/taZK4yTVQIDO39s7+OylJ394772dUIeYmItpTOOqRkXTZGA7zVSIuPAH0/FHH3+qz+VfvP7qu/e3BAjMUozZw4XAemWBKTV74zSZgrQbUzC1GBlx8/yZyXSaHXPAwtmza3/nUx//0s998SNPPf3me+/+r3/wR1//xnenoxkC5Hi/klxBnFSrpj7zyLnxwcHK2c2Ny+dXzm+mpOO98XRvLE0k75xz6JicyxScNo/XEYBd/fBT927exahSBwkROuB4XsGJqMt5RDCBFnaktmNdMmY1WLYKb5MYsxspOuccSfZwBphLvYjRVNvK4cj1SjfoO++1SWk6C+OpJJnbmLenYuatEqlIt1o6nKzXZUlASibiBgONtYRGU0SieQHo0nbzVhmz6zJlu4VstAPZwgIQqKrr8f7+537y77z71ruSUnf1dn0OYhY0MiI5TkaECGhMFKP6skgplivFtJ6U6/3nLp978sz5zZWNP/iLP1PHLYyh2q51j58arWTaWgB5DmR1ooBMzCAwUxPTlCk/YIjILruhYJMsARlzHtzE009+8fO/9vmf+X7z5te/+fK1P/nhIFKPfWUSAdCA1ao6mSqKWTYDWRgxHWP+2GmpWwunHzukec7F/1inaQ8JLhxbMz4E+oLQAdHdf2V/TFzeP6O5NpEQ8W9hJ5sRgZx8aye/n50n4nFTNnlYluuPqBV44NzQ+hfBaQoAnL9OW5owDllKqMEiXHmx3jAkUzW0TD20vBwgAkIlACYiYGIky9ovYwoE6Akds2dFYCZCdETsaRXK37z62St+xQwaTHth7JgP4pSZKmkOpKkkzZLUEoKEoKkxqVWqlGaWZqE5t7bx1u72hf5qXc3uTw4aRiSuJU1mlRmaKjBNUjNr0gvnrgjKjz36xLt377x9+xb4ApFMlBDJ0GLqec/McTSNsylkH2MCU2HCstfvrZyLKQSIIVVA9sijF/7ORz/5oSuX37tx/T/+wf/27js3m7ohIAafzzdqrXobMyoIYmjKXnnp6ccs0d7NrWo8VVFAdr4gkyTCjgkJjMyZKnJZIJCp7G5tbdxf7zlfVRUoIDpr7xJpk9UNkAhU246eHKgoErABOgLKClMQtWPXkVHuVRWNUl0Pzm8kSVqHzgwWAE1NufS+8ORzUk2TxlOVjnBCvLAEh3ZGRSJyLKEBO7Ql7eaAFkJCAyRQTTKblGUvVBVAzsBqt3DInCchQAOxNtw297KaHBcSBV0rO0WkG9dv9Qav/uTf+ck//uM/MjVkRkDpDm4xiQhEsVQqCKOW0VyTdFhKNRn3VwdhVl+5sv72u+9+/4UnL5Qrn//UJ3/+s5/7X77yZ9ArQQFZgdAktlOI6tH2Nwe2WabO573F4gDM2FlSaRssMwIo+6VznEKjwNFADZHYRM3x2asXfuVnvjiG2bWtm9e+/hbNzDMZYRNUzUpDE8uEYzMD1RxNY7ZweG43PUR6xOfnWCfcqXzaKa1d8TuGJA8inavBEZ+0v+LZlW+ZxTZ3ySjW5t/R8g4A/+YW1IcKnuIDtuR/8y/iYaH+v4ZqeDTxrSu9doRGu2CGQ+piKzP5yzFnc2h0bGSJTNCAsWDiwplDdpT9oZHRGX7mzNM/ce5ZBFOUmUwEAllRSe18sdeMa4t1kkrjTENUCaqNSqNSidSanHMzkZ3x6MefeuKHd67NNEVkUdmtqhSTKRBxbTpW6fV6j69t3Ksn37723m41i03y6MAARJTIOy6HQ5nO6oOxtT7sAqrO+XJ10F8darLpeNJMJhfPPPKhZx//+Id/7PzaxhtvvP0//L/+eOf+DiiisefS5aMpxwWqeUBGLTz1h2uD9RWtQjWqtt+6BeQBGYiZiBAuXLy8ubb+5puv51xBLgrPlGJMTTIRQNq7t7d5/mw9vU3kVCUf+lkYDxoNwECRO8cIRgSeWzloOyhIznHPeYWdgwOSsaGAMQCaSDOeDM5vTm7dMwUAc6XnsvDDEoh0PKsPJhrSUos29xSkpVZIiRkNUl2D6Cn3hh6hyEgSsMD9fqwCiCFI1r6YGSAh6Ny/0LK3CYCpqSR2pCJG2C5u2L/5w9d7/eGTTz/99tvvMLd9uYnl0UdUgwAn8gVFJVFukqz11EkTg6eJXSj8FPW777z93ObFx4sz//1/84+++ur3d6spEBghambcdttwOxE3b1e4qppLo5oyKCLPsfQ20IZZNcUmrvf6dQyFd+I4pAREPCh+4nM//uJjT/xJ/cprL787fXd3wExo0xhilIIdA0zqkO2Rs9mf5czhUwLV7X2w/uwVR4v9AaGm9F8D6tdFlBjqElS9+MYYLm+0HsZHPXzsCPcfYcn57Lg/z/FcMrJTfa4f1LNbF240jzGYhyPiCfXwlCdfZjR13voKC/A+NzK0GHwIERUIqX3dmG8bxi5pCS2nd3UUWjwkKEPtYoe7X6gLEkACQOI2oaCTHWRJWo4fYczaIWLMwcmI5FpBMDImBHOUjeSwIC48lYyMzM6z63vPDtj5xwfn/uWzv3jZDxVkavV+mHpXTFNljLtSjaWpJU4lzSTWGoJI0zr/pMpiSHFjZfWN7bsrvv/E6plX7r4XiCPgQT2rkyQxRzjTNEp1TGmj37u0vv4Hr7y8G4I0AkHZeQTUZL70kGI4OIijsUo0NNDkmIrVoe8XKabxwbja32OyDz/71G/89Bcev/LIt37w2v/6B3/6+vffqGYJyTM5RnLYxiIgICF60wHj1UsXnnzsSkS4fnfnzvV7veEw1lEJiQv0zjmTJvzM57/48RdeevW172VNgIE1KSoosSfPgBSa+uITjxzsjYBItEXFHbucJNJlmABmwSAjmOUPaNnQsAuvQiQGJDPAeUwrdj73KbphaWQmOthYvfyhp0Ld1KNpczCJVTBpKddZtobWZUEvx20QA4LmJMK2L6DDmzQ4fLe2vzcVYue8l5gAGEwgh1uqIjKAGQiaQvbczpb3quRYJQF16SAE6Nz21tb6mc1ZVacUKbvKmOVYbwMQACVQM8/UGBAXoLBWFpNYo3OA+txzj9452F7b6D863Dy3uqEAX/ved9H7NjPSFjvFY3hu1gYhkUOzbu/bruwUu/AOBAJgwpXCn+/3mhSJqBYjIkFLSZTh0ecf+z/95m/v+fFfvvv97/7nr9FW7Y2iYJUUDQqjpokpphYUSdaq/yEn/FALsFmmw1qbAgXtR22HejvJG5q5TVgLJdqxkzefRXqKN/QSF+gECVg2DkN8v5UntIEo7SpyQbdZhq0ZL23CSaZsp7J9UBcRP4DwI/TQ71MAlihfRnMr5FNhn9MEyMt/O4+iXBzPBoczD4Dmwccd84ssR9TPP+POoSd/lEdC4W0pfaxTfeIiV7nTYc7LT64+1ubmtRcbIwEzERPkSBtGYFAgYETv0DsuCy48OWJ2znnvXPYD6rH/zcc++9NnP+RNKwj7YaJoEWQmdUTcbaa1xSqlSlKtsZHUiDYqjUijUms0dhNLN/d2P3vlmTv7W3eqSWKchEZEo2pQnWkaxWAEF9fWL585/9729rWdPcAczKGAUPR7DjmOp2k0glkNEkBjOSiHGytEFKazZlpJCKuD8qMvfuSLn/ns+vrKy9fe/MM///K7r70rwkAFahd9oALtaQyW0tDx05cuvvTUEwnx1es3rt/dToaANBwOBsPhdDLLmARIcgQrK72t7Xu3tu4qURRRMPRMhaei5aGradErQayqanQekfNwn6FfIAbk7HoGiMDIhWd2lkJn/o6Z5MWM7FhV2jS6drDrmh4TJFo9v3bxhSdHd7dlFkZ3tuvxRKPkuLklHBYQGJiMcsbbITTBVKHdSS6Q/5O1wthRkcwAUFNi9tQrVQVM/OqqSV5vUpto35kUwYKSYMhsKRGxUZsiRsSTarpxbn06nqDi3J5u7okpczYFEjlfOvAMSG7cBHbUHxT91V7U+urZsz7Yx5596cuvvrK1v4OEpNYuvpa2rMdOCWh9mY6cT4jzAsBEJeL5wWAa4iiEKiUkNqZoaqjY9//N3//1z334o3+29fKf//FXd793kwOiYt0kEXNAFiU1cW6P5og1SQfZLTlxLv2Kpwq39dhZag/C8R/C5OZHACJwiQt8opJ4+b8YLm7kadc6dkF37clSdMMxW+ZT7JRP5eP/SAUgM4O7xmqhgjvhWY4oBo7+rS3p8eCUApD/k3DO0G5VvosCAIsNIB593nkBmDuDLlbH87jBQ38CREBI5AwRiIEIQRwzOkSGTPn03jOTc0SesvED9Tw5JibnqfTOMaMjz/ziypXfe+7n18knTPtpXGsqXbETRpFtP1QTCVMJlYRKUiWh0RgsJbMgsdFYWwLn3tnfKZk/dubKt2+9O2WYpSBmsxiCSJ1SIzIYDNZXVu9t7RbO39jZnlU1KGEU55wrilQ1ze4B1I03QJWy71fPrKGn2WjSjMZmdunK+S/+xE/81Mc/Kapf/ta3vvKXX0XkVFl1UAMgxnz8Zh2AmqilNPDwzOULL1x9VA1eee/W67fuTGYB2XlXGFoTwtr5M9P9ESCACqF5h6PJ/u7BrhCqGbFz3hGgpmghC1ARkDSm4dmN2XgKlGssZX0nsOZD2BCYCiAGZlOTzE8lRM67QSWPYKbJ5rF23YerAOAK7/qlK3ycTKudEYGL4wrVANA510pM5xNqnhEXy0Zb0Eaty9TDVlWez93DZlTU+tjmIKhuKiYASRELx85pihZim1eBNCcCYXduZxIqmKHj1mbHMRASkYEljZ/48Y9dufro9beuZSpqpr/MLVfyQ5ZFkUQ2+gM065duFCQZxVQ/efXSfpytrfYf2zjX8/2Lm+f/y7e+hgQMiKqaw12OF4AuH3hBAV0igLT3JrUo3dCXZrbbNOYY2GWShYqCxhc+9tK/+gf/3SvTt//Lt7762p98H0dCSqrQREEjNEghoWZqkpkoaBbgs3X5hHlYITi0UV0UAFrq1rPk3/RIPG27xD5kHPpXLQAPcPlH+AAFwP0VsPO/efL+sokb/MicWTs0rCxhi11Cff5E6IhBNBgd10MYfqBvXZd54kvTLR3fECAAs0fiPB+oKThUMiD0jOhQGHzhM0rATI4dMxIBMQ+h+NVHPn2eBwIySs1EG2aeaRDQaYwHUk8lVBIbTTNJlSTRpKIClkSSaTTdD82orv/OxSfvzw4OUqiUgsi0boqyB5AgprOr69HsnRu3Y1Vd3twYjUYARGauLLSOYTaymDAk7xk09teG/RW3u7sXZ6HslU9/6OmPPffCxfXNt69f+zf/7vd3t/dACdSRYM8XYOgUJARJAqaA6BH6xE8+evnixur+aPTN194dzaookMDIeURMMSiBqUVJ/bXV6d6IHLFDRFDRBhIS9MtSojQxgBozK2Q7Fwa1OqS+iusVlmzuxGyKaB5EyDEzSTBrQpvYxQhKraKIcxiXHpatGqAhMxc9cI6ipdlMYwTTiNXG44+GyUxDNETXKyDEJM0hOBm11QYcufwZQfHh00Ps0MFiAJimVW91xbyXOqIDALRMvlyIj6FlJeXcsZio8BoimqDzJm385De/+rUPf/iFol/E2LW0ZtTGHhqICFKMFZX9g6baHPZnMfSdm1ZhckA793ZXH1t9a+v2xx99DsPkC5/42Kde+PBXX/muZZr9KT9oiQmoeNr3iwCaa+fOtDZH1rZZpkkMrDy79lu/+qWZm/7xd7/+yl++rHt1zyhJSIZGxIYSgh25EZdeETMTQEr6VzzqTsyH+Vth+b//D9dVLjrmwexOeUR6wBHY7sozT9fI8AjEhUfVANAdvgsWnn2w7xN5oRtos5z0KDylx/xNMW/2COfXWatLSArW7sYRwEiXU7qOJVsgzlFhQmCjNgF4KVu4dRYyVWDOc0B2oGEgxVbbzERITAQy9x5CQnRCnBATMSMSQyR1hmTq0HtiBDZWBn1x/epPXnwBNSVMB2kSQZhot57UZgcpjFIzkxhSjAbjlKKqiYJKFKkVJykNVwe3xgcr1Puxs4/98ZvfqSQ1CRsJHilUMWm6eObM3e39O6OJmvZcWYuGkAC8icV6ZiFyUbiiNNMUKmCbhmZ0c7K+tvbSpz/10aefrevJ9954/Q9ev3awM4JEqO2KdTZreoWDGEQYUkIRUymcu3r+wqPrq6PR+NuvvT2d1ZKzBQk8lQaWbYLKfh99MdraHw4HM0/sCUw1W5SBJdEoWqDzg0EVakNE9I5dSilGIfT1ZLaxsTo6mBqZkqCaJiVk7hWmlppgasDUpuRqrgEKqkaUVcdmKQeFAymV3pUeDSSENJomyZbxHghNdHx/z2+s1Fs7YFxPZ67wrigkX2hqRyEdXQINTA00C2hNWhdaAlDiFnbR+TRArXDFFIABFLKHvlk9npWDoTptPUpUsWXX5J6/ZT1lCAvVQBWLwiSSOiUEVRCop/U7b7x79vK5u+/dduQUFABEIrEDBVUTgAQ6LIo6VlViIOcLb8lSwPu3dh//0Lndg9F2NXlu7Yqm+M9/9UvfffX7lYYccQCQRVu2nGimOL+j292sESAyQuce6hhUGWhQFHUSIZDsX0uUvTthrfz8L3zhxY88/QfXvv7yd39YXd8vE4KYiOQPTZNCylR5BAM6hH8oGlhMqe0PTESPtnWE89PQlj+Flpe13PzJEiZEi1/p6Od+HAWxnEpmBqiodHQDuqwMADiiD1jSmh9Zryy0hO5vuoc/Zr72Nz80PFSLftoy3x4gRTztq+dqZ3u4KY6s7cHmj6KqSFkRq0QMTA4B0ATBGHIiqiGgIRNxm4uaoWdcUf+bT/z4JnmENE1NAmGibPMw1rAfqpnGWYohxTpJoyKq2eqgUdxrmmJQ7EkcVdNPX3wSk90bjWuzoEKAGkO/HJrw6zduVTEZMUQlx7O6gagowUIkhN76CiDE0STNxqCCBV+5ePmzL/7ckxfO37l374/+/E+vvXG9mtYggEAohoSDYb/oFc145tdXIIgpgFhZlhfOrJ5bX5vsTb7/znt1XSc1ATRQdrl9NVX1/R56J1HCwcikWV/pDQa9VNWOiQHIjAwHrlRCUfBFmcwUgBBFlJkAQRKqSW9YVk2tjSgzkvPMFjTNakvSigZENZ+Mc5ybLEMwBprdKl2v4H5plmQW46zl6gCYUUdRQIyTigel7/fjtAFAFc1ojkWB7vA5+WpRAKIu1lsPk6fR1BAJTE+8rm2OSpnGUBfDQTMZWc5UWTBV2tMLiXLKCiBoFOwxgGnT4GBoGnKszcFovH7hzOpGf7Q3aRcnRBalXdYDGEBdV8OBq+r6zOpqFYJDJ1HH4zDeng3Orr55+72nNy/X4/Ennnv+Uy+99Gff+gYxq9gHov6hqeHC/6P0mEwrFaWcvKmZqgUFPf7SM//8737p7emdr736ytb3bxQzxYRVjKLaYx/VUjZ76I5CVQVVsk65bd3/qf1oI8BDwzz/NX+404wpltmshw9uWpS8B+L4p6UK2xLj9QNPNw9W/B7KM9CTOfsP5tIiPYAeirQYWdtMYCI7gQq8tBEhbl+H48PdDWT1TKYBOcdKaGCZhYRo+ZwnRM/knXH2uVwY6ZqIcsls/Jnzz31q83Eya0DH2hhI4Yrt6mCicTdUI2kaiU2KdYpNkgQoKp4oqe3FptHUd/0b+1vrZfmRc5ev7W7NwBSQVZl0Zf3M9b39O3v74LDXK0KUoLI2XHfAUAVERz1fln1t6vpgH1Ikr09efeIzP/axc6sbr19/+9/85ZfvXb8js4TqMrWOSYe93sb6+qRpDu7vEcrKmTXQ5BHPXjrXL/x0PHlz64bGCIBmZGpAnWW8ARWemUQ1jidoRgjecZpNhuwDMzMxgHOeHRti0ESEaNrz3hDENGuHIFs1KzqEM+urk9EUkVQxhpAkIgF6UjFGBwwpBFM1kBwo0tq7UdbulkAETQjjkYQImhlcZGrI3bZJ1EABMe1Py/WV2ERUUOns2B1BjrKC5eisw7DhXD7Uplwdgv8NrFOo5Eueut6zE3aaAaJKlOR6K4N6NEFyea1qJot7yqxdt+bITEnonCXBKOi8hmigpnjn+s1LT1ydjN5WyW0zZMwNmDJzQkQcao+xmY5dOewR1yHWde/dt7Y/c+nC3b3tO+Ody73NyezgH/78L375u99JmQLVuWIdy7A9fnRInr7y3sJ7Z2RVigkJQFEBHZkBOFp57Nzv/fpvlev+L7/z3Xe/9UY51sJcldcXeToSRbMMFsxNuZfH/LlfE7PTlOxUeMceAFFk5tXhnv00zGspINOO6aL+Wn/o0jTzMBPAB49/wSP4u/01kuvfFwX9m55ojpECHkpOcNQ9ogPKssq3XRsxEoERUc4tIVRLnkpDUOoiiVqjYHMOmegMDn798U+voDdLU62CRWCepbgfq91Y7ceqkhhSDCkmlQgWTZOJGY1SOmhm/aK8OR41os+sbfYM3jq4nxxgkwa9gj2/cffuXlWTo15RIGAjEU3Xer39vX0DZM/MnGbTMJuyx6tPP/WJj7zQJ/fq22+88cab0/v7UBtGICM1QcaiLD0iqN2+cyc2CYGAtXRu7cxG6cvp/nhrPHXOu2xonJmRaghIDpmYAKOk0KQ2JpmRzAihqZoL6+XMEyIBgTIaGCI475CRqWXdimqSJApsQJrFZXr+4tmbMTVVTE0Dag7JGFQV82nSyU/JM5pJUiDzvvSlN5U0reNsajEsrPazjYcjSALaGXghAGAKkevke2Wc1h19WTPKb60bVI5a0pOJeHg4Q8xsqcs50Ykdba7VN0DDOKtobcX1ilQnyApb67KRM7OJiQpnTcqedINzFzTGev/AuWFe1hJAM57N9ifnrz56750bC5TTwExBwFCQXGjqi2sr4yoMC9/UkY3DLN6/O96/v7t2ef3t+zefePrSaHzwsedf+PRHXvzqq98nJM36ZMAH6qvmSIkgIaIVjpigTq0lU54jFMEKpnOrv/ml3/jMcy/8h/tf/e43X4439jaVBCSmBApMnLLleBfdbV2yyXwXcphNnqc/+6seGX8NZ8/fwATwQBpOZvoitimYGTa3w6Tj+XFGmtkFC8+Jo+f+ctc/PxCP8qR0wZ9pXTCIjh3zsqSekqXNAS/ea2MAawmguphFUFARkNSWQJuFw+vy9NDeQnyk2hOhHrlcyVrTETh0Q2I2EiGeqxnyDoBb5iAgESEBUcKUwxEVCAGFKBEakzFmLw9iB2SKRmagmQ2OIPDJi09/fONxVGswHeg0afJc7oTpVmr2Y9OIVKmJKQUzBWokRIkGlpD3wgyZI8O9g9FK319d25il5v7sgMEunTt/fzL5wXu3KlPnuXA+1CmEIIaQpEAb7R9kUjQEQZOnPvTE1StXUPWb3/nezes3RRIEpUCgxggI1isLIgtNPZ3VpgyqoEJMK5vrg9KlaTMa7SJS4Tx7sigZW3eEriBjHyRKDNnyzSMSs5gBIylyy9Z2vZLqFIGJCmQkJgaHwFSwUzA1cGIuoaoZgkdCQzWdVrMszvAFaVQANkAxgNwcIpEnMDSNAFCsDFxZaJ2a6UyaCCkBAPoCM7re2k4qiHVEMTUwxjbxJ0xnxbCPLhgiquS9FCIgA6T5nhMPucTMu0IDRAZQM15imtqRzTEigyZoqeqdb4lqjrVKs9r3yxQUTPOmqh2YVanIrKa2GSajanefvENAbRosCwhJ1cho59bdx3/iY/3RqNo+ACUAAccABiqkBooiOplMVwb9lMJqb7hVRQ5ST9Pbr9/+8TMr93e2Dx4drwwGQdI/+qVffeX1N6YpdlRv7UDx7MdGLbvX8sZOF6wQspWycAijJhrm2C5FYkQ1h7BafPJzn/61z/30l8ev/cn3v7f9xu0NcT2kg9SIWI7DTTFivjYx6xHQVG2JOWMGwJn1b+k0DVeXUrA4K0SOnPumknlADyxqi3XASeOELrXV1O07DZEWw8dDmModYo6RMxMzA1T3MDXHulbIHhQVoEst/wdl7ByDmH60lt/+RirvkbdE4QQR76Im2rFaBu0KC7AFf7Tr6RZJMMTdLN8SVMXUDJFYCRy1gfXIlBDyFhXNVrH40mOf6CEm0H2tDqTqkZ9psxfrSWoqjUHjNAUyFLFGUpCUkjDRROoqhEFRbNWzoOmFzUcLV14fHYDq81euvnb71mt37wniSq8HatNpI4rIDkL0CD3PMTWmaX1w5kNPPL6+tnZr597L33tl9/Z9MCQkUudEgBRI2ICIUxWapsoHGakQkV8bMlG1P95+56aFiGbsiRglJRJgwH5ZAkAVQxMqRGQGAvbEBhZMiQkBez3PBiASND3y2KNv33ivLL3zTESFd8gMBRXIOdhJkoD6fHVKlBRiSqkKjSu9ihqCQFI0E0QAFjQCZjaLROSKFSSMVVPvjySoIYAjBAeJDMAoFwuwKNA6S2ge/xFQVdtRT0xj8oN+mFVLXAQGA8lWGe97Iy7UA7rMQzx2H9FiJYWLpAlTCbOaewOpp2imSDneNIsQwUwlze8nC0nVgEhDdL0CEY1AASGl3bevP/bic2/8+TdNFVvOQzugIIAk2RuNCY0oPf7kI9vv3YUo2vDeTnXj3XuXHrebO7efv/RkHDWf+vBHPvTEk99843Vkag/6h7vjCcgTjmJIxGiGpoN+kUQToHm48sLj/+KX//57evd/e/3r177xw8EorSqqaFLMW25n8PgjV9+7dQcZJEQAKJ2vU0VAQKRJWlbXXFzxMC/M/lZ5Pjkm1P46Moqd2WlIPh3v1nGRRnFa5i3YgoZ/FM/qJl0g4uPUqM4H4yEO4eM4vtr7Kg8e/Gjv8/jdK9Tj1WcZ4rKua8uOLodnF1vC+/K9bAgup9vlo59alV8OOIK50ycjUmtWQACEzAwk9rHNJz9+5jGx1GDalUkEKxh3mvFBqqYpVBKr0GgyR9zEphGJpgA4i3EUKmIKhKPQnBmsPtJbtSrersZXLl55++69a1s7BfLKsD9uqtG4jpIVSWIqZQ+HBV25fPaZK1fPrazeuL/1F1/56mg0hqDUGDKI1AVziaiIChhikhBABDqVTbFagEE9nloUQ/Cbrt/r1XUEIBNxCCu9AlWbpglJogExUc54yr2bqiM0NQLdWFmtmzolEISd/b3eoO+8LwvnCl+wWyn7l89euLBxZrUciKTdg/337t++d7CnjOCxpjpbYpb9PiQxwkQoJEkAEhujmfX6RW+1l0Kop3Uzq9qtmGNQ1WwYxpnnRpYE51z2HB2opmZZX5DtJAEhhejLHjKBtD14tmsm7zQlMgTMdkKHIxQ7SBrnmnaFk78GpJUUZPdZzV6bbcgfIKgIqbIvNDS4ZG0lKWIbViHZEBUBTIS8AyQL0Q/6YVoROWM6uHPvsZeeu/DU4/ffeg8QQATY+16pKWlKxpjUHYyqS+sUwuTS2Y1bu+Oy4KaKN27cK9d617buPnb+SlE6BPz7P/eL33njdT1lCXn8rjRERiyoGDUxdQsDx+zYNbHSAgdXz/2jX/1Sb738t6/80etfe6W4OR42yEj7ddVI1sdFRK4nU0iSRMwMDaowQwAzYe42dmbz2F+aG/we5vK359WyQGzZnxgXZxniKT7+S39yQu9/yvluizSEhzsnj32lLqUsPBQLyHB5o30yDdSQPtDCwP6rCAv+CtjbPOr7hL/Ah/oOTmQFCGjBTrA1IWg1J50lh2GWbBqBGSEj9r1nxsK5dSv+/uOfWEGXLIy1GafaMY9jfb8ZH6SmllTFWKdQmqtSbERqkezkNWmaIKk/6G81jak9trI+ridXBhvv7twRpnvbO4WjlcHa9v5oNK1FwWI0UBAhgEubFz7+xHOXNi68dv3G17713en+GBVJUaNBUkpWFDzwXmJqQkp11KAgBpqYcTAYoFl9UIUmABIhkzMJ0u+X+/v7JRd9V0qM02kFSQG0KHzBHEJDgAWxmEYRJEJAMuj3etPJiIgKz95R0tjrFb1er/Dl5nD1Cy98/Oc+/OmnLl3ts/fECpYk3p3s/MUPX/5fvv2X17bv4mAA6hyqhAABAABJREFURCkJkPmCFTvFOap6j45FwYBi1VSzysyoLFREVVHRpHP7zhVaFJNl86ZsLGoS216p+xDbqg+Y6uCKIs1kPltnXQhqJ7Cad0l2nL7XIdFzdeRhX5fWrwio5UMvLxjNVA2ZJaVybS2oWqiPtD5oBkSWEuSVhqElIe9U1RWOgrOk4AgS3bl2/clPf3Ln5m0JAoggAmC+LJq6VouAMAt6EJre5OCJK0/d2RlZlNSEaozbd3dvnN/aqUfnynWpqp/8+MevXrr87u0b+NBBW8x+2Ovt15WJIkpetE+rRhzjRvErv/J3f+z5F37/lT/+4Ve/37yyvV4Die038SCj/klUtRG5ffcusnfMrQPEXA7RFeZFol9H56TsexrT0fUv4l/T5vS/zg/Gi2cX1jYLR3tb/onLv8GT83iXIk0WhBpE5NZQA5cpNGZ22FMo2+0uZbcvh8UvZ/a2T3Us/B0JltPk56L81p5hHjpvtuwsZPPOolPntv+WOi8gokVGAlDeT7Za3yVvoozzMnUR73OOcJeqnf+kexZkhq7ZJwLJmGyOAWAydkCIzMiETMjIjOSIGJ1z5BwXfkDl5y596Lef+SmPVmO8G0fT1Hjnt8Jku6n3Yz1qmjpFEQHCUV3PJCZVUJk2cRoa9ryfmqkkH+UXrz4vSTz2/ujNV/aq2cZgdW2wdntrZ1w3yUxSg5ZQ4oW1lR977unLZ8/s7oz+45/95a3b92IVIBkGs6Ss1mMuEQaEoDSZNnEcLQpEcQ6HGxtl2YuzajaeWgQglz9BZnTOXbiwUY3HpS8ms6quA5oV7Dw7MAwpMULBbApRBNAR4qDwm8OhmiFi4b1zzIUvS1/2Su/8hx95+v/2a7/9W5/4wmPrZwfsCiQGcIAe6Wxv9ccefebzL37y4vrZvfFo1EzRc561kADRyqLo9/vsOIagIVkSxwRE4D0wdyZNlHcy3rscuoutUVy2gqLcVOI8Qdygje/JF6VZUZQaEyADERqhZqfYlrWJSF30dJdqmG8gwIWNrCF2QUIElOO0oc1xp3bXpAimrYN9K3vPRAIykWIwkDrYwpUWyQDUTFvxf5f90Voyqaof9NK0ImZEnO2NRI0EmoMxogGYigAieRYRVTPmJqZzqyuefVDar6Y975i5WOkJ6eOPXUbmAtz6cHgwm37z5e9lK1wEwy4lx2BRk4Hyd4nsuCz7dWiiRgBwhEhGREZkff+Jn/nsb/zKr/7RrW9998vfOPjWtd5YoREV3K9CE83UIAkkNTXIfhhqJoKW0dkuF7A7vnFueqCteZ6qzjMA5i7gy79f4k9aF9Sw8Cw4wb1nOffwJBIhIC77s+GSaSbOJeB21NZ++RnbF9HuIdrktcN6qEtnjvjsv0/xOq0AHJd3dTkZywf7EvhEsDA+OV49Fo49x20n3s/3H05+HFjasx3JFciBGV2RgKXA9857hWAe7Y6nJAHQ0nvY2UEbdubxuBCItc5i+S7GrjAQIwPkE4fb9weJwCEyQj5/CImZmda5/y8/8gvPr1wMFibWbMexoAZI98NkN8wmsZnFIEkKxMrSJNZZ7Dmtm2loDCkhHITG6uaXnv3YE37Ve39tuv/9e9dX+mtg7vr9raqOgCgWLDRrK72PPPPkU5cuv/bGm/sH4+3dg52tPUgKIVISAipLv1IWJinVyZyfNDHWAarGOVw9t9Eb9MKknuwdSBMQ2ZZqPDMN+uW5i5s337lTB0tqDqFHOdsQkwoxFM6DmqjkPTshOsc5tImdIwZfOFeyL0rP7iOXnvx//IPf+9iFx8gWk+98EDYzE13xvZceffJzH/7YSjG4s333oBr3h8PhYNhzzpKGEFIMJsLEjsk5R46kDR8EZMy+fEUbc25tOhhSS85CBswr2OwOh+hcR8vvjG9iRObcAtHxSf9YllwXgdvudXERApOXkPMoifbgXkwF1rpE40K1iKioMYIBuTZgYO6XeFwu1Okfzcyo9KCa2ZOgML23U6ytxKqaMxcVgTwTohkQu6Ra+nK9X/bL3q3dETCTI98vqeS1s+vrq0MWCk3zyMVL/+nLfx5SBLP8Fll2gGidJtosbUAj59BREomSuthazvtQ9fDkJ57/nX/2T74zfuvPv/q1nT9/0+0ESBBFZo1WUXLMHCQ9BLVYVsId5XMYLqH/eBKV/CHQDVzKbfgRIJHDf7EIEjxyBh63ZDscuYLzL8ClDIBDbqB05dwHm14OHX96OMjlcBU6ReedK9dhDzw6VvfgxALwAbJ/TykAyxm/i0c7Ys4MrR1bywjINnBdAQADZF4c9IhHPiykReufTYM7LllrLNr6xM0LBhEyAecotkwABWBEQvNkHrMxS7b/JIc9pE+fffpffOgLJcLMmpHVe3HKzPthttVMRrGpJDYpiSqDjTTVMala1YQmaTBh7/erqq6rTz76+NPrZ+7t7l7cPPOVO2/txSgJbt64H0NkVE2x5/D5xx979Py5e7fvvvLt1w+2Dy5dvlRNZuOdETQJTAf9wXBlNcYQUwAzSZYYUx1IZLgxGK6tNePZZGs/TkPe3VmGyNUQoOj3UDRUs5X1wd7WgXfUy8p7ac0KCKDMDJPWNtEImdooN/DOsSN2xI6LwvmyvLy6+X//jd/9yLlHNZMp8ZgmY171TVaL3qcf/9CnnnmxlhBSaOo61kFF8haYKNOukJiRSQCYOTvBOmRuO8L24bQj7LeXFCMSIZIpoHOAZGI5UgaJGBmIwDMsOIhmAMhty0DtUZxLjkPqcqBgYUeKy8DzvCJ0pkJdxdAj8zFqF7KSLfYZc2RUu6zKaqdDXBFqk6PMAKG3uuK8j9OKiAzRFExTb7UfJlNAnnfrWduVW5WmiWfWe6O6HjUqwL7wyOYHzjy8cPXqtK5NYH1t7d2bN995910gDwigioSq2vlltVAbOmLHmhf6bSwPMpKBaAGXXnz69/77f/G23Pqjr/zF7T97zd+tekAqEpLNoqkYqhbMmjRD4G22j3aYbh7VtN1wouUAHmovJDie03uiauoQ5b2rxvZXLQBLU0J3HB6eJPDQj9M2DW0mzfECYFfOzk9A/MAFwI5KqA516HaaPOpBFFd8kPEcPvigf5gCMEdpljCvzuit64eyNdj8NbSQ0dz7vTXzOXkOmLdOc/c5PGwcPZ8AqPMQJe7wHwQmyMXAMxbOiNCRY+eYvfOFc8y2hsU/f/4LH914LFozhXonTmYaFPFuPd5tZnVKVUpRNIk0EmdJY7IQpYpSpUhMo2YmMXz0macmewer3JtgWhmWX7v59v54du/GXRVDUy969fKFpy5dvn/77g9ffW3/3h6IA7ArF8/ub+/MDiYE1Bv0nCsm45mqSUgmOacDGbDXK6UO43s7aRoy0wTNQNXMUME577wP0yrNmlSnC4+cryZTiyJqKWWXNEZU7yg7cyGCmilYdhAjRGLnPDFTdkJ1ZeGZ/+lP/9ovvfCZ9q5uY8tPb6nMEPDcyvpPPv+xcysb93e2x80su30TI+Y5jAAZvPcIaKLQLnWzs3L76ArWAgPYxQFSCw8jOWh9YDCnvCF5IDIFVENHJgtx7wljO1FHlO7uW8qRXoqHSAgISy1/G/JuhkT5jZvDCC3xoOM3mEkWcLWu16p4WHkwNzREQjfsa4gpJkvWeR6ihNBfXzEViQk6y2RmMiAVIyYlFICN9cGolllS3ysAjQuupX7+ySdmsRkWvSrWl9bO/eFf/iWw645RbA/oXNoQyBfoSbM36lKvZqbmZP2ZR37nX/7v9ofhD7/2Z3f+/E26MR0QmqUo2ojFHPOiRoBtlstcoDqP+jos58nn1nwYAXwYQr6d8DUfiId4agFYwNdoh5fM+PCZ7KcXALh0JjtwHUHP8VA2wLJ77dEC0GJRdixUDLvy3ZZQ63IFltMFsFuvWveES1DMMs4OyzCLHLWkxmOG1Yf+fOkARpwf84c885YMuNtCOkcF260sdbkCuPBJXYA/87vFzW1GO0/zrPzv2OHt3UWYoR5GYM4rBCACZmQPzMAMxOzZeSYCx84RssPS8dOrF3/vxZ/vM06t2rdmL8wQYZTq2/VkFJqQUhVjHepkNhWpo9QhNik1EhJqJKvD7BPPPf/m3Zs37t1/6eqT10f3y/7gT3748v4kQFSSeOXc2WeuPjYeHbz26pt7W/vWKIRMRbcnHrt099790Ih3XmJqqhoVLCQNoknKXs+zl0lV703TJGYbG1MFNRABUSYmV1gjqUnZex9MzpzbqCbNZNKAAbdJhYZojARmDhANkqRMIiJmdsxMjgCZiMmX3rviyXOX/9Uv/dN13wNbyr6dD6mdA+D/l7w/DbYsu84DsTXsc+69b8rMyszKrBEEQBTmmSAAkSApThJJiRIFkBIpUlLTsh1u2Wo57Ag5Qv3D0Q6Hh3BEh8OOaMk2g+4W1VKLJiWRlDgAJECQmOehMFUBVYWqysrpzXc6Z++1Pv/Y+9x77htyqEqQDPtFRUbVq5f33eGctdf61jf0jdZBIPcAfPf9D3/fG962NVy/cbA9jQ1LMLgKs7AzshGAMGUPvuJLmVXcmZxT5rUS30WMrDXmslsLxAIRDgHEsERZOBACPNtNCktJnSfvmu6CvXTesVImn8wv7azdu7QJL+0Li8Id7gxf8vaWTQggHSRcMi27kRRd2JgKLVYNIswSqoqV3cyalilICHAnQcZekOzcow9MtvfzbcIgFpWgniIzk8pkNrt8Yb1NPm4SVSJVKQRnL2xsbK4H1mlsXvXQd33iS1+6sXuTOLB067f8qoMws2rwovIiYicFaZ45bPjwhb/7D36pfvjc737sg1c++qQ/tXvWZcRqRHNL0VC01oC751tb8/juvtCPLRfvvCC+l3i4LhngBHP8413/8gfZuTC60YFBXR2nW7gYZDTYj4A9hV0GXtaf1ZkAZMWqBH1VOXFxdO7FDQlnDwMhzxVb6YHzRyMYF1ntJ54mfLSwrvj1H+u+udvoLIrySV38Kft0Psa5YT7283zy3ECn7Cp0ecDwIsOldwDI6mvkntf/Cvp0JAE4P3YV0CdnL+IkeRFc0+0DRFgWOy4lAYkU/EeVlDkoB5WgEkSF6xBCpaGSivhvvuJdf/nSayKaA8z30uwwNax0ZXpws53NLc2TTdvYemoszcxnbZrF2Ga1fIWmmb7tVa9+/Mq3H//W029/9esnTfPC5OAwpaeuvkDJL5zZfPTS/W3bPvH1J24+d9UTsjmesICSpPSK73rw6gs3YmsWW6REZogtJxsNBhvnzjDL/PpuPJiwM5NkAW6u/sKkVUVmPm/djXPfoCwq9SAAPJ222e04UwZCUDgCkQhHSxARVQkKttw2qLIGDlUYDgd1Vf3YW/7Sj736HVxi0/vX2AldT/+aAsHJN0L95kcfe+t3v6GN8fr+NphUlZhUVRbBNMyqisUInoMMwWABE7ic9NnRKfewReIkypJtltNCXCrMVGk2m+l2FMSqworF5YJVDllByfukn1yomFWKs38xMOgZlDCtdDcF4ebMOkZnDFao3sKMBSqCMBwAsCYyiHMeUVVTbEu/x2wpjrY2SCROZ5kXCQOEM7SlVTDzoHJxa7R9GBOrVgJyrRTqDz90/858vra+PqoGZPjkZz5DIfSKJhETBRFVzua42aBJiFSzcV04v/az/+AXHn3LK3/rk3/07Y99LX39+jBhyMzC82hNMk9YTlG8jEIsLqe0egAc78SxnK9OSkfBqarf3KtzDxDixZQht5E0HfcMOB3n6KCNziCnp6rlYprR7TjBfepw8bRiCitcmrsRIizlwsf8ee4iu/LYQpXpaPrucQ+NO3r8W9CzuNBuwbd0FlqczBnKkeyzWPx/FpHuJEstjLuDuEcoKvgsa7b06z6r3PJnwni3g+O8S1zGCQBkYHHyKgTJN3ng8zL60QdeXxEdeDtDOkhNIhw2zW7bTGI7TzaOcZISgLnZrLVZtDY5Zd2P2+sfevRL3/rW17dvjOrR2cHoGzeuPHH1yubw+tm1sxcvndvZ3fnGV745P5wSEbkI4CUXhANrUBZwGs+pSYgx27WvbayNzp21cXP43I1qbehzp6RlSgPcLITAg4G3bZq2JXaDC0rGJADPJmmwVhGMWFgU5HVVWWyEmFUaT9BCUneYCitRJSIqIagGIUZF/JrLLw+F8nJ3IsTl1cb23ecv/9O/8Q++77Vv+bUP/cevXPmW1qG1fHa6CCUGgyGcIlPMK1U3JjZSZXGGuSXP95N3Dm6FOgbALQM7WXDrIFIlg4p4akkrBmAGWmqAuU83zMVDdeEtg2O7t+UA2ymEeeFt5f2UC15hlDMtbTjd4SBhHVQkbG2bfWPQRSALU9jabA4ORdQFLNXe9RvnXvbIdO+gGBUJKJkEhTvMlPX6zsGDFzcHwcaxaRqVipp5unpte39yeLON91++fHWy/QNve/uv/ca/351POUMGVIIKWJAtkJSYgrgyWAkgSrxW/Y33vfcN3/Pm3/jcB575+OPxq1dHcwxFHJjG+dw8WT4N8wqPF6+x3IAdHISFO6aDiJTZF2GQsjiab1vGhIhekjCr7LzxopVMBbRA99GuusxKUOpcgJiXFMq7dQPl08Rif07EV777H5cTJMS3fBkd3+KkvyEdXrm8o5hOkgojm3lKZnYKqLcboG6gK41kIcBJUM4IOoozgTq/6dLLX3XmgRbNDPM50swSK1+fHM5S21qaxXbczht3dpunNDeLZsnainy9Gj5w8YFPPfG15w4O6mpYtXGodHO8N2vmF8+dPxs2v/G1bx7u7VF0akHKbARKTFSFUFVVms9g1kza+cHU4cw8rOoz951N7vvPXo3jhhKqwRAOMiciRxLR4foGksXDCTLEbM6sXKmIwNw9wjEfz+r1QWlIQGvra81srsQjrVoky++SG5FWyoE5s6KyU75KniEGl85ceHFSkmICIw4nFa5Ifvixt7zhke/+nc/88W998kPPHm4bETiKhnKEm7AImF2FhI0iGdyYDChcYU0pMSvMBQIDzACU/Cp0K6V854bg7qhUXLyNvPR5WIz2nTSXlrR0vv31f0fkdBCzQ0JwWNkBiIKcg4LImkjIMCyxCsyJGW5SDcoODMTKadqgjRvnz46v75AEysdYdj4HcRXa1OzNZmfP1ofbs7bRMNQ2Yf9w+sLOzqSWK7ODi6rrmxtvedMbPvixj6LS8uYIk7C75Xck1AoNkVOxrq7kx//6j7/nx97zrz//B1/+8OfiV68Np6YkMCSgNSSwm/WVO3wbxL7zBO1z0V9cMcKfSSm8/aG0Osz06E995pPS5Ytdr4qetnWBdy9WoKVzI9ZCumdZYQF1/GPug+m5yy7fF5YMSPVR/jzy9Bew/aety50BL+F7LCCtvKfjxbaEF4BOTvJi7gFnR2YOJqHydyEgUoF0KUfoLR0WCoDutXV/rsBEi89ftDyT7JdY3pmSJwzJ/bSUkFGVTrqpmQbKWQEQmCploUoDE3EgUgSRTZJf/O4fetPZhw4xG1PcjZOZt4ep2W4nB7E5TO00ttMYDSmZjWPTpmSpFcSX3X9+fX3tE9/4xrXxhMEPDtdfcenyfWfOfOrrXz+zddbn6ZlvPTMbz8WANrGBYmL3qq5DCD5tmr0Dm7eVyPmL91156tnBaP3chYshVAc398fbB944G5Ew1wOaJyQjQj2oRYPNos3mJEwu7JQbdzdzc7ixM4MZvn5+c7o3Y6LBaNjOW4athxpkbXJiYYcQVcoVqxBXVVBVZdagVVVpHc6un/npt/7QhfWtkli46suBzIbM2nkAwKrMpafVyjlZxOtV/ZZHX/W2V752Nptf2bkJoRA0aGAp8c35CMo2L5mQDcdi18Xo5juSpb1/dh7OihgVyQnAmf/uGQHurrHC7wZL9lLyFTlmSbeW0s1AiZiMyJ1syflHuQizvMZ7NMdjgXcg5lAchyRwCDD3mEossUhhrOaXSXA31crblF8Ka4jj8ZlHLo539sk7JlsVmAMJcWAnkIZz587c3J8haKhrGQ5kqLwZaGtwYzJ99QMPzJvpfWtbf/ypTyArGbptWUZeVYILSiivJ97Q7/nR7/+pn/nJD3zto5/9yKdnX7pe77s6hdx3gBoDnAlY8CCLt2A35RChfIe5IHudWnuF19JbEfMRLOekdEKGS8e+XcHQV1zRTjlWFuLc2/pHd6weXoQBoEDJK1nBpVzL8V/adZrM/dSXO/76DrhesNOf81cPefyOjSpL9kY/v76/gMqKHJaeoR4zk7LUIjXTpdG573/wNSAbe9u4TVILwu58PPc0jbGJbeMpwRmIMcbWDFHdXnHpkqn8yVe+dthaLVqLXN5cf/jcfTcnk9SmGnLj+esUHU0kA2Iit3pQi6g1sZ3OyXwxxcBx36X7CWH/ynY7mzOIVbptmHg0JNO6JmFvGre2xA4mIxcCe0w5ro+ljDYixdNYlDVUqY1wVKIiMp43nNNXiEKQPAwJM0OENeTcPuJqOFzb2BjUNfWSsO58Ku3fbl40vrl3kFff/8h/+b7/0bu+9KZ//eHfe+LG8zaCZxZ6TG1EyVUEszgbiMlzPLIRkaZkImopURCy0oJIUGIgwzx5XlD2NslCdcWytEg5jUOy8v2TAOqVnPI8bSxNylyW9xpbB4prZjaDiSwauS2KGtxLv5+dqtm9TTIckQi5u0Oqup0cSrIz95/dv7pDNChdcGmuXIRnTZzMGi6Yorm5QXZ2DzYevu/pq1fiY69xT6997JWXL1+6cv2aiDovU7TAZFJ2OM5Eo+qt3/+97/ubP/XJZ7/8sQ9/8vBL12V/Ts7IJRxojCxl5wwlAsxgzhkBK4ZDneXcQo2f7LbozQI/wqn89pWN8Hfc1QB+TypnuOOiL6v/8h0rlNxLB1v1Qrk9Xn/vnsSJuFs3Rnnp9I88N5ElrrpouKTE1BXrtyAAmOHZSYaMREhKAD1Y+uu6rLpUZWWqmALwzsuvvlhtNGgS0LolxiS2k9TOUmw9Rbd5jO6A2zQlwEJqX/PQI63RJ7721UnTDMAX1rbW1+ovPfmUGU0HNYm20xk3KSedwBBCNazWU9O0+4cwK7sLMwm6ce7scGtjvLvfjCN1tLSsQvLkLCTCXgWfNTDnHOTk5MkEzDn0JstckbIHWRgGATVtw6BqWFt0j0lEh9WgiSm5VCzKIEDBRUhBAJmDjGW4trZxblOGlSqFoD1q31GEFKsOUwWsPu4BtYRPISBnrwg/9cZ3vellr/73n/jQ+x//xGEzmac0n2UnpbZMmy2xgDkkSmCQOImwkCcTzaFvVCLgkiG5iBIcuQqyiDBKugsTk3TXFYiR3SV5yUXPrwWqxWMydeNuNlPL5CNRuBG0VH/4iswTfXqzL/5NBgNvCuTWv/KX5Vi6t9bcYtLRIE0nZICCq8HB9e1Xvvt1X/z9Ty10ayWugFiEk/nu/iQjWCAzpBTTbDzfqEJqm+d2dx49c7auw/e8+S2/9YH3Fywhvw+eRdYFFEXg177jLe/7m3/9C9e++uH3f2T/iy/ozjwkhztz5XBzitEWZyjghGxlZQtDbT7WZK8kl/QuoFt4/d8BIv8daGqPaga9N852v9eZTnIB6n+n//0XUc299889bcAzicH9zzhCszeFeDeN38nb4HQHz/OIUxyQm98uhkI7jiktdwf9s09FVHL2NW9Ugx984HVKPE5NZBvbzOA7adYgzWPTurdmyZJb8uTkQLTXPPBIpeETT3ztcDq9f23t7a94uRC++tSze4ezy2cv3rh6o4b4PK7VVU1MbmujwaiuZts785s71EYyd7cgeubCfWtntmB+5ekXmoOGErMxO9jg8xYpaRW0qrh1NBHRyEHJ0ERKSTQ3Yk4OVskUoHw1p8m8PZhhmtqDeT0apCYScu66N605MwHIoX0xkZOzOxvYwiCsn9uQWqfzaYxNUFWRHsefC9flJayUOvIIPLWPbJ39Rz/2M/+7n/ufff+r3r5ZD0ajQT2o6kFVDUJVh1ArK0vQUNVVPQhVrZWEWkMlWqvWFdeBqwpMrkIl+Yc7e1hiDSDkqOG82cj/4OTjKceROS/4PznSvadh7FuAHkV8F2MAnHPEmBCrErO1EUSQ48XR+2tnOADy2VzrikPIuYmiOj2ctLPZ2plNwI9uGvI9TZJ9CEIlGjjG2MzjRqgeOX/u6es3Ocje/OB73vhmrSurlIoJilCQzH2gIM72ure9+Rd/4We/OHnmjz7wkZuffJpuTi9vbdYqAME9ObfZ6SHfm+5k2YqKmEQyb8mlENNf1MXBt96w8OnGB98p1OSlghYhO/53eHqu79rztZde0b+TSm7LJyV6es+eb4DstOTE2sMoybl7Unyc+WNExFCiEsEheb14LP/LF2f7AhI43tF3Zvv5ZfpChkMdU6iQu7sU7Q7oBeeoRiYrNhIiXZZxiQjzPLJ2drll4mcvZjJlpIaXHYAIM4MdOQOQCQoRF/agqlKJhEfWL77xvoeBeOgTBEvBZvNmv51OUpy5T5p2Po9IrsTT2DbN7OLm5nA0/NMvf3k2nb31kZc9eP/9f/r5r1zdOTDhYTVYH60dbu+P6sraVKmEOugatdP5ZHuPkxOxWwzVYLC5JsSz7f121tb3n7cwoyYSGxwkooMh1ZVHo8ZSaqo1IUfhXoA01BzUm+jm2cgd2Ws3KwO4JK8y83TcrN236W1TBx1Ug1lsXblSQUpCzosdFVxDVa8NdBjaFBU+WBuIhKqudKHN7sn1ChHH7djmfmlc2B/n0cu/s8WDMZEbE7/5wZc99jO/9MGvvPbXP/L7T157lguTmEU0qMfGEllwTsTOZmZBgjgsuhkMgCoTYGnRSYPJ3CUok7IiQ0UOhrtkhwNhcusmAC18dli2ECFD9oXPoVrEGVkDykVFkqcuIqaQCW/wlP2FACchVmFVwBATq3BQToRVc05fFDMjES/lPUabzAbr6/O9PXYnZtbqqc99qx6tEea5Hi+YFsXe3I2F4LG11m2KNKgbbWbtKy9efvyZK8qP7R7uP/TAxfMXL1/f3wHFfqCtqxHsVW9+08/98i986eBbH/j9P775yaf5MInp9u7Y3cESnT25uRMWCeAO2ELlW56LLEz2ivI6+2HcSb8PWsakLHnvp/2tTtkNON3BJJG5hDnNWLow0MymOGGVsHK6l+rX9fWnOI/2qmjJnea7gIDuiE3RQ1QX8i7qB6rcAsv8i7xCwJGukFeYvjlv1h2sfMJfW0085dXv5DSifiw4r2SEIxPeudKK5B2XXn0+bM7SeOZROSSinXYWk8+SHc6badtEN4BaT5NmXgseunj+s08+OZk373n968npjz7x2Z1x406INlobJPPZ4XTz8v3bN/dt1jxy9nwzj9PDw9ywaZCNcxfJebZ/0E5m5CCnQRVs2lBKrBUzI1/cLchhlijD2x7Jkg4qoopas2mEpfL5iMANBhGiIHAjy1RStE27xoBbJXVmkbCqWU4ycWKoKliqYVWFylLCjKpBqKtaRXMWpL5Y0BV8R58+CAQbMf/k69/5tpc99hsf+8Pf/eLHrx/uKSfmueYOgYmcmcmd1QRmyRxZJxwUyciJVAAjJtEsM0sg5qDwRFLCDkHkOQpNGSzIRMx82mSuDmc6cpU9h9G30uzC3VfDwXvQZaZb1YFCIDc3J5jkMLLEC9/HW72d7qySppN6a0NE3Hy0eSbFdj4eDze2qqoyS0RghrN7KZCeUuSgRNSm1qKGqoqp3d7ZefTBh3b292ZNjGRhFF736seuf+pjFKpFbHbOLXnNW9/69//+3/v0+Mk//sAf3/zEU7Lv6kqwZJa3U2buKZE7lYRJuNkxQPBYCwhn/gvh3On3uije8QRwj1B1YHVZvvy+0W0TgIHbMthWH/9Y9T/if3tnON1tfkaOLnuKb2iP31kCXvquv73XwcRA8ZPNae9lzF/s6nLjD/RXwcUREQv+MQflNYT3XHwsEMbUtrCAcBDbvbaduY3bdpKy+Y8BPm3m7Paqhx958pmnJvu7P/6GNz+7s/OxL3+1SeQtwYlSc9/l++cxwWzEIR3Oyena1WvzeQwSjOPGuTP1aDjdP5zuHJJ14KkhOMfU6qCGOYgoRWvbfBjkTsdjDKI0EI8J0RCdWCQEIoe5p9ynZm9ignkmqDA8zibmW4OqBtM8JZBaSiIC96yOqAY1C6VkDKpqCTnEhLNz9uIWBo4lC56I/oOPdlV5H2DLJo+OPwizAiC2Sxvn/tGPve/7Xvu2X/3D3/rMt75ajXgqcxcKVfBkapYaS9QmhwohCDGRkQAOMDJtx5yYzEkCMZMGNKmsVWE5+AFS/KcKG92z45xAwMRkixE6ZZYdkS5U0ChSgOWoka3piJ1roXoIYaR2wZ7rrlWXqoKnE4SW1BHqibIDNrmlyXRwZmu2t99M5joIBLE2DTbXJnsHhDysc69pdnemKoiIgsUsNnT9+nbFHLR6bmf3gY3RQZq+9Q1v/NPHP+dKSAlmICLE17z1Lf/gl37xc3vf+qMPfHD3k0/qnnEid8vevshWzskzQZSIvAjuel1orj89H/xixLckaS3ySHD7SnUn1YMFcBybPm+/fexUSks5wmqtKxtH6uErfKuu/3gV7U88L2Wjy8cRsg62Wdh5yUsgst758uDPiirUuyPAq2Sek57acmLozgnIkdSybpBYaD87+yBWEdGFnPmBzXOvOvdQg3TDJlCaWHNzejj1dNA2k9ROY2w9JbPpfD6bTR+5/+K13d3D/fEbH3hYm+bzj3+1jRQnLVrjmKhtH710CYQgwu4+ayXF6cGUWh9IuHj//d62208/P72xz9HIOhWl0GgwGI1G3kQ3Q0wAcVUTZ5WCK5GGGiRxPLdppOQqQUJAMiSjZe42AYSY2LNMPzHZoJIQpBrVMUYrkYxwt1CFwfow1HWKydqoxCKS7+bCR87qYcBfrAgHi9CF293U5mZuBHICgd7y8Cv+q1/4z/+nP/IzD26eG9bV+vpoOBpVdS0iJBBlrVUCa5BQVaqilWqlHISDUFAKgkooCCm7CqnimCVw3gSwqkj2BBesmDAugVms2rDw0fuus1qpAg2GBMK8Icv76Rw4UVKpAedKiyEV3+KOBTHFyZiHI2G16TwlF9bp/pjX6+yzJkJM7jHCzC2ZJWJn5cAMi2TR2nhze298eHBh68wXvvWtwdpgFmevfNnDW+fOkgoHoVqpoje843v+s1/6pc/ufv0DH/ij3U8/zbuRUy7EZV3nZm6WrdxOqlFC6P4ptg4n16XM5f1zGwF6xeTP8kmE1TPNj/15MmC1fHOLK46DpaDm3f6AS6avEGUPbucl1g8sjd50BcNxPvnU6iX0ovfzznwUBWJe7hiIiDOiSsX79bT8THSnIncJwwvnyeXPyOL1ZY2i5MIB6Z5A5m+zkvrSLmIRD5SNv00QnIjLaaCsAg65m0W+ySXHMyk4ICgRv+7Cy9fDcIzZzfnexmg4tnZ3ejhP7dziODZNas2Sm0/n7YUzZ9oYt6/fuLR57uru+IXd8Xgc3UQTYT5zdw30ivOXXpgfDDc35gdjm02JaW19YzgYtAfTm08/b+YMdBbzXS9pnppk1qJJxFQNBzIcJrjPU1Cl0RCTue3PyJzaJFVgUjjcInlxnKFOqQh3uGX8WlVHawMNwk2qN4ezyZwhDNPAa6MhWfRZC/YQKg0iYAFVrEE1BBVZnJFsJ7VajOVW2DIwwicz2frdE5Zem17ABF6anSQYwUgCEW1W9S/9wF/93le//r/70H/8k6984cBnNKwMqaLKhSWlxMwCSyQEFRKCkbsKTMhBIsgGyyykwgQAbCUDI69bmZmh5coFlNgKJ6CPDmfeMIpyp8h7xclyYi4RSIlZYOZt0/GSuu1I3tWVgGHmTBt1dOwpIyYOgXKeciZbshAc5mjaem19frhPTiD35DZtwjDEphmMNttpY+ZFSg6QEgfxlFgV7Mn48GC+u32wtT74yrefjUBMTbVBjzzy0P4TUwpMlN78prf84vt+7ot7T37wgx/d/uwzvNtwErgzSJyZKCWDd2tn4TLidXWmaIby3QcCh6VXT18Ytfjcj/qh9meCfuDVki+ElSXSIrPXCSFvYfrssqOVql+LFpli/ai2o4FAOUixcOH6S/3bUk9XrvCeXcodTgCyenL66lv3HYPg2U/+5y4HlLsDuXCnnePytGL0aNekOSnw9N/qvEopOGpYVx4/t6UmIiTfc+7lFfPM2klsQLQ7PTyITQRmbdvEmMxT8rZpz6yNzgwGL7xw7cxo/YXtg6ev700hsXFvks8aTr6+vr42GK5J/bUnvwVij2l9ONrcPEOt7Tx75eDmjreJYgIc7tnIgGKipkWTbNbYrGGn4frG2saGt5HaNFhbY6jtTq0xMpCDQ02knszNyDyP6NTx1WAGS9mKi9mI0MaYWpsezMJoaExU6WBzbTgctNNpnM8DUWAtzVuu+D3FJTNXVVWFwC8B5b8VMgt3GOCA9Ttuh+WFh3t69aVH/tnf/h//s5/95dfc/7A6QghhVNXDuqpDqFTrKgxUa5UgElgr1SpIpTnhp7gBEkglb5NyV5D5OdmCsFNTZrzMczQAJCs0j3IfFiwUL2FKQLHQETe77TUNA3EeswD3wsYR6TnrSdf2BWJu9g90a4tY2Jw1MFE7ncuwJrjySjub9R/u0WEPPHB/VQczTKfxxs6OEE3n85uH462tjXGcvu6Vr9BhZUN96zve9os/+7Nf3H3yD97/Rzc++xRvN5wW3RlRV/05B6Us2/xT0GCmv7CZg/0yfRskh++xzOBFLIGx2H3Ssh9+SVPLSf4/Al5ZjZxgdS38Ut7okzcBJ8ViYHUfwLK8BJdbgcUUJeq9t6mAp6I5GzZHWDAzqZKwk2chKaS4qRILZCURAcDZsP6GCw8TbLsdzy1G9704m1lsWadtapO3rcFsvaoubaw9/exza9Xg6s7hzsF8OBy0szZNGmJVUFBtx9NKiJSuX92u1+tqc13C4ODatreJHKWFEWHL/mbis5bcKTlFayfTsDEI60ObzcezebWxwfN5u72fER4QyWDEGlJss2RsmamUnafcCKkg7lntYdEgzkQsPp6tPXDf+n0bItocTBFjLayEMNCshxWWzN7xQhVGXdXD0VBV/RQ+LoAc/JvN2Ra+yrzSQ8iJ9AR4ZueDCMJL9rRktYc7Ou9aZ6qZ/8ob3vHWl7/63/zx7//6R95/c37otYgK2lYSUoftOBMlZhAlIxbkOEV2xMRBAZAl4gBK2eCTs3pZmEwAytEvnYunFlZ9GXSlQ3GItOs7lVi02/SejFP37monh2oAwDmGwXxhc5Jfr0gArHMYA5i8mbOlsL6emkaHAUgpJglDrkKKCebUeVtpkDAYGjupEjk52AHDdDbXtonmz9/cfuVr7r+yc/iyy5eqUf2aVz/2sz/xU5+5+viHPviR6194inYbIWV2IxcRAswMOecoCyBy2oHw0oS/I73faguYR1O7k57Sj04Axw0liiOQH32H75EmoOxTM61mhfnzHT8AeNVc0DuAxe8hI/WWEH/G8jpy6h0NAXiRPeDd/DCWbqZS2Bf5puQOZ+B8IzsYFLQP9/chP6z+8myU4fmqNvuuM/dfHGw1FG80hyCK5PupicC4mc9SnKeU3DaDXlxfe/bZq2fWttxoPNsbBG2bZmc8ESMdBottM54SsHXhrMFD0IrDlS8/0WxP8m42e8lmGoq4WYxubQYfhAhC1XAgxHFvXwejen0t7R/G6ZxEyV1CCKOBE1mTqMe87XJTkb3hiAhSLtyuqRVPEWvV6L619TPr45s7kxs7BA7CBOIgWdXDwtl63x0aNFTVaDRk5rZpTPn0W9bv4NNfXd+vUkiPcDSoBGqX8uGwAmc6Jfj9o83/+U/+7A+88e2/8v7f/MhXPz8LLEFScm4SceqqU/Ls3gwnZneBwZwp24WSw5yqwCmfxorMIxJwJvvAF5QeYYEIbGkgUCLKwBKEVBGjp3iHFmVZTwAHshscCamAUEycqK8zQPGhgxJRnExH5+87fP5Kjn8lgkTTKou6nUVIWOrK3BHbsw9cOByPDw4mUhf3/5hsOp+7yPbBIbkHoYujtZ9657vf/u63fvza1/7kjz6y/cWncdAIBD2vmpxuvfrKvAtRyFz0/5/8wj0fYsJxcL/TjNnJu1b0D4MFK9Zz/9gFgXEvYqG7gRd80OJckQmQRl00dg8ecQgt8y4Knbv/4uVWdb1E15svB9fyupiW6Zvo51Euf1txAgAREnG3Ciu7AWY64tXqC+/Ghdm3cNFkAiIqYmwsSkFytoaXzQWDmLXLjCwYRw5+DF06qroKGb1l6+VrOrgZ96+liRMA3p9NW/g4zudubWrWKnnkzH3PP/c8MR9MZvuHsxCGOzt7RKiIQyVpPHaLZETsly9coEbG23s2GsXDWSEYmgmySSLQRHenmC8Aq4bDerA22z2Y7O0zoxoOAZ7d3OOc7yUSRkNRiU3rFIqjRfFDzos5J+8swZnYuhVOPhwcYRBe9dbXP/vEN6994+k4bclYSEVISzdnTiLuAmF40GowqkW5mTcJPtShAsh5zPnCWEr13Tm7FQDUuT4d65u4LAaO9lm+bCHE0ftbSIs5oFucOTLtwV2I3/LIK/5P/9k/ef8XPvEvP/Q7X7vybdZc8JmFTJwYngx572rCTprbaQNV6i5KFQGukQGQetdIZBUVFnHwzEXgROJwcc+yE2LRoG7wpuncAnjlRHNbmp0JCkgEAnm5OFnYWCQAgKfyN5lHG2vtLCJFIQF38gziNJ9unH2ErzJSZCUkbw+nXKunvBMUFkE0Ylk/ux6C5vvC3DiUWbiJ7sw7s4klq13Orq3/zHt+4Nef/NSHPv7R3S88RYdJZEDubsZgZrYYyZ3N2bu5ORtac8b2feXMW9HBOTGoHB7Lo16yResiZyZrbBeHKktPV4hlRy9HJIc4qWfPH4EQeTFxupPe9ZQ9AXr7Tnbpla47bb4zjtJVZ9x6ArjD9YB3G1df9FJ8R202bvfi+f/fDm8WZpE+uciZ1nT4PRdeLuTX4sF2nAy1apNPrZ2n2CZv3YLIK++/9NzTV6bT6GbM4iTXb+7NZvOL57bS/rjd26cc16VaDwf3X7p4df9G3J+u1cPs8wMnVREnn83dic3hRmbMMtjakBCmuweYz9ZGF+vhYPvqTWSgWrheG+holJo8W7BUVXEedifPbUEm8vcXaMRdyiBrcMbm/fdd//bzB1durN13djAaNNNGmYjEkpMQB9HMhxGuBnUI2s7nahKqSiuFOcx6ruh89zsdnPIdPnGB1p8DVJf3iOXx3NkZQ67/xlu+752vfN2/+pPf+81PfPAGxhIqZYmSiODMkJyhnj1emcSJIUGTGxncE0gY7JZ7LFvY0RbANO+BSYicRdjgDCGWuiJmmzdI5ZC4bfuPk5clC1ph2WoCiG3r3iV15S6JQKzmKVnUUW3zqYaqbFdF8nFIwq5MyaTmelDv3dzmqp7PZsMz65ySqhBZmxKFej+mncPDh88+qMPBU9vXP/mRz+5+6ds0TiIhTz7kWU9OlHMm6BiDHwWNxq2Igovix3wXtekW/Pw/Jx3ByiHx4kvl3ewATmDie3+pfIclO/tXML8YHB+n8XBP+X7B6PsNgXchCURHvdSPo4RHeOX926nPeAKXJKNln7jUBgsrTlQVZOHPwk9UBJy10aHow5iI+fLozKvOXZzZ5FrabxQCn3tK5jGlBEcze+XFS88+d2N7d7zG4Wy9+cLe3o3tfUSj2FoTJ9u7FJ2E6sGwXlubT8Ye253DXUqWmpaSMYLAuU0WE6VUWnPzUNccJB1MU0r1oN66fIHhAkdrpKJ1XW2MPPl8+4BZlNTdKRlpAHL8nlGGa8sMmF1Z8ruGUFc6rD0atXMo33zuBZI6zWK9McqyiBQjBEHVjUylHlRahZiSedQQRESVxIgcbu4dzZTRT1hkYUXHn3EcbdP6XkD9Eu99RaWjR/rI3++ZiFkhi5WY644t6tQGkcubZ/+XP/nz73nd2/6b3//Nj3/jcRsNWJjgiQEhJnYjgCMnSAbFIZUmsiwp5Bwgw06kYCtBLbowHFUvnFSXSqSqYGZNhBELcShUmf4zZ+k7zWUIK+fWy/Ei5jnoEk7uOQ0uzVvRSqrKY1b2BGeSIOQ2u3o1rNepmcBJVUGQuqamhTIHyd4nzj7aGB5OJq0lcTV3Yq9qZnKDuZLUMtzc4M3BF1749nnd2v/mNZpzCEO4Wxspf8TuMM/LiWxGJSBfsHc6pcXiNdyikV3xjAVeTLd56nZBbtXf3jFn/4TfJT32EXDiLue0lqWrft4rlrdhAcktOLMnNRDcj719CVSbTth1z1zn+Dv199Ff3t9mtMv7vOOPkPk2cIfnxaP0F/2c7FXnLp8dbEy8PfAmsrfi+940nuYeUzN99Oy5ne2Dnd2DisVa/8aVF17Y2UvRrTE0nqYzayMBaxsb65tb8729tH/AIjNrqWJrIoG5bdG0HltYdItkHqoQ1oZk1u7s22y+dfbMmbNbeze2965umxFLCOvrMhi0B7N4OC90xlyWUiRyyizP/lzc2xJpXdVnNnU0iIeTeDCp14bpcIImMXFqI5uJOyzlcHZzJ2WtAhyxjamN6O8zO/JAcjOcCvff60FyYYTVZb5kmIng+R8mhyezxqNT+t7vevV//Q//V//4p/7O5fUzVZDBWl0NK61U60oq4YBQqwbhSsCktWrgqqpYlFWpEgpMgSkIgiAoslls9tURkUFdn9nQUe3JUhORZXbLHMjj4kQWEVkmWvc7yNXF1PE3LiegiUCyhzQxyJMRwdJ09MAmV2JUZMmSifzKpEzmYFx46NKlhx+MsWURrSsNIoIwkEiWJN13dvgj3/v2Zr1+fPfZxubKuHjmDDGcyVJ3qhd7HyO3gvUdYccsksT6xr4nsweLuz3TrbU8d0kNpD+jh+lNNvd4CdzPtfGjv+yEjEjtN7S9Eb8fB7/E6wtxlpnYj6d6dT6gUh4jw5+80rh1f6vPt5WjvX+x0JDME+xxJDrVY8fkkb7/j/RW2ay9hAgQEQehk2LhmDoQf7n91yXWJkCJe5VOeZhN48PiZ0t4fLazRehW65JjA+pEbzn3MmG+6bMpmwnPgCtxf0LWxLQ1WofL1Zs7Cm7n8ebetDWLoBSTpUTRySHE5y7f72Z7z70gTORkzIfjCYHQOiLIXFVsDnLWahCGQ5s26WBKMQ7Whhv3n5+PJ9s3drw1H/DGxXP81FWfm3tbyEquaMsulEBsnoki3QcnnJeZAIe6Gg0AS5OZxyjmElhCNd3ZFxKCuydukzKZJWYlkaoeVMyI0Zk5MFjMRRyWw8+ZPTtXWCppqmxSaDFMJOyJOjJSt7ztfXra+3xLb79kfHcWBiAiF9AJ/o4wSkS553V25aJTQ5FwAW7Wsq2L/E9++K/95de95f/xB//u9z73MR+wVrXFyMaU3FMSVRVpY9IwcCN2UCjaGdFABqJEDFKmaOUSUg6jWlhsOk1NWxQbWPDBoSIOl5I9lnv5wjFb5FCCNNsodCSLBW0tEUFEWNmNuSzFGBBLnk2HKOfKCkPZiUfnt8brdZxZ9pRFSpxTCVS8aWVQgfnzH/kUWEOQoBRjqge1VPUNNA+fu/Qz7/6+mdgHv/nEI2sbFwiu6YGHL37rm086lLKdRDQywJwAYXbPAwF8WZ/KqEdZYUOn+zJL0VsuKhrzIhnCl7L8pfeOL6O6Vhbi2v1QRwbnLtG+QzYyt4JLoBrxUjBEJ5NZCn4gxweHJdZSGvijGoI+s5FXIqqOPw5OOwD8Xpxc9wIvc1/dvdy7c5Nv9TqPvmBe7hSxWviBZVzzLQYH0LEOg/vfZHAX3UBCvKD1ZUs1X9fhWy88BErX4nhi7cyiGSlbG9uKeWsw+tqTT8PJWr95OJsaVDjNW7dE5pRiVW0ML50f7x9Ot3fRJqiQJVEd7+xTkyQETgb31LasIqFSobh/6LO5hGrz8kWt6r1rOxYjg1WCMsfxlGZzaE3EFIQ8mz/mJ2wEIkuU3dnzh+0JRFJJtTYEU5o31jT5TXWhwcZaO56Uy9GMyWOTNKi5aSW1KqVIos4ZStJuYS7JXYGsivHexyJY+fRyinjfyPA4Ugg++TL3OwZXy9FSbA9A6MQyQLG7oxTYHrt8+X//S//oL7/le3/l937z8StP20A1pdREaigwWOAM4cAxISXlyiwCCbneVkIp83OUjSQEFrF5E2Misy5imBAX/lPuy4YMxZpwFTNf1L/s3bfSNi8Ahy7TdIUJuHr3MJHHFA9mg9Ewzg5JAjssGQg8rNwSlCnI7u6eketoyCoRpmGgwyrW/MAjj/7MD/zoU/Odzz115drBWObpzOb62JqXP/ToR/CxvCdBStkdg3CvqgGfHOZ+Cj+KicxeEpWT/wLYDb3kHcCdv1o5ObOXj+aRnoQXZeRO5PZrU4AW5vu3z8zkla3AbZflRAsjT+Jju1yQMDuvHmgO6raC3a0HhhOWZr/ZibajKudknkKdQrbxKhpkdRGDnxmsP3rmQkNxO05ZdJYwt2ZTNIDPb1186rkr88bV5Ob4YBbdAWujRUObKMZKZVTXN555fn44oeRMQuZkVGsdZ404qE3UJkptWBuKhjRt2tSyod5YH509k5pm/9p1SomEtB74pJnt7Cl/l5KmSDII9WAQDyYwJ/iCqwUzXrTPwsxcrY80aGyaFNtMas89qVbBzVLT5o0m3EXY2zQY1U4eiEv1J89zkrkFCBHFlJSCmZlbMHe3LmzhhI2RFynAyt2rzLTgY2YktL8POOYHYL2/fhzH6zovW7Z02ciD2d0BZyKHNe7C4a+96Z3veuz1v/Ynv/9v//T9Nw52ZcDGYjFxdGZOCWFYxblXLBxh2R09ORsgJFLLMFgzRzRvI4hZA2sgd09L0+YcclWGaVl6NEpQpNSXgzmd7K+VVTj5uKFsNy3d2gTOym6RJGQbRBIi+MGz18OwIiKtQwbBwmjw4Jte/dzjX6XiiWVUCQaSFCzKgbEW3v62t/ytH/7xrx6+8OFvfGM209ksXpnvf9f6gObNQxcv1/Ugtl4MfFCCBReiI16QcW/tyt5n4i8BA7/N2c5MHS/I77z0n3Q+MQv38m06vvXpv/fFLCNOzUrhbPO3+sj9PUSgUzfmcncH6p85BvZSJoBTlBwn/Rh6HVC/Q+wrgU94P44RRjN0hW4jSkvJYqGtkpDk4MjuYQ3fdebSZrV2M+3vp5nWVXKfN+1mPbh/fWtv2tzYPUiJDifz6Swld4uJPJGjCry+tj7e3t+9uddMZjnpgJjciABldqLBcOi7E3EPaxsOSwdTynZagR0Y7+7lzRuraBV83sLMCcPRWlA1iIDavQm5LWPHicCerQicnDSEoDKoENNsMgVDOmpvPul0VKfJnLPDsVAYBA5VE9vBxhDJSJHtaNA5igVVIfZkIeRcUSwA38Un6Uut1AnblpOpL71Pk3DKpHhHl61TZ+dbEBJhYamEQBRTIpAzPPn5wfC/+LH3/uBr3/rPf/fXP/y1z3M9iLGdz1uJjia6i9YqRIoEUnJmLTwhb1qHZ0IBBWEmMocvmIhcNhNl9CyryExpllBZbPsJFsemaz/y2sHEgIgig0JLseYSlc2MNRaJk4bXhxSUNLAzpVRtbe4+fxXRoZKTWaVWCuJkVJlsyTt/4O1/9fu+/0vbT330yW9e3Z4OdH1yMNZats9NnQePnn9ofTTaHe+yLc/c4pF2+6C0O/28Tv2bOeD53iH//FLZOt/BCSBbi3DvnOQ7dHeQbLHBJFXlyU+eA7zPQ/Bbke/6N2GZA047YXz5FI6h/9kZY3UK8V6dXWnRiTNH3BkFP2AV6lx1jz5LCUROkjU9mkNUF95BOTspJxxS1q0wAOOgyAnEWd+p7JlILgRRUmZhSA5hziuKrBdjMXnthZcNeHi1fS4JzaxpU9O0bas6qAfPPPXtlKRtfTKP5oAjWRKLawNdH6zvvnAjNbGSgGiUOma0O8HrSuthaPb314drtj6K87knI0vuxgwYV1vr7XRO8GpQEyhNG0RjEiNvPXFQNvI2uUeCCwkxWEXATupGTFW9tuaq1M7bgzFAuRYSTNzcmAhhbeiteUxMxKphUBHD2pYJSBY4UNYQQVwyzUbMjSV3gM4whzoB5Jk825HdhZeK/+5Dt0UUcLkqzCMRqeiyo/flPqDXAC1MsfJuzG7JyluWRRd2JCUl8iAiIpUEcwchWWsWKw1vevgV/+df/ie//9mP/9qHfuep3Re8Fpu1rnAikoqih7oOFWAJyWJCalqYizKpEjNbZvRnCBEchEsQFhcLf89qBmMmCQFunWkowZ2Y+vSm8qdmBKvgm5z/JSilRFoRO7lBmDSQW26iM/FSOABSr23EgzmBOAQJTHV1eP0mSWBlDhUHpUqdEg1ULwx//K/9yNve+tqPfvuL3/jmzas3x0YhwdrJfFLxzd2J6BrO1Q8/+ODu1RuALD8XdJavcHBWePeM6HnVUyC3Jk4retUF7C4LAcFifbx4IHAQuPFLKtj9vZF3no+MQm8BsXcePrdnFt2Od8QnzgE4wlo8qfaGLrt8pfre8Rnaga2WTjDYcpzAFPrOfTHuNrEyu8fiLj/UUg5y9V95abzsq3KPX/Yx7J1qZOWsYiF2Ys1p153QrNPRsg9UXrf1gJE91+6byt5snCwZLITqmes3DiZNjNbEaOZuntoWqblva2MoevW57ThNaszJODnMKOMsDmKuhjWB2JgSpgdjIqgzgNGZTcDbadMczpEsDEeI0WZNSSuESV3Nm5aC+rQpfAzpQnXMjIi1qtfWdGPTDg7S4RhkZCQaiIGUHK2oaBXATEJpPCciriutxJrWQRJENFibVDV7RRNTVVXEbm6EnJBTVmQ4Gt9992yeXGw7e4ljM6/f3b3Qp4pm+2hkoKk4+gStUkrkZOSeWnEMVN/7jh9492Nv+H9/+D/9zqc+tIcDDULEqRGtSeDNrInu0c1zjlAQEEkInk9KWlRgWsrLu3mobB1V80xQBlpVMjs10RbSK7RSFtoiGQtlENjXL19op/OY2l6yIsDsZJjOWAgpgWjtwllLbZZx8CDwUFEJBUXFo4fO/fjf+qlHXvbAR778uaeeunrz2UkTQaFmqIJSTbs7B2ujjUObv+KRl33pk5892qBDl0uyO7p37zA7d1Gs7lXnr6ubwIUG9S9G/sDJO4BF78+4U/8K7o4XPlb6+fao1nEXoBVG0O2Q+sLFoBP0BLhT5+6ebcMqN/+EjWGBDqWTv2G5nedlMidLtyjIvhne1fe8bcsrASDnATIzsZIIpACGJS8Qsl6NXnHh0h5me6lJgsN507ZxbVAl4Lmb29NoyfPK0GLTBGsfvnTR2vT8czfZWUjIE1milMiQ+RhcBSLb298ZX7lm41lTgZOzkMOGG6Ots5vbz7/g0aWuw6Cy6dxTK1WgmJBstL4uQeY3dwOAlAiQvJUEgcEhjM5uEWtskh1O0nQmwuKkNczME4igdU0CTyZ1leZzDqwSWDU1DTrMQphTG0drw6ZJAlImmINMRYr6CQuYuxQBh5/2OQPmSIDld31RDQoOV9xg+MQGxYFOA2XHQ41O3wQwLURh5V4gh7OLKkkeLr1wfs0J1Dx45sz/5q//4g++9m3/4j/9D5975mtpOBCy1LbJwJp1cBWrcVQIUrJsFeUF6tFsj0twEpZsaCwkIGChbuViZlc6JGaRhVqld4XLkQYTICdUw1pMbNZASIZDsxSnU2Eh6bw8CLk5mO7tSQjORFXwQWgnM64CKcsg0KByIQzlvje+7Efe92Pg9JHPfezq17dvPL8vPACIQmtgDRVc9/YO77tvcuNw72X3Pyws3kmG8o0J8rsm0fPKJHe8Iz7hyikL55fMIGfpXHC7mua3PLeOsXRO3RD0PkHcWnPQx7yP/WhYpVH036870fOC+k6/px2tyxW4focXA3zXP47Oon4h/DkuZeDjaN4dbDnyOC2LdhUnjHMopFj3xTzR+a2and86f2ZtdDXuzawllmgtYGdHm09duTptPCVqY2rapm2nZzcG96+fv7l9uLO9L06UEmJkczZFSkTEohIEbeIUZwf70509Algl21OHKjBh54UXzJIOBsISDyfkYBEkI/NqMDD32Y29++67T5XJYsmvY+cqrJ89W62vNweT+eSQmYkrhjvz+qB+46se/vQXv85hwKqeGsQkVQVLZEYqRGzJcldU1VrleELiIGzEChJzB1hKchOy3opXru/+58Kr2yzvvgAqe1GcQmg+Fbl16se1nX6tOvfuUCwnjPzZCwOEDKlrUIFGS8kSO7vFSsP3f/frH/uH/+t/9aHf/fWPfOAF24UENnaBwVlJh6GZIjb5bQdXFVFCokK4yrSqLBVjEAiF6eglWgFgYQG72UpUwBH3Y5JC6OpIMkKUmkakmBWyo9k9JIfDKTFL6MqlU9vSoOJaMGtZtDkcQ4hVEBiBURFG+rK/9Mb3/I0ffOLGN3a/dvXm49t71w61GpJgfTQYDQfXtvdQDZLJTHU8mWxPD7/n8uVhVc+aSES9nHBfupDdRfU/9c49PfXgJVZ/6z2O0L0wbvvOTAByjMl4lIXKvbHIlxWqNM6douJIW93v7o8bYZdkI89FpPh3ux/bB8iiR8PRx+8mu4U7CvHRA4Y7KP+0yyJ3nhm2KaGcwEI30PkadXzPlccSZC1D1i7kU0SIyLU7mSU7vBvDhRWZJcIBMHignGGbiUz5Ny71fZxZ2+c3tyB0szkg1RYww2g0mkzjlZuHs8gxhTbOYzN/5NKlzUH9za8/PZ+2FcRnM29aaRO7kwZy4kpG57baw5lNWrEWs3ZztBbO1MkZlsLagJymB1P2xKriHCfjRa4PWJgFJGkyJ1I3Gq1Vu+2UQgDTcHNjcPaczePB89fdnYRBEI45qXDW+Oe+/JRDsmEDkpMIa+VxRgQ2mLWsoswsMgjqlrojWUKt2YEyj0MsRCKaRbAOBwQQFYcRjMlLQjQWthNO+bm7ln06eghnpx2RpZdD8c/MILMzCTTjzVm0shjpTtsECLLWL6dML51sA2ek2hJMiM1NSEQ0hCDwmFLryYG5p7Nr9f/iJ3/2R9/0jn/+e7/xh1/61LxtEtd53nJzqQInV2ZychcCmAHrBAfkUBbIYkvLyAlinY00dX/2SeIZpezm9U5HzVxQ9gxkOYmySA68JNJO4CFgJ5EsLstEoWprI9q+Ew2GA664mUWtA4bs6+H1P/Gut/7QOz77+OduPP7M4Vd3m4N27b6zTUwwO7u1XsN3m+gJiGqicTw9PDw4c/8rN9fXpvOdpWG/51qB8pzB3abHiXVh8d9jwTtx6E1jvmi9GLxcOvbsZ4pHWXZs70+HR/dDx09RX+V68uoc4MXKf1FDcDpYrb35jLTX7x/bBPAdm1xjaVHfp66cIAQ7zgo42RzxVimMvjJantg3vaQBy1cnlXu2WjhBqrs8XY4TQtETEmJB7T/tQdHt1fpnKrLiwYuyfXEqkadLZy+YYD/OXOiwmc1ie9/o7JNXnx+3aFpq5ik18eWPPqqOr335CY/OydwSmoi5ebQgjDYx8ebmmfawSTuHTMIqzHL28qXD3Wc9gVVs1lIyQcn9SrHh3hNmYphZyrHj0syarfNb5CkMR8NzW244vHbT50ky0wOKrr/OGYRtciJGdoFm0bqSjirDy3RlIiIzyxFCqmpwFun49Uu96hGNakqprqpbEHyKteWiFizybvnI9XkCI8iZeuxtvGjhJco5Vh6wq2POrCKqIbh7NGPieevC8bUPPvx/+eX/4rc//Sf/zX/6t9+48pwOa49CMVH0ahBg7snhhIyCdWgjFd0ZeEH2l4WH3HIHcEIbhBNYUcVyrjPBdhAJGMiBNhRKwPxym5rdo81SMyNBVsYBIlWFIfuFte997w8/8j2v+pNPfXz3i89OvnKTDr1aG23U683NayTBm7SzffDAaPjC/tTrMMWkmbd7B/tchfsvnL927Qax3iHBryQi39mn9BK4+cf9ygrjQHBLTOPUhvReMBtv+aJwCgcpvLgXX/JRyXtIYr7qZGG7Uu49WTCCTqGpLqYHkSOsvlW1sJ/8KQjfCim7431AzuMWZdzu0brzmzMBrrOnOva6OocRloAsD2ImFmYUj0zOsI9zVmkKmLK7L/L9dnl4JpIdplnjsUmxruvDyfjgcB6jNzHOm+bhC5faebz+/BVPRGZsjiYhpSx8Z+JqMDx/6eJ4e2d+MCYVCFhkOp0/89Qz7f6kDgNMm/KpObEwCl+oZEEVXTiydyLg2N/eGV3YWn/kAY822d7zNhFX2cqU889lGTCh0ny4wT0vF4WV6831djyW7OBCTsxwdxYxd+a6CvmtbJqmDkUkzSTkJV3NHczw4kXXSwjINhtYMUVxHPminn+DlkmgwOIL6BXe3+ncMVYJRz6uim9o2aMVD1rvzpVcblWFABhUoSKBBcpwT+6J3QxB5G997w+947vf8Cvv//f/7k8/sI+pi3gCmJEsSRKBt+xgRjaaEgFgJqKASVB3UBZkMGfif8l2Ewb1/VC1JAoU5h26dGACoyhdtNPLE2DOKqiUhZHycKhUSdlDj2RwfsPGiomlNqIK2KjWvuvCe37hr+Hy+h/+4Z82T1xrvnEd2w1LJY5rX/8WiYThaHIwnRxOtkQHBjdKTWvwaTufcXz4wQe+9Pkv0mBUmIqr9nZSDEmpRGj4ai+ABZaVqU1+Rzj7i2N4Zj3nKbmUgHeIQuEpd5fNydz81ed5l3uCUzYBq35Wpx4Ad6IExioqSidRfXCKr/o9JPyg+AWtHH/3fAI4glzJKo2HHCAVWlr1Htlz+NF+gbWHE2MJQ5VdGopxgXkd9OHR2ZZiYynB5k0z0Oq5vRvu8GgpxocefGC2P73x3LXKmI3QRp/NKSZKJiEwwvr6WhDee/65OGuJZW1tUNWDNs6h4JgotW5EcJLszAekQn7mxbTozlnNak7sWtehrtbOnrn2zWfb8XRFG5rvLk9ERuJMzi7JDBAUmMXCYA2AN20lvLAKYnCogltSZuogFCdwUAfMXYDMpV9w/tx9wbkiOpXHlVGMXJq7bXW5cop3dC9kdIXJ0/+zY7n1rrqXepG5Oy2X0q4sIsKiBIrwhJQiYmof3Nr83/7cP/wrb3n3//U//KtPPvE4RrUHiU0r0YVdSYAAcUpZJGcsQm6iSuaZd1j4rcJkOPnyzqlhx6wP8kXoC8iAGdkjoWJSllHFVcDcwmjQtvMFf4IZg7W6nbdzm/P6ABt64U2P/sgv/+2r091Pvf+P0lMH8Zs3sTcnI9J2vt1snTsrW+uHN/YwH9k0HuqUwRWLISVPbu1+O374gQdOjffqyjvuaEdzQtcsfhsk5nZ7hQ6tLf/y5wfk8+3Xqacp3kP2bOeCWh7z2Ck/bl3509xGFSQUYcmKXFzc5e3gYzOJrHbQ3t1yyw4kDwu952kE6bhJS88fKU8y30d8Kr0HDll+WlyIeaH3FnA3BStLRzPgDF90OF3fJJc9+8osZ2tluBMzgYuLUZYCaUkHy7AGiy4cJQDmkv+qnMUCeSCAMCDuzkzuQ6kf3jzTxGZqcU5pZjaQajZpatEhhc1zW4eT5oUr12oSmzfctD6ZUzIGcoK4I00Oxz6fpVnDKpcfvHBmfe3Kc9fa1CYQDqY0i1QzgckY5plYg1xbnUuKlkVmgiPU1ejsWSeKk7GniJSoLABBrDnptnBR2HNyeWwBFh5U5JazPNySjceBRM2JKSkLAPY2ehAmqc0Si4OEDBZNhB0EwI1EMsWfWZhViL10VYRiNpk/SloqsT2HgeU8AM+UFumuTSMiESWAe/7+i11oD+dEQU+RL4oVHbv3lKLSu83KJ+1GRBDFaidXoC1nd4coBHALyiIaoOZulAw0aWaVxHe/+rWv/8f/7Ff+4D/8v/7Tv9vDNAhrYImWyKInJ6cEIhPVvBthIuQoY5XsMMglvgvei01e7s+zeVyO1ZVFC8POvqxpQchsKe4W5lotNm3ywbl1DsJSzQ8PzdN4ZwIIDWtsVY/+0Nve876f/NLVb3ztE1/xb+ykp2/SwZyiExNMCBJnLdpEgKfkTfI1cosq4kytJfO420wevfQAq6JTzzMLYLwIIu+rVnGaK35f4bTUdqzuAPplgwlZQX36SQ9Z9uAFyj1RErq4kJb1BD2WI5F1y0hZ6c1P8wLqOdGy88ntOd+yt72dF9CdnDV8zEnjRSYDv+gj0/neHp18x82DLJYfnd/uLdhNx4ambpvQ/TI+PtiUWgGqtTq/udl4bBmzmFq3GN0Manzp7Nln9qYvXN8VVrHWY0RMZE7uIspuNm08NjKoPJlqeOS7H2nnk6ee+jZShvTBlst05qRqFzOSMwitbGINBK9Gw9F9Z4h5trPXzltKbZxMq7qOzbwEB3oR5ixGTIMJsYQKQt5GlOwqdgJaE5fENBwOPM2L5gEgsCWrQoaGiJlImUU8Je4CZpbvD5b/UlaZi/9cpXR6p8vwpbE3E0FyoSwBuH0RzSkXKfgo+4B6IOcp3daxjcLxWTtb/ksBndw1VEGViczd3ZOl8fRwrR78k5/++Te+/LH/8lf/b8/u3WRU7CQBYupmHphdyopbxc2OuPcU7gKfCkfDjyYHZHFx3rZCwAOhaSJlVoZKMpNkXAd3a9uWoaxMdSDIbN5QLXR57W0//1cf+4Hv+dPPfebZj34+XJ3z9QO6eUARJELCGgZo0mxnzIOq2hik5AS4maWkVRASSzDhg2b25vsfHA1H0+ins/hewqzP9wo4+HP4ulerhLByKTMWOV+3KYLUT2e8U+Vw/i18BxkATAz46b7/93R+Ej6i+i0uQHI03QYnbQ5Ofj5dbSOmHPeKbEG6MBXk4pDSWW5xNiXtCNp0ZrSxOVh7tr3RmLXmBp5Op+q0ORg+tdNe3TmEcSBwm2SeFOAQ3Mza1mIrLuhgnPMPXtrbOTjY2Q4kZmAVT55N7Nc3NiZzI9EY29K/mxV2B2G0uV5vDlllurPfzudZREbO3Kb1jdH0YEwuubyIZPjYkZjIdFRLVaHJfjXIQJkEJWbzrBeTWYrZvD1n6hqB4EpiDpCHuo4xumru3TtXszJ/aU5zy5IKAHkzyUfTsnPrD0CYCWI9h2pnFxVR9Y5P0k0AdrSV4WXiBYCsKj7y6TMzUAwKjnehOVORScC0ALio5MYRMZe1gSkROVrVIKos6m5u5sC8bYaOn3jjOzf+8/V//H//Pzx/sKsAnNTITMXLmNvJCZmUCUqeKTrURfsSBS0Dmzt53zyz3AW5OeGS0+cAs8rogfsuv/Gxa49/c3p9m7QiYakqFmEJRA5mT07esjJVSmuy9soHf+Dn3zt45X1/8MH373zmKXryJqY0GNaxTYRi1aqG2KYsoNf1NbSuJBZNMnfAYMlIeNLMNh7cGI5G0zhevV1vo8q+I8LlsV64d5zf4RKZT8L6u+5+IaXik0cTwDPQwswkDr+d7xmt6jaOa5Vu+aqPq4VxSiIY3+584U4v5z2FxRFc7KVU6O7JidB3nDmLuyME5NOOvXsHuPPJfRGvmG+1uXBc3DpXhaqdpeiW8+5SsrVqOG/x/OEhjDQlaeIQTqoWqsPZFClSimQOoqDKTLo23D8Yx8lUoJkGAycxIzCChuHQbcfcMyMnN/KivH52a7C5AfPDazfb6YycWASafYR5ejAdrg3LaZGH6wyaAUw+WB+aI00amGmGuFA4KDCXuoI53JNZWYovQmaZHFBhI05uRFDJKqqC8ymv8L2WvBw+OmmBYHDrWMXubnBbCkezeoxFjkKOpzBLer3/aqNwWgPav5f5lPvJFzqxwtrkvOV2JxUPVVVXlTHHlNy8QQuavPu7X/dP/84//Kf/z/96XsGcyCCmZokyH6EkZmOxWjrh6fXyUCnv5RfPIZ8HOUAnaFUPqBIE8ehXvvDNdjJlFmhGOuHkAmJlEoYwV4IAWg+PvPOt7/kH73t2cv2Dv/Mfmq+8QN/clync3KqKWTIvlZ3iwbgcBkwETtNGgsYm1gMVQIgRvXKxNmod1jY3dvYP732bzifNAreo/nz6runW++Hv0HLg3k4Ax6r/aXOAn/Di0aOdnQD348Te/zRXTpTrIrcXi0tWeLllvd2ZzHmbkWNS+zIFzrwbp4WAQKngB2DWztUbkOUkxBx6AzWf+Paf8MS48/yU5Y4s7zFRXmMOq5LcVpe8UF4sZPns6KwTTWzGxB4tENeGWsJXdnbmKXFqfd5ssJxZG17fn0wnUzawCzhwRRTdEgm5NTO0DS+6ZQIxbQ6HGkJj88l8DoDcCUzuEnjz/vPrl86n6Wz3+atxMiErhsAswqJoIhEfHh6e2zhPlkgEhEz9BFwrqUdraT5Ls5ZZmdnhDGViKLGAmJAiJQKjSI4oDwDMBHZ3JhUVdncPLAJhZcrmQeaWXTzBXLArEMDCHfYLZulsNHIecS5ncDLLDPLO47nT5YCIEiz7nRGRslLOuqUcNlUuBSaH597fGb1OKl9rxXWnEChxtD9VZ1J3dIz7Mmvk/waIPS9qOZuHcATEYgoSKglVXVtKMSXEBrC//r3f9ydf/OS//egHuaooOVI2kmIKyjmVCDklzMtyyY3zvZnBHGakLgKs8GrBxkACgwJJFXQ04EGgmdlsbmgTz4mFKs1KB1J1JJbgIhwUFVFdYRj07OCdP/njb/+rP/bhb33qCx/+KH31Oj0/ljkjOoPS3phNhFhIPRl5CW4H2IgsWma4KgchBOE0S2GSrIkC3Hf23HPPXyNRLspvB4O4kxOeVIWZlVHeW/RrEfoeYjn/WOAglx6sjRPhvnJHHwP9uJ8fwCEHonY+P77SZPIibaX7mZzHwHcOnuvRqst8i5nmVEpoz6MhnHScvfQjy297VBXN7QlwEE4W4zGHoCmlO/nlLLcEpU5+x/1erCdu+aJxpOnAKTQrkOPMaAiiuZkxuUMTzlSjK3vj7XkkkBisidWwPhyPzZydiJSzRtMiolV1UKbUtIsgcSGx1IJxZjQaDKupO5ITCVkU1eGZtcGZTbJ0/cmn0njK4IVZKYEQUzYlJiBNZwbLww8T4K0EHaytkXI7nlmM+WBgzmxWYoIIexMz/zWv4jt2nlA24WPJiE1dawZkmMVhysGQyNEnguebtVBy3N0cyXLN7WAVAhyWNcDuZU+Rend20fzRqhH0yj2QSaLlNCAv9sDdd7rVAHr3DLrvHL/xyk+uxql2NGrpbgiA2C2ntnCONxSVICIhJLPG0kDi3/+Jn/6jL3/m+uGBC5zBoiSBBCiUHmKUtTW6/inbofMCdiDioAy25EyEQKxVGFa0XrmZz1vfnZOTiIpQ8ZwIQlARXbKfFVwRjWoahbOveOSnf+HvnHnsod/6xO8/86kv0BM3+IUJNyIm1iQwibCItvOGxLIRBmeD53pALdgZqVEVuIvUArZ5jE1q2pjEz57Z6upv/js4Nenl2Bt+Z0sCrJadU9Qedz0B3K424l4lHt7LCYA6vs1q0tbpibv0ogm1dznCgHBH1Z86k57+nNET/hScTiqchBvynfhx93Seefo+/n+XZ3JmsYRCBWHhUwljoOLaRkRMG/XAyOdujVsiHwhJqK/NW2NhwKOTUTObbonrqLq2F0UJZN60sKjDejiq4+GYU8rkGRXxlMgBsktnz53d2th9+irNo9b14MymqKTJeO/5a0htjtKlbAcPJ/TkyUTssFnTThsFHA729Qvrw60zk2t7zf6MuJvyHJTZjSpuCW0EOVfKApALB8+9Kvug0gtnNq/vHQiXNPlMp8pm+rqkMCPHJvPii0ogcLJkC+kJF3G1uxfM3blTABQBGhWZAzu55AEiyzRY3FGqDIGdXDquyCJ4iolsRXW28HbPMy6AIwNwys+EGJ1Vaf5J5yUOX6S36FTonsccz2L5QahFuGKNbk2cP/bgI+94zZt+6+MfzoQoiOdGKnPhhaWsdHtdHiu7gbOPmggx8bCimDRULMS1EgOt+e7M24aYOIgELVJqKrJFZuHAYCJVD0wiCIq1wave9Y73/tLfe5p3fu0P/u3u49/ib9zA9YlIDUs+T2RO5iasVSUGxEh9OSSQJhNhqnwQgrAIMyuLRWubOI+xFTt7bpMW9lzE5F5uYeKsf7iVR2Z+Z0+uwyg8w6MVDLeoeHe2GsgNxlHf/1unxq4kNt/BxuJF9qXH1AYn6gD8JZ8r6FX5u/Xn8VXGUR+NvafajRN/L/M95wWwZATkKG50aiMBFqateuhkLTADpqk9O1i7Nt7fnjWewNE9GrlPZs0D59evv/C8kEibrIkwE+YKNNvesxSBLE2EpZQdHsnTfDxZH9UE01pDLfPDwzSL5JadfbsbQDp3hMUdYZRVwU5p1oioV7T10IWz57de+MJTcWLC2R4go0aQKrCytS2ZI0u/UuSggC19udlb5+3DcYePsblrFbr0JzdLxOzuInrk3erCAJhxwkfruc8kt9JZk7MvtPC59xYSkHZ5IcVwszN8oEzZA6/u8NBn35XsxyPMHxzjhAF5y11IgFiYfoigW70QUT+1houZihORp1ZFgqoqwzmIfv8b3vI7H/8gK4lyWg2ec+6/QcxBO82Bo6RJZnVYlCowsbcJsxbJKILYSZiUKUhhV2fzDaEwqM2jZ4ehwFQJ1SJnN3/4vT/z9p/40T9+6rOf/8RHZ996gZ49wLVZ4EqM4zxxAicXYotRRDJRjVUWWWQMeDN71Wu/62A8nZsbHO5KmmKMs3YeU0O2tbVxtBSCb63KvvuFnK+wo5YPrnTPvwrDXo78XsBvcwZ8pyYASA8VOsW6mfseOOKdszbQ9y/jI/19Nm5fYdecwgI6QsHp3wYLeXeeyTuU30+BbvT4Iq4X0sflzBcpZMeiCAV1KcGdiW//Oec4PTl+li6vM6B4+xzf3Yswc3YjIxEwWDXfkFysQBnsJRWSQ+ZlC2izrhMhEu9bnFoS1ie295poCqWUEJO30Zq0fzinrI9NnkurEMXZFMnFxYGMhOSmBA5yH+8fbKyvk3Cazih5mjfMKpV6FiATwYzMGdmBLWPpVjYrLKMLm+dfdfm52WRrYzgaVs997kmfWY4JB4QILCLDobjHeQuYELGrZza6E4uQgxTkICiB5jHVIkrq4mBJyD4CZXwKIThBs6DCDe4gLZwJdyFhZzgtTjoGGywDxMg6MCp/LKjiTkTihExelTxe5KEg5/9Rdgx1IU5F852/xX1jiSPLXl50lMl7ljue3xQCrySLMYjMOgPeZb+Zx5TMEbIM5YibubkHVZVA7o9dfmi9HraphZqouWaZboZaiAdBEBzkBhbGvEVMvKD5Z9mKw5HymZgnXxkIOGQ8OieCEZdQm7wD8cwjGghVTIHOvfLh9/29X9587cv/+4/+9rc//zh9+6a8cOjjhmM2qnARsdhI3r/DEawIrfOupwpUBaTEwocHh54SS4XERKrC4sln0RO1KZ3fOEMEuEkRKApx0asDLjjB1jNLNnAbO085Wt54oeJmzozofr3ykyWHqzYMPb7/Kf0+F9uqjl2GjleSLZ1OmVTuhIN07JjELV97qeF3bQXhd9Iir9Kub38orsj5vPfW/lmfh/eOXoQTXPaW77+oFl8CpuM0bVam9XrQUIxEjVmoh/vT5sZhm1wsmcSEmKiN1rbJB8oyS7PcSQqztQ3BFSX+w82z8xqI6tFARhvNvNlYG9E8JknVYMjzNnvKZNfkogCgkhGLHBoOr0drg40BgiDGnWefXzs7orld/+qz3iL3NHnXLyForTafGwqnMNsIZJ5iXvkSAPOu1Dq4rFaz229/HHJHqKo2xT46B3Op9GQ8cVmfvSjA3PPkbN67g7lk9S40AKKlfCs0JwLBy6XIOSyI3Ql3FTfR+VTz4q7p9/jSGyyc+g4y2dzCe3u8DJpYvqgq9fvWNwdV7anxLFXMfcWgAhsp2AjmmMdskUHJs4923wQ172ZQ+HosGhamxWX2ycOclsAZF1AIXFcYEm3oa979rp/++V/6RrrxP/z2rx585Vv07JhuHGISGSQJ3ja0Njr/6IPbX3/G5w0sF9YC3ZCKSiizCADS69d2L26OwiBEczcPUAF5m9qUZjFu1WvC7Ef3gri7yMKXciv78ZC5/q+2u3u0FcLRn/8+4K4PgJ57D596CnEHHR7xm5W7mc24uArxcRfsO3mYnocor+ZhYukZeQ8KvbB45tL0eVDM2Qt6NXTPSRhmpOLZRv8IY7lj+KrKqBrMKTVkTYoXR1u7ewdzY0tATIhG0fJAPW9aEiZzgFSVUuzMGZxVO1tzOKzeWF8/s7V//cbu1RsPPPowKSMmq5wtESiZLTPVM0oAZDufejikQRiu1c3epJ3Nwb4VdPPcmeefeIqpLj4rAAdVDQ7EyYxEJJvbBZVksJR/Js9S6CjzgDFUGERiDAlKyQASFRSJdyYHZU6WSAY2HG4mIuZubkohxyp3QTqMVLyDkH33vayDe+wdR/7UGMxqhchDlaq5yep9niGdLJUFr+QR9tk+VthqoHzYrMaVoFgYeydiJSJdKF1yUbCSUdzXGRQPfxGVbE6pXEA2YVYdjkYR5MmpMaQEc7SJLS1ydAUM5ax4K22ZUlZu69oIMXnqhGP5TyURBTPYWYSCsqgLEIRqxZBGL7/4l9/7t173vW//wy984nMf/Yg/c5NuTHhnSuNIMbEqGbEjHk4mclOJLaZi12POImTOoq7s8MBsDhKuRCuVCCymzqAKR9O2jadRPRLmbD9wtJ3knpGTH2XElzud+K5Q9S7HECceA0ebvO/8VzEpdtxR03lXzw0g4K4PgC7bDLe2vwDfdn1+GmbXO+q5X+5vTwK98/Xzn7Vvxwmk/7LexMkTGleDap7auadoccT03HiiopwSWvdk7Nl92OfzdlTXizEqu7FRiVnP3lomVVg/d8ZT2n3uORh2dw4efrkQwZuWRcjMzTmLsop0jYmgQVhUSd3M9sftfqaSsIRhM2nXzweiirlj6aqQintCPnhyoDgIyTL7hcVV1S2RM6lkaxni4pSRqaApGcHFSCU3GcwMM2NhhwtWyEClMxYRzQWroI0OT+4G5H88W0IQbAkL5MOoxBcLEohUhLr9bifuE4KzFM5RhpBuy/7wPER1RkTUc6DOy+fFzQwqPg1Hrv/TuEn9beHueOxMa2tr89nMUkJKSEYxsndenl1Qqec3IIMbmcioQg4GI5s7aMGdWYXLAdM918AcGCI0UKqERvLou970I3/35/a5/e9++9euf+JrdO2QxokOWzSNGL/uTW94+qmnxzf2BaLEk2s7FC2vdtC50RXUDSahouyLx67EcIrsplkZJcrC5m4pWtoY1KvUjLuUa31HvvwlPoEuxnKxD8Cf18sJ3fnPvYy3kzGj7A0MZBVrjptYmkAIqXcKuP5kgII3ObEzer4ocuxnZME+4s7BjnlpD3qKV8ZK7tjieTqOU/U5k6MFIBFx0EJyUF4FL94HXeRIdGx+PlmpV7KZNCM3paT3yjqLdpIfYRHASZRYiYkla+3BOQQ4b8WYyREEQcMstdHdzbltU9NUcHZnc3ZQSuJwI5APNjdU+Nz9F/aeuxaqumnmlFyqQDAz2zp/Zuu++3aeeWG6N+aKiTC+uS/E6gxzbiJz5daAGQCrVGvrUlXWzLhtbd46eV5XiBAxhqO1OGts2iYzzY5GJFpXcHhjrGBRj5FFiARsBIZYxjzd4yI0jYjIjVRBpBqK1xqMhI3S/WfOTZqmiTEH+lYscDYgozGqxJWG4UC0suQ+bzy6EDNn6zq4u4HcyRwwAmBm7g5CyQEmMvcQgsOLi2efz7Y4miHZz8dZiQtcnsu7F9v45VTREUDZiZ1S8R/icm3Dka//Ht8sa6TLPuKIC2m++JSJuOypWVhYVDRI9a2bzyWLyS3OZ3kmkRzYwkSac+qybdUii5u50zoUW01hgxfMWsHMWqtl+Xj+bUE9EBhcEQ1I7hu+66d+/N0/+Vf/5NkvffYPPpC+/hxdndM0UZvEwBIQ7crTV+a7E4rZKsyF4AaKiUKQwUCrWqrQHBxSUSuDzJyFVJjZRYwgIiQcVIWpSiYRZKkaCAvTIl8WtiR4SpFdEHpbOhRYBmRdSgeX/1tsyXsmcLxwcu/Yjz3cnzMZN7cq+W7NH473PAKAE/eRHevfT8T0eYUB7LeQkt5R7398K7B0HFi82L6LaueOdccQ0BKX59LfWPcW+O1IOn73h2NmWzPh3p/zWE6Op3OC2O9uqugxiIrlnMoyS2axF+EjPBYvSFG5MTsUAy7QinQ/tiklMrJoZEYGMhcHZfMfB5M6ZLC2WVejOJ5XorDETuROChEerm/W9fDaE8/EcVtcwpza/QknVJDWzdtUrY3SfMYsYTTkYc0J8XAMS7BIziICVQLIbf3cmXY2TzECnqZzCZKiaT3I9mUM8piyW1i2x8IS7li+9yDq8J2OcA9jCe7W/azsTyaxZH+TxyiSE3JAoZJKWYMTUtuk2FY0DNVwScGHu3kyKxk7nm8gLAw2ihGbMFHpfL0fD5k7dChRCYQpZnCCDIwX70Iut6Vzj/q5NFco91f3CjJZ1Ik9FwXudfp8B9crCDkRU0U1aCL/9BOPt5YsRkZGbEqB7FLJhCyWW5JFAueNyAJu6ncnYCdVCmJZby2dwj0wBSZm1Ljw6kd/6hd/Yf2VD/6HT7z/qY982r51g/bmNI6UEkNYhGYtWtu5elOSc6LMwyU3ripSH21txJScwFVFBiLjSj05wKTgrJArST/mQHb4dTNKyVMKYVTcH7D47LptK4yXLNBbOBnjpFv7RUzx37kmHd8ZR6LFuYIXsQPwJSLWM/zkjlXdeyvl9AK6OJb4KN7RuQuWcZuPwFMLw+feQzAzs989U2p5OOXZZaHpO8Li4MLhPcnRBX27xDvB1wDKvOYsOkTey+dQcwCA54LA5HCGdLlipcbUqvPUbh/ut2bNtKEmeuuIrnA0MSucmNha276+F5vYTKfDqrKYAGaWMBiq0nz38ObOC2SgTGtIYEKaNc3hREk8NSxKVaWjoajAkfYOYZ6Jq+4opdycA2+cv685nDTjaf444uFEK43zZIiwVLjPQWkhJEfHljlGxsj4UFkRuzGECCIMNzhEuImx7LA9QIWZNVQ5ysYjorcVB1SBVZgkQ8dZZMYkxMacPeosD3iSeZbm3JOK55NBmK1r+LnjdYFYZRGO2IE2nJOdKS1SpbAIa0L3SvN1bdmFOv/l5LZQfpZALuElyMNLGmu5AkuP1uPdsbCIsohwrdVTO9c//Y2veDb5MbeUity32EmlopFmFg0gy8autMg+cwjIiThIiUINApWiyszXoAoqoUpoY/CmH/q+H33ve782vfKbv/nfHn7x2/T8vkySN5GSKSszp8lMzdmYzNkc/cx5dx5Ubds6wfMygMDJkfdAqsSswiBpkpsEIWVSB5qUnIInN3fO9xCBWQneyaePNdeLdwwruWArDTrf3gC6RIc6lqjAEZHm3Rfr/jQgqnA/YfdwPA/gRdNPjteuI4/f6z3ufAIo3FX0/X9670VJwwH50WLel1/fzbSxmF+onyzGt+3vb3POLtSbSz0qLfdgRWO6fL13+v4sFQ96qydS8uYWxeXkX6FEFatHb2Ii83lsKkNqWo9pQBSTkbmSmDVk1h5MBsPBbHyghhA4BhatDeaNW0zsAk9EWCjOY9u2TUOSAf3AdcAEcTorMzWjtM3upEowqfTMAxenu3vNeJaNmIlALOceuvTCl58q5sOBpQqGdLor7+oLDGqeiIwBT4kBcMihGeAypDEJEzSETAH2poF6HZSZ2AOXYNjiY5M/uOxrkZ9flu+CKWtPnZcWvuwdj1kk20EzlMC8iCTCcqeQT4TcxqM7FqQ7vsDkKFYQGQIywLLhEZftx223VKdM/yyqDBIWFVHRWkKg+l9/+Pef3bvRppjMLMauvhgvnMpVQJrfidOsiiQoGJ4PhqAshHxoK5MQ1UqjsHX54k/+7b/96Dvf9Huf+/CX//Rj/s0X6NqU58wJYhANlCxNZ+RgVliCuTtg3lkGC9wR1M1FlZMHIS/+60wsJNTlcXtiMoIWlWSH32aaar47syPIUaxcwL0VOy0cLfnklv+Oct77bsd8lyuHk6eEW0vA+mX6Xq8eux76lhPAssjyggfSJdyuIune7da7yWKVS7NMu1zh+0vvo+hlC8uJH5Icp4fyImQbi7dSTz73xJdAQ6ExyhJ7zbvRhfkGExaPA2IXABDqgroWz0pucdOWl5zN8UsILMqVykQk7tlqhjhDIhmRhGVdUGdVlJtXZkgxECQRDQkcQZVUcT7nlBATJUey0kE4F3+31J49MwrT6uz6cGNt7fGvPW1m4kJGSLGEmVBeBirBzeN0PLnv0gWtZ5O9fTs4pGQEsFIGbTJ1hoPCrRqG4X1nD69dT/PEJO4eRsN6a6M6Mzr78gdvPPGMtTkKyQEIKYruasGhzAqIFQ8ysFuKJEzuxJSnjXLpORE71IRDCBo0eHKDMDmzEshgzIFLHycgBosvkQvJKgJkMAGUQwEAsoILI4PeHVGLpNAueXH9CMHdhES70HOyLIswIQIHosLoz6BQkQ8zE1ECcvIAuiUwsy/RwZ6+dIXfIKXjl2zQBiIiVQVEBapSSai4HlQbf/zEF//dRz9kLACTg9yRyjkICCSRkRRYRZEiERiurM4l4DiPAsixjhKIs6cbgV2EXYgGgbYGr3z7m9/3c7+wP6B/89u/+ewXHsezu7zfYGaI8GgqimRokxojIcVY/EOTMbL+tutvIkQVyQHz1EhQS4lVSViKZQhaFnK3QLUMKnaCM0SFVEmFu0xx8cWltCyzy/BS6kHr4F4xWYTCO0p3T0fngFUEvicEyzlf/Sytsmax1aLvvQMpf7h+fOVLvQWC3xqPYj8F2b99189HqUDOJdF6uR8l45MgILzUxMo7ADX/DAk4t5cNHyF1MBFe+vO7ZfwkGH27xtUhyrtLkzUjCIkoupGjbSOZCSBwh8Hdk8EijMhoc6SveuDs569f35nEncN9DcFjQpNYZPVuoYK1gtJ4+uDFC8995dNgEZFQVW1Myya160Y2LpyVIONr2x4js0rQ6uwmKbeHk+nNG2vra9VwkNp5JzhIIuHoAUlQURiOfhxdL5ZNQJe2nkBVD0iJWc1hHpWFONd4IFd+d3MvIoJljPfK2ZyXtN4xDnz1c13s8JhLWnwx4CiOcZw1X144yCwo1GFfhD6i4/p0hSJzaow8i7e8M3bocoxudWPkVktUiUihnQhXWPPWVyqt6jD89HPf+K/+zb/YacfuiXJyg1uueMRYVA237K7d4WzoFCfZBEIEDKoyGJWRn0wcUihTjeGDF374Z977xr/0zo9++/Of+eMPT79yhW6MadJwcoqg6IhmFmHEDkoOK+7RWZ7FzO5dDRXJPk4Akbsml+HAmiTMYGYHi4CQSoOfd8CsosIsjEpFS3fEC3uL1c/6ztk4LEGQ/G4msBeD4/NdNfKQPy9a4q12AAULPeWVdNzn75hU+l6uQKQIr/noZr0/f3R7jmW0O/hkNO3UzXuGFERucSSUnohPOhKLA40TlMyzeNjIISyqbZzFGAWdCzWUwDXz5rAat9a6H+7PPvG5J5IDDnYjgCy6JagUd1HOLPpARBSNnPZu7jz08keAJGHknkJV93z0c0qMhGENt8PntwHnEAbrayQcJ1NLJkTM1eT6zmBtMDuYEkl+zpmWlCVFBfckN7PMnzlaA7vuCg4SaAZVVETQxigcckFEwVkyDYYFrGCz5FGYg8CRrGvaMthfcgAcALJ0eLGRPfpl5oXvUU4fI0bRwZIkz2Y4rCh0EwejJ9vL3Rwzd8R/cnKC5n1qn1VXXH5EFvh+2Qcwi+RfIhnCl+yFJyIiQaTK00EIH3zi8//Hf/Mr39q9nixZ21qMSCmoJnVP5jnyvgieC62TFoL8ToHFRKzMQh6EyDkICC5l94R1fexd3/sT7/u5nYH9yw/+xtUvfM2fvkk7c5onTk7u1Bq1xjHBUcC1lMjArnAXyjRUrkfDdjrPmG/WojMzQNZGrStRVRYHMbOqRuQgPmbiqpKqDqoCh2ioQ6hD1XkkcdaQL4qlsKD776VO7BbE9KUTlPQ3BVm7fgtPIdyaX898TIe4gv4vZ+JTHuOeof8nVfKTXgvydZgvinDvqu2dcRr+vL9yS3fLV8B3MQn1V9l3OCQtF9MLVUX3/7J+h8zhTiTEQjw3q9wqQzaOcZi7cUyNtalpPJkjpXm679L5OIvNfOxuDHdL4ioixkbMIoyUEI3AQtXezsFjb93MYXswWNGsFfhJhzUPap/NJwdjihbWBtWZrTiZpbYtm0qAhSe7h+sXtsoak0lC8Bjvagzz0npqvT4ESZrPAG88kspiQGdw1n8xiOAqFczIQlY9WFH8Ft1TLvyE41+r/rSFC5Q1+UJEXsBDLGcSAUG4pBWwAMTkC87nwuU7M4/I89vg6BwFaIUreMTLaHG5qAgzCalkUJwpqKooM4sKMwetx6n91x/67V/94O/sjg/cYPMmzhpPSYqUYTEKFBCcVbOxHhUHU2LRTPknBgKBCUIsCi3fJEprDz/04+/72cfe/dY//sanvviRT8yevELbY54kmhnFRG1CNCSj5JnxBQOyfMQLvwMOYYGqWTfVJCNhsKsqRImZsqeHGQdVKUtnIWYIL3PLwUyiVA9DVYcI8+x2BxBDRIvSu6x+gDsuPXxCq+3EJRyP8SLd35YXe8kZvqVx/fGlNOMejiF3VIV61NLAkKXLbb9byV1RKYV+5NoFjrF9sldrETIuTxgWnMTHkqwouF2R7HuvK/ouFLdb6BfPjS69Ex1B07IeNXsXyJF9Q2cL7rkF7AAb7hyB+hOPMbGzMhhCgThTGz3/TOeVXCQ/JJolDjkghU1KYVvEmzMTg9nATGTmyc2DsCekFjb34MzREKMYo2lTbOcwUyEzcmPGfJbSvGVnTs5GAiF3FCET8vKgLD4Is/FsbW00Gg2mDciBWRRiS2ChsLGmw2G7u+/TGTPOPnw5WZzs7bkRqVLZ/wgBad7AkipRNCQHsaqkGCUoB7UYF9s57nNdpPgFwU2Ew9pIKrWUUpsIIBWQMEpSI3EZLgKE3NmEVDxfDKSS00hYiUk124PmXagwROCW9wQsIBdoN7wWwJ/dWTu/Diyd5fMlI3mqy55DucMEOVPnFVSu/KIvY04el9euSBb5lMUCEDKnv7vJVIRJCKSiysLOgYMIE7MyhxCISJlRVV+68sw//51/+6Evfxq1Wmupab2NaF3MydDGhGQ584sdSESe30PXTqxQcCyBC1iZq7ycChTyGhY8CG9853t+7G//3JWq/W9/7zeuffmrdGWP9ufcJJonboG5ISYyCNhjJlgRRc9kWABMCQZyRmAWFoZZYhVmLYVFiUwskWqRvHAQCpo8u+6YCoHYE5J5cCcRhq2PqiChaWbFDyBXKinIH7mDQh4yS1gdsvHSkSorR+bO/o6qu9+dOh8sOmFhu7wSVh+zv7n0jP9giSbISlZu7vSOyJMgtwca7hL3X2H+5B1qRnTyLrCQ5XwB8QTq0WBWFyHHbBju7Sl0anixnrwM+c5MJ7xYAXUXBIpis4ub758x5TjhY2NAbvj0jlFFnL4jyUoAIvPATAaP3swszZO35nOrwMVun5gAEUEicp4fjB966PL1578NS5Rhj4xveC4NtjQcY57Pm+m0Xd/anF7fJWJvEykx0WBz3ZLPt/fUiEkeeOyVTYq7336G0dHjuisud7mDurattcn2mBFKxm4IXFX5ECVeHtlgYimdKZMTSRjUJGzzpp1EEhUNRYvMQpyNv+ClS19Cc60lDkGY+gE9Ha0L1PflX3WSBXXOz8u7EOxe1q/e/ZLSPBfnzoUrZyb1HjV08+yJvaQ+9TIWKZRBkyspWUPFbjBj+6TEJMwiqnkTo6ohkLswcwjT1PzGB9//K3/w764e7JEQzb2ZN6ltPZnnThzwrA5xLM1+VHJP7svGIvsMgpRJhZQhEBGvGOIXHnzwp9/7dx98+xt+98mPf/kTn2yeuEI3DmjccmNoIjcJ0RETJ2cnJIiRG1FyshV2TbY1yQlvadIQSr1mMIvoWp0OZ5wzQDrNZrREErDwwioidPHcXFVydmPdwGS94NWiswbBSIR86duM0sAZkRDsLgvES1X2rkL5OMEGB52N6V8EaLyXYxG6Vr5Lq1pdYHbI1HKxCb9HMM6p4MkdRKnxIq7ATyigt17GwjuWJ2Unsu51MS+40ks79U4b3Fcq9B65j+x32oWecln5BMSwuG6heDJ6YpU8PC2nC08pWlVrvq+Sm1uCG3tSF4EnLmAFWUIySiBO1uaA+Agz8kx7YMAQU5ZQZBP+zMTYu7l79szWjeevkwiJrJ87Zyk2kzFaMDE0rF24sL99MN7Zzu49LETmC89LJgZLSnbu0tnx9V2IsicOFYtYbLrrCwviPWuODyMR4apiIm+i5SBKybwRLxExBHLUdUXCbXIPJCW3OVvnd1qqvKugQgtZ6JsymCsLf/3u+i0Rwe7URcsxL4HX/C9K4sUauvxvkeWhwsXIv6eoJM/smiNXofQYPqLCmcuPMj1Ipw5RkazvrbkKIbCIuxExh+pzz37zX/zu/+cjX/5sciPm1EZLHpsI89Qms8Tu5Txzp2LqCRIpuXLkJWVSZckAUeGKqa4g7Eo6qt/1Az/0Ez/9M4+n3X/+B//m5jeepOf2eG+Gw5amDSenNjf+RJE4AuYCJXOJhdFOneESHFKH0fpGbGKctYRsedstyPKqWggON89DYIqRqkqCujuLEgUWgRaqlBHLMJw7s0XE5p1ss3ACufBHi8eHLPgty8/hFJ+f2+DsJQGwd5ALv8Ryh54h4JJCeY+w7FvsKct96n60jC5bJhIRdLyKpZv5vdiM34UnT/ereRU2xot8zNMQIb6DZ1pCIktjvZQM8Cn0rB6F9KQZ7JTQgdVpY1WjuCC9ChyWbDCqyJ2ZW6baQRYlJXURS2RR4KltKHrubEll58Z2LVVMxp0LMphCVXlcJKYUyia5b1+7vnFuk9yGZzZGFy+001kzniE5OVh089L56e5hO5sW9+Z8MaHDvqUYNc32x/c98vKuHrMGEJJItgJaoPiMEvYkXAdy9jZlfnzx+yGIBl+CMOBA0d2JScjgBAq54TMn5iovh3m59nM+2vV7sQP1Lho+exI78ozvvNjZ+zLtppwiXmzrehnEvISn+7ecd8wtrEi3+OSrjElYFmk2QURFMwWropCX4UHDjcnhf/+H//7XP/aH24cHxrCUUkpuSAme3KKlaACQvNJQhRCbJg8gxXmwKBmlrOEz9ph9YoVRCQ2EVB54xcvf+96fP//qV/2HL3/485/5ePv0Ndpt6LDBpOVxi1kDZkpGbaKknMDGZAI3mLEVzCS/e9VwUG8Ozz1yYW3r7BMf+SI5MYdMeEanrENutLImTdTyoBdUa01zY2EXZ1aoJHZmaYjOn90cra0p6Sy5k2cpBoFOs80pZeTF8fjYT/q4XlzRw4n7vkJy5r8Ia9BlegRAYaEPyuvwxamyuMFokWOK/kv10sV3PXJpfPPkKT3O6cqbtDyRMjJVFKSQXtePoyWRs0HVImPTe8VXeluBYzk+C4PbRZ5Qz2gOXOIIy36ACRlRWbrdFe0v0NlrYzm1CLlTRwDn/m6DiqDpKP4ojJK+m3kmQDhychTneXYDp7YZ6EY2C2+IFT6EJ/cQnc2D+YAoOQCCOTkocdtMhqMhO7MBACsD8OQ0GPisySQNYYYlgty4tnPmbZfXH7q4vnlm5/pOmkcd1B4jCYeN0Ww8ie0s93fdJ6OdxMaJsrEM2ukc0GoUYtsya5pZ5p+AmKWinPpFwkShqiyZt7FkL3NORAjOTsSeEgnnTWleXiZLoIqFA4idkiB020LJV1uBHViZKw1dfnwJBlh6t/HyZF+MCMX+jGVxAJRljGAR3OZmIuzuBOFQqr47+jy/xa84xogTkdJ7By7nh4oKSaa+iEjFdRCtQiART07CUelPv/7FX/2D3/rS80+1SJ48zlpLyczckFlJlkBgSsKAxUTZ0GphOgvLpCQwSBhZeslMgSgogpIibA2+/wd/7K/85N/43PTKr//uv7z25a/h2i6NmxpaiU4Ox5i7GJO5t4nMg0uWs8CdzMngcEIxsmVhYm4Oxte+2YCvsUnmvZBIXoqxiAOciCAOH1WhCSHFJIrN+8+Nx2MShihJUGGGklQWgnF86KH752aDMLyeWmIlDQV0ghOEC9zjnQZTqGjOl1u1TkxmvULcdyjQTqZOPTghI4VUsNMiE1fvZslM6unua+mvQ3v4j/TEBKXV8+JZ4QVKXRgOUs4CcXZZjimdp8ctgBC5JVERWMVXsGKzz5moJkxk4S5pPPdsAjgWiXvaqf5iZxEujU9eIK9sgfjY0zj+2nMzfvR/ZD4K3xkFFrf//6cYzCXHNDbn5YxwUbQmwVrQhgBzdhIWzW1u3gEmqKonS7OphOCxYSaSwAlmMeMPgEs2UhF15vl4eu7+C2ji9e0rLCGn8nI1YCDO57BibdNLluhttArmCnNrt/fOnr/vxvMv5H1zvsxzcDtABJMqiIrFmI1CufPlyFopyqXKPLeLJdOkGxvMPZGQsBQv/jLYssmR97gL+yLveJ+eDUFzNvBJUszsKYIe8iY59rc7ERwmwiCX7uZ0Lyz94keiJ1/uIpniQgoOxfhBckImEdVaMfEgVPlzIXOtwjM713/1w7/z/s9/YjyfR3ebt2iix5Qsubk5mDhPMWRAcrhLlktZbyjJ1E8NxFYa4kwuHQgFpUH9Xa961V//m+/bePTSv/7SH37ls59JT9+k3Qk3hqa1xqwxao0MksSjUwJD8mCWqUbked5hEsnpQ0xsTUsVU2KkqFWF5G4dMEdFFOb53LJ08ezGpKpvXL2hg3q6f5iahrUSFRFmzfRXjmSh1kcuXTxs48ZobdLOcqZwNpnIzkgO85PvqBMz2U5CCPjEIWAZz7ES93aru9mP2Ypxr/SfVO3uCYLeXxreyWOvoCPL5xNWAQpfVknqpwHfPb7Phf1+dxkAxxisPeYPL1iad/RmCh+Fsxbszy5f+ug5eSJKiG5G4Y64yHIML7vdE3IjCSet8U9+c6Lb/mx8SS5XrPn+njTtBcaAYG5K5pYcscsq9+yBSUCczLQOrIGZ3LJHoiCaVlWaN1mcT44wqI0x2R9zNDJCCOwIYUhK8eCgI+AsI5RXrvX83pkTgZT2rt288LIHbzz3vJtxEK1rEmJWaxPgXAeHeZsK/6cQMnOWXDFW6PKdeNmSO1RVCCCHCIRzpKIuKOHKONqG8+ITXHI/iw/nSqrSUiDmRp0CIP/qYl6c0wgk21mmPjEBcOv0DUQkVCLse28XVFWYJQsIWIS5GLmJEqsS1yEEUSYyR6VhgvgfP/FH/+rDv/fU7nUjT21KbbSm9SYmS8nM3eCU3SXcnMy42FeiJApwJzfLuinNyy0hYa4qDozK1i5e/Ms/8uPvevcPfGrn6T/97V/b+co36foBT+YUjduENmHmPk8E5siITgnizCweE3Om3IMWa/2Fr6gDQtVoZA08IXnqeNSLusnECmJSIVNPdv785o0XrrlzGs8pryUAIa5E6sDEiOSb58+eue/MznS2Fdb2J/s9dpUWNJKZ4F0/jmPt1tGGsuu4l9+HH6v+yJ2Hw1FMA+koQ3/pEbT8u7pw++58PU9x9yxyth5GvywEqzqVe0q9OU1nkIf7cDoz50U8Cb5ds8+3x+B6JxVeSkAvTrEeWuh+OlDpyOncWY4spkLvoUwrTNY7G3L4tJ3Dya8NIKatC+dmbMoShA2GQNPUBg410dxjzXB2cZAnMiOLBHYTcpAlNJDhpk8nZTuada0pyaBC0xILWP6/1P13kGxZeieGfeace2+a8vVcv/bdY7rHz2AsZjCDscDAE2sos+SuQlqJUjBEMUTyDypCilCEFFQouEsuY7G7INZgd7GCWRgCA2A8xtue6Wnvnvflq9Lee873ffrj3JuZZd7r97p7ALCio6fnvaqszJt5z/nOz5pB6A/He6P5xeVB/7rLc3BOyrp4yzQB5GJmoNIE4TbiOUNTTUILVBzu7o3geNZug88EEQ0lBLDgW4UixvEYVBIQUNdLHTocGRgwHZDHmYFKQCRJ24AlQ1PawvRwT96EdW5KYEzVggo0iUAqdTuYptDjCfgzaUOp1TJpz2simFNwU5M/aGa1h+AmbzkzO05QDzEiY1r1OcH9hOy8Z0MTASLw7skr53/9i3/09ecfr1RFRIJKFWNZSRVAVURU0nkGJEQzAxEUQ02nJTSzFNxXDzGuWW/JgQNwzrwDpje9690/84t/s9fS33jsDy8+/rxe3oTtEQwDVAHUrIyoZkFQwSq1qLXLV9FisBCt2ZmTbw/NproZBCDSaCYGSjPSuuYeQUK0ZK0Bol5vsHrXAjqSEDjzljv1SXuhmXNEiJ6VbPn0sV0Q8pxTtrXXSzlMU3UG3hFgMSMM3dcP05jHDsRQAh6xHtrLzuJ68PNY5/DQK+NHXwnpALeCgxJ1vp/jMDB0k87rmVLGBnkxnFn1Jj89jZaeSgPrjwTVCvnkrUixT7O/tc7mTmSBQpOhmFZKck6xPrzu4wyS5HGSaXMEXAONF3BWGsQN8oUpgadhOBKW0HyIJyEiyDQJ+6OG5UQwmOVIeEp/HK0IrYEPBK71xQhIriF3021KmEg/SL5QM0qmJAcEwHj6DQ/IeLw1GuQ+byUdkKfKRJhzZyHlGwPGJFg0JQUEp3WUO1mInZOr/RAtVgBChoCsooS1n4oQYlWB4XB7b+XU8WtXb4CpDoYq6rNCwAFKXVZeF0sppj0TDYDAAQIjkoSIplmnuOfBe+L2cOvaVpqbyHnu5GiiozIFIIHGYn6uLEszBWqaSYDqd4oIUAlILbLzUn9+OJkxUC3VjSFykz9uBuZUQS2qkLlUXxvrt4+S+VQULPmjNIIoCtbdhFhLPOtPjNaiaOQmREeNiKMlZRgC2j7suP5sIRMnc3WasAgQAR0xATE6QkqqS4+OmIko856NRc1UnHNbYfTbX/3C7379c5uDXgAIZZAQJESLqhJjDBJUYioyQ4nRgjQfLUCsXRcKmozSiT3CjAEMHSorejCHc4sLP/epX3rHT37gs1ee+taXvjo6dwGuDaBfwThgKRAMQoRKQQSiggCI1Eu/gFZS5+eIAiISp2uoU1TADNjnHamCSrMJpeXGuVpZh2RkxXK33O0rSikBLIBzqWgMTJC8IObsgFAFOllrwGF5denC3u4DqyfMqLc7ADIAgfr8qmhSh3VJoqXSVJCoPD50ItcjJTNos00jM8u0TpY4a1CMWbE/HVjr0fSQUtwagf+sUYAmBNQRKLHRvjn9pj3Auv953gJUPwgNIRx4vXVfkbsVRI12FLVtN59/9ze62s1Aupv8WEO03JmS/7ZIbzs05eMtW3gOwHmveI/W6bgy40TUGXmJYh1kZhCydnHvG1+/1+utnbu0c/KRgvxi3mIj53wE3BuX80DOMBoqJPcPoIlZNEvZ98acgZblzlZr+dhg8zrECMA1aKNAzqmqSmqXpbUb6w+94y3wPYk7PSQGJOOISKohBUGnUbie+wDJMRWZaiVV1BA544W7TnTm2utnrpTDsVZCjiBjBJPBME6pcQSiUFXp/SWEA77cmbcIkYCY0/m5XbTGMdTM36TQCkDNWK1OrKvbf8Hq81yjO0AATF2QMX1r0sJr8lvXtVv1BDBBf1N+XOpw15TgDwSmNcgzG9HMTA3Skd7MhGBzDfsQIzhmR+xSVaZziTkgAPTZY+df+LXP/fvHzj1XmUC0UIVQVRpVQzSDGEWjxiBoqDGKKswECCsBAyOAgBKTMhgiOjYE8MRM5gygwiJ75zve/Us/+8s7Hfpn3/jMhWefi1fXYbsPexWUAmWkaFaJjkNyikAQC4qKhKxam8ZTLzcRAYKmvhicPcQh51mCiRoUrZZUJPcuIKtJ1s6zIhvtKSC3suzY6qrZ+SSIdBkbITCTd6WEVqtAIldk8638Yjlqt1sgstvfa5AThFQLP20laaawO9dW2k3JRbvzfi7c12N4xM/+1XSbT14gpjPUUfqmegOoHby3dR315qv/BGib6B33C0wn7V0NAjablG2zra2IBx0Ds7WKUyfPHS7PkzA2nM1krD0+EzVfivMC4BrOu2PEDW96EKsz51MoJSIn7TMC2+KJ5XseeuDK1Rtb19ZAcTgatyBbaXVS1jIT9atywRxbnS5PRmkfN0kJ00lgghrLsLudLy77TjcOxCoFMHCkk9kYiJglhL21DTP1zscqpjR5jYG9k5jKQwgJ0dV5YiYqMca9ylDJI3dyAutdXduqIvmsdWKJux4VpIqmSszoWE3qtB+DUFVABAgiQo0xKkHtk/rcujHB6prtLM9GEpqzWWpxRAFzNoVmUylZKpJNaEMCGyxlZjRMgIGJqoKp1nlJM5+3Wmmmqogp14AsitBkytIJdEVESOjIOSJQSwBHeo2MxMyM6OosM/LkPXtPjogS4525fH3U+50v/+kffPfLV3tbotGihDJo0BTUoaKmqFElSeYNVHQqU5tOmfWGZKzgmZwzRkQgJHOkrKfueuAXP/0rD7z5zV86+9i3vvCN/sVN2BzgYGSDCsYCVaRoVoqOQ3KMaxUhCAJBNK3GNhmETSbBdqnvFxp5P4IaMRCF4RAAJ1RfvZI0ChZEXb7v5PbVG2SkxINh+eKZS0BkSZBmBkg+L6Ja5jlvZYK6sNAZVSEy5OxQtT8cADtQA0l+7PoI11AgYCqAM6zhZBGbxe6PyN+nA2r9IzjIV6fZn/yK2ce/KSL/42wY3j8+2xEbwC145qOgq0lcvh01ytdoQaILj3jMIyiOZme4aZj8wX7HO1yVZ3D8WslzKLzUJuw3zHij8RUdAo6ShGOTtzMBnVJqPaORnXjg9KnTx1987vxgb4DoDGy33yO1Zd92hgqWuawf+gE9Ecqkz20GD01zUYyp4BfHN250Tp/aGQ0BxkQEYBZDjaNzUjdCqOJge7e1MLe3tolgYBGAICugtFQPCyamEUQtigFS5vJ2W0BBRAZVjBUgos+AqLU4X+70ZThCRGM0UEvdv6JTbcWR2F0zK7AjRRCtkBwYKcBOr5f+Bo/mqADMJEUiq1qCG3AG4Z3SfaYmYmAmE3Gz4lTpkSYVxQlQoHWQ6tHagno3csRJ1ZP6hJk4bQBM7MgxuYwzzw4URJWJ1fNXX3zin3/xj569emEsMYYqVEFj1KAaRKOYCCiqQC39UTFVVKVUtDErYCE0BExJGJ7AITgCx8qu3e18/EMf/vCHfuqpausff/l3Lz/5rK7tYl+wDFZGKA3GAaJiVB2VCAQiVgaI4ogtqFQBpG4SM01RaziDEdvMRw7BUMYxNcnY0WJznT99TDSW/SFnGSJUQa7d2GWfSzRg5iLznbnKBMmyzKHHiHLvsaVruz1bXSg4N9X+aJQ8IM3tqVYX/pjOaDpe8XR8cElEvUPIHm93/TlCjfNj/tpnhp+Vgc5kAaW3VY9gn2fauI521WrtaK2xP56kGlltKdDG9ZqaBuqopFkPsE17abD2ee+rDqP9z0cBeRr9d1gmi9T4BRVBpycgIwNASbd6eoSmIQBTjJfUsJ3Uhh0A0NQ+miropvOCNsaFpgQGZxnd5h9y9YtN81qi7ERrfVo6XpAZKDDd98YH5hbmnnnquWpghC6hmVvbO6EMS0WnIFJAx34grg/WJofmM1Ilcc6F4BSVHZsgmgFnSIqo1XDUGg/mVpd6V66rCppQsrKyS0AHIptUw82d1VPH966vudwZaIyBJCKhVtW0yRyR8wIzdJnDKDIuNURARM5cO0fnw3A0vL7FCDHZer1TEWp+jZnWx0HCJkpOm+tJJgqeAVjUlBrTEFnKtEExJCRrvCb11o2pEI1USVVEaizNmtjLaTZEHQoa046HqQCS0tunaorKxJoWfaTG55FUQPWpNNXrppBORwyKSMjkCImQCdCRIwROjb3ECOg5a7mCEEWiATqfX+9t/5uv/9mfPf7NnXIQJZajcRzHUAUTBVENIqIqKlEMSEw0Wa6YJ/dmXTVKiatAQABPRgaewDkuHGXZm9/81l/66Z91x+d/9+mvP/HkE4Oz13FrQKMKRtFCBZVBFUEMgsmoYkECiONQB3mWoiIpXQ4BsUbYMLmqMYEulDZMA0wKKDQ0IjJi1QiUDg1pFmFTzRZbxerSxpkLaSQkQkFUl3kkkQDOc9aqghiTd5R5L6ZZkbc6xdnR4ER+Yj5rDfvDUFU4PfMDIKX8WAABQpDa/4H71D6ARCn8Kp0n68RfvbkIZWIF2CcYa35WZlsCad96aLafIXhZCear2Bj2fY+9vOq8URyl0/L+2alGp19BGujRO6ThJP4Wb3IIucU0PQO6vSoJlM1IgO5wKkjvfQ1P3U7M9axbeKb6xshSLYTRwaQK289BELi2e/NPvK1SeebJF7RSnEjcEHYHu1HCQlZkmQueO4XfQxiU5RIhG5CRCDIQKCKghoDGZmSAwBmAAmrv6vWVhx8Yd4s4GOatThyVcVzWH9m6PxG31jfufvPrwZHESI4gilYjJDZTdOy8B+dM1USkrOJgCAjIzN5T7jWKGaTHLPvDYr5djcu619A5CNbAgAhEtY5w/2Sd8ujtwOd1cn6vs+ymBweyA4VB09x/258ClGKbDU1RK62s3rabGGesQ5MNIKVozmAYNe7DzX1C7KbVkgBIxMxpREhh/amxi5jQwJPPnM/RA6ioGVME+NxT3/w3X/3TMxvXyyihrMpxKTFqjBZVYrCoJpYEP2nhT+ZlIJoeiJtjCng2BmQ2MnCEntQDeffAvQ//8kd/8d5HX/eNtWe++qU/vfbkGbvRo34FQSAojqOlbB8DFNCyIjVQi6WYARpqJaAIimaGyI3CgQ7ewcw1rWXTur4JsozEKQZPEUzRzbWOv/H+Gy+c1TKAYwRUA0TrdFoqNg4ha7diNCMggoyddxzBTp9cXh9XZYxFK2/5fO3i+qgaNzVh2oS1NfkrqPU/Ry6gt390n9yqltKEXlsO8q/h11TM6m6BYN189j+kJ01yinSP1AMT1DUOBzSOdS/uLR5OZn7jbeyccPMU/qbF10zqjllssBeQOkgGrQ4TbkJmbNJ5QIcNX5o8PaYR0U2T9mZfJjeud9SjkogMiIAYCIrFzjvf9/bdvf4zTzwPymA6w7DpYDQYDocL3U6nyKtRNVdk645H/XEFnDGWlYGaQyhFwNRqdzGjmRGpCrI3ld0rlxfvObm3tR16AwkBHKEYMUuMqaN8uNfjVubaeRxVqg4MTcwvzIOvAERC0MHIVBtZm7m84CKTELUKafQGI2K0KM47532sAlRSpycBEqDUCQqJ3T1KMWW4L7hNBSQpKdQc7W9TmtAFB0cLBLRaMJn2lRTOPLWAqYEBSioHM1JsooKsJgSUkgAW0Iy4Nm1N7n0mckSmxowO2RExUoL7k+6T0Xl2mXcOGUSQwLE/s3ntX/zFH//Fsz8YVKUECZWGKkgQiVElmKqJaowi1uRWJK9xElzWtcX1UJKUsp6BTT2BQ2MClqVjy598/8988oOffi7e+LXH/vjs08+OL6zB1giGQcsKRHEcYRQgCEWwGC1Kqm6VKiIwilrUeprRJrUoGQ5mddMp6TIRNogoDRVAdQgrpJIyUECHIljA6Ufu27q2FvpjIibniTmOq7zg5W7nxvoWIYqIAJNDR5YhMoE5XFqef2l9w68sz2WtnPOrWxfHVQDkOsO6MXIAIIAgsiUOxmY0LundVm3KEG692tyKnkWmV5wF1KQA0QGm8y8J+5lhGo7oBG74NkB1dwhs2YwWHhutvR0lmbHblAAdWtBfzeuehEO9bMRq81zN9r80fFmNv5ndYkds2INZdfAkUKauogWmzuri2z/wtmtra2d/dBYMgSI0aeJEqGhlNdra3rlr6XQ3ywaOucgdQ6m6g9BySKpNQkV6tqZJyBgF1OqoaYRqOOxdX6c8kxCIOUkK60AbNASMVTXa3u0szPfitssLST5ScnE8sDiyyeEOiRiMGRDi3kCS/6iu0QIDMJEwGHWW5neuryMQKBgBgdVJH5NQcT0i/s9MmV1S5zc+I0VMGJKQoapRs0AJAWETCnaEInq/Pc8k/SOmEcxAxcQgVZTpYQU4H6r0ISawWvSJRA7IsWMiT9ywvkSEDjnnzDtvpqLiHA4l/tn3v/GvvvqZi7ubQUMcVRrFBCSIqYCKBgGFJLxRNdG0j4Ml9TBzvQBRs785Z2SYsTmAgoHMZfm73/rOv/XJX60Wu7958RuPP/PY3rlrcH0Pd4ZQBqjMRgGqaGUFQUnMQrQotdcuxNRwb9qorBLmZslxNnsL7DOskHcak9EpSYRs/wCEigCFv+tN9w32+r2rG8TeEHyrZaYwrvJW6+F777pw6TJw27c7GgMROqKMiFRXjh+7PhgPKp13vNLpLmTt729djxLZO52BV2clJQivhcf2JhDQX+LXX/LxQierrts/T82kW8y6sOp8QQUwsukUXSO5ONFnp34lrD9VSS2gTaIv7Gd4jY48uDX8+yGiBmt92TTXYoopNVZIbbJB0GYfB5rOg31Jo7UWqc57RE7GGmvaCvEoQKvhRerv1rpOkGiqbjIz1NqCZWQIhFxr4tAJKbCtnFp949sfPffSxavnrtYmV607BJo8LyuRLva2H/QPHytau7brWu0sy0aEu1XIUp6kIJEj5yRY3TMPalKBChGrRUBDzsreEIdj3+7IsKQkjYwVJNYDkNitX7i2eOLY7saOllElmhm5qp6hgNAxZT7Fi1oZIghhY7Vv3NGmhoCj3jBfXSQCjTFdDEUwUWACRbBU+K4p/K3+/NVF1CQaCevE/Dr73TS91/XRw4yM0RiAFVKgJ4IhERlRPcujqopZWvdrjtAUDamOzkxv81TGrtAQNcmljLWsHGtpP9f/xeiQmJAcsSNmYkZkZCZCJEfU9jmhExUkBHY/vPLSv/zcH33n/HNjkzLEqixjWVkUjcYGICYxmKComaKKqqFMO5EBHdftIoRAaI6QAFDRoWUAOUHXvf6+h3/hw5+++6GHv7r2wre+/cTGhctyZYv2KhxEHQQIESvRQQliFgUUpRRUY2RQkUpJUaNitFQsXNOoajMZNbP7a6r6AjOiLIdqaKkBulF9I9VaKkMwlOX77pIybrx0CYCBGRGyufm9tXUA9I7vO9EFA3N+NBhT7hyyZ2LP5On4iaVv39iQPMeMl9rtoqRzF6+B83VOd2L4UtYQULKjEZFMeCHdb9I0OKTksSMAIpuxpBjBTEBsnZuvk2jA/Y+S5uup+6E+rc74Bg7IiOgghG7T9ZaAAFXVJgjKkbPnkRr/yUJ1IJfyiDD/Wc8zMAC4myJlqPsvVT016z5dC9ZhRn/JQlebIahxxpqAk3Dmg6THARCPmlCTm4t5X4Nd3Gbb4kiUEBydfv0DD73hwaeeeGbr+lb6wCGCzcRUpP8RhEs7Gx0olrK2ASx3u84REFVBxwieuEQUA3IOoGrOHIoIQKBYF+6hGRiZBB2PUaMESdp+JGJH5piIBls783cdZ2KpxEyBCUy5yAAFmNFARSwEUEgxbop2lF8CLUQsq9ZCd7Cxe8QJabKZzih/Dr4rCOSdxDgZMCYgHtosD1gT+0dd94b2NTNVtVSgbGI1UpxiGZuuYDS02ayTA/cBWd3YldZ6h8zMDr1D9syOmNFl3jt2aGai7N3WqP873/jC73/nS1uDngCMqzKEGINIEBOxIJUImHng1NoWTSUZmxMamepwJlM/OyMFZ8AERJYReDp5110//9M/9663/cQPhtf/0ROfu3LuXHllA7b6tDsiQdkd6LiEKpIChIhqIGapbIdQKyE1UrDkJTFIxaOACKI46QvZJ7meWfhEyZEclkcmyg0VUOdPn/TOrb1wDhQ4cwI6t7ggo4GFAIiONEdpFb5PCAyqQuSYcRj7Dz/w6LX+2LUydI6Y2j6XUF66fg2UNJHxkGoOJho+M33Nwulf7TR9K3fUXyquf6dfbn/r/E0Y2ikuXxvhmh5dnaL2Lw+pHXH8v63CmSO+h6ZXnibBbbP9nHhY8jWxJjSD1sGQyNu9htacf1PIvh0I3K7NMjUSnfSFTObQCn7TO99y/NSJ733nh/3NXbDUPjgdboxo0jUIBBc3bmSAx9pzZagWllbaRb6NoFHHYAtMjmlcBXbJuJuGbjZQRAMUZATj9OcGoDGCGXmX4iiBwGLQUSVmoFF6/aJdDMZ9YCRH4D0SAaFWZToW1U0joEQIQAkjqD8DNoXF+lu7nbtWBlt7mMKH6zgeRXam6agFYkpNuUJ91hIFhiTCUUnRuZZyYs2MONUmGKoSEewPZE6HD0QiohT6L1orKCUJ2MFSbHxjIhNLNY/JDDlBscGIyABSRH+d3UbMRIzkkZnqPSBz3qFjRIfcyTuUsmOQhOWbz/3oN77wh09dPhdSMF9ZVSGIiIRoKdRBQFIctYmKKkCwxh+uSsjAqA4MLB0zNFl8HZlHYO2uzH/4Ax/91Hs/cs3ZP3n+q2fOn+lfvAabfdwb46CkKmoVYJRaXCIiQqjLwtjIVDQETPF4CqhkUawO7k99QZb6GmfUc4elt2hVBFE8YL0yI0eG1j6+zI43XjynYugIybznfL6zffU6OW8M/cFobX0r77T2hpGYKSOjKOjmF+bvfuCe73/v+6uvv29gsro818787tbudm+nnusILAqYpFxgE0VsXB6zSb37FhvUOxLX6/4o4v2ZY+nRmptdD64xiLdcg3U/73Uk23oby86P4es2fQAHU/TsMJz08ln8P57N2nDGn0373G/7k6VnAEScPdT8GPG4qWhauVO89yPv80X2ra99e9wf1aKL5DgjqsU/+94Zf317XSQe7yyMqxIZl+e614kUsRoHygvPPFRwxERkIIYKyGCxHpZSyzxERAJCohwJQcXKoGWlOk1nA8Thzu7cieXhsCTnzARGVaWxPnDjPtJ131uo+1wdSBSGIwBzWRZDsFgD2enWwvputImgxaaFEEap/osJJkWhiZFRtSD13EBWu3O1Ttc98I4pgIKJajRNXcH7n7AZJMNYrUO2BEk1JCdTulS1lp8pAT7kkBiZmRy5jL1Dn7ErfOaIEVBUzdHlnc1//eX/6U++9/U9KRVMhpVE0RBVVEQ1KEQVq5P41DRYstYpcCpbI0w6OoIk8kHHQASeMGdDy4v87W99+y985FPaKf7dpcefuXxu7/J1u7GF230ciA7GVkaIYkEwqI3GiZvXKqKZyzIN0cpAQCpSS2mipFp1U4VE5jOZCtRRd/vujOmclKadzEMVpigEAhAqYmt1yQS3z11FAPSMTDGOVk/fO9zcsYjgCAE1lG97y1sfu7y7Xm47742NCqco73nPWx67cL7yecWM3o6fWunmxdr1q6PRENlArAk9TN03M7E0lobIvxqr7Wzs0Y9xiYPZSPqbPg979RsATjELMzr8wuwQMz4xF9DsLL8viYNkRstGB478kFJl96H/dMutj446EzTKMOPpXjUbXjib8QrUQJoTABAPvIqbhdARsFIK4AQgB1i3FtMs9pcW31rCVyfmFovzP/2pjw7L8muf/7qOmxo/SGmphNToPdKPUuqohq3+zlZ/d7XoZC47v7XzwMnjZ589GxEj6NAi+Mx0GKO6LAvVEM1AK5AKNN0TaGDIjTkqBqmiqYCkXAFFdKZKnskXw71e955TCCrjcTJepfCDmnuFODnc1crohkPRpumifhuixp1Bd2Vh59oGopsEdyVwPSHZBprGeXSNWQRTfa6Y6hQAqXWgCZ11nqjTyscjIZhItyIAq4FYVARBUAQBi2ACJqBGqFETrk2AaqSgyUKVPsCMoECIwESAdVcLETESE3nyTJR2Ao9MTJ69Y9dyRYs8EolEdDDS8Off+/ZvfumPz22tR7AoGqqISiIWgqqqxmgilswKAlHVqO6VZMciAmDg2JiAydjQsRGqJ/BkGXE7f/D0/b/wUz976qH7v3j92e9++/Gtq2u4N7Dr2zAorTeCscE4kqhFgRgxSCYQQ1BQdmyK0g8WDc2bCBqjQhOQalhTZtxs55gAwv1CD52UlqekP3SFheZ7VIEQmP3SfBiH2BuCGheZMUhZzi0vmcqw1yfnEimm7J968QJ6R5kDsqzw6OyB1z04Ynzp+ka2siwOs45vZXkOxdPra5UqOGcgtcyUMR3tkDh1SqsKEWkUm92pJhqq/QBA046bJLaWgsigpjjSK9qHv9eq4yaFHOzIIByaUXzMmKDhkPJnknw1PTjPrG9ToxbdHgqyD6u0m6ck26H1c/ZU525XqPOqJvQfJ9l9UEE0CWz6cRHrR0a93oRKMCBbOHXsF3/l565cW/vql79ilaI2JHlzyTVKnUWRpi/VFOe7Ox5dXFs/ff/xpYWF585c+MQ9D3bb7aEvpaRhiF1y8932zsaGYyTOpBohpmChFN4ACIhiMh5R7hHNVLCWDiH63BVZsmppGWIYw7DKsmI8Hpg7qLOkQ9E96QporbQjaPLxEXm43Vt86G7kZBeyia/CsHHh4FRsNRkhUzQ31iiTS1qYup9LhcgFsV5/6L0HQnbkHAGBqqApGqFNFMeYtgcwVY1RRUxsmtnTaNaYDSjRCHWqfgP+OMSU4pmOVinIzXHmkXKftVyeUWYiEiJm/tnrF3/9s7//lWd+WJqAUUh4f0wKVo0xqorEAJISRdUUFEBELYkUqNbRGRt5NofAYITIbIXHnE4cP/nJ93zkg29/77Nx69ce/7OLFy/GG9uwts0BZG9k/TEMA4wEooAhhUAAFiWOSwMsOu2lu09ff+pFC4IJ3hdJ14aI0FBiMAAi1joWe8Kd4oHcrNkcF+fybOn44Oql6TEBkbtdHQcZDQGMWx6di6OBa+WdlaW1cxfq4l9TYmdez169urXTByT0hBnPLxSPvPHBz33/R+By3y4UaGGu0/G+q/m5y9eAHAABRECddDTNzvsIplHgyNiBWyxFOBNuuf92xn3mLPvxz/avKQmAr+4EcFu/RQ7FObwK61a9CRPB/kLtV/S6qUGijk72sINI/S262fEmIKFNGsUbn0E65cyeCBvhNiGArD5wz6/86i8+++xz3/jady1EkKaKbfqhlFR315TbqklydOFIwvntG6973T2nFhd/qC+uDXrHlhbWrm4CoRjk3o7Pdcr+bjUaOUdSKhiSo1QUZaLkvWoEMC3H4Bgz58nnWV5KRFUpy1hWWG+UXO0MllaPXdsbziL7KRydbgIPEqEiaB0BX78TUoVyb8C5l7EmlsAsnWkS3AQGmEiRRq9VVzGjmaki17UAKZmnqTaNyM6Q0rWBGI3Ro0vBQSnyJ0WhpnclMd2NB60JQU14FhHVxuxEKNSEBGEqasck7nRInh0h5t579g5c4fJ2lpuaSQTmnla//9XP/9bX/vz67nZM0qMYY5UIXxAxNRMVjWKmqbZ3KpeuPyEWTcAjIIJDc6CsmDEwQe4XV1be+7af+Nn3fGw3t3994WtPnX2+d21Dt4ew2YfdPhq2jIa9IQSwoFBGACRCHY2lCj7PybvYH2+8dBGqRPaaitRtV0apPYKJidlUZ1QrqciH9htOxVIIEjMCi1KsqpqyAuA8p9ybRhmVSMi5R+/DYEhMi6eOb12/DoJEyWBAxNaaKwJYFZWIfOGLheyNb37dd557aSBoDot2XpoWrXyOXB7tyrWr4B2o1v5BlSkUaensrZBC+cSAeDYyb4afRkoyMmxwSyLUtB1OpuKXUZPWEURNHOERaZ03YRD3JQ69GpzqFREAL5MvZHZ4A7jTHIzb+fpxMuOH7b5pD0C9pZv3Vb00u3XDMDZ10qD3v/7BX/qlX/jKd7/z+HcfB2DUlK8yzVS0/T5Ysv2YNcHZneve+FR3rtXtPr+x8bpjy8/jGQGQUJ28+xSU1d0nl8+cOQ+UlLqmmJzrqcVXjBAdcJYXC3ORHI9DtTcIZWUx1ikdDV+9u71z+i2n6dJVm0lER7zVoccOXUtkAvLl3sB3ilgNEmKLlDptjJgspaZpSthXYwYzNcHJkE4gMSa4U0NE72qlsSkCGxIAKZAqxqjsvc3UwNaH6mQFxhSbkBwRSWfHqaaM0m2JlHJJiREtbQCUenp9YmCZMvaOOXO+ze2cnYaoZMb8g4sv/vqf//vvnnm6ArMoIgJiMUoMUUTq5kRVUVERtGmLpCHUnegE9ZbFDATg0BjBk3kqunM/8ZZ3/Nz7P5GvLHx+7ZnvPP7U9uUbut2Drb7tjqA3girEQUXeUylaKQRjBQILgxEDtubmpKqqrT0LgFYhO5V9gdbJIUWOHLswLk0EatgT0erIk/06L6oRYSRT0BClHINzYJJ120ggVaWjCgHQsSvycm9AhIunjg+2d6vBiMgbEXpvAGqYFTl6b0zsnWu5ex++d2c4vHhtfeH48V4I3rsBadbKF/LOsN/f2t0CnkgF0s2hk1wvazSP9dJ8pzM6Hlr1pslHdnB5scOlIa+MMPhrd5BwB3bLmy3hOvsS9tu+bkaCNGcstdnpGGb4AGtsZTWD27R0Y1IWHyCf8UjYh5B04si1SUcf2y02pFSRjlqrwBvuAW+9vje/t646hbqUI+Hg0+cACoyG8oa3vOXnP/mJz37lq0898TSkAFupWdDJejqFDJO4RXWC3gOZmD176VxZxqW83cpbN27sPbw4320XVX8sGoR4sD06eWLp/MWLEgWzTKuK0krKbI6QOSsy8hlUseqVob9tISbSDBsdTvp2AyjLgWnZXmj3t3cnpEgS49dNxelTYEk8Q5BAdEyZjvVrd3lmMUqUVneu7I9BIcX7oIZULmAAUOs4EnMSU5W5gSK6rGiV1SiJ0JEhXREEnyhmSFGdpoisSIhImDgNQkUEixZNU2xT/U4QWupFrnkDxPQgZEaoiIhsDjmt/kzsyBMlFSJnmOXsvfddl3vgEAJ7tz7Y/Xdf+/xvf+uL24NeEs+YqEhy9opGUVVRU6WoMSaPiWGKzpmeOz1isvUyGRpkiJ6T1fiBex/4xQ99+pFHHvnK5nNfe+yLN9auj9d3cHOIu2PaCdIfWxUxRBvFSgMpYQCoogbRqM57l+VhdxjHJWoqMjZkIpRElqpEAGDPzrkYQlmOQVM0Vp1pVTfM2IFFiwEAiOvMfQa1OHfyhMRx2R/oqAQRQ6PMc+7DYIiEq3ffNdjrjXYHxE4JwXkkAlDwXDFD7i0jyfHE3SdOnjzxxc99tXtsRcmg8CVBPudaWXY8X7z4wlp/OEZViwppU22CtxNnZEYGVqei1zH8dZrs/kAfmzT4NOUBVrttJrJFpLq9zJJbE2dn5KRn27/OycyarjfRgB4S0SSCxWZPA1NGU9Nj1lYBOoDpEFPdA9J8v8HBd8rMbrE54SFHgpkBqPsr2nhsxtL9PwN47fDsMImQhImufEL+EL3j3e/85E999Pc++6dnXngJjFJ62YyqZt+V2Ne4M3HhqQHApbWra73NuTxfaGdXPV/o773xoQe/cfU7YLC1O/TsiqL74P33Pffs84iAxCDKwLEKKXMtDKokxASF5Pe5WQsxGOze2Fg8vtTf2p49PJF3iRDWlPKhkzTgejvUKIikJgAQQkw5Bro3yLK8HI6aDPdEvqUfIzQ1wmbgoiaN0KrRaJLmVzPks35UPKBOQds3Z8xu0vsEQlgvP8m0R2k1ZkIiSmU0jtg7duQYHde4P7c462SFd46imoPo3eef/v4//czvPnv1ojpCAw0xBAFLYamqlWAUAwgmUWKjkq1fCzElGAQAwCE4MCbwBJ6AkYjuvuvuT7774+9727ueC5v/8Kk/O3PxpfGNDdjpw17JA9G9UvsBxgGqCCGiJGuDgoIFg4guayFS2RtCTIh/EhQogiGiiKb+S99uEVE1HJs0XZI28zFsAPGDKwshebYyIiAwdZcXisX59RdvQIxIaKace86zajRCppW77hrs9ga7e0BpV3NKAAzoHM8V0MlLsMgwv9J94I33f/Wr347ArVaxOS6zE8tjiMvzy4s+P+HnvnfheyEGcpwy5kxnPRs4/Uzs76qub8Y7XlF05lZ8BfjzjyMpyG4j0eDQueKAr8Ze/lW7l0GdbonvNxl7++Syt6e3nXgwZ3ZO1VcMGTVlMjd5ztM46BRIiab7hTv1X4DdjAmoq71TskhzpCGurSmTRCAEYHvXB977sQ/81L/9g9+9fOkqqENT0lpDAHUROc3O/qja9BUnl2uSYCEAbPV3n7986eHX33+s2z3bLs5eXnvo9EMP3XffmWeeX7ux9vB9D5y/dOMTH/7QjevXtze3Cdg0ZS3F2tVphsap2nCScUR1BP8+nBeM9jY3Fu89ybmXIE1bAkJUIzNNQaaJRJZJ5wMyFnkxGo4azWiiY2G422stL8BgRJrSZ+vS34kaY/KmqAar1aJoliwGUvs8GS0qegBEUSFk0KRANzUjM1VDVaiTc0y1CYZOFSeJaMXmUIRWd6YDMCARJ72/Z+eIHDMjO2DnXOZczlnHF0wkIuDzc1sbv/aF3//zH3xzHColCONSVQFIxWIUEQkhMNTymihiExSNyeeZAYim8hZEJvCEDiBDcAyOT62c+PTbf/oj7/jAedj5Jy99+ZkLL/XXNmG7j/0hDobaL2UYYRhhLFZFipryfKAOwHZkzK1MxzGWJdZCu6SIMwLUShKvhIiYealCEANDQgeNG2ZykoY6rONAdRaQcyBiiL7T8gtz5WA4LitTI2IzQe+QqBoMuJUvnDje3+6PewNkT46RScmQCR1R7hQid/LSzBf8prc++t3v/WhYStEqgDgAdNoFF7zYbZ/MO0Vpz559EZi0piXSJE6mRoiAlF4D7BNTKCRuSc1uiZvXPvMjlmw7sJohoam9jNnM7I42ADvcsn4bveu1oumo1Xjqfka02/ztk6wafDUnAHsNSwx+3FEYOOPfVrDXQCNkM7HVNtM08N4Pvu8n3/+Bf/07v33t2rUkNUQRQWn2oNniNwVqhKea6GUFREvOKQAACBK/e/7Ztz36yInuQjt3gyL/6pNPfeC+B7ev3dja2FKAjX7v+vrmJz/60d/5vX9fR69JZGaNMXW/Ya2LsaOyqJq+FAJAjKMRhXLp+PLGpevAbkpR1G4qrM/LE6+FGphVWk5aHif3QRLguCKLo7LxD8LUDVwzctj8f5p11mBKxWAHpjoNx1NN1TBmqgKKkEo396tVzEBMxETBku5ogunWwX7E6RU4IiLniB17QvLMjsgT55y1ssIRgwEBDVH//LGv/foX/uil9SuGFCVqjBqCiYpaFFRLft5UNZacCoiokBpUHAYUIwSH6AgcmWMuHLUcsi3OLXz0rT/5i+/86UHmf/PMN7/74uN7a2vQG2O/pH4Jo9KGYxiUGNHKaFXEaBYFRDB9hKuABMR57A8t1v7ElHwIIkYIai7znZWFvbVtMNTk9kqx5/VHcXoXKOJU9DOjqEFmVFDTzuqSMZU7PQVwC3PApCLOOzAJVci7nblTx3rXN8pBAGB0DjxryqXKmDxHDcvHjkHm+iQf+5mPfO+Jp7Y2trOiPdftDMpxNtdyjha7na7L7+2s7O3snL92GYhA1RJ3vV+MfovR+BUtSdp4Uv76pH7i7UsZDaeRbHYTtnL/5jCTBYQ6fbMNZyffCfJvCjRjAKt7eQCPmJGPeHI3OxPUla/p4DntCja8yT55k0OPzqR+1k/Yps+nXv4m+cuodbMEEzRNI7iPaUgnyBkCeV/Oz+TIYknc1vyZAiN4+MBPffCD73nfb/7O716/fB2JUyWtzfgUm7Yr3wh3a1DI0BK8AkyoZEGR2AjA+Wcuntdxdbzd7bT8bp5H9t9/7rlTp07v7Q2HoTx1371f+sZ3/xe/8EuPPvr2px//XreTW7SyX5oRTtqyiAwiUM2RNB2p2qQzJXsHmuDW5Wt3v+HhjcuXcRq9nKgan/TgdYIOkpICkqHWOas4lXSlQ3rVL/OFdhiP02Q/IymcHrRNDMklgMiavmQizLO8DCE1TqsEIiJCU21s0oiWTi2oKqAxhqgGBGx1fkRChRGZCAws1hUnyIjIRIjoiBnJEWXMSOTB5exzn7d8QaYikX3x1NWL//RLf/iVZ384FAGkWFVBIkQQMRGNIZqimiKk3i5KZYWWpmlG8AyE4BkdoSNgQs/Q8q7tO932ux9+699458eWjp3444s/+OyT37p++bJt9WBQ8TjooMQyymBsQSEIiEEZMRiosSIIaVQLwsSmFjVCaAg2Sws5GlJSQnVXFv1cx65vNUqkCTpUI2KzN2raIgHNQFJ3ULr5Xc6d1eVQVeO9HlDdYErggFlNVMAX7WJhcefKWhwNAR3lOeVeUvAsMWYIGbg8X7175fLm9sn7Hj5z5cbVy2tFq83kkGBUhpW7T+Ye7u52jnFxOpt78dmzg9EYiBDJUIAwna+IMMVsN04PAKQ61mrqSN+/TMykGs+YRKn280/uaEzv4EzxR7NGpX6OtE4l3PzWMpRDi+9EcUizxiloepJSANY+td1sd6PdbAmkhgTQfUGot95VcLLI1mIZ98on9Ndis5xkct5RDs/LKPFv9kSPyhy1AyzErPH1kIFB9wVkTVhcAAYo+COf+OgH3/We//E3/831qxuEmUYBk6PFYalrCQjSGq2JplMk3jfGGADAtfW1ja2tu+eXTnbn9jrjstPa29obX7/GzLt7u6v3r2z3e4899eSHPvSR82cvjffWF5fnZFRJEGwyGxEgmXIt6oxbRqbvgKQTNO2sb93/tqwz1x3ulcj7n7pNL87Bi48wK8NI11pC6dpLuXWqwahmYZugQLIEU6eEZoXJIQjBEA20DGNFQKTmMljyaeXeiyojMgKoghgpiESVkHRDyeurU3caGiKSAzQCTOFuTMzkuI51Q08uWXy7WadgH0QMsWf6e1/649/+xueuDLYrFRPQEGOMUQUEokiQCGDUwD5EIKqNlhLAMRAqIXnHGYMnzL165rabm+u+7f5Hf/EdH33dPQ99Z/fMP/rOv3vm2WfC+g7slTQOMAo2CFRFLQNWCunfqiaCAkQMolpFi4pIGsTEMCPguoOXjNImbKaoRrnvrW/ZXq8BPQ7cX7dQsyWSUCjjztICZdlga0vAyHkFMzEGA8+xqgzAtTuu8Hvrm1ZViIiOKSMBSZcCPQECOFy95/hYwsrxhSvXro2GZdHqOHZZkUVAbreYbGWhyJ27p9XpUv7k+bOasEqVQ9O9wWuSq2y3odKZBlDDq64Hv0lfy22v3UeN/a8BAONujv7TnS3wM5xBkxQ0i/gfOivUO7DdBjkz82a8Ys8BKiIDWL0UTmCzg4cmnP6WNAwQ7kMPcXq2mOL+hfvZn/vUe9/y1n/2b3/r+tU1NG+izepv+5uDGu6h7hmbOY+rglKSaoOj+o4lHoxHT5598ePv/8CDC6s3WntrGWnGFUGMoVrrj46fKFr5E88++/BDb3r3Bz72F5/5g531vYXFRefHw90eYl10kvw+RKDTO8qaEEQGRFBBRK3KvWs37nnjw89994kEE0Mt5CdrsAEEQCSroXwkYsi8GZCJ8OSigoGVe71sdb4cDtOPalJeozZHEMNkyiVFMjAgYjUFw9ShZvXtlxK/BInKMrDzMW1jBCCCMRrxYDAMIapjAROIBrFuriIhSlOhEVBGDgmZmdE1YQ/kyXfyVte1QDFIjGSPX3zx1z77e9956dmKIMSoUUVMY1DRJDlXVVPTButHQEVNBi4gIyJ0qSyGIWN1CIVz7Va7037o3vv+g7d/7AMPvO3p4fX/9qk//t5zT+xeugrbA+iNYVRZGa2MOBIoxcoAQVDAYgREzjIws3GlUUwNjSBocuSkeO/aJgWKSAox67QtqpSVqhZFS3OqpExtvWjORNLsjzr139Sf6vSORwPVzsp8ttAd7eyOd3aQHfusfgdBwSI4D6JZq7AYRnt9UAFm84CZUxBkNgIkElD23F2eR0eImLEf7e0iOyZwbHmeDRRa3QIhLM+1RcPpuUUcy9Nnz6DjA8g1EqVIqwPrEqc4I9Vbj763YAXAXh78IcTXJHjuiE7g2wbSG6WT3cZibK9iA3jFOyre6a54hKxzPwn8GmmEUG+26RvMVkUdGo/wJsc6nHmyjn7hZ372g29913//m79x9coNMrYooAIYj1DIzirr0xKfGs+l7rdLayroVAljCN9/8dm//cGPv+nU3U9eu3rNoRFHAHRkgdYuX1k5sXrlhfOPPfH0pz/2S5cvr5156ttbNzY7853F0ydGu71qNFbVFMEwo6CwQ3l5hKpI/vJLF97y8Q9R7sGoIdkMECjLNFSodepvnRiAZpDCJlWa87c0r7Ts9fOVed8qYn9cHxGaWg9UBGpOAFOFT+P2nLADuE80xgQCEYHNwJQpKgVFoutr13b6OwsrJxqErQb+GB2ACiKAMhAxOXbMzOgdsmMufNZ1RU6ZiILDa4P+v/3Cn/zet7+wFUZqEIJoCKamAjEIADBjkBhiaGA9qw9ZzORdHSvCCBkjkzmyjKHtuZU9cM/9n37rhz7yuvesyeAfPPen3z/z9ObVa3FviLtD2x7AsIJRBVWESqxUCGKiEAWkPrbYsJKgKIBCIGJRJiY3C0aOQRUBVFFRXZYRYllGUwRgNXRZVo2rOs2n6T66Ga8Haq5wS6eOxVjuXrmsyuAcAscqpoMUEoiKX1zWvV4cjTRUgIaOjQFyUjJEYseKYqg+99l8y3eyxZWlfn9QjoKMpdXxZIZgzqOaMNup5TlDO7m41Gl1rl7evLG1iUwmBrdgPRs/5ayl61UP5UetG2Z3vhDZbRITd/a40zgge03GfzjYB7BvvtY7YmgRpg0lkzaugy/P9vUNNAZ+myZq7o8eROMmr4QaxW4K86IZxEghuURwn9cOzSWApcFoUtdpPbcm3UjtkqT9WI/Vz7uemBqbTE2HMgEikBkqMIPDn//Uxz/yjnf+w3/1G1eu3UAgSCthoppxhus0nd29DRAJbbYwJgGFZJCsOkg1AEn0/NVLu73ew8unVua6z5MpIyKCY8ry9c3du4qsmOucvXjh7KWr7/vgRweDrWvP/ai/tePGo+7yYr48F3qDUa+fHFcASEiKRkhg2qzw0oTl0XhvEAajE/edvnbuKjaQvoqwIQGZacrdn149kGalRgKHM0oDjVqu73WWF3f712tvNNY8QrJoIWhyEdRlaHWv2awKG0EjpH4uRp+5qvbdAqiSAkfJM7fb233m0tn7jp+E+gqiIgIyoQKksE12CC6ZX9F58p5cN2+12JOSqpYIn3/i2//sz//ghSvnlTDEZOnS9G+NhgZIGKuQmOlkpECkGlBlxIwNlBiByXJPmTdHlNGxk6ufettPfvotPzXI8Xcuf/drzz525crluLXHw4DD0voj2B3DQCioBYEQIESQOlkfFSCIRGmEvAgCKA2RWzP4ii6zFDLEHlWkDHEkCIxIZhZGlXUzUANjICBkw8lMXdcAQN2bLZTRwolV9jRYWx/u7mFWIDsTUQzIaAQq4DjL23Pss+FwCCrIlPwgxrXHjTyn29HnvrXQxk5+3+se7O30ettDRc7It5yvVNqtIpIWRZbnLpsrnMtX23MI7qmLl8aGQAwiCACkSbpnda8z1wtCKurF5G3WOmJHtXYCgh2B+hrCbHXYvrw7rikQnf7gjP7HpDGuN9+jNcSYnHNTBeNE7NFIBmny2xCAzOJssvn0aQjear+wuq9h5o/ubNub7QWbpSJu8wTw2oftYa1awFti+nb0E7gJmj97evDOhRhm6BSbKTaYVHrZrX7rBPKevEmp+4UIEIEJHHzyYx/56Xe//x/963916eoNAlaJpoJpf8L9EtWE++OEsK+Bn8bU0dA5YsjYZBfUU/DWqP/k+XMfete775lbcrnn3BsTOm/BsN1Zu76+sNDZ3Bh++7FvvumNb3/H2z/Qydy5Zx+LZX/n+jV2rlica51Ykf54vNcHiYoOAVMgAJpNMf30NJy7+uK5e9/8yPVzV5jZwCRKvb3PkiZ4QIyRpnid+voIAaDs94vVBd/Nw6CCxsAzPQkDpoohE6sph5qsq4E4YsIsh+TEYQpVZQAAbCiqnG4uFVGwP//+1z/xjvciE0YkAEaaeAGZGQAYwVHmyDvybZ+3s9SrJsbuxbWr//Tzv/9nP/jmMFTEJCHEKAAmMcYY0wqJgCrJO0bT7gZEBUACnznKHOY+aoiONHNZnt17/OSH3/Sejz76/s5S58trz3zmse9ePHshbO5Cv8yGQYdBhmMYlDAKMIoaFaJBrPW7qARBIaol+0/qvk3nDqJZ4QYogKRowjoGu467npQrS6qYbCj9Q0MnEakqQOwuLxbHlsqdvd1rG6pA3SWVCCGmbHAzI3DZ4pwBjHp9L4bOgRhZOrghJtEOkQIyaN7KKXfcyV73tjeWo/Lcc+dc3sYcW+1CAZig0/ZbCobAXY+FP760AoZ5xY+/9DyysxmocrJgJjbWQKnRPN0EQXmZwfo2coNeJe5h00w3g/2dATMcGv5VhZjeDAK6De3/nW06E32OHhRvNb7Z2YGf9v/JrCe7iZu+CaOg++E6AAgx1J29003ApvRqehw+EivECTQ/fdPSOYAYEJAwpbR/+Cc/8HPv/cg/+K1/ef7qNaYMUt2KWsqsBTXg6Tmt8RNOd+MptZQozVmGvmk0Taf1SPq155/45Ds+8IaVk/PdzqgzDK2iYMdMve2hIO9t7Tqf31i/sL1+fam79MB9d88v5jcun93ZWBts7wyubxC71tLCwj3Hq53+aKdnoJL8vYyNOauZkAQ3rqzd/843t+aK4c5w8mEQlaaUV/dprvbVXqZUNa71TkwGOtzZyZfnw2gdk6Ta9mNQBKaKbGAKzJxnhGgMSrUvw0wtigKACDmHSAZqAkoAYsosIp75y9//1vd++tl3PvD6KAqQQawYadIcx4QOmdG1snbh84wcmAHBXgy//7XP/qsv/PGl/pYhmWmo0uxvJqoilrzZgNJAzOwIiDWRrQTMzJ7ZM2c+OooA5vmeEyd/5s0/+ctv/nBncf4zaz/63Dd/8OJLLw021rFf0TjYoLKx4DjSsNRRiUEtKgQlNYtqEUDVoqCBCSKipRTkWutBkzMWMoKogaoEcl6jEJkBmkwjLeuGtWh1fa7Vn/yUf9eIubXVbXWOLZnY9pmLEoXyFrechgCqYGhqzM7PzwFRHJWxLFur80t3n7j2zB4gKRoYptxZo9rYl7dz9NA9sXjPIw/293rnnrtQVdZZLKKzgEBqqysLFbqSjJ21Wlmn1fbeMfNwMDh3/YoZpeh/xLQBStMFX4d8S+Ocn4FKdar6u0kyDxHp/j6JlxlSD/ucDi9yt80MvKpN59Ycxh2eA+6cA8BDZOwr5Nn3P+Z0Rr5F+Tvd8kRyII+bZqB6ffnXAnhbTxz3BUSnQf4n3vaO//XHf+kf/v/+xfkrVwFJqgAhTjpFzZQQJiAmThgcnJ0IECat5AhkaKkW0ZqBe/LsmL535untne03H7vn9Xed3tzcC508VrGT+T2tkLgKBuN+Z/GYVLKxdXVj7aLT4Xw3W7nn9PLJY/0bm4Pt3cHaddor5o6fmj9xbLSx1u/1NMSmUp10empGrcLamQsn77377Oaz4Nx+7fBEnmuNVHn28jdRGempsyJQGAzdXMvlWRiWaIgpu4UYwICYPFvqKmRON6caWAyQxH1EqZC39kSmPgD0hgpKpqYxKqOq7laj/9dv/fr/8J/+1yfmlnCUzA1mqAnKY2JHLvdFwbkzcoglwl88+6N//qU/+vZLTymiKUgMIpJKfU00rTwEKGIxWclc6unFFLlKtbqf0ZHlVGUEyHev3PVTb3z3L7/toyeWVr6/e+6Pf/j5bz/7g8H1deiNYRxwHHUcsBQdio2DjiqooomAIYpBVKgiBrNEhRAbNhNCEnMZoupEQYjECQozVWCyUoEY9sUiN7eXGjLrdLmcqBzVZdn8ydUiyzcvXi77A3AZ+gJ8YVVp1RjMOG9nnRa5rBqWMQZT6S4t+HaxfvkKKAJ7QAMTImwQMPSFU5bV0ydW7z25c2Pr8vkbQcC3Ctf2lYRottzJs7a/IVFy7zM8tjjvvFfQle7Cmeeu9YYDoDwhHNagss0nkPbd+0YzkvkGAoLUqkQvQwu/NjPu7c3KOBt8cFMe7q/mBHCgNyUJ4eue8elximaXWD1y8SScLpJ2mPVMf7Jv8aWJArTe3qbJoDDN71QAACWgQ6pMavoD8IhTy4zmN3kLyGAm1IlwZjVLZ4gmE5AUiKePT1NdEAICg3l85HVv+D//zf/4X37md58+fzZzrTAcWYxJZ42YFn5VM5w5BuqMgpIa6tNwJndTLfEECgZMCM4MUAmZwGR9d/M7L/zok+95/3vvuvdHZ8+UnazcHgwVXJHJcIwZ27CK1ag9v7Q3GGft9nh9Z213C67EdlEsHl/p3HUs9Pu765u7Vy8Pi3xhefn48dXB1s5otydlMMEkkaqHFHJXz1553XveyT4TTX0simSAgMhWVxcAQMoxVcBGJkTcLJQpO5hAwUxif5wtzhkTKmg0kJjcyClT2ixaMKM6tgbAMEU6cSocZUAkx4YmUZAYTHyWuSwrqwioEEVJgfiH51/4L37jH/6//+5/9uCxE8PxMFqUhGlhMnl5VGMDc/jUjcv/4xf+8PM//M5OGDI4DVJj/WoxCqYWeGQ1CekIwAnxI0MVRs4zQwNGY8PMYctjxqePH/vgw+/6mUd+cmlx9XubZ/+HH3z+hy8+vbO+ATt97JcwLrFUGouOg5UVjAJGxmCgZGKoCjHqqIKoaA7roi4lMwCymMBHNmscFUiIZGKgiJSBSo0ZClidC2iJXzIzJDJV9k5GgkhIajUBh3OLS77THm/vbu/sGQAVBbiMDKwsRYIv2q3FhWgQ+v2wNwSXERMW2D22tLe5i8jkUGM0NPSADtmx+Tro4qFHX+fmW5vX19cvrStk6KnoZNxyoRdaGa0utTYklK1Cc+osdxYXOszczdor2vn8S98IAEACk87WVGsJNX+VzOxAgAKQIkgsokHjLXTT8X+K10+mdZ2I+Y/Wo9i+uR5nzgH7fMJEAFzrGGnqncaJPtVw3+5gTXpqCmxvcgtm+lGsrixNJ7aZUjZ9Ofr4FmRwvb4lP/NNRuFDfQCvLFrvzr8Ub8Ix4B0wz69UgPRKJQPE5uCBB+//r/6jv/9HX/v8F3/w3VarG4dlClkDm9pxXoNmBdWZKHYThM8++Z1P/8QHHj1+amlxrrc9jrkLolm7MyorAMXMVcNBZ37eIPqio+1OkDEaVWW4evYCIbQX5jrHVvKVRe0PdzbWdW3NZ3kxP1d02jaoert7IYQUpIJAVW8URuXc6vLOteuADZ1uYGRQG3Gh+cgqTKOsDAA0SPoQAxMAgsNYDQAMgsQQTBHMFAWRwHF9OzaaGsL9fkYDE51pJUk5wCgxInK67UUERUEUib/1zOP/2//2//Z/+dW/+/G3vXcpmwsQTZUMCMjYqejl7Y3f/u6Xfutbn72xt506SkSiioYYJHUlIhIhGqipgCXEH9kpm3nELFdCc8yZF4/ggHK/urL8ode96xff/JHO/NwTg0v/7PG/+MEzT+7e2IDBCMYRBgGGASqBMmopNq5sVAISKIIqJpBjFLWKoLW1AMjV7Ts64a5wNnyRgEyNiZTqsntTBeLpTdWkAiARIqqmRO6kNTZEzLttN9eRYdW/dBVSqAMhMJtqFGGCudVFPzc/2toe7fYAkLOWOOe7bSTZ3dkry7KYyyRjk8gt51scqyAo4Li90HrDO98CYJfPXdhb31UgajkuuGgX4Fzm6cRyt6fWYxc8d7r+3tPHI+HK3JyjLIv07PnzwA6iTM7ajXKkcbqioilASjexSbvzHTmDXgGEga9KxLM/r2cfo2ZHfutfWj6auxWqhfuxp5kpu1HIzIh61GZ2y1vLWW/yPURQZ3NTXU6N8go4iQavT5swvTwYdSseokZgjBkYjfDE6ZP/5f/qf//dH/7gD774+VanQ5WG4bjJC0/vrJjWeWRp0TzMdthNuJa6NzGphVQhZZ2qookZPn7muUtr108tLZ9cXr50ZRMKH8Yhb7WxP9AqkGONMY5H84udYW8rX1gqBzssBkTEHmLob+z0N7Y4Y1cU3ZVFdRx6g8H25mh7a3ll5dTr7zfD3Rubg71dDdHErp45t3jPqZ2NtVrjATPUp81y1zypZK6rl5hMjTjlHYGqIYIMx77b1rJq/O0IZiACzNi0uajW7EKNcRtQqiY2kxiROBE0zMy5L1rF3naf2McA7BSjAoB4enbt8n/2z/6bdzz86Kfe8ZNvu+91K/PziLgzHL5w/cr3Ljz37ad/dGFnTdjQwIKYamy0PmZGyIwEkFK1ISnZ2VF0iLnDwqtDYBCH2CnY0Up37n0Pv/3nH/nJUyvHn+pf/8xzX3/23AtrZy/o+jYMKogKZYQSbFRBVBtVGM3KgBGICQxAzMoquXzZ0JIwFhmsSdA7Qhg95Y3Epn2ZJoKOIShOcq6w9n+YaRKlIZiSZa1WPj8n42p4Y0OjERAyqUra+J333Gn5dhtC2Ll8RRUAGNiZy5DYFYWOezFWgBGUKSOXtTijcjxWNfO4dGL5nkce7Ffj7UvXdta2DTLXzn2nVVm1dGzpxu7OXUttn+FapNLnPqfjK90Ti/N9iZ28WMTOhctr670eOISQJGYKEk1j02GQ1F+1yEcVIAmikGH2jpvcX7fW2r8iN1nDCrwaMJ/syJ+f6SxpWqJfm13g1izF4UawaSrZawD03+5VmYlyA7Sa8sXb2GHxTk8Ldzz518m9AIxzi/P/1f/yf3flwsV/8Sd/qMwO3WCwi5ZMrBPVhTWxydODJ0ySIG/zsGLNIlkfWhUAtwe9Lz35/b/9iZ+9a26hmGuP230dlAA+y4owrlADer+3tbO4tJD5CKTF0ny5tVWTzJSKAlDFyt6w7A/JUTbfbR1bRtXeqL/90g5TVrTac3cdMyKtqkG/P9/KWydWR9u7AACpd8kMnbMYbQYSbJLh6uedUoh1f7CwRSEA9i6U8VZb+qS4I+EcLhUaE2dOwUwECU0kjGJZjgFJlREgxkiIYCSGktEQ4SsvPvnVl55u+6zlMvZuDDKKIqB1+0qoSDVKcmGbyFRV03zmTAmYGRybZywYcw+Fc4UTb4S4Mr/0nvse+ZVHP3z36upT/eu/9exnfvTSs9vr63Grh7sj2BlSJVCpBYVKYFiaKASxoIzk8lzLYMGsCjCukoxZMZFiiSWpJ9qZli5qCs0aBin5SKh2V6gIZXmKcuOUPFofI7X2iYFhRu2FLpAbbu5IEGpCixCgOLk6d9dxqapqs1fuDvs3tkwUnU9h3cDOyAFaNRjEcb+Yyy2iMc6tLo52e+PeQBmBYeW+U6sPnNjc24Pd0da1bSCm3OVz7chMrjW/urA32ju20Lo0KkdFAW1/bLX7wMlVJciydov8g8XKvznzubBflm71CWDWvahY319WV2pPNXM/htv/FS50eCfr3sEf2Yex/5jPAu4mR5UZdaYh4CR4SzXZxJsYbW3U7kQOUFW08dw2jtBZgvdwSj81tO0EOklaBcLpbmT7D1F4AOanCYiGWs/vhs1L2y8OtamrIz2om0gygQyA9kWBIKB3RohERsjt/O/96n+YKfzj3/utsWJWZP2dPQuxLq+dbuoyOThpqn4ltsl+XlPBja4ZAIgn3IAZYooj0ZpQTWh4Uh8pu8//6Du/+uFPnmh1Fzvzuhj3dsvROLa7bR33ZRA5z2Q03tvZWjyxunf12tzqipSDMBghkxmDWp0BQgiICjTe7iMROWrNtVonV1Ct3BmM13uABOwUabS195aP/tSZJ5+28bjc7VWjUkMFZkIeojTFq7PpialdFohIseEcG4FG1R/6uXaoKiBqgjQwRTPVRwiH5Jg8gnOKhgSUWM8YY1UZGpBDEHSMjjHVs8UKiCRABGX0GsGMKzFzhM7tlrpbVUSohIbmiOpKZEnh6s0zZ6yxT0JNXickdISOseWo5bBgLZxlRJ6XF5bedc/r/4OH3v/g8btf6F/9J2e+/N1Lz185f1Fu7HAA7I2tN+Kx6KiEcbSgKFZnOBsgOACM47GGiIYQk5IdGVwyGNfzzwTbRYI6f9vQHAKIhimXhggIlLwyaug9VnEmQZiSRgjQOM/z+TmNsSwrGfQBEMmbmJFyq906tpyvLI529kY3NuJgDOYACZgBHCT9qJqFCgCiGDADgwGJp1JkNBwDAbfd8dff0zq2tLM3iHvV7pV17wtg9N1WNKqizh9fuL6zfs/pxa1R2EIXM2513fHl4oG7Vn94Y+2eEwtzmHc1e/LMWcq8SkpGiWhS+woboAvMklPELDbEI5kJNDpX2xcbJ7fQ/+CRnb04axOYZpRMxC9NFtChQDrEQ5zw7Koz1d3rNJEJ9hPCs+XaN1n16+WgTma/TaylaVo88NxSBMAdZAEdIclP7co6iWE6UqV0G6qbmRJqgNkwhpnN45ZeAauxQmzMGrjv4HzwGdghgf/hw0Yqfam70QE8/crHf/Z9Dzz6X/93/81Wf5DPdbQsLcQmXDoc5pFmtRaHAZ+Z/eyIv02dNvv4AAAgfPHS+efOn3vrqQe+9MKZuDhXrW+X475kmW93w2BAKi5zsSx3Nzbai93ejfViecFMY3+IhJY2c3JT8RWzqUmQ/tYu7vR8kbUXF3hpLsZ6eu1du1HYI3OZXb+y7rOimGsF8Zoafscle1KR+rmpiaStJVmOkBgJ0aKkHE9AMFQqsmJpvhyMUscAEoN3dUaQWSL6VKJWAcwsReyhq8MaufFuaGo+w2YjTx+9tIBashVaRGNBcsRcJx0jqlaEqKIEqFZXAQuqUVNKyqiIBsCZc+2cncOWg7a3HNHT8YWVn7r/bZ9+6P0PLp04F278xsWvfO3cs1euXg1bu7Q7xt3SSiFRHQoMKhuWGATVLBiIkqGBWVmZQiI0TA3EMHXGzGQO7+P01ICo9kaYHnkDWM29KEMiFLTpyRIAy1p5sTQnZQg7PfWslaRAQDOhPC8WFrhdSDneevolC0LggVugilYfQIwIiEnNQNAzaPB55hijKRCFKJDB0t2nFh86HULYvLqBI+nf2MGMjcm1MkUeh9BenuMc5lpeM764N46dBZfTsfn2o6dP3+gNI9CCy44X80+/eG5tdwcd46SUzkCi7INx1FLdC9q0OAOO9AtPNcqvbSOh3qYmCPfhPHZz/MTu/Lfbj+8EcLPfa9MY91n82kDFZvYZm325+71nt4e2H9Xfe9MLse+ReWbDuBUuNE08xQZrm/192MhXHKdsMfAMzt7zrnf9nQ996v/z6//k3I0bxVwX1crhuDGKa50GOTODNLsYmmjzpPAgDYBHv/b6c6G1lnFqgzAYhPLPHvv6f/63//4DK6tPDq74Vqty4/Gomp+bH26uy7hyWQZVpUFjFTrLi7tra0W3o+NSq4hIk1TmJmoWm/ncm0E1itVoEwjIe8o8OSbUy2fPvv2D7/6TM+fKnbGFCEDQYPbKbMmliVM/AxoSIzhGAjSYBYKQSULkbhtHY0s3NpvGkKgPRUJKE1kDP7rUoGhABsQ1zWKARMQMiCIxkZx17ZyIISoIKSkYAEM0IMGU/pRy5VNEKtaJYshkhMRIzEbAGSsYePadNuXe5RnnzDmvLi2/7963/exD73t4/sR5Wf/Na1//0oUfvXTpfLk5hN4Y+2Prl9iLVgUztP7Y+hWqQABTJUATtSCmBoKESaFY98gAUp28NpkHZrNiptb/fQruA3ky9bgbKnIuVOP0My5znZUFZjdY2yz7I84yn7k4LgEd+ixfWOCsiKPR+PqahYgAQN7MIxJQtGiAgOzZewPTGJEJGcGUyFxGZgYe8rn89e/8CdctbtxY27uyqWMr+6Ms80CQ53lgKCXk3XbRpYUud7ut81sDa3eV4dTS3L3L8wH07O7uvSdPtwPe7Vf/4Lm/CKBkhDrV6Uxfqdk0j9OaPyGsW7yoEX3um+htMkrr4aunckcOgGkOKOoBBcttqO/1iHvcDO4U5b/DFKBbJwKlFft2NgA7WPU4PSjRbeBfenCZvuW+OkOQ3qJq5+YtOLeJyOEhrG3mkJSKTZARGA3t7nvv/y9/5T/6g8/9ybeee8q3Wj5zg83dGrBSaUClfVorbXroarf9ra4u1RBQ3c54VK9bYyewLPvasz/6TwaDd9/70Pm1zd0iQ2JVCxkVC3OjjU01I+9UZFSOuSgWjq30rt7w3ldRTAz3hX7UJ8PpL0yDMqiJxnEACoh2/qkX73nDgwsnjg2Ho9gfx2FINmpMoZOGKpHZqURTbR7VkCiVfAFSiu0EAMhQqorHFRFLqCApQZn2F6XhESms+2KjwEwRQVWSrclQEURSwB4iMIYYiBkkIjCCqQg6AuSEqGvDVaBDX2TEpipA6HKGjMlz3im4lWPuvff3rhz/5P3v+MT97zreOfVSuPEbV770pStPv3j18mizBzsjGkUcBu2PoF/aKNq4AgUWk3G0WJExgkE0C4KpkoXIDBLyAwoELp1rLbl/J5naUxpzFmKgm+PIBMgqSt4DGXmeW17gLBtt7OztDgyQfa5glRog+k6Xuh2tYrm+aSYIhOBmjCoGRsgESFy0DACkAibwZCB5t4VOqeW1Gp68/8TdD9+/duHq3tVro60BBBsPS3RkjK1WHhwFiEW3010sPEun4y7s7GprLhj6wrUzOLk098Lubt7prOb+OM6Vg/DYC8+DdxbVUgFk8jfUZyOsoTGbAv5pSEK7CfqPWrfJv2ZmAD2EZxwtu7yds8JRP4Avf2B4ZX6sV3YCqFff1NCbYjfq58xgMwWGOONvmED2Ng0DMJ3mg5JpIwDFqdoPD1R4YgPfGabyKUIwUjpg/moWzST3mUhn8ahtBqfPB4ENdRI1DFgrTxgzQUQycIjEtSHCcWux81/8rf/Ni889/3tf+hy2ss5cu7e7pyZohqqmUhec2L4TTz2rIBytYqqvKhoiaOOsIFXjSc9kqinF1F48iVclt7bX+/z3v/2hn3j/X7Se3G3nPQYoeFiGVrsDeU8E8k633NsD8sO9vW63c/L+u2+cOc9FZkpSRmxkUQiA6aI5xBrfTApyrhkRAjDSIM99/4mFYyubjz1FyHW2UlPCUB/Go9QRoamoO5XtpkcjNNCJpcIMpKxaq4sqYiEaQHtpwbWyvatriNR0C3MdUTPlgoGcE4nN/aJSjgG4RjKT49dAlEARNVKqhcLUmmrsXVRFEGSCpDlir4yQE7QY2BAIGSFzkGdZt42drMj86bljn3j4J37+/nefLFZesBv/+NrnPn/u8XNXL1W7A90rcRBhGGwUYFBZf4zJwDUOGpWIrapADWKVTLkECMxgZlFNlOtYkPq8g7ViDesADJnRle8/HaYOsJkhiacnbwONiu1s8dgx9r7c2tm9sg4CCbKXlM92bBnmAgSqekNI0c1IgJRSa1O+FSCi82hoxEKEKUeCHBICoxVoXPJi/oZ3vau9vHz94pW181dQXKxAopAnzrOslUXGCrTV7RTzHWJtdzs9oSpvBXZq0um4dtdfGAz2CN80v9QVfnj1rq9+70c75ZCcrxlrBVAxFTDAlIOUjA3WNHBZ/dysMTfXwf2TXlVDAD6Y7lxjiHJgKKNZ+F1x5i6WA54Ak8OzJB0J9eyDg+Cg8semHCQ2y7nOKH/oyF0ElV526r89eOpOIaCDD9Skf72qYG6cNYyhpWQVuw2F/2zODtYds4kAqJOVb3UmqNF/s4Z/rguulA3AHDlFFANkBk9YuL/36V+9r7Pwf/r3/93QoNNuxxCkLOtWSZuiR/bqvRP28gcYBBSEP/zuX/z8B376oZXVnd3ejewGioQqCHHe6VTDkRpwlklZElF/d88tLBx74L61cxcx89lcoeNKQrSZgRuT0slgcvQ2mMToKRBtXLm+evpEXrTL/qi20zV5GjhlZxrMC9EVWRiX5NhUrGk9SycCl/koQauYL82P1reRqeoPOPfoGOL+8Wmat0pmUmdjNOVH+8gbmg5DOBPvmr5HUg+Qc4CQAvoBAR0jAeWOCmdsmDG1Myyc81m303ng+OmP3PXWT9z9jmPthcu2+c/X/+IzV558/vyZ4doW7A5hKDBWGpsOA/SrlOUAUSwKjCuIphxhLGCiBghAjk1UQwAzkNRdWVuS2DlTRWaM6Qxwu3dTDWolLsEUTH0rnz++DK1stLY12lk3A0KPHhQAHXGri95ZUBlUWkqiFqy2NTbZruhTiy8YW1RARKkABBh8p1CrkNHP8b1vfGgEle/kZ59+cXhlU0ZqCoDKmWPPWcsLmZi1Oy3faStbnnGr074aIrQXBoPB4vH2ykIRmEeq7SI/0erMB9eF9peefUw9z6L5E+KyllMk/8gBKGKSIGs2pRJfqSHAZuNqEF8R2K6v5W1/6NFu3vD18o6Fm54AUkgl4m0fKNAOJI3c/sVNJPa+DkzVOngPgNijiB1CqWqQHg9qZo86mmFTLoZHEMtTrt+lGaPOxjJAJkBzxOw4moBjYwLG97/9HX/jvR/7f/7j//ZGf+DzrNPt3Lh0BRSa2g2Dmdl/dje2V5aqVEcAcX3FsC6vbCrOOBGVz1+78LUnv/8Tp+87u3ZjfnG+xIFFFYP23JIEkSDOOxmPpaw48zvbvVaRL566a/f6mkKA3AEoxBRWCoBIzgE7MEv5B9oc77AZ4aWKZW90/1ve8Pw3v4/oAM0QiUhTrLxConCRCFEtRo0GGlV8wxtprb1iQodoFIbj1mKXW5lUMYbYv76J1JC6M6s/pgpf5gYAq6vHLNXDIiETEFLmpQmdMktRDQTpFOdIwIQN2ZAImcERO1LPlDHlTK3MPPJ84Vt5u91+3erdn7jnnR889UjHt69r7zPr3/7y1afOrF3cW9+ON3Zgb4zDCoZqo6ilYamWWtpVIYiVAQ0gCJTGxIaoIgSsZQBRgnTKwpSfjYBoyJ0cxxFEVA2a+st9p0ab8aDaLEwKCAoSzZSdWzh1vL20MLixsbexUVdAMwMCOJ+1Csu8jKq4189wDkTRFJJn27EJgyI6BkRwnoBULGmgLJSAhp5cu6VWCZbHHjzxyLtfn7fguWdeOvvYc6EvVrEGBVL2xJ585lQVCIpuO59vDzQsF3mrm0ueqWSDaFm3WFnudDKsnCfGB+eXbFw9uPrAi5euvXTjmjFDUEi1QE3+G84o4vHAyjAN8Z/UM83qUPD2WdZ9/YOzrqZbq+nNbpOS3f/e2WHmz0wPqf51Sv69vLeAJ8/e7nAod69kcE9Lp83AOLfZXWkzSTIq0xbLdPYVud09t74uVK/5k5CQ+rnxy4zTCEi1eA5Q0wmXyFrt1jAGY4acgWn12PJ/+gt/8zNf+tw3n38KGJaWF/e2dyxEqJvJJSW43Wr2vy3Vvx0F98NkFJ88iKU8UaMo8fe//oX/7//hPz9x7rmTJ1Yu9AZFp90flZjnPsvLcqCq7FgkxhjZF6NKgob26ko56FXjMTlnDBijSQQEMcVks3JsaqRaB1I02lQAvHj27Bs//j6/3Ik7I6CJ2konEgwDMImJAdAgmBpeZj/OBAgWQwAkBat6g3xpfri2VdPxdnP2yQQdNRU6SZOMyAyYClhQTSnt9ojgyZiACZxTUyRiz5rqGBmNET2pZ2pnmDlqeerk3PXznflHjt33iXvf/oETb0TCM2Ht++uPf2ftwlOXz476fdsdwPoAd8ZQRutXMIwwjlYpRKAUGDcOUAmgWhSMSt4VK/OjrR0oo0AEw7rdhth0khkABhb6IxQz2SfvQbsN3bmaaWRPC8eW84W5crt39ckXVA29d0UOJNgufKfNWRH6/bi9Z2pgkpK2LTUr1mn7jN6l+wjVFKSGmBwgGXVzclyFAbbpnkcfWL1n9ey5C6sLc6eOn7703Fory4MFU0XPnLHPnKgqare74OZaA4vdxa559V23qVXfimh410pncb5Y2+51i9Zq3jnRnu8o39M+/jtPfLEyxBQzrhEmdOs0On0y6evt3kVHpdnP3Fk3v2lnB8c7w9kP5ePe7onh8JO5Cd9wU6nhK/cO33QD2E9001HHohkhS81hWuMEPqjk2ecQrqMm5CChUWeYTLmBOhSmdrvM9HMlqBmScl+t0YwmNX6TzuGmuP80SLEJmkmDa9oGGACtPbcYE+fgyBxSzn/nk7+Ig/K3vvAn4ijLfajCcLeHEzAyZeJPc8AbdYHM8A1GyQmc2jqa70QARjMgRNBaJZPk3iQTFJjQ1c2d0+vTTIKOfvji009fOPv2U/dubOxcyhjAkc9GEoqiVfbGIsrOQ6hADGIkImMcjka+aLeL9qg/NAR2jC43iyZVmrosGiWPAtcZjCCaGN1qr79x+fLpd73h/BcfQwAE1obDBMLUtAA1zNOc22jSIGwJx2+yGxSIQn/gclcsz42396BOvyYABCJAQ1IDRUf1wGwREIE5BRogA3AC/6yWhRABMzgwVHSMntGTAKPPgIgccs7IZJ5d7qGVQctBzlm3WOh2Xnfyvp+5+z3vO/EQoV2I17+5cfZb6+de2rje3+zF3RH0KzdW2I20G3RUwriCoVA0iApBNFQgAlHBACW93SajMLiyAWoJsa13cMK68pJARcWU2YOCRsEZ9wk20cea9EoQkxpBa5k7mhmYOJ8tnrorm2+P17bWXzwnwQwRmAGYWoVvtYulpbLfG21sQxVqzBaJPUvtpa71YIysQKa1fI0zBjM1BVLqtAAkwLh7snv6DfeOy9ELP3yqVbQ39oIgmSg7rDQYaZ4X3vsQAiAtH1vVlhupFHN5MV/sjPr3H1/ZG0q5XXWXixOnlq+sb3CWk9HdC4sc5fVL96yvb37vzDNAhJVAVFAFs2SnR0WTRAVDfeye1dJMhwxnFqerURIDoCVPtNlMs2HKmG6kdTBBMOsVg+o/nXbt0jS3t16FZm2e1tyUs5sN7ZNuH2YiD8lnborgH7H93CoT9NZMwNRUWIMf9a+4oz6AI6pgb7ErHfUceUa7q0f9CBrcpOtyVi9vNEUAX81XLX1BzrNgNg4BMzZmYHv/O971y2//wP/91/7BdjkEg7n5he31DZgCVEeMEEccElNODuEtVUw3mWESUch8VIoTlhB/76uf/b/+rf/48fNnTp46fvHc9U63Pdjazrx3eRZSJW9WhLI01ZS8Bo5DCI6ovTgvVRjvDcGEEMgXaRmlNLzXBbzTMEUzBXbXnz5z93vflK3OVTuj9GytrngXTHvAZAqZRg03lBxNXRfIaKoIWO72Fh44HcqxljGJgjVtGJMaBpqJBEpDAwF61/gDwCaGMkL0nPLasMgwc4qIjpEdZMS558ybR25n3M6zuYJ8PtdqvePU63/u9E+86di9gvJcvPS1nRcfX79yaWd7Z3un2t7FzRHuVTCMGAF6lewNoQo4qKBSi2JVBDOUVD5PKgGFLDEBNaI40cUmtJ321RYigGcbBTyE9k6bQgyglkon4jcCWqtdzB8/yUUx3tq5/swVjUJIQAyOOcsw77SPH9u7cr1/7aqqoky6zLHmTgjAsSGDEhArUBO4aJSh62ShNwBGyyjG0s35kw/cnXXbVy5egioWeb69sdPpzpXDigA6c0XZ67c7bUAbh6poFZwXI1MCzTI8tti5utfvzBfz3YU2qS8377/32GZvbxjs3pXuXd3OctFaQP9g5+RvfeuLm/0BkiMxEAUzNFUV1HTQUZgkW9gd3NbNsGVHT8eJijm6j3efMG7/RG8vdwK4nRMD1d2qs50Bf3Vfr6YSsuFRb2MDqDE1PMQB3BTVwulp+HAHQN1FlYrt8aDC91D+z1FeuMlbjC7L2PMoVOAYicDB8RPH/48/86uf/fqXHzvzUgTL8jxUVTUu6/ctadVV6wq0g5JFPJq3odt9s2eTTDRGYK5jlpWn1zlz3376Rzc2199w8tT5ne0rl2G+1Rnv7Y3HIet2gvTMMkLnDVRT0A2AmiMnalV/2Jqfm28vlP1B2dvRcZXC3NF7YrZqbCC1+7vJQDUVHcTNly4vPHBq/cmzaGCMFhUa8SJInZI9uQIIaCl6ATB5j4GAmKwuIUATG23udE8c2718HVPWcdqPEQwn24A1P+uAiRyTcwZihOYQiIAAiMk7cg4YzZF6hiLzmUfvyJE4wJZ33RYWPmsX7VbrxNziO48/+vFTb3108fQYxk/H81/ZeuGbm+cub+2UvVjt7Nr2HuyMbWcEQ4FSRJHGAYalE5BhaZWaKorWtJmaxQqkbuidfOr8QjfsDdIlMgCRCFDLpJKYJ9XbYoPL3GK9MItg0JlvL50+Ts7tXdvYvXDJoiAQMCsi520/343jsYwHgzWzGAGADM20brszBCJRpTxTjYg+8dNA2MStgloIlWLORgpWdVY6p9/24Ob2xtqZc52ihWY717Ytc+VwVJXBk3UX2xtrKGoK1up00HPA2C5yIF1ZmB+Vo5z45MryE1c2Ng0evvdEznhmu3fy2HzL0T1LiznCXe3lsFd99offIechmoiAGaqBKNZdZ5oSx2rjZhL720QYOl1c9i0c6ZOnqNYIkY+ihScpSUfO1IkZBTN75RH8eiRbgKmCu4nzmHk+t5H/c+sZ/3Db8G14BdxtJdrtm75xZr2bzQ66na1ZbrL02zT2D6eXCuwwzoUzezvUneZ3agKY/Cmyz7ko8kFZArvafu/4b3/k4/dw5//xhT8Xz1JVrblOb2O73ofUbl8eYBNqGm8qF7sVZ3AEhVDjXoDYq8p//9Uv/v1f+puPXT67uNwZ746XVxY3r66h951OuxpXGqui1Rru9dDVyt2oSfrhhoNh3sLW6ur8sZXBxrXxYE9VtSwTtj7Zeeu2Ve+QnVUyuLK5dPfJzrHFwdZu6/iy9EfVbj+FliE3rcOTp0kI5FLuBbFLaP4+XJFwvNNzRZ7PdarByBjrQBAE4Mb9i2mdAmBC7zXZvZmNkRyDd+QdMgNBBMCMwTPnGWXeFRlkDDm5FvNc4Tp5keV3zx3/yOm3fur4Wx7o3LUOe18bP/ulrece3zp/dXtztDOynUr3StsdYX8EwwCDyoYVVGIJMRiWUkaoIqWAUjCLwcRq6dTsTWFgUZyBtfK4N9yXyz+5tGYpW6lhWfTg/J9yNEiBeX5pYfH4MgJuX13r7/VMFYmAKWWXcqtFWRH6Yw0lIFoQpJSWilNtNDMy+bkWjCSOEdHVEgMUAMV0eRENVeOIHB+7/67F+09ujbZH1XhhYWG80R/1h1xkAOKYLYudooghRgMi8D6PYAxStLLcxe5cTmAGfPfJ5Y1x3EXKuwVn/MK16/PzrZV2sdou2o6PcfuBzonPfP0713p7xlR7I8xArFZz2gzHmNjdm2bjHEbEdcZbM1ufi7P3ZsJyDQ/H+h+5JL5W/lubQYoE/qq/XPNUCEAN6Uj22WaLVhL8gk3q2YT6qLUrMIOwT5mAmgMw4SxLHX41yTDlDJrIKiAkpwmtS0+D0t4w22k+4/A+HDVhDdqOiqlKJBn9sXkmyTvICASdbmsUTIkhkcooj77hkb/53p/+d7/zuzf6fXWc+9yihXGAlNdlimkAMTgyi3tK4qUUfUrTOxCo1tjk1OaYqNSp7lu52TOolrsgmtZcSLrAmPJPUC13X376B7/yUx993/2vf+nC9fVrO3e3u9Xi3Gi3f9fC/C70h2NQUd8qqnKMyIbGRGoRiVxWxBB6G2veEbH3c3NABKGUMqqpasokMkxerShGiIgmsPHCpZW3PDR67Klyr985seRa+Xivr2WVAiwJQc3qo06iBBgNIYWUQSpUmZzJERB5uLXbWl4M4woIjZprQgSc2tTSmI9GYIjoqV7lHQEReWeORJUcc+agcJg7nxXoqbPYhY4rXfSdotPuPrBw8qePP/Kxk289ka/egN4fDr7/le0Xn9i4fH1zver1ZXcEvQCDiGOlnZH2RhgExwIhWhmtikbOxhGigQKKoYCqmBppLYJKiDHO4A3j/sB1CzRDdGSx9jEhG2LtjFFNjgpAxZS7UL/BplJ3a84vzXfvOmZV3LhwcTgowSglWxgZGLp2DswaNQ76TRu9ilSUMWBTkGWAnrnVVjQFE1FTNYx1L7QD7lBIoZukSLRy+vj8qZVBDOcuXXRZ5mO2e2VTYvStjLyrRtXcfHt7a3zi9ImtnR47Bw6FrCic85gT3LMyR562kDtzHct5p1f5xYXufHtjMGTm04vzXefuXuh0EU5nS9bD/+kH31RPEBWbntTUj0T1ggC1LyzB+rMqUE0mm4QByOTex7ozHKedRbM95HWAeUoTOWS1mEI00+YZRGzwA7EGmsOjXcQTyEgP/UVyRE0s3zLrIEhTvzZT0XTKPGrI3zfGz6iwX362nKzt+6vJ3CHv5cuN0zYR2tsr2BhF4hHXfXY0Mk2Skdfuy44YzBEBsNXyQaCsIjpGRmXMO8Xf++Qv7G1s/+n3vyWOQgzd+e6w16/x/QT73K5bAu70aLJ/8NA6APJwanQdKAd7Uv7217/wn/z831rtPnY5z7Z2904vzW8aVKOq283HUkYjzjKKolE8gmhM3iNCzNqdajSOpCAq4xJViRE9MzODmKqECmWflR6Rxlu92Bsef+Sh64+/0L+y3T22NP/QolVxvLYVqoBqGKLN1pkd+nAZT4ItU5mASaj8XLscDgEQMwcIplKLgxDIAWYe88w8ksPU2KWgSoRkvpVnjsGxZYhF5tqZbxeQUbY8RwUt59mblh/4+Im3v2f14Q4XV2Dz94bf++rmmRc3rl/duFH2hro9gN4YRpFGYqOIpcKwgr2RhYilQiUQI4iBM0YSqSCKRJ16jlL9JzVZ1jZh+EjLiuYKyp2W05CfOhXq4NnZgAwNUCPWwf40f2K5e3wxVnHj7JVqOEZASIGAoMiOPKbWXC2rWh2VJLBEAArkUMXAASJmjopMVLQKGDOIUnOA7Fwn44JCOYIYLHPzJ5aWTp8K43jl2poAd7tz5Xpvb3cXAci5VqcjZYXOd7rtrRtbozLu7g3IO9/KmL2RFXn2tofuWR/2L47KbYhzOc55abVdu5sFiKZ2z/HF+cLfPdddyvJVP3e8tfzn333syu5mkiCntkecSKhvL/MGZ3Id7QC4gX+JmfoHl5o7AUX+8r/226RejgM4rGSnm2wYdjC7347A7hFSn5TdvBUgbbl4UwHc9ArTHe8SdbwtIID4whWtbHdYIRGlqZPgg+9+9ycefut//5v/fL23p3me8MNyMDzMKEwqiI5c/VMHQG0RmL0mh/mPfdlKzcGLtPYxIhKx7vtwm4iQJwA0or948rFPvOs973r4oQuXb2z1hyay3G3d6PUzwjz3CBDiMMsKwKoNUFLsVQaGZVUCYNYt0KQc9IhImYwARGUcAI08Y6sgIowiowpMwTSlZm48f/b+j7y7dWxxtNHrXblBNyib6ySGE5mRPAIDERAbCJqZRqzzslNPpAFzPb6QQ4CqDMXSPIYxICkBMnLW4twnRREyGZgwmomkYrg8A89cFJB7K3JqZ5ChZcTdFrd9d7FTZNlqd/Ftq/d9ZPnRtyzeG8FelPXv9y98Z/vSc2tXd7d3484g7vRtMIZRCYOIpeJIrT+2MrKCDUsIYtFADMUsRKsUcw9VBFGa0YmnN0SlicZNqZ0xopmZxX7l51qj8V7DlBgCT1XhZmpWBynV8p5A3i+trvpOS4fj9fNXykEJaKl7CpP/K4lcVaIEsNSb3CjQEOugJmYwIE/snZpJqJKjxFQsBLCAuecFbyDlcAhgc3etLD942gRuXFwfD0NrrtPmbHBpPYwDOoeswKiqiJjneZa1wPuN7Z0gsrC8IKhRyntWV04sLVzc618ejoc5+W7ebvtOposLxQ5WKnRyoXtyoc0qp7pzc86faq9YsD954pviCSOAGoiCGog5YmCIsarzHiau/7oBwPbp/mctga8QqD9axV5fT9WXRd4P4f50MyX+YYxeb+YtMLvVCmw2OzPP9I7ZbfIBs3/r9mPrt7PF2V+HXexVfTMSsnXmi+EogCF5AsfmeG5x7j/88Kd2Nta/9IPvCnOMER1JCCY67R2dhO0SaYx1eeSh2d9uL/T/CIh/emrUGWHZwW+tda1go1D+3le++Hc+9fN3H1vo9/rX+8MHFuYX5rubW7udPI+VmHMpEQdNHTkUNSRkrkSq4TjL2Le6lShUYzXzzkPuQGJ61bUDL3PABGSmyoYSyo0XLt7z7je/+IVvYgWmNt7eQ0RjEkmN3zVlB5wc12CqBkCOZ1+fISarFxAaY+v4clWV1MoBgJgUTaNYlCShB4/ADpwDx+DQMrZOTi0PrVw7GbYdtbwr8mPzS48cv/v9y6//4OLrT2QLAxj/cHzhG+Pz3966cHFru7/VK3d6sNunfoBB6aPZuJJx1H6wkdBYpKwMkRV1LAZgIUAloGrAmHkQxViPJqSTRIzmrVHdd0sTx3GZLXXRkQWZwScPnNnNTJAh6xQLd51AoNH1vd7aVkxl9Nys+54tICKpKKhpor4OelDMAM3MewdFJmJSBUMwJjQwVUWwjDgvqPASxqple3Xx9BseAOeunbk82K3YF535BeuPd7c2Ug1nwko6eZsRyxi7K/OD/rCYb/vcd5fm+mUJMd5z9yr57Knr29bKsZ3Pd/399xzf7e8sznfPjypqd1da7uGVhYEMj80vtTA75Rbubh//s+8+dn77BnIGUVO+03T9Su5P0ZddamZPALMj+C1NQHYbt+Wr+dLboV7/+iyeblYWOtNpSTfjnW1KCFNdF0AGR5mR9+2tuj+Y/0iSuQ49btKBbAb9mCTwTVQNqLNLYZq4Gxdl47msRUF1uk7NmzEYap5l1djGQYkcEAKRqnz43e95510P/ts//f2rg74hSVV22wvVaARcPzcyTBlkWEvd6YiQ6jqUAgDU9m0P037g5vpIMkDPfHZomtFJqSKEzICS+GhGBZzUx6hIxD98/pmPvP3db3ndQxeurm0Nqt0QF+cWxpXu7u602xk5qioB73cGI5VoXpsLyMRYBqGo6DJkI9BQVgl5oixrpHKmYMBoAqAgomBu99L60r3Hlh88vXn2GmcuqaEMwYIk86+ZJsWnpgYPZgRA7+p8Hkfo2Ay401IyFNAUNMb5cHvPkAhzZKcM4AiyBPd7I7SMgRHaGRQOuoW1mBZzt9DKs/x099i7lh/6+MqbH1061YFsx3a/Mn7iB71LP9i5/OLW5vZOz3Yq2Bthb4zDkkqBKtoo6N7IxgplxKAYhQU0KjFZNBQBMVAzAVClyhidSAWIxAQilub2CfFt9bhat32lz+awylpFGfqGDAZomnjZxhAWOMvmllfzY/Notnf5+nBvZIrIjEwpuxsBkEijolJTEWlIDEg2FU2YkSEhMhszOFKs/SjknTiyEJA1X2irD1U1lNDvLM/d8+ijxVznxpmLNy5ep3zOu7aO43Bn00IkcgZqEgFtcaFTdIrebo8ddrp5f1hmmV86trixt517On3XXbsi17cGebeLHrICjx9f2BoN5+cXNwT3RE757N6lLpPN+daxVvtY1r6vddxG9IePf8N8lmKszYA9qyoaxBghFcMJTsUzaA1ThikTDilFULCaohGmjOgJ6oCz8b4TbwrWulyQlFFlKbXQ4n4dUXPCM8AZvT80daWmsk+9aQ3sY4gptAin9/vktGdQS7pNbEYEj0fvPjdLEJid8e3gf8ymIN98s6FmZKm5XnfnO54eBHfrD+JfDeZleGdHAiTIW36+09nsDch7VUMwU10+tvw3PvSRUA0/+9i3BTHF53vvR729qeOjZvwEk6EejiJhXi2GeFtOQrLJuQ0F9I+/+sW/+8t/++Tqizu9am04yNpzRScfVa3BaLTaLVR0czCiubk4DjAeQ6wMDNEAiCgDVpVxYjG5nRkgiJhC0oKiY2ayLE2DAlElCFi89tKl133wHTs3NnUYwDEhUu6plcoh0ECNCTwyEaAy0vS2JIaWR+ekCn6uiKGqdntRodrZa59apU4bmMAIHCGTkVKRKZMvCkUQBmh5mMut5Xih7bvFfKf90PLJjyy+6RMrjz5cHAews/HGl8PTPxxffGbr6uX1rb3eoNwZ29YI+wLDgIMxR5FBpaMSxxGrgGPFqCiqUUzRRNA5ELOqzuxM24CUFQGIqRlJDGkhITVpMD2cCNURiUhCBOZqMCoWO1UPZyFqAwXizlx78fgSdfJqZ7D5wqVQVoAM5MhTfZJArA8UdRLyDFM2671BBUR0WD/tqCiKRMQKBgpCYtTKXLeIHqow6CzP3/vmBzpL8zdevPjSY8+aOZ8vSaXVaAhiSCkIAlI3ZWexDQ53draROM9cd661sbfHjrc21jrt1tJ8d2M0WqvEtQtz4DwsdnOpAnrGVuvq7l7ebS3O+U6REVK3KJZ8+w3dk6tu4Q9/+Nj5rXX2mURJ7QiIQAbJm691WkbiKuuAt5tZd2c1F9asBjRzS6bmCUm5AzBtGbE7HvbxUDXV7cISTXSWTn/eEND+mpwAAA4mVtOdrFa0r4VntkPnEEa/L+QWb6Lxr88BdBCnu8mz2tc3cOh7agZ/Ro+kKgsLKyFoUrZMqhff/7a3vPPY/d9+4vEr65ueXTUek2GsgsY0xSpoDfwiQKfbGQ7HBsBEMcZ9ccWpIuZVvUE3Kb5Rm2hojJJkxgCAPb94+dyLF8++402PXF7b3SvDZgitzHGeOXTbw/79K/MLC62zVzatKCoFZDIRU6lzvRExyxGQIEocmQARIqNREvcrBrFYGXOCBdCRGZX90e71jZUH71p79gKYSjQEFUwyoHQuZKhMsT5X1hwAIbCDsgRCcDQMY2CEIkNEcC6Cdh+4qz/os/dAABoxZ2V0RR49oyf2bC3n5vO801qdm39k+b6PrTzygaWH7uKlCspnRxe+NT73/fH5M8Ot9Z3d/tag3BjoztB6IxhEGKGNAoyDVJWNIpQRqghBUExVRdVEUBBUVQwheXSxNiIpahWwyFLkRTKEmihhMq9PHSZmZlWsbyFVqaLEnDxrWS/lnPvO4vz8sRVW7a9v7Zy5IjGCc+hzJLAUH22GZrWUtsF2kHAaw5gkt2boGF0GiEBk0YjSNTaXuyqMwayYm6N2qxyWVTm6+/Rdy+9+Ixat6+cuv/C9p+M4Mvz/2fvTWMuyLD0MW8Pe+5xzpzfHmBGRU1VWdVV1VXezR3Y3mxbZpglZlkULEA0ZgmgZMG34h+Xfhv/b8D/DgA2LFCyLAiiL6CYlimKTbDZ7YnVXdU1dVVmVc8b8It50pzPsvdbyj33ufffFVJFV1QQFOJBIZL6477777j1nr7W+9Q0DTBCX+cVx7+1lYKyu9K4iRY1N58mF0u/vbc2Wdds1Q1fuTbbE0Qen0xgCDysO7BxuDd2tvcnDWT0ab388b8C7rZKuTQZRYWdQ7Pry1Wp/h8Z1k37j63+gPoAA9u54KknpPEZbISvRUVdUQ9pkQW/sYCwbRJluuInnyJjVHSi64Uws8oT2Ko+qL6VhtU2LiI293XNs49a9/zP2f7amJ730OfHS8K3N3UwAAQAASURBVNELgSZ6Jg305YvG+UTWC3z6cZb+LGN5fxx8mw1lH3s/XzTLuiPnRBWYDbEclH/lp39uCPxPvvmVaEa2UiSnZCpoK1HiqkNfzmtBQ8CU0o8T2buQDsYv/jQQgFfWC+bwH/3L3/kb/9N///orV05m9aPl8mA0dGUF1qRy8O6js09d2X7j8s4Hh/MYnAmBJIhRNeUIdBVFZlc4DhjrRnPC5SohwNCy34OZWeynYFC7+7W3X/m5z/rtQZzWSB4cgqN+3esIlNQUEXo5PQIymXfZEAIdW6afFyFTRdFTxwbawcBHdlgQcImFc6V3ldeCsfDB87AodkfjL05e+R9e++KXdm6OoTrSxT+b/ukfLT74bvPodnPy4OyoOanleGmnDcyF6k4XS1wkiARNgjZq20JU6BIpmBqqYRITgSSglL/EzqmiSS+ThZ4zaEhosZeDEK2sCPQ8Eho3zHJNjAjjsjaHGM2XZRhW6ByJPfreB92yNkR0jsrSsuwxJTMxIETswzU3dpS5w11pohARuQzg2JJpSgCEeXJCSyLEhg79cKgE9XLmy+K1z77xxV/6ybe/88H3/vlXpVYCR8rSRgDX6y/Q0FANKFAx9AoiKQpqUbrKe3ZcDv3Dh4fXXzkoi+LByfyMgIrgKk/egYPB0L/5yt5k6E9FHnepRig9v7G75YGCd5MQbg62b/itMY//n1/7x98/fSjsUQ1ACVGRLCMjpibZ+EHBJEeA5cCEJwW555Vxwwn0Zc7JtY0YZvrVD8HXwU8sFMA1lR40pxT8UKfGj3bIrrmtdLEAPCuw8Ilysc4jWfHWcEOQBRe4pc/W1K2fsjc0ecmD+xnKj/PXSWhmqKCbHkG6ngNMESjLHMko64kMUEI5TGrguMfqiMD0c2++8TOvfvru2cM/fuc7HJykRGDBOwcGoueUxhUUJD3P/VkfyzkUtnq7MznvKY8j7BM+FVbAISKvES1c3fyGihvFoD8CzIiR8whACAh3Ht376re/+ktf+sLtw5PHUU4b2fI+BEGVWA2+8+Bsv/QHW5PuZJnIjLwCg0VARBIyUbOUBImoKAkBRWOXaF2JcHOLmc0eTFM6+vD+5c+8eudr3zXrrefBIQBwVagwxNSbApEBZzNO5iokiUYMjtAhBa+e2bMxY3BaBS48etTAFhiLUI6qYlSEwMPgXwnbv7z/2V++9NaNasdA76bH/7D+1ldndz+cHh+1i7Ozs9nRaZzVMG9pGmHWQQfQJps30AlGgFaxFUiCKmhgXdQuWsrW15bRh54eYYrAZhFBwQyMzATajtlJ0wIgMNvaCWo1y+YYITMEBenlqjiqtrdvXjk+fCx1V59MJaZeEOK9qwpgTF006TXV2OcggaoAABGvin1msINRtsAjdKRAFmN2z0ciIlY0YERPYavqumW7OOPJ8NUvvrV1Zff0wf0//sOvf/ytD10akphmZIUIVh7LZGhErgzAEKXNXjreM3vqLDFhF/DVt26dnM7vHc1aJFeWPjAQU+By4K7sDA72hvcXy1PnjkSKQXF5xCPPZDoOfseV18vdbRzePjr9jW/+UfReFQzFoA9+QTNQyytulNUBoWDGYAoqK+8EzXqKFeO2j4UHfIoLvyoSBKz9hhnXHj4IiogGqFlD8FwzR9nkJq7QDly5meU9nF0kgNoGwWMlPlA6LzO2inz4IVAB3aD8nO82LuYEnKeSoCGdv85zscGFVBn3EutshHMRwb+u5NZnla+exNIHgyggkkP2rm07ZDJEYAAyQvwrf+7nd/z4N7//J49Oj8G4axsTMaIshTV7fgTcJyjKGxaD+MOU7wvEIdsk1AAChuD+xR//wf/mzZ/8/Gff+INWmsfTAnDoqPAMRqJ03HVQ164MO0WYzxd19pNXBdQ+AQdBU8pObM47Zux38yt2NuZ3kxCd064D5MXxbHLrys6nbpx8eB8cIiM5B2A5MxaLnNeogAhM6B0yKRkWBThCIigcFAEcqSMMZMFrGTA4qxwNQhiVo0E58eXVwd4XJ9d/eeuNz21fH/FgAYs/bW7/Xv3ht+r7j5vp/Gx5fHg2OzrVRWuLFmYN1skasTpBZ9pGbBPEBGIYjVoFUUpRYtIcI6arRn51Z2ZrXvJOYx/lkfsKaaPbKqBuEdE0n1K0sZXRjNWbmYCFQbl3Za/c22akum7qB8eSpJcRYVa3kSaxTp47syPoSs+U3QHRMzhGUTSSlRbJzJAZPakzCoyA0jWdMnm9+vk39998bXp49u3f/moIYbCzhSlIK+dhGH1AtiGR88EI1dSSeG9EiMErYWeyezC58frNw9PpvcMTi1ZUo2jJBYels0DlwF8ala9c2f1gNmtc9UjaUBaTgLcmI482qaphKC6Vkx0oCcPf+qP/+kE7J2bVpCIgCUXy8tZEQARUzRR6fXWWVZ0vS3ETNsFV7gtu/ioveZfaJ+yn7Vm2QvpSO4MfL+DxbAyEzhfLm5XwJTYNDpBewuToz+z0f5rL/4RnjllvLrY5YZBtCJg3y+QGCTcbH/ZAvxkgELiqiqqKxsyZHGSGly7t/8JnPqeqf/j+91pVl0BVRVJVFKt4auwDSAFN9IJa7/lqhmd+Xpmt9OJNRq8hAFq5GvZK2p6BDgwAzLy+HPNuQJFmsf1vfv8f/5Vf+6vv3Htwd9k2bXKOB+wGAYBoQdyJxZh80oOdUTfBo6OpaFRBlS6rVYk8sBhBQmTzTGRqKmIiZrlHJEMwBig8gAHwww/u3vjZz9SxbU7n5kKvA+7dIQAAfCgSGDCZY3JsDFQ482yEUDgtA3gGx1AylgGqAiuPnkaD6spw+62tK784fu0v7n7mRrWnIPf1+MuLd78eb38czz5anD04ni6P5svDYzldwKLDRYSmwy5aLdgqRbOmsy5iUjKwlKBTawWSiugqQd5604X+qO397Uwlyy80m2H08Q8KZuS9Re0NjjQBEaiCgUoCJBf81uX9cndsBul0fvcb73TLpd8auSKoNhesic0spguXcFbA9DlF2o+yiGDG7CAUuRKrKm2wxZA9MYHHbOMjyzpMBje/+Caxa0+a7/yzr3fTObALLsS6tU4QGfMyJlttI4RBhc7FLuV9EBNzAegwEVaTwc3XroSy/NN3Pl5EdaHcHpYA6ogtsBXsBmFU0atXdu8sljQcPG4lDKrS2acub08c7QxGI1/sluOr5faem3zjzge/9b2vJ4dohrIqvFkC1m82DHveVc/gs9XnsYbxzfJ9C2ZGa6YNPlcQoPZstX6fCfyM0nDO/LEs2dXNrNb1KaQ5GRWzy8CF9ODMBfJ97b4IrryU589zCSxPJhVf8ExDeMa+oX+1z20z3A/Ao89L2UY6+b86gB+Q+Dm2mdp7i26wj0xkfSIbXmCD5T6XHLdth8RZjpaZPV/8zFvXt3dm7fI7H32IzNLJ6u0mwot4H/7wOJyhnodXPWlf8VJXAxFl4o7iM/SOhkbBfeu97/zEpz/9Kz/1E/9g/tXZw7MSMTnwCANCBacJBGkJqZnPxtXgleu7Z8vldDFH8AG0q9uUuuDklf2tB6d1VFUz9MTKKpL9bxQMCMEhAGckTMWObt+7/LnXb3/rHVXKrHMgNfLsyMyGu1uLpk1oxAyesUBD0NJBGagqofDmEBxjSa70oSqHodgvR7+48/pf2v3MT229sue3WtAP0oPfX7zzh/XHH9ZHnaZ62T24+2h578xmEeoWmhYXjdUdJiMxXXbWCLSqqcNsO5LUug6iYupBA8yLfVshcHTRQFDNkrLn1K8NV0KQmLh0UVpQwDwZmAIYOax2t8eX9t2glLP50fv3mvkSkmSs3hR4u4KmXSOk/R2FFz7CLAI+xz0RAQkd562hxWQ5SNRAUYEIENEFdA4Lr5BUu4C8/9at8mDb+/KdP/pOPFoCOqACrGPP7AKi621GzZDQlwU7p6ptU7Nz2UmNvRNnfhhu3LhODg7PFrOPHy3qSEWVRENVNhqNACqm0g3LcGV3ctrVGHyNzIEHpG9d2rsyLMcctkI14XBjsLtPQ6Dwt778Txs2ByiSTIUMMvCfM5PXkTjnh+w5u4QAQJNsDMIbDSm+sE/GtenmS/aveOHEO4cT9MkfgPrC48Ce99UfGsrXJ9me619Qz488sE+kaXBPdNBPVcJz8DunkWwUtGzha9lGavP9Wd8x9qJlTDa6xye48xd2D8hmT3weumqWKNuGwMa2LFPx+hY7u/BmfhkxgLFz/W3f28ojEyK7X/zM50vyHzcPjqbHGiNab4/VSSrY9QbluAoyJtrM/l2BB7TRxffbfyLuL9z+1fRdTr+OwF5JxOj6UwQVV4JRWDkBWzYvR859D2APvxtANCSkPleADIzVzJz7R//in/1v/4O/+dk3b3ylbpazhSMGSUPPIwZLrsE2mnNYHi+babO8NBmNRjvzpta2S9IUhf/cazev7Y/97UfvPjhSUyBAY3QOqVjNgooWLVv/oAHh/PHZ7ivX9l6//ujOIXjW/EtwMOcM9cQ6Hjoug3rE4BSNygKHnqpAhafgkYEdFt5dGow/O776F3bf+tnd126WuwWEE5390/rbX5E7by8f3F6eHk/r6eOz5ngqyy4d1zDvqBVYNtZGayJ00ZJJm6DpUAmSUlIQtSQggoK9ZXV2XhDFVYQ19v5u/fWfiQ0azVdFqrt+DwkGRJK0mJTdfJkXBp7dYGc03N9ODtK0nt49rJeNpYTgCNlc//yp6TwRBS9tC4jYN4G92Vm2xTIEcNQTsJgQQEURKDv4oCMEpYxbihoheSJPWJSiMXXTclBdvnVzUBbTR8f3v/VucbAXT2oknxkx4AoOlSn34ROoVAQuHQF2TYsGnokJMkCnXveuXx7tTo6OjheL2d7lS000YG8Ew8EAAsXEvnLmYGs83B6Xy7bZ29miYTirl8PSX5tMrg0HFdJuOR5hcW20dZUnl8v9/+pbX/3jBx+CI4yJxDj34ClZNFCwKCCClilVCKt00sy+y2WvNwjoiy6en1BI66SdZ/S5tj49LhAGrd9HEgAYpY2N+7nPPF4EQJ6c73s3ovOsDjTdOEU3IV9ZvxjLB9fTdtAvVv8+9dPNnjSXzLZFBLz+ZsmL9Avbb7jgVIHqfrQW/dmH/Ms5ebwU+epCycT1vr/3lHi6CBterOL9HIAAloPFId+ABEikjDtb45+89ToBfnx4uGyWGTESAESUJFSET+6WShsA3IaaEfmJF6m9eUsG9J8E2Wxz8Yvnbtqm2SdttQKD/L3ZhQAY6Xg5+63f+ye//iv/o/uPTu62TewUGMmscBzQCgh1jIBC6EXiw7MFE448/IXPvT6v57/3nQ++9/Dsu/ceulCQc0aoBM57NNOmA4nGnlh7oVBvIyxg/OD2vVe+9NZp08SUgB2gmfNZtYuB1DFUHkrWwOQcVYGGPoQiFL4kN0S+Odz+ua3XfnXn058bXx9j2UD6oD38RnP7G939j+TksFvePT6ZHy3suNHjqWvTZT84ndv0eK51R51Y3YIotBGSQlSMAkogasnQAAVM+uidnGZvks8QW/N2nriaEdBS5sOSrfklSVVbGRZhPKhCCOOhC86W7dm9x81iKdLL+pAd6kWTcLV0MuMiSNc+3bD2rQ0hMqN3gIyI1iUzM5Be/0cECkaIjoDAVxUENpUY54NxefXTb1x79eaDD+9OD0/vffjAsXODFhUQLac9G6Bl4TpAGBbknYKmGEHNEefgTwMwZ7tX98udyaKuP/joYyIeT0YpRQHhqqoGg8EgKGNwzjnc3h1j8Mu6vrY3psofNd2oKj91eXevLKXrrk+2AvDlYnzD717x249nzf/ry78VPXpAyQxasRQTiEI2doK1AdCzDgE9d160C43gRtPJJEl+5KPrkxxOn+y0W51gqw52Ref4sbMiL6BRn2wC+OH46c/Eqp6EpZ71vU98BLly2gvWuqbZyq8v/whPcGlXvf85PzdTK4jBgH3wTdfmINkVpQBuXLt6sD1JIO8d3Wu6pqICTMxAIYt+DQlN1oevrjv9C5/eZqxh7zZEiqv6g3kUsXOhgmF2BgXsU9bzQaOY231c84K4ZwetmhdiNDJQIgIgRQM0NiRVj6QEigDOf+173/jJNz7zb3zpc785ndaHx965TpIjLIg8YCyDtuSbBiERg6kul92X3/5gMCiq0bCNsjQYsruyPzycTg0NgjMRY8SiBFPTKKDoCBwaERADaiR8dO/B3utXH9x/CL6A4MA5c4gezREW3lXBVYGyYWdZVmU1Qf9KMfqJ0dWfr1790s4r+zxR0LnN/7i+/UfLe9/tHt6P03vLs8fTeTOtlw+O4WSxZ8U1Lhen7WJx1EynVDfQCcTkomgXIYpFBVEQA835gjlJ0LLPTJaUwtq9B56c5NZXLwJoVKlb9i41LQA574fjQTEq3f7YFWH2wYPpncexaVUVkdCQyCsBbVo74xq0xrRomTinmvS9LfVAPBIREziyPv4hV3xFAGAwI6DM0AQicuNRil1KYst6sjN57a03fFHcf+/ul7/zuyK6d+nAhQo1ZYwZs+/eGmgiqna3QSzGFkwY0ZjIOTUDtP1re5ODndPZ/M6dB1GFy4Cet3f37tx/zKGqRsVgGICAKiZJB3vbVvLD48c//8arYRC+fXocBtUbB3uvjEcPDg/fvHJlRH4bh7cGe9d5pyq2/8+/818cau3YWdNBEjIwM8xbd1XMFpC9BXRfbk3yR9XHb59TDbFncPb/7ncA+T5frcRWwb5P8MQvAOG4wdbHZ/Do8fnI+8vx8fWJDd/qmfVpiOVlT9cXHujPSxt+riE+IiD+iBOAveir+Oxl/NrDyF6yuvaag4s9cobUnwfD4QU3SkMAIld467qcLW7ZukDltRvXtaAW0t3ZMagJAhNlbpeqiikTppTlafgS+xKA9YJu/SsgPXNMyZ61Ckq0VpGuHUDBNkY54oxdCSJlL2HD3l8aADwCKwn1HEJEUKT/+nd/6z/6d/4Xn371lbeXnS5q9tCoFp4Ls5YpYYVmJSaUiA4TF2dqZ01kH5zTwiiCchVGNpy2TTQ1AhwEUwFiVxQiba5E6NgYDFXZZvXMxdHk1pVp3UBZkHMcGAvyReDgqqoYlWURXOHDfjF+szz4ueErPzN59arfCsBL6D6Kj77X3v9+d/9OPP1gOX//9PTkbLY4O7NZiycNPT7dZnfg3IPDu6cn89QlSAmTgCgnTW1nXTJRzMLdfO+LIWiGd8wAhGwDz3xxn2dmZipdLPd3ypjGezvELs0X85OT7t5DKHxqkiUlAGLOhGDTPpx6xd954kJWi4Iro0NDRM855F5FwQzaaITkWLU/BPv9JyGGgM7RKIBaWy9A4sH1gzc+86pnvv39u7ffuyudABN4f3hy6goPolwwEhj1TaYrQrU9mZ/M27o2VXbEjg3NDITSZHdy6drls+Xy3Y9uK6IhgXPeua3JIKq1CtWg8qVLZEXJzHB5Z6+GeHR2+sbVg+3t4dce3oeyfGVna29QfXD/wfWd3d0wHlvx2ujydbe3W+78/e9//Z999C0XfKrbqEqEIFlUY6v9pIAKaJZe2zlv5Qm3g/N8KFuf/hvrv/TJ8Hb7MTF2cGMCeJn9KH7CAeMTTwDnuesX6KFP0dUzqcH1/vgbVevllcCZRbvmsAOqqZ2HtNhG/XxWYXhyYYGbB/bmJw+bMm5ck2BRs3pl7b5JQOvOGoEBjdgJAgA4jxmhOzdsNSCAV69cqa0mqGZ1C+iSARkykqEqUOzSsCjOugSmuIYce+bVs024aWUhmOWwgAyWPYHO/cqzdIjIgWpuChWJiXpDEyJFcKutg0MGU0PgHKuSc0VQiXGV5pRDVAgRHKIikIPHy9Pf/erv/tpP/vzxo9O78VHhyNpuockVUJktlHA4YdJSKIJJnk3REqonDsgJ4HFbX9vfkbPTmUTknGlLQJAIDAtD5EDgGVwiziudcFY3r376NWzqqcbKF2XpispXg+B92C6rK8XoVtj9gr/2pfGNG9XuGEIHOtP67fbwm82dj+D4SJazpn7/8PDDw5PT01k6XUCbcNEOO9STdDY9PW47U8AE0CaLCbuEaqoAMYFmRnmm86/6C7V+SFQEgZWjguKaQNkz5TCndYkKEKEYOzfcn4TJyO9M2kcnJ3cfdotaU8yxB4zej4Zxtsy9ieYn2iQjPB1llCXSZWkxApNBNrDRnJGzQbEAyqooVkDisqAqgHOSLHUtEV69efDq5153jj/4xrv3P3oojQIHGg+RSBHAkagigZogoYLxoBxOxuKskbZta9PoiCW3zGQ7BzuT/d2z+fL9h4/briN2SGZoZeEc4bXL++/cO/TDCgo2xqIIlYP90aCTNll3bWfyqRvXvnLvjlTh1v5+VYQPjx4dDAd7o4kDf2Wwd6na3sLhncXZf/In/13rjDo1EURUVU2aomgyJqcYNYd/GvYlwVbMHdXNam2r3SEC9t76upGrtXYW6N/Q3vRmBeCtsT3tF426JlD2PJkNwNnWNPJn9/6bvfZzvGh6PMPO04bhgmPC5i7BfoiSgM9uYxDsPJtpgyEEuiks7XeuDPCj7gB+TH+eYBzhi/xwcMOB8Ym3TddOIE9Wf3OOUxfB+uKU3/LC+8t7e9N2ycGb5TAOS2qOmMiAoItpazyYU+Ze62Zm2fN4xrqec1Yso5Vh+zl3J4MBCKpPsKrw4vRi/S/FnN0V8Fx8TgSECuCI+3USkiEQEeSYv4H72rvf/okbt/7ilz77G029mC2v7YyP59NoUpIIclTQYVnXQmBAxgSOUaXL/DYmVnYP0+LyjYN4clyrgLEh94tfD+DJgoOAVph5NmdmYEQPlyc/+fmffP/kYYm0XRaj4HZDdTXsfXF082eGt94oLm1jMNAZ1B+kh99t7n+/PTzV2YN4dq+t75ycnjw+PXs8bR7NYNFhNGyTThdNazpvtMkQvyCgNh0kzXb8BmCdYpZq9wu8FRSYtFfOWc8rz45e/f/kcEEEIyQidq6sBuV4CGVhKcXZfHr7oXx4hwZlmi4QeiTREDQl9kNkss129ZnXQ99uYBY802SYTqYgmQ+WlYBqYKaCRP1c6AyR0DkMDokliXZdMa5ufvb1vRuXzOyjb39w7737IIDouSwwBIWeINAjzIjovB9WfrLFo7KZL9Oy297eWsDUFVWKLbBNLu0c3LzWRr1793GjSo6JODsEDssyMO5uj5eSEhk5Zk+hcntbg0nwSROh7Q2ry9evfPf0iEfV5e1t592D6dmru9uvb297g1GoLg13hjQALv727//92/VJ3qhZEhTVHoszS6KyqtlwzuXHdWTij+Nkec5OcU1BXU/t9mOYBv71OEzXv+PL/CbueegVEfU25S+BTCHRy7xpSPgE9vpS73R/fQick4E3wiNtxeHboPBRJsllESeSIXjvY9tZFihl7rFCGdxkMphbXcGgCj4HFSACMJICIiTRLqbdrdGjk7P+8Hhmsd5QUyNjHq96aT70rYox9pZhAALKOTgcGQmYyMyIVjW6TxTveYCWx4TMv8x2BJidgMhRVgBYYO5jJ4kQQAFzy/vf/cvf+eu//m+/9eqlb7x7d2oyGg9PFmfoYORg3nZi6IYlSAwMiAkdEDAaCFJk3zmKZA+gPnj9yoOT0zYpIVBAyc2EZw2EgbUkLL0VCATeF8K2SItfffXTy9PTy2HymdG1nx6+8ubgyj6PS2AFPdHZ2/XDb+rtD9PhUTN/VC8OF/NHZyfH03pxspCz2hYdzjpbdtgpNImWrS47bTowgFYgJRNAU0iK60gWRVQgpewoCf0Jn/PEVw4zmUCpsmozgZioKsrREMpgiKRGSRYnZ6muY0qgPQffA2kRtO0IyCj75Zh1yVVFN1+utZmbFJNePoL5E+Gc96UxkST2PsWYTyI1QwJyrMqIhJ7AMwYCMUkRUgfO7Vw7uPGZW1vb4/mj0+/84Tenx1NQx9XIhxKdS11MbWtESGQpgUOuCmnTaGtrfGn86OGjxcmZqVSD0nlnZoAy3q/2rl9S7z6+/aCpE5InZjIkJvAcCu8IGXB/d+e7Dx8CO1/iZFQNykKIHi5m13fG1y7tP0rNYV27EK5OhrXKw9nZ6zs7t7a2DGCnHN0Y7kygKN3wtz741j/5+FvCZF0kAAZMaqhKQClJhjC1XwMAIqpmP4gnYpfM1vCv9aJMJDTtE32JGTJNU14C1jECS5nPd440bPj89Mx628g0+pF3APY0w+eTWkF80sfn6EH9waTTH88E8LzTHJ+/2ejfUN6IeDRaWW7aC1j39vwKTytGXYbXbb3eIyTHaalG5ys/M60GhR8WC11MKG4NR1mzqiQA5giNEMxO6+Wtg71l0yyazvAHUgr6nFEgAiNbTwB2kWsChqCUhTdIIr18iqmnjSKAY7JeEdYjXsR92cvqNlqthp1jAyRm7KG3Ffjk/HFX//M//fLPff7nDqfzRydnY0/bXC6bWDEScZcEAB0woTrnCYQIRoNhY7pgRkdAKAwnQUa3dqRuFQwcoiMkRkcWEIOjynHhQ8kD53eo3EK+yeF/UNx44/qf+1R1sO8nAZ2ATmXxQZx90D18144/jKeHaXZveXz36Phsulwult3pQhatTTucd7hM0Cbu1OoEbbRla01EMTAzUcw73gzvZJanmmUnsb6n6y198kfcU+1slS6P5IILVZEIgAjNUhfjbKFdXFvKrASE/ffHZcNloTH2wwQCAKZl47dHSGRJV3PZBoUIGRDNJOu2VjaolJat356k4zNY9RKGoOzQIxYeDDRFjQnIwlZ54/WbN966BQAfv/vR9778zfa4prLaunojimgnFqGb1WoRkHKp48K7YWGEqqFpWgLfLutsKUqOY0qhoCuX9zXg4eHRoonoPPsAaohKhN5xKLwvQtPWk93dj46njcL2aHD18jYgnC7bs+nylZ3Bwd749nLmqsF4WBVlcRTT0vTqaPz6ZAdFC+9ujvau+61tGh0u5v/vr/92jdpT4URVzVQZOUlSETRA66EW034fsCm5efat/9S53gPXT305lEXqREWf2goQmGwgDfgUYPff6wHAnlg3vii3FsDZOoUK5IJLBF4A7S+gYk/TtJJkVxEkPOcvZv8v3WDU6ioqZDWi9B7nsCmPwgvK754BeQ6VrJK2AJWMLN+o51o9BGRWBSQFRlQ1VTLO/9FvPgAzuz6UQ3IuaozW3RhvOyAjUlYESGj5xRnCw7Ppa9cuf/jg4aJue/gG6OJm/6JMAbNrSJ7rV3IEAHQr9i/63ND3prcuQ6AKiIrA7LJP2mpPjkpEZpxDuwCJCMCco54+iIjESJQtrIkIVJHJCKkM7x3du/7ww1/69M3f+c7bCro3HuLxNMVYlm6A3JnkIAUCYEfkmAdF5QgdFp5axo4xBRKHo51yqdqpgmP0TJ5C4YpBEcpQeX+Jihs4/Gyx/9PltS+MLu+7rYIKB9pod7t7/G57/y6e3Ymn9+P0XjP/YHZyPJ/PT+fdLHWzRme1zWtYJmqjLTtoFdtkbdI6QkzQKWRuT8Zbes+AbBNmiGhqkFPF870sCOciTyImZGLHxs7UnBokaxetpNi3dGqbHIxzui32ZGONicuCvLPsD2oMYNYpibH3SVpgRgSQjUMrM8CQDXviETpnABK19IGADdAs5WuVyuCKEDVq2yLCcHv82udfv/ra9enjk+/8y28+fnionRIXxf6lMBmnLtaPp5D58pqfXLkMVBUgGpvORM20a2JZIRJn6/z9neHWdjXkgwePT2bLJaAHYMrrM8/sYOC9QwBSVRlvTZZRj+rl1VcOblzaOZnPVFIBsj8Mr+0ffDRdLIpwc3e/bruHJzNXhmvDwef2d0kjAtwcHFxz2zswViz/k6/9o4+XJwCEYhoNxFJSU9CUuph6oW0SzMwfzUmQhhmXW7Xbds5myaUcAQ1xgw1+zqkwNLSNRK0uRutbQTg/T9ZI7DnsbGvSoqn1nH3rb3J4hpYYNxwpnotUEdI6K8KeJjQibLiz5Yfws54QV0AOrvx8ntt/bxJneq4BsZ3DXZvfLD/mCeC54I3qn4VNKGZxCOJ5+gOuPlTscXgzRMU+WDEbvKhuMGs2noy4k+7N69eHg2raRDDWvGNCMDQzXKZ459Hxa1cu3370+Gy5zMuTi26d+FyXjp4oAiKrlWOWliIIraBHBGLOA0GuCpp1aoCMBAiSdWMExmCIhEwI3pGCIjOxQybEPiLETAkYmcgzEZnyNz74zv/4z/3yz9y68u37D3zhr13efXx8SswVg0DRSWvGisCeyGMixMBl4cvCTYJvCRoGK11ERiZlK4ow8G5cFAdhsO/DAZVvuN0v+ctvVQeX3daQHJk10B22j253x/fS8d108giWhzL73tnhvdnsdLZczto0b23W2jRa3cKyg2ULbdQuQdNCqxDBUoRG+rDAqP1YmMxUel80zUwGQKDePTgnbTgm9L2RTkbtxKQT02RJJD+sd1bOHT2+ELQkMJOm5bKIsuzZY2hgEOdLtz1KMcJTXipIDKhmBmiYU4OSGAIkjSdnVDjtInrHZQDvRbq2WZYhXHrz5vW3bmHhju8e/sHf++eL4zMwoPEoTCoqK4w2f3QESJYEkcihMVAIWBYgKU6XJgJMuRVQRTFFjwd7W5f2J+PB4N337z1+eGLM4Ip+neSZHBaOKu8cMzva2pk8ms4GzjWin3/zRod47/B4XLqhc7s721SU353Om4Jeu3pZYntrezsQjYflp/cmYzYTPhhsvT44uETjwg3/3jtf+72731UCjRJjTDElURAI7Jdd0+d/mSKiiYLYKg3+/F6yi7y6lc/P82HtpxKpbCMIfhUQ/2xd15MY0TmlR384EcEP07YbPKnSelEP/1waKF5oZX7w63UvxrA2GUG9H/3Ls1bXo/FFCqWpvRgduvgrXbxFN/q1XtSD526gOWpj1ZWzafatBMzaQlFk3y9kkQyhi1FUzVNr8frBpVs3rn/znffRESQzynyaLJLBs7aNDx+9duXSeDp7cHyqRKt9W998nP/Sji50Lpj1eEDOA65TXMnUsqND7gIzh5mZMu/BOTICRqLeQx/NhJiVLENATEQEnj2Sc96TYzRj6FFvBSRGdo6J1KDrmq+8+42//FO/tGzn96aL/eHwlSocn54UjsoQmuiiSkI0h947T+TLwIMSHHFg8yyM4rBlxuGoZRwEv0P8iht/trr0eb70erG7R9UAHCNGgJnUD+X03frBe/X9pXVFWf2Th99/JPXh/ORkulhOa5lGm7VUCzYJm2R1S51YG6FN2nYQE3QCkmlHqklBAMTMDEVBEQTAFHSVbY2IRK4MksQkb0PZooDl/I3U94OGmTyVg3M3cIYL1kzP2ehmuFmJGFLvQA+exZTBqPAahdbuOpmXojF/H/bpaAqEYIrOK2Gxt5WaVlNMsYPUTPZ3rn365vbVS/XJ9L0/efvxwyOtBZDJVX57xMNBamI7ra3pyHG1N65FQQSJqAxIKG1rUfrBxTH4YKiR0pXdyY1XLsemu337zqVL+6entfkCEMgRIAAhsY58KINHAg68s7dztFhoSl/61Gsfzc/unJw6V4yLcFCVNy8fvDM7ff/xUZhMPvXK1bPZ8SuT0Wvb29I21yeTXWLTeGV88Hpx8Crub7utbxzf+zvf+u0FtCIpJUkpxZREBABEVUQsO4CKmeiG1bP1ajC7cCqiXcz+tfwmI35iR2V73kZzI0oewchUwPrIhSfR/+c+wzP4k0h0QTlkz2QT2Ubn/kO67NjTqQMXKou9oOS555YJ+/GY/Ju+hN3cJx8tNhRYm3bWtqo2fdk0UEBg5g2m15qfCm3bNHULBS+kS95+9rOf++Z33wHvkBAJM0ZsCobARNH03Xv3b13a//Tw6u3Dx7M2ZjD+uSsJXJs6sCHkMDteFXXvWKi/OBgZKUvDyAEQEzF3kIiJs8cvKbH3jpTQGB2yJ/KMnonZETMxoymZoSkxiQESOs+OGA1SSWdd887993/x02/8/rvvzVPaGlXbJDHWVekH6FtLETGSeXaMGEKoBsOiCuihqIoiBCUUg3E53grjW37rU27/ZrG1Q1UFDgEEZKHNaVrcjkfvt49u6+n97uyj2eMHp6eXR3uPF813b3/U1rVMG513OO9w0WmnFA2TQh0xiXYRkkHb9eHgBqC4tbt99ujYDAF7Sl9upkkZGVLvAgwAoF20LoGZqoFq1hkRUb/61fVh/2yI98XM7BxLJV0kR7oe6hHAIE2XXBbaReutZTe+BTVfAMiE5Civ/IM3TUjWLhfB4Oq1g703X8FAZ/cfv//N77XTBpQA0Q2HPCyBCEHq06kZgBGxQ8/s2HmHg9LUJEVJsmJ8GBACgVG6cvPaq2/eYh++8eVvzWfNYDKwokho4Ci3GwbmHQ4K75yZJQ7F1t7u0WJODj/z6Vu3p9MPjo/DoBg6unWwsz0Z/vGDw4dtt7u7fevK3mJ+sl15x/j9ux+8snfpalVKV1+Z7L1WXrrF+wd+60HX/j+++o/vprlKkiQxxpSSmookBuxS1Bz6qJCNoKE3gMv7Gjs/7ddTHcCFPIAfUqtkGznbL8LMV2i3/RA+Pz/kq1uvK5+ZrfJnHBzmelMdgGxUdx6xBmrZS7lnzK8G7xWn1TDbG/SeEmq0gfJfyAU7r0kbH0Am/yIj2bo056dyz6CH5pSpNQCEtPF5bbxBjnqAHwFVAchIAcARMa5nSM1Om4bUtPXho5O93d2Tbv4ITn/pp7/w93/7nx/NlmBmlJOtkI1MLQSHoK2k9w8f7VTVKwe7iy4+OD7tNAFybwUECGvnAEZAZHL53MoR4gQ5Bp0MLaFmiBGRlfKDycyQkJiIIZCH3huGCD17QjR26Jg9smMOHpnJIRXBO17RP8GIqRMFh8TkgcySoteBf+/47tXdg1/41JvfvPNRp7K9UzYtkuqVvb1ZXNZg0YCJAzsf/KAsB2VRlmGnHGy5qnLhALdulpcu+/EYy8oCIbQgtbWHafphe/xB+/BUFida34mzj5Zn906Ozk5ms/nyW4v33rxys5rZ8uMzWDaw7KwxFtOYLJolhagak8XU+/ZIljQQRJkenoIhCJCoioKCGYGAyprt33c8akrM/XywwvF1Ra9eSzvPceULuP+Kr0FgaLgpODHAnACcOzhmcOcW8QhgUY2FfSFNh6SAgG4NETF7MkZkNEMwUhFbLBGBU3r9C58qgmtn8w+/+fbsdAoJAYjYQenCaGhMKSZVMVFgBCIydUUIg2o4HnRn0265UDuPw859Mnk+eOXg1c+8oap3PryzTDBvEjgebY2WbQfBgfQJFD74whEgiGMIfrQ9WcT6ys6WAXx8fGLBh9LvFf7Nq5dPYvz2x3cS4Zs3ruxUxXR6VAaehEHsums72ze2x91yfmO8f6u8epW29/2oAf1Pv/Hb35reVTJREMWoObEmEZAzW7QRc++/ltKImF3gwiP2H97aLgERkPNmp5dNZGXMBY7/Jh9/nSOGK8vIp7j2BGp40cWzN5zQDZYor3bFejGtVzZMQ/GZ2ilD6pOF4WkDTV0le9vKVABtM1tlsz5sJN08l4RiL9CFae8m8hyRmnuy/OEPeOaLY8JzZM2fYD6w5638f9S6mjc5faCQtU0EYDTGc7ARlk339p2P/uJnLk9jfdhMP7V1/dd/5c//53//vyFylvspA2QzxCbF3n6c8Lheni6W+9vbt65cPpkvTpeLlPuvXoWA0Pf7sLLtV0DgDaMLJTS0HBLNRNmvAojz1IGI6NATKZmgBnbOO3QEOeYJyTEH74Pj4Kn0oXTOIbmeiIVqSkzoWMyIMPX3jekQvvfo41/77M/89KtvfP/wrjopBkEsiZfLk+0lWAPgwFXODYpyq6i2i+GOG96s9q/T9o4bDnHASGAmkDqIR2n+cXt4Wx5/lM4edvPjbnHczB8tZg8W85P5vD5b6lmb5o3W7fc+/MbNV27Oa2ke1ZgAomoSSGJRJEl2VYMklmRlLwQakyXJBF800lbzMW+mmKNM8An1CyAAOMY+wOf5rdazOv8LcXcEiAS4GjeyMFcVFVAUmUw0s7cAgdBSbIeX99vTmakic79fyLsGNBPVmFU46AfVZHuv2Bqg6em9w7N7h6IKIQAwAiMjDgqughF1i9pWJhFuUBXDCpC07brZfIkQl42JZhaxAYAJBbd35dLV126qwfe+/d7pdD4Yj4rRGLyD1FWD4my6YGQhY8aqDIyoZuoYCh8GBQTaH02OjuctGju/XZVbO5Pt4ejt45PHzXI8GHzm2gGAzpdT52BvNFKRy6PRm/uX62Z5ebx3a3D5Cu3sFRPD8Bvf/6N/dvvbgiBd7FJMSZOI5MA1wbqLIIpqZmYiWbuX0f9suZj/MTXI1Kn1Sncj6On5h90z3Tqfpze6KDd6+mEXOPT6Q0wALwOg2DPP0j8LpOSlaKBPTcJrMuVz3ymzl90HPFcTcI6VP73XztabG6l4+DQGl7H6pxExMyDK8UEETGh5w7qmDPRaoK/96bf+wq/+nALeX57uuMlf+qVf+Jff+Pp7H99DInAAqCBIgAiMgKpJ8+YK8fDk7Ni5rXF1ZWcy7+KsbXrPEmLMXb8pIRoAZ2NP2uAskyn3ymIBMwLHeQfATOCIkRFQmYg8l84hMzrwnskTI3l2ZQjBs3OudK4g9oRV8P3bweRdAISoScxUTfL2BoGN3nt852dv/YRBOk6zhBAtiaUwHI5D2Uoq0e356iDs3CovXy/3driswAX0oKZmrXVntnyUZg/S8bvLw/syPZXlSWwfzmaH0+nJbLao67bt0qyVWQvLxIsOmzbV7cOT9y5dv3rnwUKaFqOiGCWTKNAnbqKpgvTZy5nBn9m0FhP70kKQuus98bLkida+6rJ+V5GJFGSjAPQButlqAzdIhueNJWRX05WKMDPTs+JkZcBnmGc1U2VfmCRT6dO7mDg4I+BB2Z3NsKf/miYFNBABJBfCYGdU7oyBqTmenr39cUqRggNywIiODQAiArI10rUL8I6992WgsgjDksjNj0/isgYxVCXEXBrzUqEYVTuXLxXjSpK89933l130gwGFAn0mIBE7NxqWj46majAYFL4sLCUgNAKo/HhnvL817GL6+OgYfVkUxW5wn7t57ePl8qu370Kgq/vbV7cni1gDATvaGw4GwXmgz167UdfzvWry+uDyJd7Z81sew5cfffD33vvjJVtsU5tSEolJRFUl7+0hJQMRS2aiTKTr1JcNIZhZ5v0hmAAo9aFfeN7E6yqTy3QT784eq/1nlw/xrCp4Tm96ATffRPlx03IG177/IPiJe1vTFzP6f5RsgE9E0n+C63oBNHmyruEzeCzP492fB2y+bAXDjep4XnD69TLhj6Hxx2cUau+5cLSs2xXE1v9oRvjo3fc++ODjvdd3Pji9+/H88ee2bv5H/7N/9//yt/7T4/mUnLOUmXYIYJKE2KGJaTQiRGxND6dTRzwYlNvjcSup06QJQMzAPGdgpqcCKZrltQKAc9SZZNY/ECEhEDKRYyZCYiYGZkdo5JzzTI695zJ459ERB+cL74Nn71zp/MD5KvgyBARw7IjYkMFUTZJZAkumq/hsMsE7Z4dfuvH67bOHC00JRUEDFdthNPGDAx7dLC7t+XEBHgHIFMEa65bWPpbZ3fbkQTp5lE5PYzuT7s7i+OFydrJsT08X0+mirpvUtNwkXEZYdNpGqzvoIrUyf7zwHd+4df2jb7xtEUxUo4Aoi6poTjmxnA9ogHlniwjoACQ1rStKcqwp9rCMrTeBq/lYxQCgAwoFCpkqEeeU257ajytNvqwiPtb8XeY1hIArIsXmBdsP6ZjZAFZd3qkPj3OUNIBa6paPjsrtcTYuBlzRjL0rRqNiMmTHsqxPPrwbu5RRQCJnAlw6rSP6AhRMxMwoMBdhdLDtfGjrup7NU10Du265AENQ9UWolwsFAeZqu9q9fokrP3+0ePzBmTFxVZSDsmtbNVQgUQWwajLyIUTV4daYGRuJ5AlAR6Py4PJl8nx3etqkVA2GwDQowvWd8fuPDj+azbd3Rq9d3jW0x8u5954Zgqf9yYiSvH7tlUWz2K9Gr40ODnBrh7YC+o/r0//82//iyJZ16pIkSJpEYkopJRHxRE3TWpJVAKSomqlA3rCtAOA1FoTrHLoeYXkJ6o0lMzznYZ838s/suRE2TMme1TjjOV8I/6xiEC/mGdgFB+kfz9H/g89n11vnnJ+XfQHEJweuFfR/4UPgFaE1i5BWzGo9zyy44JhjDCvazmbyDqBuQPznjj2g3EcvAdimt7UiZGYFKKBD1dzFYTYVcWw93be/fixJKNlMQBkFAUlNEAyIutT9k9/+nf/Vp/+DQzo+rM9G/tGnX33lf//v/8//b3/n//NouSDvgQxIVRUQVRSRkdDU8nYBgBLYtGmp65x3IZQ+IAHm1KnceiOQoSExZGkCGDEX2ZUaERwBIjtyiMyImWVPSICMyI7Ysw9Ueg6FD+y896XjoXODMpR+MPDlKPihLwr2TMzkmBwwiqmIRJVW0yppwAwZADFZUy/+3MFbd6fHFGjLDQ5wayeMxlwGdGhkqKKpA5nF+kRm9+PJw3h6IssZxJNu8WB++vBsJgYs+ujw8NG8XS67to5pUVvdWqfYdNBFbMXaCF3UThDg5MM7FNOV69fuf/8jNOxJVtInJhHwuXxv5dKyEmOaNI0PPgqYCdIq+0FppenrQ70AVWPrfJXazgRArGePmgFoxr9xnWucfV7RbEXgALjAKFuTC8xsNY+ydBEs+UnRzRqg3lPQTDBBMRk0Z3MKrhxX5fbQEGReLx48Sl1aJb1k21BTRCAI1dBkoUkAkAfOlYUxgeni9DSllM3Oh6Od2CWQHPgHUVpSqHaGo0u7XJZn08XiYQ3K490dJJov57FeAiAREyGQA7T9yzvzroPgWkQ1NYaBs4Px6Oa1g/eOZ1MBDVxuDcCwKgsgfPv4sRJcvbQVCne6PDMm5UDMIeCVndHQuZt7VxStLKvXJ1eu0c4+jMeuOtLF33n7d99pHs9T08WYolhSbaO1EVIixa7ttBOTXrONaiaCon38sq2odDn4Li8cVcAwO/+smPiytnJZGzqBATOLCAGr2YXApWccoxva0qyyeepw31DP4sXj2C7g+2gbrM1V3bqQFykXTk54Jn9y45ntxXaTT+qH0Z7829VMQ+u6tTKD082XYaao8EnzAPTpsQDtieL5PNSMnv+c+IMr2A8C3NSUiF5krY2YojjKyyUENBADtCylQXDf+pNvfe+b737mC69/6+H7dxcnFRVf+vRb/8f/5d/8v/+9v/P9+/fQe4yCAioAebel2CP9a1CBSA0EYNk2SODZEbNzriDMS+CkklfqSKQmzEDssl+jEhCTc8REPjgkQkeO0SETgAveewoeSxeKIhTeDUJRkd8qy1EIozAchWrii6GvAnsi9uiZHBCqSTLpTDuJG/ZJyOYCuB0cXsed1/aulhQccOiZ1qCgrXZnsjhsj+91R0eyPJX6qJ0ed4uzrpu1zbxrZm17NF+eLOaV4rCj7nDWLprUdNpGbDqJQm2EKNopJEUxi4pmpHD83p3Lr926dPPa4Tsf5ERyNchbXwMjYgxsZhZBrYeDQC2zMFPTEpGo5Fydc2og9ALEPjpQQDD5oop1vW4ln3FFMOQQ395UHJ++HdfC7gtHARk0x2fF3gSXTc9ZMURysYvbn75R1bU6grarj2ZxvtQuIRIQInF+2edOjapIMLy8t3w8dcPKJEpKFkXMeFByESyJInSxa2dLSAqei9JfvnnZDQfHRyezedeeLIC5HG9VoVouFl3sgNkMmb0hFFVZN4pIk2F5+8GxojNpqkFx7cqlK6MwXbTfvv+odj5xURUFM41K36XuLOn2eFB5JxrrqL70xByYiwIOxsW14WDiK19wEcrrxdYtt78DgxFXNcg/eO+rf/z4/U5ialOXUtPFlKKKsKgkS0lSJyYC2qewmoitnDzQbGWfuBrL1p5OL4egi6S1tuP//+elgJKNt8rZBS4qwSdwA30ixebZVWuTF9T34339WX8de5sbfFILZxs7hs3/zpbO65+iK5+cTb2C9TslBIMUEwI65pQMQE0VGE0V2CGjRPkv/8vf+D+99n/4wv7r3z796KPFISG8dePq//Vv/Md/+7f/wX/71S93aAQEopjQ1ExVRVaZojkavB92kJ2hdpkzIOKRiYkROITAUDIH79VE0QQEGJUAkJjZMTEzMnjPQOgde2LPTI6dp8K7IYcQfBXCqKxGvtgqBtvFYOzKiR9MQhW4KDl4dIGDI2f9TaadaGcRAQO6ARVDHJZceAwVeu4LMCXQCNJZN42LB83J/fbxg3Y61+ZMmrOuOW3zP/W06RaLetnUbRebOtXL+mRRV4IDoemjmcaESayJkFRVICZWwgRJBKLkzZ5ZevD99y+99frWpf2zj+8ZO09BUC2KqioqeVMRTCtQYBUDYohqgGrErrebxT7LCYzMNDfjPfVWUKMU5aBbNlmem/mgFwwcN65JXI9yOWrxB2l9tGvjbMHjQpqu8EUxqKQMispkXUyzjx5apwhMQM4FBVCLgEyOV3pMQ0IKZXKIntFTN5spAJaBnIOUiFljMlU0aE6nZFBMhn4yHI6qiPjg7qOubZHYh1BMhqAwPT2T7BOelIIDQENjhtRGRkptu5hOJ9vbN65fHw396emZEp8ZtD4Yu7LyPlDJTpMMy6IsXBfTvGkGw8J7x4zeu6L042BvHVyK9XJ7q9opBpfCziUcT7TcCmND+r0H3/6te9+epnbZ1PO2XTQpdp3EJF0agDUSu2QIbBpRFZNYkp4dY1kuK72Dv64zgO2cF4QIspIG5BYKca2w3cTpRPSHOQTxRbtJ+6HQ+X6kJO71bj9eNP/iE77Yqy1jFU89cvPwfJESGJ/sh/rpGZ+DnT21SHkiIev8MZu7+D5Q7VmazLVLLj6fAPUSEgmVpBKjBuIuNUC0sqHAtU3Q/Xv3//bf/bv/u//wP/zi7qvvnd253xyrxdeHl//jf+vf+8nXPvOf/fY/fO/wHg9KZ5S6pJIgoebxysQ2phykfjuZ1eXCJIhCACieuLHESYMjYER2jjl4JoIM3DCz98SE7Cg4hwbBORe8D1z5MHRhEIphUUzCYOzK7TDaKQajUEzcYMhVSUXJhSP24BhYgUGVkIwNARjZgydARrcK3AABjagIsJDmTn101J0dNafHafkwzo66etq107apu27RtrOmnS3reZPqeS1tm5poLaS21bqbNZ0BDdVNz+aWBKKAJBNFyxwOw0z6NjBVVAWDR++8d/0zb1rXTR88ilGDD0ky64MgCfZCtr6tz5M2rnzZkMhMrOcHrsQWa9t7zfYNmGJEg1AWbVO/4Oa3CwYkoBckYueOs9j7+RgQOO/8cOSrorx5uZ0vbdY2yzadzLTrlh89DHvbZgzUW5ZlD1dUhpxBJAqIyMzBm2n3+DQWCw6liZJ3mkREyDlpOosRDHzhR5cPqPRtkuWyTW0ixiTKRSjKkojr2VI6QUAyMFTgPN12ntCjCcjOznA0Hrz1qVeKsjyezR4ezi/tTPx40DatI55UAyBDsINhuTUZPpyeHc8X3tN4UHjPzkEIXA2KwsNbB5dM0rAcVL7YK8Y7OtzD8U6YIPLXTu7+xnt/9Dgu583ybFnXbWxaSV3SLkmUFCVGgSQr7r+pdGiGgvm4NwNVZSTL5K5M71Lb5O7/YKbjj3bIvvQ343/vbYIuHO29w4TbnIHtvPfHiwPx5lCs50yKnKHaY0HyxLHeEyE3ZNn4HGJW/9bqGrmzPkyRGNZpietIRQPITZv2OZ898xoBTAABVIAZIHcKSMgKsGzaQeXm87TaWzAAIiUQJiLy/OU/+crWzuR//e/89e2d8t3FvXvLs0XXzfzsz3/hJ770xhu/+dU/+Mff+KOT6cwFlww1oeVpwDRv2wAAHWenUVzxmrIzj2NSUkIkZiBIkMn+oAwdCDI4B+gJydAhexc8lSEUgMFxCGVVFENfjkIYF9UolNthvOWqiSu3Qzl0wyGXBRQBQ4Dgey0Sknns6+bmrJRPVYuQGmlP0vw0zevY7pU7h8uj703vLFIzj91C00ns7k1n86aOsZ03TV3HxayOydKy0yZp02lSaTvqFNu06GJJvlKqFw1m6rqhqQoyqGbSDppYypwNxBYefP+ja596Tdt2/ug0dkreWd/0o6mAAZIDMC68xWSKwAAikEQNAT1ApleZma5kX30oQmYUIEGUztC5UKSutkzF4l49jgAo/b4BDdbhACva8Pp6trx/Iud8iWFYQuGdY6ulmdVn79y14NLJLM9ROYw6zZYuhNR2gAhM0rt9IxJZr+h2oCadZLmBtZGrEoLT9Q1lyuSH+9uXblybz2aLZTs/nakaF257UM27COAMsGmSpjY71uVcbgqZcZZGo6oaDTGE3S3+n/z6r713+8P37x4mOSqrQRgMG3LHy9hG9VWlHgLIG/s7+5Pxt+7dXyQNg1AGB2SEwEzDqtgelpcmw61qoDFd29kfUzWScNVP9v22IX1v/vC/fOf3PmiOZ029bFLdpS5KiiJdpJRQBNTYQKJAEjQ0EQQ1tezd3a/cjcSkN2hb62ZXPtumuiZkIrDpeQQvQnbcWreJ9mRbeW7sBP28vrEh6FUzT+mWenepp8kvijmABFBR8CXngB/k/fnScZJP7xguHOeb3kTn1PwVH9KeHHZ0HaWliF/61HNelgO4ENS+gv71wjJkfcM89eo2o2CeHq/WLM7z6rIOiIeVpQ+5Zy9PaBWqC0Dch8CclwEAYF6t8oCIzEEIePVg96O7D00zq5ORCRwgMzGDIypYHPzCz//s3/w3/72Drcn3m3sfnT0igOuD3evl7iU/mc+Wf/DOt3/n+19779HdedciEBqqqPQzbA75yzY/QEiAQGYeEdHIu6whUAZFc8RMGJwDBufZM5VFKIIPRMG5ItDQlQPnQ3BFKAeh2AqDiSuGvhhxscXDLR6OXDXEUOKgcmUJntFxL+q2c8YXbrIZBEwbqee6mKblWVycynKpcSEdRL023P/mw/c/mj2uJbWireA8pYenxydnZ8u6WSy7uIyx6yyqtZLaTkVBhKNqEzGKddExQIK4XIIqGIMqIptJluSZRksAlgAQyRmIC3zzC28d3X5wdu8QAckHjQaSpaFAStnizSStOwhQgGyl0edqGeYlwYrCuV5Nred3xx4JUupyY9m39bbKaezJBYBrXjAaECETFey981WAwoOZpa5dNBZVkhoQAAGTG1XWttp0hghoKAYGbjKQpFmzAGqIiNyzmVUEsiMpYS6L4JGrQkUtRi7CYHs83t8RcvV03rVt13WKDojY0WRY7fji9ulJ7NsXAmACMxBGpyhItrszLkaDpUBEZ0l+/S/+ytHZ0R/+yTdCNSjYFcGDB0VaGuEguEHwqG8e7OwV/nv3D2tyRXBV4cvAjBaYy4HfHlXXt7f2R0NWuzY52HLVJZjc8gcHfksNP1o8+s/e+RffmN5+NJ/Plt1s2S7apm5jasTarjBruk7FIGmsG1Igs9S0CAb5g7a1ezOBChihicnqZJVVLNr63/1woNlfAXWVq21rFelTBWDj0FwVgI2mU+2ZwlXaKAAXICDJ55Ktv/cHHP0XF5U/GEi3H6YArHzO+SJ79cKieGM5/Ixz3j2/KOnLkDvzmXuurkJ8gchrpefAZ6KxT4k16BlvAT7pzX2el7upKrBz5Z4BmFFbR0MaVMVi1gIzqBoiSk8QQcWc6fT7f/yVew8P/8a/+dd+5tM/scOD96YP7sxPTtrFlWJ8Y7D3b//0r/5bX/rlt+999PsffecbH3/v/tlxnToRyaOIEWruRVehwcGRQwjMSKBqyqAMzOQJPbtAzA6dZ8dclYV3XHhX+WLgeBwGJXPpfcnFgMMkDLbdYOIG226wh9sjGgxdWYBD9AiEubF/Busq30qp1W6Wlo02U5kvtJ7pcp7aJqWlpKWmabP48PjR9Z3Lcvz4pF52ass2pSgT4GRusYy0jNgkigkUVA3FIAolwaQsCkkMILWdcyFUZTdfgiTsYz0MNPd7tomtEIC0cvs779z4wk+owezOA9GOOViGd5HMDJnCoGxmi96SUaC/0Aixh/UFCHO0rOH5bbZ2YUIA04TsOISUOlBFOw/LwPOeIxt3MjMVA0elV+/QzJrYLho5W0hMfeIFMblgq6haWdTlzqg1sday+BzQpBUqfOoiGlAIwGSpyzY4SPngBzNAx/l1m8B4f2u8M8Gq0jZNj0+X06WakXPoXX5pRAQAd0/OohGcB2+o9ca7ujUaXrmyF00fnk4bI2CbjAbT5em3Pni/3NoFUHQZh6QIEAmq0k8GxaevHqC0f3r7XnJlCL4q3agKFbNDC8FNRuWlrfH+eFAi7w0mV8POxMKr4eoujxHwg+Wj/++7f/D2/MFRPZ8vF8smNV3Xdl0UyaZbnSRJCaNJTCQKmle1vd+ngp0zcfMArauALgMVfSaqk/k5K+Po7PX00rh/z2m8kNN7jo9vnCe9fbQ9rXZaXzifmBX6XC+gf5Woz5OvYcUUgp/61MZpvuGc95RV6TMngPMCcMGT5zl/+hRsfBJWWsHxTz2eNl6bZRdDQ9iQTQMy2eoZetla3gjmf/oBHABpslVtTwYff/QQiIEyIGPGCETomAMTkwUf0ULlf/Xnf/Gv/4W/dGlv77A9vTc7Wkg7dMVBuXU5bO378QBKSenj48N3Hj/43smdO8cPH09PFm3TSCuoYqoICkAEjl3BjGiG6hwj5wxwC8wlOe/YexfYl84VzpUujEI1KQbbfrhXDSdhsOt2dmm07YZbflhg4ZHdec3OVh1rk0O8iJdqstRqt7R6Kc0sLefSTHV5Fhez1Cxk2XTaJGlTnEqzmLelhNcv3/jKB28/nM+7KGnZBlMQO5nNj6azRR0liYqlNkrbQRToEsaEApASGpgk6VIIHgG72dzEsIeALMuQ+4QWAKOcpIVg4oeDS2/cOv747vL4DITIOQCwNuVPsajK2HaStGdvIqGYiSEiESmu1KTnVty2chfPt7ciAgBzcEgWm2XvB4WAzMhMReDKo2PzjITcJW2SLBuJSTQPK6uBg/o1PzFmECk/tStDsT1Z3D9GzRE9AERuUFbb42Y212WnkgzT+oPpmX7B+apEBheKYjKuhuVyOp3NFmqAzJjtph2AYyMidsG52DUpGZDrLY0YwDSUYTIebe9sicHZfFE3LbqiGFShququ2doZJOazWUeAhSdkIubGhIbh2sH251+/9fD46MN7D9D5siwCU1WFQXDjIgTPo8K9ur83qkJM3eXB3s3BwT6MbvD2lh8T+A8Wj/+LD37/O7N7D2bTk+msbpeLJtVtV6eUklqj1nSVWOy6rk2aEqqhgqSICiAC+XyXdQFAyFkuppsFAJ/oczf0YmCrLCDTjczDF04A58WmbzEpR08+fSg/LwByY5eJKp9oArjYif9ZTABrWupzJ4BMg75gX4/Z+eFCAXjeNOA2dsLyTOzJNlMunzNu9Ef/euDKHzhCXr8hsqFeONzxHHraUCTr+T5gpQQmQrULzw9I51nBBMDOIN68dfXoeDqf1eRcHwS7Us+Sc+QYmY1RSMXSwf7eX/zlX/mrP/cr13b2Zzo/Xk5P4szEBlzu+NFOGO2G8RCKHIXcpOa0Xj5eTE/q6UkzP+0Ws1QvYiuqJgJk5pAAPZNjLpgGoRhxMXBFxeUQyy0utorB2FejMBj7UYVFSY6RKb/2lb8dbOzi+/zLDf+qPnsWVEw76GpbLqWe23La1dNUz7pmmtpprOexqVPbxNSm2MS0lK6L2tTdlhu8snf56++8+2g2k1a0SRDVswHTg+ns+GSqjUobtYsYk7YNiIIASgI1ELEoIBAC+8D1dG6KpsA5QEvTOr8pm5NQH/8EXPndG1eas/ns/ikouCJIFy0mQMqWlZZdvzNukxQNEMlMMQRTMzHKhvJ9F5mTxVdes4YGBAxIvc82ewaPWBSEjGYau9i2EEVVIUl+O7F3DSMAQGYgMKKVWa8y8YY1DJVbWybaLpZErsemQIqtIXm3fHSUcereJoSI0MJwUFzehaTd6Tw2nYqoJ1MDYl8VrqqaZUOeAA1yJgOSqiQRXC3HQVI1Cpeu7I8n42nTPZ42ddNw8Ew8rAYCOG8TMLz26pX7JzNFT4SM6hFd4dTB+NLWZ27euHf06PB4FsqqdDjwXHp2hR+WbuDc7qi6sbNVOWq79upo98bWlUs0ucbbOzRmoPeXp3/3gz/69uzuw+XsZDpdzJdN07ZtvpY6FYUOrIncJe06SSrZwyMlEIUEpgIrLV6WWlvvCN1/sUdmzPrCsCaC2+rIzllXefKzzb2jbBzQz3bHJGOz1HsN6hO8wdUCcrMAXFAI2zpDmLLnvj7Ju39CeWCmOZDnpZbHaj+QafmcApAZcX05xI3z84JSGl0/P/XjUBbAvGwB4GdpAnDljP+jF4BVrHwmSD+zADxHTJELQA7/ANyYM/B8N0AEyM7Aqspfv3rpvQ/uKBCQAZnlBBVCcIxE5MgQLaeTeRKw/csHv/BTP/2Xf/JnP3/ztYA80+VZtzhrFjFpYD9gN3LFhIdDKipXMjoAcMAESNmyAJAhKxTzV9TlFUS/pjADYyAGY6Ds+Y9GAMLKmQCJkDMvc4CSrWhyugY6+ugTy85pGi3W1tWynKXFQptpXE67etY1s9jMYzvvmkVs69Q1KUWRNqUmppRSl1Lq0rYbvHn11W98/917j49IQ2pT13Rk6D2nlI6PT2dnZ9IljS10gp2AZkargahJVvMmX4YQfD1d2MqbFbXngaIBmKzy/9QQAZUId1+9Xp81i4fHkISdQ8ep7RDYjNCkz0Y2xX7tn/2ZkcvCklpaae7xIiyIiI45FOCdqQIoIViKElP/dJL6BfV5/N+GiCZnBjEDA+B5ASCk1dIBwRgJir3t7mxuxDmWzFQ1xTCpVDUtlxQcMXHwOCodOanb1HaxbsH5PL9S6TNZwag3mkafNeGcrVGBQEEhJTDbmgwuX9otRtXxojlZNGoYDVR0UBVVUdTLVpEseC79rWv7HxxOlR2jVIELH5RkvD86uHL5zoPHixTHw0FwPPQ88Vw64gKG3l3d3r4+2QITVHhleHBjfDCA8prb3uOxR/fR8ujvfviVP50/eDA7OVnM5/PlMp//+RKK0ZKU4qBJ0nYpdpJMLa98DVMyUROFnMqpG5Z8omhqQKCyUQAuOhNbdo2UbNjXF4BN8+hNWPjPpACcq2o/QQHI7iAvQ1H9UQtAzp/QC660FwoAX5wGckOmCF96E8Bgtc59RgHoHfXwx1UA7ML6el0AMo2BetXfJhxE9AJ13AUvoI0C06+FiQ2BHRoQIorJtSt7w7J676O7QKSYACBPA0BoCMSu3+USsGNiVAYlHI2Gb732+k9/5q0v3Hzz1pVro2KIALW0bdcm6aKKGYgYIxNjIC6QPZCHENAzAQEWGDwwgfL63M7bCUJP1NcMRAQkLgDA9xKnlCwlkE5Sm2LUpNARYEHekx+5ASOtUq6x09hJqrVb2HKRlktpZ7E+axazNh/99bxrFrFrpGtiFw26LnUpRdGUkibt1FLXjan6ube+8M3vvffxvQegPrWaorVt10VjaFBq6WKKTXO2jHVjXWvCCIRiK5U/qCo7rEbDejaHZApGvTs/gKqltGnR2TPwicaXL8U2No9PsMe0EAwtE0C17377FFekPgye2FVlJj4Qs4FlE9YsA1FVIkJDUdGuhagGiky9RDPPE2CYfwgTOScrhSSiZBdJQwAGJIbekVZBDQl7s38OpubLUEyG8+NjMlRJAIaODXR4ZVckATtsRepWYtKUIOf3AmBVakyAQIUDACCnjNlKCAmJcDAZLJpOFYnIse1sDS4d7Bjhw+OTs06YiwSYA5fKMgBg23XM7vre3v7+1oPFbLSz9+6dh74oqsKLiTm7dHV3OBl8eP/QF4PxaFgGZLBx6bfLUDEVHi5NtvYH4y62Ex9eHV++VuwVVlwtdrdpGIg/XD7+jdt/8u3pg4fL6ePTs7PlfL6o62XTJelEpIsQFU25A2uTpij5+I+KZrnHN5U+ziErwLUX8IGutWA5HqD30Ow7bux1v72NR2aA5bYa9SnwZ4XzPHn8ZOaPy0Fs6wJwjv4/UQCehmVeWADMcg63+1cMAW06IzxdAC4+AV4sBp+gANhzaPg/JAT0vAIAfcwHPqcArHKDL+oMXqYAZFc4RFQwcvjq9atg+OGdewYGBEjc28r0Oe0MxEjgmJkRmdAxeEbnKHBR+p2dya1XXnnz8s03D155df/y/mhryCEgGVgHKVrSZCIJAVZNnSKih8IZOSJGdJQhbc6GFi4vLA1FrdV20bXLbrmQprWu07q1jhACUkAOxANfDlxRQjHwVYEF9hxIiEnq2NbS1dIupaljM0vLs1if1fWiberULbt2mWLddU3q2tipooi2UUSSqGmyZCZipjam4te/9AvvfPDxn37wsSRaLLvUymzRNfXUS8uSRgOogmsWi3beti11yzZFQTNQQUNUUxB27KsqLWtRQWDLuL8qxogrlj1aNh1BQxPi4ZV97NLi8AiSUVEAIgoYMBcFOZeaBkV7GbCJiiA7MHM+pLYjRJWkmkB6U5+eQciOikKbBqKBAZKBIwDrwWhEZMg7JERSzBYjhNkZus/yXRGnuXd2IqbsusqDISKnxXJwadskLg+P0DsqPXhvCOXOaLA9OXn3jtZpFV3ZewoBEwZvMSFlPkARu4jMCoZMZkQEo62BpRiqam9vd2s0OFvOHj4+bkS5LISdJjMAV/ii9G3btW1i54dVOa4KNH39jVuHTbrz6KgaDpqU0Nn1Vy5H1oenRztbO1UIBXMg2qr8ZFAOA4+82x1VTGiiI1e+tXX9Utiq1F8vd7d4SOA/mD/+zbtf+f7y6P7Z8dFsNp0vZ01dN029bGISEYOYKIGlqKIUQVIySaCKktBAo4CqpZwPrKaZ6JlrvYJqBnBQ+miAbPYEdm7bRWCWQ/Wwd2ldnQkrvWd+pGbUxX5QAehXlp+kALwIAvrXpgBcgICeo5ZARLdRAL746T4Bc3OceXLTTecKN4QfaPNwsRg8ZQ5BGzoEwo2k5wxy0HmpQO4LL2rO8NqUZKwiIemCQjgDJjkbkjj39Zh9u7A/bgDtxo1rPoSPPvw4KSG7XB76GFgE9t5QmQkdEjMR+ODJsTKZJ0M1MAQqy2I0Ho/G4/FodLCzfbC1PS6rga+2w2irqEr2pQ+OuCBGNLWeEWlmnaQ6dUuLtbWNtp10beqiSeo6gaSmhBbIM2FgF5wbuTBwoQQOyCUHj34QqoErgjk0TCBJtUlxHttlarvY1aldpGaemrO6njZ1HdtOY5u6NkLbpTalmMTURCQlERFQi0mSZhITJdUdLv7dX/71tz/86A+/827TUZq32ul0PoXUUttKU2MnIInQ9vYmo2F1+Ojk9GgqMaLC6nZEJGJPqWs1xX5eFAHLbbhhFn/lwAgEI1bS4fbEhzC9d6KxpxajZTt+W5s/muZ9cs8ENQJ2XqMAg6msbzbMVGgirirtxJIgYd8WMJomiyl3FUhZqatAK0f0nk6giEDsyPmVcUXXb54RqCpcEeKyUVXydPDmzfp02tQNIalijGImhAQC2rVAgOyQ89yABmjeZZ4ooJEvNHbgHSJicIpEjj716rU//7m3Pj48fOfeo4dH0047X5bkKIElBWIqB5WBdnUrCog0HI8QYDwqm7r5hZ/63J98+GBmliROxoObr145nM3mXbO3Mwzomal0sDUotwdV5Wi7Kg/Gk5g6UNsL1auTaztuPAB3xW/v8QiQ3pk++ke3v/m9xcPD+dnRbHFSL+dtU9dN28a2bTQm7gBFJUYTkwzoq1oSS4L57RJcrX8BTHIGTM/JMaN1tdYe3lmd7XiBPphpmpB13blIpA2MqHcOBUsG66WonePjcB71kKG/fFGdS17NNjnET51v+sJl7Hki2EvRQJ+RDvYJD/2cAmF2weDoyedXACMiAFSxC+5GmB13+wKg+Yh8sW/cs2LPflwF4EkcrS8AhOv174UCYLCRCbxZAAhA+wIAffhRf6yvbF0RKKMLV25c2Z6M3n/34y4ZEmMu64QAQI6VlInBgXeeeqUuWvYt867f7DlG79AxAAAbMKKjoiwYyTGxc+ScQyqdJ0bvEQmQyTvHQABGnhEte/4QgveOiLxnImTAggpPXJALzCW6kn2J7JEDe0++4MCABXkEalPbqSwlLmPbpK7tujq1y9QuY9d0cdk0TddGkTZ1SbDrtIspiqBhbv2zT0NMqU/myLOg2BaHv/bL/8bHD89++6vfbhuTTrp62S5nUNfcqXVJY2y7OqlWJe9sjVS1bbv56SJ2sXf2MjA1Cq4ofWpjjAKKCAKM1knv/7wyyl6ZM0u1NXbVePHo1GJCQJB177JK/WXqzQMAQKTP3XWsEoH6dPh1LCgAEnv0QTTiKlTWyBARYlyrvcCtoj9yHo1jZA8oqDnQRFcJSAYZuOCMA5EfVhi8EHiCYjw6/eiOJgBg6EMi0VWVdA2YAgI4t7ZeVKScVwqmripBNalx8H5YjnYm7JxzYVCEj27fTUhUuBA4iiQVIAyDip1LbYwpEpCpVKORrwZlEYBU2vYXv/TF3/n2+62zq5e3bl3df+/hwxpsa1gOHBPSsAx74+FwWJaO9sajy5PJslmipINq643R9QlW3nDfjw54gsh/enr3n97+zvvN0f2zo+miPlks5m236JquS7GNqWstiutAU4pJAMyiauxyxkNe6lrKoL+i5l5ZeuZaD/sI2MqHVVcmgNmsaw3v56V7ToUDOmfvrBe/tkrafroAaM5n1vPzzXLOa3qyADz133/mBeBH6frzlZwZ4PaUwdzFgJ0n54+LBeDNDdb/UwfxU7/SyzgF9YrilygA/S+ykSx2YZFCCBsz+BoOulAANhhBuQAAIpKx9xKjna+FFZgzRrYKI5Kd/a1rVy8/uPf46GyGuJJrZmopKbNTVCJmZsq6MeLSsREKijGRY+8DMoFnICPvFNUHRiIgRGZiQkTPzgV2nogJCYjIkSNCovwQcEgE4JjzEprYMaKn4MmV7D2iRw7Os+ZoM2ZkMHRAgRgMo6ZO4iJ1jaSYYoxdm1Kdui7Gto1tbFMyEY1djAIxaUwSRVDAVEX74zIlzbprNSADVTORgdBf+9W/vIz4D//gTxYNyHIhy2W7XGDTYNdBTCnFaChJGLAoAvrEjrqm0y7FNmpK+eJh4snOVozdfLp0gwqTpHkNCOS8xpi7OWJczermykG5PWkenUjdIZDKBU8VZN7wc8ivX3xZqEQVuZgm7tDQkI2IgtMuggE6MrM+IEATEoJjXxXAlCwRkcVkoiqApKoCxMDMgCoJQYnZlUU5GSZTjaJNF7tooiqJR1VRlsvTKZI3VcoEZSbyLrVt/kGWMQoENDLH5FklurIqhiUH56rCs18smrppxTEgkut5EOQ8EvrSKaMkkZTnJ2UzP6iwKMgHx9w0y9euHbhy8NGjo5uvXhmNqw/v3fVF2BoO9sbD4H20NBoOyiIUnq9u7+wMq7pZDImvVZM3h1cHMKSkEywvF7uA/EeP3vn9B9//aHlyf3Z6NJ/O6mbRNMu6ze1C13baRekStCJJFBTVIAJkqo9o5nRm188+FUDs/DDpvfsVs3LuiQngAvzeTwCGcMGX3zYYicZgGYfM5IIV31FwQyRFK8CEcrr0Mw59tec0uP96FQBbi15WBWClhyJbW189N8eF1u9JLgBy4Q160kz1QnbOC+2DXqIA4Dqg4CUKABsYAdn5J0H0JAR0oQBgT4hHI+4TXPOiALC/LM51A4YAMphUN26+Eju5d/dh00VwDIC5ACCRgSE6YkQ0IgqMgxAAILEIGSGGEJDI8s7Ac06RQ0foGJizxT8ioQfwiIw58RHJMYEjZGZGZiRCYEdMlvMAPJPDEMhVvmADAih8ICRVVQUTJWJHrkSOMXWpE7AmxVZSlJS6GNXa2ElMmrRLXUoGirHLCU3aJZUczKSWNUpG2ItqjEgyXmaqgoYc9a/+0q9tj3b+we989dHZAtouzafSzKltsI0qmhRUUc2YGFmTdJCUCV2BppZijHVnSQFp/8quERzdOzIBUjM1QILe20uJaJUTCpCMvBtf2utOZ/XJPGP9TxIQyCOAxQSoOcHbBZcFCevs3549RZR9x6AIIJrfdwDDwNmbPvf9ImKScogcgAE79GhdREAK3jnHhcfgQA1j6ppO2k761TQaIZAz0MHOFiAtZzNEgv5MM3YOHaa2zrUEswodyQjdoPTBVTtbxag6fXTULpfOF6oEhTOiFCOhEvNgOOSyipK62MUcSWToEIrS+cJ3CoqcGF0IA4Ivfvr1P/3o4+u3ri1i+3h6ujUabg0H43IAjMy4uzUoQlDQq1vbV8dbsa13fHhltHO13Pfqm6bZxuJqtUcQfvf+d//w8Xcftos7Z6eni+V8WU+Xy7bpui6RgSZrslw5CQpoFJMEoii48oMyNLOUw9UVxEB6wVdv06KriNaVmhcBLMkz7BOyrjPLKPQ5B6sxqGB2hrX1oW8gcF4MYB39g6DpApa9Dqb9V1kAfgQIyM7tozO8kU3LEYxWVnrWK0T7txafFf+uCF94/YncA1ybuPWCa+tRs5fp/degzfO4S0+L6VbI+9OFoR9eel6/e7KSw4ZHEG54uGcYZxXF0usH+uc3o5zdS9ntwtDQuYODvSu74+Pp7NHxNCUxQGSf51QkBjRgBDBGdJxzeg0cEZF3bGhERMScN76MyAhMCc05T0TOO3CgBMhAzOCy7BSxnwCQiR0hExIjEQORQ0JySBTYeXIFu8Ccu/KccwRGgYgFmi6JxSTaqTQpJVVT0CQxRo1JYhIDTSZikgTFolgbxcQYUUWym75Z3t2amWVRdD9V509E9Gff+vynrr/53/7Lr350/7HWidqla2psW0hRo4pm+SeQkvfcNY3ETiGhKROiZwMyVbO4u7t1pRzevnc4bTpQyldmvwG3VVqPaR8LZWly5UDVZo9OsjH/uUPbk8IWzde5HxQKaFF6i+i8Y3CUU92BkKvSkhiamYKpZbciAkBFJlPIaBIQOodUOGU0AJ9AYpSkJqJi/SoScR0I2+djGyDp9vXL0+MziQnQyNSITMVXpTGlLuXrP2yNy/FEmYxZY2rbxfbuNiKRc13bLea1EhgYIrrS+8IjUSsmKRkAM4aiYOeQoYtdmxL7wFWpRKMyfO7VG4/nMxiWdeya1FXjQeVYTUvv93cn46oClILpzb1L1wZjF1Pp/KvDg50wiWLTen7Jbd2qLi0k/dbHX//ayYcPu/nhdH42XzRtWy/rZRNj20kb2SCJzbsmJUUxTWIpYeqpwKhyLvQVNVHUXAzyJKfWc0AFMm9lTQpHPU/5Njo/+nW1Fr4oyMo9S58AbM9e/D67882p9OfHPFtmA79c8tdFmulTK19aA02rv70gHNtAWZ73s15I/XwWxfMpkKe/oZ6tQN58/PMLwCaaby9rE70qAPZsDx94jqfeJnvnx1QA+tQ/wnMBWb9X6PXDAADci4QB1Re8szPe3dpSsaPT+Xy+TKJABIRKisyGGVGG7N8JBMxEBGIWnOMM7wIoGTtWBCNkZiJCJnBoOe3dkTGSJ8o6J5crBztGztE8zMj5WzwSe+c8O4zCCmRAYqZCYIzgAUUsiqbUGUCXVNVETcUsF4CUUhQxNENLBrkwiIioKTBSlASQWdgrsJAI5NxPKPsuIEISee3g6s9/6ad+90/e/vZ79yGJaxuuW79svEnTdW0yNdRkDqwMhUhXL2sTQVM1yZpxQDCTg8noytbO/dPZ8XSp/S0NhKi58yMkQpCEBCCSYhpd2vFFOHt4bEYrwMfW/u+4sn/IfrJGyMEhOk0JDHqDBkLNDHQDcAQpgSMgxhDQeUJAMmIGQlVT7QMTzVrpkqn2nr79jonW2hR74upFzjsMX5WD/e2zw8e9fQ3lUmEUXLW75YcVEgwP9hfzOH18JCkCYTksXn3ztXq5vPPBHUAwZHPMnjh4kSiZrUTkvCsHpWNqU2q6aKiA6MqSHIfg93a3xtWgk67cGd+bz0JReM9AUDBvDatL21sOlVAHIbxxcPVKGFDb7ZbVXjHZDtuQtK7bG8NLB377uF3+5odf/vb03lFXP55OT+fzumli17V123aiXbSYYkptkqgCgphMYweyqgRZ6pEnvEznVwVZG8CBoVqydf5L7+PUf6Z6DgGtCgDa2hhc9Ilw8ywW+2EKgMCGDuDPpgBs/O2TU8UPWQAuQP36AwoAWX9yfuIC8Iyj2egldwAvLgC4cnG059vGrdbCTxWA/MYR/eAC8LT5BOITBYA9q1ouAz3xgw0AvfejrdH29mQQXNPU03m9WDRdjEqsCOyIkJCBEI3ME2N2BmPHTD15gTXvEph62wfk7P/MhgiZhugxk9/REwB5HzxT4RyisfeGqGB5L29iIOKBOUtjDRjAATAigfV4jiZHFMUsn1eq0kYV0SSqmnJfnQwEJImI5EGckZqYDJStB9EIEAFp5TluALn/RcQEFmM6GIx/7c/94jv3Hn/52+/GJrmmdU3DdV0KtG3bRFEjS4nz2wuY6kaTgiloBNN1Bm9gv3X50vRs2i4XeVwnIjEkAE0xSzIUgRwCojZttT0ux6Pp4xPLDXCPCigioeUBBlAyZAeWfbCB+tkfDRA5eOvE1NygBI/oHZATX6B3pEmaOi1qSNHUcrK8JQGL/Y9AymJ7WEkuYN31bzZMxCvHEp1c2efSn9x+CIjIjkofqhKZytFYANqmaecLCCWPhzwsfPCW2jSfg+N22RTVkIlaE2NSNQRlpmJQcenMsG3bJGqIwBwCF4Oi07izPdnd2jqul22K+5NJuT2ZaYeEAjIqyr3BaDgqFdLA0W41uLl9qRDYBn9jskcIW26EyQbAN6vLIxq/M33wmx/88ffrhydNc3w2nzbLLsauaVIbY9umTqSLKcYoEkVFFROAmIpYyrh/Fi9K79GmioCgmsuDqSKgWsqQ87oAEKKs9gEbnlHPKQCbCeDZOLKnMz67OwZ58vBeLR5wTfjBjHaoZQEgPDMJ4AcIsvSlRV6r14wKSj/CDsBebNFGF3GW5z3+BQVAAegCwr6pzn0GI2ijAFx41/kJrA2e+LgAeMXltx9QAGzt3vUjFgAgQKRe4Gk9iwyZAdkYAM2FMBqV2+NhQI5J65Ta1MUkIop93rN6QmJSyu6ebGaGoJzB58wfJWQ0AHNozIbIDjkE8g48qkNkIvKghgiBuYstACKygbl+VYig6gjRgJnRgME8ESFFSWYWoyAaqomAilkWZCXR1eZN1QBIRVVBDFAwmYgAAkYAScnlbMTcfBuQIVOu1NBxdnAmMU0AlLAS+JWf/ZmGq3/65W8spzWL+rbjZTOQ1C6XTYdRBbOchwgNEEjaaCn2NJgcgcyBi0DsJLWxXsKaY5PzXM6vVQEiIlZJIfBof6c+W9TzJbHvvTAYmVlzhh8RE+XoYxUF8mEwUknkyLqEqtJ1KaU80oEJIBnkSEckJstCPksIgM4ZEyKgqKbUL2wz0I/Qk8wJL9iK9VBh5iEqoF373Kem0xkq8mgQuw6armu7FNWIuAxQBK4qAIPUpbYFNGQutsfNclEOKgRaNEvyHIoyVKUiJpUYk6RE5InZFQ6Y2BOCbe2OQlEuJDofOm1fv3Z16XiZWs9Qeffq7qVxCPfmx9uj0W5ZTspygP7mYHfMBSPuFyOMssfjV6sDD+GPHrz/Dz76+p00PW2WJ7P5Yr6suyYlTV20LnVNQ2JN7LoYNYkCSkyo2KP/alnvigJo2oe6rWoASm/1+owCILgRi/5UUkiOWO7/XuyJs6NPk+s5LGtL4gveC4IXRKyr3cD6qPizKgDnP+CJ8456OOuTF4DnTQA/YgF49Rkv+sKwkJ/NnmcLsSoDz5VEPzUiPfljNgvA5kwA52RQ7HMC+hdJK87PyvptEzwie6IAMKyeH/MaOQvf1Dnucymwj0bO0X3ZxS3PBuyYHYUi+BAqT4Pgiag3tkEzBEXD3qdEc+ljQmYyJGQCROcIGSNCBPWOmVkRa5NGJYoSEgMhA1g+dggI1cw7ytMSI/GazoXAhN753OBnOUzmxaOCGkhUU4OYTBQQsiU9GkRVMxPLBp2qaggoSKAgKWEvqQMGcMbUZ0QgsoumSpjQVLKC0lDk82++df3aq7/39e88uH9Myj7Fsp77uk5dbGLqoqgKkSNVEyVwpiqxzXUWFYrRwAC6uvVlhYxxuQBRAlQVtdRHKjAhmGnqrVUlEtH25X0zOHtwZNnZEw2JTAWIcjQMrK3Pc/nM5ierwAZAAOb+SlkBnYgOkLD0KmIS++6MEJl7gYghJMmh0L1iBsEYwQyYelpnCGBmKkRYTAZhOBQz5/1yulCAVLd5BeWKgselBoYupWVjqkAEnrisjDFMyq6uGcmFMqG5QYkGXbNMpsBMvmCinE9sYOR4MKmKkl1wB/tXHrWLTsU5uHHl0oPZtCzLsvQF2mcvXxmH4uOT44Px1l4o94rhtfHOslsOOeyUg2Hrbpb7l8NuLfJb7339nz54+5G286ZZLBezxaKt27brTCx2CVKymLhL09gkM1HQpJB6vn9P40mCiFkKDtk1sjdnMtOVd7flyAfqP6xzGKQPTCMTM+2pLOszSldrQ6NNYAdtFSvzAsdNfWLTaqt5ggC1d/m3Jw/WpwsAvnA5/PQSGPuvG/Qxx+tHcx9e+nIsoF7lby/cARg9wQ5a0fqfpwTG3kYJ7SUzgX88aTg/2rP88N+tGwICVDS0FRH5nIi0Inr3XUFvOYCZcpe6mBDrGSA7QiJyjpHJkYKxQ5fd/xl7832mPmwiamciBEDYaQIE75jyntZRZj4q5lDI3KxQD20TSeo7JuNe4ZJ3GcoUo5iCiVhM2OfoZT9FFDFTzbHu/S5IVwY1qiZARKhKapkrvT7W+3fJwDQ5doxgoETQiRggMffEAgR0/M3vvX346OgXP/eF7249/v77D7sWFYYlYsU1eYBGuoiYYQAgMSE0KoImBY3gsGtaQEOz1LWm5kKhpJYikiOg7BwHptlIqW/pyKnp6b2H25cvXXr9xqM7D6SO2RWOiPqLexXzoBmOICImSCr5fMiGbojgyERXmwPIZrEqkbwHRo2dMREZOa8GFlOf5ewdMqkk7D2sCJg4eHW9gQmRK8YTLgPEtDydxxjdZABmGAoScMOKh6VJlGWbZvOeDOqYglNPxgQMIMbeEztgki6lujUA9p6ZrIcDjQCJcTgqLl3an8W2TunylasN0rzV4bh6ZX83mY7HwxC8EhbBncRltO7KYHS1Gr8+uarSNe18dzDCZMPInx1dH9How+njv//eV77x+N6xtaf1omnbrmlj08W6kbYTRVVJKUlMllJUyx58oAKmlhKIWXZ2y0dPn6pz7l2FBmqWI+o06Qo+O+cp2upkPjc1B8V1rAVYZm48aS7/g09QeIGq6Zwm9K/6z6bCQH88z4gXDzu0l3sZWe74wglg1U+5FxjDvfwEsD7CV+KsC2uRc/Dn6QlgJfTIYq7NCeACj2hzAqBnL1gYWFGR+TwMavNn9XkyBJDtZTYsrBGZXbbvUVJEJCYADSFoFENDpuyObRkBQkOERCiISmAETMQIJZAn11oSBCXLq+TV3ogMKP9v9r3OKBUTIgDnzAIyy33Vyn7HVgZxZiiqoGiiBMBIPTCUl2+qBCyiGeQ3QDFUQNM+4F4NDDH79XtiRxQBEmh+fxxx78ADwMYiUrH7whe+CG70lW+9OzububYtu6XvGohRui62UZIR+9glzxhjFMnqMESm7BRtZnkBwS4QkLQ1mCKhcX41qqqI2hs7I4CYSRrujidXL5/dO6zP5tnztVeH4toGDti5Pr3FMRpYSuuVDxBxcFK3vQ8tuZ5FHRx5thhVBUwhbbqI5UGSgIlAwbFx/jlIhaeqUMfUpdTUKUYgZF+Eqjq4cW3+/yPvT4Mtu67zQHCttfc5974pZyQSI0EMBGdSFEeN1EyKlmyVpLJsa7DlKslD2C6rutpuu6q7qtp2ubttd0R3RLW7XRFdro6wS9WWy9QsShRHgAQJEgRJDCRIzCDGRCIz33DvPXutr3+svc9wh/deJhLQ0BkvwOTL9+499wxr+Na3vm97e2faVEc202SaLm6n6YRIODKEOTBJoOhLJMLCo/U1iqGZpRBCYyZrFViQGmLyY+NQs9DWenXm9ImXZtO9RlMIWlWTQFvHxqfX11577NQep520Rxzqqjpe1yer+kSsb9m66kR1dCft1NXoSDWWNLu2OnXz2plI8ROP3/c7j97zxN6FC9PZhb29vWY2m80wS2iaye6ezZqkBKaUUpNSSgSYzBqYmimpkXrlAQZ5WhWIFekeV+QgMzITEzgrVCAcTZtcUSDv6iMpZRKu76+GbvlbOdsggG1Q+erBmLgNdphgZVxsHTd0yR4A5t1NLrUD6KuTDjoA9EjtsENF6mEHsOyTygDyaucczAtqDpiP3sMEgGUpkYnDCgjINfoXE0BYmqX7DB9cWgJorSJXJ4C59RDJG8VtesyAv8tLMOcercdBcvC+JCdIlgBD1iX2so8DC6soh+CiMaNRnZIRIxDVMUgMO9OpUKiFNVBiMXFVGQshCFMFhpGKZaqfr5lx50LnHUbeZeHOmTmAhUAVg0kbkIqR+TgCbICS49jIykqBmJKxCxKYwbxQy3/EqRmZhCMZ3WHJXmz5EggzOyxWMcOU3ZeBKxdkYcWtN918zXU33/P1x55+8nnSmcxm1WxvnCaxSXuTmYEt2dq43lwfv/DCS5PplBORAxkiRCxVxUEwUzOWGNA0mhp2vX0A4j7AHkQUICYDUhxXJ2+6Yefi9vbTZ0mFhNqCkf1/g4S6AkEbZYLUtRClpoH7BlfRYKTGRkUsJKfc7JHqFKImuepDLjxjYIIIyageba6lkKHj6WSKpgkxymhUVVVcHykQiJuUZpOpgdeuPz3Z2eGmkVilJmVNOn+yg1AVsyA5C9XRxxkGojpKHWJdUxAKNCMC0dHNtaOb4xe3L+4lsxBlY0zro9Hm6MzRzevX1l57/OSDLz23uTHaqtc269FRxNdsHn/t+ontyc5M9czGUU22SfGW9TMn4skX93Z/7WufvuvZh8/ZbGdv90VnOzQNqfE0YdbszqZQg/FMNWmjaqTCRDybQRM4wz4Z+rcs0CYQMjJLBL9b8howKRWCGbJ/lA9vnarVxmUIAyAVDu1+AIyFzLxgNbq0BIDU32HqEgC0LMTKq54ACisfdogW5BAJoI2EoDaqHZQA2Ce1PgQ+oF0aEkP7jKDQ86KUFf4B6Evs9qQ7VlCgcsWNrh7vZgAOtrc2TjKP/uejck0HARN8cOSD4pahhCITTegMZHJfIsQtsa/vLsBE4r6yLMxEsRKV4CVziJFBQhBmExCs5kCERjhJQBCICXNgYTNmUkAJEoKLIQsFN4mNEtxMpq4ih2xd7zmIiSITgxJDsxWKepZjiG/TKEEkNppIwQ5cAMEAkSYlAYuLMLvTqopaVjUWin4JlYwkOkObWZwqEbwDoCCgcTWapUbzBhf5Ms+Rja033f6mnSZ96esP7+0kmja8u7OmzZo1Np3tTpqktl5XgeTC9rY1LgIBIgrsEg4aJDJxUsR6LMLT3YtMxsJgYwQSgZnpjEiJEaJo03BVHb35BpHw0iNP2mRS1gKo9UsgIq6jhICkRhAhHkUoYdZqRXirJoVJWoyCiVAWigrzU+q65vUadXQ4TrUhgYmAMdpYH21sxFhNd/aanb3Zzp7CsgwgCwUJo2p81Ym97YvZjTJrTmSFUQi7U2QYVTKqYVSvjRCCMRIbmBACx8gVX33mKqg+9+JZC8zro+rIBlVy7MiR00c2rxnVJ0ejyWwyreTEsaObHM6Mt167fsJms5d2zl2zceJEfdR2Z9eNjl8zOjWO61987pH/+auf+ubu81NgZ3dve3ey16RpSjptQjKdTMRot2lgZMbT1MCUNJlBfM1CzcjFwI0NpO2aVOZxwkCm3Nr1IMH1f/ri+Fbonkwe3n2fo2j5DUMjW4vde13kGGFPJ0T3o4H2Nn5pIPbQ1QzLNoH7w1hZGicXVRIOEIMzXgEBtYtmRWSTOa9JL+f+t0rM3VLwAj00rDhmXjEEXvVnebBm5mroG2yruoSVhNHDJoCs4OEJwI2fFtWBugQAYS7mfbwkAbiGaCDY0gTAPe5QWVJjElcn8e5EArtoVzeOBpEwBAFUBREiqsKeGTgQWQyhEhGYMs3MQ1JFrKMYYJzIlF2SksEcg1BAAAkEZME5KwUFVUCVjVwrmYODOmCDweUUXYEZ5KqVypQcFYO7EbAlaxQGVD17NldqIQkgSkWzGoz1qpppAjIJUphBEokDsTKxMJQYuP3WW05dc80Djz311NMv6m5Ds2mcTbcMsZle3N2dNoZGIwhmmtRBAzeHEmGAAjNLSGohVlyNbLpjzZSEmQM5n4iMSUnARJqS73sfuf7M1pmrmrPnXnjiW9YkBmNBq4pDIAZSIhGpapHKlMyUyVw2GoSSBoTEry/qzXEYVU4T4mlCk1LTUBXCOMpaTVHQpGbaZCMKYcyStfFCAgXhIOZjZ9XR0a362Ob29jZnLkoeM3lo4SpyXclaHcYjMqbAKakh8XhMo8DjWK2Pjh05Mkt67sJ5VFJtjqWu1zfHx45sbMT6aAjXra8freIebLw2OjJeu2HtxIj4/PaL6xxfd+xaTJs1jbcfueVkPPr8bPvXv/H53/rG3S/qtNFmOm0me9NZo9MmNdMZNyqNITUw2lPVpOoIvmOJbtqclAwwZjIGCMbZkoF9L8YyB9SxR4/SDdnqBFDonmVw6nshWJYA0KILjgVciQQg3Ff3XJkA9tnIvYwEUDZ452Jj3+P3kAlguE+w6AFwUAJ482uWrGstJ1MuEkBjlkIlKxKj7koTl/kHDOAd2z/Z9Fa6BrsIDAILBevcsforfdKOH5gM7h/OQ7mIQv40JvExK3PPSFLmh82djWVWmMqcmchG4rCViIDLf1lQXG2EOUlWvQ1BaoqRMUFKHAgWJBDDXxmBGsukEgqBhIRRGVfMyShmUQxTggibUZMs93igAGEyZjGYsz7V2dPMbnKeFAo2MgFVzAIioAGZ2UgikkIIlq23mKPBkq8RSshb4GTZzUVEmISr0CoyOfsSULVjR4/dfvute+BvPPr07s4k7Ux5srupOkp6cWeyN5lg1iAlYWE/1gSCFW0fFQpCnBrjaiRVZZrMlDnPGzkvibpZVLFyZ4TNtTM33cAhvPStZ3fPvWQKCsHv58DRSn0k5vgRhXqEamTTGZsSGbMBxiLMkSRQYDCRpaqqSDjt7OXR93gkayMmMJI1yZK67KkzdbkKzrxwuJJFEIUCUxWIQxzVFEJcr2hUTXZ2s8M9hEFch2p9jepIhqZpXBVVxhVJgIDHo7hRV1ujsDbevbgHlmp9FNZrrXlrfXx8YzwSvmq0cTzIydF4g6URXLN5ams0Prv3kjbp9UevO8Vre9vbN66fvnnrmkjrX3jmkV998JP3n3tqO812Zk1qZmmWmsaaaaNNSrNZNOLGnPXQmKnTJlJiVSEgqTn33wAhdlQmNYy+ArOZKjOTaS+kWsZ/iKgTe1jQiEHHnMGA7omuuETwJ8utZubmlwP7lxCgil4acK7ewPDdEXnYgbIN+1M/F2MjVr2m7Su7uWDyvpr/0zMvMlmhEtFHa7B8KYzeckOXAFYNb/sQkLQfkrNpxnwCsGV6QdKRbw+RbJYkAG/Rs9VusF69D7cS5dLJc3SfIbgxeWm3FxNAHoCWBJDFA1YkACZxVcLM/AvOIWfzW81FhokCBUB9i4uEzIk9jBBCRRKIZuQsfIokIGvYiAMLKSjGyAxIIAERanXnAAmwiiWxOYBoQKMmTImYgOBRBwSDZkqFspN3cx8JkJgPa0wdFRMRMwsZ6CAzjRKca80iKSN3kiUhspc7EJiYoy+wieTyt9yJyUCEm2+88aYbb3zm3MWnnz873Wv2Xrwwmk5rM5tMtrcvzrZ34b68LGSieVPBNSFYIAw2U461GcOaAtT4TCDlWg8gJCZvi0BE9dHNrTNXhSAXn31+76ULpEYsLDWcml+0Z6mOju9ICKGuYMpr8brbbtp+6fz5x5+2gl24kYDTezNEEMRASA2FXPL7MWcHoRBslg/V/y/VUaqIKMyBq0ASFM1oc6NeHzXNxFwcm5kYyqxullJFCoEkUM0cYqjD1smjvFZtp5kKRmvjEydOxKp6sZnSiI/U1XWbW2fGa9FwIlbH6tHJuLY+Hj+ze37XZldvHLt2dCRMdFOrtxy5/mR9+okLZ//D1z97xzPfeLHZ2ZvNppPZZNqYapo1zVS1SaYJyZCXy5FModnNmZOJqaZEhszK90mTZf+WgLz3mz2X3Z7TBSHa+ldbmQd080TqMkeh5uXQjHlb9h66AMoC69gvATARhsvALysB9HWoXCHnMhMAOg0f1i7WdD7GA5+VwySAwaIulieAspvFC+X4m19jHXmai/M7LVte7km5SSfJ2x8CewIYKnp2bmIDQ/lFCIjbxa6S2TyydXIU0jeWyWaxc1vHbgMAd4WQnAD6obwf3qXnH0tCbCzBDUcXBywxcjLrGMcSiPM/cjtwzv8KhgWWJNmW0kd8nGtXEmb4/IRNe+JJdRCIl5WBWWpkkv+IEURmgBibcQMzInUKjyGa1MJm2dvQ8mBbHO5n5PctoyeXYxS/FuzEIz9HIIVJDAY2bYyFi68ygwxsYiJUhQhk3wUHaHyoC6IEksBN0q318RtuuXX9yLGnz770/HPnds9v02RSN1o1E93Zvbi9O502QlTFmogsqQJRAhlleaL85EY2IVZAc2AlzeHEPVtMzQwpsQQKAka9ubZ18hiSXnzhxWYyIwoOxeW8LULinygyC4fIVZXSrBIxmwmZGkyVheDOw8RQzX5kXOJ+lGJST52CbBSRQMwchZghbN4RMHMQC54VSGI8fcNVt912/UOPf+v55y6YKVx1rq4oCgcxMmKJo7hxZHO0MZ6wTZCOHt266bprZG38+PmLL+xcxFZ9dH18UsLxENYVx0bj246eOjVeg9rT2y9ujNZPbRwZgU9YfdP4quvGZ6aN/sE37/3Iw/c+O7kwZWxf3J3OptOUUlKaamqSJrWkmtQMmhIlZSCV6S6MWZVNzb2XQUiU3djN/GdExJrUZ3u4ETRlbigxUfZ9BIhMOBCCIhHYtwEYhd9WxjMO4IjLq/ThnVWG730G47Dq73UVmA82zARBTxiu/zOy8J1eRihkf2MUxiD2TyQtZxOcF1oXzeUXK/R9bSDzeNrmOP62xCFgyZF4LH3Ta2wpl2bfBEDELK7jeGACkOW6FisTQF86Aq7kU9ZE2+lvh9G3tDBmFhHVRDESpCQA7nb+JHvn9hzEhgmAzC8MvJgv3iCSD8Ag0hnxSkBZPXThuXZvmYkYGliSBAcQJGSxCyPng4Y2hmUrBiYGV2JVCBCZqbKEKExmFVPFIOJERJCZQt0EScz1bMWkDqx5pOu7MZ7Eir25Y9y+ZlvqL4gxKLKYWoAQkcLc1pwlmuUE4F23b0C593KU4MwYCAWJbCqSr6WRSBAFCIjMp09edfP1r2mIHv/Ws2fPvjTZnUiaHTEbNc10e3d7Z7dpVEKoq0pNoRhXkRR7k2mjSixkAcQSBVCnjbRVGAg+O4eBSAViatmkgVCtjcfHtszQvLQzm0zArqNhErwbYzisBYKEskpmMcrGVceIbOf58zqduWg85S4SBHeJ8FFQHp2HuqJA4yObSa2ZTKjY11PW9hNvtSBEdSBhiZECHz2+sX5y84Wz52czI2FEjmtrEKFAVRVDHbkOFhgx1GvjkyePbmxuPL+7d266Ow1RttbHG9Um65k4umn9yJk4PiKhBolpZDq1cTIaH6Hxzeunr6+valTveOxrv/7NLzx6/rnG0Mxm0+l0Mk1NUjVNTcMztaRJU0ouHAJ2qzNVdTElNQIzIGbdWDaRwYRgZqx5dAltaWxCUFfmsKSezf1luXtamRBAngAsJwAIrAdT5IXrVzYBZMu3PpvoEhMAG1t/HfXgBNDyKm1VAtifx4/FDeGhMNzLSADL0J+OprnwIYfNjhAZsy9V9/51hTDoIAEs+gAzLySAnpbTommMzW3/CjPNJ4D8jzyXAPpDlax+yrGvnCog8xmWRCoaexyig1rOt8ldUV4uM9c+4xANkBjQUsA4q1CAJWSWS3eW3BsgwYylisJkwhKAwKRmCiaIAkSsIDjNK/tlt3qJ7anMhUHMeYCMYH3xqYCyGYfg9NACl7MEwMxPvD/XIhD4ZENATt7nIMQUaC6JkrGJVFIFUqukuv6aa0+fvOrFC9uPfevpixe2qdFKmy3CGJju7m1fnJgqR2KqAvOacCDsTpu9WWMuwEDgIEyCNGv1JMgrdDaYESHGGoGCkE0TjCwwgtTj0frmuhGm53ebvanBhL0dIok1SQCIFJBIAQTj7P8l9VoVRpU2zWx3z5KZBHZf73z5AlcxhBDXx0euPrlz8aI1Op1OzIzryCEAnl84t/Ex8riSUSWjWK1vJpvNmhlX2Di+mZRnaSajSkKVKcZRqnEdRpHrSitpRBJhqkajmtbrehS3ttaP1NU14/rmtaPrYLUm7s2uHm0eG6/VkPVU37557fVrVzHF+5978t995Y67n3tsV1MAJrt7mpIRNzNtmgZmUFCaWdKkaqoVV9PZTFPynUHXhmUzMmEz5xd3Xl0OsarlHtzhHYKECJBThrKgICmDkBcS21Dl6LG20IQL/gxw/4HUs87PArEwsOVed646rz2jRsQSOuCoR/2UJYF4CfVzIQE4jdWkzyQ8nFSDdHLNl/a+K0TiVlJgbUASXa7L0IOAuskMv5wEUGwW/F+lh5T1hhUrE0CZLRKBxeb33HpVwLzD8HwCyJEZPNAOEu53AN0L9BJANzRmIrDmIyIQR7TnIf9Md9tlKx4WAjEMwhwCYBKCEeVZqUNAQVAQLEG3mBdipVDfegqBBVYHdy9kBZgFYIZVEiaqxsZ5XYw8UrefCz0pWuFMkc+rYlTwdCqrwkQBIiyaV9jZQEEc0CcBsYjCkLul2E1RBlqtTESRmUiMjaXKjlnElHQ9jq89c3rj6NHnzu08+9zzu3u7ZKk2nIyjLeadve2LF3dns1wtRnJgQWbJkhtw+SJsAEGRrOi8FmNr15onkkDVeIRQWTJTh6slBFo/siVV2LtwcTb15S/mUBMLGXEVzUBIJESaXMKIhCTI+uaajGoYmr3JrFEW0WI6JzESMoXUUUGKQi77WlpRDiJ19LaJnOtZCbFYJVQxVxLG8cixI1LF8xcvmAYKEkfV1ta6jKvEtKc2FbLIFIQCk0gchxtOHb/l+PFNkaN1vaEsKVWhuqbe2tQwaZpbxqfeePSmdRp/9fnHPvzgXZ97+pGdJk1S00ymadbYLAVmA09mCa7dZjBLrg1rySKFZjazVJQbkDmdDGY1VxnM0vJaJo19vc8OvkD2/qQMEzGhJAApIR6OuBaePrOXTv2HedH45RAJoHD88SolADZSoUtLAOjGmdhXBGLfQM9kmZ+xjxTdYRJAZgHNrW0tHYTmB74/DOlrBLWeAbkPPoyP2CIjyFNIYSth7r1yxlmwoizJoGdEIz5Jt3YsPOCkZqKnYdgTDIRSey4FJZjG1lJiaGjT/Ty49P4ZGsoQjP98CMEAce9oVyKAW9AbEyFUCWYFaYvMFVFk2QX5TNPMAoyJk4tswc2tfPhM5jIXRVDXBd1yCnU0SE2Enc7TN1gW6+4zgRgTACtURcliZ+U12dOz9xaY+Q4bF7TPvRY49x6BmdQqERBG49GZ09dsHjnywu7F5148O9mZImmV0vEYjoXIms5v71zc2YUZKwRkoJ1ZkxKIgwTnf3u4N6gxVwQFmKBOQyp1KPvWHofKOznAQh3qI+PR1giTZndnt3H7sxAlxFBLGAc0qrtTU4UTsIiJLDDF6EbtAaMgdZRQNU1jqkbqWkQZ/w3MQaSuJUSSCFWDgQE2OFFYIo1qqQKqgEAUmOtAbJvHNg3YmyaKoV5fa1IyAMKyVmNcoRaKXAkdXVt7w9VXv+nkVafrajrbmyo249qGijRGqteFI284efNJOfrwc8/81oN33fnUA+eb3WQymTWzZNPpLDUpgoKCiJLCmhRApKY2awxNMlMTuHS3Qc1HVc4rYDUyYgUYTDBVcZ6+31vwNeBE7cQVzL4JDB/aM/umuraxT4Yh27owpz09nx4sk4OpR6F+YuhKOUC0A4WsU/1sl7Dmhsbcx3Z6y1+Za+3xpPf6PQ9e22cAWz4XE7irjDuvYeoMDxjFaqWHsq9kHIEGHhjIedjrUvBwONyNYtCCAqsi8MoEsAAELSSAJayhfqC/3ATQUaAGdFWEDK2QrU4AvcWx7nVoUdO0dDZmvG8CoIGpQsH6xbg3S+gnAIfbRaz9eUK2VSlU2hyC/bEgIZAIx8BEMBIlM7j8HQeSABIR11ETcUFcY2KX8PcE0L+nGb7D1dHsLH9UFrAqJOST4YpdWbPF+he82xgcyGxlNYSgpsKVb5U56YPb58PnWxIsM684sAQRARKMRVRtY2PzxuuuO3bViRf3dr/19DM7u3uYzuI0HY9yaiQVsL0zmUz07IVto0BRJk2CGVSJEMZjBqXZjIgla0Vk71kKIjHaTKGJyCfpQlJl01RhqhDH9eaRTR5HicHMdifT2WQaxlW9Nk7TVNWj2XSKbBNDNG0ELMJmaqkhglQxjMdxfcSjmgTMlBpNKZGYxBDHGzCazZILb3DgUAVE0gADcYwyrigGBJEqIgCBwMSjKo5H7Fsp45EKA6xO7arjaBS3Nsc3HD922+bxY1UVgCNSn66PEOjs9oWgdsvaqdcdu/5Y2Hr46Wd+68G7Pvf4Q9s2UzJT3dmbTJvkqlCmpkmDUQAlM0tagWCWLE2bpD41MkbxbPEpk6+UkykrZdoPEgBPANQq/peN3DYBCDKtHlSq+xyITY0WE4BjRMOAfsgEsMACasWIr0wCwDAyhp638P4JgGj4bC7QQOeMFw+ZAHjpzMORlaW6/6sSQDvjHO4BAG0CYOl5S/I8drwqAez/Z1UaGJrI906u8FwCyN9fFKmeTwBEHMtpKotpCyNu150/YOWtL/yLNsARm3V7A5mb5IgSz2VTRwb8IXd5CRGvr53w44FVcoXFboxILELIewb93hik2b4uSCb3lNsCJJwXBay7GyRkbyBz5pH1R2rO8GGbx/EXbyY/USEEM/PGGhKYUDFFkIg0mjLHJogBkGCcqaLBCamhjMvM1jY3rr/phqtPX3VuZ+epZ565cP7ibGci0+kRoms31t99482fefAbT53fmTazWdO4zoMBxBxiJINOp2wWgrAENEkTPEMQhbwqSAwTdpYRlGAcmFxZT8J4fbR2bH3z1LFqrdrbvrC920y29zQliyKjqtoYrW2uH1nbOHvuxd3tXQLQpGIBY+T2acxxXFfrY4v01re8IaXZF+69nySEEAIzoKGKIMRRoPU1ruPGxnqsIlcRMUxZp2k6bVKChVFFdRXqarQ+GtXVqIpObt1YWz+1uXWqjjVDAo1CPFNvXbd21CbTF7fPr1O8dfPMrSduXMf4K088/DsP3nX3Uw/tpiQSzTCbNZPZbNY0ZFbBjY2zTRAZQKzq+I8Z3MKFNRm7b4+B8mDF/VuYKNu5OG06D+IMTALNlGL05BbyRCob9aQiNGKWSu3cBY2UnykbouGL4InNK1+WaYTNQ0A0HBYW3X/s+5qLCWAFdBPKh11IAGjd7cpKWj82zhmyL00AvYR3KHy//3kPYWKzcgj8shJAx85ECbW07z6B7DMYPygBSGeCzKs6ACuvwyShyAeVmTjPc2MvLwHk3Z/+5rBXwAuvzx6U2cUcihWliwpxKZ65nGEW30sQIgYFEePs7Obs4EKpK1PtwGyUWZo+P4NAQcHydcxbFB53wV6ZMfz3GV3H0/pqOe7mg2rq9e155uEMKScUETMJMQL55nNoVE3EhThY2AkcYJ+SR0HWZQpRUPQ41kdrN9x4/VXXXnVxOnny6RdeeOEFzBremx5RrimSGZGbrs+a2SyZkicSl2py/WGyGKts0TDTzPIG+8CGQw2XLyBALcuAi0gMFIVGsaqr9fXRsRPH1tfHjdr5nb0pEmrhOqyPRxd2t9WLYjJiF89LpspgJFhSI+K1+uiJo2uj6rkXz8VKYhDEEEdVPR6N19fGa+M9pItNo8RqcPm/xm/squbA9UZNhHFVb22uXbW1df3xk5vj8d60mc70QtoLwbZifXpjbSNWNkOaTF4Tj7zt2A3XbZyZpuYLD3/zw/fddf/zj88sSYholAxJ1ZRMNSXVlCLAmigZm2/yUkIO/QxAlUFIpGrOsGLHrgpa4yOBwK1+qmYug2U9n+zH3MegBwlACeglgAIBoYuAucC5vASAtCK09RKAD8kuLwHw0LoWoSyjSNYJadGIxQTQgV023Pfinqz9JSYAXoH19xMA22EL9Ly18ObXLBh0DeGgPgF0tSQzr6CQgtRXPZHVh3Ia6L9SWdNhO5wcRcbCeH7TWMpKVw/S6S2gUcuFb2GNXtsgbCXjGNP8ey0VYGLncMoipZUXjDDhrgrcKQs5ZzGrSHhPMxCglJY3xIYQuckiU+1eBYI77LHzrntuvtbtTzgelWm0GaP1JsR7ZdCcS0+PfufkInNgB1JItxwk5tJAjN34xce9KBuYhMCIQAhhChAFMJGzhljcX9OvoKlVo+r0Vadee9NrUiWPP/30888+n6ZKjXFS2pvW4K2qIrNzuztJYWbBSFVdMZWSaZqxgShIiOa88iw1ahwi+wCWKHDlBBVYUeMJgYI4TbmqY6xHcX0URjGOK2Wewoxtba1eq8O4lvEojAKHwLNGSa2uYh2qUT2ywOO10alTJ587d+708SNxVH/t7AvnU7OjzSTp3t7UOJlZMpK1WkXCOEpdgUlhQcLa2vjYxvq1R49cs745lvrp3e3Hts8p2dF6dGx97dja2hbHDeYthOvHJ245fv1pPvrihZc+/rWv/uFD9z700rMNUx1HpGrJmqYJSgFgA5KqmqkGEJlKMlWbuSEofH2FTY2SOTOMiayxvD7fLQ8S+0CYyEh9MAJ3f24hGiu6W13TKUJmlloRx0Jb9FVfEBtBuyhjoJZCamgF2op34zyuPQzcdmB1zD19/75G/yrjl1WDXzIjEhYC0mJgXYBlSsG66Py1IkAz5gvoAd0zn408jUNGHTIGQJiHr/cj88/BVisTwOI3Ly8BAF0C6O0NvKwEsIL/c4gEkG+mXPkGKkYfvuwjmXd8mAQwGIzLgWcDAhet9C0Qo+D7Vdw2IyyDHTWJOQE4RCNZLosR2j3CyNSYIQiJOfMnh29I+xGCEFytl30t2YiZIdn4gmmfBOA7sRm86icAroj9WrbCltQO4cvspCU48ShUezBE8QVq9z1u39F9HAPTiVPHr7/u2vX19WcvXHjhpfOT6ZRUwqSZXTwv6pLgZknTdKZJhUAgoQCBJYO50YcwMzNDFckKhd8VnKKManL7KQl5wRegkEm9YJY6QjhPR4Qp5DcVJoFGBtfBKg5VrOtqNB6tjyqOzqoiVVBkXhvtsck4Yhzj2trG+tqxzToSSayf2D6bIo1HGymGC3s7tdlNJ06Nq0qZz89mFyaTZM1aXR3fOrIxHh1bG5+Oo+OIx3h03drJ68enRine/8QTv/eNL931+NfP7e0oM8dg3vcABJhaVAQzScqqndZrUk0p+YavecYncdsWd49gYiJtsj+z329uKNTJuVjKz5chY/2GQyQAykytfsBlo4yiXNEEsCJ4/NElgLDc+nFVAliybTCfAFjZeGUCWDG/fdUSgKycDSzX7HQ4ZZgMsHoZ7QBwJhvBW0/WLdDcRsfi/xEsnQ3Q/Exi5fFcQgJg68FcjlY71SSYgAenjxb2J3q6Hz49zAeZO1BIVhdh6wJxZvhIS9ElY8nsT+dIlYc2dxs+X+8N3HKVN38eWFwDSlrl8cJpZekNw6kIKbMnZpeVjiG40cHckmAeY6htjddPX3PizJnTXNXPbu9MZynt7e1e3N2+uMuzGZqUZg2lRGZkFCRW6zVDTTklA0tFRCnjGKamTZMnliQkgapA5tobmazFAgNYAkuI6/XGeLS7N218Kypkd4E61IEpRmmQmsgqgA+WuSi1EtUkJpIq5nEto0oDUcVhFMN6NVqrr77q1GvOnK6indudPvnS+SnpjSeObwR5buelxixyXNs4cmxj89r19atCdfXGkRFkS8ZX10eON6Nnz52/89GHPvPIgw+de3bXrAp1BZo1s8ZUAUtgUCAmNaQZpzQikaapIQKZaJNSKuweqK/LOQZnxkruV0QEmHihQGbZ4Yu7SanDGgIyA2fTKWIipJ6zVUkATArYXALoYIo2ASyKr/UTAKUuohktLILZXPe/DBixuTjWTwBLcPN9NX984xPQuUzDPeHLniDd4RLAvoknJwAf8Pr5N1meAAaJUA5OANb95CEdwV7Gn5Ziwpc8NN7vNalg/Vi+wHa4MUh/NnCp3kCuIsJ5J34hnC39jQ5dY2Q+JhErfK13blOuAE2DA+6rg7cbcnn+wsvyuGUQH8gvZk4UlQ5wsvb4MayteJ/PvuyMt3v/XGye2i2E8gNZNsbB+p60Bgsxi1Rxp5l+8+FHH3n0yWNHjpy++qrrT18Vrjl9dnvn7LmXJtvbTWqikqXU7O5hmtSggaLE9bX1I/Vod3sHTRpRmDWNwgJILAqRqduNCAhQ8QOzLJ3O3hC4aMb7vu2t33js8Yee+pZUtQiRGphUTOpahRVknn85+4IJM7GZEKoQmKUOGoVqCXW0wFaRVayCi2i+efHstJlOUzoyXrv++PEg1MBOnzixWVXX1mvH4lqgMI71qfH6merYkbS2O0l33f/1T33jKw88+9QFbTgGlsDENp3N1MwSw4RYlJkITaKmMbJg3uGRKZo0IQiMVS2ZmXmERZEEKfQtK0aJualD25b1atvucUGpPbD8NsBqmgcVDJIJ+z9vmCfOH+p5xNKK7xWNbgv/FwsHc8hwcnCSWHiXyz5m7NsBzJ9EW+WutSS/+FzSG0lm8Lz/+9wHLstiB79+T7d4yPbx6lY6jT3MUT89OrqKLKuPrH1fARQKf7/czZ32Z2kPlxybEZFQ6DYAldFm5n3WLlolJVeEyoBVIDIKQiRol1lAnTQFg63AUHnsnCV/guv4oyPAlb4qsof1duC02KMEX4plS9qppXWRemHVa+HaSa70DfmMsXDwhVs3KXAsCY4Gtd2PQApqhLIXDy6gE0sr+wECoCHIxub66atPnTl9qhqvXdTmwnRyfmd7Z2/SzGYw6DSpEsGqKm6NR+sjTrPUTFMzmaVpk2aJ4Co/DGYSgcGtMQGC5juBOduYV0EQODFxrIgRYwgSsi0awyL7gFkCc2CXDoWAqsAVS2CpKwShqkIIFLC2UY02awSM6ri1sR6raiThpo2jx6t619KeaQSfGm2cqTdOVVsnRls1jXa29+576rG7H/vm15588sW9XY3CMWpSTgY1MQ4wyYJfZGqiECASVJOpM2NNk4kJmQlzUrOUWu0z5kLfhJkSK2AkDvibMmVfCQDkCjkFGeyAQfcgVV1aNXMfEun766KXIZAI7SC3R8ogKzAjDTeHe8mjJ0DZoRmZ6FH0RbP0Val9uqnn8lHzKsmHhQ6gVOWOaZuWDsAy5SOLJzKx5ZkusLxe2lfzpy9tnZdnHc4zKSLS+wx7l/sW9L4PQbendWAHcDmulVlBl+mP/s+SXIol2RuHNNLcNwvne/FwJ2jwY546lq2Gu7rz3HHiEDXOQZ/GzHzZKuM0hsEFc2rRJV52dR1gJiKqJKhzrzlPr3z6DOt20AL5BDvbwaKDGOFC2UzBiC5u71w4f+Gb33h4a3PzzJmrr7vu2tuuOv2SpXM7F3amO7NZmipNZs1sOn1xNtnl0ebRtSPjcQB2tvdmk6aZNk2TUtOYAZwJWGYEAyWDksQgwoDBqAEoCsfgQniJSJmkrimIQinmA8xPYoT7RHJkHlVxvQ7r4zgeh7qKsTo6Hp0+sr5eBWYSRhVjYgjRVqiuqjYqkVG9dmrt+FHe4BmePPvcR576yleefPSxZ5690ExNhIklRKim2QRAVDBENQGIIIMxKBgEFg0+IZo2pgYzU7OkRnlPA4DBUpRIMJg3XiAjUYJaLlnUSs1fWGQ5rPTuvj76v+om6PP3B3e5LanUh0+o2zcfrnu3JU1GZucxrlCpvPoz2itTm19K4FiJptglfZ/pjTf2H/suO/F+vPvFbOZ7QbkDoH61vgJn7w9p++FscAz7zgMW1UN9YNt2AG4iwUYsvQ6gH+bi/DxgyQxgcepg7aA1V/FodYdaeEr26wDQak4wS8gM/kK+LNe32Ol16uG+UuBLhiuG0o4KFdHR9obM2uiL96pImwB89zPLMosQqCi89IU0WpOdltE0X4lkwxw31xQfT7ulovQDBBNFFgUgDCGh6EWDlclQ/xNlmxckUuMQRuPx6atPnrn69PFjW2E8moptzya708nuZPfi3mR3NtWkEbw2Xq9jCBJKs0IK02Sz2UxnOktNM9M0c7vg6AqgRGSBsq6ncAgBRafEzCBGbCGEEEM1qqpxVa+Pjm5tcgwhBgk8FSQmCAeRNeGRWJQwitVGjKfXto6tbR2t168eHz3J65qaJ8++8Ogzzz/03Lcef/65Z7df2p41YBEJjulbo8xQVTNjUAWGUjKFpujUW+KY9UpNgVlKxYXXyAxaHkMzsJJRZGajJhU1Bp8Sw4gFmkgzXi+uydBBhNIRLvu1/AJtcXGDdzBoLUGTQe4WmTkOnM2E51PL8vKDSRcWqYBQBU3WUj/LaFR5WCqt6gB4/9p/hc1LoX72O4AF3P8SO4BVS16lA+AelXE/lGl/STjuzQziATmWL6sD4EsoRa9IOlw9J7CF4+hto/BlvfLKtwu9a3NI5BAwY4kuDtW3doMUh+b+rvQAS5XLuzqHKHBgTqaUy8dSnV3IhiAMMlpNUAsuYueft0ftLQ9DdHAgW7fHAOG9ZvbY408+/tiTdVVtbR256tSJU6eO3XTieHXijLJNCRdme+d2ty9s723v7jbTPWeq1HW1uTbe2qq36mocqsQ0MW3UpintJd1tpgowKMdCIolSidRVHQNXMdax4sAsYVzVoyoykZo1jI2tdSXMdFYFiRLGVR04VDEeGdXH1kcxjNbr0RaFdQo0C88/c+7zLz3w+NnnH3vqW89fPD+BmjCHSCIc6miUNJFSSoCCxEx9N5yM2IxgJoYIikYCNFAlNTUzSmqumkpZ5duICCmxuxSAkyZ4m5c3UMwpBNBUZOj7EyCXKSywZG5PD/Ewr6pMB4XCECzgUnwsqtXPhxAMSPTt8abUJym8WvX+HwWekfV/ePhJbcl8FDZwZlw1fJY33ggsRO25enx+y27ICBpsNHTfWcJLXVVZ9+YBw2/zPvMALHCBpGh/YojcY/FOWsIpkjn2DhZr/yXcGCrirtzn/7CItWU2LwxUedXeACMrR1D2JwCBrY9aZTIp8aFmJ/PdmCzvWvsTgEwSCqZadpu7mUoILhw9L7k1+ER+VMErtZ4gh0h/vsIi3KeNIq8YGLsEnYtqZlMWF9ST/FYuDO12jwIgAAqLMYzq+tjRoydPnjh56tjJE8fWtjZmQhO2iaXdvenFne29ySRNZ5ySr85JkGo8lrqSKhiRL6pIjnwhMCoJgYSVDDRjS6wi0Y0xg8RxFetxdezI1sb6eD3G9XpUx7gR67FFsRCEZrPpM89fePKlZ5964dmnn3v+xQt7O5PJjEAiMVTimkUOuhjYACdmGUgVxTnZVfWDq+yqBpJgQKNFpzs7MGpKWS0JBnXCV2bxsxX6AOBaje7W62RhuJEEAhG7Mj5bymPhloXo2u9lqCQtOyiHh97ol1tKLuV9Qddk1CbfS4bcGZA6DEhEqg0NfXeHypdGJIAtL3qsXcLKDLe+D8wBzJ99O4BhApBl4HtmKPUl5bP6yKo9gH0ZR4u2Nr1jZmLNhdJcsPYdAo5dtNk3GQ86AMYrVaNfMob8So7qlxrdXLFOhNGThuOBhNEcM0dknzMD2IA/WiCZ7qgHg9or2kstTAi4qPxj8P1Do7RFunm+IcJ8neahRKhjt3r9QMUBgLmgz21HMsBC2YhCqA3Ya9L28y8++dwLxFYL1+PReH39yNEjx48fP7l19LqtUxsnRtWoisJGSEAykCGZzjQZAW6bBggQOFRBKpYYq1GoOASOglEIUWKMLvhZMzFzo7MmNbxnkxd3nrpw8ezF8y+eu3BuZ+elnYsXJ7tpqjPf5giBJTDHjEc1qlCff7h0Jpmy0/MJbCzk01oiU9f+BowNqknVMmBp2RWCYGIIJMlprz7v9cEGCs8H/eYqSwICeSzj85h2AkO9eFqYPZydXvL/1V4Is1Vi8hICE6UmcRuseUAUsisWJbCCwN6DYq74089YMefgV2Ae0DIeVz3/l/OO0Wm6fHkT2x5FbAlqn0966LqBfgjgxbZlIWutqDEH/Jw+XwVAK4V2qX88xISwAvfv4YY8X7kP3euKaHorStE7/tWhH+1fuAxLKctAGIsTlbDvVVg+O1nSga3EDYW5UEI79fcu7PLyjegVVRVA5lybAiNYoR9LsRmW7qis/0xZT8jaP7f03x3tbMn3leD8bC4iIcKQSkGTqe3MLr5w7jw9/DiTCFEVpaqqUQxr49HG2nhjPF6rqlFdr4/Ga+NxVcWqqkcxxsAcXFXcjGZKzcw0EfZstpuavSbtTvYmk73J3mxnNrk43dubTalBk6xhVs98LCREJJFrCsxCAmemw/kzoL6EsrBRHtKoc0uEiWDKoCgBsCa5ESagRkmtmClm8QsAatAeUh+yshvpnNJO60oIIpNs5EkmBUB3he05HqYzXrIgEzORubqUX5Q+nt5n6zn/ygVFulgxJ88uNlRjvgKFYy+2YPDM8qED26Ld4yocf8VzDVxGOF712TlHEl4uVuQ7pJkZdVBZNpcAXpX6mxdOPV75ifnwzXCoAmBgInoIBLwbfM2vsElXTl0mK7kX7KyvNbRilPSK9Vu5uRVWN+rap82aS52gwDwzI5m//k5dZWPPFA6qUG++3FZS3ky7KRv69I4c5nxQzOO6ns1m1pnkUNYPd/AqZDxiRjSbNjt7M97eMxhU2QzZn5dEXIWJhVklEAO+oe9cJmHLJs9CwuRmkO1/KRCFEEMky/64Tj+GOzc7jg8izgtK2dago01y3sPyK57xegZpajLnUnPId1dezpZySq06/9zFQHkTgJ0AlCELJ/mQdUuhXNKzx/RhIvf/0JzSYWnSgOGmfZh/QA7wt9IrARX0GKVzGNEABnmFA04+n/LKvBeWgD8v/5D59Td0nHT0tnZXpBKR+Tmk5fXu/oZt355Nlm4RF3dHbveBDxgm98JfNqhxD14I2FgY/Q1ySF+0boAtrpoBLMwD+m1dTxJZ8hh5IBLXM5fPm4ruCNYJHvCqqrzfa8vcg1eagF4ElQIxgefmBwvnjXkpDpi3prN9dCYJLWljiYKIWdtRCWggszGQBTSTEFH8iLtZCPWo2NxZcjoUlnEMr/SR3cWYECg49sHCOfi6qHA5k67JCs4AqSsM+btEzibA3M1AhDhbxPXrKee5AHAvTDMNVWSi4JE4i4hw3kvg4t+RXYV7UuEZHJHc8LGBgo9z4N7oOarm1b8hSlB04TnLopH3NIDrQ/lcgMwoEZFFFmjidlBfciQDzMzm8rIhaYMcWkFqBKXs6JPhYgwrZX9rLuhftkrPDYF1t5qnKH/uejz9gqFnkcIeS61T/O/M3/PPQ4TVUq5qbZ5rv9id57kXFjEGN5Xsqkz03muwizAPDK3k/g9R2X1N3lciCvv260MYifPpL2zGVfLOUs65OwvmWGSXgAgv7DS8Ch3AYQvGP65/pD+/7n1n/8/CVLZ19nfkGWKXPP+qeUGBr/h5kyApJVoQ1Jsvq7gd9O13m7EIetzWthLEIW8FouCW6L4KZAoQiTsiKDITtFuBYOSkG1zUzvejicFljciPgC1LytrgIkjWqM9Hm8jXfcHQdgyRN638fEchUOvzw6UQ5h57Iqcs5+e7QYr77sBy7gL2KXWzWbORz259Bus9Stn4FvHxnSEwm7WC/Vm9lY00B8qs0hOJEozIAGEz2u/9271xW9gAmUecD7qmXqhiv/sdRAxVy97OXWux72u74VrCvp/gT/Wfvhsa8RVZtooH4PsL1bfNmSRcUvu2AqEG9c3lr2iakdA3CD38QGD5yQAvHawbYXES0P1aTgPhkPhmmQFYbg4wp4U1P7OZs4SeP+gV1zGpzt09ImKacqTMSmmldTMM3mux51gxEVnW1RkzM5nrV7OIg5ekSmyxJBKICLMRSmgEhiP1rEQA9dUBN1roB3oXXM2qd0xs5kMOIsScAbyktJpImVC+6cxELjaoxtw4E4nEmNw4y9sSF7XMZlakeVmBy3Aj+6IYd/YqMs8Wy7IIidT8nwNxAwURsquY61eAOa+0R2ZXvMu+Q+WA1IzRH6wiZyDi7JVmxLRsM98Tjs8e5mDPZbdrf4jr7g5lO+RQNfXcPWODOeK+P58f5KGWFyQriDHPWb68rEjbq/eB/toBlpaAg9nDqp9ZOSXdNw70vUD2/3Srys19aaxxv4vzJ+rPUoYP3Jz6coYGcx3AHCbFl3RgOXMuB9aKLVyr8GNo4bXstfDKQfslBjCzOPZRjrYoRmcPgMOthNv+J4eJQpAiTkoc2MxQJCWkeO5l4WHOhKAWUlVCy1iVfKODjSRwVjgistYAjWjmws/U4dcOCZmZZK2zMo1wC2NiJjFQY051cUyLTQAiF7kv1sqEbOOTIbyeRWjR9S1sAGsfKME8C4qZ2cXTsgp/xv7NhIXYYImNAokNTE2zwJYzQAHL/g2OzRT2p4GyFrZjLstC/1x9jyUCyzz/NzAPY8SAG3YIGmLJ5S+PzcboXgz8CjcAuJznC5fyCB7qhWRZM/UyO4C2GkI/Ci3MOpergVpvGLBi8NJ3F5BusGnobXuu2lgbFq8FsMw3XKHnWik/mCRrEIL7JgxL6oJCOFr5vr4XumI3wnJ9OYCJnMFZ3ssPXYXYWNp71EsyG/wu9yxDlXsZuzXnyXyPTmVzOFvrf7//OoPvL+w3MBNgXjibCkDJdMBZgm85loTQuxhBKrNc5/ZlTD0yhBiJCNo93kNhVoGZa8WzG8gW7NgKpZvBYCZzyTxSmAixCFjQfWr4eYzszuyBhYmzWj0HwCiG0PF/pcjbEykkOUDPLbAqBKeaW5lbtWcPwZjZTEFsTELFh1nzApPjSQzWMoJG8ccmYs00dW4XtUvuczgry2VIezWtUQIZGZuS+Q9k4icza2FJIWk24cysKCt0T3HKKEBC7SwZHPJcqUhkm/RrdicoF1tHApgZkBCCqeb9bc/Mqp3mWSvXzD2jxA5r7vtwCMo8CQy0tUIP1li2bSu5yWr30bpxo/s/5fSahXmoqABlT8qVQdb6zGM4f9+IjRdqYifkFt9d/7RzGjtld3oQPf3qrNA46BUl7f2c6x/0ww77pjGg87Hed7PRPmDmLg+DOWsvnQ9DWXul7I9sBvDHvZngS6wIMn9jyJPIax1lVHdgKcGdyG13L6EIIbwCfwoDT67gpMbUVQhC73x6NMkNdWRJQ0YPiARWcjzTEEkKIRDDDANFEnRFdCSwgIVAkCC+BihV1jfNlmkAJMsqibC6kQ7YXNIjP3Xmhyk5/YPc+J1bgh2cp1v2Mzq+R9nfYyKT7CPtuwuRu6wKhhtRU+Cg2kjOWp6NfCkgkbk5OrGRgAEKIlpESFtOfoiVpmRkxmRk/WUU6pdKsDZ0MUsXZCErdWNKxbL0Nj/cA7LY5iqLdMXNfnfdXB2JobrP0vvzcpuJA29wT2y4dGWswx0S6PA/8or0OLGP2R3AoF+la8EH0MsPc3fs0wd0wAj3HbVoAJh0LQOK3s5+Z3klUimHOAP9Bl/msPg5opxvMJaSiEvVwSsU+/YN9Fi1ebvwMwdMU7ize1w2NekqQddc7CvzeImuZVeARYbSst1+8lwriT5snBU4CWSSbUZMOLPBzLpl6BajZoflYSyt+LyzdChBWRDI2ChIICZjBlEQFL8HMJghxlRlppYzQ8HMvmlMTMYUSdzGMIgwxEgReGaNdx6+jGGWBa5DiA0AQLPHGhdVVPFzy71hMrE4bYehofSDQga1rNCMVgjEgrAIMygYw4wDZzMlNwpV6zZF/BrBujsMAtKhAL1LgXt1aavuqFL790xF4GsJOn939Z4gtzHtPaFY9freOXVaN6U0FuZ2F2yAelv7aNjyJ3F1fX/4OcTwsRDiIQjmBZz2OOuYN10xaG5TDtRlAQ75dPfm8OglS5tvTFq0IG8AyIGI/9yMAXi1WUCvFvcHHVUDTIfhDeDlf7LlWbpvhG25cJz3Gu1GFu1ocqFlO9z74+BagfdR/phHgRfdl0pw3+esDh9MJnKkvDW5nCMDCzPHaGZVGb3OzNwewGm1bklIjCGQBRRteWahbIrGwgAjhuie1uzety6uV6T1guTEZTAJvbWybAjqhE0TliA8DjWIY54yw1NF8pmyBUOxfBVxwmmjyRC9ZgS59Q752JsAgQmzy80xBSGuRJqk5j8OYs5OcH6mjcisSO8zJbRQT1kLgPnNIiGq6SEeOysMwtW7ONy7kbAMO72M55htcEexFS4j9j1im3+IlsVZbrfmL/VJxh9RgFqEZQ5+21cEBoj9bjvfZsuqy9z0YXV1j4XbhItyDkQ4lHkYD2Taelz1xe27nIFlyGfHAT2j02TK1ikvPY/MC/dK6BTMTdw6yxY+byyz5jII62oNdpl7G7gItJQUy24+HWjseCj6Hr+5fHdTPt/u4/nM7w9OEfCRjGgwkyZutdRZO68Ckvk7aImeAxarAyK49ggoEYQ55pKZrRJRqDG3m0R+noPXgyigOpOAs4R5GeEEIZAFFwDj0PIpI4kQqxkzjatgREbmOq7ErCCE4MV8Xg6TygAHW8xPArEy1LLZ1cxQSzVyAKjcFwhMTFAQE0QCBRexRdc1sggDMJFkEOR5MgCTAGjNITAJRzDF6Jr0ZkQiUUCBaSKhARnUUT+0fbOIgOpQUcZ7mIWhFkJlkJQaR+dNi40O+ZCBQQ5PqTs/EjOplklD91xoymwCzvo6/sPFK4LFZwmswmX0TeA5QTEWISps2La0nOvw0DqgM1JrFp/L/4xCcyQzGjBYdDB8bssK63chPbK19Cpf66UQAxW5/BaJ4nY0ZvOScqu6AR5MCDoJh56QC5gDoCDrZpyLcaOTJ5rrSHrpCrK0a+9rEGFVr7+IEywJznZg7c9zs1vO5dMr3wG0eRuvmk3PARj1Cgjl0lyHllyiw+rk8NB+AEuT5yqLgqGdT5HQcM/FniDR0hr/5aka9lab0WNdcNcZwFjanbIMBBXaTinfkddHKXpYZwrMgTlKUFUENs5sH6YQiKIIg5S4ASQwiBODWUIQRrub5QnLiFnyRpgRSwMkWBBihQgCSyAWQxBqx655qUuEiPJWEjELJyJVBCaRmExBlMgSYaopD+tyu0CWqUdgkJApM8CGwgyCUVdsh2lqmDMjzEuBnWaSL45Zjv3IK8JF2bAT6HHPEZvDmbFkF2hpkd5T8llegTK7Fc+h7hfM60VQ2Vy5kih5F0xfMfnb1U/JJYUs/EnaRSgLRrGXzpeiyYf4SKu0+zFHFNMDXAFWZbD9tSf3P7QBQW355IB76PZ++CARuO/5uXA8K2Ykvg+8AvUDLZjj9b4PCkvjMOZ2KYDOX6C9vuJbu/2+imTOY3KJKXavZwoSbNgFsXDgwEyBAwsbk8MOrg8jTASNIXj8Z1AIEbDk7PPAvprqLA0VMEciA7MxZqwUsmGhSDAzLu5sQsxs4iR6puCfi0lEAgcHQRgsIY9ejRBCIGY3/JUgCaqMhtgdfMXZO7DSD5IldwHOyqNl3spCbKnJch8G30DO8ptwCSIQB2MnJUEEVrhBmaiayUTu0GAMC8RRGOCkCu+OWRoCcSAYQ2AQESaylA8ELvxg/l/iGH0WAXfgcciQmQS5uekM7hx2K/dAyFsFBbLneRglX28ZIjCDOzx3h8Xis38zEQEc2AXmlqIpc/cb+oMKG8b3HousrJCvhs+X/OMlbCQMnpEu+sGapfi+AZdYOO4bJw/4pf1pI5eG+5fX7CrEOAD7XpEE1sqovpw3uHJHxquYzofM9pf8KWCLI+5++d/Tb3IJ2Z4KEJllQ5veDdHb1ulV3wuD38WVH/Qe3StyQpkoljDNRIHYMQtqR/VMYJKOTkpRxBn9RsRiDNehyNtTUYrwVlF6AEMzXMZB2Lj43AgROEi7EOBDWgYL5dUwAZFE15EOTncu3ExrBYzVu3sRByA6EaIgIsIEMkAEzNHXF7IruhMSjMHGIiIu58OCUKQ36xgIbICqsSspEYiR31rzuoCxUwAhgVOC4/MOP3LMM+WcfDI92VM5w8ChkmyubA5UGWlWVw0MK/NVZCt4Ku7QtMi+bt1DmQZCDgtPoA97mQ7y4t5365hRNjf2WRrpVmHo1esA5mYV7d9XiVS+EjHqVZrFynIa6BXYpuuNIkXyckphvwxFvbOgoM5Vr/m/1psH9D2KW+3MoQRbxvVkATpBd9ly59P7mZyYB9dX0Ql19bqTXADJ3Ah0yRqjta5qJZKz+kcnuKhunlUMWTSdbR5a8Rtk8hwkq9N4ueduR85pwRIjDd9eEhjPoXFD45klt24hQbIQK2mUqkWaAiG6xKeHoKJbmcNBQAsB5WDq0kXMUGLhAIQitqBMzIiSRXqkB8VElzZgkBRzYclbA8IUhMFgEd/egttPqsYQNU+GSZgQ2B3imKwiDhyIRIKAQTBlgpARVaVEBwUBjAlM6oFTIBIqIiEoi0k0gxgS1LJ2TR5BxxiJuVF1BeaapTGFBACsiCG73lteyIUVUpFjd2rGQQKxVEQIrvOj1PkoKIw96nr8Rid5a7lnEssqDuxkz4zz5jtfzJ8UdNtzZWpqxEymjJhF6/rlPpsMXL3Kf4d3kGT6gtBw6YYXjYCyG4SCxeOAOEfXlurjW2ajUS93FfZRKf1ziz/w8b7UcJizpC5PWw6ceVoVXgKNHQhuvwzRRs6SwDTstF7WTLjdByHGKz4DsIOy4yVq9Ns+o/pXV1/08rqNVw3gO1iIcdVH46K/oDAiePRxqTpmNlhkccAkY7NFTSCAGRREsrJmtsYJRoAbX0pQs7ICRkwcWTyXSWDXavDsqgLHQfIKLDsfP8IrXjKGVeLFOwuzhFhX1VSTC5a6j4unUAlVXpIVERFjgiEwIQYQQp7LW3v3KHzKTSAT5iBSgYx4JqIGEQGsJiYmmCqTeiIEx6rKJT9AQaZmZogxiDcL6utlpqrBhAMlWO5IEAQBBoIEE4NBrZaoKSHrgQeoCw5m5VkH6IgoWeIOlTRwu8ztK1Seu7XHYjxc4PBhLqR9fvlPoDrAlS6Z/3ih+FdgzgF+eQng8NnsgF0B67UNYQ55X5jfviLz5AFLgXk5atlf8OHl7kVZoaX/u3OOAm33YEs3CVbrhvbet/+TAwaxFOm6zPvGEnWgfa+F0xHdrCtrv7t3l4haAsSIGjIUpf6ymMEGqFEoAGl0BlJwa0ILIWRl0BCFyNk+IiIgD8oSSFzgIZPWvXOgKkYwgRJL5CAmcBBMWGIIPtJw3LoRxBiD4/gi7GeDjYNkvWWRPKwgBpMGEWFKRmRuiAISRga1iDnvUwOBWYzdKIu9T/Atcaskz2zz6rQv9pqRaVO5hxeIQYFFVLOnC4EDMwcxdZutvAFKhIRM6QhsxSkXeedVuIdWw2A8WHanLDhtmU5KsfMPyTQgMbZM4bUhwbdFhXxTjPs1Zm7DwXmpeX+0un9PLtP1xIF4wxLdzb7yrhzM/T+gD9hPc/8A/MMO32FccqV/8LvPQ+sduVyXns/DTHDjJaTAl4/ev6wkevkexa9uXkavXOgh4vRqkKCAnubvZU0sHC/mkk6Yy/YszLIWNHclIS8pkxIMTGrsYvHCLCIzZMmwIrwmxNxaiYBgJAwKMTrRswIq7oBqSJQgJGJMIQiYRISZ2A18fC6Z07N4GmbJbpIcXD60JvHYnX0IqyCjWPn+tjljszMwhDGUsxC3qAUWEkpkJrFpR+5Sfp7JgAQyg8HUUGuVLKkvIIMYDjCQwaXoWE0jizLUVEQsgUmIOZmSWpCgRMYk7udVZvEDbXvVPpAPV1ho9X3YqX62GJYOwZYvOBB6tdb/X3cAfywjTctJuXTjmVbMJrJwwaP3qw0zfD7vtbC8usyS+dwr7Odvwo6BYDzv5NAu2s9nvDI/QA8+4p6fVBbD9QpIhuo3XMQ18z8UHl455oEXgjl87ljDotlFK9UgcBUUyGAKMcjSfojmOvgHxOS+RRbP86/bFklEfDco143SZ/blarSt/jzwlLq3p7sy8DOggeSgiJIZUch7BMjjW3IrKlggMoQQzSyLr0VhK+umzL5Pa4RKKgMULJy52jATosRQYxYWgrjAuSKIpJmCEaPkvoNRizCTCRsTM0cRChJCZB/NivPpRQIldgMBEgkszCwkFAJJVXkzwhKE2RiWLRt8RwFBvNdEiJGzMRqpKUnwteQAFhElNLDkvmPBwS5vIrLnwdQ0NQlIBIEiqSaYgk3NkpGZkJmaqSrMktlMSSpj1ZSQtU/VfA7hi28gM7f04nZxixSRkCxJ/n+uBEruDuPC2EZAUhfI8FGUwQyJsu4EBns98IeVgZTd14x8vg2SATrPvT2wVsUzmwdn4lBfO1N82gXX/ur3HNySHQbq0yiQIs/tviyXUWEf+y9y/+fjRhsxrSNZ9HaPWGI+wOLfO1+PM6hdeuesoWTAoQYAtBI9O0y1jiUaa3M6S0s6iYO7hwzcHl4LCFekBOiLx+Hyf/fyUTPsA5vP3T7Aof1ve0DW8Ea8ROiQ7WC4jK68+VfrAMu9U5H1L5HpNOYaxQwuImiKJoRgLtGhJhKMtCsm3OFdNTCDTNXBF9clyIaZTtnMoQZmIg7cG8ONXJgpaQoSKIj6YpvCCMEoCEWAFVWshNXEzQQQss8LEaEKIs4TijGKiEgQMSGT6KQiYhJYFHeppBCrGKOwxCjQpJb1xEDEIjNT9ZUn9l8EMam7fzGpWYCEGGHEEImiKTVAk2CsiZSMxfJGWNPMlBlRzODuNgziKCaiGmaaGk1Z460wHGE52LGZwky1EHyy7LMDQMUCjIkgvoThDNy2FoMWCkheoyiLBKFlfxYtuNarZlk5uEQUEkO3V/MVNlxqlXoZXT4OETdebhfzx2EMgCv5OmwEDLSAVmHE2ULah4urMOUFT9ocGqTP4g/9OmJ57kKHA/IAZ1/uGTDwB+6tsGMOuy+UsgHOfnhOLvd2BWSIVKLo8OW7LcwnDwOVRX8JYnzAzgE6wwcM0M9snUG6j6/IojKoCLXa/uhQ1L7ElJurxFYVARAJzJk/rrmDcsKGIQQqNVfSBAnZv0SNBwo07M7yasgGt8hrYtmSloyNxMM/mzCbmbgFueVVZxgZs6oykbKAPdaSGAIhCUIImlSILBGYjLWSKAQJQhGpAatFY06NCoOpkqBMkCkxhSgigUDTMlANMTGzSBCiKDmuKsiYnLavMA4huSMcsmaRJvVdsJmaGFlqzJQUpKaElHycDlIVAxkISNrkMwJEI5E4TU1KalAGG7EhCz2IsFEgMwhVJEZqTExBhGEGswwEWenqilZoKNBXAsiUYOJqqJo3ABz6Is4E0SwLiK4qL9pz6Lh22VdgnuI/0DkEZT0iyvp/vBCGSbhdmske1M6q8klMVgGaV6A6VGCzS0Xe2z7AVs4zFlPKFarADpiXLJmhWqckhpe51mkAiA/dAfAVSUCdZ+alewIP/Dbt0hPkoWL9Sp0c7Cuy01Px7OzrmBZZODkpHqJaYQ4hxGQ6lwIvWRn0kKLjyCGAC+0VRfAnXydGEPHy3Xh+tn3I2on7jgogJgtooTsKREVZzbIKL5MJKRhkTo0XcuogiwgFMnI/R2kXrhoBk4oBZk4yDMkCZ9Fzr/QRQCDvCJxdL67iFpgACYFAhpRttjW7AriuGyQoAGZxVQYm5+rMjJSIFUiNuPKPwgwwNmaFiTAZQ0GmrnKhMJiJUQAxh2SW1NzFnYqBY3tfxxiK5DH7prLBwEwSPdwzqEFTFj3YkhmQ6fbO7YfrZVhX2PeZnJw6hAHursIOW7oRfLuZXrCbPp5svflCTyuaV68FYOnjmwh0KRvrOFTcuNzXGRrZ/3GYgTh297Knib1dB6bbriMCS9gPe1pIAAOmyhK5nV5VbtbbC5D2pzOjNlt7L8fC0Bt6DWr/vvJt3+93YeO3qziWngfpcq+0es18KGSNOdjSV5U5E+qigT7wABgEesxdYMejJcRYzZoGPaX48omtuAiE1m4m71NR5lh6f8cceZG5vNDnub65f3BxBpG5bStz8TwRAwxwybNyzBwkFNcEcK6jsz+UwJceBHn5i1kk+zkSCRssExWzfTIbwVqnmMDCJN60kSD4ipeFGIhZQgjMxqYMEmGuqXDqW28yMEnlywLGEiKLkZIwBByCOvM/kHBgX3lAvh84GzvoVBVgV+fJ5lfE/qQ42OJiFGamBuJogLkMfwNiY4WBLWtX+HQkkqmZATBjLX6/Pqx1X3gqq93OeWdiJCUmzrpJFrzfMsAUalLsv8Qn0Zbc3KxRhZpDSGySW+K2ok1KHaPGp2todZzYOpS/v0vv5zvbzfTqUNbeHJHaZcY58dGe2qhxW+Mzhv30QrFNxIwOfx+4GWtBHbCsS+jr8OSw0SunrN9Vp65QcW0ug7gFUR5owgaLYIfiYyx/3lf5/WI+8UiQ1uNskSMkq87bIQx5sk8yKR2eBfQy0t9gv/KyMtXcMOdlHo4tLY8vVeI8y1MfUAYfwgBy8L5dnwGz2Wx2EEjVq+I6k/EVbUW76hlkabNctuUQRDRLTqCV/THXIeDBJC8QOTPIuKh+EkUJYDKP3vkuzYwUc+YxIAYvWnMlylBNIhzz5ITZWJjqEBzhFs1+9JaMhds6lpkRyFgz7s3kAkGeCbRhd7URkZmBgkhgMCDauLCcUG8vMNcAzgISAhFrchBIslcZsbDzm7J7jEceA8AwWLLkD7nzcM0Uwq6ZnL1sTTOL1CyAxJ0xAVVyS3eCu1dyUhViuE6omTvi5jVeAzs1SLMXWGEXG9jhI1+szruUPFArk44eaqlgmPCP0ZIdikSJ9W8OQNCbbvFQH31wu/Gixknfz1Z7N6YcLob0Za6McCUR8bkn4I9NvT8IoK/QAcXFefQQdboEQKur6/uc+hVZyAabdat8L8Oh59oLuTfbcYRDoO0Z18Pqz75kXs9GS4UVbLEPOGC+0psN+OnyuqPj8B/qDLB1ZYSEbEDVM9/r0H8/870tTQw/dSsBHxwpNHPcwQFIR4RBEBEwBQ5wbglT9PEAwKBKuK2whI3L1r+vZwUORU6HtAwVWSFehUe4P9M0aY7zubjMrR9LZuNAmBqCKBVeUzALRQbDv1MHhghIrNEobEwUnenKKiU4Biag7QDcSAXq0stq+XZlIhEOlF2/QGztbCiZugAQE2kyZqlZzFEdyh6YcDFpkFlSswDKOcSbJXUbNDUzybJF8Lzpr+1Qj2py0R6oAWhrV/c3I26Vfyz7S5VnUMp97gu1bUHm3xCUlE/sAZpdG7wvjw/tqk4EtHU00Kqv57a4LyreM+YssyhpV4b9SIQly+e14hC2CpbRflTJznWHA+WXuezafM1UhLvzBc+KsxhEBuCy2Rk4tCuAL4KsmkNg3xlAcWvYrxvwV77Cm8ADRUw7hDj9oXIyXw7CvSr0YwWU9HKOkS8RcV963nge7Rs0T4c6DvQSp2s0uOt6oX4PH6quSutfrznJvFJ+ZIZeKcBYxJ9jJggBwsS+QgWvvkXKIJuJYAJiYTDFrGZBmpkqZGbKebKdRT8SzCNlOQXJFX80e44omiyqLwKiELg7TkOQoFDjbA9qAiZhqSQwxOWFRbMZDBsbg0NwtxkmIMQIgDIHKM9BS4Qyl9oxL4aZwWSAwpIxEZJBCAowyQxEbu7lIsvEpuZkT1MVAkM0qQv2MdwvxfJmmYO9yIbyBLjuXONnhR1AY9PUI615xmefWWdIh7lFlrqbxLunnmpDq7+MzGgtuGIGJAs7Ax2okvUH88zM2i5WTHqQo3X38gBCkSJrbqX8srzr4MbMKztpDKASMwnRaJ+Vd17ZMS9C3m2WFqE8EufewPJP559Ydl98xNV5yXaOcQOe+zBA8IoKt6Dj8xOLBXzKcqYqGvdLBhFdbdFhdvMaQfk4GXMG7sbC1nJ7l8A1gdifEyPheQZn/+Nx/9b3alpaA/W8GJQFkMVJFcRGDml0hOnyGXt+yOjrq+SoGTKoi4IxoT/JMCISZAFiuJ0pBb97fas2+xYIc2QRydiuObg8fPrLUldrZ4w+O7vcAyyxfaJDECKOTJUIA8FVFJgBKoYkXKrdksA8jqkSEzjCMvmEQROYutAmfCFEAJCyeRzjfGy+UOFdkeUtE0eBjYhEu0TMxA1pPj0iuR9hElFhCIuJUYrCFiRQkYxjIzCzEkCqqlCQK7+ZUiq8dYeq4M4zXiCDCQaFGZFAyJKr7DgelcyYK3Cm2DIcAgLBIpGArVF2PimbmRHDjIJRIBJQMvM9MoWxNxJsBHGZaG9MimNCT90NLjtlpJZVObkqd47DVSXuF+8tp+F28TKPfQWW8tZO6yvZ1vIk2VWYzYbVpUGzS3Bf33/w2AHGZY8pd74kQu58m58XGSQt5wznONFy/9lUF8HMfNe6O0JP/zqvQVNeC4Hltp+ttfYEQKRoHRl61sLWy0SXxv33k1eQg+VV/7AzkBWVvsyBFKv6AB6qDyC/O/dexrzDP1QH0KNuvCKpsDXuXkDhcdnpdxWmz71SW1d0bdnuvF/eL2KOq/T6V80SLudzzG1ydpP4jM53M3X20sgFLTkKcd58EpYQ2UEDbZqU0EoEByt+HGV9rE02Du8iL844XUfa6ZMIC4mXfdqKg7HLTWegpjA+USAcVlViaqAGBMnpxgDzklmJiEJwuk+TC1Em8azIvmdmRuLqcFmuTcQoy+P4xl30OFEAKGYDswhJSMwUAgngcIkQgf3zG1lO+BKCqZIH41xFO0gOX9EyMn/ujEhTU2YcIOaUwE7thJHzL9kF9steIzzOJwAzFFVe6YkVurI1ETg0qgy0m8DO8idx4aLC3wfIB5il2xeHEGFk2lIt88nN7Fp3MS/wQt4baG0d8zJl3gGhHt1w2C0LiJk0R5UFqMHvnP0GkkZLX/dggP7g4DukPNi+SEDb69j+bJlXdyhgl/j9S0UIZOkMgIc4VE+XmOfz1UpUejGeHkYF29ddMjWAF+eSvXrZ5nJjn8nL+94c7cYgDuN+DAc5uRs+MYoyH7IOTv5oC6hl2y7sH/EPoViSS/8gJZGjWC5R4eznldfMewlBQkAQCRwDxxCD++SCTHXaOQcwK4lQYIGZP/9BgneBZup1lrRa1SjQAzMTpyyOaFEkxwxDkCBkLEK+q8sh12LmtEc1EldKAJGaWca/29KLmSg11vb5+T4MZariFXlfmDUbCJMSV8V1HmTEbMlEWMk4UASDmF1azp3bYgxBQARvCLym9pYLLK4lSmKOwQBEwuC8sZwzAJmajzasFPCkPjF2nJqDBCQIu9s72GDIRCcCDOZONmaumikeshnMYHWkyEwsC/3kRtwsm1vODQmB4H0GTFh8g8JdeAnMPtTJnph5wNHm/WJT2oUYoNC1bHCNaODxm5Pj3COfhyXoBese1s/OLx3c+db9ZdDHzM3JwJl09TI0f7LrgKMIvUE0G3V+ZAtJYpk49iWh/7yvg/clkFYgh5wBHG5UCsKh1EB5ucH6KwSL9SvlJTIMVya3HjRVtSIYLR0Ahaxu2y5kLT8R3THLIacV+x1pf2zVib6UfQgGkXroA7GEEKuKo8S6DiJ1DFUVQrYW0aYhV6TP+70eUhttLy7MFCh+tCCi5A+zCIkP6jMkZ4W8Z0WtV1iyByVTrKKEEELlR65J06xJvlBWmIFgQs477WaHdh9RwUTBaZ2GNtuxz11blInA3CJNIv7zgDkTSMWIAmXXGCKLIcbA1aiKIcYYJARySJ44QUGsymZIpiwwIfMBte8a5KkvOcJjzvB3OqZPBcw6IU6QAKbKSsYz9MATF3rIRVTGkpAxEPgeNVumNxFUNdOUPM56Ia/Z4rJX2WUFaB98W3Kj4AKj5LlqDhkGMmMu9gEt2Cu9aWMuLoygfVh1GLaxjAbEK7v2zEryplE7AWdFb1dMHI82VX7Z2lmMFTEErY1l5/+y/Pn8o+oAVu0uvBwltO53B1r2cdAo9cRBQ6E4oOwKctH5QQvarDgv7UCFWk3w/A/OE7f5fGpCHfiQxdKL7hh6giMtwtVTA1rY4uvDSjAwAwvT8FI76PzdIrkGKb6HRYQruChK3/+z5yOav2/DRGU5unC3EI9WP4StWKDLHFq3slJAyy/KzbWxEAES8sa/SIxhfby2NqqCr0pFqUKEWmIDcW2JiRrTlFIDInWsIH9GFoIhFANzPzvwGa9lyTMiUcvMGcCUiN0/SxhBQpBRjJEkcAwSfP1okqzhCGblxh1XYdD2jgCUjbI+GxnlBa5SW8I1/fNKWqsE5Rh/JsoYUWhKrxLAxiQSQCSS3WQgICAIj0ajimVT4kY9liq67IQRzTTNkiZDYgKLEiWzRDYjuJkKmMyXVJUUYHGsxZOld05SZh1gMFsWa8ufNCvqCJO5pDacGaTFH4KlHcJkrgtKJ9qaaoJIIkNzw44WQWcjeD9ixAznbvWHakxkZExsmVlvGHhpmDmnXlhQTOfdTBn9RJOZe1jgLIReFczL6+I8TS9qPBBoZ2fkIbj0cNpTU+zQiFKzL6+kpMcqdaYQBqi9gwiBWADNM2zG/LBz7jXRa9RXcer7XRGWP7kr9X0N3fvyKqLKcAbQShf2uH+eXLl37Xonwwp5ijsjKfOiwQ7JAhpMZ7F0OH8piWj/XdglvHjsI0aO1Sqhfe0gXNHMbPM34qJ8bu6cGK9In4RV14BZKgnvvOn2d73xrRvjNZGQYBd3dh975qkvPfTAs+mc1GyzaVNmbcKMosaVsWbxPdiu54BbIXZ9IPrLQe0HrGIVia8/ctX3vP3dt1//mjpGfwtV/vjXvvS/3vUpIvHx5OCh7fAzEBPUck5qHx7pLSJRJGL4hJZAecqIXv1AbOLTY3INZ4IZiZHX/JVU3/36t77vtrdsjkYSAhGHEECUTCdNmpgm573CjEihjVkDTKF7mvZm093pZHt38vTzzz31wnPPvfjCdjPhKjIV3QZyR11f9SpVRhZ6RlHaBntG7Ziqlh2CnL6TzZ3z73JrvpL3wEw4SCBNiUGd6bywZJgO4IA5+py3fnn+n8n8xWKRfZLcMYVQUgtnes7yfhkLFDWU1qyUcjgAid4PPOE+fpzvukM4gsGwetgGp2Z05Lo/HQKn/cUF67l9UbeTgWWxEdJLAIsCA50Zm62cCV9WAMUhft/ayQGK3OZwgasn1Le8LhhoBx3ajbNDFYd8px4nd+AYxx0zR8r7clbo7LOG5gZlnaY/ho5gvHxOMFAE4u7jw3oLDNyOdv+TH/xz3/+O94zy7igZ0dTsa996/P/y//0fP3H/F7WqkmpSy6qhzCSUmULMOmBwd4+xuWCxSMdiKqwGjmFU1cHwrpte909/+Vduv+41o94nYaLjG5sfu/eel2zazPZc8r5I1mQ0zSzvRuXWwzdlHdyxzlSdOBET5z0Jcd1W5sI6y6tQCiKouTGDiBCxiIDUiK5eO/orP/Zzt111nU9+sYwsPBdAtOOpELk1fEovTrfve+zR3/riZ3/z7jueOvcC1ZGQOIsulIENC7lBixUprSKUyiRAyo8mwBSIObPJPIQBg44QnUSfMybdACCT99p1PQaDlZTyPrYzZ8jBJc54vaCUWXnUYlwcOVtQCERZr7WKkprUr8etq9yxOM1Cf3bYv5cWFcBsufQhMHQfa2t54o7+vzJ+r9IZk15fVfZ4yrx61Szh5Wv+7D9r7CuSLZkHLO4o7B8zu6kGDyTos+LpsKsoZzLQySNLgWrhMvxl9A+3jd77qXlyz3OU+7bsdDC3nRdC8AKXbHBauUsVw+8rUTYFHAb0Q4rjUI8KNjcM6chk3N3WKC6mGNzujCXbBj2S2WCJYJVE3fx30J0UH9YykTCHwCxjlh9967tuOX1NFWNRjkXFdObo8TfddvsXH7jvxZ2LyVQNvmVK2LcYKuehsMjQ3Vj+KWIMIYzq+qYjJ/+f/9l/+dbrbxJTziTxPKT+xuOPfeyBe6dkMPW5ItRlzXKsD0HIDKbFj8wASObGG2X7MA8obpiYMZAivGeeC12xjop8oVAIQlGERSBSSbx+69RPvuf7t9bXLSVVZ0EpTH164GoXZm24VJQGmoEICqAKGLEcq0a3nL7mh9767h/+tveS4sHHH51Fcc07R/EZLarYsSgyW5az0nN7GpFdJMAL3d1gwxDuNG++78yGGILBiIkp5D07FIib8q2HzMF3sQvuPwQ+kM4Eh0z/L0SDbEFJZE6J4mWEnFbyof9YtR3AYD7MZQvLQy5jSVk2tChuZxJ+bMMFAfMrzoswRRdz5htl9J/cnnX16i0CXNoQ71ILY14eSYcNykBPiecrcG55KKAWQPTyKJ8SK33ZUEmhMGIDnTzWG92Um654gJIs5qvecUq5Li6iXvRAuLcdi/wBQschZQy+yr/mTQARYnFfv46cwE5AWdqKBoJwefha7R0mzwcoD17+Okwf4Crzw+/49pIUIwUe3ldMvljkK/UooXLJ5oF15nyLfUmrhwq3AkYu0ttlUVddR3kYnLjC7VERSxiDf/At3377a2+uYiw6wXDjwOMbm8eOHfvUl7/YwHQ2s5RyvWktH9Da2EAE4kBc1AdbRFWKFSQLB+EY6lG1Dv4nv/A3v/9N70hNU+Tk2t0G+ea3HvvD+758sZmZmjWJALbCK2/F5VWzpkGRm/M4L24zSQTz+VPhief1qJbW3j4Ama0UyC3GmFkIHKsYha87dtUH3/mdR9fGRsa+Ass5WILMdZ7ztEM4E4IY2Ugs36Bszj0yErNTa5vf/Za333zmmq889PWXprvEwiRBHbphZiE1MmUAZNmLte+H4aNrJ6FCKOsj5dAshfhZnt5yrxSzFkVR+yH0qg8fjHMmmpqra1tLM+UudIPg3sTODsvNnuRZhRPtffQlwxjLDGlPVVfo5OlZ2c1CyxG2VsSBsolDy2zgduMRczODNj5kglYf7cgstW5b0ncRcw7VoVZY+ale/GEQE4QDD3sOKTsxi13EUvSfV2xsLmoHYBVDss9wRSgRnEsYpO74YQwId5GtdwLyF/vZ5fzgcomcLiHC3KN0FeGBBVDbbImSwcuGzw/xE3/c3b6uEAXpUocoLRDaUj0G6V96PAVo9jNf+sKB5Lvf+LYfeNu7AnGMMYgchIXmynrJih4RB+YQQlVxsg++/X1/9r3faysc86DaTGez6QzJFYytv41RIPeVZDUApgY1Q/dn/rg7m2sOREERiM1MVVNKZtCUmpR8F8Fg1jMhYQpMkSkGRvdF+SsbEjsJuCtcc10gwpsUfubd7/+Xv/S/ueXIKSHmIBSk89sZbOEu6dup/Vgu79x9Our/fb5k6garXfhFlpsuA1trp4UrmGmFC98jLNsATs9Kjla+0PsLL4ODD3dD2+EYkKAD2tM5eJmX36v7PVlmL59PedhjYztghtGNVaz3NQiRYPIdycO91zxva6HhQEEJOKD1EWS+DMuRljlA++wKLMXi+83LnN8vHzaj9h3NVm7H9ecB+wEsQ4+B/uvL/ksl5dh4n+i/PLOKCA56JqzHBSpPLgiZQOOcCpBwpBjDcK+ZJBs22dFq7S987wfuvO/ex5pZim7pNYzaC47H8+cKQMjwFwtXIV6/tvUrP/lza6HSpLL0FxVpNkvTGWBQ369NggHGyssQ0jYCogcwL4k02r/31IhijKpmTGAEJkJyJVCFbypwO9wQ4tmsEREGWBbuXs5ouQs6BAksHEWyir1vALDUxu+//S3/6C/98t/8f/2z82mmwlnYJmlB441sWFX2Rupu2VW0cLCkNCoKOfl9XZ+0l26LZgdTUdpogVfmTAURp+9Y7wnwvWI1LWqyjsu7XY9zRWjw1KAAL+j5XqCP6Q/wdC9E/TvJ2plZ+a3ldXF2I8j7EhgyhQ6YH+NScPOyyoNLwP2vlBcTXp6lO5bMVleuZtl+HsjxkmUwrwBxZdm/chu48adrRk+DIcE+NwSwGp4CQQQEGXCo3GbSJRbIyaCqBKpjPZd9XQdfzSJXb7nhtR98x3v/1Uf+Q4yVurLBvkN7WmlWxzHEUcLPf/+H3nbjzbaqindRTFVtZq1dyeVdXR94ksj8HtRcq+k8fUc4ffibjMUSoUlp7ndCCE8+9fAX7vnisZPHPaa5vpBPEXz7IYCFJQiPYn3qxOlrr7l268gRj9hSxBTImh97x3s/+r73/6uP/TbaImD1h5Sii8xYRZjpcVfMWKQIIXSGXHPosbOB/a4YygVbwYXhHPyFwkXIsN82bC4+lHzJDHwZW6lMnaPAfhNAviw5zgFD70rFpdVoxkGL/T2n5rmFskNgJCuWv/hQQqW2MEugHsQ07+sbiyKg7lsDyvx8pYz5D0iw3eDULbGF5qYY3PnfYnDOfONIBismHfppyybayEoIWQbggBlz7+b2QwpLGTiZhC1F4acHWOV9HRcnztc467Tk41VGXlwqsUKWH88A0ygexZS9w7z8M5PeFXUFAzHqLJZdKhOBua6qKKG3udHOHkQJa3X1Z971vl//9Eef2LkgIYqqBcAoBFHT/tA++xj7DBDEQfJEU4mjxBCC4HVnrvnLP/RjnDd+LYQwx3pWMwJEwcn3aHMl7O5ynaFry3yfu38wX++AwMxBRDV51QsJ7fPvcLmZBRGoI9lBDaGxmZKmFFgYoQcv8Hh9464H73vk/HNhvXKpUpFATDELyDGbVRy26vHVx07ecPKqU48//Jobbrz51luijFCIymYyIv5L7/2+37zrU89MdwBDcjkJBYigzJnsiRL9e3wFK0MB2JAUAPMLC25V3NugoChm116PZ1yr2DOUfRd2MWsbaPT292Baih2E+u67i6qcHPJky5AjxqL2p/T3HsqWQx4rZ4fqwWOgPB+PrRe8gLlOvd+vDsS6+mh2z2N8ACzPa+4XfvnAFVGWvu9Cvbp0P2zgPcB9OUXq3NYGL99RHHuKZ31XwUHJ1WF13TLVkMXkbB90Qpx9PTeUEI62G7vCaqCHyrl86Jx8KI2Q3u07KLSvzBhjpX5gBk6H2pm5/74SW9KLG8ULwNSqA44h8PIpDgNg4dtfc9OHvuN7/u+/+2GuIidl0X236rMKfd6FbblcwjX4L//Aj11/7GQfVF9Z/RU9nIMvew/4Xk4mB7IOj2emFvTLgs45FTh9xzdPjEKWx4ExqZRCGBwQZFLz73358+aiSUwiQQ0SRMoQnAEhXgvxhuOn3vP6N3xfmuxNtt/8xreFWMGKe5fh1lPXvPuGW379q1/olUy9mnEJWCE+zGZXmiCjXiHik4ci8ozOSZEWLPUW7zmUsS0Gpb1PX2zVeG7/17xMtONPUyu/f2Sy+ZkUHxqR6m8/wejQv/cy/0RaxH8PfzlXVdkLXpedm9WAD3q52Bkf5gdtHv2/wn8kq9di0LJ5zl+5eJArAl56nDTwQF5Rg/TTQO/vMENjJAKQhOBYLcpDbKYdnku0OV7/qe/5wd/5wue+ce4Fi0nA8F2hwr7LXMJBt1Tkj4RZiIKo4Y3X3/Tn3/8Bh1yMTETmoCcYJEiI0ddfaWH64xJGpH2JpyL5m+XeglN95u5Sr3C5d1Z7EvEZR87CnFSYZkyWhQdCa4noG1sxVhSYKPhU0FjJDA2UyZij5VZvmmbbzz316Nmnn3j+6b/yIz++sbZ5y22vMzJALDWJwyjEt119w+/e+/kZMwnDhhaJ6D5yX1WTISumXIXRKbmQlRDMylVl3tcopMOFreUFGfLp5a6ysK7XXJjVDZls+Yh1H/eu1RHjEF6GPJzAFa2hS/AmKXz/RRyCD5uKVnJ1VmWC5d4nq5w8DpcOF3sOWxJ/5n6n5/ax/6R2v1e5ZCzsStb+l/WqWcZLBuNv/qMiFB3C+fTwox6/pQ5vAQoiteCUXJblmxMMEAUJrztz/U++7/00Sxwrn4vikq6j0Fjplz7wkyfWNpImMwssngCWDP95uWyIV7iL/8AgWWC87Hs8BiaSSBIHTInufoCSWtYTHlwbVoUZM2lSUhVN3DQ0m9lkppMpJhPsTdOkmU2aNJ2lyXQ2m+w2s898/Wv/7pMfe+bsc+dfOsfMs2aWUpqlRgJff/zEiILNZn24FjTQXRiyngq3MwiHQE4iCoIgFJiy1QFzEA4y0Ec/wIWCl3AEndnfEZT2DUfLNnb45QSHgUfj4Wj1r3bzcNhivf2a/4Dla+XPLH9HvoIfYBktdeXrRzbuBM56bp9ZX95Jw4v1YH5QuzXMoYa1FrK89a83dyF7iLn3MLtO6QwkrewFzy1EyD5YUH8LJKsA8cKAI3MbutcRXj5Csl7mZJlPYwVjzWMJMDFcXN4ffyUYxOUbuacwPTfEzBL3RUTJmfmhHREsYVXZPJriVoXEHIWjMJmRRNedAdlzzz9/8vhxCSZZ6DlsVJsffPv7fu0TH3vw/DMqzEEAMDO3+gXWo4Z7DSpEgUmEQjCl77j1jT/xXd+valZWOplx8eIFNT127ITzEaMImEOshUs7knekY3t2kXeSy15xWZRyrgvApBmZYbLukDJhmsFEUrkjZQ8L7tb0mEhNQYmBwJ21I1lywyfXJXX3RlNQMvieUca5tZhU+k1aT1JqdHLHA/f9me/83tubhKSpSTB1eG0jVmvE530AkIoKFAcUUiaLtMU/srezECv8YGMkIlIr/mmcRajagTAHAoIIczQ1UjYYCXciVDy8tcGkktG/8kAUKbfsp9XKiZfaP3R9pwyqWlYV5uK6yW2YZsx3MIDlh81Vvbr69FA+UdmEFws1+ADO6qSn0YPke2R3RnYfI2LrY+syaF3mum2PBeriGblJnRvGdrFuP9/dxc6DOZTtfXgnmqNSQTLRSjB4HLY5P4DWcbPIpZRHojj9zU3aZf95rbzMOrwXzVZwVy+z+LWXXUG/ekX/IhljiAS2f196ftABuoyX25kBIhxiEF9d81Ag4etf+/rjjz0u4vqd7PXm62644ae+8/1VY8QEEezLRenqCiEOssXx7/zUzx4djdti1nPNp+749EsXLlC3Hlei+tK7CsSgEIKEYCJgIbhre1bGObDa6RBFJpFAIXBVSVVJFaWKKN3APGed28Mb7LCC2YSUOxYC55Xg7G5fUCOklJ6/+NI3n3saEgBY0pQ0qaWmIebIQgmUjLUoKhfz3u5WKIJFJIwYECsejWlUU11RVdG4plFFcYSqpqqmqkKsKETfyZIqohQVHAIXPYtBvem9o8uEUV7+gnDHIl82X/E+Y27ayb22LtMyuF0Ytuyz8kf1h/eFyzGc0i20PL56sRB8lFgHVjJX8o8txAm75N9d3Vb4rVXuLmo3vFcD2cuSbws5wfbrEq2c0J5OGJB99Ixa2eBVWBtwwN8vd+g0d8ztkn8LuPf/3n1Sw8ojXPHKLyvDQQl9UsRgcQPzS0+06u9u520AGYg5iLgFQP/VYlV95FMfa1KDLJcMs2Z9NP7Au9/3hjM3oIV6fSHWMffhPWbt1ndkpOZD7/rOH3jHu1TVsuYSi8j9X3vwvocfGtW1R5zi+c7C4ktJQizMwiwxukOk71Abg0gQYqhGJIFETIiDLA0tHujbNV+OUSRKrI2FJBjDAquQkoIoxMDMLD4W7xFLxHcm8965a1fk4Ci+5erlOXuMpsAUgkufekKZqZ7dvhiqaFBFo1AjpUBVXQUCpQaa3EHS17vMDMIegsHELCRCIhwjh0CxBkmoqq16/eqjp24+c+Prrrvl5utvuuboySPVWmQ3ghGqagqRY4Br6gojtB8if0kIJGX9FURqUIUqJc07EDxwXhysm3F2ygwx9CYyAjCMjOA7bu74Q8yywo/XFkgBS56vZVX/gT/TW4J10x3rhauFZ4dWRpVloX9QtDHzSvWB4fFwt6C9/O+rPwX2q3QXP9ilRqH+8eQHj1uzMD/b8RLH3Aem4jna5j5Mgn01uJn/pDQAfe9IXpKemZbokvMwGbTb6uhebkXuhK3m5jORIXAQkU5CkTgQhVH1h5//zLvf9Y53vPnboJz1fzm89trr/uy7v/OrH/63U2HwIYjNIsR89frWr/zkXxzHKumsBGU5f+H8x+66856HvvYLVRwo/mXZgv6Fx0jk9ptuPrm5BbcTFpkmO7998WuPPaJu/me2sqpzYmgIlKU9mEMMHG658cYTx46NR3UMAlAM4dEnH//aE49KFS2lNqX17GWLCyxTIlAICEImCC7CALbWybFdru/8JMA8Hq3X9TjBoMokYK5ibQbthg09Lw1u9bwDESHkeA1L6+O1115/03te/5b33fb6m0+dOXns2NZorRJpSLd3dp976aUHnn78zofu++yXvvjk2ecSzGSoMsvzYfSaEyfecPPrmFhVRQRCkfjChe27H7zPYoSmvDC89BWYWEQNt1x7/S2vee36xpEQIotE4RjlE5+748mnn8yjCIBp3zn0lX/WcKgYMoTraZlS9erf6B5GDFloVwanz4zMnh8Z22HP4OLvHhi3DzroWNT+815Lq2CV2cRZzyUM7+WBRUlmlWqn/9YTjBMucDU481tds8S7/NJPSosVFqDdv9Gzo6PenGBuUWIwXBomksNRJ3u/1DGpyy4Nz7+jYRHo6bfM7c0mCMZG5movndDbYPe2hfBYyLm9XmE5YYXF5wo054BGC9iogoPArJZYhSrrvBAZjC0S8RPPv/Bvf/3Dt998+9pow7zmZju6vv7D73rPv7/r0/c+/XgYVTozSh13kFvQg4mUOAaOtTT2sx/40Xfd9kZAzcwnziHI5++95/fu/tyLexcpjlptdzNz4Rcu8c+YKOm1p079y7/2K2+58bapzbJ5vckLuxf+6j/9P3z6G18Vqc0I6g6MKWMdbQTgslIkbMIcI4x/7gc++N/8wi+vh1okMpEIGfSf/+r/558+/iiLMJNCkDWPjAhsysh1UW6ZqxBCMIuQAAOJEZSJYcawooTI5BhujEHiDaevHlVxOp2qY9yBZymdO39hdzqhTse5w6mYs2gfBFRVBNqq13/oHe/9+ff/yLte98YT65uRs/WOJSUAbLSx9cZrrvneN77pr3zvjzxz/qXfueeu/+n3f+uLX/syGBQli2oIo5XEBdaq+r/9xV/6me/7UFKFKji7Iu8ofu4f/m8/+ZV7KEYxkILYDK7c1zG0OEaD3X7dDf/2v/0Xt11zfXIlUeaqqs9t7/zVp5564rFHqarYGAY1k34WYGt9tZi6TZr5wNTfSCggRIiBWE3NWbEEGcygOvt4J3H1kJ88+WOCgDRjH209inIb970NesFxQQuuv6jYze0G4iXDenzu705F7vuLMRXcn83VfvJ0CVRiYOdnzvNDhUVvdpubchGFzCHOP4+OAYzW431O4nYZBIRDYEZLuiXsR+5eXsj2sdtLw3cuhRXzqk0BhpotgxsCC7DSQuPJS4R2cBm4qqeNwBwktLMsl5pU1QnsN+/81Oe/fA9BpXg+EdFtN970U9/x/WsURGIIFYWw3G2AsxfhLVdd+9f+7J8nIlV1q5Uo4fmzz//OZz/5xccfSpVkGbhyI3kxjO4zGYvsbO9+/s47sbtzvBpvcb0pcUPi1fX4R9/2zhHFtmbbb+3RSwoJFPjM0WN/68d+8sxobY1knXgNWCd6/ltP3fOle4hINanaHLFk8T53sQcOgUPgGCjkL47B5X26b8bAIWxtbr391tdXISbVsjgWzl84//DTT27v7RWKzTJ4RIiisOH9b3j7r/79f/w//u1/8KFve/eJqo5NQjO1lGDKwhxEhIUZapRmo2Sv2Tz6n77/h//9P/g//rP/9O+85thVlBK5goj1zcGojtX5Z1947qknQmp0b9f2Jtjbw+7kRKj+q1/8a6fWt3yzcHiHFX01ZmM6tXnkn/2dv/+WG27SvV2a7GGyG2bTvRfP/ut/8z/dfe89XMUc3M0Gt0m3i3s5s0BV91GwXmSxw8IGK8tdgMzYjA1sS8PXkqdxxcYtDrehvAzIWuVZ8opymQ4VWqVDiA5Htt0fgboEfKodUs0F9JUzAC0Kk8tXg+YZ6Ic+ksV5wGGmEbDlEwK3CMxfS46BW4hy/zto1RGuOlouPH0JwXe2/Ajc+FtNG6bHLp77tY/+zksXXmLk/SMQNkbjP/O+7/72m19HxFLXHetDy3IqE4VAMVKUqPSLH/rJW09fY5aEqCIHoPmOL3z+I/fedV6UoigZYKqqml0eXaRMwJxhTZzb2f7S4w8/8uTDTMwQAhnbuKredevtN5+6Gmb5xpRWzWZpCcEsDE0/+O3vuuXMNSk15nbmAg74yv1fffyFZ1w3QqKwB9OsLz18BljMwMIUhGLgGPJ/Q0AQiHAVKecAppHweAzhD7znO996y+1pOoOaMEeRSsIjjzz6pYcebJoZqeX40t5FfmKDUJCNOPp7/9HP/urf+8c//Pq3Vs0Mk6lky/cAiBmX56KTanCtWU7NMZGf/Z4f/Nf/4B/9wNvfTdOGmbo5PAkzX9jZ/t277rzrni/ubu9QVsQzNUwme9/+utv+5k//DM8SiaBbti3svygURBR/56d//kPf/h2TvR2Q+pIaCf/GRz/yb37n11/cvUi+7TE3RSAdTin3Q/OX4+PINl3l/ye43/3cU9AJXR6qEHTc+1CTyJYF9DIj4RKnHG3XBQa/dehPceC7L5xPO3AO8fLYJr1kuT9f++C1sUseM/yx/oN9zxXBDrmVdgB9ePXDFWPsvwWYQWg0NaYpyEe/9IW77r1bkbqBhcgt19/wsz/wo6dGG1WspIocAgd3+W2Nb0iiiIS333z7z//IjyNvr5IRSwhPPPOtf/fx33vk7LMcBUv1GNWgySz5uhmYZqb3Pv3oo09/S5vktrgCixxuPH3mPbe8XsAUozvdL7mJh+zXzXrtp7/z+8cciloqQqCXzr9095fvefLs80atxZa7JRbEsi82XHQYEdgDNMVAo4pHFY8ijSoaRaojjSqMKhpFBH7HrW/8r37+r61X9Sw1fipCVT1/9oV77v/Kl77xIPJ+8sJFC4GCnBht/PNf+pX/+mf+kyPC0+nECCqZ7gyWEEKMUUSCf4UYfY0ui/ZLjPWI+PaTZ/7FX/8vfvb7P0SNdWQXVSewfvaB+37zzk/e89UvB2a1vH+Wks72dv7iD3/gu978NmuaAvd2G5rGrKrvf/u7/tZP/cXJ3o6auuTzaDS6+8v3/pvf/vBDzz1FVYCu6mGLuMKV2cXBioGbrdhXXV6dGzsGhEXNKL6UhdRD8/r3/Tjz6AVesQh02KOM89eRC2OU28/q2oaF07osTnUmLgvDWytSJmzZG2BZUrLlmFf/cpksVcDibHA0XMmbw/1XokbA0FYiq/iiTzXvv0KHdRZfYufhhtbqokPr3GXJ7X+Lyo1PADjjD2Cwg/S58HGtJBkSoLEM6vGara/3AHAIgFUhZqa2sxyECTRrZtM0pVH16LkX/sPH/+CNt7/uhjM3mglAzDwexQ++5313PfCV/+Xzn7K6bkxt1pCwwzXgSCISYxXkb/3EX7hqYyM1DbnDqlBK6ffv+OTH7r1HQyTVTOQkpDxZMphL0iegEUQkECkJf/3pb9331FPvOXf2qqtOuzK5Mp0+dfp73/zW3/7SXc/PdikwoSFhA8DKIDYlIkjI5juBicO3v+4t7339W0zNpYrEmDnc//DDdzx4//npLo1GpiZGEJg2e7O9yXTim2NMSmSB6hCEkJpmQuOYRe1F3NmXiCgKIwixwmB2bG39B7/tff/1n/+lW0+d2d3bJuK6qqWKk8nunV+46yNfuuuFyY7UFcyyRwYHtAgaxS2K/91f/uu/+L0/Op3szZpERJGCEJNwqEKaTZ9++rkXXzh7cWe7mTVBeOvI1vFjJ66++vRobcOSu6kJSxjXo6tBf/9nfqGq4r/+yK8TExpFUn929qz5yOc/c2K0dvLIsde9/g07e3s5jSYcqar/3c//4mP/p3/85PY5KyofcEoS2ZmtY//4l//2RogXd8+HEAJCvT5+5IknP/yHH/vMA/c3QuTb5gbhSMzZuc3Qczexbh6AfetOzO8e93BwGu4VuVZSdBGQubzT04tNC/FBBiQNLNMbmUOVikHEgRjsyi1f/xSDPYBV2rqa2T7LJgot83YuiJXX7GsKdUrDA60hQ1bcmtv09p8k4yVaQKClZlXUrhG/rDr+5WhccE8dfIXJ8mFah97FgDsfXAKzcwXlYT/X4qUwZuAlLsuHegXuaeUN7E/9KWDvAHrWSVA2bprZLDUgqPCn7rv3ni9/+frT13ne8le96sixv/B9P3LXN+5/6PlnciXQMpKYiElVf+it7/zx936vpabkOYjE+77+9f/lD3737HSH10dWtmqXpPjBTI0AbO/u3vXQAx985/tOX3WVEAFsZBvjtbe97g1vv/l1f3Dfl7iKgMIARa+eyLJCEgKqWBH9ufd+z4m1LW2meeoqPGtmn/7cXV99/BFURKpdSwK0NjIGCwUAqWN19fGT73vLt42OHskMWmah4FlWmEcUwNhc33jTjbd+521vfNvNtx2Jo73ZHjEzoa6qvcnk03fe+fuf+8zd3/wai/golOdp6BRS+ts/8Rd/7ns/mJrJrJmZZXUfCWxNuu/rX/vKg/c/9uQTTz//3AsXX9qZ7o1Yrjpy7PrT19xw7bVvf/Pbb7ntlhg8gxIRjcejMzH+3Z/+2WfOPv87d3w8O1ASYApNZyfT3//CXTdedea6629Y39zcnUzcdkxTeustt/7tv/Cz//v/4f+xJ4koq82xCGv6B3/5r73ztjdeeOmsP1Yhhot7ux+989O/8ck/3G6mPBqRWjbjFMu82TkY/ZKehctEty+pIH41FHX+KP5cATiEURIAbL/pykp9/xXT8FUZcuWrLeoL9V2TliJ3dJBCyP56fu33gSWYzGHcg3FYftiSFGUrfldWaP4s++xw/V60fUA+rXVVxxideE6UuUymZqoizLF68sJLH/vi59/5lnfecO31BgOMgSrGN91yy59993f+337r16iKpGqWSIr1LvOROP7bf+4vbYTK0sxfE0TbO9sf/oPf/dzXv0qVWJNUyPL5HMhQhBjdw9a0xSsApnsfe+ihJx993U031/XY8tqp3HD11d/z5rff+dADu2is9cBjISgczRVmCRQrJrn2yPEPvuM9BCWmwAJikfjwN79555fvOTfd5tGmNYnAWtDeTJvxcQApESlsa33jV/7SX/0v6pEru2aAm1pw3alsCCKBKc2aNJtN0h6JVCHEevTCC2c/9dk7fuOOj//mF++8oI2Q42BwyqgX7CxsKf3AO979N378pyuivaZx3UZhqev67NnnPnnnHXd86Quf+dpXH33u6Z3JXqPJYBVzBB9Z23jTa2995FvfeudTb3n3t79z68iRlCDMahZEzmxs/uc//bNf+/rXHn76KQaTaZF1wkPPPPUH93z+NTfe+KEPfKhKaTqd5CJb7Se+5/u++MD9//bjv88xkIKZdTr7Cz/8Z/7Kj//HF7cvwMxHRzHGz37mzt/46O998+knqA6U3H5SwWxmrSwF+s91G094GFJ6ZKADyf405+nd+87hPUKWxIFV31lZqs3r/Owf0xYRCBymtPPnV+nAGHuYLmSIxODAEvnVVQNlWx5kD5WlcYWyJb8CMnuXdmzc3Vg8dJfEod7JVfXDsr7SUNd1XVfdNwxipGhl/7kR/vhX7vm+r9x73TXXAqaAagoixzY3fuhd7/13n/rYYy8+C2FUgdxmWoSS/sT73v9db3zbdDYNISuMMcvnv3T3v//EH1xoJiGMs40sQGaAreqV+tLBT734/Be+/sD73vxt1117Q0qJiMzsyPrGe9/wpus+cfprzz3eNT1m7tjYQmXCEo2+/23vvumqa8xSbxJud3/5ni898g0LDh75ZmKxGcl7UANr8kokxrHbxJhBmIXE8TtrRfRBOp3NmmaqMyZwrOq6PnfupQcefPDTX/7i793z2S898tCuJWFxX96iu9ON605uHf2Vn/75U5tbe7PpTNVtNetR/eijj/zux37/9+6+4477v7KrCQyQERNDlExhz+9c+NhX7r7v0Yd+9Nkn9/Z2v+s7vmPz6LGkmm8Etluvve5nP/Dj/+R/+O8tSNkHBANg/uwDX771+htec8NNb3vr2/b29kBGZKAQyP7GT/3M3Q898PBzT5NUaTJ5/fU3/aO/8Ssx6e5sFpmJaDQaffFL9/767/3uJ+/+HAsjGbshIQgE1yBulYUPWbr/CVjs+RMjXdrfl7r8Ua7AOHNWyAFEK+NK6b2TdLN+t50zdJLf+24L5wFAa4zQ+wIJSNzMs/tqZzYmZalZqM8IhvRM75ZtirIIS15ad4dSfx0Tsr5W2IBX419s7uitDM0a5t0AlwlanDFEeqv28MfBQMqBkC1YXYucl1gUtWwm5+q4Sbp4yeh8jKJfwKb9L4K21p88/9mznnxdRbeGMdNGm6ZRVX8TBgQAWB554YVPfvFzTzz1RIwViM3UzIT45jPX/cg735eaJnPzWZgDMV979Pjf/em/yNoYGrWkYGN+9oUXf/0PP3rfE48ZizbJmoaamahlERU/4zBfISUjUmNVbhpuZtzMODVNSp/9xv3fOvusWYr5JkHF9e3X3Pi+W24NSX2RldXcLYeNYUwivu68Xtc/8b7vjyCiQCLGxEJnz5298yv3PnPxRQ6VzRJmymqkiQ1kCBSZg5GCkrnUS2mnzFSRwGqUEhqFqpkREiEBjek0pYkmVUuKaaPnz59/8JFvfvreez761XvueebxnRgQa0gwQXFfiULBqf8E/Oh7vuttt7w+NTqZzEwB4hjl6aef/I2P/PavfuIjv3/v3bu+19o0Np2iaUwbnWnyy0fyzPnzv/qHv/s//95v3nX35yd7e25en5pmOplRoz/y7ve86bWvtWaabw6w37y7s9nv333XH3zy408+/vjm5nqjs5RU06xpmutOnPjPf/pn1ykEqY5Ua//87/69G48fv7hzXpEUFkL9+BNP/a+/+du/8fE/nGiCgRWERNZAE6XEaqSWbSzVoObPoxOHspBRuw1ggAKa44ZAypc/7+rPefEIM1Dypw+UQKl9YLmNTiue/RLUvAvrGWT2Z2ne5g3khdB99dgBnNX4AlPokxGw8GcJKca4HIAuL4XZ/DjZrBP8yTGH5yrm8j7afq3OC118Bi/Pann7nQIGuh+vvvIe6FVVEVnsMw5WD+2Rxg+J0Q9+uSQJk8P9Kq86UYf5bb9p6xAliJqpqcLUUoNmpjPA8k6A6RT20S/d/cWv3tvMZqqpaWazZjKZ7q1X8Uff+13XnzhlKTGzqw6I2i/92E+97robptOJmaWUUmoo0ac/++nfuOPjM01QhRnUTUdgMIVpUk2qqqYJXneiPA+mMCVVKB54/LEHH394b7IbQnTZe4OdPHr0u9/41k2pmAmw1mvM2uVEZhF+4w2vfffr35KaZGj1NfHVrz1w1/33JleDVqNGSbO8hWMdraFYTvpMJBxEJISWeiMi4koNTMIkwiICgpmaQdVms9ls1tx+6y1//Rd+8V//k//r//sf/NMf+87vW69HiEKxgkTi4IHIr+nmaP0nv+eHjq5tTKYzypNcSk369Gfu+P0vf/7z33gAgE0aaxKpsrX+wF4cKJIGkt3UfOSLn/3IZz718DceIqSUGm1mUFPTk1vH/sx3vp+TdcQW37lQfeSpJ37v83f8wcf+cLq3V1fRrwrMmsn0e9/xzv/o/T/YnL/4n/2lv/KD73rf2RdeaFLDYOJwcXf3P/zWb//Opz7+7AvPu3pd2VekHO4HN2uP+49DEOZ7Kq20n7ub/elF8K/0qONy/8QlEfLQ1FQ4RHBZVNZ9SawHYXa83zzA1WlyyN5fj5sPZSyw9DvAgkZpRhQMfMlYHmW7V85QJxd6ciEq4sAZjDs5q1YhhhCmzcy8MQGExJpEZhChrEqDh5575qN33/W2N7z5zLXXNGlWWNh08+nTH3rn+/773/o1Go8AEIc3XH/9L3zwx6e7u92ggfDUt574rU/+4SPPPUNVJDUz+PZt0pRUZ6lJSduLK64sbwZml25sNeLPXjx/x31f/u5ve/fG+hGvB1SVhd98482vO33t5x75+txIkZ2YLyIJP/rO7zq+sTnb23WFxcDh4s72p75w1zeefYqju+y61VjWZPX+SUSSWbJccgpYVS9evECWRwxMJEFEggAUmBz/UVNVZq6rKqnOZjMznU6avb29KPUH3vrOD3z7e3/3i5/9h//yX3zj3LNsAkVHZknpLbfd8qbrXwvVpMntOZnxyKMPf/7Br372a/dpYJopK4gJatTn9WeVTRgRGBene7995yfe+ro3XH3dtRJEk6rBk9K73/S20ydOPXvhxVbcPy+lqN31lXuuPnLs1Knj3/8D3zeZzlQ1SCACa/NzH/jQyPDLf/anLrx4dq+ZxSAMhvAnPvXp37/jUw88/ijXNSlIyLg1huw0PvePXQfY686RSuC3vvV+GQfg7If+18ubARwGf385JJRLf68V55AOntGumm3E/cgtl1LLX8a8nfEy8atLTKdLCmk7OOV2RhZ2OV4Fh/BBHdJ4Xm6XU4VAxE3TKMxgwhyE1RqoWnadMhiahN//3Ge+481v/ZFjP6CWUtM4cj2qw4fe9R2/eccnHtu7GEdj7M3+8gf/3MnNI3sXtyWEIj5rd37hM5+45wvMIZP9Wia4mZlNm0aT9W8sZiaXfTZkNg4RCSfVz339q089/dS1J67mUDWaBAzW6646/d1vetvdD91PdaQ0ZJowATi5vvmj7/6u1DRJE5kSwYI++I2HPnbP53dSgyrmnoOzUDdZdkPXlJrUJFMPrHU9euKJx3/twx8+duLYqBIQhCXGKLEKALk/MBGAwFKN6uNbx08dP3H06NHxeNykiRvxvHj+xUrkQ+9873X/8L/7K//n/+qh559mDihngI3edfPrt8Zr09nMzLfzaNak+7/xwKfuu3d7Osl6xNwbdS69YUEEPPbMtz76+U+//W1vufbMmZk2qgTAVE8eO/76m2999u47KIaORKwgwyw1f/D5O08dP37Nmatvfd3tL547l6mTqsfGa//lL/9NsXR+d4dEWClGfvD++z/6iU/c9dV7NUhrm7jvBu6lBjg7XGPLPa/EP37DgmE8vqJH+eoBIxFcvCJZCKGnTyRLAuXw6hZk36iA5K6sMn+CWlmUIaelUDzKbg4PkS/IIK/09XlM5s/VIobDkuW2mXqSe+w+t5kbu+KqZW0iFEddXsKSwgp9IStOYQyX9m63zfter2Ehh+cugHoYP7XaSrR8mi+uuJDZPpLhPWYymKqP6ZRhlJrJnk5n4JrAlMzHCY889fiHP/bR199y+7XXXbM7nfmrr43WXnvt9R9413f8qz/4Damr973xLf/x+3949/y2somBjOsqPvHEo7/ziY8/9cILXI/EknWqYCLGBkuqTZPauV+QHEedZO+Cu0REkaUKDz/55Ofu/8qtN9x87Pgp1QQCGdbGo+/+tm/7d3d8/PGXnivalvT/a+9Noy25rvOwvfepe9/U3QCIeSAGjgBJkCDFUQRNUrJITaZEaqYYhRYla7QmKrbiRLEVxhkce9nJihQpKz9iZS3ZtGU7FkMKHAEQU2PobgyNobsBNHqepzfee6vO3vlxzqk6p+pU3brT6wact1pU4/Z991adOsPe3/729yE6yhbzh99x5xtvvLG3sQZsXuQBD+5//KFdL+5lVGwlcGwjqzCQqdEAAFE66KWikYGFEWWQDXbv3/vwPc+qucRVkkUjgNZmZyZUinChO3/ltstuu/7GW6694YYrrnrjLbe+5U1v6CQdzrQWnWo5c+Lk22+4+X/4O7/3hX/6R8v9dVCCzCTQVerN1163NN9dW1/LWBOhQlpeXnlu//59Rw8JM2inC8ucc+iLdMv0iGlbV2fBR55+5vkXnr/u6mstoVVEWOaVuv2mm767U8yJh8yihQwcjMn55eXvPPHo1Vsvu+ryqy6/8oqVtVUAEFaLXbW2vCoi1FGgBRM8ePTovd+9795HH1jeWMZOIqwEwDzAYO6xGC0lBiChUjTavEacTk7JF88085MIoxg+mel+ExH0ZXk8LLuyQxmr3Br/AH+rDrj5raN4twbj3gC5OQqJp79fZ16SCzv69yGh0FsudGY6f3wKO5YPVEfyoBYwMvkZAHvM+tFSgaK6u2nVeRnrF3H2Fzab3xiaYAbjLwAi890uiKRpysaLBlGDZFnGmYZMgwhkmWgGyDTw/U9sv/vd7/vRqz6RsYU4mNcXuvM/+P4P37Pj4QuD/q9/+mcXVWe9t4IJCpBSKsvSex958P6ndnBCqDOvx9Lm7MxGfcdwLxkJGa2woisGuHxHa0BYTvvf3PHo3e9479alywBECzMzJepNr3/9h972jgMPfAs6BJm2LXcIgpAIfup7P67E6BGhFk4UHD58+Ds7HlnprUFnDp24dUmoVSlSpHSmNWjQwsyAoDnrzs8fPXMKuglYFQMBQmDrG6wgMV1gyPzI7icXFxZuv/Hmj7/zfSsXzr39bW9fWlzURl5OaPnChXfcdMvPfvQH/uyvvozdDgKJ1vNznRuvvpYA0zRleyDC2fPnXnjl5fX+wHCRC4lHdDJHAkIFoI5CYrYDomNnTj25Z89HPvw3BDAVLVpMbf/W627qqs6A2ZnqFL7tRGrfKy8/+NSON934+k/+4A91u53+IDX/ZvhXQkhK9QeDRx7Zfu8jDx08eQy7SUse4yzWFE5XRGCztqh4uj8xBFRXxJxKDYADFeIWwH+piuvvQbnVdRP61pJlX5H3KT6h9efETnhsdY+kCqy/nFo4P17MG7wxjs2pNoXi4JNlWI3EeZNhpIKsiFNYnFsQhFRnZsdFQAWUpqnRKDbwiwADCwGeWjl/z0P33fGWN7/xtjesrq0CgGbdIXr7LW+4+41vzxR85O13rSwvC7DSKCCdJHlx/0tfe/C7xy6ch6SLwKDBYQ5kai4iPEh7KduIiRICYNEZiBaw9kw2wgUWYEjosT3PPf3Svhuuvnbr5Zex2WszuWrr1o++666/3rV9Je2ziWvJgDj85tff+pE737OxusrMpBQ3VKacAABjEUlEQVQCACVP7H766f0vSbdjTQ3yag0wAGjNRkdAKcUCWmtgZhYe8GCQEiEC6MxIKbiUlDM0XdlGYkgEADPglbS368CLh08c05DNzc+/7a23UyfJtAbgATNk/EN3feBb2x/Yf/oEEQnKfKezbWlJhFmzIGhhQrywunzo1EkrSGo2Bc2IyvZYaBZEQjK1apsFIhtjlzTVLx45PMgyRcTabP+CINdeedVSZzFdXwNgFm2cO8mky4iC6rHnn37zTTdfff3173z3Xb009WeaaO50u7ueemr7E4899uxT0O1YDy9yY0h2Qlf7Zmp5/UNQ+4LpnzsS1kHg5U8zWrORZS3D94FKB1K1M6n5lSkUEfzu3xadc4iETgJ1PEuSul6uyQD4XBwDZ54HtNEd2vwTf5ivHU79G5v/BQWW5uY1cz9LBzpNdao5YxbtVGJAtFVTsQbh+NDTO7bvfGIwGCSJMq32axvrnU7yq5/+mf/q87+6sbqc6QFLxpwhaM3Ztx+4//EXnkNEdIY/FZsvGGRZmrkfrQ3hFTiPZw0/nxEYhJHlzIVz9z/1+PGzJ0WnaTowhLf5pPOuN735jhtvRQ2oFHWUXeeZ/tTdH798y9Zev5+x1loj8vkL5+7f8fiZtTUgENaSadvEUFpHCpUi5kzrLM2yNEsHaZpmqWZmZuudwhrY+LsIZCwZs86MoYpkGQxS6A2yQXpibfnffvvrz+zbc+rMGVKKJQPWmjNBuW7btr9553tUmhqm0XynO9dRWmdarDNMpnm9N1jeWAOfB2NXEwEQqoSUYiC2wmdIhESWYgwKTq2vmmo6c6ZFZ5xqzhYX57vdrikXG3gBiUCRIDCBKFgb9L66/bv3PvrQoVcOdFVS2mNPnjz58I7Hv/34wz1kUci+Yi9u/tq6OJj4sH27SeROPFuPMuATFb5sXcKUso+086mYuGhI8aJofqFilqj3x9gaCaHnI577/wk16tv5/H1bo/NslHPNPCFDvDWv5BbfYAMSKk5vkcgQW+al16/AlP8pqIQcaIvazgDJQDJDRrEq2iRI4lNF7SSw1s+hE32pb4AR2DkzCcavLTrNJbgjc7X+4WfpwJpZM7nvlIxBYL7bZeF+1h/odJClvTTVbPSQBTSjgAijztCxTZZXVr65/aGX9u9fXFzKslRENOhzy2ffcNvN2xbme701E/zqTCeduef27PvGww+fW1kVa/oqgsCs0fg+CBIoZsl0qjPWmWSZTgeajeqh8WA0zCwzeiygWQYZZPqRZ3YdOHFkbWONeaCzTGcpQHLz1Td89M67OglBooSEOgmg2rblsr9190dXLpzv62zAus/ZgPXu5599fM9zqVaoBQzkD1VJXgNFSZaladpPs/4g7ffSXl9nACDpACVD1qAzMM206LgoOiWtUTSAFhbOtGRZlunDKxf+/QPfPr1ylnUKQJlhxHO20EnefetbXje3hbJMaekIEUiaDTSbX9VpmmmWNNXWJ9euHRRCTBJQCoiECBO0NvGUsFlWmJg/g0GqlBJkZo2GLQrcneskSQJonwQRAImQiLKDDt3ukfNnjq6tXHPd9cKgmY1iq4ik/f783Bx2uqfOnsO5OaYEUAkhgiLVIaxw4XNgmvO+B+crnrvvcfHH7VZF/437nCz/Y7t10DLzXeSHtncHBavmq8X55JFQyTX8BcZLjuNfZf1XBAerrH9kq89a0uu3eZIV/7Z3XqNYzLZcyoASJPvx95v9RKw1gpWV9ToVbBuBQLEnC/mBst8zgahMcctsqvkfGj0Szwm//OrpmhuBK2Q3C2QRDVgvFt0QuBR9AzKTIArLZpb5QYKAHZWIaBbWOkt1lqWp1pkhn8SvIaFdLzy3fdeOwWAwPzdnFKQF5Pip4+dXLjBAxpxpDUiDQfaN++/b/dI+8bqXS3JR5qwUETSS0Gmm0wxMl5AEbcCQu3gzA+DBE0ee3vP82QsXBCHTOmPupel8d/7D73jXdZe/zvY2KQSRu99+1+033LK+tqaF0zRNB4P1jbX7n3ziwOkTigi4ScRbkSIirTPzFRnrNMvEqi2Dv+Cty6YDK0Q0euR2YQbWmc5ePHrohZdfNHG91ppFa61JqauuuPya171Oay2CmRkGm3Nk5i9m4ygEKXPTGCumZ1T1iiiv9OS6KlnozrE2MBYDs2hOSGmtfTc2+5mGOKsUiLz+9bf87i//2tatW1fW13KvykzrlDPN+nM/9dMf/djHOB1YFTV7ajtThyGKmDzCBJ6OYujm7hDTgB+cCZ1fFYBWYsomqMkRl9z7d6oZwBAUqdT5VmbdYJg31Ox5hcZvDMSPOJQOxfcbfAJaVgicdUd4dwK2viZRBLM4GOquATmqztrG+7S6SNyVaBAxDx8RjWizv9qTJMmyjJmzTGutTbxpbUP8/uMiVMHV3vp9Ox7d99KLV1x+ua0uGLIni0FxBulgrju3+9nnv/PoI+fX18ko6OXjZjB9EWDWojPJsixNdZpxqkWzZIC2y7m8gJghzcwnDLLswWd2nTp/RjMP0jRN036/n+n0Dddcd9fNb8IMSHUUqUTwpz/6gzDIMnNvmQaEA4cP3fvEY2uDHkNwWhsKEHozk1kTUZbpVOtBlg6yNDW8I7AmZmwyFMRcK987BsKMjRlEVga9Fw7szzgTZgZhZmYW0ElCly8tgc5EuD/or6yuZmkmWotOOUuzrL+wsNCd65qtGcF2wSOg6V4Q24Fm+9BMT5oYQ1dCQFjcumVuYX4wGGRaD9Is1Qbxp/6gDwiCiKRAKeM/LGKDzw6p/+bvfvGtN9965PARYXu1WmtzMKWD3qC3/sVf+bXrb7gRRIAIFKEi0ysHaF2Ua+Yr2w7emvXVxtMiqCNW9pxQSd9TD6hb0aVXxg3AqtlAq/pHNfYvnZROqMRf736Xr79LlHZCGf366/ax0TEpZFc3ltkjg3iRMEgpspyxuAAAs9NElOaDJEkSrXWapllmGO9pqjPNbA4Ao9VTYkaRomf2vbB9146Nfn/L4harpQGQCaesU50h0tra+jfvv++FA/shUezVOKxyhZsb7oNFC2esU52lWjO77+WC25on9GgdgHH3Sy++dPRQr9/PdDbI0t6gv7q+vrC48MG3vD3RQkDA8Labbvu+7/nA+ZULhvtoFBy273xiz/79QMSsDQe3eQTNqJgfNooPQ2xAaudhxnL8/Ll+2gc0intsCAyKcE6RaI0Ag8Hg7Pkzqc5SnQ70INVpprP5hYWrXnelCBf1MzuYXKCLQXylQCViLMmIXn/DjXPz871+PzPOO8yIuLGx0e8PSnu0IXEqIsiy/+wnfuZnf+hTB/cfSAcDdvu+69jOGDgd9G+88qrf+aVf7aikIGgPJ0+M6nglZdewRmmHSwL9H9E/oG4aiXVa5Zzii9Kmx6I89ybwJwg+ikY9SQAVojJSJ4JkkG2AUp3AYE9GXYfRlh+5dOnR8oiHuQsIgSgQBULsTrAywuVHBHVxtBJQAsRA7OmQkN+2LqJzOW8BC6jZwSqweE81CBKExKbqXPxxRaCCGuXwQXZ37soCZpEbhK46B8wnozLgXfEjysocAQAyAotoQusGBabRi1kPUh6knKZZNshY+plxtRUEROqgSgAVWBEmQFAXVlfue+Kx5/ft27q0VaFC09phKp+DNEHa8dTTX3/0wdXBRpGUWOlMAjTuMQioQEBRhwVFa51pnWZpmgIKGYwYCRlRjNgyKiCFCm2dhc6eX37imd0bgz4I9wcbGxtrK+sr/bR355tvu+GKKyDDJKWf/Ngnty3M9TfWTRU6QTh37uxDTz65srGBAqAzcG2zZr66IwfsFQKKSL/X11mm00xnporMQAmTAlTk/igkZeQ6ERESwQSpQ9ShJKEkQZVAkgCiaE4zAOlkmc7Y8PkFNHCaScqSCWeysrF24syZfm+QMaeZzlgyloTUW269FUGMpxoBkqAqsbutFJaZjMqmAp2E5hY++K7vQZb1Xp9FzJeiSo4eP5n2BiSE7EfZCKi0hne/864v/fbfO3fy5NkLZzLI0qzfG/ROHD/S21hhFK1BawCkjfW17/vAhz71/Z+ANCMz9wAJiYCakRCzIkyWYP+4zo88SxUrwFQA1v7W70f65DDucgOCnxmbW6/aT3rrOv91lMhuU5dhRF8XLHSEhuoRxdGR3IPIwTdRlRmTB5gh9G/ZbhtS2elqIDXne6qNG7bdTCAx6kZmEMZjAZE7zPLKZLlBbBrwmXiRwuZGB97BMk0mjwR/xoQUa37FpPPGDyBN00GWZsLMrLPMBNnGjqd60hi5LiTa8ewz33r4gdWV1W1LW4CBNCgGFElILV9Yuef+e/cd2K+IiMUfnhjOnmjNFqLRWmstbM4/KQnk+1EMAqQij+x+6tjJE5SowSBNdZamg4319Su3XXbXbW/S6eDyxcUfeO8Hz549rQmYdQqMhC/s2fPM3r3Q6YR2EegbspfWV6/fM1lRZuJ/LcYKWALVMbf/oj0XrCEwIhCCcviDwHWvu3pxaYth0+c/g3Sw3t8woniDweDlw4dW11aU2TY4E84Sou952zuW5hdywZs20aUx4Lz66qs/9v4PnTt3rjfom3iEQJDo+f0vDbjPZlkWhVlkwCsvu/xf/Ndfunxxy6HDh3JAYG19/YmdOx9/9Ilup2Pb37TWWm+srHzhZ372tptvZq1z8+RJV2CwceMYK/Ki0//kYpoLiCMkWFOLCfZSHjMDqPwKt1E5GHXIpOZnSD2guQbg/atR2WpzEbWIf/u6QrRWAVLFE+uqAr63cFAdoSDjcXJpgogd1Um1Nol96rAgbUlNzqy14maMAhuD3le+88177v1WmqYL8/MEoEh1O935+fkdT+/6+kP3aRBXTA4RW0QxnroIiKiUMi60FhBnkaI5M8SCww9SSr10+OCuF55jZgLgTBulsw6q773j7TToveO222666qqVlRWdZcIZCfR7/Uee2nX8/GlQJFxeF0Zn1qRXBtQSFkUq01l/YKAYrbXOhMloHihFxhRe2XAblXUGLpTh0EWChIC4MLfwN973gaTTMcUiZs2ssyw9t7J8bnUFlOmzhxcOvHT23BnTg8ZGUo75rbe84X133Km1RlIFC8gcNkENAK03snGsFPjhD/+N22646ejxI6bgDiLMMkgHO559pjCJM+aXCITUEfzDv/vFD7393S88/zyLyQVBZ/ql/S9/5bv33bfj8WNHjszPz+dzUmeDpW73Nz//hW6nYyoBlvc3wvR38nvuz6hVOvbSbWesLEGxrd2nsYtToxuRn1rXofwh21AgliuMWAMIMP3qtmbTJ28IwjL7OAFx9ZrNNYzdB8BgUwDLXJ7iGXCR2AK+ZJAU8NTUkgrJ/9jYrJreTl4bYCaiVGcMYujrqc4AhI32ZhgRF26wRtUa8OUDr/ybr33l//naV/fs27t84cLaysrZM2ce2/HE//Xv/82pC2dN7Vc8DQ8IXGXth5Ii40OuWbOw5qxYP2ECIi7ENjGmElnvb9z35GOnz5+bn5+XvHGY5a43veWWbVd8+u6P9/sbqc601iysBA8cOrj9macGwmUHUKHSU2UR0Ba5SpkH5lxkzlhnOrWiv4kq/hhzYEWgSLy/Q0KY/6/w3e//0Cc++rFBv+8zFwZZeur06XPLywho0rJ9hw8dPHaUXac06wxFlrrzP/b9n9y2tEUQQVn4RzwXtuBPQpAkkKhrXnfVb/zcL1w4f+b86gVCEmYtjEodOHL45YP7MemgkeK2mw5zOvjsp378l3765/a9tG91Y9VE+kolh48e+6tv3PP0Ky8/c3D//Y883Ov1iJzvKWKW9t9zx9t+/tOfAa2J1DTmJ3vZ/Fjd83LJlAgn2l8moewI5C48Y++l4VAmliAMrhzXbuv3Qiyo0r8klF8rVSpwiEag76En/gnmSiKI4GkWQSGXEezXqACsN2/YbmvUQsytEAAQoSlieOQfdAh7aRL6/kRmtVNlnDl+LzYF88eLyqWzOtVoz/tXfO4BeS5FokEENRNIZnuObKBHZLYDjVrE3K9l5RAZNRlhBiABBnzgiccOHTp8+y1vuPHqa7csLq1srD/y1I4XDuzHJOEsg0RBXug1lQfjEEvImo3VVrfT0aI1ZwLCwFo0mEKDICKZSopxVLb2sYjAzAgpp4CwY/fuPS+/+NH3fXB5bdUA0Kz1lVdc8bd/5FM/8L73L184r0WjIItKNW/ftevFQwdAdSCzRSMEAlJCDJYJ77o3rfonsohBftCYnWnWOu0kCYJiIivMYL3j88enbBsBMkCCApAoydKbb77lj37rdxdVcurCOQBtBe5InTp14uUjh88tr2BHmXzz2IXzj+3be8dbbu92knSQISCLQtB3veWtX/jMT/7Jl/9VSoBCIjpUXivKZpAo7lBX1N//27/69ltve3zHo7afWgSZkvn5bz3y8Pn1Vep2hIXAhsuc6nfe/s5/9Lu/f+LY4VNnTqIiBujOzZ88cfo7Dz704BM7U+EjJ09/4+FH7njzW+96151rq+sIpEETEPf6P/PJH975/PNP7X2Oko5ww8btaeOYa7acOm+GC+WvozAb1hUGPbFGU6hqJZzjPyJuDUYiQiyscaWiOVZBTUyInS94V6I1uxWbeWcVe8Rb8KPs1VAoI3BRBPbHCt0+g7njWLHI7d+NBhH70wKr+3A13q95D9pnJHbnSl5VJ2AYDORam04ySaIHlSeoNPEteOqhYxCEZotimowfukmHbauacY9nRMqrDnXZmBO3RgF85eiRw0ePzne7oKg3GGSslVK6JVEAAJFERBdAGyoiMo1gtrcqQOZJ8icqIHL67JmHn975oXe9Z2Fufr3fM+aNCvDv/MzPp2l6IUtNDEsAJ06euH/Ho2ucYjLn3YjV0auMdlFrU6QY2KVMoMjIfyackCHRi7UN42KDQ8O6ZRBirUFnb73ljX/8B3/0Pbe9Zd/Le7Msyw/pLOOXXjmw++WXB5pJKbNtMstDTz/10Tvfc+eb3zKAlAWANSBiJp/56CeYun/8r/9ckwIgEO1N5E6eVoCijsDvfe6XfvMnP7d337PLqytKdUCAhTukjpw4/vUH7sNEMYiRDWJAYL5i2xX/9A//aA5p9yuvqEQhQEep9fX1XU8/fc8D964PBoCY6cGLB1/51iMPvOkNty3Mz/d6fbNtEdEc4u98/gu//d//w5WNDWmiSY22FtgLEKUFCh2A79JI04GJcfrXUm9T000aGV8/U85J0zPZ/csdwnWV9xH3Ygn+XksdaJyOlapAnfuPhwZKgHWOVyGoYIsjvL9+A06STqAjRGR2TK+JqWTWirmyuRjbMESNsDbor/Q2UtaAqJkFBJWqVmKsb4mbRUhKcv80tJVfRBPzFVEYO8AeEW0zS17uYP3w0zuPnjq5ZXGJWBSRShRrPnv6zPETJzxOOe969unnD75C3a53t4IkAgIKwV2tP6+01syarEeBfYKKFBIxs+QSOgCSOfjaMnoFARJUW+YWbr/ptt/+uS/8v//8/7z7bXfte2nv+sYaKcuGSpLkwCsHXjx4ZN/hQ5AoEUZhEgaEPa/se3zP00dOHFlcnDc+L8IZSya93ud/8FP/5It/8PqrrxHW9jETApGQApVAogDx9Vdf/7/+3h/+w1/8jb37nj9w5BCpjmZtnDJB0X/45teOXziLiiR3s0JUoP7+r//2h+581769ew3IxiKa9d69e7/yna8fPnWCRVAzpLrXHzz81JNP7X52y9ISS2pMeES0aP2WG2785Z/8OckyQEFF5afvA9Xmj7WyGb6Wg/f4bbRT2N+qHTlllmA7X+K6nicGZMtXbK6CiNd0wzKGjE+rnqE21+xVL/yfJF+RaLooXxU/xe6PVrO5qhtuMzhy0a1MIzvx6C81MrMtygZYLhBV0fFxUwAkRUQ5SIijp19FtIWoxGL0rUbM2VDFKK2VBEjC/4+eaGui9h56ZfvuXbfedFMnSUz4rxHWeutpmpkNKFHq7Pmz333i0XPrazLXdQ3G+RUwINXJwAqAqVAbrAERO53OG2+46dd/9nNbX3cFkVKkxAI6AgCKqJN0ukRbO/OXLy1ef+XVb7zx5isuu2zlwoU9L76Qad1NEtP30FHJ2XPndj7z9KN7di+vryOhoFVwIAHN+isP3fvWm29dnF9cunzr6saGssJ4cOH08U+8670f+Wff82/v/8Y9D9x38PDhXq/HzILYnZ+/8brrfuh7P/7LP/qZN1x9zbPPPnnyzElFxJwZ18O5+YUnnn/2qw/fD92EtSU+IaKk/OlP/sivffYX9j73bD/tq07HnAqHDh761gPf3bX7aVAK2IbNLHLs9JlvPPzAXW+747rrrjl45BiCAgFUuL668uPf9wMP7Xx8+84d2J2TIZlxO7VLtNGaQN4TW5ZZrp1sMhuQYVRXb4DXhltZgjm0pzVgMnZaV4I68opWSS9b8iyt2tgmlMMUTq9fhk4y9F7Jd67yXRjwwbawUbTGEEPQKhPafAE1LYBA41DqcFIqemfY8wYgqqm1WNSyNFF9ZVAhBQKEpChRgIkJfhGTTsegHqRUZppZRJi12UkNEM5i+1ABjVmqEXsXRiMsBqgUqIQRCA0bGXM3NCTlmlgBUDQIAhImCWWaRYsmc79k6wDCGbAgIjBZQIhz4qaBdyFNs28+tv1j77/7ssWF9fUNShJCAFRJx1ilaaXwhX37dr7wvCRJAU0IARpFVWUk8YUQwJBeLJgraZYNUnGpkWZBVFu63Q+/5z2f2LK125knJFsTAjY9wUqpOdVRiCSQ6n5vY33l3Kmzp45q5rmk00k6Rk1BJaq30X/okcefO3j46b172IwUgnXi1BoIXj527N89cN/1V143t7Bw2dJla2vrZPWv+OTxI1u2bPmVH/6xX/7UTxw/eerUmdNrvd5cZ/7KKy6/7abXXza3sHr+7M6nnljdWE9UItadMpub33JiZfV//8t/vTrogwH6UIhIdHbHbW/6x7//B+dPnTy/fG6uozJkos75c+cee3znPfffpwnBUK3ANuZpnW1/5pn7tz/285/59NbFrRdWVwAVCgvLYHn1v/j8r/zGK//g+PlzmCTIxnPMJHAkwsgU9LK5NejqGRHnLAR3+giADNu7q8tUYpWAvJdICMD4SHMOMWG4/7iigniBQx6m5E7rdSqnFC5uu5aN8Gpg6WPnpoKhB6f3d4TEkAWKcSFEAR7VE83fu4jzrZE4Mf1H1RoAT7j1Nz/FNuYBOCMUDrkpxBjh5Gd7ltRFOr4L/MgkoglHXogUqUQppVRija8VkcproVKi4YM4o10EthA+AZNdPOYcRrdJRMcDA4jW9E8rIqUSAM3MnaTD2hr5FjBaPZ4sCJAkz+x7YffeF77vAx/q9/rBPoBASP31jYd3Pn7ywjncsiSsRwpNTA1ABAhRKVqYnzeMo9Vz55iBtdFHE0CjzqyQaC6ZU4QIYPTTiChJkm7SUdhRigCxk3ROnz5930MP7z12+Ds7tg+EkRGV8iezkUi6f8f2W2+46bOf+NGu0ldsu2xlfWWQMYAoRRsbawdffinpzC0sLNx+401EJIhZv3/2yKEjvQ1mYeZupwOAmWaFnWuuv2FZp//zn/4v+48dQlT59sDMi8ncl37v7125uOX5Pc9hRwlIAmrQ6z3/wp6v3Put1cGGscz0JKSAMz6/vPzvvvWNO9/61jvfdsdaf0Mzm00jzfRVS9t+83O/+Ef/2z/PjPdouClHAXocuhVcMpi7fwC1q9P59fDpY+ZVPFlmhs0kLmJFaNDjrv2h6WxebtO0/XV5jDkhDlhcpsSjBn9YW9CcEcVRQYY8NjuqNZPD8z5lhPYOzBK9Tv91RCRFSqlutwtg2kwpSRLDPQ/1HwiZhcCAyMiSe24BWcIMYgIuSvPBf3suIOXFXKdo5loBOklHCWWkEtWd6xrBNdMEAM5yC42kmsTwIsIzKxce2PX499717sXFxV6/b95kbmQuUfv27Xv02d08l4CwsC47rCVeqwoQkWKd2cMbAYQTSgCwm3TmFuYX5ucVKWadKZVqnWUpkgm+CIE6SQcISSkxaCwSkRAREXU63fnOQrc7t7G+vnfvvudefPGFIwf/6sF7l9fXgPKjDoBcgzmLAs5Y/9//8S+XFrd89uOf1Msrl12xdb2ver2eDUVJWOvlCxeWV5ZFGAkSJNOYgImgRmNRs7jtsltveeMLhw/9wb/4Zzv3PgdJAlqATKMzSqp/8xc+//H3vX//3n0sjEQiWiEePHDgG/ffu//YYVIKTWUm5OYx896DB778ta9efdVV119z3cFjR5AQRJBoY23jo+/9wGd+8Ef+8htfw0SJ1tU5n5u1lXYHMz83yzaqYMu4upe2qyPsV/VZQEPi6Ak27jEQf1OrCsq1RaqCRcbPEi+Iisd8q3iKiPVRKALBZCIsDzCei9W991Iuwrc0DivGWuJAeMB4HfEuJ3YOMl+eKDU3N2cI3ZrSjko401Vo3u9Bz4MgRPG0nkzGqIrfxPKdcenJCgBgt9NJMGHNmvXC3MJGf93SEmG4oBWaaaro4d279hzc/763vXMwGGiwKiAJkIg8/vSTB8+cMsa/Qx8aay2WI8IsmRbudjoLycLl27bNLywgoYn60yyjtGdddO3FMjMrpUzvvymIJCrpdroLC/OdzhyncPTY8ZOnTp6+cP7B3U/d89B31we9+hRWjK3jgAd/9q/+fLCx/lPf/0MXjqwsLS0sLS5mOkvTjFkDikpIAJASIEQhRQkgJEQ0R/NJ54orr+xs3fa1Bx740p/9yUuH94NSkGY5iMb93kfe96Hf+uznTxw53Et7REBKJZQcPnj44Scef+SpndhNQCSmjSYklLH+9uPbb7z+2s/+2GeuvOzyMxfOK6VIUIP0VtZ++ad+7vkX9z77yovle8Rc1dWbSC6+mtXWfxER+IANuBk71uyMFxNECiwoq2md9/WV/KiiPhF67mDZ1iFHHS02Z88ljcXfHYXZBETFlfjXVrPEfAfd/OArbka8+egYuN49ioEFGCEwi/fx/SL6xkAcWDxXIw8TrEsPPfIABRdr9OHJehFzDBRD68UqknOH3e4CIkhCJGtr6/Pzc4oUILCWtN/vdLsiiIKMjAqQEzH+wwZe1IgIrE07lcqTMUAL1YIRfUIQREBQSFaxMti1TV4BkqVZL51bXNCkUQNnjMhJRwEwIJn6h/MSxTyECDMtBEWHzp35l//xP9x+65vnuvPr/Q1ASJDmFjoHDx9+/IVnByiACJoFLXkBExJT1xHtnjsAMJByvroiwFoYES/btm2+O4eIxIZWxMhMiIlpY0ZAJs3CkIFoUZkplQ7STGvpJB2iFc3c72fHzp3bvnvX1+791isH95vqiKWRmq9DP+pEFgQWFOmvbfwfX/6LJ194/j//1E/ceuW1hw8eWdqydMUVly/MzYORkAZAIkZUpBQREiQ4v7BlCeY6T+x/8c//+qv3PPCdtbVlRMCUhZ16q6TXXH3Vf/c7X0zXV8+dObO+sa6zbJBlG73ey/sPfv2hB3qcESWAFoCxJS27BkHrlAd6eW31y3/9tW1L2z730z+1tr62vtEnJBBgzuRC7/c+/4Uv/k9fOru6ikSFRYldWNr5WNh7rY2qpOofPDTK9Ph+Lgir11TOUQ0VlALzPSrfT+2ekHOg3ayWqsaBV7cLpmyxeQpmdg0YXUT7Ng7dj11dqhI0S0iGCKEWv+8/XjNx+ycXNRhb+op5CyKjKEBu1QdQ1EzKGpeTnn4ilwrvKDxjqc2YlIbBJYA02+usGXTT7qbTdP+hA7C80ltfTxKlOokIbwwGy70NIsWCru/PU2YW4yrBoCg/tFk8XR1Cmw24rkvGutKd9Ab9J/c8e/7UyVTrLM0QMVHJ1iuvpESBIDICazC6EdI4toiDLE3m56+++pqTR4+CbTiURCU7n3nm+UMHIUnsSrAk19pES5gRLD+1P+gfO3ny/KmTR04cAwZMCAEIEA3VFY2engAACWoBBNGSZYM0TQeDQdrvp6sbg5T1eto/fPzYsy/t2bf/5XMr5/Pnjm3sTjWjAAtv3/nEcy/uvfs97//gne/aNj8Pr+yfn5tbmuvOz83Nzc11uh1KkiTpmpr8Sj975uAr33nysV17nl1euQDMyBo1C9tzmIVB6x/52A9kK+vfeWq3iGxs9LTW/UH/6OlT337kgUMnj0PSCWBsBMgb2FxVNO33Tp09/ad/8S9PnTt96403iimsI5gheusdt7/7He/89sMPAtGQ2SkNB8BUZr1Mt7dos5KUWuXUoeVPCY+jos12OFwB5eJf7j+Bb7rRkEdL07dNBlDnMxlbz4by4Z2iHm7rV+QjN0DYBIlUYZM2oiWVDICEioibaqZE3ScH10bRZ4w+2tYI9eRDLXktRCqfjgwISImnGM4m8LpqfssSJVmasljT80x4oNPVLBXVFTAaioRkPMsYBEkUGzFUZCyZlOV8LfL/t1POvCw6Cd2EXre4paM6nDJbW2Dodrsnl89vaC0kkDe7mg9nqY4qEklXdRm//E/+5ANvvePUyZNCIiJL8wtnzpz5H//sj7+yczsnCWTa5hB+BpB4kZ0/MxWBwDzLNfNb5igREaN8gASG92MCRrM1A4giBUgJqZQHWZr1+htpP00zrbX0B+lAG1lPDQhApqMYMFFOeqjolLbos9F8NZxuZtBs8wSlAGF+fv7aa6657pqrr1ratlV1OqQWFhYWFxdUkvRSfXpl+dCpE/uPHT194VwGIrZJVVBnoG23OSnFWhPANVu3bevMkYLeRn8wGDBzmqa9NF3rbWCSGKv76vo18lAmS0LTB02IAFu3bEnmumQwQERjXbCaDta1dqbLBedNJAUAFAUA1trPJ92JjLvdIogKom+jgASMASpApf2kfbiJ1YJ2uZM2vIa6tS9ZgEaIcoB+yVvYfk65duX7jcdLrgX6jzX3Vd2NI3s7Yz6SE2YAs8blN5Nv64HkPlpdU97Asedzq8O+TRSAkXOQ5czyhdNp37hEgWarIZwQdrqYJ7a2fdo15nurs9RFb5Vf0RP9wfAOMICnsn56fO20GPuBPKlFwm6HVMJ+9l0fLYlCYHnvO+567zvuXDt3XimVSWZEJnY+/eSOl/ZIJ3HCPtWBLLqMyR80zSjQ6/UOnj5nJDfQNk8LElptLEAQo6xnlCCU4cqKZgAN2uzsCQCSUjkxSkrllBaxJZr+ZwFgLYT99f6Bl1858PLLQECCBJh0OoiQac60FtFAiPMLiIREAmxdS0XERzkAUMuJ46eODwZADKIBEG1Wp0gldQoyuTEbuq2HQYARlbqwvsbrq0BkU0BDNJibQ0rCTa1scW4wTp5VgI5TDv+xzTqV0de11GYADdcvwwYCm03E6r6rUps09cJcML28mGXIrlc6Veq4/0JmzprWD3ZzImg6kwLxdjtOLuvhUFVBaRF9e/kENr1SMw3ENzmOUBXZP0tddCNUMA0AQdhppAbRlq+5ZDRBRbikU5R3D9gJLjGt8Ly0ICgZFNiokOXVAAMSiYigGHUBADB9PbbjmXJ1FIPkEjIal4Lycee5YKCyqKK7KvQidzIVUg2sNbLGUt8yImSZGMNDUJxPf0JQthkKOj5nWXUZf/Fv/eSS4EZmTWu3LC4dOXbkrx689+jKeeh2kDUoMPA3+l6xnF+xALPTCyGj7kMCohIBtNbBYlGeYuWhLYEToCCbaNPY3hrsmMzWy0XSigqRFCMDEJryDqJhVwW7h6BptAYkoEzYAEGCWlATm1tgMObfmTneyHQ2dIxmkYBbqpxnxvl3aBLgjEUEFQELQiIIKMgICtHwzQwW5q0ExzYhIiEUsJZe5ua0m9W2a0SACA3jyEWv4q0Lt60YzUFxazkvFvqRstQEuAgRLSAB1EGUJmY+63yJCbbaEQNujLeWg/4kHyHI0fuAL0H1QaHLEqDkCOtfgwpBrFzHNw/IgrHy2T6msSXQ+bF9DMr4ixVRXZAVSWmfRAAAJSIAlEz9FJ0oRbAPkr2/y6bV+7HSoDpWqIL1/yS14NUYX1JsLgymhV5c47jVbCaEMmU7HicIExE3kNiG+nIaqh9bbxKDLIlpL89jgjD2Fx+ccWCI/eln3/fBj/z4x/7muXPnMtYM3FHJXKfzwPbtO1/ay8ptlrFyS6hdXxT7mIUKRTAStEQf8vPnnNYqtlzn2EDmKKQgqrWDS3alUVlbl0rMaFMiNntj3jxhNeeYHP9ZACOJnoBkuhQGohRUaTbOHF4rttirRXfNZGifoWGwT/pge0qUt98CTBMW0NbOCMl2TAlODVRvpwMx/U6hpk8cE35oaRTDIfwQ5YbomW56iUHrnC4dNkTWdZjakBqAJ+/hSLoUO5nzUp4v7+Od2CQjXdvQS6/sa1zCgYYVrnMFM6n26FbHp8yYtrG/BCwjcIhqzlmuYNnIIiCGZ46W6WxZ52JCWmsx5nYDQk/z0IofBMk7guXkYOwuckRb4pu+UsRsYGNAXz0tMBMkBOPEJEbw1F4VIRAhAigSEzoTSZq+6abX/+Pf+v1s0F/vrSECCWzbtmXfyy/d++QTZ3prRonTOSvUdEXEADNhIUROEjNcSBC4/AoAaBRz6cKGGm/3uKL+YY4pS3hEJEIhJciIJCBI9tDleM0pH2pCo4lJZl6zbcIuK9HrIkjEgmkGhNV9ySRSmCBqQmMEjIC20c+mqkJ5ycgwVfzuU2Rg24GvpTKqbLxoDO8RjSEn5Pz6pk09VOqW4avSH7HSIZTboox1ELiOjLLGsDj1gSKmJhrOT/G1k5GCmkFDo2jDXHXVeAzZ/0VtoBZl1MCESEBc3ZPRs8oI/lWKktn0ztKxmL+uMQrLxes8s8PNyARmW90I2r79nADHGuTGUxetHjCG8b+MGuW0jGPyR+R5jtliot33XPs0esia0bhHFDIWKAJay2Dwxtff+mf/4Eu3XX3t0eNHDRtyrtvppf17Hnlw19FXWCkoWgowdjEcuzrxsiaxJbr8/3zgr4q55ZGyIAAwSZ5oAIB1RTXaQwJiKJzU2OccXjujNxPCr6Z8o3N3VXiHRZ8W2vCcCY0JHOeQSc47lOLLBT0qc54vmSckTWlgnsRQRAt+VnF6PI1ulXxPmB5AicrZtMZDEKbdD5VXUmFJIuFRIZPdRSwDUGgk9lEwxJuCA1hHMayyNGDOFPKoJCgkjvUt5CJf8VJk9JwCA3wNrU+JibLFRq8y1EDZ6pBUehqqkIsoDzouSM0OORHAhp2W/Ji8SF2QoXD4q0mPRYMoKzIshSc4cH77YtBYNBUR9uOLXNebCK3EINreU0QgIAJOkYAELXPf9fFytaZeraAEK5qkuC+CmB6R6ROwzARRYi9DCJCNZ6L1KyYRRk2QuDO9k6iEti4tdefmhEEldO2VV3/yA3d/7pM/du3i0omjRxE0o3STucsu3/rXD3z36cMHT6+tAinIMsQEJO/5sHap4mvQQyQCFzZmeggEIGTh37wfwnK3Lfjj2qHLCLIZRcsWJ2JTzwURUFB4uRTyqP4zJUWgzQRWTBpRGfNbewiIAAGJX84oqKWExMW8UkVeEka4aAx3QQSoYGcBCYoQGaEmu/FjXgvK7EywHRps4sJSLGkPQiEEJQ5+s0UlVexWVuHZ2M2aGJl1KSMM8wDlgwNFBCn5mnVsHxHwy59S1NhQMJewLoXmw8IWzBe6qfG4ziQub81S5GGu+5XyQ9q2ROBouG5QDyjwegXMUmSM8boFlHXPMFzRnsGoBg/6E5NY5t+YsNm+aAodbcN5qRPg5lKpNs8wWJfNYR4h1AqdS2UQCj8c9zs5Kc0tP1c7Fmc+LQhACeKmCReKRaztcU0mB2EUAha3YKzRucgt11z/p//lf7t1foEZ5rrd1227YrE7d+H82eMXjhIhoJBSC0uLu557dv/ZM08c2s9EqMUgIG4j4IZMCxvScHRRh1JeyYzdNlqUB02FTtzh50QKI904MgRUFgBhcpk+uxoA5kGO2fRVnvUKFLpS2C7QlRg7y61MAm+BSl0QgJ7j26jZvK/3NeGcM8WLit94SKGug2eb02OqvH8I1rMpa4eD28pzVSkk4WTSFCf3yfAcwYQFFFryQGU6O4kSbAkLuG5YrgO9QLhaA2h/bMZ6BS4tUdbqFeKIVyjeKPmaQgIZiOknIJEMgNjK+7hkQ8Saa5lNTSxDplDxbAFPiXfoWvoPFl5OUT2iwFlJAWhEBSi27xUQFCYmy2QTMJn4Osve/8733HLVtctnz3S6XaX5/KkT50AUUqKQSKluZ35xfvfevecGg6/ueOTM6rJDOcR6vJpsEocIZfkMa1N9ERSrR+RPxQIrL8yFbN7jCUaKoQFB0XFio06UNvaEhG6syTiYGcjFfBp7+AqVQinJDQywBj13NE0wAThzWG8jW7wwB4yhP5GdP8Js5geajghbupd8Plu3SEzAZ/4U9aERQz7/t2p/1zIHY7BezjsqK97UHgASfz+4GkD9+g27+qsybRLH9Nss+rBG2EbpE4e9pyE84FJt1R4Ao2JGQzIAYW4tbjYabg5kaXz42jDtET9axHLnOcbgxfwtQ0Rb8z0iN+MchZEt488Bk47k8meIiAoQGAz6rwCF85VB9K4335H1016/1+9vJNTBhJIkUUnSnZtbWFzI9ODZF57bmOv8xYPffvKVF9E6a2gbhKPUhA4cxr1N91HaTKPGpaX5ZvNvs0USxh9DnWp+INqFeQZg831jvWu3XQ1SggjCe2n3cIqmQu8qJJd3lbw4EkA0vnKKiQvL209VVcqdkJ6Ku0y2OqSxk1Y2xQu42DTzSo3AjL42YASFZrplHa1xkyqu7quJ0Qo2HHisqO44P9V4JIsY6F973cJURlRMN0BOdiqqJRKmnV7+nBtpetfAgWcmlhNVz8MzUDr0fUqBhh5zjJVkrDnnqNHp9It4JQaoEbYHKW09+UhiVcvbjqXfdEMFBspCiMAioBymjMGV5PUAVwz0hqms6Of6DCwyWBRmpHKPrLma/4nBvgGRSMD5jyIWeDHA/Pz8XW+8PU0HCECCnY5aWJhfWtiytLQFlJw4c/rYmRNnIPvzb3/z3p2PZelABgPQGkQM8Fx4KpQ6Qh1uLhI0daK1ZrLFp1xFCb36lpsaBc7rnJU9Pe2ck46usioCQPZI8J6pnbfKbVUiaLugDbphRsOUxQNPM8ztPcFjp/ifCZRbXBnYyob7pguXNIAgFL1a4lqzUFCExJzTYuZKXlHSTpjWCeiryLbMZJhCgqgKcEqUJeegiFEEZ/A2aGrKAyDQ4yrwLrvlGTqN5wHORReTFNWzWDevj375jQpeP62E9hphzhRCZMwoHngYB5faIiXB0yyi+0CIwYrtGu8BrJw7EuVSOi61a38xo0XGeds9bkJg0cAMEHQC+6JLm4OCu0ghuBm8pHw5XU3XUUTqR6Xa/ci4SRiVFBFd/GAbqycTJ+pYbrhtIWC69eY333j9jXuffHzrXLebJIS8ODevkmQ17Z05e/7ohXMP7X3+L+//1v4zx3V/IL0+ZBlqAZlYPiq8rdppjn4XJRd3hOV4HIlaCEAJIIiQV/KRoBoRTn2pyUukkT8mpgjJAEDh+GOxGQYki+Cv0vbJugswenyIBTUTJgzM66y/prknuK2fR01zZ7wjUjiGDBVbv3G2BRlyGLWigWItm2Wq5ZHqCexF9M0IWuzmdWkuRd4pLQ0swjfEUgzI/Xoq8do06goczb1c8ZDBd0PDUgNyjQJzcJ3lT0M0m1qe4TnfgiE8bsorFm5z9DgkiEFxieCb2x/YOHmiIzDf7czNz23Ztg3m507115/c/9Iju5/af/TQIMtAMkgzyBjZ0M/zzi5p4NtZfrffbc7W1MDFyPmxTdDQgkRQjmEtJwfFmaWJl4XYz68hbQcRX9BHbTtg897Z/Knl8S55E5QhmGOFo7VlwSmoeFFIjmNUDoaWil72CKEqEVVKKXvzVG7KpP1AsCqWKU2HVJXhHsHoRdqi3JW9yC8X5VNwOiEmYnl/MSvahztG3f3sv3Jx197YahZwbEqkN1zrwCb0IKAph+EFBGQaOJHDcIdAcqJV4gk/KfDi76Y0CpvrB2H63BDAt4xOINaoIlAGgmr44A7Wa6SZ1i0GT3oa7AM2hBJPMteW7lX58Kgxb7BCdfbTtNH9co7KbCQrzHuq41xneyk+JRe9nIBMv1IHO6qDtNSZS0ARqU6XWOGA9dogXR/0AYBQJNPCGbIIM+ogK7WCVhEIyLst7Q+hfxikTRtTGDXU7eVuzjhqjWB9qOjI/z64XhWNkVi0hvXbJQAAKFBs3cYlIApL9Tmh7W4OZ5cUaqDDlkAu84JsOpGtwImoMLGo19GqHgC+kBl76k25y7eb20assHaNeBTJQBei/TYWED1r4KDw/WVO9CR+Hh7oIpC5u65da63CX9OdaCvd4VihmE4RhNuuc2hm+GGt3bLaRBC+QJCQKsiL0Y0Pc+Ij1QB7noonE+cewqKHb/TFJwQkEDHajfau3YSu1/0IdEva6I+Gyjl5kYdr9JciW63PCzJ/5+bIoupQ2qSoat/pHzBDq0n1Ez3mz+yNAxkFiKAxzLVQobEWFmZgjVxUb5pnYDB/CEHQn8OBOxVk5aWXk2gDRBSrOyPmcyMQg0JB8V6PH4pBdU3y7nfxGsIDfYtAodZ3yJAaTr3t+5L6CManEfvsmkBzvxIpV/VtggK1UU6yxCao4fb4fbbStIe4vxMUeJ8fC8dJzVgX6WNNAFS3QUu1v9f8EvtqN0V1fYT8CYbmSYEmqA3XR0URfL9xdKGY+D1PwJi/Z8qdwG2RviGyohKL+qeHwGEN/LdZpQcZC0+cMuB2cX8YgBmBg8WNztJHuGj/wNFlP2QqjQ8ySkvnGBmzwAjA+xgYeov7kja3ICH3COtDvOnKBZcMXvJs4JKgfU94l5GNflYXGt3rCnZTUhvRR7MBzPnRFaS7ffpjhB98XSCc2EuzygVuLu4JVcMG703aTT8dnJzedXJdFFYL6UzzMLOHQaWnFyM6S203UPdOavvtOTo9EubrdDTRMXBEyrVrRCsKi8CFuOcUF4Wf+eU2xa6ZONRKKmd4VhKOdXOdu80hFcyWAgjOObzAUmgxYU2QYlVr2sxAq5HqMeKxlO4YLmB+DDd1tEQiX0Ptq8b+LOVEqKJfH2E6lT8f2zHlJ9qVG2Cf3AHbbqASGZP2iEibw0AEnKjXeDUACRsAw+do9Qta+wFMKfqopsbU6A47i4NbomxqDEQhZys8JJdW79rFCaDQipEJc9gDabc8tiLPZkskNQqW6iuKTxiBVtyUmGNRVUmyasQeF6HInJ/VJGHvpKGabDschzxaCgJwXc4SZOrXSe6rwZONmZxiNGmLsjjDgxkt5MLliXCyWVyzj2ExtxHfcH0pCTSHTt484rvB5Bs3IoaGwJ5uT/1kqnOusQXDiskcccH/ZWgfyQ4vC6MtXnnXjDrYoB1ciKz890RdutDvnfW0XwCVG+sA261qKEVE9Dh+woee80nD5uK6iBNvOmQu/nWYLxb9lsNyWxruiDRKCgMgoj0Hpbyd2BALQQhREIEST+akRq22+mRtcF/NTcsYdICrBTISaEVXMSwnVSnLVp+jwNBRLHHbnkY55k4Qfy514F5wPVAXlecvWiKytbT0ppLhawqEU9G5XCGXdora3upGYkJdTOpleGx7KQrFNC7XSGwFgkPdfIrfuy+fwDjscIXQIqjyadZloRg584rJFznsqhkKyRq2GlZ6HYL4XdoGB204PzVHnhO0Zf9zjHQhA0hSjXmwVScAzxzQFJxxT0DLa469JxSNrB+rVtePF6HtIb8pgkvvJ99AUeI626PAx36AwtbtpZXns9hmvXJgXuHRF/JbVfcovFjpHmMlEiyxCgVHzrax+aCSGgBK4gfnxRiV4dnj1JL/kfsMZrLKMbqDuR509A8ALBoHht6bSAGE2c66Rl/K5tfdp3qPhwoGevDksK1LQUAyq8Ppmn+3caaQJVUbfX5piHORKESY6tHVyusRde8Kt6c+E/I0fLyagftdg9gWox1QNnk669PnLJUuLhh+buB3GwI/xca29slODUZpmgni4KbRRqPuSY1X5Pfvt76boRhtMthb4CqVu+y26locgnFLzZMqflfsumjaJbCW6VQ7ApMUZLj890qVqOaGStfA+X5o9bsqr0usJ7PQ/R9r/J1WAkeeoFBBqA3qK/Ybk2pom1t6Np5s3Hi6qsn3jk2R4+ThXzhRgVpguEjTaHc6TS6Qta24FJOAfDbKdCaEg/ja00hqYYTwgImPobic4yKmUeF/NDUVgUuPhp76XqQfrHGvazqyXqR+DCPtylNV9sd2z3QGU1f0pbGGsDlFDmoAvjuYOamqSL2vpBF+TV5Q4oiI1ZhQABmvJSZGbRYvAdpcwTU6odc4Vu7GHIKrBpMYgxpGkdVKQfc2QlqVGkAkMBjikkZA7JRkhk/E8CnURFs1zWLVGLw5Dm0C5KJjyNEmLJdKmhoDF5+PZhiZAdlgzex3KvodHk7HVBCAVFGYaX1II0vxvDjuSYtBhsSxgMbWikbOvUbYLCCfw7WaNlzg475bnPFdsPOX66L4QrPIS7bQ+W/n+XekoRdleOYRfpOK57jVDobKGqyu5SEbN3sXXLuOhteufExfMB7UmmZDobImqF+b8ec8uI2jTGYP6hkE9XWC9mPe6mAr3hOINbfuA8B8EFX9UTNDXK+qm++WoprWN0Q3dbiUf/DV3RlQzobFnLL2vgo3q+jcanHvNV4LLX9ok9PR2WZSWDfhZXPW76tpHk4v9m5XSd2U2VUEWMGDTqpzwkFMSWz3L53qhe7weIo9bUEPZqNFHqJ1Ob7GIWY3DppZ+bvjQJW4zwKgsDn8u1RWvRfVBod+RPOVRor6p7ZCfBfiHE/H4npszmdMWsS1+I/QdYnR7VxkM0Z+SEYlXHPYVOawCJSUcKK4/6QaefEuYsHh2UBzlIo4jqZNiGtPAtm1H4G44n+r75XxKRVS030S6UeZwU/SGA5jNBu6mCHv7Oi3nnZNqE09yw190sfatInMKgVDmFaoKCUmvUv8JTelxZYZW9O9W3IkxAN6lMaI6TXyI/EnFjCaLqnwH0XkNTHuQ7ez/C1TQTJw2HeVN/YEAcUGiYiiRNg5B0moxUFQtHAGDBN3Yuefq2Ln/9B0O4L9BXtOndFnYeREwTdKTQxbwRbdHSrvjgwN3VoACgggO/ukIQ/W4s7VhxqYwnPuxUE1hi1OO8+szbosasTCdZ1uT03EWhF6swGpKG44ngNWmK1G+Jt+jrRSMIxUFBit8Bxk+Vy1HQDB4ySIukJ6/rFYlefz7ws9w0XLfarpLfDipKCa4msKtTowCnE9h/+GdQUhx8TTgIGWvRdpBi1XhKrQC6qxSyQQEGSBRkf1POdQ4KTEAAoD2cpBWxN8VOdeC8crb+Uq29hsivZYrM2YL6755JLCD3pSYwje2DbsjRiv7hR9SL4CaDB/crkwFH9MjEaZlIbL7MKCtnsj6MXR3jAory3eafEi+wwiI/yvudpBFd9LraZQpdMoERCZVo/cJQZ7xjOGkaGMeIny0rhJNVOIpj7i3py7o6YpOU3ZmWmPoXe0hPsOT/1J8dSyyYZDa6TXJ7+byQ0fgrxykrB5JDVRqKm0lBdRSaS/vLeUajM8zhhG5ljB/Q8gIF/izoRvUmCOIUp7Cf145x7H1fsmR+K87yq5Jdcg0Q6xHalfveoiYEkhAqXXpT3LaMwRGI5cByNQWT4mTm/Dyq5+i6lSuIg4AyH3nkjlaaQ2BeHWiq2tRyaixdTycxy7DLG+BpNb7FW58JgnvDHWf80M4fE8e9uuFOdbKHFXgObYvw3SLRX34OC7cDozf5OimkD5ql0fiW3UoLY7MY5wjiaAgqLAiude9AxgahdQXy0IvDfbDqgVjRgeEQii7SGd1q1IfZyBehZDNzw6LvSEZ/p11LL8N72JNfrcqJt5UdOuQvMZp7dcpChfTq0HLmJCVh6fiMTCxDnidHKjKcarMo1BK70nhM4KoMZ39OPYZUgkcGza/VvNgAQ0CGiza/musEGnWfVaRCrTwuO0NmLQsZ5h9gYuhjPWn5MExDn6GciAIyOgtdNkBAG7KVNxNnCovWU1UKxEvbtTMi+gWDEswfxQsLgessqzV4FEwPi1CoD2mBtRuMZpyOgYTzn0miBEAGYkVz8oQa+U/63E3PD+01iNN/ZJ1KX2XqKKnoYSulIGV2NV5orqZJiABlo3Sf4EMdBsAQhVboTNsafyWaGQWGce291dD4Igm5ws6Ffwn7qv4YMJgKnhSKCuSkXzo9/TIOL5V5f7SzBmJh13uPMjULLXXO3e9yL6ElddwHPl9nn99c8xfuB5+kVFT0ylv6SYJ3b+C4uHcdftfApypNuv80HVlY8BEIWsFlPbjZitIUGDd6vX5YvM9TGcuxUvwIrcWQm6EWNDYZmd2jiOgELbZOdKU1htgGfXkxGZoGL2EDFfQIJDoCm/XhKuNVNf0cVlEzapgW6eYvVMYaJcA7dSEkBfwQGHY3lNUULwG/5/t5m4E/Cv/UOlMEmPzOZpx0bilcvNbCkXo0QYicbklowYCQoDoP2uqCJPI6kEy829I1QXpB5v3bRpPi2iGobKoCNh361rG625VQJe74KMNDNxQkro2KWlwiim9qKDydZkIjf0Psd55pHicBKy4DcRUZgExaYmNLZO5yf2OTjt63S7f9WTQEbksFefntX4jsSVIqZHVNpriUCEeU0THBKIpdxuqszCZr2XWrdY93p+INf0sftzSaqEPL8GUObtxJy86ruvueE9+evDCTMim7FQWzy+QuYkNg4xHLXxuzA6rXJx14mnE06/cB3MJcfUMpjK0NWEdfwo38s3yBXi4xPZqQqbT/M5+Y7EwWeitOwEfhXmAcjO6rIQuSvnATKVm0XnWGJWwqhI6ATT2lLlhmsYYtVUcRLBFR/vAUKZehdpW47/0NHMn7Vv1I6NvzH6OMjFXCAFTDGh+pDE7qtdBN1yHDA3r+aG8D3nfo64PnCSqD8yZ8ZwosuTx8BQRGaw8mO4fNMxWSfTZLWAxHEwanQ9PXN24zBZ0Ndzum3kTGPHaZVAw6RVfF1xaPV1gWzbEIt93WkEyfAo3u8mrXNbsALw6HvkNlHFig0QGbmC0zmSOaAUbsPRyYo8/GHX9EwGj993sPJ15NFPsEEKJ6zhPsBo3IkQGQF1mzyjhRdxEJwhALDW8UDNotICDW7DFQ4MOg67IPhxPbYgEZV8g0v34vsnt4etAp2fOu48S2OMjI3vUXFUalQY0OuliN+XIEqcvRNo9AclthqNIClleGLFQP01WDPfrE9v49rPdX4som0FfxhHfHaRZy1Uv+1KUJf3dNXKnh9oT42Isx6iMCujAGU+X0n0elA8J+c2Gkrmn1jaewJLFFktFPubIsC20WFIL5M4gAUAQjIDznsEK28ZAwgAtrjHTVT9b/NV0+QpTSeVHvpMx08zLrWbndFjn7mej9Bo66hFBhlRCZ3qSgl4HmL4EZNr/wzN+Vo/CHEdjhH+uSARh/F4HJebYD+MGMJUFEjq7XUdlxXiLsHY0iiuvV6Qi7x4JNHYkEFf87p4GUwFrxxT0ShwTDUZui4sw8arB7SoJdSrBnr0TZGWuKpDq0uRWvQ9cf3RNkU5z6sIhjS/1Hgn1GYDbV6vzrERBIeKhrWZMMrHqx6NGuEG3zWVhqxWc7L8urUqkDIQVDPynt5fk6Nv8ToZp0lpf3M2eRhyJeV8qE2rSsGZjC4Kz6TafFZCpHXWiljSun+rXQZQN4HYHQ9NJktjTKNYWmGJ4TSC7eokeUCh885j/X50rDar0WJoyj+JUdWrR6PFcO5skv2fhNalhLn5UCqap7a62cMT69OZRU0llCGxZVG8RCQbZWjHiT9CWmuZLD+r7rFJ9fx3g1NgdpZnbHFVAggdoas4IPpgs2H+StlnuK5+7UEwYSqXx1lowTBkEUPLj/mLNqecZdaB44NLSaOfA137supI/ssBnxqNQKk1g82/oxAsCqe9Hh7fFT7DbD2dvOcVkB+b3ZFcT6xAyIBiDQgCnOvmV+N39vsSKnF6LN6neGRd1ZAx7JqSN2z06k1uYRn9ZT67j9p7vsd2yYP44tBZcc0ytO+h4ltbzE1drA7/qmoCJqmzrWUMJlVJ1sb4b7ObXACECJFWoFDbuUYXqIKPhOkU2oXV8CxcPUl5tEJ/l/XqEELxZKLOYKf6LNibz8jgNHbsnMyfi4Sxv/lSCyp6Ok5AKLlVdItsyb6uAZ1iD4vzUja1Coayvn+EDYWBzpU/klgn1V18pgTXiYU2kbfnmLnnu5oP2f0p70hIhkX904wLZgDFThH3nNbniJejTEk/x2vQG13pZLyEfagsBMezV+QR7rhWM6fu8K5cwPAHIRMPOzVHsTjddZITSMZYLePoXI194XXcf1+kgWM56UX7Gae4YJvysOywdnHySazxLMFy9NA0NzCnRwNyIhUGrnmFfIW5UdVXKtodI0zc5kSmGemre2dEMy+KmpVa5zxF8kZ14rKXgCCS2OhFsCbLKb5mvB0anGfWRJ9Ww0GGIemEi7jLdkcMEmhnTnL8VDd6xKTpuCp8pPNaURMsYH8LPFZPVVumcVFN5HLhJ9EY/6Ic/C09a56xVHKIyxcugWVGXJ6V+twkVMN7AqqrrPUd1VZoqut91L0l+DDxIneCGEnBqJZOgiUFPVjk11xVfKZJ/Vxyt0agWNjPmWpPfdEg9WvV87Qcr9VQmlPg6eOek0b3UrpKGbuL1YA/hhqEU9H7NpUrHx+YTVw1UvAuU/m+xjvB0nsklMkdNqtqF3+pXxgrr3tWoFDbdTWbLmu/XUVaTOeSVo+MsGYn6Zitw+vRB/q8eTtR2DvqVjKtCL3uDJvBASwtbHMiEzXcdkwfkkgs2eHgdw0cj5xYdZfKOeyr2rdpNw/4v7baKSCIhW67MCIAIpquUU9nw9fd9l/3vIUjXqlSQqLJjwXQC9kZE0tWqufg204Is3IEBRgRxTj3CiCoXCDAQYj1GpPISCSCYa93OZKq7GWx2Wbzs8rWnz+W0oRsoRiKEksAYvVpCfRtigkkwnbYharcdvHAAR9nx1w9qPiqeJyOVMJJMYiahQDZ9DC63l10POg2h4F7LsjFACAAIGEioqVQcMqtob1HiZ5Oka9NH3T5lutDVe+52sszD5W82hsAGMEr/8nm/6k93R6//yi/BqtTH2msM9UU2x0N2muTzHV70K5NMbNaxHHSUTxev7l4KlX1BMSWFPIas31Gnt59xDzdL4dIXlmxFQVEhYAuHufKXCUAQg/iCC0EOZq1h5Pe4vsi2uqb2VYCv48h3qWItfaaFP/e/BAVFPu9qpwfQCj46EqYVQtGo4LE1tDF3/mlhH8QOHc9oQRm8oNFwSNQVpEa3Hr6mJoEDiKjff7UahWvcs/e+rC9pO4mrZDe6Xhs1TQ6Svse7EIYolRic8Q7LOclEUVMbh1ZzxqoHnbXNhnFZrgDagWQxlib7AxxMTZjJqzNiKc+JDUNQ1JMORx975p+XaTNd0q8X9eP6Ny+L9Y6SCZfWclEcEdwpsVPvMqTwyZGcMvLaGZbT+4KAC5SY0FSeeNllekk1d8lbIj4JKp5wlKrStQMMVbj/fZaQLXPMR6lhvIz2ra/IYdaKB6lxH5OsV06Zs6kRysiAYJIVoxkVVC37cEcTBXmtJJNUmlBVpn+Nfy3cZFubMxjIp+wefXVIHqtbTURT9tySlFdkXHm9hkm1yzYXMZEo/3mi607adwMb6eMZKFRcbWl8tyodT/2cqn4PGGRvKsq3HuGzCvChrtLYPN+sF7jRcb+xNp1PyN8doyIAMY3jL5Uf3K0imMQuXlFzSYDiGJG4kGoOM17xMaYrm4TFIEiRafR705G+K3xZAzqc4/KAT1GRoJDPjO4hrGYTsVEE68Xn9wBmjfxwOiOWpPTxsb1e0CubJJQrvFgNfObSA42AUaXqwX6GNLCONviUwgljMyFCL6zqCtQFLCXf/rp6MFg8EGrO1TSvvDXPgAKg1LAuqoNggDAmUkMWs4FRs+HgF11vkAOKm0zxkrH4LZMgExEwlp8XrbY+kfxu6bMItrO2MIJHdsuYKlMXMSmyFGa4oJINNFsmC6VNhb2pmyl+1owa1hrhk1OSjEAgeGYkw3zy9uUNjmw9/HsZlSta1Ktp33N2BauAFY5PRp/KFd7EACjXw8AoCyEbJhgwzuWfZyCrWdFEPmNFhBVn11NL7Gdcmi7KwRcXcTLq4qKiJQyU88LwUN1nEeCBkBgFEE0ZCa/aK/JU31Aq2KLJRlUDItkthgg/iEj3o4hDAhoi1IkYJMGlMY8prz/ClrPc3BiYxKbVOSnjcXAex1U/v4GQCLa5AdGK8xpcEkprzVitIH6aT5uORXT6rCNeHb6v2u+nQUvQgYg0z51W5zoM5eCqRiwOJUkqnkTh6gY/P8/tmbDbGcDDiPYRQ/Cein/fA6UxjsULBvxmslvxsFgT0B5FTxWa59C4ZBiu7WJQd+ZHdfQx02GST1KA3Dn15YieHdeZCwEySYZcnfvEcPLos80f4UnnOfgdcVOYS9sxebS1WuQoQfAMLyvDi+Os+bRClMXoggyJUYzIrHEppu0ZitWOgyqvcpCXAtBhDeMgCLi0EmJn8bVzR+nYG9a/pw2mjk4c/OHkVBma//FRfxmR5KHd03XzSgc8RrGvDursAS5r1y74EyGvjLRTAjUkzw1XOHS7m8ZbqiHBlUiHNbaqLz7A5AiAGAdrprYhl/r6NBiUwy5PS00WeOxf85Va9Ng2CZ7lvL1mxonlnfI6h7bMIeHB7K1jWBVJzIDAVU5D5sV803nG3HiN0wJlUZBMNrUgqJ1occi0QPDRUD+Mgrsy/8TywtKXRNugkjtwo7Vk2rDqiDyagWbtNu6PZ77q09qSAoxA8TRbOwqkKBFacSv89cfpTJ80IONTKo7hp8VWOosg+Ck20rlmj2nzEL7nuNw0IjzvLKbj33hfnZC8cTLH08sDEIQbrkeUQiRRYtgOa4nBIRatYqwSzAfO5/larU7bDe1ZyVYQeKqRbOALVunIlmpVUil45eABQgkEyDKKdXoOgaddHcpA4jkOgVmalc+IoroAEXwPGaryj/+HfmcYu/zS2czRDhzRR1FRY99M2dt72hdC3cLNzQKfzVnqDMOzwIbPtWLTC07qLS/E3uOw9VlSaXaP2OuPwOCDOwwVl9rvjyraxCRhigsn6uls6T9vfvOxuNsspE5ENMpqhtzm3lXfW5NpKLFtPs0hMBCTc/d+kUXLlQIifUCafDAaICn8l4TLiBBf6ZYmT9L1M+KsKFZFKG6JYu3z+jC3UzabO4ccntcTcj0ww+ZG0GfTeJdj4jRgGId1AMoHsWPGU+zwBAIaOrEiosXJU3pJkbsOm6jdWM3cYxFPTLCd0F5Ybx6f6SNiHi5v8SNeL6rvYbFP2torMMiRKlNYgIMYMK1EkupKmzaVpOgaOJhV+EHiBnOlMoRY+4NNlyTxrU1dibRfm8RCUympoWExH/MMQVc/ULCIsaBCNNZSnjWiDcc4cNav9bRENvYSPpBAsVRwmqk39g9UPjoxgTCKtifi0axBVZYl3rXofM2jhs+Pjwq+l95hUtMHgZFxBQ866lUcfIkAP1sDNrmGWEhN+5UFeQBrVfvkO+VVmYXmwxHxr4Xys8ajYQPAigTrY/qZBDBu22E7gGYPsYdKOa3WL8ldU+xM8TP73O3LwiVoMY5UF18hojuUu1f/E6Xqqd0Pa8fRpvDlXliN1ifLTndGUJWDXS2TJRLNxSdpNpeG9FIDN9s7APAmg3dN40pZQ+munARNNyBZYo6ZDG1qIrUV7tAXvIueaP5HvFAfs1lAQFw0Wbe+lG+kTixQhoUFWB33zLMLaBh/8gFaiaaHj6gSiX0hZz+hbjm4zGfu/v8Qv4Ex0sisVnPp0VWhyCS31QAKEjD1oXjGaUg3HpNHqsWuuRg9L7zs73Q/vaV6ppvqeqBOWRAaYZnhaBhi2MxIzFXrSnXAJCLaJSDKIYhcJYnEcFQXpxDH1RBQWQBBkh8u5nCQxharBBvcghQ0S1CU9rlanwOvK8OseZJnpSvEW+yzCpXiiX6XRE9KP9E9C7YKlHVML6b52T7Mw5zuwh3wLNTaYUZanai5/cSYPqB1wVU7hGrqkQagNzaz9/nnjWj+y6pVb5iyeuZiGi1yIpnwvlwY4AiKGFpj4+7+ypn9sjxNr3cALg0t4PXq/PfD8iqP7rA+hn8Ogp5o6pytM1pWBUjAEUFcZjmRq4xhSWx3WK0YeTaWy0EJFMKj18VP54OSX3aE+oIDfkwGRIpmHeUdvmxQUup82ee2jEQ369n08ZsD2NyrUMT7InV6Tt7zfaLVGaQWL/oNM6V4gPZ03LwghVR1UM0gC+jyPXk6Zg9SIbZM0z4+S3eM+JNWMEiDGRRZMiDrX9FKsM++U9ijhpCLAcsdd2DM9MiH8UZ2N8sCMauGVRx/xoMMaZ3xC41tqulWl2wPautvZFHXK0yPRa/BqH45yC7qkah4Biaeo2VJ2PRBym+fqFEAvLKlCzXLRBr8F9qC5NJs4fwiBWXcXk+XjZBNGkO0dgcFKuOEKCv05U3wRqEXSacw6GenrS8Tvd+z8+D4+sUkYS5NqSrcOFGMjhp2HArI2m6ml0e1KDt03JO1jgn1rHURv2uZFig8drDTltweLEa21QntLWLMK6UmxcMWrs7QIXTPIuR3RZfde/TE+qN1K6jlpoww9pUZmLFflF/uD08MsXwS3z5Tig6e61GTat63mzWgcx2R8I2ypptuP8Sf0xTel6z8J9AuOXa6MTyEHzEmhtuPoVyHYy4faCvu1L5fNdboEvvma6Zs9D46WRVw88PiF0lgAwhv+xvn9M0MZhYOJZpjHgKRcOSaL+TluLzoda4llq8bqoahreHRS+CUNH64i22NjFL3t8v7TYgWwvD8qlcWL3gEL5/8Bz9qNziv+SyIq7TfB/98JXoIrfux7ZbQkXjViRftxIbDonx4lCjXQN1kJrxgNMoCEjmACn6YJx7s31+AmI9NsR480rtZ1bOQyszCkEeUht1+XtLhcPjz9sis0cRFgtzSVBPivSRYNDzX/SH+XUOqVEBqFk7gZ8K1zCL0NlLYKDbFjxfoeGObN572mgBvabJFBfjx7cn39wsi+Kx9JR0Og39JtcdEKy753FShpaQfl0PxPBdY9hFMM5qNUgLH4X29MHNTqYxrJnZojGUBOBQSMZPk7F4uDO5y9AhboTrRAEyJySXjXcuOsLRalGPKQZXjXxN9FrLu7A4sg5OzmGfP4vpXBv1S9uu4MjCYy5vNGN5EghUXcNqRibeHzBsBflOZDYn8Ho4IlusF++0RsNFCmIgV3tEhmx2Egn+vEBopPlZrRm0j4K5sRoRHKqW8zPJosX455eS5qFzoHV2PvpKb9bPMbu/lE41nOjUDdKcYlWO/KsFc7+OBVR1ImlWlJJYwBGNPKpj3q4boKzIUH0K7Sum7Q+AGZ1dU6ocvVrqEbaDEZvGAGNxBs4yeJAWABEDEhZtuKNfj+9Th+WwfKTu/PqphBM8FikBdJfMT0NuUfDf+VKe8vUPzC8nTBT+z2DE40e/N9VaEAEjmkWNv8AyjXtqvn5qv9wShYbLLoDsa9EgCxteLwJI4Rcq4HGNPR0MQsj1OCV/3q4z3zkEV2AHrGh2YyhsVCwOLhqmtI1hxWU6kX48z+M9xFU5On3z62QcEr9jEQ4yIAEy+SwgIHGKQGjYwNZDtcCmwZOCQkYUg5+6VFpyRa2gdhL6iFbdkqkyic23kJuZUqgSQqzZCo3XKHrxLhWz2nZBS02jABSP2XxkQCcJ7xmAKFdANL1lTKhqMRY3VZBRkAmRS8xUL/w2ZD1C9DEoYbFCVFiJ6KUmoo/jR9EUuzU2VIfP1vkT+LeFYnV1ALHw1A3Z9IaWwK0bkdrgxeTWoISjEq0J2bDGWviKpQ8IAAt5n5FfikDtXAqmGeULGcXrvQiap6iyHZfzABBvPhdnqhcPFP3A5j99r3LfDa3idTGeZ0NF0tzvIo6qpdneGRHnPiJxmBdbWpZSEkoRYEP05OF7sXNn+gGs6Yer4bzjkJy7ZQdyvvtPTz/HK3L6/Oh6bFpwJCZn3WPixohmE/K10qId7XtNVyc3NjNisbdRmzGyVV9mQJpSx9zmqjlgND+UGTQBtJrPrd/s8OGiiI3tNvrmqJyHX+RUEk3vtB9/nEfMDOp/V0UOcppak0uSA055mb0UDRlFSS8DqFyoPbXaot4Rj4ERnDzJRDqGTzAh/9KP/Ut5WoE8Nm+RwiMxip2qn+SRmmF3tHUcDSMOwwApqv+lER72ccNxSQplLaa3upgr7e1sxShHm9j1WGoRrCDGdZagJvaP1C2a/BVaaS6NeheRGg9E8d/Is/NVvGQTa5LWOy9PW1shHTiljta6ekl1BXnfOMKXttP1Gu1f24xJnT/w5P1w5luS5jMqb9gemgHU66pPQJ6opEhim79tJIaTZAA4IdLYqGNuzzgaGkjKcPH/EliDo0UNLaKtoJkFJ4BeA1mCkX4fA1sKaY7ACaTFOXRJ97HgyO+SeOA1jStpHKmRo/Uo/10a/CrbSqEID8HlC+mhNnGEjL/G252HNZ9Arb93M2Yw4q3XGs5eg7Y4GuYpoqCnQQ8RFlD1yDKYsmWAVSaTr6PtYiHyLDYxdm5bD1XDI0b394K828yOKNWVJfa6H21RnP/u1xIEk2HZDIaqWDVqlxidKGIzEsqLsxi5U5+zDCp+v9acVQyh2DLsiQkVF0QIFZZhQn2YSbY7Uyuq08RvY1zeztw8+r2T0XQmAjK9SyZweDT7LKzm2L/6OdIQ1UZZT1GqaMS7ouGIaBrmkbONnAUhdc/X1+OSsgELR57+qH4J0kJ6xPdIr7JuipKYL5Ds6gqogk0HTSgdXE+ttpXfjhN4/3r7D8nwMW9R42lFA50MH/eKmVMMjoqT0hamZQx2x+btCWPgtiUPjVxSBSe5iOFDHRzS+JqW1b+YP+ThTDNXzK0J2toibtOPRLGNilbTupgm1j8u4mRvBGN7Lo14hlZGHCUCnwRH5nQeSSLTfroYKIo43R6SlphaLTRR9/ca4uW0lxADzD4ha9DoR5dFyQRoowjm685rzGKQYbHnNCzODXFq8w8UuahnWIU34oiAMuanhSOIrbVipn1b/veOLK3T+tHFYkehi/AYSYJcRHIMg8Kjkqta8bbewIYK0uRJFwEsfK1cT/VWpkQLTtqE3rURSkuevqUBzArSwmnEKR6DcaYhQ+sZHEAEasqDhVKfAfk+t2OlZZuxHF9DucA0KeF1dSld82VySQ9Lg9JDW5uBGU0UqYFzZVhegq0/v7RvzOpJJWT9zMm1w7HjGKFTtmMpaAWl/h6CQD4q9wwIjk4AFYF8Id7J1iYwkhpBtxyqakgum16P+S0EWH9QkyZ3d1AXnhiHeBEG5GbdoYi/kq9I57+iPG8AoaHwWljP4KK6JI5ZKOjUy42KD6IIgBaj4TO2+YyPP7YP2SQ3zzE9H+HvGowVWwcTs97fvFZjGT4OIUtdpAg4fLwYh3GKwnAbwesJoHKnvUglqBGKDJBQFY+2q8mUa3ySkSIIGehc+BNAO/pvYayEaMzIagS9i32m6lchHk8/kK0WxpBcwVjhTdYxbSqaP+iHuq4TmAopA6lmRRXVJnPlhACIQkIBLu/qdoX2mr2vqDPBSNhXjSyEo9AzjC0F4Ubbv8SLkJdN90yfscbIq3x0Rh2cUX1rC6d7RCbTwSY2UKDKdn5pUXxk9EGc3nyTTZ5jlokXXD3PYuW0oUZ7MwfrM9qxs4G6sZ2gDoet941qGJsHE2N4LLeAgGw3wPCrM52+jskxhCFrGetx7bppKVrEomkcZZMaHVhsofYjwhelg78a0YxyX3gxQXOvR0QMZur3cJn5Wa1JyNAaxrRIk1P7/FKHZ/zTNvFBBL0F7nxCCZ2nfFOUmvUyKq9f/CJk0H9DzrSyXdwA8TkvtY5v0nLtOOq596+TTyUWxwsaabZg6NlQ88lQX2PgciU1GSOsMZgBEHrywtMKdS9aWCcj+9BesqEnThLIT+/eC5/edtFK3kFqFIMv7nRoPV/HpfEM0XZvrxgzC2+AHGJpydNp7Fwdez22ln3m+v3HteCPVTd2xlOzmYtNk6a+x0gIRCZ56JX2p1uuBUfdcQiXLvNVEUHI4lOep6XP//XVQF3qb0sHJT3xyeP9hs06ql0eMBYk7vjYqvZALTTxw2zZQSABf4vY6d6McW4GmuYMIGgxWfKIyQVXOvTPomKU6nTJqztaoPaDRQZqKkZYt+CpVt0sGp6ZSL/ClYbS9Q/Vrpkk6h+1z8D34PWbs9pw0ttcbfV6hvC+lWff6EH5NcqggdC0dw1Y0aKRqmHnjKk4vsO7kxjLJtyGTR9GyCHUbedDTT4dU+zRI1xDrG9gWp7V4fdW+0hYpOoHYHu4aVoR+rg68DOP9Kcn/jMk2XOSdjMRt4ai3GS1sgCH++sOvfchgW0bfF/GuZchnznzeJ7Hen9b049ZX32gPtVCvyuYD6MekJuSWsFrp4x2if4kkBf5RcTs/pW03dnFNZ5+rZ/SRAh142di0G1QoxLqS7WN/DU1GkF1GwdCQakUfzyH+w344xPGYg3ZQB4jS9CdGB3nGpQ5kvU3ew+MGmv776+7qqbflRbv2eRjAzfjE0a8ryADqJlRgAAsludD8R4CH/Wemm5P8/qa2WNsc+Wj3mPk/TjONUiN9tQQvzyEGIUqBifaAQ52A0Rq7wcgkxzGOJuOx/zzjIm2QJv2bsNv3RwiyaTf4Ypg2HY8UEIR9sjmXnmKOPwMiKY1NlDIvR5hYu2Ueh1z3pyaQBvf1zbv5/CJbF5+W32IrTKAVk8OwyTj1eLDPFp4Or1tSVq/efxdQhiQJjoskW65GlwNgKtIhU+xEgKUAJL136ux5TlJhBy7ZSQS9w/ujOJmQIsEfG9MJh+trnMoKy/UWk3QyGA51WK0vTV5n54YvoqvqWI6wgusz4tuxvIirnUXyvt4kRERgIUrzl9exuCgVR/3L/oJAgG7Kvpfnb6mF0QqWhdehoEldf2852AUGdX8GAh0k6y+kDcHfKw8ot4+VqYyam1ggh/ydXWk0A5y/cNc5o8jNkA00tJcXiIetpah7+VqES/lMjd/MijM19rSDbGkNd5o8q8uLswY/gqAkBSulFypckUqJSMXtP0ehSy6TyKrwm7AzGm7dijeR9ai7kU1Wky+vrOUo2/zaeUaAA6LLKYQNjMLUWQZCTMSxVjG9Yds2YSAWihlzGIBY23LRvSwnHkA0kIObzoxkYQS8BJQNvOvqfuuWW+sPCXSHl7MaLdoKUJunZrUXb8vSiijpgAXL4h3+gpWvS73nZJRpmjFEWh0+GgYZO0LMjZfTzUYnf4zaHPNSVu0yz2AQINCvLiylddlHlmEIsfud93uP2Z/gNREzdXP9BU83IbILQaUbbzt6uS5C1ir9GEo+jmik7CFvMz4AwHiEByzhiMshDnKW5IPHR4j1z2BZk9akenMdqn4IlFr/+FhCdeksbxxF+CKdHPjiuOgy9ebt1TkBD7UWa8AWgeAtqXYWoa+5zoA0kKBcnZnAIzSAeuwRGmtEIk1HgxSYXnVjkBdBlbRo5VihhQyyNXrERbIZXpRat0vGqHLal8UosmKEEASuNR+2nGKc3yzlrBY97ueXv9MWA2FiWuYbbSQbHlV/gRMmLrOSYovG3y14Mij1gZsbj/deG6CA80vC2EBiwcQwUjVps3OgpyoMIXGRNLiuVTsUb0NZIZ7l7TIxi7qDxEAJv8fyU46wSM5w+MAAAAASUVORK5CYII=")
for _d in (root/'app/src/main/res').glob('mipmap-*'):
    if 'anydpi' in _d.name: continue
    for _n in ('ic_launcher.png','ic_launcher_round.png'):
        (_d/_n).write_bytes(_icon)
    for _x in list(_d.glob('ic_launcher*.webp')) + list(_d.glob('ic_launcher*.xml')):
        _x.unlink()
_fg = root/'app/src/main/res/drawable-xxxhdpi'; _fg.mkdir(exist_ok=True)
(_fg/'ic_launcher_foreground.png').write_bytes(_icon)
for _x in (root/'app/src/main/res').glob('drawable*/ic_launcher_foreground.xml'):
    _x.unlink()
print('lite icon ok')

# lite30 musick main-thread port check fix
_pm313 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/PluginMarket.kt'
_p313 = _pm313.read_text()
assert 'if (musicKPortOpen304()) ready304 = true else status304 = msg' in _p313
_p313 = _p313.replace('if (musicKPortOpen304()) ready304 = true else status304 = msg',
    'if (withContext(Dispatchers.IO) { musicKPortOpen304() }) ready304 = true else status304 = msg', 1)
_pm313.write_text(_p313)
print('musick fix ok')

# lite31 source tab + fixed nav
_ms314 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/MainScreen.kt'
_s314 = _ms314.read_text()
assert 'it.name != "READ" && it.name != "WEB"' in _s314
_s314 = _s314.replace('it.name != "READ" && it.name != "WEB"', 'it.name != "READ"', 1)
assert 'val capsule = all.take(5)' in _s314
_s314 = _s314.replace('val capsule = all.take(5)', 'val capsule = all.take(6)', 1)
assert 'navBehavior = com.github.avbox.osc.util.KV.get("mybox_nav_behavior", 1).coerceIn(0, 1)' in _s314
_s314 = _s314.replace('navBehavior = com.github.avbox.osc.util.KV.get("mybox_nav_behavior", 1).coerceIn(0, 1)', 'navBehavior = 0', 1)
_ms314.write_text(_s314)
for _f314 in root.rglob('strings.xml'):
    _t314 = _f314.read_text(errors='ignore')
    if '<string name="tab_web">' in _t314:
        import re as _re314
        _f314.write_text(_re314.sub(r'(<string name="tab_web">)[^<]*(</string>)', r'\g<1>源仓库\g<2>', _t314))
_wp314 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/WebPage.kt'
_w314 = _wp314.read_text()
_w314 = _w314.replace('Text("实验室", fontSize = 26.sp', 'Text("源仓库", fontSize = 26.sp', 1)
_wp314.write_text(_w314)
print('source tab ok')

# lite32 musick webview renderer crash guard
_pm315 = root/'app/src/main/kotlin/com/github/avbox/osc/ui/page/PluginMarket.kt'
_p315 = _pm315.read_text()
assert 'webViewClient = android.webkit.WebViewClient()' in _p315
_p315 = _p315.replace('webViewClient = android.webkit.WebViewClient()',
    'webViewClient = object : android.webkit.WebViewClient() { override fun onRenderProcessGone(view: android.webkit.WebView, detail: android.webkit.RenderProcessGoneDetail): Boolean { view.loadUrl("http://127.0.0.1:2591/"); return true } }', 1)
_pm315.write_text(_p315)
print('webview guard ok')
