/* ═══════════════════════════════════════════════════════════════
   app.js – VolleyRAG Explorer
   Tamamen self-contained; veri inline gömülü, fetch gerektirmez.
   ═══════════════════════════════════════════════════════════════ */

'use strict';

// ─────────────────────────────────────────────────────────────────
// 1. VERİ KATMANI  (static_data.py ile senkronize)
// ─────────────────────────────────────────────────────────────────

const TOURNAMENTS = [
  // ── VNL ──
  { id:'t1', year:2018, cat:'Milletler Ligi', catKey:'vnl',
    title:'FIVB Kadınlar Voleybol Milletler Ligi (VNL)',
    champ:'ABD', second:'Çin', third:'İtalya',
    mvp:'Jordan Larson (ABD)',
    oh1:'Jordan Larson (ABD)', oh2:'Liu Xiaotong (Çin)',
    opp:'Paola Egonu (İtalya)', setter:'Shainah Joseph',
    mb1:'Foluke Akinradewo (ABD)', mb2:'Yuan Xinyue (Çin)',
    libero:'Nichole Hildebrand (ABD)',
    notes:'İlk VNL sezonu. Final Six Futian/Nanchang\'da.' },
  { id:'t2', year:2019, cat:'Milletler Ligi', catKey:'vnl',
    title:'FIVB Kadınlar Voleybol Milletler Ligi (VNL)',
    champ:'ABD', second:'Türkiye', third:'Çin',
    mvp:'Kelsey Robinson (ABD)',
    oh1:'Kelsey Robinson (ABD)', oh2:'Meryem Boz (Türkiye)',
    opp:'Michelle Bartsch-Hackley (ABD)', setter:'Micha Hancock (ABD)',
    mb1:'Ebrar Karakurt (Türkiye)', mb2:'Foluke Akinradewo (ABD)',
    libero:'Libby Tahana (NZL)',
    notes:'Türkiye tarihinde ilk kez VNL finaline çıktı.' },
  { id:'t3', year:2021, cat:'Milletler Ligi', catKey:'vnl',
    title:'FIVB Kadınlar Voleybol Milletler Ligi (VNL)',
    champ:'Brezilya', second:'Japonya', third:'ABD',
    mvp:'Gabriela Guimarães (Brezilya)',
    oh1:'Gabriela Guimarães (Brezilya)', oh2:'Arisa Inoue (Japonya)',
    opp:'Ana Cristina (Brezilya)', setter:'Roberta Ratzke (Brezilya)',
    mb1:'Carol Albuquerque (Brezilya)', mb2:'Nana Iwasaka (Japonya)',
    libero:'Macris (Brezilya)',
    notes:'2020 COVID nedeniyle iptal. Rimini/İtalya.' },
  { id:'t4', year:2022, cat:'Milletler Ligi', catKey:'vnl',
    title:'FIVB Kadınlar Voleybol Milletler Ligi (VNL)',
    champ:'Brezilya', second:'Türkiye', third:'ABD',
    mvp:'Rosamaria Montibeller (Brezilya)',
    oh1:'Melissa Vargas (Türkiye)', oh2:'Rosamaria Montibeller (Brezilya)',
    opp:'Paola Egonu (İtalya)', setter:'Jordyn Poulter (ABD)',
    mb1:'Zehra Güneş (Türkiye)', mb2:'Adenizia (Brezilya)',
    libero:'Gizem Örge (Türkiye)',
    notes:'Ankara\'da Final Four. Türkiye finale çıktı.' },
  { id:'t5', year:2023, cat:'Milletler Ligi', catKey:'vnl',
    title:'FIVB Kadınlar Voleybol Milletler Ligi (VNL)',
    champ:'Türkiye', second:'Çin', third:'Brezilya',
    mvp:'Melissa Vargas (Türkiye)',
    oh1:'Melissa Vargas (Türkiye)', oh2:'Li Yingying (Çin)',
    opp:'Tijana Bošković (Sırbistan)', setter:'Gong Xiangyu (Çin)',
    mb1:'Zehra Güneş (Türkiye)', mb2:'Yuan Xinyue (Çin)',
    libero:'Gizem Örge (Türkiye)',
    notes:'Türkiye tarihinde ilk VNL şampiyonluğu. Arlington/Texas.' },
  { id:'t6', year:2024, cat:'Milletler Ligi', catKey:'vnl',
    title:'FIVB Kadınlar Voleybol Milletler Ligi (VNL)',
    champ:'İtalya', second:'Japonya', third:'Polonya',
    mvp:'Paola Egonu (İtalya)',
    oh1:'Sarina Koga (Japonya)', oh2:'Myriam Sylla (İtalya)',
    opp:'Paola Egonu (İtalya)', setter:'Alessia Orro (İtalya)',
    mb1:'Agnieszka Korneluk (Polonya)', mb2:'Sarah Fahr (İtalya)',
    libero:'Manami Kojima (Japonya)',
    notes:'Bangkok/Tayland. Çeyrek Finaller: Japonya 3-0 Çin, Brezilya 3-0 Tayland, İtalya 3-0 ABD, Polonya 3-2 Türkiye. Yarı Finaller: İtalya 3-0 Polonya, Japonya 3-2 Brezilya. Üçüncülük: Polonya 3-2 Brezilya. Final: İtalya 3-1 Japonya.' },
  // ── Grand Prix ──
  { id:'t7', year:2014, cat:'Milletler Ligi', catKey:'vnl',
    title:'FIVB Kadınlar Dünya Grand Prix',
    champ:'Brezilya', second:'ABD', third:'Rusya',
    mvp:'Fernanda Garay (Brezilya)', notes:'' },
  { id:'t8', year:2015, cat:'Milletler Ligi', catKey:'vnl',
    title:'FIVB Kadınlar Dünya Grand Prix',
    champ:'Çin', second:'Brezilya', third:'ABD',
    mvp:'Zhu Ting (Çin)', notes:'' },
  { id:'t9', year:2016, cat:'Milletler Ligi', catKey:'vnl',
    title:'FIVB Kadınlar Dünya Grand Prix',
    champ:'ABD', second:'Çin', third:'Rusya',
    mvp:'Jordan Larson (ABD)', notes:'Son Grand Prix formatı.' },
  { id:'t10', year:2017, cat:'Milletler Ligi', catKey:'vnl',
    title:'FIVB Kadınlar Dünya Grand Prix',
    champ:'Çin', second:'Brezilya', third:'ABD',
    mvp:'Zhu Ting (Çin)', notes:'Son Grand Prix sezonu.' },
  // ── Olympics ──
  { id:'t11', year:2016, cat:'Olimpiyat', catKey:'olym',
    title:'Rio 2016 Olimpiyat Oyunları – Kadınlar Voleybol',
    champ:'Çin', second:'Sırbistan', third:'ABD',
    mvp:'Zhu Ting (Çin)',
    oh1:'Zhu Ting (Çin)', opp:'Tijana Bošković (Sırbistan)',
    setter:'Wei Qiuyue (Çin)', mb1:'Yuan Xinyue (Çin)',
    libero:'Zhang Changning (Çin)',
    notes:'Çin Sırbistan\'ı 3-1 yenerek altın aldı.' },
  { id:'t12', year:2020, cat:'Olimpiyat', catKey:'olym',
    title:'Tokyo 2020 Olimpiyat Oyunları – Kadınlar Voleybol',
    champ:'ABD', second:'Brezilya', third:'Sırbistan',
    mvp:'Jordan Thompson (ABD)',
    oh1:'Gabriela Guimarães (Brezilya)', oh2:'Jordan Larson (ABD)',
    opp:'Tijana Bošković (Sırbistan)', setter:'Macris (Brezilya)',
    mb1:'Foluke Akinradewo (ABD)', libero:'Brenda Castillo (DOM)',
    notes:'COVID nedeniyle 2021\'de oynandı. ABD\'nin ilk Olimpiyat altını.' },
  { id:'t13', year:2024, cat:'Olimpiyat', catKey:'olym',
    title:'Paris 2024 Olimpiyat Oyunları – Kadınlar Voleybol',
    champ:'İtalya', second:'ABD', third:'Brezilya',
    mvp:'Paola Egonu (İtalya)',
    oh1:'Paola Egonu (İtalya)', opp:'Destinee Hooker (ABD)',
    setter:'Alessia Orro (İtalya)', mb1:'Anna Danesi (İtalya)',
    libero:'Monica De Gennaro (İtalya)',
    notes:'İtalya\'nın ilk Olimpiyat altını.' },
  // ── World Championship ──
  { id:'t14', year:2014, cat:'Dünya Şampiyonası', catKey:'world',
    title:'FIVB Kadınlar Dünya Şampiyonası',
    champ:'ABD', second:'Çin', third:'Brezilya',
    mvp:'Kim Hill (ABD)',
    oh1:'Destinee Hooker (ABD)', opp:'Paola Egonu (İtalya)',
    setter:'Nootsara Tomkom (Tayland)', mb1:'Foluke Akinradewo (ABD)',
    libero:'Fabiana Claudino (Brezilya)',
    notes:'İtalya\'da oynandı. ABD üst üste şampiyon.' },
  { id:'t15', year:2018, cat:'Dünya Şampiyonası', catKey:'world',
    title:'FIVB Kadınlar Dünya Şampiyonası',
    champ:'Sırbistan', second:'İtalya', third:'Hollanda',
    mvp:'Tijana Bošković (Sırbistan)',
    oh1:'Tijana Bošković (Sırbistan)', opp:'Paola Egonu (İtalya)',
    setter:'Maja Ognjenović (Sırbistan)',
    mb1:'Milena Rašić (Sırbistan)', mb2:'Indre Sorokaite (İtalya)',
    libero:'Silvija Popović (Sırbistan)',
    notes:'Japonya\'da oynandı. Sırbistan ilk şampiyonluğunu aldı.' },
  { id:'t16', year:2022, cat:'Dünya Şampiyonası', catKey:'world',
    title:'FIVB Kadınlar Dünya Şampiyonası',
    champ:'Sırbistan', second:'Brezilya', third:'ABD',
    mvp:'Tijana Bošković (Sırbistan)',
    oh1:'Tijana Bošković (Sırbistan)', oh2:'Gabriela Guimarães (Brezilya)',
    opp:'Ana Cristina (Brezilya)', setter:'Maja Ognjenović (Sırbistan)',
    mb1:'Bianka Buša (Sırbistan)', mb2:'Adenizia (Brezilya)',
    libero:'Branka Buša (Sırbistan)',
    notes:'Hollanda ve Polonya\'da oynandı. Sırbistan üst üste şampiyon.' },
  // ── EuroVolley ──
  { id:'t17', year:2015, cat:'Avrupa Şampiyonası', catKey:'euro',
    title:'CEV EuroVolley Kadınlar',
    champ:'Sırbistan', second:'Hollanda', third:'Azerbaycan',
    mvp:'Tijana Bošković (Sırbistan)',
    oh1:'Tijana Bošković (Sırbistan)',
    setter:'Maja Ognjenović (Sırbistan)',
    mb1:'Milena Rašić (Sırbistan)', libero:'Silvija Popović (Sırbistan)',
    notes:'' },
  { id:'t18', year:2017, cat:'Avrupa Şampiyonası', catKey:'euro',
    title:'CEV EuroVolley Kadınlar',
    champ:'Sırbistan', second:'Türkiye', third:'Hollanda',
    mvp:'Tijana Bošković (Sırbistan)',
    oh1:'Tijana Bošković (Sırbistan)', oh2:'Naz Aydemir Akyol (Türkiye)',
    setter:'Maja Ognjenović (Sırbistan)',
    mb1:'Milena Rašić (Sırbistan)', libero:'Silvija Popović (Sırbistan)',
    notes:'Türkiye finale çıktı, 0-3 yenildi.' },
  { id:'t19', year:2019, cat:'Avrupa Şampiyonası', catKey:'euro',
    title:'CEV EuroVolley Kadınlar',
    champ:'Türkiye', second:'Sırbistan', third:'İtalya',
    mvp:'Zehra Güneş (Türkiye)',
    oh1:'Tijana Bošković (Sırbistan)', oh2:'Naz Aydemir Akyol (Türkiye)',
    opp:'Tijana Bošković (Sırbistan)', setter:'Eda Erdem Dündar (Türkiye)',
    mb1:'Zehra Güneş (Türkiye)', libero:'İlkin Aydın (Türkiye)',
    notes:'Türkiye\'nin ilk Avrupa Şampiyonluğu! Ankara\'da final.' },
  { id:'t20', year:2021, cat:'Avrupa Şampiyonası', catKey:'euro',
    title:'CEV EuroVolley Kadınlar',
    champ:'Sırbistan', second:'İtalya', third:'Türkiye',
    mvp:'Tijana Bošković (Sırbistan)',
    oh1:'Tijana Bošković (Sırbistan)', opp:'Paola Egonu (İtalya)',
    setter:'Maja Ognjenović (Sırbistan)',
    mb1:'Milena Rašić (Sırbistan)', libero:'Monica De Gennaro (İtalya)',
    notes:'Belgrad ve Estonya\'da oynandı.' },
  { id:'t21', year:2023, cat:'Avrupa Şampiyonası', catKey:'euro',
    title:'CEV EuroVolley Kadınlar',
    champ:'Türkiye', second:'Sırbistan', third:'İtalya',
    mvp:'Melissa Vargas (Türkiye)',
    oh1:'Melissa Vargas (Türkiye)', oh2:'Tijana Bošković (Sırbistan)',
    opp:'Ebrar Karakurt (Türkiye)', setter:'Eda Erdem Dündar (Türkiye)',
    mb1:'Zehra Güneş (Türkiye)', mb2:'Bianka Buša (Sırbistan)',
    libero:'Gizem Örge (Türkiye)',
    notes:'Türkiye\'nin ikinci Avrupa Şampiyonluğu. Brüksel\'de final.' },
];

