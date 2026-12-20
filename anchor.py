"""No annotations, file names, or DOM enter the policy."""
import re
from PIL import Image
def pick(instruction,lines,size,path,refuse=False):
 action,obj=instruction.lower().split(' for ')
 words=[]
 for box,text,confidence in lines:
  x,y=[sum(z)/4 for z in zip(*box)]
  words.append((re.sub('[^a-z]','',text.lower()),x,y))
 names=[y for s,x,y in words if s==obj]
 if not names:return 'not_found' if refuse else 'fallback',None
 if len(names)>1:return 'ambiguous' if refuse else 'fallback',None
 hits=[(x,y) for s,x,y in words if s==action and abs(y-names[0])<=20]
 if len(hits)!=1:return 'invalid' if refuse else 'fallback',None
 x,y=hits[0]
 if refuse:
  with Image.open(path) as im:
   crop=im.convert('RGB').crop((int(x)-22,int(y)-15,int(x)+22,int(y)+15))
   if all(max(rgb)-min(rgb)<6 for rgb in crop.getdata()):return 'disabled',None
 return 'point',[round(c*1000/(n-1),4) for c,n in zip((x,y),size)]
