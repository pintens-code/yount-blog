#!/usr/bin/env python3
"""Build the Get Up Get Outta Here Gone static site.

Reads Wix Blog exports from content/posts/*.json and site metadata from
content/site.json, and writes a static site to docs/ for GitHub Pages.
Run from the repository root:  python3 tools/build.py
"""
from datetime import datetime
import hashlib
import html
import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
OUT = ROOT / "docs"
MEDIA = "https://static.wixstatic.com/media/"

SITE = json.loads((CONTENT / "site.json").read_text())
CATS = {c["id"]: c for c in SITE["categories"]}
TAGS = {t["id"]: t for t in SITE["tags"]}
AUTHORS = SITE["authors"]
NAV = SITE["nav"]


def esc(s):
    return html.escape(s or "", quote=True)


def img_url(media_id, width=None):
    if not media_id:
        return ""
    if media_id.startswith("http"):
        return media_id
    if media_id.startswith("/"):
        return media_id
    return MEDIA + media_id


# ---------- rich content to HTML ----------

WIX_POST = re.compile(r"https?://pintens\.wixsite\.com/wisyount/post/([A-Za-z0-9%_\-]+)/?")
KNOWN_SLUGS = set()


def local_post(url):
    m = WIX_POST.fullmatch(url.strip())
    if m and m.group(1) in KNOWN_SLUGS:
        return "/posts/%s/" % m.group(1)
    return None


def rewrite_embed_links(code):
    def sub(m):
        if m.group(1) in KNOWN_SLUGS:
            return SITE.get("base", "") + "/posts/%s/" % m.group(1)
        return m.group(0)
    return WIX_POST.sub(sub, code)

def render_text(node):
    out = []
    for t in node.get("nodes", []):
        if t.get("type") != "TEXT":
            out.append(render_text(t))
            continue
        td = t.get("textData", {})
        s = esc(td.get("text", "")).replace("\n", "<br>")
        for d in td.get("decorations", []):
            typ = d.get("type")
            if typ == "BOLD" and s.strip():
                s = "<strong>" + s + "</strong>"
            elif typ == "ITALIC" and s.strip():
                s = "<em>" + s + "</em>"
            elif typ == "UNDERLINE" and s.strip():
                s = "<u>" + s + "</u>"
            elif typ == "LINK":
                link = d.get("linkData", {}).get("link", {})
                url = link.get("url", "")
                if url:
                    local = local_post(url)
                    if local:
                        s = '<a href="%s">%s</a>' % (esc(local), s)
                    else:
                        s = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(url), s)
        out.append(s)
    return "".join(out)


class Renderer:
    def __init__(self, post_dir):
        self.post_dir = post_dir
        self.embeds = 0

    def node(self, n):
        typ = n.get("type")
        if typ == "PARAGRAPH":
            inner = render_text(n)
            if not inner.strip():
                return ""  # spacing handled by CSS
            return "<p>%s</p>" % inner
        if typ == "HEADING":
            lvl = n.get("headingData", {}).get("level", 2)
            lvl = min(max(lvl, 2), 4)
            return "<h%d>%s</h%d>" % (lvl, render_text(n), lvl)
        if typ == "BLOCKQUOTE":
            inner = "".join(self.node(c) for c in n.get("nodes", []))
            return '<blockquote class="callout">%s</blockquote>' % inner
        if typ in ("BULLETED_LIST", "ORDERED_LIST"):
            tag = "ul" if typ == "BULLETED_LIST" else "ol"
            items = []
            for li in n.get("nodes", []):
                items.append("<li>%s</li>" % "".join(
                    render_text(c) if c.get("type") == "PARAGRAPH" else self.node(c)
                    for c in li.get("nodes", [])))
            return "<%s>%s</%s>" % (tag, "".join(items), tag)
        if typ == "DIVIDER":
            return '<hr class="rule">'
        if typ == "IMAGE":
            d = n.get("imageData", {})
            src = d.get("image", {}).get("src", {})
            mid = src.get("id") or src.get("url")
            alt = d.get("altText", "")
            w = d.get("image", {}).get("width", "")
            h = d.get("image", {}).get("height", "")
            cap = d.get("caption", "")
            fig = '<figure class="img"><img src="%s" alt="%s" width="%s" height="%s" loading="lazy">' % (
                esc(img_url(mid)), esc(alt), w, h)
            if cap:
                fig += "<figcaption>%s</figcaption>" % esc(cap)
            return fig + "</figure>"
        if typ == "HTML":
            return self.embed(n)
        if typ == "TABLE":
            rows = []
            for i, tr in enumerate(n.get("nodes", [])):
                tag = "th" if i == 0 else "td"
                cells = "".join("<%s>%s</%s>" % (tag, "".join(
                    render_text(c) if c.get("type") == "PARAGRAPH" else self.node(c)
                    for c in td.get("nodes", [])), tag) for td in tr.get("nodes", []))
                rows.append("<tr>%s</tr>" % cells)
            return '<div class="tbl"><table>%s</table></div>' % "".join(rows)
        if typ == "VIDEO":
            return ""
        # unknown node: render any text it carries
        txt = render_text(n)
        return "<p>%s</p>" % txt if txt.strip() else ""

    def embed(self, n):
        d = n.get("htmlData", {})
        code = d.get("html", "")
        url = d.get("url")
        self.embeds += 1
        if url and not code:
            return '<div class="embed"><iframe src="%s" loading="lazy"></iframe></div>' % esc(url)
        name = "embed-%d.html" % self.embeds
        doc = ("<!DOCTYPE html><html><head><meta charset=\"utf-8\">"
               "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
               "<style>html,body{margin:0;padding:0;background:transparent}</style>"
               "<base target=\"_top\"></head><body>" + rewrite_embed_links(code) + "</body></html>")
        (self.post_dir / name).write_text(doc)
        h = d.get("containerData", {}).get("height", {}).get("custom", "600")
        return ('<div class="embed"><iframe class="autoh" src="%s" title="Interactive table" '
                'loading="lazy" scrolling="no" style="height:%spx"></iframe></div>') % (
            name + "?v=" + hashlib.md5(doc.encode()).hexdigest()[:8], esc(str(h)))


