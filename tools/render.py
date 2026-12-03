"""X投稿用の画像を作る。使い方: python3 tools/render.py spec.json out.png
spec.json の例
 気づき: {"type":"message","day":1,"title":"...","sub":"...","big":["1行目","2行目（Green Bronze）"],"note":"補足"}
 ガント: {"type":"week","day":1,"title":"...","sub":"...","stage":"R1","stage_name":"現状分析","today":"2026-12-02",
          "todos":[["作業名","2026-12-01","2026-12-02","done|doing|plan"], ...]}  ※4本まで
"""
import sys, json, io, os
from datetime import date, timedelta
import cairosvg
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__))
W,H=1200,675
BG=(250,249,249); BK=(11,11,18); SUB=(79,80,87); MU=(116,117,124); FACE=(236,236,238); GB=(102,83,52); WH=(255,255,255); BAR=(205,205,210)
B="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; M="/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
F=lambda p,s: ImageFont.truetype(p,s,index=0)
D=lambda s: date.fromisoformat(s)
def frame(day,title,sub):
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    d.text((64,48),"WebOpsKit",font=F(B,30),fill=BK)
    lab=f"開発記  Day{day}"; f=F(B,24); w=f.getlength(lab)
    d.rounded_rectangle([W-64-w-36,46,W-64,90],radius=6,fill=GB); d.text((W-64-w-18,52),lab,font=f,fill=WH)
    d.text((64,112),title,font=F(B,48),fill=BK)
    d.text((64,180),sub,font=F(M,24),fill=SUB)
    d.line([64,H-78,W-64,H-78],fill=(220,220,224),width=2)
    d.text((64,H-60),"MeerKitLab",font=F(B,22),fill=BK)
    u="meerkitlab.com/tools/webopskit"; d.text((W-64-60-F(M,22).getlength(u),H-58),u,font=F(M,22),fill=SUB)
    png=cairosvg.svg2png(url=os.path.join(HERE,"meerkat.svg"),output_width=46,output_height=46)
    mk=Image.open(io.BytesIO(png)).convert("RGBA"); im.paste(mk,(W-64-46,H-66),mk)
    d.rounded_rectangle([64,236,W-64,H-106],radius=6,fill=FACE)
    return im,d
def message(s):
    im,d=frame(s["day"],s["title"],s["sub"]); big=s["big"]; y=320 if len(big)>1 else 360
    for i,ln in enumerate(big):
        d.text((104,y),ln,font=F(B,58),fill=GB if i==len(big)-1 and len(big)>1 else BK); y+=80
    if s.get("note"): d.text((104,y+6),s["note"],font=F(M,24),fill=SUB)
    return im
def week(s):
    im,d=frame(s["day"],s["title"],s["sub"]); today=D(s["today"])
    d.ellipse([88,252,140,304],fill=GB); f=F(B,20); d.text((114-f.getlength(s["stage"])/2,265),s["stage"],font=f,fill=WH)
    d.text((152,262),s["stage_name"],font=F(B,22),fill=BK)
    mon=today-timedelta(days=today.weekday())
    d.text((152+F(B,22).getlength(s["stage_name"])+14,266),f"今週のTODO（{mon.month}/{mon.day}〜）",font=F(M,18),fill=MU)
    L,R=96,W-96; cw=(R-L)/7; top=356; rh=40; gap=8; todos=s["todos"][:4]; wd="月火水木金土日"
    for i in range(7):
        dt=mon+timedelta(days=i); x=L+i*cw
        if dt==today: d.rectangle([x,top-36,x+cw,top+4*(rh+gap)-gap],fill=(226,224,219))
        lab=f"{wd[i]} {dt.month}/{dt.day}"; f=F(B if dt==today else M,17)
        d.text((x+cw/2-f.getlength(lab)/2,top-32),lab,font=f,fill=BK if dt==today else MU)
        if i: d.line([x,top-36,x,top+4*(rh+gap)-gap],fill=(214,214,218),width=1)
    for i,(n,a,b,st) in enumerate(todos):
        a,b=max(D(a),mon),min(D(b),mon+timedelta(days=6))
        y=top+i*(rh+gap); x0=L+(a-mon).days*cw+4; x1=L+((b-mon).days+1)*cw-4
        d.rounded_rectangle([x0,y,x1,y+rh],radius=6,fill=GB if st=="done" else BAR)
        if st=="doing":
            xt=L+((today-mon).days+1)*cw
            if xt>x0: d.rounded_rectangle([x0,y,min(xt,x1),y+rh],radius=6,fill=GB)
        col=WH if st in("done","doing") else BK
        label=n+("  済" if st=="done" else ""); f=F(B,20)
        if f.getlength(label)+24<=x1-x0: d.text((x0+12,y+6),label,font=f,fill=col)
        else: d.text((x1+10,y+6),label,font=f,fill=BK)
    return im
if __name__=="__main__":
    s=json.load(open(sys.argv[1],encoding="utf-8"))
    (message if s["type"]=="message" else week)(s).save(sys.argv[2])
