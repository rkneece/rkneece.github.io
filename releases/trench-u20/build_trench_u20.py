from pathlib import Path
import json, math, hashlib, textwrap, shutil
import fitz
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, white

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
W,H=1440,1080
for name,fn in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+fn))
NAVY='#203840';MUTED='#52676c';BG='#f5f7f5';LINE='#d6dfdb'
COL=['#ae6514','#8c7300','#b14238','#126a96','#6b529c']
out=HERE/'43_Cedar_East_West_Trench_U20.pdf'
c=canvas.Canvas(str(out),pagesize=(W,H));c.setTitle('43 Cedar - East-west trench U20 - 20 December 2026')
def txt(x,y,s,size=14,col=NAVY,bold=False):
    c.setFillColor(HexColor(col));c.setFont('Bold' if bold else 'Regular',size);c.drawString(x,y,s)
def para(x,y,s,width,size=14,leading=20,col=MUTED,bold=False):
    words=s.split();ls=[];line=''
    for w in words:
        test=(line+' '+w).strip()
        if pdfmetrics.stringWidth(test,'Bold'if bold else'Regular',size)>width and line:ls.append(line);line=w
        else:line=test
    if line:ls.append(line)
    for line in ls:txt(x,y,line,size,col,bold);y-=leading
    return y
def rect(x,y,w,h,fill=BG,stroke=LINE):
    c.setFillColor(HexColor(fill));c.setStrokeColor(HexColor(stroke));c.setLineWidth(1);c.roundRect(x,y,w,h,8,fill=1,stroke=1)
def ln(points,col=NAVY,width=2,dash=None):
    c.setStrokeColor(HexColor(col));c.setLineWidth(width);c.setDash(dash or []);p=c.beginPath();p.moveTo(*points[0])
    for pt in points[1:]:p.lineTo(*pt)
    c.drawPath(p);c.setDash([])
def arrow(x1,y1,x2,y2,col=NAVY,width=2,both=False):
    ln([(x1,y1),(x2,y2)],col,width);a=math.atan2(y2-y1,x2-x1)
    for x,y,b in [(x2,y2,a)]+([(x1,y1,a+math.pi)]if both else[]):
        ln([(x-9*math.cos(b-.4),y-9*math.sin(b-.4)),(x,y),(x-9*math.cos(b+.4),y-9*math.sin(b+.4))],col,width)
def badge(x,y,n):
    c.setFillColor(HexColor(COL[n-1]));c.circle(x,y,13,fill=1,stroke=0);c.setFillColor(white);c.setFont('Bold',13);c.drawCentredString(x,y-4,str(n))
def header(title,sub,page):
    c.setFillColor(HexColor(NAVY));c.rect(0,H-116,W,116,fill=1,stroke=0)
    txt(40,H-47,title,30,'#ffffff',True);txt(40,H-81,sub,15,'#ffffff')
    txt(40,26,'43 CEDAR | U20 | 20 DEC 2026 | Owner-approved scope; installation details pending trades / inspector',11)
    txt(W-122,26,f'{page} / 2',11)

header('East-west utility trench: five separate services','ADU east side to house west side; firepit branches peel south. Diagram is schematic, not a measured setout.',1)
rect(40,582,904,350);txt(60,905,'PLAN / WEST AT LEFT, EAST AT RIGHT',14,bold=True)
rect(65,600,130,265,'#e2ebe5');txt(94,845,'ADU',25,bold=True);txt(77,819,'EAST WALL',12)
rect(786,600,136,265,'#e4eaf0');txt(808,845,'HOUSE',23,bold=True);txt(801,819,'WEST WALL',12)
rect(300,607,248,272,'#e5dfd2','#c2b7a4');txt(316,893,'Pavers: illustrative limits',13)
for xx in range(312,547,26):ln([(xx,610),(xx,876)],'#cfc5b5',.7)
for yy in range(622,878,25):ln([(303,yy),(545,yy)],'#cfc5b5',.7)
# Five routes have graphic offsets only, not physical trench-spacing dimensions.
for n,y in [(1,793),(2,758),(3,723),(4,655),(5,620)]:
    ln([(195,y),(203,y)],COL[n-1],4)
    badge(216,y,n)
    if n in [1,4,5]:
        arrow(237,y,786,y,COL[n-1],4,both=n in [4,5])
    elif n==2:
        ln([(248,y),(591,y)],'#aeb5ac',15)
        ln([(237,y),(625,y),(625,580)],COL[1],4)
    else:ln([(237,y),(655,y),(655,580)],COL[2],4)
