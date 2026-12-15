from PIL import Image
import statistics
im = Image.open('/tmp/simulide-v2/test-iteration1.png')
w,h = im.size
def med(box,label):
    px = list(im.crop(box).getdata())
    med = tuple(int(statistics.median(c[i] for c in px)) for i in range(3))
    print(label, med)
med((int(w*0.40),2,int(w*0.65),42),'topbar-median')
med((int(w*0.30),45,int(w*0.70),80),'toolbar2-median')
med((int(w*0.35),int(h*0.3),int(w*0.55),int(h*0.6)),'canvas-median')
med((int(w*0.02),int(h*0.3),int(w*0.18),int(h*0.6)),'list-median')
med((int(w*0.78),int(h*0.3),int(w*0.95),int(h*0.6)),'right-median')
med((int(w*0.35),int(h*0.88),int(w*0.70),int(h*0.97)),'bottomlog-median')
med((int(w*0.02),int(h*0.88),int(w*0.20),int(h*0.97)),'bottomleft-median')
