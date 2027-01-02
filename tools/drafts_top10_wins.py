"""Willie: the ten winningest regular seasons in Yount history, and whether Anaheim or Cincinnati can catch them."""
import json

SLUG = "the-ten-winningest-teams-in-yount-history"
AUTHOR_WILLIE = "675fc381-a039-4aeb-8f5f-0d9b51a3cb58"
CATS = ["7bbd3885-b4d3-4e88-80e6-54d0bc8d2cee", "44d671cb-8082-431e-ba92-99349df673a7"]  # Features & History, Record Book
TAG_S64 = "d71b01a7-764d-4308-953d-75cc2e8c0867"
DRAFT = False


def P(text, bold=None):
    """Paragraph. `bold` is an optional leading phrase rendered bold."""
    nodes = []
    if bold:
        nodes.append({"type": "TEXT", "textData": {"text": bold, "decorations": [{"type": "BOLD"}]}})
    nodes.append({"type": "TEXT", "textData": {"text": text, "decorations": []}})
    return {"type": "PARAGRAPH", "nodes": nodes}


def H(text, level=2):
    return {"type": "HEADING", "headingData": {"level": level},
            "nodes": [{"type": "TEXT", "textData": {"text": text, "decorations": []}}]}


def EMB(html):
    return {"type": "HTML", "htmlData": {"html": html}}


DIV = {"type": "DIVIDER", "dividerData": {}}

CSS = """<style>html,body{margin:0!important;padding:0!important;background:#F3EBDD}
.pj{font-family:Inter,Segoe UI,Arial,sans-serif;width:100%;max-width:940px;margin:0 auto;color:#17202a;-webkit-text-size-adjust:100%;background:#FFFCF5;border-radius:16px;overflow:hidden;border:3px solid #0046AE;box-shadow:0 12px 34px rgba(0,36,91,.24);box-sizing:border-box}
.pjt{width:100%;border-collapse:collapse}
.pjt th.ttl{position:relative;overflow:hidden;background:linear-gradient(135deg,#0046AE 0%,#123D82 58%,#12284B 100%);color:#fff;text-align:left;padding:20px 24px 18px;font-size:25px;font-weight:900;letter-spacing:-.4px;line-height:1.08;border-top:9px solid #FFD451;text-transform:uppercase}
.pjt th.ttl small{display:block;font-size:11px;font-weight:800;letter-spacing:1.8px;color:#FFD451;margin-bottom:6px}
.pjt td.sub{white-space:normal;font-weight:400;background:#FFF8E7;color:#4f5b66;font-size:11.5px;text-align:left;padding:10px 18px;border-top:5px solid #FFD451;border-bottom:3px solid #FFD451;line-height:1.4}
.pjt th{background:#0046AE;color:#FFD451;padding:10px 6px;border-bottom:4px solid #FFD451;font-size:10px;letter-spacing:.55px;text-transform:uppercase;text-align:center;line-height:1.15}
.pjt th.l{text-align:left;padding-left:12px}
.pjt td{border-bottom:1px solid #e8ecef;padding:8px 6px;text-align:center;font-size:13px;font-weight:650;color:#263746;white-space:nowrap}
.pjt td.l{text-align:left;padding-left:12px;font-weight:800;color:#12284B}
.pjt td.w{white-space:normal;text-align:left;font-weight:500;font-size:12px;line-height:1.3}
.pjt td.rk{font-weight:900;color:#0046AE}
.pjt td.hi{background:#FFD451;color:#12284B;font-weight:900}
.pjt td.tm{text-align:left;padding-left:10px;border-left:6px solid var(--accent);box-shadow:inset 4px 0 0 var(--team);color:var(--team);font-weight:800}
.pjt td.ft{white-space:normal;text-align:left;font-weight:500;background:#12284B;color:#E9EEF5;border-top:5px solid #FFD451;padding:12px 18px;font-size:10.5px;line-height:1.45}
@media(max-width:600px){.pj{border-radius:0;box-shadow:none}.pjt td.tm{white-space:normal}.pjt th.ttl{font-size:19px;padding:16px 14px 14px}.pjt td{font-size:12px;padding:7px 4px}.pjt th{font-size:9px;padding:8px 3px}.pjt .m{display:none}.pjt td.w{font-size:11px}}
</style>"""