txt(281,810,'1 Higher-pressure gas to house',13,COL[0],True)
txt(278,770,'2 Gas carrier inside its OWN sleeve',12,COL[1],True)
txt(278,733,'3 Separate firepit power raceway',12,COL[2],True)
txt(278,666,'4 1.5 in GRAY PVC - ETHERNET / COMMS',13,COL[3],True)
txt(278,631,'5 2 in GRAY PVC - EMPTY SPARE POWER',13,COL[4],True)
txt(697,610,'To house',12)
for x,tag in [(263,'A'),(590,'B')]:
    c.setFillColor(white);c.setStrokeColor(HexColor(COL[1]));c.circle(x,758,8,fill=1,stroke=1);txt(x-4,740,tag,11,COL[1],True)
txt(675,595,'To firepit',13,COL[1],True)
para(65,570,'A / B = accessible sleeve service ends beyond the paver footprint; actual limits and end details by gas installer.',853,12,17)

rect(965,554,435,378);txt(985,905,'SERVICE SCHEDULE',16,bold=True)
entries=[
('ADU -> HOUSE GAS','Supplier-selected distribution pressure, diameter and regulation; retain U19 route.'),
('ADU -> FIREPIT GAS','Low-pressure branch. Dedicated replaceable carrier in its own access sleeve beneath pavers.'),
('ADU -> FIREPIT ELECTRIC','Own raceway for ignition/power. Size, voltage, GFCI and circuit by electrician.'),
('HOUSE <-> ADU DATA','1.5-inch gray listed PVC communications conduit. Pull tape; wet-rated Ethernet or suitable fiber.'),
('HOUSE <-> ADU SPARE','2-inch gray listed electrical PVC, empty, pull tape and labeled caps. Future use to be designed.')]
y=874
for n,(title,body) in enumerate(entries,1):
    badge(997,y-2,n);txt(1020,y,title,12,COL[n-1],True);y=para(1020,y-19,body,355,11.5,16)-18

rect(40,280,904,263);txt(60,515,'ILLUSTRATIVE TRENCH CROSS SECTION',15,bold=True)
ln([(84,473),(906,473)],NAVY,3);txt(90,485,'Finished grade / top of pavers (base layers included in final cover check)',12)
c.setFillColor(HexColor('#e7e2d8'));c.rect(84,311,822,160,fill=1,stroke=0)
ln([(84,473),(84,311),(906,311),(906,473)],'#9c8f78',2)
for n,x,r in [(1,202,14),(2,324,20),(3,530,15),(4,654,16),(5,799,21)]:
    c.setFillColor(white);c.setStrokeColor(HexColor(COL[n-1]));c.setLineWidth(3);c.circle(x,350,r,fill=1,stroke=1)
    if n==2:c.circle(x,350,8,fill=0,stroke=1)
    badge(x,402,n)
arrow(365,365,488,365,MUTED,1.5,both=True);txt(367,383,'Separation',11)
arrow(875,473,875,371,NAVY,1.5,both=True);txt(727,448,'Cover to TOP',12,bold=True);txt(727,430,'of outer raceway',11)
txt(104,290,'Gas / electrical zones shown apart; no numeric spacing, width or common elevation is approved by this diagram.',11)

rect(965,280,435,263);txt(985,515,'DEPTH: COVER IS NOT DIG DEPTH',15,bold=True)
y=para(985,486,'Do not instruct an 18-inch-deep trench. Use an 18-inch electrical COVER planning example, subject to the 2026 NEC row and site conditions.',393,14,21)
y=para(985,y-15,'Example: 18 in cover + 2.375 in OD of nominal 2 in PVC = 20.375 in to conduit bottom, BEFORE bedding.',393,14,21,bold=True)
para(985,y-15,'Allow roughly 24 in excavation for budgeting only. Gas cover, crossings, bedding, grading and any pool restrictions can require more.',393,13,19)

rect(40,62,1360,187);txt(60,222,'FIREPIT SLEEVE: MAKE FUTURE ACCESS REAL',16,bold=True)
para(60,194,'Continuous gas carrier beneath pavers; specify no mechanical joints within the sleeve. Extend the sleeve beyond all paving and keep both service ends accessible. Select sleeve diameter and long-radius bends so the chosen carrier can actually be withdrawn and replaced after its end fittings are disconnected.',1316,14,21)
para(60,116,'Gas installer must select compatible sleeve/pipe, weather sealing and any required outdoor venting for that system. Do not blindly cap a gas sleeve like an empty electrical raceway. Do not combine gas, power or data in one sleeve. The spare does not relocate the current south-house generator or guarantee capacity for future equipment.',1316,13,19)
c.showPage()

