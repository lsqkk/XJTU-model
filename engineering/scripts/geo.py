import xml.etree.ElementTree as ET,numpy as np
r=ET.parse('area.osm')
def tags(e):return {a.get('k'):a.get('v') for a in e.findall('tag')}
nodes={e.get('id'):np.array([(float(e.get('lon'))-108.979)*92100,(float(e.get('lat'))-34.246)*111000]) for e in r.findall('node')}
ways=[(np.array([nodes[a.get('ref')] for a in w.findall('nd')]),tags(w)) for w in r.findall('way')]
if __name__=='__main__':
 for a,t in ways:
  if t.get('name') in ['钱学森图书馆','四大发明广场','腾飞塔','兴庆湖','主楼','中一楼','北门','思源活动中心']:print(t,a.min(0),a.max(0),a.round(1) if '钱' in t['name'] else '')
 print(sum('building'in t for a,t in ways))
