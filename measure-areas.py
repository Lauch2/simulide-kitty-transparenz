
from PIL import Image
import statistics as st, sys
im=Image.open(sys.argv[1]).convert('RGB')
def med(box):
    px=[im.getpixel((x,y)) for y in range(box[1],box[3],2) for x in range(box[0],box[2],2)]
    if not px: return None
    return tuple(int(st.median([p[i] for p in px])) for i in range(3))
areas = {
 'toolbar1': (350,6,1200,18), 'editor-toolbar': (1400,6,1880,18),
 'canvas': (400,150,1200,600), 'tabbar': (4,15,16,30), 'search': (4,30,16,45),
 'tree': (4,75,16,90), 'track': (272,75,284,90),
 'editor-pane': (1450,150,1850,600), 'info': (320,880,540,990),
 'log': (700,880,1200,990), 'logtrack': (1368,900,1378,980),
 'splitterV': (289,200,292,400),
}
for k,b in areas.items(): print(f"{k:16s}", med(b))
