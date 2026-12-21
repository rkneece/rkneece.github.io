"""Furniture-free R08 contractor addendum; preserve exact latest R07 pages."""
from pathlib import Path
import math, json, hashlib
import fitz
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'output'
TMP = ROOT / 'tmp'
SOURCE = ROOT / 'input/43_Cedar_ADU_Contractor_Instructions_R07.pdf'
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == '42ae501aca10e695f196eec8e65c2a755cd23db249fdbbc9ce0ac5aaf00554ec'
OUT.mkdir(exist_ok=True); TMP.mkdir(exist_ok=True)
pdfmetrics.registerFont(TTFont('D','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
W,H=1224,792
INK=HexColor('#193b54'); GRAY=HexColor('#586673'); BLUE=HexColor('#317b9e')
WALL=HexColor('#c5cfd7'); PALE=HexColor('#eef3f6'); LIGHT=HexColor('#f7fafb')
RED=HexColor('#b44736'); AMBER=HexColor('#976218'); AMBER_BG=HexColor('#fff4df')
c=canvas.Canvas(str(TMP/'R08_addendum.pdf'),pagesize=(W,H))

def text(x,y,s,size=10,bold=False,color=INK,align='left'):
    c.setFont('DB' if bold else 'D',size);c.setFillColor(color)
    getattr(c,{'left':'drawString','center':'drawCentredString','right':'drawRightString'}[align])(x,y,s)

def para(x,y,s,width,size=10,leading=15,color=GRAY):
    for paragraph in s.split('\n'):
        row=''
        for word in paragraph.split():
            trial=(row+' '+word).strip()
            if row and pdfmetrics.stringWidth(trial,'D',size)>width:
                text(x,y,row,size,color=color); y-=leading;row=word
            else:row=trial
        if row:text(x,y,row,size,color=color);y-=leading
        y-=4
    return y

def line(x1,y1,x2,y2,width=.8,color=INK,dash=None):
    c.setLineWidth(width);c.setStrokeColor(color);c.setDash(dash or [])
    c.line(x1,y1,x2,y2);c.setDash([])

def rect(x,y,w,h,fill=None,stroke=INK,width=.8):
    c.setLineWidth(width);c.setStrokeColor(stroke);c.setFillColor(fill or white)
    c.rect(x,y,w,h,stroke=1,fill=int(fill is not None))

def page(title,sub,sheet,scale):
    c.bookmarkPage(sheet);c.addOutlineEntry(sheet+' - '+title,sheet,0)
    rect(26,24,W-52,H-48,stroke=WALL)
    text(44,748,'43 CEDAR / ADU CONTRACTOR BLUEPRINT ADDENDUM',11,True,BLUE)
    text(44,719,title,23,True)
    text(44,697,sub,9.6,color=GRAY);line(44,685,1180,685,.8,WALL)
    rect(26,24,W-52,50,PALE,WALL)
    text(44,54,'ASSUMED DIMENSIONS / FIELD VERIFY / CODE CONFIRMATION PENDING',10.5,True)
    text(44,36,'Design coordination only. No fabrication, rough-in, structural member or opening-closure approval is issued.',8.2,color=GRAY)
    text(805,54,'DEC 21, 2026 | R08',10,True);text(805,36,scale,8.3,color=GRAY)
    text(1175,47,sheet,18,True,align='right');text(1175,31,f'{c.getPageNumber()} / 23',7.5,color=GRAY,align='right')

def notes(x,y,title,items,w=470,size=9.5):
    text(x,y,title,11.5,True);y-=24
    for n,s in enumerate(items,1):
        text(x,y,f'{n:02}',9,True,BLUE)
        y=para(x+25,y,s,w-25,size,14)-8
    return y

def notice(x,y,w,h,title,body):
    rect(x,y,w,h,AMBER_BG,HexColor('#dec18f'))
    text(x+14,y+h-22,title,10.6,True,AMBER)
    para(x+14,y+h-43,body,w-28,9.2,13,INK)

def dimh(x1,x2,y,ext,label,size=8.5):
    line(x1,ext,x1,y+5,.4,GRAY);line(x2,ext,x2,y+5,.4,GRAY);line(x1,y,x2,y,.6,GRAY)
    for x in (x1,x2):line(x-3,y-3,x+3,y+3,.7,GRAY)
    tw=pdfmetrics.stringWidth(label,'D',size)
    c.setFillColor(white);c.rect((x1+x2-tw)/2-3,y+1,tw+6,12,fill=1,stroke=0)
    text((x1+x2)/2,y+4,label,size,align='center')

def dimv(y1,y2,x,ext,label,size=8.5):
    line(ext,y1,x-5,y1,.4,GRAY);line(ext,y2,x-5,y2,.4,GRAY);line(x,y1,x,y2,.6,GRAY)
    for y in (y1,y2):line(x-3,y-3,x+3,y+3,.7,GRAY)
    c.saveState();c.translate(x-6,(y1+y2)/2);c.rotate(90)
    text(0,0,label,size,align='center');c.restoreState()

def north(x,y):
    text(x,y+33,'N',10,True,align='center');line(x,y,x,y+24,1.4)
    p=c.beginPath();p.moveTo(x,y+27);p.lineTo(x-4,y+17);p.lineTo(x+4,y+17);p.close()
    c.setFillColor(INK);c.drawPath(p,fill=1,stroke=0)

def scale_bar(x,y,n,s):
    for i in range(n):rect(x+i*s,y,s,5,INK if i%2==0 else white,width=.4)
    for i in (0,n//2,n):text(x+i*s,y-14,str(i)+(' ft' if i==n else ''),8,align='center')

class Plan:
    def __init__(self,x,y,s,ox=0,oy=0):self.x=x;self.y=y;self.s=s;self.ox=ox;self.oy=oy
    def X(self,x):return self.x+(x-self.ox)*self.s
    def Y(self,y):return self.y+(y-self.oy)*self.s
    def box(self,x,y,w,h,fill=None,stroke=INK,width=.8):rect(self.X(x),self.Y(y),w*self.s,h*self.s,fill,stroke,width)
    def ln(self,x1,y1,x2,y2,width=.8,color=INK,dash=None):line(self.X(x1),self.Y(y1),self.X(x2),self.Y(y2),width,color,dash)
    def txt(self,x,y,s,size=8,bold=False,color=INK,align='center'):text(self.X(x),self.Y(y),s,size,bold,color,align)
    def oval(self,x,y,w,h):
        c.setLineWidth(.7);c.setStrokeColor(INK);c.setFillColor(white)
        c.ellipse(self.X(x),self.Y(y),self.X(x+w),self.Y(y+h),fill=1,stroke=1)

def wall(p,x,y,w,h):p.box(x,y,w,h,WALL)
def win_h(p,a,b,y,tag=None,optional=False):
    p.box(a,y-.35,b-a,.7,white,white,0)
    for dy in (-.12,0,.12):p.ln(a,y+dy,b,y+dy,.7,AMBER if optional else BLUE)
    for x in (a,b):p.ln(x,y-.2,x,y+.2)
    if tag:p.txt((a+b)/2,y-.95,tag,7,True,AMBER if optional else BLUE)
def win_v(p,a,b,x,tag=None):
    p.box(x-.35,a,.7,b-a,white,white,0)
    for dx in (-.12,0,.12):p.ln(x+dx,a,x+dx,b,.7,BLUE)
    for y in (a,b):p.ln(x-.2,y,x+.2,y)
    if tag:p.txt(x+1.1,(a+b)/2,tag,7,True,BLUE)

def shell(p):
    wall(p,-.34,-.34,27.68,.34);wall(p,-.34,21,27.68,.34)
    wall(p,-.34,0,.34,21);wall(p,27,0,.34,21)
    for a,b,t in [(.75,3.75,'W01'),(4.15,7.15,'W02'),(7.55,10.55,'W03')]:
        win_h(p,a,b,21);p.txt((a+b)/2,22,t,6.7,True,BLUE)
    win_h(p,5.45,7.85,0,'W04*',True);win_h(p,13.7,16.1,0,'W05')
    win_v(p,4.4,6.8,27,'W06');win_v(p,8.1,10.5,27,'W07');win_v(p,13,20.3,0)
    p.txt(-1.1,16.5,'W08',7,True,BLUE)
    p.box(26.9,15.2,.6,5,white,white,0)
    for yy in (15.2,20.2):p.ln(27,yy,24.5,yy,.9,BLUE)
    c.setLineWidth(.6);c.setStrokeColor(BLUE)
    c.arc(p.X(24.5),p.Y(12.7),p.X(29.5),p.Y(17.7),90,90)
    c.arc(p.X(24.5),p.Y(17.7),p.X(29.5),p.Y(22.7),180,90)
    p.txt(28.2,17.7,'D02',7,True,BLUE)

def bath(p,detail=False):
    p.box(19.15,0,7.85,7.55,LIGHT,WALL,.3)
    wall(p,18.85,0,.3,7.7);wall(p,19,7.55,3.5,.3);wall(p,25.5,7.55,1.5,.3)
    p.box(19.4,.35,4,3.5,PALE);p.ln(19.4,3.85,23.4,3.85,1.2,BLUE);p.ln(23.4,.35,23.4,3.85,1.2,BLUE)
    p.oval(21.32,2.02,.16,.16)
    p.box(23.4,.3,3.4,2,white);p.box(24.325,.725,1.55,1.15,white,width=.5)
    p.box(19.4,5.45,.6,1.3,white);p.oval(19.975,5.475,1.65,1.25)
    p.ln(25.44,7.83,25.44,10.73,1.1)
    c.setStrokeColor(INK);c.setLineWidth(.6)
    c.arc(p.X(22.54),p.Y(4.93),p.X(28.34),p.Y(10.73),90,90)
    if detail:
        p.txt(21.4,1.2,'SHOWER',10,True);p.txt(21.4,.82,'48" x 42" assumed',8)
        p.txt(25.1,2.68,'40" CLASS VANITY',8,True)
        p.txt(21.8,6.8,'WC FACING EAST',8,True)
    else:p.txt(23,4.2,'BATHROOM',8,True)

def kitchen(p,labels=True):
    p.box(16.75,2.1,2.1,5.75,white);p.box(11.9,0,6.95,2.1,white)
    p.box(9.5,0,2.4,2.4,PALE)
    p.box(13.3,.3,1.8,1.5,PALE)
    for x in (13.75,14.65):p.oval(x-.24,.85,.48,.48)
    p.box(17.15,3.675,1.3,1.95,white,width=.5)
    p.box(16.75,6.025,2.1,1.45,PALE,width=.5)
    if labels:
        p.txt(10.7,1,'FRIDGE',6.5,True);p.txt(17.8,6.55,'DW',6.5,True)
        p.txt(17.8,4.55,'SINK',6.5,True);p.txt(14.2,2.6,'COOKTOP',6.5,True)

def loft(p,fill=False):
    if fill:p.box(16.75,.161,10.25,20.678,PALE,BLUE,1)
    for a,b in [((16.75,.161),(27,.161)),((16.75,20.839),(27,20.839)),((16.75,.161),(16.75,20.839))]:p.ln(*a,*b,1.1,BLUE,[5,3])

def panel(p,detail=False):
    # Owner identifies corner/wall only. Symbol is NOT a measured box footprint.
    p.box(26.85,.65,.3,1.15,None,RED,1.5)
    p.ln(26.55,.3,26.55,3.5,1,RED,[3,2])
    if detail:
        line(p.X(27.1),p.Y(1.23),704,188,1,RED)
    else:
        line(p.X(27.1),p.Y(1.23),675,218,1,RED)
        text(680,217,'EP-1',8,True,RED)

# G100: Explicit hierarchy and assumptions; no unsupported new measured facts.
page('Construction coordination / R08 update','Furniture-free plans added to the current east-loft design. Existing 17-page R07 packet follows as a reference section.','G100','17 x 11 in landscape / Actual Size')
text(60,648,'READ THESE SIX NEW SHEETS FIRST',13,True)
y=para(60,624,'This revision adds assumed, dimensioned construction plans for the fixed work only. No bed, sofa, chair, table, luggage bench or guest wardrobe is shown on A010 / A110 / A120 / A210. Retained R07 drawings and illustrations follow on packet pages 7-23 for design context.',530,10.5,16)
notes(60,y-14,'SCOPE TO COORDINATE',[
    'Bathroom in southeast corner; L kitchenette on its west face and south-wall return; full east loft above. Fixed layout remains the current R07 working assumption.',
    'East doors: double glass SWINGING / HINGED pair; retain or replace to suit verified conditions and approved egress. The earlier slider proposal remains superseded.',
    'Remove south exterior door and infill west utility-door opening only after egress, utility access and framing review. Existing opening dimensions / exact locations must be measured.',
    'W04, the WESTERNMOST SOUTH window (photo-right when looking south), is a POSSIBLE removal only. Baseline retains it; no demolition or TV position is approved.',
    'EP-1: owner reports existing electrical panel / fuse box on EAST wall near SOUTHEAST corner. It conflicts with the proposed bathroom area; likely relocation must be resolved with electrician before framing / wet work.'
],530)
text(665,648,'NEW CONSTRUCTION SHEETS',13,True)
rows=[('G100','Revision, scope and dimensional status'),('A010','Furniture-free overall plan / opening changes'),('A110','Bathroom enlargement / electrical conflict'),('A120','Kitchenette enlargement / cabinet allowances'),('A210','Loft plan / roof and platform section'),('G610','Site measurement and decision return sheet')]
y=618
for tag,desc in rows:
    text(665,y,tag,10,True,BLUE);text(730,y,desc,9.5)
    c.linkRect('',tag,(665,y-4,1165,y+14),relative=0,thickness=0)
    line(665,y-10,1165,y-10,.4,WALL);y-=31
notice(665,274,500,127,'ASSUMED = MODEL VALUE / F.V. = FIELD VERIFY','Overall model interior: 27\'-0" x 21\'-0". Earlier building estimates were about 32\'-0" x22\'-0" wall-to-wall (38\'-0" including east deck). The surveyed usable interior / utility-room boundary is NOT established. Reconcile these before setting out partitions or ordering work.')
notice(665,114,500,142,'DIMENSION AND DRAWING PRIORITY','New R08 construction sheets govern the added scope, especially EP-1. R07 pages 7-23 remain design references and omit the panel. Model dimensions are not as-built, rough-opening or fabrication dimensions. Written field-verified dimensions and approved final design govern. All opening closures remain subject to code confirmation.')
para(60,112,'Print 17 x 11 inches at 100% / Actual Size. The vector plans have stated scales; photo and elevation studies must not be scaled. Field verify every dimension shown.',530,9,13)
c.showPage()

# A010: All fixed work, no furniture; no invented door coordinates.
page('Furniture-free overall construction plan','Dimensions describe the assumed 27\'-0" x21\'-0" model interior. Measure actual usable space and openings before setting out.','A010','1/4" = 1\'-0" at 17 x 11 in')
p=Plan(116,225,18);shell(p);bath(p);kitchen(p);loft(p);panel(p)
p.txt(10,12,'OPEN STUDIO / NO FURNITURE SHOWN',8.5,True)
p.txt(21.7,12.2,'EAST LOFT ABOVE',7.7,True,BLUE)
p.txt(23,16.8,'ENTRY',7,True);p.txt(24,9,'D01',7,True)
p.box(10.65,20.55,3.1,.45,PALE,GRAY,.5);p.txt(12.2,19.9,'EXISTING HVAC / F.V.',5.7)
# South photo confirms door at eastern end, but exact interval is unknown.
p.ln(23.5,-.5,26.7,-.5,2,RED,[3,2]);p.txt(24.9,-1.4,'D03 / FIELD LOCATE',6.1,True,RED)
# West opening is mid-wall in prior description, not surveyed.
p.ln(-.55,9.6,-.55,12.2,2,RED,[3,2]);p.txt(2.3,11,'D04 / FIELD LOCATE',5.7,True,RED)
dimh(p.X(0),p.X(27),p.Y(24),p.Y(21.4),'27\'-0" ASSUMED / F.V.')
dimv(p.Y(0),p.Y(21),p.X(-3),p.X(-.5),'21\'-0" ASSUMED / F.V.')
dimh(p.X(0),p.X(18.85),p.Y(-3),p.Y(0),'18\'-10" TO BATH WEST PARTITION / F.V.')
dimh(p.X(19.15),p.X(27),p.Y(-3),p.Y(0),'7\'-10" CLEAR / F.V.')
dimh(p.X(16.75),p.X(27),p.Y(19.4),p.Y(20.84),'10\'-3" LOFT DEPTH / F.V.')
north(669,605);scale_bar(116,135,8,18)
text(116,106,'Blue dash = loft above | Red dash = opening/panel coordination | Amber W04* = optional removal',7.6,color=GRAY)
notes(752,650,'FIXED WORK / OPENING KEY',[
    'A110: bath clear about 7\'-10" x7\'-7". A120: kitchenette arrangement. A210: loft footprint / roof section. Every value assumed until field verified.',
    'D02 EAST: model opening 5\'-0" wide, south edge 15\'-2" from southeast corner. These are placeholders, not a door order. Confirm active-leaf clear opening, swing, landing and final approved size.',
    'D03 SOUTH: remove and infill after approval. Red segment marks eastern-end vicinity only, not surveyed jambs. Record exact opening on G610.',
    'D04 WEST: infill access opening after review; keep equipment access from outside. Red segment marks approximate vicinity only. Record actual jamb positions.',
    'W04*: optional removal of westernmost south window only. W05, the eastward / photo-left south window over counter, remains. Field verify fridge / window clearance.',
    'EP-1 is on east wall at southeast corner, per owner. Symbol / red extent is schematic, not panel size or a working-clearance boundary. Likely relocate; destination TBD.',
    'Confirm final egress / escape requirements with Ogunquit before either door or optional window is closed. No TV mounting or replacement panel position selected.'
],425,9.2)
c.showPage()

# A110: Bathroom dimensions, no optional furniture or linen cabinet.
page('Bathroom / dimensioned fixed-work plan','Southeast location; north outward-swinging hinged entry. EP-1 conflict must be resolved before bathroom construction.','A110','3/4" = 1\'-0" at 17 x 11 in')
p=Plan(132,100,54,19.15,0)
wall(p,27,0,.34,7.85);wall(p,18.85,-.34,8.49,.34);bath(p,True)
win_v(p,4.4,6.8,27,'W06');panel(p,True)
p.txt(24,8.6,'D01 / 36" NOMINAL',8.2,True);p.txt(22.2,10.05,'NORTH / TO OPEN STUDIO',8,True)
dimh(p.X(19.15),p.X(27),p.Y(4.55),p.Y(4.4),'7\'-10" ASSUMED FINISHED CLEAR / F.V.')
dimv(p.Y(0),p.Y(7.55),p.X(18.05),p.X(18.85),'7\'-7" ASSUMED FINISHED CLEAR / F.V.')
dimh(p.X(19.15),p.X(22.5),p.Y(7.08),p.Y(7.55),'3\'-4" +/-',8)
dimh(p.X(22.5),p.X(25.5),p.Y(7.08),p.Y(7.55),'3\'-0" NOMINAL',8)
dimh(p.X(25.5),p.X(27),p.Y(7.08),p.Y(7.55),'1\'-6" +/-',8)
p.ln(19.15,6.1,22.15,6.1,.5,BLUE,[3,2]);p.txt(22.1,5.9,'WC CL',7,color=BLUE)
dimv(p.Y(6.1),p.Y(7.55),p.X(22.1),p.X(21.6),'17" +/- TO CL',7.3)
text(710,188,'EP-1 EXISTING PANEL',8.2,True,RED)
para(710,173,'East wall / southeast vicinity; exact offset and box dimensions F.V. Likely relocation.',130,7.8,11,RED)
north(655,632)
notes(852,650,'FIXTURES / FINISHED DIMENSIONS',[
    'Shower: 48" x42" tray test. Establish selected base, curb, waterproofing, glass and entry; plumbing rough-ins TBD.',
    'Vanity: 40" class; model about 41" wide x24" deep. Allow finish / filler space and select product before layout.',
    'WC on west partition, facing east. Centerline about 17" from north finished wall in model. Verify selected fixture rough-in, finished side / front clearances.',
    'D01: 36" nominal model opening; north face, east-jamb hinge, outward swing. Confirm frame, leaf and resulting usable clear opening; do not order from symbol.',
    'West / north partition thickness modeled 3.6" only. Actual structural / plumbing / finish assemblies change bath clear dimensions.',
    'W06 east window: modeled south edge 4\'-5" from southeast corner, about 29" wide, sill 4\'-0" AFF. Existing dimensions / privacy F.V.'
],325,9)
notice(852,106,325,147,'ELECTRICAL HOLD / EP-1','Owner locates fuse box in proposed bathroom footprint. Electrician to verify service/feed, circuits and exact location; review bathroom / wet-area conflict, access and working space, and choose compliant relocation outside bathroom before framing or wet work. New location is not selected.')
para(710,315,'Assumed finished ceiling: 7 ft. Field verify finishes, loft and services; no rough-in coordinates issued.',130,8,11)
c.showPage()

# A120: L dimensions and appliance envelopes; room remains furniture-free.
page('Kitchenette / dimensioned cabinet allowances','South wall return plus west face of bath. Appliance / cabinet envelopes are assumptions; select products and field verify.','A120','1/2" = 1\'-0" at 17 x 11 in')
p=Plan(104,295,36,8.5,0)
wall(p,8.5,-.34,11.0,.34);wall(p,18.85,0,.3,7.85);kitchen(p)
win_h(p,13.7,16.1,0,'W05 RETAIN')
p.txt(19.8,4,'BATH',8,True);p.txt(14.2,6.4,'OPEN STUDIO',8,True)
p.ln(16.75,7.85,18.85,7.85,1.2,BLUE,[4,2]);p.txt(15.6,8.05,'LOFT ABOVE',7.5,True,BLUE)
dimh(p.X(9.5),p.X(11.9),p.Y(3.3),p.Y(2.4),'29" FRIDGE ENVELOPE',8)
dimh(p.X(11.9),p.X(18.85),p.Y(-1.8),p.Y(0),'6\'-11" SOUTH COUNTER / F.V.')
dimh(p.X(9.5),p.X(18.85),p.Y(-3),p.Y(0),'9\'-4" TOTAL FRIDGE + COUNTER / F.V.')
dimv(p.Y(0),p.Y(7.85),p.X(20.8),p.X(19.15),'7\'-10" OVERALL L LEG / F.V.')
dimv(p.Y(2.1),p.Y(7.85),p.X(15.9),p.X(16.75),'5\'-9" EXPOSED RETURN',8)
dimh(p.X(16.75),p.X(18.85),p.Y(9.15),p.Y(7.85),'25" TOP DEPTH',8)
dimh(p.X(11.9),p.X(13.7),p.Y(-.85),p.Y(0),'22" +/- TO GLASS',7.2)
north(615,615)
text(76,146,'SOUTH COUNTER / WINDOW RELATIONSHIP',10.5,True)
para(76,126,'Fridge east edge to W05 glazing:about 22"; to modeled trim:about 21". These photo-based assumptions do not establish existing clearance. Verify trim, full fridge envelope, door travel, handle and ventilation gaps; shift fridge if actual conflict.',620,9,13)
notes(755,650,'PRODUCTS / CABINET FABRICATION HOLD',[
    'Counter depth modeled 25.2"; south counter length 83.4". Overall fridge + counter length 112.2". L leg to north end94.2". Dimensions rounded on drawing; all F.V.',
    'Fridge footprint about 29" x29". This is a planning box, not a cabinet opening. Allow the selected manufacturer\'s ventilation, hinge and handle clearances.',
    'Sink on west face of bath. Model sink envelope about 16" deep x23" along return. Compact dishwasher allowance about 18" along return; select final unit and filler / panel details.',
    'Two-burner cooktop on south return. Preserve future range flexibility as a planning goal only; selected cooktop/range clearances, electrical load and cabinetry require separate coordination.',
    'Microwave, upper cabinets, backsplash, outlet layout and exhaust are not dimensioned here. Coordinate under loft, actual windows / sill heights and selected appliances.',
    'Existing south window W05 stays above counter. Model sill 4\'-0" / head 6\'-0" AFF only; verify height and appliance/window relationships before cabinets are ordered.'
],420,9.3)
notice(755,105,420,108,'PLUMBING / ELECTRICAL COORDINATION','Determine finished counter height, supplies / waste / vent, dishwasher connections, appliance circuits, lighting and receptacles with trades. Do not treat fixture outlines as centerline rough-in coordinates. Coordinate EP-1 relocation before enclosing the bathroom / kitchen walls.')
c.showPage()

# A210: Assumed platform and roof; no member sizing or sleep approval.
page('East loft / furniture-free plan and section','Storage-platform working assumption above bath / entry / part of kitchen. Roof profile, support design and access remain unresolved.','A210','1/4" = 1\'-0" at 17 x 11 in')
text(72,650,'LOFT PLAN / NORTH UP',11.5,True)
p=Plan(110,231,18);p.box(0,0,27,21,None,GRAY);loft(p,True)
p.txt(8,12,'OPEN VAULTED STUDIO',8.2,True)
p.txt(21.8,12,'EAST PLATFORM',9,True);p.txt(21.8,10.7,'~212 SF MODEL ONLY',8)
p.txt(21.8,9.4,'No furniture shown',7.5)
p.ln(16.75,0,16.75,21,1.2,BLUE,[5,3])
text(147,390,'OPEN EDGE / ACCESS / GUARD DESIGN TBD',7.5,True,BLUE)
line(360,386,p.X(16.75),p.Y(10),.7,BLUE)
dimh(p.X(16.75),p.X(27),p.Y(-1.9),p.Y(0),'10\'-3" PLATFORM DEPTH / F.V.')
dimv(p.Y(.161),p.Y(20.839),p.X(28.8),p.X(27),'20\'-8" +/- PLATFORM / F.V.')
dimv(p.Y(0),p.Y(21),p.X(-2),p.X(0),'21\'-0" ROOM SPAN / F.V.')
north(642,608);scale_bar(110,153,8,18)
text(735,650,'SOUTH-TO-NORTH ROOF SECTION',11.5,True)
q=Plan(735,363,18)
for a,b in zip([(0,7.5),(7.5,11),(13.5,11)],[(7.5,11),(13.5,11),(21,7.5)]):q.ln(*a,*b,1.8)
q.ln(0,0,21,0,.8,GRAY);q.box(.161,7.075,20.678,.5,PALE,INK)
q.txt(0,-.8,'SOUTH',8,True);q.txt(21,-.8,'NORTH',8,True)
dimv(q.Y(.075),q.Y(7.075),q.X(2.1),q.X(.161),'7\'-0" CLEAR +/-',8)
q.ln(10.5,7.575,10.5,11,.7,GRAY)
q.txt(14,9.35,'41" +/- MAX',8,True);q.txt(14,8.65,'ABOVE DECK',7.5)
q.txt(11,5.7,'6" CONCEPTUAL BUILD-UP',8,True);q.txt(11,4.7,'Not member sizing',8)
text(924,588,'11\'-0" +/- assumed center height',9,align='center')
text(924,572,'7\'-6" +/- assumed low sides / 6\'-0" center flat',8.1,color=GRAY,align='center')
notes(735,312,'FIELD / STRUCTURAL DESIGN REQUIRED',[
    'Field measure actual roof slopes, side / center heights, flat width, floor buildup and usable loft edges. End setbacks shown about 2" each are model roof-fit allowances only.',
    'Designer to establish use, loads, joist direction / depth, supports, connections and effect on openings / bathroom ceiling. No member sizes or spans are approved.',
    'About41" maximum above platform; an 8" mattress leaves about 33" in model. This is not an approved sleeping loft. Confirm permitted use, access and edge protection with design / code team.'
],435,9)
para(76,107,'Platform west edge aligns with kitchenette counter face in model. Resolve access / service conflicts, EP-1 relocation, HVAC airflow and maintenance before loft framing.',595,9,13)
c.showPage()

# G610: useful field sheet for contractor, no fictitious exact demo/panel offsets.
page('Site measurement / decision return sheet','Record verified dimensions before layout, demolition, door/window orders, electrical relocation or cabinet fabrication.','G610','Worksheet / not to scale')
text(60,650,'MEASURE FROM FINISHED INTERIOR CORNERS / RECORD UNITS',11.5,True)
text(60,625,'Item / assumption to check',9,True);text(595,625,'Verified dimension / condition',9,True);text(980,625,'Initials / date',9,True)
line(60,613,1168,613,.8,WALL)
rows=[
 ('Usable interior E-W / N-S; utility-room boundary','27\'-0" x21\'-0" model; reconcile earlier32\'-0" x22\'-0" estimate'),
 ('Bath finished clear / partition thickness / ceiling','7\'-10" x7\'-7" / 3.6" model partition / 7\'-0" ceiling'),
 ('W04 optional SOUTH WEST window','SW corner to near jamb; W x H; sill / head; operation'),
 ('W05 retained SOUTH EAST window / fridge','SW corner to jamb; W x H / trim; fridge clearance / swing'),
 ('W06 bath EAST window','SE corner to near jamb; W x H; sill / head; operation'),
 ('D02 EAST hinged glass pair','SE corner to jamb; rough / clear opening; leaves / swing / landing'),
 ('D03 SOUTH door removal / infill','Exact jamb offsets / opening W x H / header / wall build-up'),
 ('D04 WEST door infill / utility access','Exact jamb offsets / opening W x H / equipment access'),
 ('EP-1 EAST wall / SOUTHEAST vicinity','SE corner to panel; box W x H / AFF; feed / circuits / access'),
 ('Kitchen counters / appliances / services','Actual cabinet runs, depth / height; products / ventilation / rough-ins'),
 ('Loft / roof / supports / mechanical clearances','Side + ridge heights; roof flat / slopes; platform dimensions / access'),
]
y=590
for title,sub in rows:
    text(60,y,title,9.3,True);text(60,y-14,sub,8.1,color=GRAY)
    line(595,y-5,944,y-5,.5,WALL);line(980,y-5,1168,y-5,.5,WALL)
    line(60,y-23,1168,y-23,.35,WALL);y-=38
notes(60,150,'DECISIONS TO CLOSE',[
    'W04: RETAIN baseline / REMOVE only after owner choice + code review. D02: final approved hinged pair. D03 / D04: closure approval and infill details.',
],535,9)
notes(655,150,'PANEL RELOCATION / CODE REVIEW',[
    'Electrician: proposed new panel location ____________________. Confirm feed / circuit extensions, access / working space and any shutdowns. Final egress / loft use / structural approvals remain pending.'
],520,9)
c.showPage();c.save()

# Append exact source pages; add packet pagination without changing their design content.
add=fitz.open(TMP/'R08_addendum.pdf');old=fitz.open(SOURCE)
assert len(add)==6 and len(old)==17
final=fitz.open();final.insert_pdf(add);final.insert_pdf(old)
# Resolve the ReportLab named cover destinations explicitly after concatenation.
for i in range(6):
    yy=618-i*31
    final[0].insert_link({'kind':fitz.LINK_GOTO,'from':fitz.Rect(665,H-(yy+14),1165,H-(yy-4)),'page':i,'to':fitz.Point(0,0)})
# Preserve any actionable links in the retained source after moving it six pages.
for i in range(len(old)):
    existing=final[i+6].get_links()
    if not existing:
        for link in old[i].get_links():
            spec={k:v for k,v in link.items() if k not in ('xref','id')}
            if spec.get('kind')==fitz.LINK_GOTO:spec['page']+=6
            if spec.get('kind') in (fitz.LINK_GOTO,fitz.LINK_URI):final[i+6].insert_link(spec)
for i in range(6,len(final)):
    p=final[i]
    # Clear old R07 page counter, retaining original sheet/revision identification.
    p.draw_rect(fitz.Rect(1100,751,1184,765),fill=(.933,.953,.965),color=None,overlay=True)
    p.insert_textbox(fitz.Rect(1090,752,1178,765),f'{i+1} / 23',fontsize=7.5,fontname='helv',color=(.345,.4,.451),align=2)
    p.insert_textbox(fitz.Rect(660,759,1082,770),'R08 construction supplement: packet pp 1-6; EP-1 panel omitted in retained R07 views.',fontsize=6.3,fontname='helv',color=(.6,.25,.18))
toc=[[1,'R08 - Construction coordination / field verification',1]]
toc += [[2,tag+' - '+desc,i+1] for i,(tag,desc) in enumerate([
 ('G100','Revision / scope'),('A010','Furniture-free overall plan'),('A110','Bathroom / electrical conflict'),('A120','Kitchenette dimensions'),('A210','Loft plan / section'),('G610','Field measurement return sheet')])]
toc.append([1,'R07 - Retained current design / views',7])
for row in old.get_toc():toc.append([2,row[1],row[2]+6])
final.set_toc(toc)
final.set_metadata({'title':'43 Cedar ADU - Contractor Instructions R08 - Dimensioned fixed-work plans',
 'author':'43 Cedar project','subject':'Assumed dimensions / furniture-free bathroom, kitchenette, loft, opening and panel coordination',
 'keywords':'43 Cedar, ADU, R08, field verify, blueprint, electrical panel'})
target=OUT/'43_Cedar_ADU_Contractor_Instructions_R08.pdf'
final.save(target,garbage=4,deflate=True)
manifest={'input_library_file_id':'libfile_fde3_f-87463f5d49dc8191aaa7cb40b0064a41_bfd6eafc253c81918b5f4bbb1d3c479a',
 'input_library_version':2,'input_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
 'output':str(target),'output_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'pages':23,
 'new_sheets':['G100','A010','A110','A120','A210','G610'],
 'dimension_basis':'R07 model coordinates; assumed / F.V.; no measured panel or demolition opening coordinates',
 'scope':'Furniture-free construction addendum; existing R07 design reference retained; W04 optional only; EP-1 owner reported east/SE, relocation likely, new location TBD'}
(ROOT/'MANIFEST.json').write_text(json.dumps(manifest,indent=2))
print(target)
