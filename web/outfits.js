/*
 * 15 套造型数据。服装以 B 站《天野阳菜的衣橱》(BV1h79GYtE8D) 的逐套标注为准。
 *
 * 序列帧接入方式：把每套生成的帧放进 frames.dir 指向的目录，文件名按
 * pattern + ext 命名即可自动生效，页面不需要改动。
 *   dir        桌面端帧目录（建议 1080×1920 WebP）
 *   dirSmall   手机端帧目录（可选，建议 720×1280 WebP；缺省时用 dir）
 *   count      帧数（36 = 每 10° 一帧）
 *   pattern    {index:02} → 00、01 … 35
 *   ext        webp / jpg / png
 *   files      可选：直接列出每一帧的路径，优先于 dir/pattern（适合先用现有图试转盘）
 * 找不到帧时会自动回退到 cover（正面单图），页面照常可用。
 */
window.HINA_OUTFITS = [
  {
    id: '01',
    name: '经典日常',
    category: '日常',
    scene: '影片开篇的日常造型，天台祈晴和街头奔跑都穿这套。',
    points: [
      '白色无袖拉链连帽衫，带兜帽和白色抽绳',
      '西瓜红内搭，领口与下摆露出',
      '翻边牛仔短裤',
      '浅蓝短袜',
      '红白配色运动鞋',
    ],
    cover: 'assets/cover/01_classic.jpg',
    frames: { dir: 'assets/frames/01_classic_turntable', dirSmall: 'assets/frames/01_classic_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '02',
    name: '麦当劳制服',
    category: '工作',
    scene: '阳菜在麦当劳打工时的工作服。',
    points: [
      '蓝色短袖工作衬衫，左胸有工牌',
      '黑色长围裙，红色绑带',
      '灰色平顶帽，红色帽带',
      '深灰色西裤',
      '深棕色工作鞋',
    ],
    cover: 'assets/cover/02_mcd.jpg',
    frames: { dir: 'assets/frames/02_mcd_turntable', dirSmall: 'assets/frames/02_mcd_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '03',
    name: '歌舞伎町 / 涩谷',
    category: '礼服',
    scene: '阳菜盛装去歌舞伎町、差点被留下的那场戏。',
    pair: '07',
    points: [
      '浅粉色无袖缎面连衣裙，及膝 A 字裙摆',
      '白色无袖连帽背心，敞开穿',
      '黑色高跟凉鞋',
    ],
    cover: 'assets/cover/03_kabukicho.jpg',
    frames: { dir: 'assets/frames/03_kabukicho_turntable', dirSmall: 'assets/frames/03_kabukicho_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '04',
    name: '第一次去女生家',
    category: '日常',
    scene: '帆高第一次到阳菜家做客时穿的黄色连帽背心。',
    pair: '05',
    points: [
      '明黄色无袖连帽背心，白色抽绳，胸前白色小鸟印花',
      '西瓜红内搭，从袖口露出',
      '蓝色超短裤',
      '粉色拖鞋',
    ],
    cover: 'assets/cover/04_yellow.jpg',
    frames: { dir: 'assets/frames/04_yellow_turntable', dirSmall: 'assets/frames/04_yellow_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '05',
    name: '做饭',
    category: '日常',
    scene: '在家做饭，黄色连帽背心外系一条红围裙。',
    pair: '04',
    points: [
      '明黄色无袖连帽背心，白色抽绳，胸前白色小鸟印花',
      '红色围裙，系腰带',
      '蓝色超短裤',
      '粉色拖鞋',
    ],
    cover: 'assets/cover/05_apron.jpg',
    frames: { dir: 'assets/frames/05_apron_turntable', dirSmall: 'assets/frames/05_apron_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '06',
    name: '居家服',
    category: '日常',
    scene: '在家的便服，白色太阳印花 V 领 T 配蓝短裤。',
    points: [
      '白色 V 领短袖 T 恤，胸前黄色太阳印花',
      '蓝色超短裤',
      '粉色拖鞋',
    ],
    cover: 'assets/cover/06_home.jpg',
    frames: { dir: 'assets/frames/06_home_turntable', dirSmall: 'assets/frames/06_home_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '07',
    name: '婚礼放晴',
    category: '礼服',
    scene: '为婚礼祈晴时穿的粉色缎面连衣裙。',
    pair: '03',
    points: [
      '浅粉色无袖缎面连衣裙，V 领',
      '宽腰带',
      '及膝 A 字裙摆',
      '黑色高跟凉鞋',
    ],
    cover: 'assets/cover/07_wedding.jpg',
    frames: { dir: 'assets/frames/07_wedding_turntable', dirSmall: 'assets/frames/07_wedding_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '08',
    name: '浅草寺门前',
    category: '日常',
    scene: '浅草寺门前，西瓜红 SUNNY 印花 T 配白色包臀裙。',
    points: [
      '西瓜红短袖 T 恤，胸前黄色 SUNNY 印花',
      '白色及膝包臀裙',
      '浅蓝短袜',
      '红白配色运动鞋',
    ],
    cover: 'assets/cover/08_asakusa.jpg',
    frames: { dir: 'assets/frames/08_asakusa_turntable', dirSmall: 'assets/frames/08_asakusa_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '09',
    name: '公交车',
    category: '日常',
    scene: '公交车上睡着、靠在帆高肩头的白 T 造型。',
    points: [
      '白色圆领短袖 T 恤',
      '翻边牛仔短裤',
      '浅蓝短袜',
      '红白配色运动鞋',
    ],
    cover: 'assets/cover/09_bus.jpg',
    frames: { dir: 'assets/frames/09_bus_turntable', dirSmall: 'assets/frames/09_bus_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '10',
    name: '花火大会',
    category: '和服',
    scene: '花火大会的印花浴衣，红色半幅带，单侧低马尾。',
    points: [
      '米白色浴衣，橙黄色大圆花与浅绿小叶印花',
      '红色半幅带，小鱼造型腰纽',
      '黄色木屐',
      '紫红色头花，单侧低马尾',
    ],
    cover: 'assets/cover/10_yukata.jpg',
    frames: { dir: 'assets/frames/10_yukata_turntable', dirSmall: 'assets/frames/10_yukata_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '11',
    name: '约会',
    category: '日常',
    scene: '和帆高出门约会，粉色连帽外套配白 T。',
    points: [
      '浅粉色连帽拉链外套，袖子有白色条纹，敞开穿',
      '白色 V 领 T 恤',
      '翻边牛仔短裤',
      '浅蓝短袜',
      '红白配色运动鞋',
    ],
    cover: 'assets/cover/11_date.jpg',
    frames: { dir: 'assets/frames/11_date_turntable', dirSmall: 'assets/frames/11_date_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '12',
    name: '逃跑',
    category: '日常',
    scene: '与帆高一起逃跑时的蓝色卫衣，赤脚。',
    points: [
      '宽松的灰蓝色连帽卫衣，白色抽绳',
      '西瓜红内搭，下摆露出',
      '翻边牛仔短裤',
      '赤脚',
    ],
    cover: 'assets/cover/12_bluehoodie.jpg',
    frames: { dir: 'assets/frames/12_bluehoodie_turntable', dirSmall: 'assets/frames/12_bluehoodie_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '13',
    name: '首都危机',
    category: '雨衣',
    scene: '天空异变、阳菜消失前穿的正红色连帽雨衣。',
    points: [
      '正红色连帽雨衣，前拉链，两个翻盖口袋，白色抽绳',
      '米白色长靴，棕色靴口，白色蝴蝶结系带',
    ],
    cover: 'assets/cover/13_redraincoat.jpg',
    frames: { dir: 'assets/frames/13_redraincoat_turntable', dirSmall: 'assets/frames/13_redraincoat_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '14',
    name: '酒店',
    category: '酒店',
    scene: '酒店里的白色浴袍与粉色浴帽。',
    points: [
      '白色毛圈浴袍，青果领',
      '系腰带，贴袋',
      '头发盘起，戴粉色浴帽',
    ],
    cover: 'assets/cover/14_bathrobe.jpg',
    frames: { dir: 'assets/frames/14_bathrobe_turntable', dirSmall: 'assets/frames/14_bathrobe_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
  {
    id: '15',
    name: '三年后',
    category: '校园',
    scene: '三年后重逢时的深蓝西装制服。',
    points: [
      '深蓝色西装外套，金色纽扣，敞开穿',
      '白色连帽衫',
      '白衬衫领，红条纹领结',
      '红黄格纹百褶裙',
      '白色及膝袜',
      '棕色制服皮鞋',
    ],
    cover: 'assets/cover/15_uniform3y.jpg',
    frames: { dir: 'assets/frames/15_uniform3y_turntable', dirSmall: 'assets/frames/15_uniform3y_turntable', count: 36, pattern: '{index:02}', ext: 'webp' },
  },
];
