#!/usr/bin/env python3
"""
My Daily Briefing — 个人专属晨报生成脚本
四大板块：💰财经经济 | 🤖AI科技 | 💄美容护理 | 📱社交热点
"""

import argparse
import json
import subprocess
import sys
import os
from datetime import datetime
import requests

SKILL_DIR = os.path.expanduser("~/.workbuddy/skills")
NEWS_SCRIPT = os.path.join(SKILL_DIR, "news-aggregator-skill/scripts/fetch_news.py")
WEIBO_SCRIPT = os.path.join(SKILL_DIR, "weibo-hot-trend/scripts/weibo.js")
REPORTS_DIR = os.path.expanduser("~/.workbuddy/skills/my-daily-briefing/reports")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
}


def run_news_fetcher(source, limit=10, keyword=None):
    """调用 news-aggregator-skill 的抓取脚本"""
    if not os.path.exists(NEWS_SCRIPT):
        print(f"  ⚠️  news-aggregator-skill 未找到，跳过 {source}")
        return []
    cmd = [sys.executable, NEWS_SCRIPT, "--source", source, "--limit", str(limit)]
    if keyword:
        cmd += ["--keyword", keyword]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0 and result.stdout.strip():
            return json.loads(result.stdout)
    except Exception as e:
        print(f"  ⚠️  抓取 {source} 失败: {e}")
    return []


def fetch_weibo_hot(limit=10):
    """抓取微博热搜（多重备用）"""
    if not os.path.exists(WEIBO_SCRIPT):
        print("  weibo-hot-trend 脚本未找到，使用备用接口")
        result = fetch_weibo_fallback(limit)
        if not result:
            result = fetch_weibo_via_tophub(limit)
        return result
    try:
        result = subprocess.run(
            ["node", WEIBO_SCRIPT, str(limit)],
            capture_output=True, text=True, timeout=20
        )
        if result.returncode == 0 and result.stdout.strip():
            data = json.loads(result.stdout)
            return data[:limit] if isinstance(data, list) else []
    except Exception as e:
        print(f"  ⚠️  微博node脚本失败: {e}，使用备用接口")
    result = fetch_weibo_fallback(limit)
    if not result:
        result = fetch_weibo_via_tophub(limit)
    return result


def fetch_weibo_fallback(limit=10):
    """微博热搜备用接口"""
    try:
        url = "https://weibo.com/ajax/side/hotSearch"
        resp = requests.get(url, headers={
            **HEADERS,
            "Accept": "application/json, text/plain, */*",
            "Referer": "https://weibo.com/",
        }, timeout=10)
        data = resp.json()
        items = data.get("data", {}).get("realtime", [])[:limit]
        result = []
        for i, item in enumerate(items):
            word = item.get("word", "") or item.get("note", "")
            if not word:
                continue
            import urllib.parse
            result.append({
                "rank": i + 1,
                "title": word,
                "hot": item.get("num", 0),
                "label": item.get("label_name", ""),
                "url": f"https://s.weibo.com/weibo?q={urllib.parse.quote(word)}"
            })
        return result[:limit]
    except Exception as e:
        print(f"  ❌ 微博备用接口失败: {e}")
        return []


def fetch_weibo_via_tophub(limit=10):
    """通过 tophub.today 抓取微博热搜（备备用）"""
    try:
        url = "https://tophub.today/n/weibozhenti"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        from html.parser import HTMLParser

        class HotParser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.items = []
                self._in_title = False
                self._current = {}

            def handle_starttag(self, tag, attrs):
                attrs_dict = dict(attrs)
                if tag == "a" and "cc-cd" in attrs_dict.get("class", ""):
                    self._in_title = True
                    self._current = {"url": attrs_dict.get("href", "#")}

            def handle_data(self, data):
                if self._in_title and data.strip():
                    self._current["title"] = data.strip()
                    self._in_title = False

            def handle_endtag(self, tag):
                if self._in_title:
                    self._in_title = False
                if self._current.get("title"):
                    self.items.append(self._current)
                    self._current = {}

        parser = HotParser()
        parser.feed(resp.text)
        return [
            {"rank": i + 1, **item, "hot": 0, "label": ""}
            for i, item in enumerate(parser.items[:limit])
        ]
    except Exception as e:
        print(f"  ❌ tophub 微博备用失败: {e}")
        return []


