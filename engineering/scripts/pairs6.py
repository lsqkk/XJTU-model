from pathlib import Path
psource=Path('pairs3.py').read_text(encoding='utf8')
exec(psource[:psource.index('views=')])
views={'ShengFront':((40,-239.46,5.78),(31,-239,5.88),44),'ShengSide':((35.2,-241.46,6.16),(31,-239,5.89),24),'ShengDetail':((34.7,-240.35,7.6),(31.22,-239,7.02),57)}
exec(psource[psource.index('exec(("if'):].replace('else 7','else 20').replace('else 3"', 'else 8"'))

