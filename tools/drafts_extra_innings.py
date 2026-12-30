"""Draft: Pomeroy James on the Season 64 extra-innings rule. Data from all 1,856 Season 64 regular-season box scores
(through 116 games per team) and WIS team pitching totals for Seasons 54-64."""
import json
import re


def runs(text):
    out = []
    for part in re.split(r"(\*\*.+?\*\*)", text):
        if not part:
            continue
        deco = []
        if part.startswith("**"):
            part, deco = part[2:-2], [{"type": "BOLD"}]
        out.append({"type": "TEXT", "textData": {"text": part, "decorations": deco}})
    return out


def P(t):
    return {"type": "PARAGRAPH", "nodes": runs(t)}


def H(t):
    return {"type": "HEADING", "headingData": {"level": 2}, "nodes": runs(t)}


def T(rows):
    return {"type": "TABLE", "nodes": [{"type": "TABLE_ROW", "nodes": [
        {"type": "TABLE_CELL", "nodes": [P(str(c))]} for c in r]} for r in rows]}


NAMES = {"ARI": "Arizona", "ATL": "Atlanta", "BAL": "Baltimore", "BOS": "Boston", "CH1": "Chicago Cubs",
         "CH2": "Chicago White Sox", "CIN": "Cincinnati", "CLE": "Cleveland", "COL": "Colorado", "DET": "Detroit",
         "FLA": "Florida", "HOU": "Houston", "KC": "Kansas City", "LA": "Los Angeles", "LAA": "Anaheim",
         "LOU": "Louisville", "MIL": "Milwaukee", "MIN": "Minnesota", "MON": "Montreal", "NY1": "New York Yankees",
         "NY2": "New York Mets", "PHI": "Philadelphia", "PIT": "Pittsburgh", "SAC": "Sacramento", "SD": "San Diego",
         "SEA": "Seattle", "SF": "San Francisco", "STL": "St. Louis", "TB": "Tampa Bay", "TEX": "Texas",
         "TOR": "Toronto", "WAS": "Washington"}

# team, extra games, W-L, ended 10/11/12+, extra half-innings pitched, pitchers brought in during extras,
# pitches per extra game, pitches per regulation game
TEAMS = """SEA,17,8-9,14,3,0,20,15,160,139
STL,16,9-7,10,5,1,23,13,157,134
BAL,15,7-8,8,5,2,25,14,159,139
CH1,14,8-6,7,5,2,24,14,162,137
TEX,14,6-8,10,3,1,19,12,160,153
CLE,13,6-7,9,4,0,17,10,160,139
TB,13,7-6,10,3,0,16,11,147,136
BOS,13,7-6,7,5,1,20,3,155,136
SD,13,7-6,10,3,0,16,6,156,133
MIN,13,8-5,10,2,1,17,11,155,147
LA,13,8-5,6,7,0,20,12,163,143
PHI,12,7-5,6,6,0,18,9,170,141
NY1,12,5-7,10,2,0,14,11,160,143
WAS,12,4-8,7,3,2,19,16,163,139
COL,11,7-4,6,3,2,19,13,166,140
ARI,11,4-7,8,1,2,16,11,153,142
ATL,11,5-6,9,2,0,13,6,151,139
KC,11,6-5,7,3,1,16,8,159,136
CH2,10,4-6,9,0,1,12,7,154,136
LAA,10,4-6,7,3,0,13,11,159,134
FLA,10,5-5,9,1,0,11,6,159,143
DET,10,4-6,8,1,1,13,6,150,138
TOR,10,4-6,8,2,0,12,7,158,144
SAC,10,3-7,6,2,2,16,8,153,141
CIN,9,6-3,6,1,2,14,6,152,134
MON,9,4-5,9,0,0,9,6,145,142
NY2,9,2-7,7,2,0,11,7,154,138
PIT,9,8-1,4,5,0,14,8,154,135
LOU,8,2-6,5,2,1,13,8,160,141
HOU,7,6-1,4,2,1,11,8,157,141
MIL,7,5-2,5,1,1,10,4,159,148
SF,6,3-3,5,1,0,7,5,161,144"""
teams = [r.split(",") for r in TEAMS.splitlines()]

