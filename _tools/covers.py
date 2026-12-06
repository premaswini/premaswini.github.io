import json, re, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F="/usr/share/fonts/opentype/inter/"
def font(n,s): return ImageFont.truetype(F+n,s)
MONO="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
W,H=1200,675
THEMES={
 "SEO":((18,63,54),(226,135,95),(194,69,47),(188,211,203)),
 "Content":((122,36,22),(244,182,120),(232,120,80),(244,205,190)),
 "Business & Growth":((24,24,27),(226,135,95),(180,133,40),(200,200,200)),
 "AI Search":((19,36,84),(120,170,255),(70,110,230),(190,205,240)),
 "AI Tools":((52,26,72),(214,160,255),(150,90,210),(214,196,232)),
 "Local SEO":((30,52,40),(240,200,110),(180,133,40),(200,220,200)),
 "Analytics":((16,44,66),(110,210,200),(40,150,150),(180,214,224)),
 "HUB":((18,63,54),(226,135,95),(194,69,47),(188,211,203)),
}
def sun(img,cx,cy,r,c1,c2):
    layer=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(layer)
    for i in range(r,0,-2):
        t=i/r; col=tuple(int(c1[k]*(1-t)+c2[k]*t) for k in range(3))
        ox=int((1-t)*r*0.35); d.ellipse([cx-i-ox,cy-i-ox,cx+i-ox,cy+i-ox],fill=col+(255,))
    ring=Image.new("RGBA",(W,H),(0,0,0,0)); rd=ImageDraw.Draw(ring)
    for k,(rr,a) in enumerate([(r+70,40),(r+150,26),(r+240,16)]):
        rd.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],outline=(255,255,255,a),width=2)
    img.alpha_composite(ring); img.alpha_composite(layer)
def wrap(d,text,f,maxw):
    words=text.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
def make(path,title,topic,no,label):
    bg,c1,c2,soft=THEMES[topic]
    img=Image.new("RGBA",(W,H),bg+(255,))
    sun(img,1040,600,260,c1,c2)
    d=ImageDraw.Draw(img)
    m=ImageFont.truetype(MONO,20)
    d.text((72,64),"K. PREMASWINI  ·  SEO & AI SEARCH KNOWLEDGE HUB",font=m,fill=soft)
    # topic pill
    pf=font("Inter-SemiBold.otf",22); tn=("Knowledge Hub" if topic=="HUB" else topic).upper(); tw=d.textlength(tn,font=pf)
    d.rounded_rectangle([72,118,72+tw+36,160],radius=21,fill=tuple(int(bg[k]*0.82+255*0.18) for k in range(3)),outline=soft,width=1)
    d.text((90,124),tn,font=pf,fill=(255,255,255))
    # title
    size=72
    while size>40:
        tf=font("InterDisplay-ExtraBold.otf" if __import__('os').path.exists(F+"InterDisplay-ExtraBold.otf") else "Inter-ExtraBold.otf",size)
        lines=wrap(d,title,tf,800)
        if len(lines)<=4: break
        size-=4
    y=200
    for ln in lines:
        d.text((72,y),ln,font=tf,fill=(255,255,255)); y+=int(size*1.08)
    d.text((72,H-84),label,font=ImageFont.truetype(MONO,22),fill=soft)
    if no is not None:
        nf=font("Inter-ExtraBold.otf",46); s=f"No.{no:02d}"
        d.text((W-72-d.textlength(s,font=nf),58),s,font=nf,fill=(255,255,255))
    img.convert("RGB").save(path,"WEBP",quality=82,method=6)
if __name__=="__main__":
    arts=json.load(open(sys.argv[1])); out=sys.argv[2]
    n=len(arts)
    for i,a in enumerate(arts):
        make(f"{out}/{a['slug']}.webp",a["title"],a["topic"],n-i,"premaswini.github.io/blog")
    make(f"{out}/seo-ai-search-knowledge-hub-k-premaswini.webp","SEO & AI Search Knowledge Hub","HUB",None,f"{n} articles · SEO · AEO · GEO")
