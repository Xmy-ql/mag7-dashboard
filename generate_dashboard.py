"""根据 mag7_tweets.json 生成增强数据并输出 dashboard.html

功能：
1. 翻译推文（英文 → 中文），使用 deep-translator (GoogleTranslator)
2. 自动分类推文（产品与技术/商业与战略/行业评论/个人动态/其他）
3. 保存增强 JSON（mag7_tweets_enhanced.json）
4. 生成带侧边栏、日期分组、分类筛选、翻译切换的 Dashboard
"""

import json
import time
from pathlib import Path

ACCOUNT_META = {
    "@satyanadella": {"name": "Satya Nadella", "role": "Microsoft CEO", "color": "#0078d4"},
    "@tim_cook":       {"name": "Tim Cook",       "role": "Apple CEO",     "color": "#555555"},
    "@elonmusk":       {"name": "Elon Musk",      "role": "Tesla / SpaceX / X", "color": "#1d9bf0"},
}

CATEGORIES = ["产品与技术", "商业与战略", "行业评论", "个人动态", "其他"]

# ---------- 分类规则 ----------
def classify_tweet(text: str) -> str:
    t = text.lower()

    product_keywords = [
        "product", "launch", "release", "update", "ai ", "artificial intelligence",
        "chip", "software", "hardware", "model", "gpt", "copilot", "agent",
        "feature", "app", "ios", "macos", "macbook", "iphone", "ipad",
        "build", "develop", "code", "github", "excel", "outlook",
        "starship", "starlink", "spacex", "tesla", "robot", "grok",
        "foundry", "azure", "m365", "accessibility", "swift",
        "apple intelligence", "manufacturing", "chip",
        "frontier", "agent mode", "rubber duck", "toolbox",
        "neo", "procreate", "image", "text-to-image",
    ]
    business_keywords = [
        "acquisition", "acquire", "investment", "revenue", "earnings",
        "quarter", "growth", "market", "share", "stock",
        "partnership", "partner", "deployment", "seats",
        "billion", "million", "run rate", "annual",
        "capital", "return on", "deploy",
    ]
    industry_keywords = [
        "industry", "trend", "competitor", "policy", "regulation",
        "government", "future", "era", "shift", "computing",
        "race", "progress", "moving fast", "space exploration",
        "consciousness", "long-term", "cataclysmic",
    ]
    personal_keywords = [
        "congratulations", "congrats", "happy", "thank", "proud",
        "celebrate", "holiday", "mother", "earth day", "memorial",
        "easter", "eid", "passover", "women", "music",
        "goodbye", "hello", "welcome", "fun", "travel",
        "speech", "keynote", "event", "celebrating",
        "birthday", "love", "grateful", "weekend",
    ]

    product_score      = sum(1 for kw in product_keywords   if kw in t)
    business_score     = sum(1 for kw in business_keywords   if kw in t)
    industry_score     = sum(1 for kw in industry_keywords   if kw in t)
    personal_score     = sum(1 for kw in personal_keywords   if kw in t)

    scores = {
        "产品与技术": product_score,
        "商业与战略": business_score,
        "行业评论": industry_score,
        "个人动态": personal_score,
    }

    best_cat, best_score = max(scores.items(), key=lambda x: x[1])
    if best_score > 0:
        return best_cat
    return "其他"


# ---------- 翻译 ----------
def translate_tweets(tweets: list) -> None:
    try:
        from deep_translator import GoogleTranslator
        translator = GoogleTranslator(source="en", target="zh-CN")
    except Exception:
        print("[WARN] deep-translator 不可用，跳过翻译")
        for t in tweets:
            t["text_zh"] = ""
        return

    for i, tw in enumerate(tweets):
        text = tw.get("text", "")
        try:
            tw["text_zh"] = translator.translate(text) if text.strip() else ""
            print(f"  [{i+1}/{len(tweets)}] 翻译完成: {text[:40]}...")
            time.sleep(0.5)
        except Exception as e:
            print(f"  [{i+1}/{len(tweets)}] 翻译失败: {e}")
            tw["text_zh"] = ""