const MATCHES = [
  { id:'m1', teamA:'Türkiye', teamB:'Çin', score:'3–0', year:2023,
    tournament:'VNL', round:'Final',
    atkA:'%46', atkB:'%38', blkA:9, blkB:5, aceA:7, aceB:3, errA:18, errB:22,
    sets:[{a:25,b:21},{a:25,b:18},{a:25,b:22}],
    notes:'Türkiye ilk VNL şampiyonluğunu harika oyunla kazandı.' },
  { id:'m2', teamA:'Türkiye', teamB:'Sırbistan', score:'3–2', year:2023,
    tournament:'EuroVolley', round:'Final',
    atkA:'%44', atkB:'%41', blkA:10, blkB:9, aceA:8, aceB:4, errA:20, errB:25,
    sets:[{a:25,b:22},{a:22,b:25},{a:25,b:23},{a:23,b:25},{a:15,b:12}],
    notes:'Beş set, nefes kesen final.' },
  { id:'m3', teamA:'İtalya', teamB:'Japonya', score:'3–1', year:2024,
    tournament:'VNL', round:'Final',
    atkA:'%48', atkB:'%42', blkA:12, blkB:2, aceA:5, aceB:3, errA:22, errB:18,
    sets:[{a:25,b:17},{a:25,b:17},{a:21,b:25},{a:25,b:20}],
    notes:'İtalya, Japonya\'yı mağlup ederek VNL şampiyonu oldu.' },
  { id:'m4', teamA:'ABD', teamB:'Brezilya', score:'3–0', year:2021,
    tournament:'Olimpiyat', round:'Final',
    atkA:'%48', atkB:'%39', blkA:7, blkB:4, aceA:6, aceB:2, errA:16, errB:20,
    sets:[{a:25,b:21},{a:25,b:20},{a:25,b:15}],
    notes:'ABD Tokyo\'da ilk Olimpiyat altınını aldı.' },
  { id:'m5', teamA:'İtalya', teamB:'ABD', score:'3–2', year:2024,
    tournament:'Olimpiyat', round:'Final',
    atkA:'%44', atkB:'%42', blkA:11, blkB:8, aceA:6, aceB:5, errA:21, errB:19,
    sets:[{a:25,b:18},{a:20,b:25},{a:25,b:22},{a:23,b:25},{a:15,b:12}],
    notes:'Paris\'te beş sette İtalya ilk Olimpiyat altınını aldı.' },
  { id:'m6', teamA:'Sırbistan', teamB:'Brezilya', score:'3–0', year:2022,
    tournament:'Dünya Şampiyonası', round:'Final',
    atkA:'%47', atkB:'%38', blkA:12, blkB:5, aceA:9, aceB:3, errA:17, errB:23,
    sets:[{a:25,b:18},{a:25,b:22},{a:25,b:20}],
    notes:'Bošković 36 sayı attı. Sırbistan üst üste şampiyon.' },
];