header('Code review + installer coordination','Checked 20 December 2026. References establish the review basis; the trench section still needs site-specific approval.',2)
def box(x,y,w,h,title,body):
    rect(x,y,w,h);txt(x+20,y+h-33,title,17,bold=True);para(x+20,y+h-61,body,w-40,14,21)
box(40,698,665,234,'1 / MAINE CODE BASIS',
    'Electrical work beginning on/after 1 July 2026: 2026 NEC, with Maine amendments (EEB Chapter 120). Underground provisions are in NEC 300.7 / its cover table in the 2026 cycle; older 300.5 references are historical. Fuel Board Chapter 6 adopts NFPA 54 (2021) and NFPA 58 (2020), with Maine amendments. Which fuel-gas provisions apply depends on regulator / point-of-delivery arrangement. [1,2]')
box(725,698,675,234,'2 / SHARED CORRIDOR AND COVER',
    'Shared excavation is a coordination proposal, not automatic approval of touching pipes or a single depth. Historical Maine inspector guidance permits trench sharing; it does not establish today\'s site spacing. Have electrician, gas installer and Ogunquit / state inspector agree the cross section. Electrical cover is measured from final surface to the raceway top. Do not assume pavers qualify for a concrete-cover reduction. [3,4,7,8]')
box(40,431,665,246,'3 / GAS SLEEVE UNDER PAVERS',
    'The removable sleeve is an OWNER REQUIREMENT. Sleeve size is not assigned as 1.5 or 2 inches: select for the actual gas carrier, fittings and pullability. Keep carrier continuous, service ends outside paving and shutoff accessible. Sleeve sealing and venting are product-dependent: Gastite/FlashShield instructions distinguish sealed continuous CSST from vented configurations; TracPipe PS-II is a different vent-capable system. No product is selected here. [5,6]')
box(725,431,675,246,'4 / MATERIALS, TESTING AND RELEASE',
    'Use gas-rated pipe and approved exterior transitions; PE gas piping does not run into buildings. Provide tracer wire where required, corrosion / dielectric / bonding protection for the chosen system, and witnessed pressure/leak testing as required. Power and communications stay in separate labeled conduits. Underground electrical raceways are wet locations: select suitable conductors / cable. Confirm GFCI, protective risers, expansion and gas-entry seals. [2-6]')

rect(40,285,1360,125);txt(60,378,'BEFORE EXCAVATION / BEFORE BACKFILL',16,bold=True)
para(60,352,'Locate existing feeder, wastewater and drains; call Dig Safe and locate private services separately. Confirm XW / XD crossings on U20 sheets 3 and 7. Record gas pressures / diameters, sleeve size / radii / ends, power conduit size, final cover / spacing, and inspection requirements. Prove the empty conduits clear, leave pull tape, cap and label them, photograph with a tape measure, and record measured as-built offsets before pavers go down.',1317,13,19)

txt(40,254,'PRIMARY REFERENCES / CLICKABLE LINKS',13,bold=True)
sources=[
('1  Maine EEB, current Chapter 120 adoption notice','https://www1.maine.gov/pfr/professionallicensing/professions/electricians'),
('2  Maine SOS Fuel Board rules: Ch.6 adoption; Ch.14 underground piping','https://www1.maine.gov/sos/rulemaking/agency-rules/department-professional-and-financial-regulation-rules#658'),
('3  NFPA, underground PVC worked example (2023 numbering; verify 2026 table)','https://www.nfpa.org/news-blogs-and-articles/blogs/2025/02/03/overview-of-nec-article-300'),
('4  Maine inspectors\' published trench-sharing Q&A (historical, Jan 2021 p14)','https://www.mboia.org/newsletters/2021/January-2021.pdf#page=14'),
('5  Gastite / FlashShield+ installation guide, sec.4.9, printed p70','https://www.gastite.com/downloads/pdfs/gastite_di_guide.pdf#page=74'),
('6  OmegaFlex TracPipe PS-II product / installation resources','https://tracpipe.com/csst-gas-pipe-products/psii/'),
('7  Ogunquit Codes & Planning: local plan / inspection coordination','https://ogunquit.gov/192/Codes-Planning-Land-Use'),
('8  CANTEX April 2026 catalog, p6: nominal 2 in PVC outside diameter = 2.375 in','https://www.cantexinc.com/Portals/0/CANTEX-Full-Line-Catalog-April-2026.pdf#page=6')]
y=228
for title,url in sources:
    txt(40,y,title,11.5,'#126a96');c.linkURL(url,(40,y-3,1380,y+12),relative=0,thickness=0);y-=21
txt(40,50,'Review limitation: full final 2026 NEC text / final approved trench dimensions have not been independently certified; installer and AHJ verify.',10)
c.save()