# Team colors (primary, accent) used on the current site
COL = {
    "ARI": ("#A71930", "#E3D4AD"), "MIL": ("#12284B", "#FFC52F"), "DET": ("#0C2340", "#FA4616"),
    "KC": ("#004687", "#BD9B60"), "HOU": ("#002D62", "#EB6E1F"), "TEX": ("#003278", "#C0111F"),
    "ANA": ("#BA0021", "#003263"), "CIN": ("#C6011F", "#000000"),
}

TOP10 = [
    # rank, season, team, owner, key, W, L, RS, RA, how it ended, champion?
    ("1", 25, "Arizona Diamondbacks", "jb01", "ARI", 125, 37, 942, 512, "Swept 0-4 by Detroit in the NLCS", False),
    ("2", 38, "Milwaukee Brewers", "willsauve", "MIL", 124, 38, 1102, 634, "Won the World Series, 11-2 in the playoffs", True),
    ("T-3", 57, "Milwaukee Brewers", "willsauve", "MIL", 122, 40, 1035, 583, "Won the World Series", True),
    ("T-3", 62, "Milwaukee Brewers", "willsauve", "MIL", 122, 40, 993, 576, "Lost the ALCS 2-4 to Anaheim", False),
    ("5", 26, "Detroit Tigers", "jamier2003", "DET", 121, 41, 873, 484, "Swept 0-3 by the Mets in the NLDS", False),
    ("T-6", 21, "Kansas City Blue Sox", "jb01", "KC", 120, 42, 893, 500, "Lost the NLCS 1-4 to Cincinnati", False),
    ("T-6", 23, "Houston Astros", "ferg63", "HOU", 120, 42, 1036, 583, "Lost the ALCS 3-4 to Chicago", False),
    ("T-6", 40, "Milwaukee Brewers", "willsauve", "MIL", 120, 42, 899, 552, "Lost the ALDS 1-3 to the 79-83 Yankees", False),
    ("T-9", 13, "Texas Cyclones", "tjonesxx", "TEX", 119, 43, 1116, 698, "Won the World Series", True),
    ("T-9", 55, "Milwaukee Brewers", "willsauve", "MIL", 119, 43, 1064, 543, "Lost the World Series 2-4 to Tampa Bay", False),
]

rows = ""
for rk, s, team, owner, key, w, l, rs, ra, end, champ in TOP10:
    p, a = COL[key]
    rows += ("<tr><td class='rk'>%s</td><td>%d</td><td class='tm' style='--team:%s;--accent:%s'>%s</td>"
             "<td class='m'>%s</td><td>%d-%d</td><td class='m'>+%d</td><td class='w%s'>%s</td></tr>") % (
        rk, s, p, a, team, owner, w, l, rs - ra, " hi" if champ else "", end)
TOP_HTML = CSS + (
    "<div class='pj'><table class='pjt'><thead><tr><th colspan='7' class='ttl'><small>THE YOUNT LEAGUE &bull; RECORD BOOK</small>"
    "The Ten Winningest Seasons</th></tr><tr><td colspan='7' class='sub'>Regular-season wins, Seasons 1 through 63, 162-game schedule. "
    "Team names are the names those clubs used at the time.</td></tr>"
    "<tr><th>Rk</th><th>Season</th><th class='l'>Team</th><th class='m'>Owner</th><th>W-L</th><th class='m'>Run Diff</th>"
    "<th class='l'>How It Ended</th></tr></thead><tbody>" + rows +
    "</tbody><tfoot><tr><td colspan='7' class='ft'>Gold: won the World Series. Three of the ten did.</td></tr></tfoot></table></div>")

