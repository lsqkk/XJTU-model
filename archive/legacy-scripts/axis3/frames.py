from pathlib import Path
import cv2 as c,numpy as np
from PIL import Image,ImageOps
D=Path('axis3')
idx=Path('engineering/asset-index/index.txt').read_text(encoding='utf-8-sig').splitlines()
for i in [24,25,26,27,28,33,34,35,53,55,56,57,58,59,60,61,73,74,76,78,85,86,88,92,96,97]:
 cap=c.VideoCapture(idx[i]);print(i,idx[i],flush=True)
 if not cap.isOpened():continue
 cap.set(1,int(cap.get(7)*.5));ok,a=cap.read()
 if ok:c.imwrite(f'axis3/v{i}.jpg',a);c.imwrite(f'axis3/m{i}.jpg',c.resize(a,(330,186)))
 cap.release()