const ROSTERS = {
  'Türkiye': {
    flag:'tr', year:'2023', tournament:'VNL / EuroVolley', coach:'Daniele Santarelli',
    players:[
      {num:'21', name:'Berka Buse Özden',       pos:'Orta Oyuncu',    ht:'1.87m', photo:'https://tvf.org.tr/storage/85847/01KSZ8NMGJWQ89HS0ED14G0ZR3.jpg'},
      {num:'19', name:'Deniz Uyanık',           pos:'Orta Oyuncu',    ht:'1.95m', photo:'https://tvf.org.tr/storage/85849/01KSZ8NMK6Y5G9CY186DK9FJT9.jpg'},
      {num:'10', name:'Dilay Özdemir',          pos:'Pasör',          ht:'1.88m', photo:'https://tvf.org.tr/storage/85850/01KSZ8ZADWP7DXRSWYMY5AGBM4.jpg'},
      {num:'22', name:'Eylül Akarçeşme Yatgın', pos:'Libero',         ht:'1.73m', photo:'https://tvf.org.tr/storage/85851/01KSZ8ZAF02BRD540M87DAZSFF.jpg'},
      {num:'12', name:'Yaprak Erkek',           pos:'Smaçör',         ht:'1.82m', photo:'https://tvf.org.tr/storage/85852/01KSZ8ZAFVF33EFVSXAXKZ0M9P.jpg'},
      {num:'7',  name:'Saliha Şahin',           pos:'Smaçör',         ht:'1.86m', photo:'https://tvf.org.tr/storage/85854/01KSZ9CTY5RH3BREF2XW1MVPZP.jpg'},
      {num:'17', name:'İlkin Aydın',            pos:'Smaçör',         ht:'1.83m', photo:'https://tvf.org.tr/storage/85856/01KSZ9CTZJ5AC66M3VWG2FM83G.jpg'},
      {num:'11', name:'Defne Başyolcu',         pos:'Pasör Çaprazı',  ht:'1.93m', photo:'https://tvf.org.tr/storage/85865/01KSZS86G6QYN3M8VPY544FKSY.jpg'},
      {num:'3',  name:'Cansu Özbay',            pos:'Pasör',          ht:'1.82m', photo:'https://tvf.org.tr/storage/86398/01KVA1FECD98BHKR7ZT7H8NFSH.jpg'},
      {num:'12', name:'Elif Şahin',             pos:'Pasör',          ht:'1.89m', photo:'https://tvf.org.tr/storage/86399/01KVA1FEDHVJPASX80CM4ZYHR0.jpg'},
      {num:'1',  name:'Gizem Örge',             pos:'Libero',         ht:'1.70m', photo:'https://tvf.org.tr/storage/86400/01KVA1FEE4WHRPHSNFBA08SE18.jpg'},
      {num:'7',  name:'Hande Baladın',          pos:'Smaçör',         ht:'1.90m', photo:'https://tvf.org.tr/storage/86401/01KVA1FEEP8XGZREE1G7HX668X.jpg'},
      {num:'4',  name:'Melissa Vargas',         pos:'Pasör Çaprazı',  ht:'1.95m', photo:'https://tvf.org.tr/storage/86402/01KVA1FEF9WX66ZC7N7AKX1JA2.jpg'},
      {num:'16', name:'Sinead Jack-Kısal',      pos:'Orta Oyuncu',    ht:'1.98m', photo:'https://tvf.org.tr/storage/86403/01KVA1FEFXSGFMWEXW8738QE93.jpg'},
      {num:'18', name:'Zehra Güneş',            pos:'Orta Oyuncu',    ht:'1.98m', photo:'https://tvf.org.tr/storage/86404/01KVA1FEGHHD4JDXD94CQD52CA.jpg'}
    ]
  },
  'İtalya': {
    flag:'it', year:'2024', tournament:'VNL / Olimpiyat', coach:'Julio Velasco',
    players:[
      {num:'1',  name:'Alessia Orro',           pos:'Kurucu (S)',          ht:'1.77m', club:'Vero Volley Milano'},
      {num:'11', name:'Paola Egonu',            pos:'Karşı Smaçör (OPP)', ht:'1.93m', club:'Vero Volley Milano'},
      {num:'3',  name:'Elena Pietrini',         pos:'Dış Smaçör (OH)',     ht:'1.84m', club:'Scandicci'},
      {num:'9',  name:'Miriam Sylla',           pos:'Dış Smaçör (OH)',     ht:'1.82m', club:'Imoco Conegliano'},
      {num:'5',  name:'Caterina Bosetti',       pos:'Dış Smaçör (OH)',     ht:'1.82m', club:'Novara'},
      {num:'14', name:'Ekaterina Anthropova',   pos:'Dış Smaçör (OH)',     ht:'1.85m', club:'Scandicci'},
      {num:'6',  name:'Anna Danesi',            pos:'Orta Oyuncu (MB)',    ht:'1.93m', club:'Vero Volley Milano'},
      {num:'13', name:'Sarah Fahr',             pos:'Orta Oyuncu (MB)',    ht:'1.95m', club:'Imoco Conegliano'},
      {num:'17', name:'Marina Lubian',          pos:'Orta Oyuncu (MB)',    ht:'1.93m', club:'Imoco Conegliano'},
      {num:'20', name:'Loveth Omoruyi',         pos:'Orta Oyuncu (MB)',    ht:'1.93m', club:'Il Bisonte Firenze'},
      {num:'4',  name:'Monica De Gennaro',      pos:'Libero (L)',           ht:'1.68m', club:'Novara'},
    ]
  },
  'Sırbistan': {
    flag:'rs', year:'2023', tournament:'EuroVolley / VNL', coach:'Daniele Santarelli',
    players:[
      {num:'2',  name:'Maja Ognjenović',    pos:'Kurucu (S)',          ht:'1.82m', club:'Imoco Volley'},
      {num:'18', name:'Mina Popović',       pos:'Kurucu (S)',          ht:'1.79m', club:'Scandicci'},
      {num:'4',  name:'Tijana Bošković',    pos:'Dış Smaçör (OH)',     ht:'1.93m', club:'VakıfBank'},
      {num:'11', name:'Bojana Milenkovic',  pos:'Dış Smaçör (OH)',     ht:'1.88m', club:'Developres'},
      {num:'19', name:'Slađana Mirković',   pos:'Dış Smaçör (OH)',     ht:'1.84m', club:'Fenerbahçe'},
      {num:'3',  name:'Bianka Buša',        pos:'Orta Oyuncu (MB)',    ht:'1.92m', club:'Eczacıbaşı'},
      {num:'7',  name:'Jovana Stevanović',  pos:'Orta Oyuncu (MB)',    ht:'1.95m', club:'VakıfBank'},
      {num:'15', name:'Milena Rašić',       pos:'Orta Oyuncu (MB)',    ht:'1.92m', club:'Unendo Yamamay'},
      {num:'16', name:'Silvija Popović',    pos:'Libero (L)',           ht:'1.71m', club:'Volley Bergamo'},
    ]
  },
  'Çin': {
    flag:'cn', year:'2023', tournament:'VNL', coach:'Cai Bin',
    players:[
      {num:'3',  name:'Gong Xiangyu',    pos:'Kurucu (S)',          ht:'1.78m', club:'Jiangsu Zhongtian'},
      {num:'20', name:'Ding Xia',        pos:'Kurucu (S)',          ht:'1.73m', club:'Shanghai Bright Ubest'},
      {num:'15', name:'Wang Mengjie',    pos:'Karşı Smaçör (OPP)', ht:'1.89m', club:'Tianjin Bohai Bank'},
      {num:'2',  name:'Li Yingying',     pos:'Dış Smaçör (OH)',     ht:'1.94m', club:'Tianjin Bohai Bank'},
      {num:'4',  name:'Wang Yunzhu',     pos:'Dış Smaçör (OH)',     ht:'1.87m', club:'Beijing BAIC'},
      {num:'12', name:'Zhang Changning', pos:'Dış Smaçör (OH)',     ht:'1.90m', club:'Jiangsu Zhongtian'},
      {num:'18', name:'Liu Xiaotong',    pos:'Dış Smaçör (OH)',     ht:'1.90m', club:'Shanghai Bright Ubest'},
      {num:'10', name:'Yuan Xinyue',     pos:'Orta Oyuncu (MB)',    ht:'2.00m', club:'Tianjin Bohai Bank'},
    ]
  },
  'Brezilya': {
    flag:'br', year:'2022', tournament:'VNL / Dünya Şampiyonası', coach:'José Roberto Guimarães',
    players:[
      {num:'1',  name:'Macris',                pos:'Kurucu (S)',          ht:'1.74m', club:'Sesi Vôlei'},
      {num:'11', name:'Roberta Ratzke',        pos:'Kurucu (S)',          ht:'1.83m', club:'Minas'},
      {num:'4',  name:'Ana Cristina',          pos:'Karşı Smaçör (OPP)', ht:'1.92m', club:'Osasco'},
      {num:'8',  name:'Gabriela Guimarães',    pos:'Dış Smaçör (OH)',     ht:'1.84m', club:'Imoco Volley'},
      {num:'19', name:'Rosamaria Montibeller', pos:'Dış Smaçör (OH)',     ht:'1.80m', club:'Türkiye Ligi'},
      {num:'13', name:'Carol Albuquerque',     pos:'Orta Oyuncu (MB)',    ht:'1.92m', club:'Osasco'},
      {num:'16', name:'Adenizia',              pos:'Orta Oyuncu (MB)',    ht:'1.86m', club:'Osasco'},
      {num:'20', name:'Natalia',               pos:'Libero (L)',           ht:'1.72m', club:'Osasco'},
    ]
  },
};