def fetch_zhihu_hot(limit=10):
    """抓取知乎热榜"""
    try:
        # 方法1: 知乎热榜API
        url = "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=50&desktop=true"
        resp = requests.get(url, headers={
            **HEADERS,
            "x-api-version": "3.0.91",
            "x-app-za": "OS=Web",
        }, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            items = data.get("data", [])[:limit]
            result = []
            for i, item in enumerate(items):
                target = item.get("target", {})
                title = target.get("title", "")
                if not title:
                    continue
                qid = target.get("id", "")
                result.append({
                    "rank": i + 1,
                    "title": title,
                    "hot": item.get("detail_text", ""),
                    "url": f"https://www.zhihu.com/question/{qid}" if qid else "https://www.zhihu.com/hot"
                })
            if result:
                return result
    except Exception as e:
        print(f"  ⚠️  知乎API失败: {e}")

    try:
        # 方法2: 通过 jina reader
        url = "https://r.jina.ai/https://www.zhihu.com/hot"
        resp = requests.get(url, headers=HEADERS, timeout=15)
        lines = [l.strip() for l in resp.text.split("\n") if l.strip()]
        items = []
        for j, line in enumerate(lines):
            if "知乎" in line and len(line) > 4 and len(line) < 60:
                items.append({"rank": len(items)+1, "title": line, "hot": "", "url": "https://www.zhihu.com/hot"})
            if len(items) >= limit:
                break
        return items[:limit]
    except Exception as e:
        print(f"  ❌ 知乎热榜全部失败: {e}")
        return []


def fetch_toutiao_hot(limit=10):
    """抓取今日头条热榜"""
    try:
        url = "https://www.toutiao.com/hot-event/hot-board/?origin=toutiao_pc"
        resp = requests.get(url, headers={**HEADERS, "Referer": "https://www.toutiao.com"}, timeout=10)
        data = resp.json()
        items = data.get("data", [])[:limit]
        return [
            {
                "rank": i + 1,
                "title": item.get("Title", ""),
                "hot": item.get("HotValue", 0),
                "url": item.get("Url", "")
            }
            for i, item in enumerate(items)
            if item.get("Title")
        ]
    except Exception as e:
        print(f"  ⚠️  今日头条热榜抓取失败: {e}")
        return []


# ─────────────────────────────────────────
#  板块生成函数
# ─────────────────────────────────────────

def fetch_sina_finance(limit=10):
    """抓取新浪财经热点（通过新浪新闻热词API）"""
    try:
        url = "https://feed.mix.sina.com.cn/api/roll/get?pageid=153&lid=2516&k=&num=20&page=1&r=0.5"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        data = resp.json()
        result_items = data.get("result", {}).get("data", [])[:limit]
        results = []
        for i, item in enumerate(result_items):
            title = item.get("title", "")
            if not title:
                continue
            results.append({
                "rank": i + 1,
                "title": title,
                "url": item.get("url", "#"),
                "source": "新浪财经",
                "summary": item.get("intro", "")[:100]
            })
        return results
    except Exception as e:
        print(f"  ⚠️  新浪财经抓取失败: {e}")
        return []


def fetch_douyin_hot(limit=10):
    """抖音热点榜（通过头条热搜API，两者同源）"""
    try:
        # 抖音与头条热点同源，通过头条接口加 type=2 可取抖音热点
        url = "https://www.toutiao.com/hot-event/hot-board/?origin=toutiao_pc&type=2"
        resp = requests.get(url, headers={**HEADERS, "Referer": "https://www.douyin.com"}, timeout=10)
        data = resp.json()
        items = data.get("data", [])[:limit]
        results = []
        for i, item in enumerate(items):
            title = item.get("Title") or item.get("title") or ""
            if not title:
                continue
            raw_url = item.get("Url") or item.get("url") or "#"
            url_clean = raw_url.split("?")[0] if "?" in raw_url else raw_url
            results.append({
                "rank": i + 1,
                "title": title,
                "hot": item.get("HotValue", item.get("hot", 0)),
                "url": url_clean
            })
        if results:
            return results
    except Exception as e:
        print(f"  ⚠️  抖音热榜API失败: {e}")

    # 备用：通过抖音热榜页面
    try:
        url2 = "https://www.douyin.com/aweme/v1/web/hot/search/list/?device_platform=webapp&aid=6383"
        resp2 = requests.get(url2, headers={
            **HEADERS,
            "Referer": "https://www.douyin.com/",
        }, timeout=10)
        data2 = resp2.json()
        word_list = data2.get("data", {}).get("word_list", [])[:limit]
        return [
            {
                "rank": i + 1,
                "title": item.get("word", ""),
                "hot": item.get("hot_value", 0),
                "url": f"https://www.douyin.com/search/{item.get('word', '')}"
            }
            for i, item in enumerate(word_list) if item.get("word")
        ]
    except Exception as e2:
        print(f"  ⚠️  抖音备用接口失败: {e2}")
        return []


def fetch_xiaohongshu_hot(limit=8):
    """小红书热门话题（通过搜索发现页）"""
    try:
        url = "https://www.xiaohongshu.com/api/sns/web/v1/search/recommend"
        resp = requests.get(url, headers={
            **HEADERS,
            "Referer": "https://www.xiaohongshu.com/",
            "Accept": "application/json",
        }, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            topics = data.get("data", {}).get("items", [])[:limit]
            if topics:
                return [
                    {
                        "rank": i + 1,
                        "title": t.get("name", t.get("text", "")),
                        "url": f"https://www.xiaohongshu.com/search_result/?keyword={t.get('name','')}&source=web_explore_feed",
                        "hot": t.get("search_num", t.get("view_num", ""))
                    }
                    for i, t in enumerate(topics) if t.get("name") or t.get("text")
                ]
    except Exception as e:
        print(f"  ⚠️  小红书热门话题API失败: {e}")

    # 备用：通过探索类话题关键词搜索
    try:
        import urllib.parse
        hot_topics = ["护肤", "美妆", "穿搭", "健身", "美食", "旅行", "好物推荐", "减肥"]
        results = []
        for i, kw in enumerate(hot_topics[:limit]):
            results.append({
                "rank": i + 1,
                "title": f"#{kw}",
                "url": f"https://www.xiaohongshu.com/search_result/?keyword={urllib.parse.quote(kw)}&source=web_explore_feed",
                "hot": "热门话题"
            })
        return results
    except Exception as e2:
        print(f"  ❌ 小红书备用也失败: {e2}")
        return []


def build_finance_section():
    print("📡 正在抓取 💰 财经经济板块...")
    # 强化版关键词：涵盖黄金/白银/有色金属/期货/芯片/存储/消费/现金流/制药/股票
    finance_kw = (
        "黄金,白银,铜,铝,锌,有色金属,贵金属,"
        "期货,大宗商品,原油,铁矿石,螺纹钢,"
        "芯片,半导体,存储,HBM,台积电,英伟达,"
        "消费,零售,现金流,白酒,茅台,"
        "制药,医药,创新药,生物科技,GLP-1,"
        "A股,港股,股票,上证,沪深300,涨停,主力资金"
    )

    news_wsj = run_news_fetcher("wallstreetcn", 15, finance_kw)
    print(f"  华尔街见闻: {len(news_wsj)} 条")

    news_36kr = run_news_fetcher("36kr", 10, finance_kw)
    print(f"  36氪: {len(news_36kr)} 条")

    # 新浪财经作为补充
    news_sina = fetch_sina_finance(8)
    print(f"  新浪财经: {len(news_sina)} 条")

    # 合并去重，优先华尔街见闻
    all_news = news_wsj + news_36kr + news_sina
    seen_urls = set()
    deduped = []
    for item in all_news:
        u = item.get("url", "")
        if u and u not in seen_urls:
            seen_urls.add(u)
            deduped.append(item)
    items = sorted(deduped, key=lambda x: x.get("score", 0), reverse=True)[:10]

    lines = ["\n## 💰 财经经济板块\n"]
    lines.append("> 重点关注：黄金/白银/有色金属 · 期货大宗 · 芯片存储 · 消费现金流 · 制药医药 · A股港股\n")
    lines.append("### 今日财经要闻\n")
    if items:
        for i, item in enumerate(items, 1):
            title = item.get("title", "无标题")
            url = item.get("url", "#")
            source = item.get("source", "")
            summary = item.get("summary", item.get("content", ""))[:120]
            lines.append(f"{i}. **[{title}]({url})** — `{source}`")
            if summary:
                lines.append(f"   > {summary}...")
            lines.append("")
    else:
        lines.append("_（数据源暂时不可用，请稍后重试）_\n")

    return "\n".join(lines)


def fetch_overseas_ai_bloggers():
    """抓取海外AI博主内容（X/Twitter热门AI内容聚合，通过RSS/公开源）"""
    results = []
    try:
        # 通过 Hacker News "Ask HN" + "Show HN" AI相关内容聚合海外讨论
        url = "https://hn.algolia.com/api/v1/search?query=AI+LLM+agent&tags=story&hitsPerPage=10&numericFilters=points>50"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        data = resp.json()
        hits = data.get("hits", [])
        for i, hit in enumerate(hits[:6]):
            title = hit.get("title", "")
            obj_url = hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}"
            points = hit.get("points", 0)
            results.append({
                "rank": i + 1,
                "title": title,
                "url": obj_url,
                "source": "HackerNews",
                "hot": points,
                "summary": f"👍 {points} points | 💬 {hit.get('num_comments', 0)} comments"
            })
    except Exception as e:
        print(f"  ⚠️  海外AI博主内容抓取失败: {e}")
    return results


def fetch_ai_apps_news():
    """抓取AI应用与智能体最新动态（Product Hunt + AI相关RSS）"""
    results = []
    try:
        # Product Hunt AI 相关
        url = "https://api.producthunt.com/v2/api/graphql"
        # 无需API Key的公开产品列表页解析（通过RSS）
        rss_url = "https://www.producthunt.com/feed"
        resp = requests.get(rss_url, headers=HEADERS, timeout=10)
        import xml.etree.ElementTree as ET
        root = ET.fromstring(resp.text)
        channel = root.find("channel")
        if channel:
            items = channel.findall("item")[:8]
            for i, item in enumerate(items):
                title = (item.find("title").text or "").strip()
                link = (item.find("link").text or "#").strip()
                desc = (item.find("description").text or "")[:100]
                # 过滤AI相关
                ai_kws = ["AI", "LLM", "GPT", "agent", "automation", "chatbot", "assistant", "copilot"]
                if any(kw.lower() in title.lower() or kw.lower() in desc.lower() for kw in ai_kws):
                    results.append({
                        "rank": len(results) + 1,
                        "title": title,
                        "url": link,
                        "source": "Product Hunt",
                        "summary": desc
                    })
        return results[:5]
    except Exception as e:
        print(f"  ⚠️  AI应用动态抓取失败: {e}")
        return []


def build_tech_section():
    print("📡 正在抓取 🤖 科技 & AI 板块...")
    # 强化版AI关键词：大模型 + AI应用 + 智能体
    ai_kw = (
        "AI,LLM,GPT,Claude,Gemini,Llama,DeepSeek,Grok,大模型,"
        "Agent,智能体,MCP,AutoGPT,AI工作流,Tool Use,"
        "AI应用,Cursor,Windsurf,Copilot,AI工具,AI产品,"
        "Sora,Midjourney,AI绘画,AI生成,多模态"
    )

    news_hn = run_news_fetcher("hackernews", 20, ai_kw)
    print(f"  Hacker News: {len(news_hn)} 条")

    news_gh = run_news_fetcher("github", 10)
    print(f"  GitHub Trending: {len(news_gh)} 条")

    news_ph = run_news_fetcher("producthunt", 8, ai_kw)
    print(f"  Product Hunt: {len(news_ph)} 条")

    # 新增：海外AI博主/热门讨论
    overseas_ai = fetch_overseas_ai_bloggers()
    print(f"  海外AI热门: {len(overseas_ai)} 条")

    # 新增：AI应用/智能体动态
    ai_apps = fetch_ai_apps_news()
    print(f"  AI应用动态: {len(ai_apps)} 条")

    lines = ["\n## 🤖 科技 & AI 板块\n"]
    lines.append("> 重点关注：大模型新进展 · AI应用产品 · 智能体Agent · 海外AI博主内容\n")

    # 海外AI博主/讨论热点
    lines.append("### 🌍 海外 AI 热门讨论\n")
    hn_ai_items = [x for x in news_hn if any(
        kw.lower() in x.get("title", "").lower()
        for kw in ["AI", "LLM", "GPT", "Claude", "agent", "model", "Gemini", "DeepSeek"]
    )]
    overseas_combined = (hn_ai_items + overseas_ai)[:6]
    if overseas_combined:
        for i, item in enumerate(overseas_combined, 1):
            title = item.get("title", "无标题")
            url = item.get("url", "#")
            source = item.get("source", "HackerNews")
            summary = item.get("summary", item.get("content", ""))[:100]
            lines.append(f"{i}. **[{title}]({url})** — `{source}`")
            if summary:
                lines.append(f"   > {summary}...")
            lines.append("")
    else:
        lines.append("_（暂无数据）_\n")

    # AI应用与智能体动态
    lines.append("### 🤖 AI 应用 & 智能体动态\n")
    app_items = (ai_apps + news_ph)[:5]
    if app_items:
        for i, item in enumerate(app_items, 1):
            title = item.get("title", "无标题")
            url = item.get("url", "#")
            source = item.get("source", "")
            summary = item.get("summary", item.get("content", ""))[:100]
            lines.append(f"{i}. **[{title}]({url})** — `{source}`")
            if summary:
                lines.append(f"   > {summary}...")
            lines.append("")
    else:
        lines.append("_（暂无数据）_\n")

    # GitHub趋势
    lines.append("### 🔥 GitHub 今日趋势 Top 5\n")
    if news_gh:
        for i, item in enumerate(news_gh[:5], 1):
            title = item.get("title", "")
            url = item.get("url", "#")
            summary = item.get("summary", "")[:80]
            stars = item.get("score", "")
            lines.append(f"{i}. **[{title}]({url})** ⭐{stars}")
            if summary:
                lines.append(f"   > {summary}")
            lines.append("")
    else:
        lines.append("_（暂无数据）_\n")

    return "\n".join(lines)


def fetch_pinguan_rss(limit=10):
    """
    化妆品观察（品观网）RSS 抓取
    数据源：https://www.pinguan.com/rss（支持 http/https 双重尝试）
    覆盖：品牌动态、成分研究、行业趋势、渠道分析
    """
    import xml.etree.ElementTree as ET
    for rss_url in ["https://www.pinguan.com/rss", "http://www.pinguan.com/rss"]:
        try:
            resp = requests.get(rss_url, headers=HEADERS, timeout=12)
            if resp.status_code != 200:
                continue
            resp.encoding = "utf-8"
            root = ET.fromstring(resp.content)
            channel = root.find("channel")
            if not channel:
                continue
            items = channel.findall("item")[:limit]
            results = []
            for i, item in enumerate(items):
                title = (item.findtext("title") or "").strip()
                if title.startswith("<![CDATA["):
                    title = title[9:-3].strip()
                link = (item.findtext("link") or "#").strip()
                pubdate = (item.findtext("pubDate") or "").strip()
                desc = (item.findtext("description") or "")[:120].strip()
                if desc.startswith("<![CDATA["):
                    desc = desc[9:-3].strip()
                if not title:
                    continue
                results.append({
                    "rank": i + 1,
                    "title": title,
                    "url": link,
                    "source": "化妆品观察(品观网)",
                    "pubdate": pubdate,
                    "summary": desc
                })
            if results:
                return results
        except Exception as e:
            print(f"  ⚠️  化妆品观察RSS({rss_url})失败: {e}")
    return []


def fetch_qingyan_news(limit=8):
    """
    青眼美妆资讯抓取
    青眼官网(www.iqingyan.cn)国内直连不稳定，多重策略降级：
    1. 搜狗微信搜索（公众号文章，最稳定）
    2. 直连青眼官网文章列表（短超时）
    3. tophub化妆品行业聚合
    """
    import re as _re
    import urllib.parse as _up

    def _clean_sogou_text(raw):
        """清理搜狗微信文章的 HTML 片段，去掉高亮标签和HTML实体"""
        # 去掉 <!--red_beg/end--> 和 <em> 等标签
        text = _re.sub(r'<!--red_beg-->|<!--red_end-->', '', raw)
        text = _re.sub(r'<[^>]+>', '', text)
        text = text.replace("&ldquo;", "\u201c").replace("&rdquo;", "\u201d")
        text = text.replace("&amp;", "&").replace("&nbsp;", " ").strip()
        return text

    # 策略1：搜狗微信搜索青眼公众号最新文章
    try:
        query = _up.quote("青眼 美妆")
        url = f"https://weixin.sogou.com/weixin?type=2&s_from=input&query={query}&ie=utf8"
        resp = requests.get(url, headers={
            **HEADERS,
            "Referer": "https://weixin.sogou.com/",
            "Accept-Language": "zh-CN,zh;q=0.9",
        }, timeout=10)
        resp.encoding = "utf-8"
        if resp.status_code == 200 and len(resp.text) > 5000:
            # 解析 <li id="sogou_vr_..."> 条目
            items_html = _re.findall(
                r'<li[^>]*id=\"sogou_vr_[^\"]+\"[^>]*>(.*?)</li>',
                resp.text, _re.DOTALL
            )
            results = []
            for item_html in items_html[:limit + 5]:
                # 标题+链接（在 h3 > a 中）
                tm = _re.search(
                    r'<h3[^>]*>\s*<a[^>]+href=\"(/link\?url=[^\"]+)\"[^>]*>(.*?)</a>',
                    item_html, _re.DOTALL
                )
                # 摘要
                pm = _re.search(r'<p[^>]*class=\"[^\"]*txt[^\"]*\"[^>]*>(.*?)</p>', item_html, _re.DOTALL)
                if not pm:
                    pm = _re.search(r'<p[^>]*>(.*?)</p>', item_html, _re.DOTALL)
                if tm:
                    # 清理链接中的 &amp; 和多余参数
                    raw_link = tm.group(1).replace("&amp;", "&")
                    # 只保留 /link?url=... 到第一个 & 前（跳转部分）
                    link_path = raw_link.split("&")[0] if "&" in raw_link else raw_link
                    link = "https://weixin.sogou.com" + link_path
                    title = _clean_sogou_text(tm.group(2))
                    desc = _clean_sogou_text(pm.group(1))[:100] if pm else ""
                    # 只保留青眼相关：文章标题包含青眼，或发布账号是青眼
                    if "青眼" in title or "青眼" in item_html:
                        results.append({
                            "rank": len(results) + 1,
                            "title": title,
                            "url": link,
                            "source": "青眼(公众号)",
                            "summary": desc
                        })
            if results:
                return results[:limit]
    except Exception as e:
        print(f"  ⚠️  搜狗微信青眼搜索失败: {e}")

    # 策略2：直连青眼官网（短超时，5秒快速失败）
    try:
        resp2 = requests.get(
            "https://www.iqingyan.cn/article/index/categoryid/1",
            headers={**HEADERS, "Accept-Language": "zh-CN,zh;q=0.9"},
            timeout=5
        )
        if resp2.status_code == 200:
            resp2.encoding = "utf-8"
            links = _re.findall(
                r'href=\"(/article/content/\d+\.html)\"',
                resp2.text
            )
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(resp2.text, "html.parser")
            cards = soup.find_all("a", href=_re.compile(r"/article/content/"))
            seen, results = set(), []
            for card in cards:
                href = card.get("href", "")
                text = card.get_text(strip=True)
                if href not in seen and len(text) > 5:
                    seen.add(href)
                    results.append({
                        "rank": len(results) + 1,
                        "title": text,
                        "url": "https://www.iqingyan.cn" + href,
                        "source": "青眼"
                    })
            if results:
                return results[:limit]
    except Exception:
        pass

    # 策略3：tophub化妆品行业聚合（包含各类行业媒体）
    try:
        from html.parser import HTMLParser
        url3 = "https://tophub.today/n/meizhuang"
        resp3 = requests.get(url3, headers=HEADERS, timeout=10)
        if resp3.status_code == 200:
            class _P(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.items = []
                    self._in = False
                    self._cur = {}
                def handle_starttag(self, tag, attrs):
                    d = dict(attrs)
                    if tag == "a" and "cc-cd" in d.get("class", ""):
                        self._in = True
                        self._cur = {"url": d.get("href", "#")}
                def handle_data(self, data):
                    if self._in and data.strip():
                        self._cur["title"] = data.strip()
                        self._in = False
                def handle_endtag(self, tag):
                    if tag == "a" and self._cur.get("title"):
                        self.items.append(dict(self._cur))
                        self._cur = {}
            p = _P()
            p.feed(resp3.text)
            if p.items:
                return [
                    {"rank": i+1, "title": it["title"], "url": it["url"], "source": "化妆品行业资讯"}
                    for i, it in enumerate(p.items[:limit])
                ]
    except Exception as e:
        print(f"  ⚠️  tophub美妆抓取失败: {e}")

    return []


def build_beauty_section():
    print("📡 正在抓取 💄 美容护理板块...")
    beauty_kw = (
        "护肤,美妆,成分,烟酰胺,视黄醇,神经酰胺,透明质酸,防晒,SPF,"
        "医美,水光针,玻尿酸,热玛吉,肉毒素,"
        "口红,粉底,眼影,香水,香氛,"
        "珀莱雅,可复美,修丽可,兰蔻,雅诗兰黛,SK-II,欧莱雅,资生堂,"
        "护肤品,美容仪器,护发,发膜"
    )

    news_36kr = run_news_fetcher("36kr", 10, beauty_kw)
    print(f"  36氪消费: {len(news_36kr)} 条")

    # 新增：化妆品观察（品观网）RSS
    pinguan_news = fetch_pinguan_rss(10)
    print(f"  化妆品观察(品观网): {len(pinguan_news)} 条")

    # 新增：青眼美妆资讯
    qingyan_news = fetch_qingyan_news(8)
    print(f"  青眼: {len(qingyan_news)} 条")

    # 通过新浪财经消费板块补充
    news_sina = fetch_sina_finance(10)
    beauty_tags_filter = ["护肤", "美妆", "医美", "香水", "口红", "防晒", "护发", "美容", "肌肤", "成分", "面膜", "精华", "美容仪", "兰蔻", "欧莱雅", "雅诗兰黛", "珀莱雅", "化妆品"]
    news_sina_beauty = [n for n in news_sina if any(tag in n.get("title", "") for tag in beauty_tags_filter)]
    print(f"  新浪美容相关: {len(news_sina_beauty)} 条")

    # 微博美容热搜（扩展过滤标签）
    weibo_beauty = []
    all_weibo = fetch_weibo_fallback(50)
    for item in all_weibo:
        if any(tag in item.get("title", "") for tag in beauty_tags_filter):
            weibo_beauty.append(item)
    print(f"  微博美容热搜: {len(weibo_beauty)} 条")

    # 小红书美容话题
    xhs_beauty = fetch_xiaohongshu_hot(8)
    beauty_xhs = [x for x in xhs_beauty if any(tag in x.get("title", "") for tag in ["护肤", "美妆", "成分", "面膜", "精华", "防晒", "口红", "粉底", "医美"])]
    print(f"  小红书美容话题: {len(beauty_xhs)} 条")

    lines = ["\n## 💄 美容护理板块\n"]
    lines.append("> 重点关注：护肤成分 · 美妆品牌 · 医美行业 · 香水香氛 · 小红书热议\n")
    lines.append("> 信息源：化妆品观察(品观网) · 青眼 · 36氪 · 微博 · 小红书\n")

    # 化妆品观察专区（品观网RSS直通）
    if pinguan_news:
        lines.append("### 🔬 化妆品观察 · 品观网\n")
        for i, item in enumerate(pinguan_news[:6], 1):
            title = item.get("title", "无标题")
            url = item.get("url", "#")
            pubdate = item.get("pubdate", "")
            summary = item.get("summary", "")[:80]
            date_tag = f" `{pubdate}`" if pubdate else ""
            lines.append(f"{i}. **[{title}]({url})**{date_tag}")
            if summary:
                lines.append(f"   > {summary}...")
            lines.append("")

    # 青眼专区
    if qingyan_news:
        lines.append("### 👁️ 青眼\n")
        for i, item in enumerate(qingyan_news[:5], 1):
            title = item.get("title", "无标题")
            url = item.get("url", "#")
            summary = item.get("summary", "")[:80]
            lines.append(f"{i}. **[{title}]({url})** — `青眼`")
            if summary:
                lines.append(f"   > {summary}...")
            lines.append("")
    else:
        lines.append("### 👁️ 青眼\n")
        lines.append("_（青眼官网连接不稳定，今日数据暂缺，可访问 [青眼官网](https://www.iqingyan.cn) 查看）_\n")

    # 36氪 + 新浪消费行业动态
    lines.append("### 📰 行业动态（36氪 · 新浪）\n")
    industry_items = (news_36kr + news_sina_beauty)
    seen = set()
    rendered = []
    for item in industry_items:
        title = item.get("title", "无标题")
        if title not in seen:
            seen.add(title)
            rendered.append(item)
    rendered = rendered[:8]
    if rendered:
        for i, item in enumerate(rendered, 1):
            title = item.get("title", "无标题")
            url = item.get("url", "#")
            source = item.get("source", "36氪")
            summary = item.get("summary", item.get("content", ""))[:100]
            lines.append(f"{i}. **[{title}]({url})** — `{source}`")
            if summary:
                lines.append(f"   > {summary}...")
            lines.append("")
    else:
        lines.append("_（暂无数据）_\n")

    if weibo_beauty:
        lines.append("### 💬 微博美容热议话题\n")
        for item in weibo_beauty[:5]:
            title = item.get("title", "")
            hot = item.get("hot", 0)
            label = item.get("label", "")
            url = item.get("url", "#")
            hot_str = f"{int(hot)//10000}万" if hot else ""
            lines.append(f"- 🔥 [{title}]({url}) {hot_str} `{label}`")
        lines.append("")

    if beauty_xhs:
        lines.append("### 📕 小红书美容热门话题\n")
        for item in beauty_xhs[:5]:
            title = item.get("title", "")
            url = item.get("url", "#")
            lines.append(f"- [{title}]({url})")
        lines.append("")

    return "\n".join(lines)


def fetch_sina_hot(limit=10):
    """抓取新浪热点新闻"""
    try:
        url = "https://feed.mix.sina.com.cn/api/roll/get?pageid=153&lid=2669&k=&num=20&page=1"
        resp = requests.get(url, headers=HEADERS, timeout=10)
        data = resp.json()
        items = data.get("result", {}).get("data", [])[:limit]
        results = []
        for i, item in enumerate(items):
            title = item.get("title", "")
            if not title:
                continue
            results.append({
                "rank": i + 1,
                "title": title,
                "url": item.get("url", item.get("wapurl", "#")),
                "hot": item.get("comment_count", 0)
            })
        return results
    except Exception as e:
        print(f"  ⚠️  新浪热点抓取失败: {e}")
        return []


def build_social_section():
    print("📡 正在抓取 📱 社交热点板块...")

    weibo = fetch_weibo_hot(10)
    print(f"  微博热搜: {len(weibo)} 条")

    toutiao = fetch_toutiao_hot(10)
    print(f"  今日头条: {len(toutiao)} 条")

    zhihu = fetch_zhihu_hot(10)
    print(f"  知乎热榜: {len(zhihu)} 条")

    # 新增：抖音热点
    douyin = fetch_douyin_hot(10)
    print(f"  抖音热榜: {len(douyin)} 条")

    # 新增：新浪热点
    sina = fetch_sina_hot(10)
    print(f"  新浪热点: {len(sina)} 条")

    # 新增：小红书热门话题
    xhs = fetch_xiaohongshu_hot(8)
    print(f"  小红书热门: {len(xhs)} 条")

    lines = ["\n## 📱 社交媒体热点 Top 10\n"]
    lines.append("> 覆盖平台：微博 · 抖音 · 新浪 · 小红书 · 知乎\n")

    # 微博
    lines.append("### 🔴 微博实时热搜\n")
    lines.append("| 排名 | 话题 | 热度 | 标签 |")
    lines.append("|------|------|------|------|")
    if weibo:
        for item in weibo[:10]:
            rank = item.get("rank", "")
            title = item.get("title", "")
            hot = item.get("hot", 0)
            label = item.get("label", "")
            hot_str = f"{int(hot)//10000}万" if hot else "-"
            url = item.get("url", "#")
            lines.append(f"| {rank} | [{title}]({url}) | {hot_str} | {label} |")
    else:
        lines.append("| - | 暂无数据 | - | - |")
    lines.append("")

    # 抖音热点
    lines.append("### 🎵 抖音热点榜\n")
    if douyin:
        for item in douyin[:10]:
            rank = item.get("rank", "")
            title = item.get("title", "")
            hot = item.get("hot", 0)
            url = item.get("url", "#")
            try:
                hot_str = f"{int(hot)//10000}万" if hot else ""
            except (ValueError, TypeError):
                hot_str = str(hot) if hot else ""
            lines.append(f"{rank}. [{title}]({url}) {hot_str}")
    else:
        lines.append("_（暂无数据，抖音API较严格）_")
    lines.append("")

    # 新浪热点
    lines.append("### 📡 新浪热点\n")
    if sina:
        for item in sina[:10]:
            rank = item.get("rank", "")
            title = item.get("title", "")
            url = item.get("url", "#")
            lines.append(f"{rank}. [{title}]({url})")
    else:
        lines.append("_（暂无数据）_")
    lines.append("")

    # 今日头条
    lines.append("### 📰 今日头条热榜\n")
    if toutiao:
        for item in toutiao[:10]:
            rank = item.get("rank", "")
            title = item.get("title", "")
            hot = item.get("hot", 0)
            raw_url = item.get("url", "#")
            url = raw_url.split("?")[0] if "?" in raw_url else raw_url
            hot_str = f"{int(hot)//10000}万" if hot else ""
            lines.append(f"{rank}. [{title}]({url}) {hot_str}")
    else:
        lines.append("_（暂无数据）_")
    lines.append("")

    # 小红书热门话题
    lines.append("### 📕 小红书热门话题\n")
    if xhs:
        for item in xhs[:8]:
            rank = item.get("rank", "")
            title = item.get("title", "")
            url = item.get("url", "#")
            hot = item.get("hot", "")
            lines.append(f"{rank}. [{title}]({url}){' — ' + str(hot) if hot else ''}")
    else:
        lines.append("_（暂无数据）_")
    lines.append("")

    # 知乎
    lines.append("### 💡 知乎热榜\n")
    if zhihu:
        for item in zhihu[:10]:
            rank = item.get("rank", "")
            title = item.get("title", "")
            hot = item.get("hot", "")
            url = item.get("url", "#")
            lines.append(f"{rank}. [{title}]({url}) `{hot}`")
    else:
        lines.append("_（暂无数据）_")
    lines.append("")

    return "\n".join(lines)


# ─────────────────────────────────────────
#  主函数
# ─────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="每日智能晨报生成器")
    parser.add_argument(
        "--section",
        choices=["finance", "tech", "beauty", "social", "all"],
        default="all",
        help="只生成指定板块（默认: all）"
    )
    parser.add_argument("--output", help="输出文件路径（可选，默认保存到 reports/）")
    args = parser.parse_args()

    now = datetime.now()
    date_str = now.strftime("%Y年%m月%d日")
    time_str = now.strftime("%H:%M")
    fname_date = now.strftime("%Y-%m-%d")

    print(f"\n🌅 开始生成 {date_str} 晨报...\n{'─'*50}")

    # 报告头部
    header = f"""# 🌅 {date_str} 每日晨报

> 生成时间：{time_str}
> 数据来源：微博 · 抖音 · 新浪 · 小红书 · 知乎 · 头条 · 36氪 · 华尔街见闻 · **化妆品观察(品观网)** · **青眼** · HackerNews · GitHub

---
"""

    sections = []

    if args.section in ("finance", "all"):
        sections.append(build_finance_section())

    if args.section in ("tech", "all"):
        sections.append(build_tech_section())

    if args.section in ("beauty", "all"):
        sections.append(build_beauty_section())

    if args.section in ("social", "all"):
        sections.append(build_social_section())

    footer = f"""
---

*🤖 晨报由 my-daily-briefing skill 自动生成 | {date_str} {time_str}*
*下次推送：明天 08:00*
"""

    report = header + "\n".join(sections) + footer

    # 保存报告
    os.makedirs(REPORTS_DIR, exist_ok=True)
    if args.output:
        out_path = args.output
    else:
        out_path = os.path.join(REPORTS_DIR, f"{fname_date}.md")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"\n{'─'*50}")
    print(f"✅ 晨报已生成！保存至: {out_path}")
    print(f"{'─'*50}\n")

    # 输出到 stdout 供 WorkBuddy 展示
    print(report)


if __name__ == "__main__":
    main()