# ---------- page shell ----------

def seasons_list():
    tags = [t for t in SITE["tags"] if t["label"].startswith("Season")]
    return sorted(tags, key=lambda t: -int(re.sub(r"\D", "", t["label"]) or 0))


def nav_html(active=None):
    def link(cid):
        if cid == "home":
            return '<a href="/"%s>Latest</a>' % (' class="on"' if active == "home" else "")
        c = CATS[cid]
        return '<a href="/category/%s/"%s>%s</a>' % (c["slug"], ' class="on"' if cid == active else "", esc(c["label"]))
    main = "".join(link(c) for c in NAV)
    more = "".join(link(c) for c in SITE.get("more", []))
    arch = "".join('<a href="/season/%s/">%s</a>' % (t["slug"], esc(t["label"])) for t in seasons_list()
                   if t["slug"] in SEASONS_WITH_POSTS)
    out = main
    if more:
        out += '<details class="dd"><summary>More</summary><div class="menu one">%s</div></details>' % more
    out += '<details class="dd"><summary>Archive</summary><div class="menu">%s</div></details>' % arch
    return out


def avatar(a, big=False):
    cls = "av lg" if big else "av"
    if a.get("photo"):
        return '<span class="%s ph" style="background-image:url(\'%s\')">%s</span>' % (cls, esc(a["photo"]), esc(a["short"]))
    return '<span class="%s">%s</span>' % (cls, esc(a["short"]))


def page(title, body, desc="", active=None, og_image=""):
    base = SITE.get("base", "")
    shell = (ROOT / "tools" / "shell.html").read_text()
    import hashlib
    ver = hashlib.md5(b"".join((ROOT / "tools" / "assets" / f).read_bytes()
                              for f in ("style.css", "site.js", "banner.svg") if (ROOT / "tools" / "assets" / f).exists()) + b"".join((ROOT / "tools" / "assets" / f).read_bytes() for f in ("header.jpg", "uecker-patch.png") if (ROOT / "tools" / "assets" / f).exists())).hexdigest()[:8]
    for name in ("header.jpg", "header.png", "header.webp"):
        if (ROOT / "tools" / "assets" / name).exists():
            shell = shell.replace('<header class="mast">',
                                  '<header class="mast" style="--hdr:url(/assets/%s?v=%s)">' % (name, ver))
            break
    shell = shell.replace("/assets/style.css", "/assets/style.css?v=" + ver).replace("/assets/site.js", "/assets/site.js?v=" + ver)
    return (shell.replace("{{TITLE}}", esc(title))
                 .replace("{{DESC}}", esc(desc))
                 .replace("{{OGIMG}}", esc(og_image))
                 .replace("{{NAV}}", nav_html(active))
                 .replace("{{BODY}}", body)
                 .replace("{{SITE}}", esc(SITE["name"]))
                 .replace('href="/', 'href="' + base + '/')
                 .replace('src="/', 'src="' + base + '/')
                 .replace("url(/assets", "url(" + base + "/assets"))


