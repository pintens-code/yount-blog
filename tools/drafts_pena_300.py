"""Builds the Julian Pena 300-win tribute as a draft post for the Yount blog."""
import json
import re

WIX = "https://pintens.wixsite.com/wisyount/post/"


def runs(text):
    """Turn text with **bold**, [[label|slug]] links and {{placeholder}} into TEXT nodes."""
    out = []
    for part in re.split(r"(\*\*.+?\*\*|\[\[.+?\]\]|\{\{.+?\}\})", text):
        if not part:
            continue
        deco = []
        if part.startswith("**"):
            part, deco = part[2:-2], [{"type": "BOLD"}]
        elif part.startswith("[["):
            label, slug = part[2:-2].split("|")
            part, deco = label, [{"type": "LINK", "linkData": {"link": {"url": WIX + slug}}}]
        elif part.startswith("{{"):
            part, deco = "[" + part[2:-2] + "]", [{"type": "BOLD"}]
        out.append({"type": "TEXT", "textData": {"text": part, "decorations": deco}})
    return out


def P(text):
    return {"type": "PARAGRAPH", "nodes": runs(text)}


def H(text):
    return {"type": "HEADING", "headingData": {"level": 2}, "nodes": runs(text)}


def T(rows):
    return {"type": "TABLE", "nodes": [
        {"type": "TABLE_ROW", "nodes": [{"type": "TABLE_CELL", "nodes": [P(str(c))]} for c in r]} for r in rows]}


seasons = [
    # season, team, W, L, ERA, WHIP, SO, honors
    (47, "TOR", 1, 2, "4.95", "1.00", 15, "Debut"),
    (48, "TOR / TB", 17, 9, "2.61", "1.02", 209, "Rookie of the Year"),
    (49, "TB", 21, 4, "1.84", "0.90", 244, "Cy Young, All-Star, World Series ring"),
    (50, "TB", 24, 6, "1.64", "0.86", 248, "Cy Young, All-Star, Perfect Game"),
    (51, "TB", 20, 10, "2.77", "1.01", 232, "All-Star, No-Hitter"),
    (52, "TB", 17, 9, "2.07", "0.95", 233, "All-Star"),
    (53, "TB", 18, 8, "2.08", "0.90", 232, "Cy Young, All-Star, Silver Slugger"),
    (54, "TB", 19, 6, "2.38", "0.97", 238, "All-Star"),
    (55, "LOU", 16, 10, "2.66", "1.07", 223, ""),
    (56, "STL", 14, 7, "2.95", "1.05", 208, ""),
    (57, "STL", 17, 4, "2.26", "1.09", 204, "All-Star"),
    (58, "STL", 18, 2, "1.76", "0.89", 201, "Cy Young, All-Star"),
    (59, "STL", 16, 4, "2.21", "1.07", 196, "Cy Young, All-Star"),
    (60, "STL", 16, 10, "2.43", "0.95", 223, "Cy Young, All-Star"),
    (61, "STL", 19, 5, "1.79", "1.01", 168, "Cy Young, All-Star"),
    (62, "STL", 11, 4, "2.80", "1.02", 152, ""),
    (63, "STL", 21, 6, "2.80", "1.04", 192, "All-Star"),
    (64, "STL", 9, 3, "1.99", "0.95", 120, "All-Star"),
]
assert sum(s[2] for s in seasons) == 294, "season wins must match the 294 on his career line"

