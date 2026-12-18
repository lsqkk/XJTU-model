from pathlib import Path
psource=Path('pairs3.py').read_text(encoding='utf8')
exec(psource[:psource.index('views=')])
views={'Shop':((9,-252,5.65),(0,-259.5,6.8),28),'Ring':((1,-361,99),(0,-283,9),43),'Over':((1,-307,115),(0,-284,7),52),'Inner':((-12,-305,13),(1,-269,7.4),29),'Pass':((22,-255,5.64),(0,-255,6.42),27),'Stairs':((1,-346,12),(0,-303,7),35),'Entry':((0,-216,11),(0,-251,11),32)}
exec(psource[psource.index('exec(("if'):].replace('else 7','else 9'))