def season_of(p):
    seasons = [TAGS[t]["label"] for t in p.get("tags", []) if t in TAGS and TAGS[t]["label"].startswith("Season")]
    if not seasons:
        return ""
    return sorted(seasons, key=lambda s: int(re.sub(r"\D", "", s) or 0))[-1]


def author(p):
    return AUTHORS.get(p.get("memberId"), {"name": "Get Up Get Outta Here Gone", "short": "GU", "role": ""})


def card(p, big=False):
    cat = next((CATS[c] for c in p.get("cats", []) if c in CATS), None)
    a = author(p)
    cover = img_url(p["cover"]["id"]) if p.get("cover") else ""
    ex = (p.get("excerpt") or "").strip()
    if len(ex) > 220:
        ex = ex[:217].rsplit(" ", 1)[0] + "..."
    return (
        '<article class="card%s"><a href="/posts/%s/">'
        '<div class="thumb"%s></div>'
        '<div class="cbody">%s<h3>%s</h3><p>%s</p>'
        '<div class="meta">%s%s<span class="dot"></span>%s</div></div></a></article>'
    ) % (" big" if big else "", esc(p["slug"]),
         ' style="background-image:url(\'%s\')"' % esc(cover) if cover else "",
         '<span class="chip">%s</span>' % esc(cat["label"]) if cat else "",
         esc(p["title"]), esc(ex), avatar(a), esc(a["name"]), esc(season_of(p)))


SEASONS_WITH_POSTS = set()


def season_slug(p):
    lab = season_of(p)
    for t in SITE["tags"]:
        if t["label"] == lab:
            return t["slug"]
    return ""


def season_bar(current):
    return '<nav class="seasonbar">%s</nav>' % "".join(
        '<a href="/season/%s/"%s>%s</a>' % (t["slug"], ' class="on"' if t["slug"] == current else "", esc(t["label"]))
        for t in seasons_list() if t["slug"] in SEASONS_WITH_POSTS)


MEDIA_MAP = json.loads((CONTENT / "media.json").read_text()) if (CONTENT / "media.json").exists() else {}
WIX_IMG = re.compile(r"https?://static\.wixstatic\.com/media/(241783_[0-9a-f]{32}~mv2\.[a-z]+)(?:/[^\"'\s)<>]*)?")


