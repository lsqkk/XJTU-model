from pathlib import Path
src=Path('pairs.py').read_text(encoding='utf8')
exec(src.split("if __name__")[0])
views={'Museum':((50,-511,6.08),(63,-510,8.05),25),'East':((11,-543,43),(72,-508,11),33),'North':((2.5,414,-.45),(0,399,-1.34),34),'Tree':((1,-101,6.1),(0,-84,5.84),32),'Gate':((0,-605,5.62),(0,-580,6.33),36),'Hall':((-4,-558,7.2),(0,-494,14.7),30),'Air':((48,-620,92),(0,-510,10),31),'Tablet':((1.7,-91,6.7),(3,-84,5.7),31),'Seal':((.5,404,1.42),(0,399,1.43),47)}
exec(("if __name__"+src.split("if __name__")[1]).replace("s.view_settings.exposure=1.67 if i=='SiYuan' else -.38","pass").replace("960","1200").replace("630","788").replace("5 if tag=='new' else 3","(24 if 'Museum' in sys.argv and len(sys.argv[sys.argv.index('--'):])==3 else 7) if tag=='after' else 3"))