# Season 64 chase, after 126 games
CHASE = [("Anaheim Angels", "ANA", 97, 29), ("Cincinnati Reds", "CIN", 96, 30)]
crow = ""
for team, key, w, l in CHASE:
    g = w + l
    left = 162 - g
    pace = w / g * 162
    p, a = COL[key]

    def need(t):
        n = t - w
        return "%d-%d" % (n, left - n)
    crow += ("<tr><td class='tm' style='--team:%s;--accent:%s'>%s</td><td>%d-%d</td><td>%.1f</td><td class='m'>%s</td><td>%s</td>"
             "<td class='hi'>%s</td></tr>") % (p, a, team, w, l, pace, need(119), need(125), need(126))
CHASE_HTML = CSS + (
    "<div class='pj'><table class='pjt'><thead><tr><th colspan='6' class='ttl'><small>THE YOUNT LEAGUE &bull; SEASON 64</small>"
    "Chasing 125</th></tr><tr><td colspan='6' class='sub'>Both clubs have played 126 games with 36 to go. Pace is the current "
    "winning percentage over 162 games.</td></tr><tr><th class='l'>Team</th><th>Record</th><th>162-Game Pace</th>"
    "<th class='m'>Top 10 (119 W)</th><th>Tie Record (125)</th><th>Break It (126)</th></tr></thead><tbody>" + crow +
    "</tbody><tfoot><tr><td colspan='6' class='ft'>Needed over the final 36 games. Anaheim is playing .770 ball and needs "
    ".806 to break the record. Cincinnati is at .762 and needs .833.</td></tr></tfoot></table></div>")