# ---------- 构建 HTML ----------
def build_html(tweets: list, output_path: str) -> None:
    data_json  = json.dumps(tweets, ensure_ascii=False)
    meta_json  = json.dumps(ACCOUNT_META, ensure_ascii=False)
    cats_json  = json.dumps(CATEGORIES, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Mag7 Tweets Dashboard</title>
<style>
:root {{
  --bg: #0f1419;
  --sidebar-bg: #0b1016;
  --surface: #16202a;
  --surface-hover: #1c2834;
  --border: #2f3b47;
  --text: #e7ecf0;
  --muted: #8b98a5;
  --accent: #1d9bf0;
  --radius: 16px;
  --sidebar-w: 240px;
}}
* {{ box-sizing:border-box; margin:0; padding:0; }}
body {{
  font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, sans-serif;
  background: var(--bg); color: var(--text);
  min-height: 100vh; line-height: 1.5;
}}
.app {{ display:flex; min-height:100vh; }}

/* ---- sidebar ---- */
.sidebar {{
  width: var(--sidebar-w); min-width: var(--sidebar-w);
  background: var(--sidebar-bg);
  border-right: 1px solid var(--border);
  display:flex; flex-direction:column;
  position:fixed; top:0; left:0; bottom:0; z-index:100;
  overflow-y:auto;
}}
.sidebar-header {{
  padding: 20px 18px; border-bottom: 1px solid var(--border);
}}
.sidebar-header h2 {{ font-size:20px; font-weight:700; }}
.sidebar-header p  {{ color:var(--muted); font-size:12px; margin-top:4px; }}
.sidebar-list {{ list-style:none; padding:8px 0; }}
.sidebar-item {{
  display:flex; align-items:center; gap:12px;
  padding: 12px 18px; cursor:pointer;
  transition: background 0.15s;
  border-left: 3px solid transparent;
}}
.sidebar-item:hover {{ background: var(--surface-hover); }}
.sidebar-item.active {{
  background: var(--surface);
  border-left-color: var(--accent);
}}
.sb-avatar {{
  width:36px; height:36px; border-radius:50%;
  display:flex; align-items:center; justify-content:center;
  font-weight:700; font-size:13px; color:#fff; flex-shrink:0;
}}
.sb-info {{ overflow:hidden; }}
.sb-name {{ font-weight:600; font-size:14px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
.sb-count {{ color:var(--muted); font-size:12px; }}
.sb-count-all {{ font-size:12px; color:var(--muted); }}

/* ---- main ---- */
.main {{
  margin-left: var(--sidebar-w);
  flex:1;
  padding: 24px 28px 64px;
  max-width: 900px;
}}
.main-header {{ margin-bottom:20px; }}
.main-header h1 {{ font-size:26px; font-weight:700; letter-spacing:-0.02em; }}

/* summary card */
.summary-card {{
  background: linear-gradient(135deg, #1a2a3a 0%, #0f1f2f 100%);
  border: 1px solid var(--border); border-radius: var(--radius);
  padding: 16px 20px; margin-bottom: 20px;
}}
.summary-card h3 {{ font-size:15px; margin-bottom:6px; }}
.summary-card p  {{ color: var(--muted); font-size:14px; line-height:1.6; }}

/* toolbar */
.toolbar {{
  display:flex; flex-wrap:wrap; gap:8px; align-items:center;
  margin-bottom: 20px;
}}
.cat-btn {{
  border:1px solid var(--border); background:var(--surface);
  color:var(--text); padding:6px 14px; border-radius:999px;
  font-size:12px; cursor:pointer; transition:background 0.15s;
}}
.cat-btn:hover {{ background: var(--surface-hover); }}
.cat-btn.active {{
  background: var(--accent); border-color: var(--accent);
  color:#fff; font-weight:600;
}}
.search {{
  margin-left:auto; max-width:220px;
  padding:8px 14px; border-radius:999px;
  border:1px solid var(--border); background:var(--surface);
  color:var(--text); font-size:13px; outline:none;
}}
.search:focus {{ border-color: var(--accent); }}

/* feed */
.feed {{ display:flex; flex-direction:column; gap:0; }}

/* date divider */
.date-divider {{
  display:flex; align-items:center; gap:10px;
  padding: 18px 0 12px;
  font-size:14px; font-weight:700; color: var(--muted);
}}
.date-divider::after {{
  content:""; flex:1; height:1px; background: var(--border);
}}

/* tweet card */
.tweet {{
  background: var(--surface); border:1px solid var(--border);
  border-radius: var(--radius); padding: 16px 18px;
  display:grid; grid-template-columns:44px 1fr; gap:12px;
  transition: background 0.15s; margin-bottom:10px;
}}
.tweet:hover {{ background: var(--surface-hover); }}
.tw-avatar {{
  width:44px; height:44px; border-radius:50%;
  display:flex; align-items:center; justify-content:center;
  font-weight:700; font-size:14px; color:#fff; flex-shrink:0;
}}
.tw-head {{
  display:flex; flex-wrap:wrap; align-items:baseline;
  gap:4px 10px; margin-bottom:4px;
}}
.tw-name {{ font-weight:700; font-size:14px; }}
.tw-handle {{ color:var(--muted); font-size:13px; }}
.tw-time {{ color:var(--muted); font-size:12px; margin-left:auto; }}
.cat-badge {{
  display:inline-block; padding:2px 8px; border-radius:999px;
  font-size:11px; font-weight:600; margin-left:4px;
  background: rgba(29,155,240,0.15); color: var(--accent);
}}
.cat-badge.biz  {{ background:rgba(0,200,150,0.15); color:#0c8; }}
.cat-badge.ind  {{ background:rgba(255,180,0,0.15);  color:#fb0; }}
.cat-badge.per  {{ background:rgba(200,130,255,0.15); color:#c8f; }}
.cat-badge.oth  {{ background:rgba(140,150,160,0.15); color:var(--muted); }}

.tw-text {{
  font-size:14px; line-height:1.6;
  white-space:pre-wrap; word-break:break-word;
}}
.tw-footer {{
  display:flex; justify-content:flex-end; margin-top:8px;
}}
.lang-toggle {{
  border:1px solid var(--border); background: transparent;
  color: var(--muted); font-size:11px; padding:3px 10px;
  border-radius:999px; cursor:pointer; transition: all 0.15s;
}}
.lang-toggle:hover {{ border-color: var(--accent); color: var(--accent); }}
.lang-toggle.active {{ border-color: var(--accent); color: var(--accent); background: rgba(29,155,240,0.1); }}
.lang-toggle.disabled {{
  opacity:0.35; cursor:default; pointer-events:none;
}}

.empty {{
  text-align:center; color:var(--muted);
  padding:60px 20px; border:1px dashed var(--border);
  border-radius:var(--radius);
}}

/* hamburger */
.hamburger {{
  display:none; position:fixed; top:14px; left:14px; z-index:200;
  width:36px; height:36px; border-radius:50%;
  background: var(--surface); border:1px solid var(--border);
  align-items:center; justify-content:center; cursor:pointer;
  font-size:18px; color:var(--text);
}}

@media (max-width: 768px) {{
  .sidebar {{ transform:translateX(-100%); transition:transform 0.25s; }}
  .sidebar.open {{ transform:translateX(0); }}
  .main  {{ margin-left:0; padding:60px 16px 40px; }}
  .hamburger {{ display:flex; }}
  .toolbar {{ gap:6px; }}
  .cat-btn {{ padding:5px 10px; font-size:11px; }}
  .search {{ max-width:160px; }}
  .tweet {{ grid-template-columns:36px 1fr; gap:10px; padding:14px; }}
  .tw-avatar {{ width:36px; height:36px; font-size:12px; }}
}}
</style>
</head>
<body>

<div class="hamburger" id="hamburger" onclick="toggleSidebar()">☰</div>
<div class="app">
<!-- Sidebar -->
<aside class="sidebar" id="sidebar">
  <div class="sidebar-header">
    <h2>Mag7</h2>
    <p>Dashboard</p>
  </div>
  <ul class="sidebar-list" id="sidebarList"></ul>
</aside>

<!-- Main -->
<main class="main" onclick="closeSidebar()">
  <div class="main-header">
    <h1>Mag7 Tweets</h1>
  </div>
  <div class="summary-card" id="summaryCard" style="display:none;"></div>
  <div class="toolbar" id="toolbar"></div>
  <div class="feed" id="feed"></div>
  <footer style="text-align:center;color:var(--muted);font-size:12px;margin-top:32px;">
    数据来源：X (Twitter) · 按发帖时间降序
  </footer>
</main>
</div>

<script>
const TWEETS = {data_json};
const ACCOUNT_META = {meta_json};
const CATEGORIES = {cats_json};

// ----- state -----
let activeAccount = "all";
let activeCategory = "全部";
let searchQuery = "";
let TEXT_MAP = {{}}; // uid -> {{en:..., zh:...}}

// ----- helpers -----
function initials(handle) {{
  const m = ACCOUNT_META[handle];
  if (!m) return handle.slice(1,3).toUpperCase();
  return m.name.split(" ").map(w=>w[0]).join("").slice(0,2);
}}

function escapeHtml(s) {{
  return s.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
}}

function catClass(cat) {{
  if (cat==="商业与战略") return "biz";
  if (cat==="行业评论") return "ind";
  if (cat==="个人动态") return "per";
  if (cat==="其他")     return "oth";
  return "";
}}

function fmtDate(dateStr) {{
  // "2026-05-31 06:46:33 UTC" -> "05-31 14:46"
  var m = dateStr.match(/^(\\d{{4}})-(\\d{{2}})-(\\d{{2}}) (\\d{{2}}):(\\d{{2}}):(\\d{{2}})/);
  if (!m) return dateStr.slice(0,16);
  var h = parseInt(m[4]) + 8;
  if (h >= 24) h -= 24;
  return m[2]+"-"+m[3]+" "+String(h).padStart(2,"0")+":"+m[5];
}}

function getDateKey(dateStr) {{
  return dateStr.slice(0,10); // YYYY-MM-DD
}}

// ----- sidebar -----
function renderSidebar() {{
  var accounts = ["all", "@satyanadella", "@tim_cook", "@elonmusk"];
  var list = document.getElementById("sidebarList");
  list.innerHTML = accounts.map(function(a) {{
    var meta = ACCOUNT_META[a];
    var count = a==="all" ? TWEETS.length : TWEETS.filter(function(t){{return t.account===a;}}).length;
    var cls = activeAccount === a ? "active" : "";
    if (a==="all") {{
      return '<li class="sidebar-item '+cls+'" onclick="selectAccount(\'all\')">'+
        '<div class="sb-avatar" style="background:#536471">All</div>'+
        '<div class="sb-info"><div class="sb-name">全部账号</div><div class="sb-count-all">'+count+' 条推文</div></div>'+
        '</li>';
    }}
    return '<li class="sidebar-item '+cls+'" onclick="selectAccount(\''+a+'\')">'+
      '<div class="sb-avatar" style="background:'+(meta?meta.color:"#536471")+'">'+initials(a)+'</div>'+
      '<div class="sb-info"><div class="sb-name">'+(meta?meta.name:a)+'</div><div class="sb-count">'+count+' 条</div></div>'+
      '</li>';
  }}.bind(this)).join("");
}}

function selectAccount(handle) {{
  activeAccount = handle;
  renderSidebar();
  renderSummary();
  renderFeed();
  if (window.innerWidth <= 768) closeSidebar();
}}

// ----- summary -----
function renderSummary() {{
  var card = document.getElementById("summaryCard");
  if (activeAccount === "all") {{ card.style.display="none"; return; }}

  // find the latest date this account has tweets
  var accountTweets = TWEETS.filter(function(t){{ return t.account===activeAccount; }});
  if (!accountTweets.length) {{ card.style.display="none"; return; }}

  var latestDate = getDateKey(accountTweets[0].date);
  var todayTweets = accountTweets.filter(function(t){{ return getDateKey(t.date)===latestDate; }});

  var meta = ACCOUNT_META[activeAccount];
  var name = meta ? meta.name : activeAccount;

  if (!todayTweets.length) {{
    card.style.display="block";
    card.innerHTML = '<h3>📋 '+name+' · 今日总结</h3><p>本日暂无新推文</p>';
    return;
  }}

  // heuristic summary
  var texts = todayTweets.map(function(t){{ return t.text; }});
  var categories = todayTweets.map(function(t){{ return t.category||"其他"; }});
  var catCounts = {{}};
  categories.forEach(function(c){{ catCounts[c] = (catCounts[c]||0)+1; }});
  var topCat = Object.keys(catCounts).sort(function(a,b){{ return catCounts[b]-catCounts[a]; }})[0];

  // keywords extraction
  var allText = texts.join(" ").toLowerCase();
  var kwPairs = [
    ["AI","ai"],["Copilot","copilot"],["GPT","gpt"],["Agent","agent"],
    ["Excel","excel"],["Outlook","outlook"],["Foundry","foundry"],
    ["Azure","azure"],["M365","m365"],["iPhone","iphone"],
    ["iPad","ipad"],["MacBook","macbook"],["Mac","mac "],
    ["Apple","apple"],["F1","f1"],["Apple TV","appletv"],
    ["Swift","swift"],["Accessibility","accessibility"],
    ["Manufacturing","manufacturing"],["Chip","chip"],
    ["SpaceX","spacex"],["Starlink","starlink"],["Starship","starship"],
    ["Tesla","tesla"],["Grok","grok"],["Robot","robot"],
    ["Build","build"],["Developer","developer"],
    ["Earnings","earnings"],["Revenue","revenue"],
    ["Partnership","partnership"],["Deployment","deployment"],
  ];
  var foundKw = [];
  kwPairs.forEach(function(p){{ if (allText.indexOf(p[1])>=0) foundKw.push(p[0]); }});
  foundKw = foundKw.slice(0,5);

  var countStr = todayTweets.length;
  var catStr = topCat;
  var kwStr = foundKw.length ? "涉及："+foundKw.join("、") : "";

  var leadText = texts[0];
  if (leadText.length > 120) leadText = leadText.slice(0,120)+"...";

  card.style.display="block";
  card.innerHTML =
    '<h3>📋 '+name+' · '+latestDate+' 总结 <span style="font-weight:400;font-size:12px;color:var(--muted)">（共 '+countStr+' 条）</span></h3>'+
    '<p>本日该账户共发布 '+countStr+' 条推文，主要聚焦「'+catStr+'」领域。'+kwStr+'。代表推文："'+escapeHtml(leadText)+'"</p>';
}}

// ----- toolbar -----
function renderToolbar() {{
  var cats = ["全部"].concat(CATEGORIES);
  document.getElementById("toolbar").innerHTML =
    cats.map(function(c) {{
      return '<button class="cat-btn'+(activeCategory===c?' active':'')+'" onclick="selectCategory(\''+c+'\')">'+c+'</button>';
    }}).join("") +
    '<input class="search" id="search" type="search" placeholder="搜索推文..." />';
  document.getElementById("search").addEventListener("input", function(e) {{
    searchQuery = e.target.value.trim();
    renderFeed();
  }});
}}

function selectCategory(cat) {{
  activeCategory = cat;
  renderToolbar();
  renderFeed();
}}

// ----- feed -----
function filteredTweets() {{
  return TWEETS.filter(function(t) {{
    if (activeAccount !== "all" && t.account !== activeAccount) return false;
    if (activeCategory !== "全部" && (t.category||"其他") !== activeCategory) return false;
    if (searchQuery && !t.text.toLowerCase().includes(searchQuery.toLowerCase())) return false;
    return true;
  }});
}}

function groupByDate(list) {{
  var groups = [];
  list.forEach(function(t) {{
    var dk = getDateKey(t.date);
    var last = groups.length ? groups[groups.length-1] : null;
    if (!last || last.dateKey !== dk) {{
      last = {{ dateKey: dk, tweets: [] }};
      groups.push(last);
    }}
    last.tweets.push(t);
  }});
  return groups;
}}

function renderFeed() {{
  var list = filteredTweets();
  var feed = document.getElementById("feed");
  if (!list.length) {{
    feed.innerHTML = '<div class="empty">没有匹配的推文</div>';
    return;
  }}
  var groups = groupByDate(list);

  feed.innerHTML = groups.map(function(g) {{
    return '<div class="date-divider">📅 '+g.dateKey+'</div>' +
      g.tweets.map(function(t) {{
        var meta = ACCOUNT_META[t.account] || {{ name: t.account, role:"", color:"#536471" }};
        var cat = t.category || "其他";
        var hasZh = t.text_zh && t.text_zh.length > 0;
        var uid = escapeHtml(t.date+t.account.slice(0,8));
        TEXT_MAP[uid] = {{ en: t.text, zh: t.text_zh||"" }};
        return '<article class="tweet" id="tw-'+uid+'">'+
          '<div class="tw-avatar" style="background:'+meta.color+'">'+initials(t.account)+'</div>'+
          '<div>'+
            '<div class="tw-head">'+
              '<span class="tw-name">'+escapeHtml(meta.name)+'</span>'+
              '<span class="tw-handle">'+escapeHtml(t.account)+'</span>'+
              '<span class="cat-badge '+catClass(cat)+'">'+escapeHtml(cat)+'</span>'+
              '<span class="tw-time">'+fmtDate(t.date)+'</span>'+
            '</div>'+
            '<div class="tw-text" id="txt-'+uid+'">'+escapeHtml(t.text)+'</div>'+
            '<div class="tw-footer">'+
              '<button class="lang-toggle'+(hasZh?'':' disabled')+'" '+
                'onclick="toggleLang(this,\''+uid+'\')" '+
                'data-state="en">中/英</button>'+
            '</div>'+
          '</div>'+
        '</article>';
      }}).join("");
  }}.bind(this)).join("");
}}

function toggleLang(btn, uid) {{
  if (btn.classList.contains("disabled")) return;
  var txtDiv = document.getElementById("txt-"+uid);
  var data = TEXT_MAP[uid];
  if (!txtDiv || !data) return;
  var state = btn.getAttribute("data-state");
  if (state === "en") {{
    txtDiv.innerHTML = escapeHtml(data.zh);
    btn.setAttribute("data-state","zh");
    btn.classList.add("active");
  }} else {{
    txtDiv.innerHTML = escapeHtml(data.en);
    btn.setAttribute("data-state","en");
    btn.classList.remove("active");
  }}
}}

// ----- mobile sidebar -----
function toggleSidebar() {{
  document.getElementById("sidebar").classList.toggle("open");
}}
function closeSidebar() {{
  if (window.innerWidth <= 768) {{
    document.getElementById("sidebar").classList.remove("open");
  }}
}}

// ----- init -----
renderSidebar();
renderToolbar();
renderFeed();

// Set initial search listener
document.getElementById("search") && document.getElementById("search").addEventListener("input", function(e) {{
  searchQuery = e.target.value.trim();
  renderFeed();
}});
</script>
</body>
</html>"""

    Path(output_path).write_text(html, encoding="utf-8")
    print(f"[OK] 前端已生成: {output_path}")


# ========== main ==========
def main():
    json_path = Path("mag7_tweets.json")
    if not json_path.exists():
        # try d:\testcode
        json_path = Path(r"d:\testcode\mag7_tweets.json")
    if not json_path.exists():
        raise FileNotFoundError("找不到 mag7_tweets.json")

    with json_path.open(encoding="utf-8") as f:
        tweets = json.load(f)

    print(f"[INFO] 加载 {len(tweets)} 条推文")

    # 1. 翻译
    print("[INFO] 开始翻译...")
    translate_tweets(tweets)

    # 2. 分类
    print("[INFO] 开始分类...")
    for tw in tweets:
        tw["category"] = classify_tweet(tw.get("text", ""))

    # 3. 保存增强 JSON
    enhanced_path = json_path.parent / "mag7_tweets_enhanced.json"
    with enhanced_path.open("w", encoding="utf-8") as f:
        json.dump(tweets, f, ensure_ascii=False, indent=2)
    print(f"[OK] 增强数据已保存: {enhanced_path}")

    # 4. 生成 dashboard.html
    output_path = json_path.parent / "dashboard.html"
    build_html(tweets, str(output_path))

    # stats
    cats = {}
    for tw in tweets:
        c = tw.get("category", "其他")
        cats[c] = cats.get(c, 0) + 1
    print(f"[INFO] 分类统计: {cats}")
    zh_count = sum(1 for tw in tweets if tw.get("text_zh"))
    print(f"[INFO] 翻译成功: {zh_count}/{len(tweets)}")


if __name__ == "__main__":
    main()
（内容由AI生成，仅供参考）
