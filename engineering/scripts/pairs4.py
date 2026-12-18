from pathlib import Path
psource=Path('pairs3.py').read_text(encoding='utf8')
exec(psource[:psource.index('views=')].replace('psource','src'))
views={'SW':((11,-543,43),(72,-508,11),33),'Field':((18,-577,149),(139,-438,4),36),'Side':((53,-429,99),(159,-442,5),26),'Fence':((114,-481,14),(132,-354,12),47),'Home':((16,-497,66),(109,-563,10),35)}
exec(psource[psource.index('exec(("if'):].replace('else 7','else 9'))