THIRD = """TOR,200,139,69.5,64,75.0,136,66.9
MIN,178,118,66.3,42,81.0,136,61.8
CH2,178,117,65.7,46,76.1,132,62.1
MIL,218,141,64.7,74,66.2,144,63.9
HOU,186,120,64.5,67,76.1,119,58.0
KC,231,148,64.1,82,68.3,149,61.7
LAA,231,147,63.6,67,74.6,164,59.1
ATL,174,110,63.2,49,81.6,125,56.0
NY1,147,92,62.6,41,65.9,106,61.3
ARI,169,105,62.1,51,66.7,118,60.2
COL,225,139,61.8,75,76.0,150,54.7
TEX,206,127,61.7,72,77.8,134,53.0
CH1,163,100,61.3,57,77.2,106,52.8
SF,186,114,61.3,50,78.0,136,55.1
CLE,203,123,60.6,55,61.8,148,60.1
CIN,175,106,60.6,54,74.1,121,54.5
FLA,153,92,60.1,60,71.7,93,52.7
WAS,182,109,59.9,55,78.2,127,52.0
MON,189,112,59.3,42,73.8,147,55.1
BAL,178,105,59.0,49,73.5,129,53.5
LA,188,111,59.0,39,84.6,149,52.3
BOS,186,107,57.5,64,67.2,122,52.5
SEA,190,109,57.4,47,70.2,143,53.1
PHI,171,98,57.3,35,71.4,136,53.7
PIT,173,98,56.6,47,61.7,126,54.8
NY2,189,106,56.1,39,76.9,150,50.7
SAC,221,121,54.8,65,75.4,156,46.2
LOU,145,79,54.5,45,77.8,100,44.0
SD,202,110,54.5,45,64.4,157,51.6
TB,173,93,53.8,50,68.0,123,48.0
STL,154,81,52.6,44,75.0,110,43.6
DET,172,81,47.1,56,64.3,116,38.8"""
third = [r.split(",") for r in THIRD.splitlines()]
assert sum(int(r[1]) for r in third) == 5936 and sum(int(r[2]) for r in third) == 3558
assert sum(int(r[4]) for r in third) == 1728 and sum(int(r[6]) for r in third) == 4208

# checks against the league totals pulled from the box scores
assert sum(int(t[1]) for t in teams) == 358            # 179 games x 2 teams
assert sum(int(t[6]) for t in teams) == 498            # extra half-innings
assert sum(int(t[7]) for t in teams) == 292            # pitchers entering in extras
assert sum(int(t[2].split("-")[0]) for t in teams) == 179
assert sum(int(t[3]) for t in teams) == 2 * 123 and sum(int(t[4]) for t in teams) == 2 * 44
assert sum(int(t[5]) for t in teams) == 2 * 12

IPG = {54: 8.9814, 55: 8.9621, 56: 8.9767, 57: 8.9763, 58: 8.9575, 59: 8.9889, 60: 8.9819, 61: 8.9599,
       62: 8.9761, 63: 8.9583, 64: 8.9045}
old = sum(IPG[s] for s in range(54, 64)) / 10            # 8.9719
base = 8.7848                                            # S64 innings per team-game outside extras (box scores)
old_ex, new_ex = old - base, 0.1196
cut = 1 - new_ex / old_ex
t = 0.550                                                # share of regulation innings where both teams scored the same
exp_len = 1 / (1 - t)