// Dosya listesi (markdown dosyaları için)
const FILE_TREE = {
  'matchs': [
    'match_2021_abd_brezilya_olimpiyat.md',
    'match_2022_sirbistan_brezilya_dunya_sampiyonasi.md',
    'match_2023_turkiye_cin_vnl.md',
    'match_2023_turkiye_sirbistan_eurovolley.md',
    'match_2024_italya_abd_olimpiyat.md',
    'match_2024_italya_japonya_vnl.md',
  ],
  'rosters': [
    'roster_2022_brezilya.md',
    'roster_2023_cin.md',
    'roster_2023_sirbistan.md',
    'roster_2023_turkiye.md',
    'roster_2024_italya.md',
  ],
  'tournaments': [
    'tournament_2014_fivb_kadinlar_dunya_grand_prix.md',
    'tournament_2014_fivb_kadinlar_dunya_sampiyonasi.md',
    'tournament_2015_cev_eurovolley_kadinlar.md',
    'tournament_2015_fivb_kadinlar_dunya_grand_prix.md',
    'tournament_2016_fivb_kadinlar_dunya_grand_prix.md',
    'tournament_2016_rio_2016_olimpiyat_oyunlari_kadinlar_voleybol.md',
    'tournament_2017_cev_eurovolley_kadinlar.md',
    'tournament_2017_fivb_kadinlar_dunya_grand_prix.md',
    'tournament_2018_fivb_kadinlar_dunya_sampiyonasi.md',
    'tournament_2018_fivb_kadinlar_voleybol_milletler_ligi_vnl.md',
    'tournament_2019_cev_eurovolley_kadinlar.md',
    'tournament_2019_fivb_kadinlar_voleybol_milletler_ligi_vnl.md',
    'tournament_2020_tokyo_2020_olimpiyat_oyunlari_kadinlar_voleybol.md',
    'tournament_2021_cev_eurovolley_kadinlar.md',
    'tournament_2021_fivb_kadinlar_voleybol_milletler_ligi_vnl.md',
    'tournament_2022_fivb_kadinlar_dunya_sampiyonasi.md',
    'tournament_2022_fivb_kadinlar_voleybol_milletler_ligi_vnl.md',
    'tournament_2023_cev_eurovolley_kadinlar.md',
    'tournament_2023_fivb_kadinlar_voleybol_milletler_ligi_vnl.md',
    'tournament_2024_fivb_kadinlar_voleybol_milletler_ligi_vnl.md',
    'tournament_2024_paris_2024_olimpiyat_oyunlari_kadinlar_voleybol.md',
  ],
};

// ─────────────────────────────────────────────────────────────────
// 2. MARKDOWN ÜRETİCİ (formatter.js karşılığı)
// ─────────────────────────────────────────────────────────────────

function generateTournamentMD(t) {
  const ts = new Date().toISOString().replace('T',' ').slice(0,19) + ' UTC';
  let lines = [
    `# ${t.year} ${t.title}`,
    `[Kategori: ${t.cat}] [Yıl: ${t.year}] [Şampiyon: ${t.champ}]` +
      (t.second ? ` [İkinci: ${t.second}]` : '') +
      (t.third  ? ` [Üçüncü: ${t.third}]`  : ''),
    '',
    '## Final Sıralaması',
    `- 🥇 **1. ${t.champ}**`,
  ];
  if (t.second) lines.push(`- 🥈 **2. ${t.second}**`);
  if (t.third)  lines.push(`- 🥉 **3. ${t.third}**`);
  lines.push('', '## Rüya Takım (Dream Team) ve Bireysel Ödüller');
  if (t.mvp)   lines.push(`- **En Değerli Oyuncu (MVP):** ${t.mvp}`);
  if (t.oh1 || t.oh2) {
    const vals = [t.oh1, t.oh2].filter(Boolean).join(' | ');
    lines.push(`- **En İyi Dış Smaçörler:** ${vals}`);
  }
  if (t.opp)    lines.push(`- **En İyi Karşı Smaçör:** ${t.opp}`);
  if (t.setter) lines.push(`- **En İyi Kurucu:** ${t.setter}`);
  if (t.mb1 || t.mb2) {
    const vals = [t.mb1, t.mb2].filter(Boolean).join(' | ');
    lines.push(`- **En İyi Orta Oyuncular:** ${vals}`);
  }
  if (t.libero) lines.push(`- **En İyi Libero:** ${t.libero}`);
  if (t.notes)  lines.push('', '## Notlar', t.notes);
  lines.push('', '', '---', `*Bu dosya otomatik olarak üretilmiştir. Kaynak: Volleybox / FIVB / CEV. Üretim zamanı: ${ts}*`);
  return lines.join('\n');
}

