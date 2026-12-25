export const places = [
  { id: 'south', name: '南门', type: '校园入口', image: 'south', walk: [-5, 6.23, 606], point: [0, 5, 594], offset: [-55, 58, 93], zone: 'campus-south', description: '从南门向北，沿南北中轴进入兴庆校区。' },
  { id: 'main', name: '主楼 E 座', type: '主楼群', image: 'main', walk: [4, 11, 137], point: [0, 29, 77], offset: [38, 39, 75], zone: 'main-buildings', pano: 'main', description: '在主楼南庭抬头看塔冠，再沿两侧台阶向中轴走去。' },
  { id: 'library', name: '钱学森图书馆', type: '图书馆', image: 'library', walk: [-1.2, 6.17, 52.6], point: [0, 18, 7], offset: [-49, 25, 73], zone: 'qian-xuesen-library', pano: 'library', description: '看南馆入口，也可以进入北馆的 Cycles 全景，沿窗光看清台阶、立柱和门厅。' },
  { id: 'tower', name: '腾飞塔与前池', type: '校园地标', image: 'tower', walk: [-2, 0.47, -146], point: [0, 8, -196], offset: [-29, 27, 57], description: '从北馆前池向北看，塔身、女神雕像和两侧树列在主轴上依次展开。' },
  { id: 'yifu', name: '逸夫科学馆', type: '教学与科研', image: 'yifu', walk: [36, 6.08, 95], point: [107, 18, 58], offset: [42, 59, 53], zone: 'teaching-buildings', description: '绕看幕墙、尖角与屋顶，观察建筑如何收进校园道路的转角。' },
  { id: 'math', name: '数学楼', type: '教学楼', image: 'math', walk: [0, -1.85, -258.82], point: [0, 12, -282], offset: [20, 29, 52], zone: 'teaching-buildings', description: '从彭康路靠近中一楼门廊，沿校园北端继续浏览。' },
];

export const route = ['south', 'main', 'library', 'tower', 'math'];
export const getPlace = id => places.find(place => place.id === id);
export const atlasUV = ([x, , z]) => [(x + 560) / 1120, (z + 475) / 1120];
export const asset = file => new URL(file, document.baseURI).href;


export const campusZones = ['campus-core', 'campus-south', 'main-buildings', 'qian-xuesen-library', 'campus-canteens', 'teaching-buildings', 'perimeter-vegetation'];