nodes = [
    P("EDINBURG, TX - Every extra inning in the Yount League now starts with a runner standing on second base. The rule "
      "is new this season and it mirrors the one the real big leagues use, so we wanted to know two things: are games "
      "actually ending sooner, and what is it doing to pitching staffs? We went through every regular-season box score "
      "this season, all 1,856 of them through 116 games per team, and compared what we found with ten seasons of league "
      "pitching totals."),
    P("The short version: extra-inning games are ending much faster, the runner on second roughly doubles the chance "
      "of scoring, and even a short extra-inning game still costs a bullpen an extra pitcher and about 17 pitches."),
    H("How Often and How Long"),
    T([["", "Season 64"],
       ["Regular-season games", "1,856"],
       ["Went to extra innings", "179 (9.6%)"],
       ["Ended in the 10th", "123 (68.7%)"],
       ["Ended in the 11th", "44 (24.6%)"],
       ["Ended in the 12th", "10 (5.6%)"],
       ["Ended in the 13th", "2 (1.1%)"],
       ["Average extra innings per extra-inning game", "1.39"],
       ["Longest games", "13 innings, twice"]]),
    P("Nobody has gone past 13 innings this season. The two longest games were the Cubs' 6-5 win at Baltimore and "
      "Colorado's 7-6 win at Louisville, both 13 innings. Every one of the 498 extra half-innings played so far started "
      "with the runner on second, so the rule has been in force in every game."),
    H("Why Games End Faster"),
    T([["", "Innings 1 to 9", "Extra innings"],
       ["Half-innings with at least one run", "27.5%", "53.8%"],
       ["Runs per half-inning", "0.52", "0.94"]]),
    P("Here is the whole idea in one table. In a normal inning, a team scores about a quarter of the time. Put a runner on "
      "second before the first pitch and that jumps to more than half. A single usually scores him, and a ground ball to the "
      "right side followed by a fly ball can do it without a hit at all. When both teams are more likely to score, it becomes "
      "much more likely that one of them scores and the other does not, and that is how a tie game ends."),
    H("What It Would Have Looked Like Without the Rule"),
    P("We can estimate the old way using this season's own regulation innings. In 55.0% of innings one through nine, the "
      "two teams scored the same number of runs, usually zero to zero. Without a free runner, every extra inning is just "
      "another one of those innings, so a tie game keeps going 55% of the time."),
    T([["", "Without the runner (estimate)", "Season 64 actual"],
       ["Average extra innings per game", "%.1f" % exp_len, "1.4"],
       ["Ended in the 10th", "45%", "69%"],
       ["Reached the 12th", "%.0f%%" % (100 * t ** 2), "7%"],
       ["Reached the 13th", "%.0f%%" % (100 * t ** 3), "1%"]]),
    P("Under the old rules, we would expect about one in six extra-inning games to reach the 13th inning. This season it "
      "has happened twice in 179."),
    H("Checking It Against History"),
    P("Box scores from past seasons are no longer available, but WIS keeps every team's innings pitched, and extra "
      "innings show up there. A team that plays a 12-inning game pitches 12 innings instead of 9."),
    T([["Season", "Innings pitched per team per game"]] +
      [[s, "%.3f" % IPG[s]] for s in range(54, 65)]),
    P("Seasons 54 through 63 all landed between 8.96 and 8.99 innings per game. Season 64 is at 8.90, the lowest in "
      "the group by a wide margin. The box scores tell us that this season, regulation play accounts for 8.785 innings per "
      "team per game and extras add 0.120. If regulation play looked about the same in past seasons, which is a fair "
      "assumption since the rest of the game did not change, extras used to add about %.3f innings per team per game. "
      "That is %.0f%% fewer extra innings this season." % (old_ex, 100 * cut)),
    P("Over a full 162-game season, that works out to about %d fewer extra innings across the league, or roughly %d "
      "fewer innings for every pitching staff. Both methods agree: our estimate from this season's regulation innings "
      "predicted about %.2f extra innings per team per game without the rule, close to the %.2f we measured from past "
      "seasons." % (round((old_ex - new_ex) * 5184, -1), round((old_ex - new_ex) * 162), 0.096 * exp_len, old_ex)),
    H("The Pitching Tax"),
    P("Shorter is not the same as free. Even with games ending sooner, an extra-inning game is still much harder on a "
      "staff than a nine-inning game."),
    T([["Per team, per game", "Nine-inning games", "Extra-inning games"],
       ["Pitches thrown", "140", "157"],
       ["Pitchers used", "2.95", "3.93"],
       ["Bullpen innings", "2.96", "4.26"]]),
    P("That is one more pitcher and about 17 more pitches every time a game goes to extras. Managers brought in 292 new "
      "pitchers during extra innings this season, or about one for every two extra half-innings. The marathons were "
      "worse: in Colorado's 13-inning win at Louisville, the two staffs threw 194 and 221 pitches, and in the Cubs' "
      "13-inning win at Baltimore each side used six pitchers."),
    H("Team by Team"),
    P("Some staffs have absorbed a lot more of this than others. Seattle leads the league with 17 extra-inning games, "
      "and Baltimore has pitched the most extra half-innings at 25. San Francisco has played only six. Pittsburgh is 8-1 "
      "in extras and Houston is 6-1, while the Mets are 2-7 and Louisville is 2-6."),
    T([["Team", "Extra games", "Record", "10 / 11 / 12+", "Extra half-innings pitched", "Pitchers used in extras",
        "Pitches per extra game"]] +
      [[NAMES[r[0]], r[1], r[2], "%s / %s / %s" % (r[3], r[4], r[5]), r[6], r[7], r[8]] for r in teams]),
    P("How to read it: extra half-innings pitched counts the extra frames each team's staff had to cover. Pitchers used "
      "in extras counts new pitchers brought into the game after the ninth, so a closer who started the 10th and finished "
      "the game counts as one."),
    H("Home and Road"),
    P("One more wrinkle. Home teams have won 49.5% of all games this season but only 46.9% of extra-inning games, 84 "
      "wins in 179. Batting last used to be a clear edge in extras, since the home team knew exactly what it needed. "
      "With a runner on second, the road team gets the first crack at the free runner and can put up a crooked number "
      "before the home team ever bats. It is a small sample, so we will keep an eye on it."),
    H("What It Means"),
    P("For fans, extra-inning games are now usually a one-inning sprint: about seven in ten end in the 10th. For "
      "managers, the long extra-inning marathon is close to extinct, and over a full season each staff saves about "
      "%d innings. But the cost has moved, not vanished. Every extra-inning game still burns a reliever and a chunk of "
      "pitches, and with runners starting on second, a team needs its best short reliever ready for the 10th, not just "
      "the ninth." % round((old_ex - new_ex) * 162)),
    H("A Reader Asks"),
    P("After this post went up, tapotter of the Mets asked in the World Chat whether any of our data shows how often a "
      "runner on third scores with less than two outs. It is a great question for this post, because that is exactly "
      "where the runner on second is trying to get. WIS does not publish it, but every box score marks which bases are "
      "occupied after each play, so we rebuilt the bases and outs for all 1,872 games played through 117 per team."),
    T([["Runner reaches third with", "Times", "Scored", "Rate"],
       ["No outs", "1,728", "1,256", "72.7%"],
       ["One out", "4,208", "2,302", "54.7%"],
       ["Less than two outs, total", "5,936", "3,558", "59.9%"]]),
    P("So a runner on third with less than two outs scores about six times in ten, and nearly three times in four with "
      "nobody out. That explains a lot about extra innings. The free runner starts on second, and one ground ball to the "
      "right side moves him to third with one out, where he scores a little better than half the time. A bunt or a "
      "productive out in the 10th trades an out for a better chance at that one run, which is usually all a team needs."),
    P("The team spread is wider than you might expect. Toronto brings that runner home 69.5% of the time, and Detroit "
      "only 47.1%."),
    T([["Team", "Runner on third, less than 2 outs", "Scored", "Rate", "No outs", "One out"]] +
      [[NAMES[r[0]], r[1], r[2], r[3] + "%", r[5] + "%", r[7] + "%"] for r in third]),
    P("How we counted: a runner counts once, when he first reaches third with less than two outs, and then he either "
      "scores, is put out or is stranded. Our rebuilt runs match the official line scores in 99.97% of half-innings, so "
      "the bases-and-outs rebuild is tight. Thanks to tapotter for the question. Keep them coming."),
    P("We will update these numbers when the regular season ends."),
]

post = {
    "id": "local-extra-innings-s64",
    "slug": "season-64-extra-innings-runner-on-second",
    "title": "The Runner on Second: How the New Extra-Innings Rule Is Changing Yount",
    "excerpt": ("We went through all 1,856 Season 64 box scores. Extra-inning games are ending much faster, but every one "
                "still costs a bullpen an extra pitcher."),
    "memberId": "6674b7e6-9e39-456e-8c6d-99783f53de6c",
    "cats": ["7bbd3885-b4d3-4e88-80e6-54d0bc8d2cee"],
    "tags": ["d71b01a7-764d-4308-953d-75cc2e8c0867"],
    "date": "2026-12-30T00:00:00Z",
    "cover": {"id": "/assets/media/extra-innings-s64-cover.jpg", "width": 1536, "height": 1024},
    "draft": False,
    "nodes": nodes,
}
json.dump(post, open("content/posts/season-64-extra-innings-runner-on-second.json", "w"), ensure_ascii=False)
print("ok", round(old, 4), round(old_ex, 4), round(cut, 3), round(exp_len, 2), round((old_ex - new_ex) * 5184), round((old_ex - new_ex) * 162, 1))
