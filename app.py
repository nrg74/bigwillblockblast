import json
import random
import streamlit as st

st.set_page_config(page_title="Block Blast", page_icon="🧱", layout="wide")

CAMPAIGNS = ["Neon Garden", "Crystal Caverns", "Solar Foundry", "Moonlit Circuit",
             "Ember Archives", "Aurora Vault", "Quantum Reef", "Starfall Citadel",
             "Obsidian Orbit", "Prism Nexus", "Singularity Crown"]
SHAPES = [
    [(0,0),(1,0),(2,0),(3,0)], [(0,0),(0,1),(0,2),(1,2)],
    [(0,0),(1,0),(0,1),(1,1)], [(0,0),(1,0),(2,0),(1,1)],
    [(1,0),(2,0),(0,1),(1,1)], [(1,0),(0,1),(1,1),(2,1),(1,2)],
    [(0,0),(1,0),(2,0),(2,1),(2,2)], [(0,0),(0,1),(0,2)],
    [(0,0),(1,0),(2,0),(0,1),(0,2)], [(0,0),(1,0),(1,1),(2,1)],
]
COLORS = ["#38bdf8","#f472b6","#a78bfa","#34d399",
          "#fb923c","#facc15","#60a5fa","#fb7185"]
ICONS = dict(zip(COLORS, ["🟦","🩷","🟪","🟩","🟧","🟨","🔹","🟥"]))
OBJECTIVES = ["SCORE SPRINT","GEM HUNT","ZONE BREAK",
              "LINE QUOTA","TREASURE RUN","COMBO CHALLENGE"]
ZONES = [(0,4,0,4,"NORTHWEST"),(0,4,4,8,"NORTHEAST"),
         (4,8,0,4,"SOUTHWEST"),(4,8,4,8,"SOUTHEAST")]

st.markdown("""
<style>
.stApp{background:radial-gradient(circle at 10% 0%,#162746,transparent 30%),
linear-gradient(145deg,#080d19,#101a2e 58%,#0b1020);color:#f1f5f9}
[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1160px;padding-top:1rem}
div[data-testid="stButton"]>button{border:1px solid #31425f;border-radius:12px;
color:#f1f5f9;background:linear-gradient(145deg,#18253d,#111b2d);
min-height:2.45rem;font-weight:650}
div[data-testid="stButton"]>button:hover{border-color:#38bdf8;color:white}
div[data-testid="stButton"]>button[kind="primary"]{
background:linear-gradient(135deg,#2563eb,#0e7490);border-color:#38bdf8}
.hero{text-align:center;padding:.7rem 0 .3rem}
.eyebrow{color:#38bdf8;text-transform:uppercase;font-size:.77rem;
font-weight:800;letter-spacing:.18em}
.subtitle,.hint{color:#94a3b8}
.panel{padding:.85rem 1rem;border-radius:16px;border:1px solid #273752;
background:rgba(17,26,45,.92);margin:.35rem 0 .7rem}
.goal-title{color:#f1f5f9;font-size:.85rem;font-weight:800}
.goal-copy{color:#b7c4d8;font-size:.9rem;margin-top:.25rem}
.piece-art{min-height:3.5rem;text-align:center;line-height:1.15;
font-size:1.2rem;padding:.3rem}
.fx{display:inline-block;padding:.45rem .9rem;margin:.1rem 0 .5rem;
border:1px solid #3b82f6;border-radius:999px;color:#e0f2fe;background:#14233d;
animation:pop .42s cubic-bezier(.2,.8,.2,1)}
@keyframes pop{0%{opacity:0;transform:scale(.7) translateY(8px)}
65%{opacity:1;transform:scale(1.08) translateY(-2px)}
100%{opacity:1;transform:scale(1) translateY(0)}}
</style>""", unsafe_allow_html=True)


def fresh():
    return {"screen":"menu","mode":None,"high":0,"bank":0,"unlock":1,
            "campaign":1,"level":1,"all_done":False,"resume":None,"effect":None}


if "block_blast" not in st.session_state:
    st.session_state.block_blast = fresh()
g = st.session_state.block_blast