nodes = [
    P("ST. LOUIS, MO - When the last out of {{opponent and score}} settled into a glove at {{ballpark}}, a 38-year-old "
      "right-hander with a sinker, a curveball, a change up, a slurve and a forkball, which is two more pitches than I have "
      "clean shirts, walked off the mound as the fourth member of the Yount League's 300-win club. Julian Pena went "
      "{{innings pitched, hits, runs, walks, strikeouts}} and the Cardinals dugout did the thing grown men do when they "
      "pretend they are not about to cry."),
    P("Here is the whole club. In 64 seasons, three pitchers had gotten here: Dayton Pickford (336), Torey Owen (331) and "
      "Troy Eischen (315). Jimmie Fernandez and Terrence Jones both stalled at 298, which is the baseball version of "
      "running out of gas in your own driveway. Every member of the club is in the Hall of Fame. Pena will be too. The only "
      "question is whether the voters bother mailing ballots or just send him the plaque."),
    P("We have been writing about this guy since before he could legally rent a car in the game, so we went back through "
      "our own archive to tell the story the way we told it at the time."),
    H("The Kid From Marysville"),
    P("Marysville, California sits where the Feather River and the Yuba River meet, and the town is ringed by levees on "
      "every side, which means it is one of the few places in America that physically cannot get any bigger. Julian Pena "
      "spent his whole childhood proving that rule did not apply to him."),
    P("His father drove a levee patrol truck for the county, which in Marysville is a little like being the town's "
      "lifeguard, and his mother ran operations for one of the biggest peach growers in Yuba County. She still swears her "
      "son's changeup came from tagging along on orchard inspections and learning to toss a ripe peach into a crate "
      "without bruising it. The sinker came from the top of the levee. Julian "
      "spent his summers throwing rocks at the Feather River, and the family story goes that he quit skipping them at age "
      "eleven because the ones that sank were more fun."),
    P("Every year Marysville throws the Bok Kai Parade, the oldest continually held parade in California, and the next day "
      "is Bomb Day, when firecrackers launch good luck rings into the air and the whole town dives for them like a fumble "
      "in the end zone. Locals will tell you the water god Bok Eye has never once let it rain on that parade. Mrs. Pena "
      "will tell you Julian caught a ring on Bomb Day when he was nine, and that is why her son has never had a start "
      "washed out. We tried to check. We could not prove her wrong, and frankly we were afraid to keep asking."),
    P("He pitched at Marysville High, where his junior year scouting report was one sentence long and written on the back "
      "of a Peach Fest flyer by a regional scout who had driven up from Sacramento: Throws five pitches, all of them mean. "
      "The scout kept the flyer. Toronto kept the kid."),
    P("The Blue Jays took Pena first overall in the Season 44 draft. He got hurt in his first professional appearance after "
      "recording exactly one out, and our [[Season 45 Top 100|season-45-top-100-yount-prospects]] named him the No. 1 "
      "prospect in the league anyway, because the potential was, in our words then, sky high. He stayed No. 1 in "
      "[[Season 46|season-46-top-100-yount-prospects]] and again in [[Season 47|season-47-top-100-yount-prospects]], "
      "which is three straight years of everybody in the league asking the Blue Jays what it would take."),
    P("In Season 48 somebody finally found out. Toronto traded him to Tampa Bay for Phil Mattingly, Manuel Escalona and "
      "Sammy Rivera. Pena went 12-3 with a 1.97 ERA the rest of the way and won [[Rookie of the Year|"
      "get-up-get-out-of-here-gone-season-48-post-season-awards]] over Wally Truman, who had 42 homers as a Rule 5 pick "
      "and still lost. That is how good the second half was."),
    H("Six Seasons of Showing Off"),
    P("What came next is a six-year stretch that very few starters in this league have ever matched. In Season 49 he went "
      "21-4 with a 1.84 ERA, won his first [[Cy Young|get-up-get-out-of-here-gone-season-49-post-season-awards]] and "
      "picked up a World Series ring. In Season 50 he went 24-6 with a 1.64 ERA and a 0.86 WHIP, threw a perfect game, "
      "and won the [[Cy Young again|get-up-get-out-of-here-gone-season-50-post-season-awards]]. We called it one of the "
      "greatest starting pitching seasons ever, and the WAR tables agree: Season 49 and Season 50 both came in at 10.1, "
      "two of the ten best seasons a starter has ever had."),
    P("He threw a no-hitter in Season 51. He won a third Cy Young in Season 53 and, because apparently that was not "
      "enough, a Silver Slugger, which is not normally an award pitchers collect. Six straight All-Star teams, Season 49 "
      "through Season 54, and 137 wins before his 30th birthday."),
    H("Louisville, Then Home"),
    P("Before Season 55, Pena and Jaime Mastroianni went to Louisville in a division deal for Timothy Maduro, Parker Myette "
      "and Shawn Hughes, a trade we said at the time had a significant impact on the league. He gave Louisville one "
      "season, 16 wins and a 2.66 ERA, then signed with St. Louis as a free agent in Season 56 for the max."),
    P("The Cardinals got eight seasons and counting. Four straight Cy Young Awards from Season 58 through Season 61 "
      "brought his total to seven. The Season 58 version went 18-2 with a 1.76 ERA, and in that "
      "[[awards post|get-up-get-up-get-outta-here-gone-season-58-post-season-awards]] we did some math out loud. He was "
      "sitting at 202 wins, and we figured he needed another six or seven years to reach 300. He needed six. He got there "
      "at 38, in a season where he made his 13th All-Star team, one shy of Torey Owen's record, with "
      "{{Season 64 line at the time of win 300}}."),
    H("By the Numbers"),
    T([["Pitcher", "Seasons", "Wins"],
       ["Dayton Pickford", "45-61", "336"],
       ["Torey Owen", "44-62", "331"],
       ["Troy Eischen", "24-43", "315"],
       ["Julian Pena", "47-64", "300"]]),
    P("And the long version, one season at a time:"),
    T([["Season", "Team", "W-L", "ERA", "WHIP", "SO", "Honors"]] +
      [[s[0], s[1], "%d-%d" % (s[2], s[3]), s[4], s[5], s[6], s[7]] for s in seasons] +
      [["Career", "", "294-109", "2.30", "0.98", "3,538", ""]]),
    P("The trophy case: Rookie of the Year, seven Cy Young Awards, 13 All-Star teams, a World Series ring, a perfect "
      "game, a no-hitter and a Silver Slugger. Across 3,907 innings his career ERA is 2.30 and his WHIP is 0.98, the "
      "best of any starter in league history. This season he also passed Harry Kline and Dayton Pickford on the career "
      "strikeout list."),
    H("What's Next"),
    P("Pickford's 336 is 36 wins away. At his usual pace that is two more seasons, and the man is 38, with a no-trade "
      "clause and a sinker that apparently never got the memo about aging. Owen's 14 All-Star teams are one summer away. We are not "
      "saying he catches them both. We are saying we would not bet against it, and Macon bets on tennis."),
    P("Congratulations, Julian. Three hundred. Now go get the plaque fitted."),
]

post = {
    "id": "local-pena-300",
    "slug": "julian-pena-300-wins",
    "title": "Three Hundred: Julian Pena Joins the Club",
    "excerpt": ("Julian Pena won his 300th game, the fourth pitcher in Yount League history to get there. We went back "
                "through 16 seasons of our own write-ups to tell the story."),
    "memberId": "675fc381-a039-4aeb-8f5f-0d9b51a3cb58",
    "cats": ["7bbd3885-b4d3-4e88-80e6-54d0bc8d2cee", "44d671cb-8082-431e-ba92-99349df673a7"],
    "tags": ["d71b01a7-764d-4308-953d-75cc2e8c0867"],
    "date": "2026-12-29T00:00:00Z",
    "cover": {"id": "/assets/media/pena-300-graphic.jpg", "width": 1344, "height": 756},
    "draft": True,
    "nodes": nodes,
}
json.dump(post, open("/home/claude/yount-blog/content/posts/julian-pena-300-wins.json", "w"), ensure_ascii=False)
print("written; words:", sum(len(t["textData"]["text"].split()) for n in nodes for t in n.get("nodes", []) if t.get("type") == "TEXT"))