nodes = [
    P("WINNER, S.D. We drove eleven hours to file this from a town called Winner because the Yount League has two of them right "
      "now and we wanted to see if the name rubs off. So far it has not. The diner is out of pie."),
    P("Here is why we are here. After 126 games, Anaheim is 97-29 and Cincinnati is 96-30. That is two clubs on pace for the kind "
      "of season this league has seen exactly ten times in 63 years. So we pulled every final standings page since Season 1, found "
      "the ten best regular seasons ever, and went back through the rosters, the awards and the playoff brackets of every one of them."),
    P("What we found should make both clubhouses a little nervous. Of the ten winningest teams in Yount history, three won the "
      "World Series. Three. The other seven lost to somebody with a worse record, and in one case a lot worse."),
    EMB(TOP_HTML),
    H("Are Anaheim and Cincinnati on Pace?"),
    P("Yes for the top ten. No for the record, not quite. The record is 125-37, set by jb01's Arizona Diamondbacks in Season 25. "
      "Anaheim is on pace for 124.7 wins, which is close enough to smell it. Cincinnati is on pace for 123.4. Either pace lands "
      "in third place all time, ahead of three different Milwaukee teams."),
    P("To break the record outright, Anaheim has to go 29-7 the rest of the way and Cincinnati has to go 30-6. Anaheim won 20 "
      "straight before the deadline, so nothing is off the table, but keeping that up for 36 games is a different animal. Getting into the top ten is the easy part: Anaheim needs 22-14 and Cincinnati needs 23-13 to "
      "reach 119."),
    EMB(CHASE_HTML),
    P("Now, the ten. We are counting down, because that is how the TV people do it and we are nothing if not easily influenced."),
    DIV,

    H("T-9. Season 55 Milwaukee Brewers, 119-43"),
    P("This was willsauve's Brewers in the middle of a run that the rest of the American League "
      "still talks about in therapy. Milwaukee scored 1,064 runs and allowed 543, a run differential of plus-521. That is the best "
      "run differential of any team on this list, including the ones ranked above it. The Brewers did not win 119 games by luck. "
      "If anything, they were a little unlucky to stop at 119.", "Background. "),
    P("Josmil Nieves hit .329 with 35 homers and 143 RBI. Nigel Mullin hit .331 with a .428 on-base percentage and 120 RBI, the "
      "year after his first MVP. Luigi Centeno drove in 124. Clayton Crespo hit 31 homers and was just getting warmed up (wait for "
      "No. 3).", "The stars. "),
    P("Torey Owen went 22-6 with a 2.72 ERA and 217 strikeouts and won the AL Cy Young, his fifth. He is in the Hall of Fame now. "
      "Jerome Maya also won 22, Nefi Deduno went 18-4, and Earl Benoit saved 43 games with a 1.93 ERA. Washington's Dick Reese took "
      "the MVP.", "On the mound. "),
    P("Milwaukee swept Los Angeles (90-72) in the ALDS, then needed all seven games to get past a 112-50 Washington team in the ALCS. "
      "Mullin was ridiculous: nine homers and 25 RBI in 16 playoff games. It was not enough. Tampa "
      "Bay (104-58) won the World Series in six.", "The postseason. "),
    P("The best team on paper, by a mile, and the first of several Milwaukee clubs on this list who would like a word with the "
      "playoff format.", "Willie's verdict. "),
    DIV,

    H("T-9. Season 13 Texas Cyclones, 119-43"),
    P("Owner tjonesxx ran the Cyclones in the early days, back when the franchise played in Texas. It is the Kansas City Royals "
      "now. This club won three AL pennants in five years (Seasons 13, 15 and 17), and the Season 13 team was the best of them. It "
      "scored 1,116 runs, the most of any team on this list, and it needed every one, because the staff had a 4.12 ERA, the worst "
      "on this list by a lot.", "Background. "),
    P("Vern Gagne was already a two-time MVP (Seasons 11 and 12) and hit .344/.425/.621 with 43 homers, 151 RBI and 34 steals. "
      "Tom Avery hit 54 homers and drove in 177, still one of the ten biggest RBI totals in league history. Harry Camacho, the "
      "Season 12 Rookie of the Year, added 45 homers. Alex Kelly hit .339 and Max Drese .332. Gagne and Camacho are both in the "
      "Hall of Fame.", "The stars. "),
    P("Nobody from Texas won an MVP, Cy Young or Rookie of the Year in Season 13. Santos Colon of Scottsdale won the MVP. This "
      "lineup had so many guys splitting the votes that the voters just gave up.", "Awards. "),
    P("Philip Thurston went 22-5 and Chien-Ming Yosida went 21-9. Russell Morgan saved 40. The pitching was fine. The pitching "
      "did not have to be more than fine.", "On the mound. "),
    P("Texas swept Hartford in the ALDS, swept Chicago in the ALCS, then beat New Britain in a seven-game World Series. Kelly hit seven homers "
      "in 14 playoff games with a 1.379 OPS, and Benito Machado went 4-0 with a 1.15 ERA. Texas went 11-3 in the playoffs.", "The postseason. "),
    P("The original. They mashed, they won, and they got the ring. Everybody on this list after them should have taken notes.",
      "Willie's verdict. "),
    DIV,

    H("T-6. Season 40 Milwaukee Brewers, 120-42"),
    P("Two years after the Season 38 title (see No. 2), willsauve had another monster. This one won with a little less thunder: "
      "899 runs scored and a plus-347 run differential, the smallest on this list.", "Background. "),
    P("Ringo Schmidt won his second MVP in three years, hitting .305 with 54 homers, 130 RBI and a .663 slugging percentage. "
      "Gerardo Ortiz hit 38 homers with 120 RBI and Yoervis Bennett hit 46. Charles Martin, a future Hall of Famer, went 21-6 with "
      "a 2.87 ERA. Joe Travis went 19-5. Barry Locke, another Hall of Famer, threw 151 innings of relief with a 2.21 ERA and 20 saves.",
      "The stars. "),
    P("Milwaukee drew the New York Yankees in the ALDS. The Yankees were 79-83. That is not a typo. They won their division with a "
      "losing record, won the wild card round, and then beat the 120-win Brewers three games to one. Houston then swept the Yankees "
      "in the ALCS, which tells you everything about the Yankees and nothing about how this happened. Colorado won the World Series.",
      "The postseason. "),
    P("The biggest upset in Yount playoff history, as far as we can tell. We checked. We are still checking. We keep hoping it "
      "changes.", "Willie's verdict. "),
    DIV,

    H("T-6. Season 23 Houston Astros, 120-42"),
    P("Owner ferg63 moved the Austin Express to Houston and kept winning like nothing happened. This Astros team scored 1,036 runs "
      "and allowed 583, a plus-453 run differential.", "Background. "),
    P("Bryce Harding hit .336 with 50 homers and a .661 slugging percentage. William Koskie drove in 141. Edwin MacDougal, the MVP "
      "the year before, hit 49 homers. Albert Urbina, the previous year's Rookie of the Year, hit .310 with 37 homers.", "The stars. "),
    P("Houston had four pitchers win 21 or more games. Four. Saul Estalella went 22-5, Tomas Cordero (a two-time Cy Young winner) "
      "went 22-6, Jimmie Fernandez went 22-6, and Dave Porcello went 21-3 with a 2.30 ERA and won the AL Cy Young. Estalella and "
      "Fernandez are both in the Hall of Fame. Jeff Mahler saved 38.", "On the mound. "),
    P("Houston swept New York (97-65) in the ALDS, then lost a seven-game ALCS to a 99-63 Chicago team that went on to sweep Florida in "
      "the World Series. Harding hit four homers in the playoffs.", "The postseason. "),
    P("When your top four starters win 87 games between them, you are entitled to a parade. Instead they got a Game 7 loss and "
      "a long flight home. ferg63 got his parades anyway: his club won the World Series in Seasons 21, 25 and 26, just not in "
      "the season it won 120.", "Willie's verdict. "),
    DIV,

    H("T-6. Season 21 Kansas City Blue Sox, 120-42"),
    P("Before jb01 set the all-time record in Arizona, he built this club in Kansas City. Same franchise, different zip code. It "
      "is the Arizona Diamondbacks today. The Blue Sox allowed 500 runs all season, a 2.71 team ERA, and scored 893.", "Background. "),
    P("Roland Laroche went 18-1 with a 2.11 ERA and 181 strikeouts and won the NL Rookie of the Year and the Cy Young in the same "
      "season. We would like to see his birth certificate. Juan Ramirez went 22-4. Jack Broome, a two-time Cy Young winner already, "
      "went 17-7 with a 2.88 ERA. Solly Jurrjens saved 47.", "The stars. "),
    P("Jorge Alvarado, the Season 18 MVP, hit 36 homers and drove in 147. Torey Cornejo drove in 133. Ray Coscarart hit .352 and "
      "stole 57 bases. Nobody on the roster hit 40 homers and nobody needed to.", "At the plate. "),
    P("Kansas City beat Montreal in four games in the NLDS, then lost the NLCS to Cincinnati (104-58) in five. Austin, owned by "
      "ferg63, beat Cincinnati in the World Series.", "The postseason. "),
    P("A pitching staff this good should not lose a series in five games. Then again, we should not have had that third corn dog. "
      "Baseball is a cruel game and so is the state fair.", "Willie's verdict. "),
    DIV,

    H("5. Season 26 Detroit Tigers, 121-41"),
    P("jamier2003's Tigers were the NL pennant winners the year before (Season 25), when they swept the all-time record holders "
      "(see No. 1). So they came back angrier and won 121. They allowed 484 runs, the fewest on this list, with a 2.77 team ERA.",
      "Background. "),
    P("Luigi Butera, a Hall of Famer and the MVP in Seasons 24 and 25, hit 40 homers and stole 33 bases. Julio Rodriguez, the "
      "Season 23 MVP and another Hall of Famer, hit .330. Pat Matsumoto drove in 127 and Tommy Stargell had a .403 on-base "
      "percentage.", "The stars. "),
    P("Danys Sivilla went 20-2 with a 1.93 ERA. Marc Sexson went 16-3 with a 1.41 ERA in 166 innings, which is not a real number. "
      "Javier Santana, yet another Hall of Famer, went 18-5 and struck out 241. Detroit did not win a major award. Fausto Tarraga "
      "of the White Sox took the MVP and Atlanta's Dale Omlansky won the Cy Young.", "On the mound. "),
    P("Detroit drew tapotter's New York Mets in the NLDS. The Mets were 88-74. The Mets swept them. Three games, zero Detroit wins, "
      "one very quiet winter. Atlanta won the pennant and ferg63's Houston won the World Series.", "The postseason. "),
    P("Three Hall of Famers, a 1.41 ERA starter and 121 wins, and they went 0-3 in the playoffs. tapotter still owns the Mets. We "
      "assume he still brings it up.", "Willie's verdict. "),
    DIV,

    H("T-3. Season 62 Milwaukee Brewers, 122-40"),
    P("The most recent team on this list and the one Anaheim knows best. Milwaukee scored 993 runs and allowed 576, in a league "
      "where Washington also won 112 games. The American League was not a fun place to be a .500 team that year.", "Background. "),
    P("Domonic Patterson, the Rookie of the Year the season before, won the AL MVP, hitting .337 with 48 homers and 164 RBI. "
      "Marcell Olmedo hit 42 homers with 131 RBI and Albert Bournigal hit .313 with 34 homers and 28 steals. Roderick Hidalgo went "
      "19-5 with a 2.82 ERA and won the AL Cy Young. Yordano Rijo went 19-5 and struck out 186, and Onelki Bueno won 20.", "The stars. "),
    P("Milwaukee got past Boston (96-66) in a five-game ALDS, then lost the ALCS in six to Anaheim, a 97-65 wild card. Hidalgo had a 1.61 "
      "ERA over 28 playoff innings and still could not stop it. Anaheim went on to beat Colorado in the World Series.", "The postseason. "),
    P("The MVP, the Cy Young and 122 wins, and the ring went to a wild card. Anaheim fans, if you are reading this, the shoe is "
      "on your foot now. It is a very nice shoe. Be careful in it.", "Willie's verdict. "),
    DIV,

    H("T-3. Season 57 Milwaukee Brewers, 122-40"),
    P("The Brewers scored 1,035 runs and allowed 583. This is the one willsauve keeps on the mantel.", "Background. "),
    P("Nigel Mullin won the AL MVP, his third, hitting .342/.455/.617 with 36 homers. Clayton Crespo hit 51 homers and drove in "
      "157. Rolando Cleto had a .428 on-base percentage and stole 40 bases.", "The stars. "),
    P("Freeman Powell went 21-0. Twenty-one wins, zero losses. We have lost more games of cribbage this month. Torey Owen went "
      "21-3 with a 2.68 ERA and Jerome Maya went 19-3. St. Louis's Ricardo Guillen won the Cy Young anyway, which we assume "
      "required a lawyer.", "On the mound. "),
    P("Milwaukee beat the Yankees (98-64) in four, St. Louis (93-69) in six and Tampa Bay (100-62) in five to win the World Series. "
      "Rijo went 3-0 with a 0.36 ERA over 25 playoff innings, and Bournigal hit seven postseason homers.", "The postseason. "),
    P("The complete package. A 21-0 pitcher, a three-time MVP, a 51-homer guy and a ring. If you are going to win 122, this is "
      "how you finish the job.", "Willie's verdict. "),
    DIV,

    H("2. Season 38 Milwaukee Brewers, 124-38"),
    P("The first great willsauve team. These Brewers hit 329 homers, the "
      "most of any team on this list, and scored 1,102 runs.", "Background. "),
    P("Ringo Schmidt won the AL MVP with 55 homers, 150 RBI and a .629 slugging percentage. Johnnie Andrews hit .328 with 44 "
      "homers and 130 RBI. Frank Dickey, a catcher who is now in the Hall of Fame, hit .341 with a .451 on-base percentage. "
      "Gerardo Ortiz added 37 homers.", "The stars. "),
    P("Fausto Tarasco went 22-3. Charles Martin went 17-7 and Bert Hartley 17-6. Barry Locke threw 115.2 innings out of the "
      "bullpen with a 2.49 ERA and 27 saves. Martin and Locke both made the Hall.", "On the mound. "),
    P("Milwaukee beat Texas (96-66) in four in the ALDS, beat a 100-win Los Angeles team in five in the ALCS, and swept Seattle in the "
      "World Series. Dickey hit five homers and drove in 21 in 13 playoff games, with a 1.316 OPS. The Brewers went 11-2, the best "
      "postseason record of any team on this list.", "The postseason. "),
    P("Of the ten winningest teams ever, this is the best one. It did not lose a postseason series and barely lost a postseason "
      "game. If Anaheim or Cincinnati want to be remembered like this, they will need more than 124 wins. They will need the "
      "other part too.", "Willie's verdict. "),
    DIV,

    H("1. Season 25 Arizona Diamondbacks, 125-37"),
    P("The record. jb01 built the Kansas City juggernaut at No. 6, moved the franchise to Arizona, won 118 in Season 23 and 116 in "
      "Season 24, and then won 125. Arizona scored 942 runs and allowed 512, with a 2.89 team ERA.", "Background. "),
    P("Gorkys Martis hit 52 homers and drove in 146. He went on to win the MVP in Season 28 and is in the Hall of Fame. Jorge "
      "Alvarado, the MVP in Seasons 18 and 22, hit .312 with 32 homers and 123 RBI. Aramis Morales, the Season 23 Rookie of the "
      "Year, hit 38 homers and Jeff Burns hit 41.", "The stars. "),
    P("Shin-Soo Kuo won the NL Cy Young, going 20-8 with a 2.51 ERA and 240 strikeouts in 254.2 innings. Tony Barrios, already a "
      "three-time Cy Young winner, went 21-4. Roland Laroche went 18-3 and Alex Seanez saved 43.", "On the mound. "),
    P("Arizona swept Atlanta in the NLDS. Then it ran into Detroit, a 116-46 team, in the NLCS and got swept itself. Four games, no "
      "wins. Burns hit five homers in the playoffs and Kuo had a 1.84 ERA, and it did not matter. Detroit lost the World Series to "
      "Houston in six.", "The postseason. "),
    P("The most wins in league history and a 3-4 playoff record. It was also the bad luck of sharing a league with a 116-win "
      "team. The record has stood for 39 seasons. Anaheim and Cincinnati can go after it. We would suggest they also go after the "
      "part where you win in the playoffs.", "Willie's verdict. "),
    DIV,

    H("What It Means for Anaheim and Cincinnati"),
    P("Three rings in ten tries. The ten best regular seasons in Yount history lost to a 79-83 team, an 88-74 team, a 93-69 team "
      "and a 97-65 wild card, among others. The playoffs do not care how many you won. They care how many you win in a week."),
    P("There is a pattern in the three that won it all, Texas in Season 13 and Milwaukee in Seasons 38 and 57. Each had one hitter "
      "who caught fire in the playoffs (Kelly, Dickey and Bournigal), and two of them had an arm that stopped giving up runs at "
      "the right time (Machado and Rijo). Anaheim and Cincinnati will need the same. First they have 36 games to chase 125, and "
      "then a bracket to survive."),
    P("We will be in Winner, S.D., waiting on pie."),
    DIV,
    P("Sam \"No Spell Check\" Willie covers the Yount League for Get Up, Get Up, Get Outta Here Gone. Records are from the "
      "WhatIfSports standings, playoff brackets, player statistics and almanac, Seasons 1 through 63. Season 64 records are through "
      "game 126."),
]

post = {
    "id": "local-top10-wins",
    "slug": SLUG,
    "title": "The Ten Winningest Teams in Yount History (and Why Only Three Got Rings)",
    "excerpt": ("WINNER, S.D. Anaheim is 97-29 and Cincinnati is 96-30. We went back through all 63 seasons to find the ten "
                "best regular seasons ever, how they were built and how they did in the playoffs. Only three won the World Series."),
    "memberId": AUTHOR_WILLIE,
    "cats": CATS,
    "tags": [TAG_S64],
    "date": "2027-01-02T18:30:00Z",
    "cover": {"id": "/assets/media/top10-wins-swept.jpg", "width": 1344, "height": 756},
    "draft": DRAFT,
    "nodes": nodes,
}
json.dump(post, open("content/posts/%s.json" % SLUG, "w"), ensure_ascii=False, indent=1)
print("wrote", SLUG, len(nodes))
