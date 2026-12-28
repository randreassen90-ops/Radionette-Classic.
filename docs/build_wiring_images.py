"""Produce labelled conceptual connection diagrams; no physical connector orientation is implied."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "images"
OUT.mkdir(exist_ok=True)
FONT = "C:/Windows/Fonts/arial.ttf"
BOLD = "C:/Windows/Fonts/arialbd.ttf"
ink, gold, cream = "#2d241e", "#a96e20", "#f7f1e7"
def font(size, bold=False): return ImageFont.truetype(BOLD if bold else FONT, size)
def base(title, subtitle):
    im = Image.new("RGB", (1600, 1000), "white")
    d = ImageDraw.Draw(im)
    d.text((60, 35), title, fill=ink, font=font(39, True))
    d.text((60, 94), subtitle, fill=gold, font=font(24))
    d.line((60, 135, 1540, 135), fill=gold, width=3)
    return im, d
def box(d, xy, title, subtitle):
    d.rounded_rectangle(xy, radius=18, fill=cream, outline=gold, width=3)
    x,y,_,_ = xy
    d.text((x+24,y+20), title, font=font(29,True), fill=ink)
    d.text((x+24,y+66), subtitle, font=font(20), fill=gold)
def line(d, y, left, right, color):
    d.line((620,y,960,y), fill=color, width=5)
    d.ellipse((614,y-7,628,y+7), fill=color)
    d.ellipse((953,y-7,967,y+7), fill=color)
    d.text((110,y-17), left, fill=ink, font=font(24,True))
    d.text((990,y-17), right, fill=ink, font=font(24,True))

im,d=base("Bourns PEC11R - prinsipp for én encoder", "Funksjonsskjema, ikke fysisk pinneplassering")
box(d,(75,175,690,700),"BOURNS PEC11R-4215F-S0024","Passiv encoder med separat trykk")
box(d,(910,175,1525,700),"RASPBERRY PI 5","Eksempel: encoder 1 / volum")
for y,l,r,c in [(300,"A - kanal A","GPIO17 / fysisk 11","#ba7120"),(380,"B - kanal B","GPIO27 / fysisk 13","#437d80"),(460,"C - felles","GND / fysisk 6","#2b2b2b"),(540,"Trykk - kontakt 1","GPIO22 / fysisk 15","#8d558f"),(620,"Trykk - kontakt 2","GND / fysisk 6","#2b2b2b")]: line(d,y,l,r,c)
d.text((80,760),"GPIO settes som innganger med pull-up til 3,3 V når driveren aktiveres.",fill=ink,font=font(25,True))
d.text((80,805),"Felles jord kan fordeles via separat koblingspunkt. Ingen tilkobling til 5 V.",fill=ink,font=font(23))
d.text((80,870),"A/C/B og bryterkontakter identifiseres etter Bourns-databladet og måles.",fill=gold,font=font(22))
im.save(OUT/"encoder_prinsipp.png",optimize=True)

im,d=base("Raspberry Pi 5 til WONDOM JAB6", "I²S lydsignal - logisk koblingsskjema for dokumentert J6-versjon")
box(d,(75,175,690,700),"RASPBERRY PI 5","I²S0: Pi leverer klokke og data")
box(d,(910,175,1525,700),"WONDOM JAB6","J6 inngang / MAT-ADAU1701")
for y,l,r,c in [(305,"GPIO18 / fysisk 12","BCLK","#437d80"),(390,"GPIO19 / fysisk 35","LRCLK","#bb9133"),(475,"GPIO21 / fysisk 40","DATA inn","#bd6b35"),(560,"GND / fysisk 6","GND","#2b2b2b")]: line(d,y,l,r,c)
d.text((80,760),"JAB6 SW2 = S (slave), hvis kortet samsvarer med produsentens notat.",fill=ink,font=font(25,True))
d.text((80,805),"J6 +5 V og MCLK ikke tilkoblet. Pi og forsterker bruker separate forsyninger.",fill=ink,font=font(23))
d.text((80,870),"Følg signalnavn, ikke kabelfarge eller fysisk pinneplassering i denne figuren.",fill=gold,font=font(22))
im.save(OUT/"pi_jab6_i2s.png",optimize=True)

im,d=base("Testrekkefølge for Radionette", "Start med innganger - test lyd separat og kontrollert")
items=[("1  KONTROLLER", "Pinnekart, kontakter", "og riktig strøm"), ("2  GPIO-TEST", "Drei / trykk", "uten å styre lyd"), ("3  I²S-TEST", "Velg ALSA-enhet", "og lavt testnivå"), ("4  RADIO", "Start med GPIO-flagget", "og kontroller funksjon")]
for i,(head,a,b) in enumerate(items):
    x=70+i*385
    d.rounded_rectangle((x,245,x+310,560), radius=18, fill=cream, outline=gold, width=3)
    d.text((x+18,275),head,font=font(24,True),fill=ink)
    d.text((x+18,350),a,font=font(22),fill=ink)
    d.text((x+18,385),b,font=font(22),fill=ink)
    if i < 3:
        d.line((x+320,400,x+370,400),fill=gold,width=5)
        d.polygon([(x+370,400),(x+355,390),(x+355,410)],fill=gold)
d.text((80,660),"Ingen automatisk avspilling. Ingen Pi- eller JAB6-maskinvare er testet.",fill=ink,font=font(25,True))
d.text((80,720),"Valgfri lyd regulerer lydstrømmen, ikke JAB6s interne forsterkning.",fill=gold,font=font(25))
im.save(OUT/"testflyt.png",optimize=True)

im,d=base("Strømoversikt - Radionette uten batteri", "Prinsippskisse: separate, egnede strømforsyninger")
box(d,(55,320,400,565),"STRØMUTTAK","Godkjent 230 V AC")
box(d,(520,175,1025,365),"PI-FORSYNING","Raspberry Pi 27 W USB-C")
box(d,(520,515,1025,705),"JAB6-FORSYNING","Egnet 32-48 V DC")
box(d,(1170,175,1535,365),"RASPBERRY PI 5","USB-C strøminngang")
box(d,(1170,515,1535,705),"WONDOM JAB6","J21 strøminngang")
for points,color in [([(400,390),(465,390),(465,270),(520,270)],gold), ([(400,495),(465,495),(465,610),(520,610)],gold), ([(1025,270),(1170,270)],"#437d80"), ([(1025,610),(1170,610)],"#bd6b35")]:
    d.line(points,fill=color,width=6)
    x,y=points[-1]; d.polygon([(x,y),(x-15,y-9),(x-15,y+9)],fill=color)
d.text((1055,222),"USB-C",font=font(20,True),fill=ink)
d.text((1040,560),"DC",font=font(20,True),fill=ink)
d.text((90,765),"I²S + signaljord mellom Pi og J6 er en separat lydforbindelse.",font=font(24,True),fill=ink)
d.text((90,805),"Ingen batterier eller ladeelektronikk. Skjermens strømbehov må avklares separat.",font=font(23),fill=ink)
d.text((90,865),"Prinsipp, ikke installasjonstegning: bruk innkapslede godkjente forsyninger.",font=font(22),fill=gold)
im.save(OUT/"strom_oversikt.png",optimize=True)

im,d=base("JAB6 J21 - forsyningsprinsipp", "AA-JA33288: to plussledere og to minusledere etter produsentens veiledning")
box(d,(65,180,625,710),"EGNET DC-FORSYNING","32-48 V DC - riktig effekt og kjøling")
box(d,(975,180,1535,710),"WONDOM JAB6 / J21","Mini-Fit, fire kretser - se korrekt kort")
for y,left,right,color in [(305,"DC pluss (+)","J21 pluss (+)","#bd6b35"),(405,"DC pluss (+)","J21 pluss (+)","#bd6b35"),(515,"DC minus (-)","J21 minus (-)","#437d80"),(615,"DC minus (-)","J21 minus (-)","#437d80")]:
    line(d,y,left,right,color)
d.text((80,755),"Koble begge + til forsyningens + og begge - til forsyningens -.",font=font(25,True),fill=ink)
d.text((80,800),"Kontroller J21s faktiske pinneplassering og kabel før tilkobling.",font=font(23),fill=ink)
d.text((80,855),"Ikke før JAB6-forsyningen til Pi eller GPIO. Figuren viser ikke fysisk kontaktorientering.",font=font(21),fill=gold)
im.save(OUT/"jab6_strom_j21.png",optimize=True)
