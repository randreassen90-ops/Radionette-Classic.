"""Create schematic overview illustrations for the Radionette manual.

These diagrams show logical connections and approximate locations only.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "images"
OUT.mkdir(exist_ok=True)
FONT = "C:/Windows/Fonts/arial.ttf"
BOLD = "C:/Windows/Fonts/arialbd.ttf"
DARK = "#251c15"
GOLD = "#a46c26"
LIGHT = "#f7f1e7"
MUTED = "#705f4b"
TEAL = "#317577"
W, H = 1800, 1050

def ft(n, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, n)

def init(title, subtitle):
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    d.text((60, 38), title, font=ft(43, True), fill=DARK)
    d.text((60, 105), subtitle, font=ft(25), fill=MUTED)
    d.line((60, 153, W-60, 153), fill=GOLD, width=3)
    return im, d

def box(d, bounds, title, desc, fill=LIGHT):
    x, y, xx, yy = bounds
    d.rounded_rectangle(bounds, 16, fill=fill, outline=GOLD, width=3)
    d.text((x+22,y+18), title, font=ft(32,True), fill=DARK)
    for i, text in enumerate(desc):
        d.text((x+22,y+61+i*29), text, font=ft(26), fill=MUTED)

def arrow(d, a, b, col=TEAL, label=None):
    x,y=a; xx,yy=b
    d.line((x,y,xx,yy),fill=col,width=5)
    if xx > x:
        d.polygon([(xx,yy),(xx-16,yy-9),(xx-16,yy+9)],fill=col)
    elif xx < x:
        d.polygon([(xx,yy),(xx+16,yy-9),(xx+16,yy+9)],fill=col)
    elif yy > y:
        d.polygon([(xx,yy),(xx-9,yy-16),(xx+9,yy-16)],fill=col)
    else:
        d.polygon([(xx,yy),(xx-9,yy+16),(xx+9,yy+16)],fill=col)
    if label:
        d.text(((x+xx)/2-45,(y+yy)/2-30),label,font=ft(25,True),fill=col)

im,d=init("Slik henger Radionette sammen", "Forenklet funksjonsoversikt - ingen fysisk pinneplassering")
box(d,(70,205,430,365),"LYDKILDER",["Lokal lyd / nettradio","Velg lydutgang"])
box(d,(625,205,1095,365),"RASPBERRY PI 5",["Radionette / lydmotor","Volum og EQ"])
box(d,(1290,205,1730,365),"WONDOM JAB6",["Forsterker / DSP","I²S må testes"])
arrow(d,(430,285),(625,285),label="lyd")
arrow(d,(1095,285),(1290,285),label="I²S")
box(d,(1290,480,1730,625),"HØYTTALERE",["Valg / kasse avklares"])
arrow(d,(1510,365),(1510,480))
box(d,(70,500,430,660),"FEM VRIBRYTERE",["Bourns-encodere","GPIO må sjekkes"])
arrow(d,(430,580),(625,580),label="GPIO")
box(d,(625,500,1095,660),"SKJERM + TOUCH",["Bilde og berøring","Modell avklares"])
arrow(d,(860,365),(860,500))
d.text((75,755),"Strøm: Pi, skjerm og forsterker får egnede forsyninger.",font=ft(26,True),fill=DARK)
d.text((75,807),"Ingen batteri eller lading. Intern DSP i JAB6 settes separat.",font=ft(23),fill=MUTED)
d.text((75,887),"Prinsippskisse - strøm, kontakttyper og endelig kobling må verifiseres.",font=ft(22,True),fill=GOLD)
im.save(OUT/"manual_oversikt.png",optimize=True)

im,d=init("Smarthjem - fra enhet til skjerm", "Zigbee og Hue kan leve side om side i hjemmenettverket")
box(d,(70,205,465,360),"ZIGBEE-SENSORER",["Temperatur, dør m.m.","Må passe ZHA"])
box(d,(625,205,1115,360),"SMLIGHT SLZB-06M",["Zigbee-koordinator","Antenne skjult i radio"])
arrow(d,(465,283),(625,283),label="Zigbee")
box(d,(70,510,465,665),"HUE-LYS",["Hue-lyskilder","Telefonapp beholdes"])
box(d,(625,510,1115,665),"HUE BRIDGE",["Eget Zigbee-nett","Hue-lys beholdes"])
arrow(d,(465,587),(625,587),label="Zigbee")
box(d,(1290,338,1730,555),"HOME ASSISTANT",["Kjører på Pi","Samler enheter","Radionette viser data"])
arrow(d,(1115,283),(1210,283));d.line((1210,283,1210,405,1290,405),fill=TEAL,width=5);d.polygon([(1290,405),(1274,396),(1274,414)],fill=TEAL)
arrow(d,(1115,587),(1210,587));d.line((1210,587,1210,490,1290,490),fill=TEAL,width=5);d.polygon([(1290,490),(1274,481),(1274,499)],fill=TEAL)
d.text((78,761),"SLZB-06M kobles til hjemmenettverk via Ethernet.",font=ft(26,True),fill=DARK)
d.text((78,809),"Zaptec Sense beholder lastbalansering; HAN-data krever egen kompatibel leser.",font=ft(23),fill=MUTED)
d.text((78,885),"Prinsippskisse - fysisk plassering og reell integrasjon er ikke testet.",font=ft(22,True),fill=GOLD)
im.save(OUT/"manual_smarthjem.png",optimize=True)

im,d=init("Planlegg plass før du bygger", "Sett bakfra - kun forslag; målene i din radio er ikke kjent")
d.rounded_rectangle((100,220,1700,780),radius=34,fill="#ead5bb",outline="#734523",width=12)
d.rectangle((155,270,790,715),fill="#f7f1e7",outline="#815029",width=5)
d.rectangle((835,270,1645,715),fill="#f7f1e7",outline="#815029",width=5)
d.text((192,300),"SKJERMOMRÅDE",font=ft(34,True),fill=DARK)
d.text((192,355),"Sett bakfra: venstre side",font=ft(24),fill=MUTED)
d.text((192,400),"Mål åpning, dybde og fester",font=ft(24),fill=MUTED)
d.text((192,445),"Plassering av bass er ikke valgt",font=ft(24),fill=MUTED)
d.text((880,300),"HØYTTALEROMRÅDE",font=ft(34,True),fill=DARK)
d.text((880,355),"Sett bakfra: høyre side",font=ft(24),fill=MUTED)
d.text((880,400),"Kontroller høyttaler og feste",font=ft(24),fill=MUTED)
d.text((880,445),"La luft og kabler få plass",font=ft(24),fill=MUTED)
d.text((120,845),"Mål innvendig før valg av skjerm, basskasse og elektronikk.",font=ft(27,True),fill=DARK)
d.text((120,895),"Skjematisk tegning - ikke en påstand om radioens faktiske innmat.",font=ft(22),fill=GOLD)
im.save(OUT/"manual_kabinett.png",optimize=True)