function generateMatchMD(m) {
  const ts = new Date().toISOString().replace('T',' ').slice(0,19) + ' UTC';
  const winner = m.score.startsWith('3') ? m.teamA : m.teamB;
  const lines = [
    `# ${m.teamA} - ${m.teamB}: ${m.year} ${m.tournament} ${m.round}`,
    `[Kategori: Karşılaşma] [Turnuva: ${m.year} ${m.tournament}] [Kazanan: ${winner} ${m.score}]`,
    '',
    '## Takım İstatistikleri Karşılaştırması',
    `- **Hücum Yüzdesi:** ${m.teamA} ${m.atkA} | ${m.teamB} ${m.atkB}`,
    `- **Blok Sayıları:** ${m.teamA} ${m.blkA} blok | ${m.teamB} ${m.blkB} blok`,
    `- **Servis Asları:** ${m.teamA} ${m.aceA} ace | ${m.teamB} ${m.aceB} ace`,
    `- **Hata Sayıları:** ${m.teamA} ${m.errA} | ${m.teamB} ${m.errB}`,
    '',
    '## Set Detayları',
    ...m.sets.map((s,i) => `- **Set ${i+1}:** ${m.teamA} ${s.a} – ${s.b} ${m.teamB}`),
    '',
  ];
  if (m.notes) lines.push('## Notlar', m.notes, '');
  lines.push('', '---', `*Bu dosya otomatik olarak üretilmiştir. Kaynak: Volleybox / FIVB / CEV. Üretim zamanı: ${ts}*`);
  return lines.join('\n');
}

function generateRosterMD(teamName, r) {
  const ts = new Date().toISOString().replace('T',' ').slice(0,19) + ' UTC';
  const posOrder = ['Kurucu (S)','Karşı Smaçör (OPP)','Dış Smaçör (OH)','Orta Oyuncu (MB)','Libero (L)'];
  const grouped = {};
  posOrder.forEach(p => grouped[p] = []);
  r.players.forEach(p => {
    if (grouped[p.pos]) grouped[p.pos].push(p);
  });
  const lines = [
    `# ${teamName} Kadrosu – ${r.year} ${r.tournament}`,
    `[Kategori: Kadro] [Takım: ${teamName}] [Yıl: ${r.year}] [Turnuva: ${r.tournament}]`,
    '',
    '## Teknik Kadro',
    `- **Baş Antrenör:** ${r.coach}`,
    '',
    '## Oyuncu Kadrosu',
  ];
  posOrder.forEach(pos => {
    const grp = grouped[pos];
    if (!grp.length) return;
    lines.push(`\n### ${pos}`);
    lines.push('| No | Oyuncu Adı | Boy | Kulüp |');
    lines.push('|---|---|---|---|');
    grp.forEach(p => lines.push(`| ${p.num} | ${p.name} | ${p.ht} | ${p.club} |`));
  });
  lines.push('', `## Kadro Özeti`, `- **Toplam Oyuncu Sayısı:** ${r.players.length}`, '');
  lines.push('', '---', `*Bu dosya otomatik olarak üretilmiştir. Kaynak: Volleybox / FIVB / CEV. Üretim zamanı: ${ts}*`);
  return lines.join('\n');
}

// ─────────────────────────────────────────────────────────────────
// 3. YARDIMCI FONKSİYONLAR
// ─────────────────────────────────────────────────────────────────

const TEAM_FLAGS = {
  'Türkiye':'tr','İtalya':'it','Sırbistan':'rs','Çin':'cn',
  'Brezilya':'br','ABD':'us','Japonya':'jp','Hollanda':'nl',
  'Polonya':'pl','Almanya':'de','Azerbaycan':'az','Rusya':'ru',
  'Güney Kore':'kr','Dominik Cumhuriyeti':'do',
};
const flag = t => TEAM_FLAGS[t] ? `<img src="https://flagcdn.com/w20/${TEAM_FLAGS[t]}.png" width="16" style="vertical-align:middle; display:inline-block;" alt="${t}" />` : '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="2" y1="12" x2="22" y2="12"></line><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path></svg>';

function catBadgeClass(catKey) {
  return { vnl:'cat-badge-vnl', euro:'cat-badge-euro', world:'cat-badge-world', olym:'cat-badge-olym' }[catKey] || '';
}
function catLabel(catKey) {
  return { vnl:'VNL / G-Prix', euro:'EuroVolley', world:'Dünya Şamp.', olym:'Olimpiyat' }[catKey] || catKey;
}

