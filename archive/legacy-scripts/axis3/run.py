from pathlib import Path
for name in ['build','render3']:exec(Path('axis3/'+name+'.py').read_text(encoding='utf-8-sig'))