# Update structured utility source without moving any prior accepted route.
src=HERE/'43_Cedar_Utility_Trench_Plan_U19.json';d=json.loads(src.read_text());oldroutes=json.loads(json.dumps(d['routes']))
d['revision']='U20 / 20 DEC 2026'
d['east_west_trench']={
 'services':[
  {'id':1,'service':'higher-pressure propane ADU to house','pressure_diameter':'supplier to size','route_key':'G_HP_house_buried'},
  {'id':2,'service':'low-pressure propane ADU to firepit','route_key':'G5_firepit_buried','sleeve':'dedicated replaceable carrier sleeve beneath all pavers; accessible ends beyond paving; dimensions/venting/sealing per selected system and installer'},
  {'id':3,'service':'firepit electrical ADU to firepit','route_key':'E2_firepit_buried','raceway_size':'electrician to size'},
  {'id':4,'service':'communications/Ethernet house to ADU','nominal_in':1.5,'material':'gray listed PVC communications conduit','routing':'new service corridor follows existing house crossing; final penetrations/offsets unmeasured'},
  {'id':5,'service':'empty spare power raceway house to ADU','nominal_in':2,'material':'gray listed electrical PVC','purpose':'future solar or alternate-generator routing flexibility, subject to final design; not simultaneous-use approval'}],
 'new_services_graphic_route_basis':oldroutes['G_HP_house_buried'],
 'cover':'18in electrical COVER planning example, not 18in trench depth; verify 2026 NEC table row and all other services',
 'excavation_budget_only_in':24,'cross_section':'schematic; no numeric separation, width or common elevation approved',
 'current_generator':'south-house location and all generator routes retained unchanged',
 'dedicated_sheets':[11,12],'review_date':'2026-12-20'}
assert d['routes']==oldroutes
(HERE/'43_Cedar_Utility_Trench_Plan_U20.json').write_text(json.dumps(d,indent=2))

# U20 carries original geometry / historical sources with a clear current addendum.
doc=fitz.open(ROOT/'sources/43 Cedar/43_Cedar_All_Trench_Routes_U19_Print.pdf')
for i,p in enumerate(doc):
    for query in ['U19 PRINT / 18 DEC 2026',f'{i+1} / 10']:
        for r in p.search_for(query):p.add_redact_annot(r,fill=(1,1,1))
    p.apply_redactions()
    result=p.insert_textbox(fitz.Rect(1180,20,1405,55),'U20 PRINT / 20 DEC 2026',fontname='hebo',fontsize=11,align=2,color=(.12,.22,.25))
    assert result>=0
    p.draw_rect(fitz.Rect(28,1026,1288,1044),color=None,fill=(1,1,1))
    p.insert_textbox(fitz.Rect(30,1028,1285,1048),'Utility context only: ADU south door/path remain REMOVED. Owner-reported wastewater is approximate; locate services and coordinate final installation.',fontname='helv',fontsize=10)
    p.insert_textbox(fitz.Rect(1310,1048,1406,1066),f'{i+1} / 12',fontname='helv',fontsize=10,align=2)
    if i in [0,2,3,7]:
        p.draw_rect(fitz.Rect(29,983,1406,1023),color=(.72,.78,.73),fill=(.92,.96,.93))
        p.insert_textbox(fitz.Rect(40,989,1397,1020),'U20 ADDITION: east-west trench has FIVE services, including 1.5 in Ethernet conduit and 2 in empty power spare; firepit gas sleeved under pavers. See sheets 11-12 for section, access and code review.',fontname='hebo',fontsize=13,color=(.12,.22,.25))
new=fitz.open(out);doc.insert_pdf(new)
doc.embfile_add('43_Cedar_Utility_Trench_Plan_U20.json',(HERE/'43_Cedar_Utility_Trench_Plan_U20.json').read_bytes())
doc.embfile_add('build_trench_u20.py',Path(__file__).read_bytes())
doc.set_metadata({'title':'43 Cedar - Coordinated utilities U20 - East-west five-service trench','subject':'U19 geometry retained; current U20 sheets 11-12 add data, spare power and firepit gas sleeve','author':'43 Cedar project','keywords':'U20, propane, firepit, Ethernet, spare conduit, pavers'})
doc.save(HERE/'43_Cedar_All_Trench_Routes_U20_Print.pdf',garbage=4,deflate=True)
for i,p in enumerate(doc):p.get_pixmap(matrix=fitz.Matrix(1,1)).save(HERE/f'U20-page-{i+1:02d}.png')
new.close();doc.close()
print(json.dumps({'dedicated_pdf':str(out),'coordinated_pages':12,'services':5,'original_route_arrays_unchanged':True}))