def localize_media():
    """Point every Wix-hosted image at its copy in /assets/media."""
    base = SITE.get("base", "")
    missing = set()

    def sub(m):
        name = MEDIA_MAP.get(m.group(1))
        if not name:
            missing.add(m.group(1))
            return m.group(0)
        return base + "/assets/media/" + name
    for f in OUT.rglob("*.html"):
        t = f.read_text()
        n = WIX_IMG.sub(sub, t)
        if n != t:
            f.write_text(n)
    if missing:
        print("not copied yet:", len(missing))


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / ".nojekyll").write_text("")
    if SITE.get("cname"):
        (OUT / "CNAME").write_text(SITE["cname"] + "\n")
    shutil.copytree(ROOT / "tools" / "assets", OUT / "assets")

    posts = []
    for f in sorted((CONTENT / "posts").glob("*.json")):
        post = json.loads(f.read_text())
        cv = post.get("cover") or {}
        if "wixMedia" in cv:  # raw Wix media block: keep just the image
            im = (cv.get("wixMedia") or {}).get("image") or {}
            post["cover"] = {"id": im.get("id"), "width": im.get("width"), "height": im.get("height")} if im.get("id") else {}
        posts.append(post)
    posts.sort(key=lambda p: p.get("date") or "", reverse=True)
    # drafts render to /drafts/<slug>/ for review and stay out of every listing
    drafts = [p for p in posts if p.get("draft")]
    posts = [p for p in posts if not p.get("draft")]
    KNOWN_SLUGS.update(p["slug"] for p in posts)
    # posts with no season tag take the season of the nearest tagged post in time
    tagged = [p for p in posts if season_of(p)]
    for p in posts:
        if not season_of(p) and tagged and p.get("date"):
            near = min(tagged, key=lambda q: abs(datetime.fromisoformat(q["date"].replace("Z", "+00:00")) -
                                                  datetime.fromisoformat(p["date"].replace("Z", "+00:00"))))
            p["tags"] = list(p.get("tags") or []) + [t for t in near["tags"] if t in TAGS and TAGS[t]["label"].startswith("Season")]
    for p in posts:
        if season_slug(p):
            SEASONS_WITH_POSTS.add(season_slug(p))

    for p in posts + drafts:
        pdir = OUT / ("drafts" if p.get("draft") else "posts") / p["slug"]
        pdir.mkdir(parents=True)
        r = Renderer(pdir)
        nodes = list(p["nodes"])
        cover = p.get("cover") or {}
        # Skip the leading image when it is the same as the cover; the hero shows it.
        if nodes and nodes[0].get("type") == "IMAGE":
            src = nodes[0].get("imageData", {}).get("image", {}).get("src", {}).get("id")
            if src and src == cover.get("id"):
                nodes = nodes[1:]
        body_html = "\n".join(filter(None, (r.node(n) for n in nodes)))
        a = author(p)
        cat = next((CATS[c] for c in p.get("cats", []) if c in CATS), None)
        hero = ""
        if cover.get("id"):
            hero = '<div class="hero-img"><img src="%s" alt="" width="%s" height="%s"></div>' % (
                esc(img_url(cover["id"])), cover.get("width", ""), cover.get("height", ""))
        mins = p.get("mins")
        art = (
            '<article class="post">'
            '<header class="phead">%s<h1>%s</h1>'
            '<div class="byline">%s<div><b>%s</b><small>%s</small></div></div>'
            '</header>%s<div class="prose">%s</div>'
            '<footer class="pfoot"><a href="/">&larr; More from %s</a></footer></article>'
        ) % ('<a class="chip" href="/category/%s/">%s</a>' % (esc(cat["slug"]), esc(cat["label"])) if cat else "",
             esc(p["title"]), avatar(a, True), esc(a["name"]),
             " &middot; ".join(filter(None, [esc(a.get("role", "")), esc(season_of(p)),
                                             ("%d min read" % mins) if mins else ""])),
             hero, body_html, esc(SITE["name"]))
        if p.get("draft"):
            art = '<div class="draftbar">Draft preview. Not published or listed anywhere on the site.</div>' + art
        html = page(p["title"] + " | " + SITE["name"], art,
                    p.get("excerpt", "")[:160], cat["id"] if cat else None,
                    img_url(cover.get("id")))
        if p.get("draft"):
            html = html.replace("</title>", '</title><meta name="robots" content="noindex,nofollow">', 1)
        (pdir / "index.html").write_text(html)

    # home: the current season only
    cur = SITE["current_season"]
    cur_posts = [p for p in posts if season_slug(p) == cur] or posts
    lead, rest = cur_posts[0], cur_posts[1:]
    cur_label = next(t["label"] for t in SITE["tags"] if t["slug"] == cur)
    home = ('<section class="intro"><p class="kicker">%s</p><h1>%s</h1><p>%s</p></section>%s'
            '<section class="lead">%s</section><section class="grid">%s</section>') % (
        esc(SITE["kicker"]), esc(cur_label), esc(SITE["tagline"]), season_bar(cur),
        card(lead, big=True), "".join(card(p) for p in rest))
    (OUT / "index.html").write_text(page(SITE["name"], home, SITE["tagline"], "home"))

    # season archive pages
    for t in seasons_list():
        if t["slug"] not in SEASONS_WITH_POSTS:
            continue
        ps = [p for p in posts if season_slug(p) == t["slug"]]
        sdir = OUT / "season" / t["slug"]
        sdir.mkdir(parents=True)
        body = ('<section class="intro small"><p class="kicker">Archive</p><h1>%s</h1><p>%d posts</p></section>%s'
                '<section class="grid">%s</section>') % (esc(t["label"]), len(ps), season_bar(t["slug"]),
                                                         "".join(card(p) for p in ps))
        (sdir / "index.html").write_text(page(t["label"] + " | " + SITE["name"], body, ""))

    # categories
    for cid, c in CATS.items():
        ps = [p for p in posts if cid in p.get("cats", [])]
        cdir = OUT / "category" / c["slug"]
        cdir.mkdir(parents=True)
        body = ('<section class="intro small"><p class="kicker">Category</p><h1>%s</h1><p>%d posts</p></section>'
                '<section class="grid">%s</section>') % (esc(c["label"]), len(ps), "".join(card(p) for p in ps) or
                                                         '<p class="empty">No posts here yet.</p>')
        (cdir / "index.html").write_text(page(c["label"] + " | " + SITE["name"], body, "", cid))

    (OUT / "404.html").write_text(page("Not found | " + SITE["name"],
                                       '<section class="intro small"><h1>Foul ball.</h1>'
                                       '<p>That page went into the seats. <a href="/">Back to the latest.</a></p></section>'))
    localize_media()
    print("built", len(posts), "posts")


if __name__ == "__main__":
    build()