function highlightMD(text) {
  return text
    .replace(/^(# .+)$/gm, '<span class="md-h1">$1</span>')
    .replace(/^(## .+)$/gm, '<span class="md-h2">$1</span>')
    .replace(/(\[.+?\])/g, '<span class="md-meta">$1</span>')
    .replace(/\*\*(.+?)\*\*/g, '<span class="md-bold">**$1**</span>')
    .replace(/^(\|[-| :]+\|)$/gm, '<span class="md-table-sep">$1</span>');
}

function countTokens(text) {
  // ~4 chars per token approx
  return Math.round(text.length / 4);
}

// ─────────────────────────────────────────────────────────────────
// 4. TAB YÖNETİCİ
// ─────────────────────────────────────────────────────────────────

document.querySelectorAll('.nav-item').forEach(btn => {
  btn.addEventListener('click', () => {
    const tab = btn.dataset.tab;
    document.querySelectorAll('.nav-item').forEach(b => { b.classList.remove('active'); b.setAttribute('aria-selected','false'); });
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    btn.setAttribute('aria-selected','true');
    document.getElementById(`panel-${tab}`).classList.add('active');
  });
});

// ─────────────────────────────────────────────────────────────────
// 5. SAYAÇ ANİMASYONU
// ─────────────────────────────────────────────────────────────────

function animateCounter(el, target, duration = 800) {
  let start = null;
  const step = ts => {
    if (!start) start = ts;
    const progress = Math.min((ts - start) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    el.textContent = Math.round(eased * target);
    if (progress < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

const observer = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.querySelectorAll('.stat-num').forEach(el => {
        animateCounter(el, +el.dataset.target);
      });
      observer.unobserve(entry.target);
    }
  });
});
document.querySelector('.hero-stats') && observer.observe(document.querySelector('.hero-stats'));

// ─────────────────────────────────────────────────────────────────
// 6. DASHBOARD – TİMELİNE
// ─────────────────────────────────────────────────────────────────

function buildTimeline() {
  const container = document.getElementById('timeline-vnl');
  const tl = TOURNAMENTS
    .filter(t => t.catKey === 'vnl' || t.catKey === 'euro' || t.catKey === 'world' || t.catKey === 'olym')
    .sort((a,b) => a.year - b.year);

  tl.forEach(t => {
    const div = document.createElement('div');
    div.className = 'tl-item' + (t.champ === 'Türkiye' ? ' highlight' : '');
    div.innerHTML = `
      <div class="tl-dot"></div>
      <div class="tl-year">${t.year}</div>
      <div class="tl-label">${catLabel(t.catKey)}</div>
      <div class="tl-champion" style="color:${t.champ==='Türkiye'?'var(--gold)':t.champ==='İtalya'?'var(--green)':'var(--text-secondary)'}">
        ${flag(t.champ)} ${t.champ}
      </div>`;
    div.addEventListener('click', () => openTournamentModal(t));
    container.appendChild(div);
  });
}
buildTimeline();

// ─────────────────────────────────────────────────────────────────
// 7. DASHBOARD – ŞAMPİYONLAR GRİDİ
// ─────────────────────────────────────────────────────────────────

function buildChampions(catFilter = 'all') {
  const grid = document.getElementById('champions-grid');
  grid.innerHTML = '';

  const filtered = catFilter === 'all' ? TOURNAMENTS
    : catFilter === 'vnl'   ? TOURNAMENTS.filter(t => t.catKey === 'vnl')
    : catFilter === 'euro'  ? TOURNAMENTS.filter(t => t.catKey === 'euro')
    : catFilter === 'world' ? TOURNAMENTS.filter(t => t.catKey === 'world')
    : catFilter === 'olympic'? TOURNAMENTS.filter(t => t.catKey === 'olym')
    : TOURNAMENTS;

  const counts = {};
  filtered.forEach(t => {
    counts[t.champ] = (counts[t.champ] || 0) + 1;
  });
  const max = Math.max(...Object.values(counts));
  const sorted = Object.entries(counts).sort((a,b) => b[1]-a[1]);

  sorted.forEach(([team, count]) => {
    const card = document.createElement('div');
    card.className = 'champ-card';
    card.innerHTML = `
      <span class="champ-flag">${flag(team)}</span>
      <div class="champ-info">
        <div class="champ-name">${team}</div>
        <div class="champ-count">${count} Şampiyonluk</div>
        <div class="champ-bar"><div class="champ-bar-fill" style="width:${(count/max*100)}%"></div></div>
      </div>`;
    grid.appendChild(card);
  });
}
buildChampions();

document.getElementById('category-filter').addEventListener('click', e => {
  if (!e.target.classList.contains('pill')) return;
  document.querySelectorAll('#category-filter .pill').forEach(p => p.classList.remove('active'));
  e.target.classList.add('active');
  buildChampions(e.target.dataset.cat);
});

// ─────────────────────────────────────────────────────────────────
// 8. DASHBOARD – MVP LİSTESİ
// ─────────────────────────────────────────────────────────────────

function buildMVPList() {
  const container = document.getElementById('mvp-list');
  const mvpMap = {};

  TOURNAMENTS.forEach(t => {
    if (!t.mvp) return;
    const match = t.mvp.match(/^(.+?)\s*\((.+?)\)$/);
    if (!match) return;
    const [, name, team] = match;
    if (!mvpMap[name]) mvpMap[name] = { team, years: [] };
    mvpMap[name].years.push({ year: t.year, cat: catLabel(t.catKey) });
  });

  const sorted = Object.entries(mvpMap).sort((a,b) => b[1].years.length - a[1].years.length);

  sorted.slice(0,10).forEach(([name, info]) => {
    const row = document.createElement('div');
    row.className = 'mvp-row';
    const trophies = [
      '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="7"></circle><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline></svg>',
      '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--gold)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="7"></circle><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline></svg>',
      '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--gold)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="7"></circle><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline></svg>'
    ];
    const trophy = trophies[Math.min(info.years.length-1, 2)];
    row.innerHTML = `
      <span class="mvp-trophy">${trophy}</span>
      <span class="mvp-name">${name}</span>
      <span class="mvp-team">${flag(info.team)} ${info.team}</span>
      <div class="mvp-years">
        ${info.years.map(y => `<span class="mvp-year-tag">${y.year} ${y.cat}</span>`).join('')}
      </div>`;
    container.appendChild(row);
  });
}
buildMVPList();

// ─────────────────────────────────────────────────────────────────
// 9. TURNUVALAR PANELİ
// ─────────────────────────────────────────────────────────────────

function buildTournamentCards(data = TOURNAMENTS, catFilter = 'all') {
  const grid = document.getElementById('tournament-cards');
  grid.innerHTML = '';

  const filtered = data.filter(t =>
    catFilter === 'all' || t.cat === catFilter
  );

  filtered.sort((a,b) => b.year - a.year).forEach(t => {
    const card = document.createElement('div');
    card.className = `t-card cat-${t.catKey}`;
    card.innerHTML = `
      <div class="t-card-header">
        <span class="t-card-cat ${catBadgeClass(t.catKey)}">${catLabel(t.catKey)}</span>
        <span class="t-card-year">${t.year}</span>
      </div>
      <div class="t-card-title">${t.title}</div>
      <div class="t-card-medals">
        <div class="medal-row"><span class="medal-icon"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="var(--gold, #ffd700)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="7"></circle><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline></svg></span><span class="medal-team">${flag(t.champ)} ${t.champ}</span></div>
        ${t.second ? `<div class="medal-row"><span class="medal-icon"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="var(--silver, #c0c0c0)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="7"></circle><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline></svg></span><span class="medal-team">${flag(t.second)} ${t.second}</span></div>` : ''}
        ${t.third  ? `<div class="medal-row"><span class="medal-icon"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="var(--bronze, #cd7f32)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="7"></circle><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline></svg></span><span class="medal-team">${flag(t.third)} ${t.third}</span></div>`  : ''}
      </div>
      ${t.mvp ? `<div class="t-card-mvp"><span class="t-card-mvp-label">MVP</span><span class="t-card-mvp-name"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="var(--gold, #ffd700)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle; margin-right:4px;"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon></svg>${t.mvp}</span></div>` : ''}`;
    card.addEventListener('click', () => openTournamentModal(t));
    grid.appendChild(card);
  });
}
buildTournamentCards();

// Search
document.getElementById('search-tournaments').addEventListener('input', e => {
  const q = e.target.value.toLowerCase();
  const active = document.querySelector('#cat-filter-t .pill.active');
  const cat = active ? active.dataset.val : 'all';
  buildTournamentCards(
    TOURNAMENTS.filter(t =>
      t.title.toLowerCase().includes(q) ||
      t.champ.toLowerCase().includes(q) ||
      (t.mvp||'').toLowerCase().includes(q) ||
      String(t.year).includes(q)
    ),
    cat
  );
});

// Category filter
document.getElementById('cat-filter-t').addEventListener('click', e => {
  if (!e.target.classList.contains('pill')) return;
  document.querySelectorAll('#cat-filter-t .pill').forEach(p => p.classList.remove('active'));
  e.target.classList.add('active');
  const q = document.getElementById('search-tournaments').value.toLowerCase();
  buildTournamentCards(
    TOURNAMENTS.filter(t =>
      t.title.toLowerCase().includes(q) ||
      t.champ.toLowerCase().includes(q) ||
      String(t.year).includes(q)
    ),
    e.target.dataset.val
  );
});

// ─────────────────────────────────────────────────────────────────
// 10. MAÇLAR PANELİ
// ─────────────────────────────────────────────────────────────────

function buildMatchCards(data = MATCHES) {
  const container = document.getElementById('match-cards');
  container.innerHTML = '';

  data.forEach(m => {
    const winnerA = !m.score.startsWith('1') && !m.score.startsWith('0') && m.score[0] > m.score[2];
    const card = document.createElement('div');
    card.className = 'm-card';
    card.innerHTML = `
      <div class="m-card-top">
        <div class="m-tournament">
          <div class="m-tournament-name">${m.year} · ${m.tournament}</div>
          <div class="m-tournament-round">${m.round}</div>
        </div>
      </div>
      <div class="m-scoreboard">
        <div class="m-team ${winnerA ? 'winner' : ''}">
          <div class="m-team-name">${flag(m.teamA)} ${m.teamA}</div>
          <div class="m-team-label">${winnerA ? '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="var(--gold, #ffd700)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;"><circle cx="12" cy="8" r="7"></circle><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline></svg> Kazanan' : ''}</div>
        </div>
        <div class="m-score">${m.score}</div>
        <div class="m-team ${!winnerA ? 'winner' : ''}">
          <div class="m-team-name">${flag(m.teamB)} ${m.teamB}</div>
          <div class="m-team-label">${!winnerA ? '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="var(--gold, #ffd700)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle;"><circle cx="12" cy="8" r="7"></circle><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline></svg> Kazanan' : ''}</div>
        </div>
      </div>
      <div class="m-stats-bar">
        <div class="m-stat">
          <div class="m-stat-label">Hücum %</div>
          <div class="m-stat-vals"><span class="m-stat-a">${m.atkA}</span><span class="m-stat-sep">·</span><span class="m-stat-b">${m.atkB}</span></div>
        </div>
        <div class="m-stat">
          <div class="m-stat-label">Blok</div>
          <div class="m-stat-vals"><span class="m-stat-a">${m.blkA}</span><span class="m-stat-sep">·</span><span class="m-stat-b">${m.blkB}</span></div>
        </div>
        <div class="m-stat">
          <div class="m-stat-label">Ace</div>
          <div class="m-stat-vals"><span class="m-stat-a">${m.aceA}</span><span class="m-stat-sep">·</span><span class="m-stat-b">${m.aceB}</span></div>
        </div>
      </div>`;
    card.addEventListener('click', () => openMatchModal(m));
    container.appendChild(card);
  });
}
buildMatchCards();

document.getElementById('search-matches').addEventListener('input', e => {
  const q = e.target.value.toLowerCase();
  buildMatchCards(MATCHES.filter(m =>
    m.teamA.toLowerCase().includes(q) ||
    m.teamB.toLowerCase().includes(q) ||
    m.tournament.toLowerCase().includes(q) ||
    String(m.year).includes(q)
  ));
});

// ─────────────────────────────────────────────────────────────────
// 11. KADROLAR PANELİ
// ─────────────────────────────────────────────────────────────────

const teamSelector = document.getElementById('team-selector');
Object.entries(ROSTERS).forEach(([name, r]) => {
  const btn = document.createElement('button');
  btn.className = 'team-btn';
  btn.dataset.team = name;
  btn.innerHTML = `<span class="team-flag"><img src="https://flagcdn.com/w20/${r.flag}.png" width="16" style="vertical-align:middle; display:inline-block;" alt="${name}" /></span> ${name}`;
  btn.addEventListener('click', () => {
    document.querySelectorAll('.team-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    renderRoster(name, r);
  });
  teamSelector.appendChild(btn);
});

function renderRoster(teamName, r) {
  const display = document.getElementById('roster-display');
  const posOrder = ['Kurucu (S)','Karşı Smaçör (OPP)','Dış Smaçör (OH)','Orta Oyuncu (MB)','Libero (L)'];
  const grouped = {};
  posOrder.forEach(p => grouped[p] = []);
  r.players.forEach(p => { if (grouped[p.pos]) grouped[p.pos].push(p); });

  let html = `
    <div class="roster-header">
      <span class="roster-flag-big"><img src="https://flagcdn.com/w40/${r.flag}.png" width="48" style="vertical-align:middle; border-radius: 4px;" alt="${teamName}" /></span>
      <div>
        <div class="roster-team-name">${teamName} Milli Takımı</div>
        <div class="roster-meta">
          <span class="roster-meta-tag"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle; margin-right:4px;"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg> ${r.year}</span>
          <span class="roster-meta-tag"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle; margin-right:4px;"><circle cx="12" cy="8" r="7"></circle><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"></polyline></svg> ${r.tournament}</span>
          <span class="roster-meta-tag"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:middle; margin-right:4px;"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M23 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path></svg> ${r.players.length} oyuncu</span>
        </div>
        <div class="roster-coach">Baş Antrenör: <strong>${r.coach}</strong></div>
      </div>
    </div>`;

  posOrder.forEach(pos => {
    const grp = grouped[pos];
    if (!grp.length) return;
    html += `
      <div class="position-block">
        <div class="position-header">${pos}</div>
        <table class="player-table">
          <thead><tr>
            <th style="width:60px">No</th>
            <th>Oyuncu</th>
            <th style="width:80px">Boy</th>
            <th>Kulüp</th>
          </tr></thead>
          <tbody>
            ${grp.map(p => `<tr>
              <td class="player-num">#${p.num}</td>
              <td class="player-name">${p.name}</td>
              <td class="player-height">${p.ht}</td>
              <td class="player-club">${p.club}</td>
            </tr>`).join('')}
          </tbody>
        </table>
      </div>`;
  });

  html += `<div class="roster-footer">Kaynak: FIVB / CEV resmi kadro listesi · ${r.year} sezonu</div>`;
  display.innerHTML = html;
  display.style.animation = 'none';
  display.offsetHeight; // reflow
  display.style.animation = '';
}

// ─────────────────────────────────────────────────────────────────
// 12. DOSYA GEZGİNİ
// ─────────────────────────────────────────────────────────────────

function buildFileTree() {
  const list = document.getElementById('file-tree-list');
  list.innerHTML = '';

  Object.entries(FILE_TREE).forEach(([folder, files]) => {
    const li = document.createElement('li');
    li.className = 'tree-group-label';
    li.textContent = `📂 ${folder}/`;
    list.appendChild(li);

    files.forEach(fname => {
      const item = document.createElement('li');
      item.className = 'tree-file';
      const icon = fname.startsWith('tournament') ? '🏆'
                 : fname.startsWith('match')      ? '⚔️'
                 : '👥';
      item.innerHTML = `<span class="tree-file-icon">${icon}</span>${fname}`;
      item.addEventListener('click', () => selectFile(folder, fname, item));
      list.appendChild(item);
    });
  });
}

function selectFile(folder, fname, el) {
  document.querySelectorAll('.tree-file').forEach(f => f.classList.remove('active'));
  el.classList.add('active');
  document.getElementById('preview-filename').textContent = `${folder}/${fname}`;

  // Generate the content on the fly
  let content = '';
  if (folder === 'tournaments') {
    // Find matching tournament
    const year = fname.match(/\d{4}/)?.[0];
    const t = TOURNAMENTS.find(t => String(t.year) === year &&
      (fname.includes(t.catKey) || fname.includes('eurovolley') && t.catKey==='euro' ||
       fname.includes('olimpiyat') && t.catKey==='olym' ||
       fname.includes('sampiyonasi') && t.catKey==='world'));
    content = t ? generateTournamentMD(t) : '# Veri bulunamadı';
  } else if (folder === 'matchs') {
    const year = fname.match(/\d{4}/)?.[0];
    const teams = fname.replace(`match_${year}_`,'').replace('.md','').split('_');
    const m = MATCHES.find(m => {
      const ay = String(m.year) === year;
      const aTeam = m.teamA.toLowerCase().replace(/İ/g,'i').replace(/ı/g,'i');
      const bTeam = m.teamB.toLowerCase().replace(/İ/g,'i').replace(/ı/g,'i');
      return ay && fname.includes(aTeam.split(' ')[0]);
    });
    content = m ? generateMatchMD(m) : '# Veri bulunamadı';
  } else if (folder === 'rosters') {
    const teamKey = Object.keys(ROSTERS).find(k =>
      fname.includes(k.toLowerCase().replace(/İ/g,'i').replace(/ı/g,'i').replace(/ş/g,'s').replace(/ç/g,'c').replace(/ö/g,'o').replace(/ü/g,'u').replace(/ğ/g,'g'))
    );
    content = teamKey ? generateRosterMD(teamKey, ROSTERS[teamKey]) : '# Veri bulunamadı';
  }

  const pre = document.getElementById('preview-content');
  pre.innerHTML = `<code>${highlightMD(content.replace(/</g,'&lt;').replace(/>/g,'&gt;'))}</code>`;

  // Chunk info
  const tokens = countTokens(content);
  const lines   = content.split('\n').length;
  const chunks  = Math.ceil(tokens / 512);
  document.getElementById('chunk-info').innerHTML = `
    <div class="chunk-stat"><span class="chunk-stat-label">Satır:</span><span class="chunk-stat-val">${lines}</span></div>
    <div class="chunk-stat"><span class="chunk-stat-label">~Token:</span><span class="chunk-stat-val">${tokens}</span></div>
    <div class="chunk-stat"><span class="chunk-stat-label">512-token chunk sayısı:</span><span class="chunk-stat-val">~${chunks}</span></div>
    <div class="chunk-stat"><span class="chunk-stat-label">Boyut:</span><span class="chunk-stat-val">${new Blob([content]).size} byte</span></div>`;

  // Store content for copy
  pre.dataset.raw = content;
}
buildFileTree();

document.getElementById('copy-btn').addEventListener('click', () => {
  const raw = document.getElementById('preview-content').dataset.raw;
  if (!raw) return;
  navigator.clipboard.writeText(raw).then(() => {
    const btn = document.getElementById('copy-btn');
    btn.textContent = '✓ Kopyalandı';
    btn.classList.add('copied');
    setTimeout(() => { btn.textContent = '⎘ Kopyala'; btn.classList.remove('copied'); }, 2000);
  });
});

// ─────────────────────────────────────────────────────────────────
// 13. MODAL
// ─────────────────────────────────────────────────────────────────

const overlay = document.getElementById('modal-overlay');
const modalBody = document.getElementById('modal-body');

function openModal(html) {
  modalBody.innerHTML = html;
  overlay.classList.add('open');
  overlay.setAttribute('aria-hidden','false');
  document.body.style.overflow = 'hidden';
}
function closeModal() {
  overlay.classList.remove('open');
  overlay.setAttribute('aria-hidden','true');
  document.body.style.overflow = '';
}
document.getElementById('modal-close').addEventListener('click', closeModal);
overlay.addEventListener('click', e => { if (e.target === overlay) closeModal(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

function openTournamentModal(t) {
  const awards = [
    ['MVP', t.mvp],
    ['En İyi Dış Smaçörler', [t.oh1, t.oh2].filter(Boolean).join(' & ')],
    ['En İyi Karşı Smaçör', t.opp],
    ['En İyi Kurucu', t.setter],
    ['En İyi Orta Oyuncular', [t.mb1, t.mb2].filter(Boolean).join(' & ')],
    ['En İyi Libero', t.libero],
  ].filter(([,v]) => v);

  openModal(`
    <div class="modal-meta">
      <span class="${catBadgeClass(t.catKey)} t-card-cat">${catLabel(t.catKey)}</span>
      <span style="color:var(--text-muted);font-size:.8rem">${t.year}</span>
    </div>
    <div class="modal-title">${t.title}</div>
    <div class="modal-section">
      <h3>Final Sıralaması</h3>
      <div class="modal-row"><span class="modal-row-label">🥇 Şampiyon</span><span class="modal-row-val">${flag(t.champ)} ${t.champ}</span></div>
      ${t.second ? `<div class="modal-row"><span class="modal-row-label">🥈 İkinci</span><span class="modal-row-val">${flag(t.second)} ${t.second}</span></div>` : ''}
      ${t.third  ? `<div class="modal-row"><span class="modal-row-label">🥉 Üçüncü</span><span class="modal-row-val">${flag(t.third)} ${t.third}</span></div>` : ''}
    </div>
    ${awards.length ? `
    <div class="modal-section">
      <h3>Rüya Takım & Ödüller</h3>
      ${awards.map(([l,v]) => `<div class="modal-row"><span class="modal-row-label">${l}</span><span class="modal-row-val">⭐ ${v}</span></div>`).join('')}
    </div>` : ''}
    ${t.notes ? `<div class="modal-section"><h3>Notlar</h3><p style="color:var(--text-secondary);font-size:.88rem">${t.notes}</p></div>` : ''}
    <div class="modal-section">
      <h3>RAG Chunk Önizlemesi</h3>
      <pre style="font-family:var(--font-mono);font-size:.72rem;color:var(--text-muted);line-height:1.7;overflow:auto;max-height:200px">${generateTournamentMD(t).slice(0,600)}…</pre>
    </div>`);
}

function openMatchModal(m) {
  const winner = m.score[0] > m.score[2] ? m.teamA : m.teamB;
  openModal(`
    <div class="modal-meta">
      <span class="t-card-cat cat-badge-vnl">${m.tournament}</span>
      <span style="color:var(--text-muted);font-size:.8rem">${m.year} · ${m.round}</span>
    </div>
    <div class="modal-title">${flag(m.teamA)} ${m.teamA} vs ${flag(m.teamB)} ${m.teamB}</div>
    <div style="font-size:2rem;font-weight:700;font-family:var(--font-mono);text-align:center;padding:1rem 0;color:var(--accent)">${m.score}</div>
    <div class="modal-section">
      <h3>Takım İstatistikleri</h3>
      <div class="modal-row"><span class="modal-row-label">Hücum Yüzdesi</span><span class="modal-row-val">${m.teamA}: <strong style="color:var(--green)">${m.atkA}</strong> · ${m.teamB}: <strong>${m.atkB}</strong></span></div>
      <div class="modal-row"><span class="modal-row-label">Blok</span><span class="modal-row-val">${m.teamA}: <strong style="color:var(--green)">${m.blkA}</strong> · ${m.teamB}: <strong>${m.blkB}</strong></span></div>
      <div class="modal-row"><span class="modal-row-label">Servis Ace</span><span class="modal-row-val">${m.teamA}: <strong style="color:var(--green)">${m.aceA}</strong> · ${m.teamB}: <strong>${m.aceB}</strong></span></div>
      <div class="modal-row"><span class="modal-row-label">Hata</span><span class="modal-row-val">${m.teamA}: <strong>${m.errA}</strong> · ${m.teamB}: <strong>${m.errB}</strong></span></div>
    </div>
    <div class="modal-section">
      <h3>Set Detayları</h3>
      ${m.sets.map((s,i) => `<div class="modal-row"><span class="modal-row-label">Set ${i+1}</span><span class="modal-row-val">${m.teamA} <strong>${s.a}</strong> – <strong>${s.b}</strong> ${m.teamB}</span></div>`).join('')}
    </div>
    ${m.notes ? `<div class="modal-section"><h3>Notlar</h3><p style="color:var(--text-secondary);font-size:.88rem">${m.notes}</p></div>` : ''}
    <div class="modal-section">
      <h3>RAG Chunk Önizlemesi</h3>
      <pre style="font-family:var(--font-mono);font-size:.72rem;color:var(--text-muted);line-height:1.7;overflow:auto;max-height:200px">${generateMatchMD(m).slice(0,500)}…</pre>
    </div>`);
}
