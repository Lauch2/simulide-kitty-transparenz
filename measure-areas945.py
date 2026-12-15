
from PIL import Image
import statistics as st, sys
im=Image.open(sys.argv[1]).convert('RGB')
def med(box):
    px=[im.getpixel((x,y)) for y in range(box[1],box[3],2) for x in range(box[0],box[2],2)]
    if not px: return None
    return tuple(int(st.median([p[i] for p in px])) for i in range(3))
areas = {
 'toolbar1': (200,6,400,18), 'editor-toolbar': (760,6,930,18),
 'canvas': (250,150,600,400), 'tabbar': (4,15,16,30), 'search': (4,30,16,45),
 'tree': (4,75,16,90), 'track': (132,75,146,90),
 'editor-pane': (760,100,920,300), 'info': (180,860,320,900),
 'log': (400,960,700,1005), 'logtrack': (346,965,356,995),
}
for k,b in areas.items(): print(f"{k:16s}", med(b))