def spec_for(c, lv):
    n, d = (c-1)*100+lv, (c-1)*100+lv-1
    kind = ("score","gems","zone","lines","hybrid","combo")[(lv-1)%6]
    s = {"kind":kind,"moves":max(12,20-d//16),"name":OBJECTIVES[(lv-1)%6]}
    if kind == "score": s["score"] = 55+min(145,int(d*1.15))
    elif kind == "gems": s["gems"] = 2+min(6,d//18)
    elif kind == "zone":
        s["zone_goal"] = 6+min(22,d//5); s["zone"] = ZONES[(n-1)%4]
    elif kind == "lines": s["lines"] = 2+min(8,d//14)
    elif kind == "hybrid":
        s["score"] = 35+min(95,d); s["gems"] = 1+min(4,d//25)
    else: s["combo"] = 2+min(1,d//45)
    return s


def deal():
    return [{"shape":random.choice(SHAPES),"color":random.choice(COLORS)}
            for _ in range(3)]


def checkpoint():
    if g.get("screen") != "game" or g.get("mode") != "campaign": return
    g["campaign"], g["level"] = g["campaign"], g["level"]
    g["resume"] = {
        "board":g["board"],"pieces":g["pieces"],"score":g["score"],
        "moves":g["moves"],"gems":[list(x) for x in g["gems"]],
        "gem_count":g["gem_count"],"zone_count":g["zone_count"],
        "lines_done":g["lines_done"],"combo_best":g["combo_best"],
        "selected":g["selected"],"status":g["status"],
        "campaign":g["campaign"],"level":g["level"],
    }


def start(mode, campaign=None, level=None, snap=None):
    c = campaign or g["campaign"]
    lv = level or g["level"]
    g.update(screen="game",mode=mode,score=0,
             board=[[None]*8 for _ in range(8)],pieces=deal(),selected=None,
             status="Select a piece, then click a board cell.",effect=None,
             moves=0,lines_done=0,combo_best=0,gem_count=0,zone_count=0,
             gems=set(),zone=None,zone_cells=set(),result=None)
    if mode == "endless":
        g["campaign"],g["level"],g["spec"] = None,None,None
        return

    g["campaign"],g["level"],g["spec"] = c,lv,spec_for(c,lv)
    s = g["spec"]
    if s["kind"] in ("gems","hybrid"):
        rng = random.Random(c*100003+lv*8731+41)
        g["gems"] = set(rng.sample([(r,col) for r in range(8)
                                    for col in range(8)],min(12,s["gems"]+2)))
    if s["kind"] == "zone":
        g["zone"] = s["zone"]
        r0,r1,c0,c1,_ = g["zone"]
        g["zone_cells"] = {(r,col) for r in range(r0,r1)
                           for col in range(c0,c1)}
    if snap:
        try:
            board,pieces = snap["board"],snap["pieces"]
            if len(board)!=8 or any(len(row)!=8 for row in board) or len(pieces)!=3:
                raise ValueError
            g["board"],g["pieces"] = board,pieces
            g["score"] = int(snap.get("score",0))
            g["moves"] = int(snap.get("moves",0))
            g["gems"] = {tuple(x) for x in snap.get("gems",[])}
            g["gem_count"] = int(snap.get("gem_count",0))
            g["zone_count"] = int(snap.get("zone_count",0))
            g["lines_done"] = int(snap.get("lines_done",0))
            g["combo_best"] = int(snap.get("combo_best",0))
            g["status"] = snap.get("status","Progress restored.")
            i = snap.get("selected")
            if i in (0,1,2) and g["pieces"][i]: g["selected"] = i
        except (KeyError,TypeError,ValueError,IndexError):
            g["board"],g["pieces"],g["gems"] = [[None]*8 for _ in range(8)],deal(),set()
            g["status"] = "Save couldn't be restored; level restarted."
    else:
        g["resume"] = None
        if g["all_done"]: g["all_done"] = False
    g["campaign"],g["level"] = c,lv
    checkpoint()


def fits(shape,r,c):
    return all(0<=r+dy<8 and 0<=c+dx<8 and
               g["board"][r+dy][c+dx] is None for dx,dy in shape)


def any_move():
    return any(fits(p["shape"],r,c) for p in g["pieces"] if p
               for r in range(8) for c in range(8))


def goal_done():
    if g["mode"] != "campaign": return False
    s = g["spec"]
    return {
        "score":g["score"]>=s.get("score",10**9),
        "gems":g["gem_count"]>=s.get("gems",10**9),
        "zone":g["zone_count"]>=s.get("zone_goal",10**9),
        "lines":g["lines_done"]>=s.get("lines",10**9),
        "hybrid":g["score"]>=s.get("score",10**9) and
                 g["gem_count"]>=s.get("gems",10**9),
        "combo":g["combo_best"]>=s.get("combo",10**9),
    }[s["kind"]]


def win_level():
    g["screen"],g["completed_c"],g["completed_l"] = "result",g["campaign"],g["level"]
    g["bank"] += 2+g["level"]//10
    g["resume"] = None
    if g["level"] < 100:
        g["campaign"],g["level"],g["result"] = g["campaign"],g["level"]+1,"win"
    elif g["campaign"] < 11:
        g["campaign"],g["level"] = g["campaign"]+1,1
        g["unlock"] = max(g["unlock"],g["campaign"])
        g["result"] = "win"
    else:
        g["campaign"],g["level"],g["all_done"],g["result"] = 11,100,True,"complete"


def advance():
    if all(p is None for p in g["pieces"]): g["pieces"] = deal()
    if g["mode"] == "campaign":
        if goal_done(): win_level()
        elif g["moves"] >= g["spec"]["moves"]:
            g.update(screen="result",result="loss",status="Out of moves.",resume=None)
        elif not any_move():
            g.update(screen="result",result="loss",status="No pieces fit.",resume=None)
        else: checkpoint()
    elif not any_move():
        g.update(screen="result",result="endless",status="No pieces fit.")


def place(r,c):
    i = g["selected"]
    if i is None:
        g["status"] = "Select a piece first."; return
    p = g["pieces"][i]
    if not p or not fits(p["shape"],r,c):
        g["status"] = "That piece doesn't fit there."; return
    for dx,dy in p["shape"]: g["board"][r+dy][c+dx] = p["color"]
    g["score"] += len(p["shape"])
    g["pieces"][i],g["selected"] = None,None
    if g["mode"] == "campaign": g["moves"] += 1

    rows = [r0 for r0 in range(8)
            if all(g["board"][r0][c0] is not None for c0 in range(8))]
    cols = [c0 for c0 in range(8)
            if all(g["board"][r0][c0] is not None for r0 in range(8))]
    if rows or cols:
        cells = {(r0,c0) for r0 in rows for c0 in range(8)}
        cells.update((r0,c0) for c0 in cols for r0 in range(8))
        found,zone_hits = len(g["gems"]&cells),len(g["zone_cells"]&cells)
        lines = len(rows)+len(cols)
        for rr in rows:
            for cc in range(8): g["board"][rr][cc] = None
        for cc in cols:
            for rr in range(8): g["board"][rr][cc] = None
        g["gems"].difference_update(cells)
        g["gem_count"] += found
        g["bank"] += found
        g["zone_count"] += zone_hits
        g["lines_done"] += lines
        g["combo_best"] = max(g["combo_best"],lines)
        g["score"] += lines*10
        g["effect"] = {"kind":"clear","lines":lines,"gems":found}
        g["status"] = f"Cleared {lines} line(s)!"
    else:
        g["effect"] = {"kind":"place"}
        g["status"] = "Piece placed. Keep building."
    g["high"] = max(g["high"],g["score"])
    advance()


def backup():
    checkpoint()
    keys = ("high","bank","unlock","campaign","level","all_done","resume")
    return {"format":"block-blast-save-v1",
            "progress":{k:g.get(k) for k in keys}}


def load_backup(data):
    p = data.get("progress",{})
    for k in ("high","bank","unlock","campaign","level"):
        if k in p: g[k] = int(p[k])
    g["unlock"] = min(11,max(1,g["unlock"]))
    g["campaign"] = min(11,max(1,g["campaign"]))
    g["level"] = min(100,max(1,g["level"]))
    g["all_done"] = bool(p.get("all_done",False))
    g["resume"] = p.get("resume")
    g["screen"],g["effect"] = "menu",None


def piece_html(p):
    shape,width,height = p["shape"],0,0
    width = max(x for x,_ in shape)+1
    height = max(y for _,y in shape)+1
    cells,icon = {tuple(x) for x in shape},ICONS.get(p["color"],"🟦")
    return "<br>".join("".join(icon if (x,y) in cells else "　"
                               for x in range(width)) for y in range(height))


def menu_page():
    st.markdown(
        "<div class='hero'><div class='eyebrow'>Endless arcade puzzle</div>"
        "<h1>BLOCK BLAST</h1><div class='subtitle'>"
        "Build lines. Chase gems. Beat the campaigns.</div></div>",
        unsafe_allow_html=True)
    a,b,c = st.columns(3)
    a.metric("Personal best",g["high"])
    b.metric("Gems banked",g["bank"])
    progress = ("All 11 campaigns complete" if g["all_done"] else
        f"Campaign {g['campaign']}/11 · Level {g['level']}/100 · "
        f"{CAMPAIGNS[g['campaign']-1]}")
    c.metric("Campaign progress",progress)
    st.markdown(
        "<div class='panel'><div class='goal-title'>CAMPAIGN MODE</div>"
        "<div class='goal-copy'>Score runs, gem hunts, zone breaks, line "
        "quotas, treasure runs, and combo challenges.</div></div>",
        unsafe_allow_html=True)
    left,right = st.columns(2)
    with left:
        if st.button("▶  Continue Campaign",type="primary",
                     use_container_width=True,key="continue"):
            if g["all_done"]: start("campaign",11,1)
            elif g.get("resume"): start("campaign",g["campaign"],g["level"],g["resume"])
            else: start("campaign",g["campaign"],g["level"])
            st.rerun()
    with right:
        if st.button("∞  Endless Mode",use_container_width=True,key="endless"):
            start("endless"); st.rerun()
    st.caption("Progress stays during this session. Download a sidebar backup "
               "to keep it between sessions.")


def game_page():
    left,title,_ = st.columns([1,3,1])
    with left:
        if st.button("← Main menu",key="main_menu"):
            checkpoint(); g["screen"]="menu"; st.rerun()
    with title:
        st.markdown("<div class='hero'><div class='eyebrow'>BLOCK BLAST</div></div>",
                    unsafe_allow_html=True)
    a,b,c = st.columns(3)
    a.metric("Score",g["score"]); b.metric("Personal best",g["high"])
    if g["mode"] == "campaign":
        name = CAMPAIGNS[g["campaign"]-1]
        c.metric(f"Campaign {g['campaign']} · {name}",f"Level {g['level']} / 100")
        s,kind = g["spec"],g["spec"]["kind"]
        moves = s["moves"]-g["moves"]
        if kind=="score": detail=f"Score {g['score']} / {s['score']} · Moves {moves}"
        elif kind=="gems": detail=f"Gems {g['gem_count']} / {s['gems']} · Moves {moves}"
        elif kind=="zone": detail=f"{g['zone'][4].title()} blocks {g['zone_count']} / {s['zone_goal']} · Moves {moves}"
        elif kind=="lines": detail=f"Lines {g['lines_done']} / {s['lines']} · Moves {moves}"
        elif kind=="hybrid": detail=f"Score {g['score']}/{s['score']} · Gems {g['gem_count']}/{s['gems']} · Moves {moves}"
        else: detail=f"Best multi-line clear {g['combo_best']} / {s['combo']} · Moves {moves}"
        title_text=f"LEVEL {g['level']} · {s['name']}"
    else:
        c.metric("Mode","Endless")
        title_text,detail="ENDLESS · SURVIVE AS LONG AS YOU CAN",f"Score {g['score']}"

    st.markdown(
        f"<div class='panel'><div class='goal-title'>{title_text}</div>"
        f"<div class='goal-copy'>{detail}</div><div class='hint'>{g['status']}</div></div>",
        unsafe_allow_html=True)
    effect = g.get("effect")
    if effect:
        if effect["kind"]=="clear":
            msg=f"💥 {effect['lines']} line(s) cleared!"
            if effect["gems"]: msg += f" &nbsp; ✨ 💎 +{effect['gems']} gem(s)"
        else: msg="🧱 Block placed"
        st.markdown(f"<div class='fx'>{msg}</div>",unsafe_allow_html=True)
        g["effect"]=None

    st.markdown("### Choose a piece")
    pc = st.columns(3)
    for i,col in enumerate(pc):
        p=g["pieces"][i]
        with col:
            if p is None:
                st.markdown("**Used**")
                st.markdown("<div class='piece-art'>—</div>",unsafe_allow_html=True)
                continue
            st.markdown(f"**Piece {i+1}**")
            st.markdown(f"<div class='piece-art'>{piece_html(p)}</div>",
                        unsafe_allow_html=True)
            selected=g["selected"]==i
            if st.button("Selected" if selected else "Select piece",
                         type="primary" if selected else "secondary",
                         use_container_width=True,key=f"piece_{i}"):
                g["selected"]=i
                g["status"]="Click a board cell for the piece's top-left tile."
                checkpoint(); st.rerun()

    st.markdown("### Board")
    for r in range(8):
        columns=st.columns(8,gap="small")
        for col in range(8):
            value,gem=g["board"][r][col],(r,col) in g["gems"]
            label=("💎" if gem else "·") if value is None else (
                f"{ICONS.get(value,'🟦')}💎" if gem else ICONS.get(value,"🟦"))
            with columns[col]:
                if st.button(label,key=f"cell_{r}_{col}",
                             type="primary" if gem else "secondary",
                             use_container_width=True):
                    if g["selected"] is None: g["status"]="Select a piece first."
                    else: place(r,col)
                    st.rerun()
    st.caption("Select a piece, then click where its top-left tile starts. "
               "Complete rows or columns to clear them.")


def result_page():
    result=g["result"]
    if result=="win":
        st.success(f"Level complete — Campaign {g['completed_c']}, "
                   f"Level {g['completed_l']}.")
        st.metric("Level score",g["score"])
        a,b,c=st.columns(3)
        with a:
            if st.button("Next level",type="primary",use_container_width=True):
                start("campaign",g["campaign"],g["level"]); st.rerun()
        with b:
            if st.button("Replay level",use_container_width=True):
                start("campaign",g["completed_c"],g["completed_l"]); st.rerun()
        with c:
            if st.button("Main menu",use_container_width=True):
                g["screen"]="menu"; st.rerun()
    elif result=="complete":
        st.success("You cleared all 1,100 campaign levels!")
        if st.button("Replay Campaign 11",type="primary",use_container_width=True):
            start("campaign",11,1); st.rerun()
        if st.button("Main menu",use_container_width=True):
            g["screen"]="menu"; st.rerun()
    elif result=="loss":
        st.warning(f"Level ended: {g['status']}")
        a,b=st.columns(2)
        with a:
            if st.button("Try again",type="primary",use_container_width=True):
                start("campaign",g["campaign"],g["level"]); st.rerun()
        with b:
            if st.button("Main menu",use_container_width=True):
                g["screen"]="menu"; st.rerun()
    else:
        st.info(f"Endless run complete. Final score: {g['score']}")
        a,b=st.columns(2)
        with a:
            if st.button("Play again",type="primary",use_container_width=True):
                start("endless"); st.rerun()
        with b:
            if st.button("Main menu",use_container_width=True):
                g["screen"]="menu"; st.rerun()


# Keep a stable campaign checkpoint available to download.
checkpoint()
with st.sidebar:
    st.markdown("## 🧱 Block Blast")
    st.caption("11 campaigns · 100 levels each")
    st.markdown("### Progress backup")
    st.caption("Download a backup to keep progress between sessions.")
    st.download_button("Download progress",data=json.dumps(backup(),indent=2),
        file_name="block_blast_progress.json",mime="application/json",
        use_container_width=True)
    upload=st.file_uploader("Load a progress file",type=["json"])
    if st.button("Load backup",disabled=upload is None,
                 use_container_width=True,key="load_backup"):
        try:
            p=json.loads(upload.getvalue().decode("utf-8"))["progress"]
            for k in ("high","bank","unlock","campaign","level"):
                if k in p: g[k]=int(p[k])
            g["unlock"]=min(11,max(1,g["unlock"]))
            g["campaign"]=min(11,max(1,g["campaign"]))
            g["level"]=min(100,max(1,g["level"]))
            g["all_done"]=bool(p.get("all_done",False))
            g["resume"]=p.get("resume"); g["screen"]="menu"; g["effect"]=None
            st.rerun()
        except (ValueError,TypeError,KeyError,json.JSONDecodeError):
            st.error("That save file couldn't be loaded.")
    st.markdown("---")
    st.markdown("### How to play")
    st.markdown("1. Select one of the three pieces.\n"
                "2. Click a board cell for its top-left tile.\n"
                "3. Fill a row or column to clear blocks.\n"
                "4. Clear a gem's row or column to collect it.")

if g["screen"]=="menu": menu_page()
elif g["screen"]=="game": game_page()
else: result_page()

