/* Sample data for the MAROODI JEEX region (Hargeisa + 18 other districts) (replace with Django API/JSON later).
   All sources are sample records placed at approximate coordinates inside Hargeisa. */
const DATA_VERSION='maroodi-jeex-1';
const SL_REGIONS=['Hargeisa','Gabiley','Baligubadle','Salaxley','Farawayne','Sabawanaag','Cadaadley','Daarasalaam','Allaybaday','Bali-Mataan','Laas Geel','Wajaale','Agabar','Geed-Balaadh','Arabsiyo','Dacar-buduq','Gumburaha','Saylab-barri','Bali-cabane'];
const HARGEISA_TOWNS=['26 June','31 May','Ahmed Dhagax','Ibraahin Koodbuur','Mohamed Mooge','Mohamoud Haybe','Gacan Libaax','Macalin Haaruun','Gacmo Dheere'];
const SL_CENTER=[9.62,43.85];            /* Maroodi Jeex region (approx.) */
const SL_ZOOM=9;                          /* shows the whole region */
const RAW_SOURCES = [
 ['26 June Community Borehole','Maroodi Jeex','26 June',9.565,44.077,'Borehole','available',82,94,'$0.04 / 20L','24 hours','Deep borehole serving households in the 26 June district.'],
 ["Ga'an Libaah Water Point",'Maroodi Jeex','Gacan Libaax',9.544,44.042,'Water Kiosk','available',74,90,'$0.05 / 20L','6 AM - 8 PM','Municipal kiosk connected to the Hargeisa supply network.'],
 ['Mohamed Mooge Water Kiosk','Maroodi Jeex','Mohamed Mooge',9.569,44.098,'Water Kiosk','low',29,58,'$0.05 / 20L','6 AM - 8 PM','Supply is intermittent; queues build up in the evening.'],
 ['Ahmed Dhagax Public Well','Maroodi Jeex','Ahmed Dhagax',9.56,44.06,'Well','available',68,85,'$0.03 / 20L','5 AM - 7 PM','Shared well used by nearby households and the market.'],
 ['Koodbuur Borehole','Maroodi Jeex','Ibraahin Koodbuur',9.558,44.052,'Borehole','available',76,91,'$0.04 / 20L','24 hours','Borehole near the Koodbuur district office.'],
 ['31 May Water Point','Maroodi Jeex','31 May',9.575,44.04,'Water Kiosk','low',35,62,'$0.05 / 20L','6 AM - 6 PM','Low pressure at peak hours.'],
 ['Macalin Haaruun Borehole','Maroodi Jeex','Macalin Haaruun',9.556,44.071,'Borehole','dry',0,55,'$0.04 / 20L','6 AM - 6 PM','Out of service since the pump failure; repair requested.'],
 ['Mohamoud Haybe Well','Maroodi Jeex','Mohamoud Haybe',9.552,44.085,'Well','available',60,84,'Free','5 AM - 7 PM','Community well maintained by the neighbourhood committee.']
];
const DEFAULT_SOURCES = RAW_SOURCES.map((r,i)=>({id:i+1,name:r[0],region:r[1],city:r[2],lat:r[3],lng:r[4],type:r[5],status:r[6],capacity:r[7],quality:r[8],cost:r[9],hours:r[10],desc:r[11],
  history:[9,5,-6,3,-4,0].map(d=>r[7]?Math.max(5,Math.min(100,r[7]+d)):0)}));
const DEFAULT_REPORTS = [
 [1,'me',3,'No water','High','pending','2026-11-20','The berkad has been almost empty for four days.'],
 [2,'me',8,'Broken pump','High','investigating','2026-11-14','Pump stopped working; families walk 3 km to the next well.'],
 [3,'me',4,'Contaminated','Medium','resolved','2026-11-02','Water tasted salty and looked cloudy.'],
 [4,'me',4,'Long queue','Low','resolved','2026-10-25','Queues of more than two hours in the morning.'],
 [5,'Omar Farah',4,'Contaminated','High','investigating','2026-11-19','Salty taste reported by many users.'],
 [6,'Hodan Ali',3,'Low pressure','Medium','pending','2026-11-21','Tap pressure very low after midday.'],
 [7,'Abdi Warsame',8,'No water','High','pending','2026-11-22','Station closed with no notice.'],
 [8,'Fatuma Noor',6,'Low pressure','Low','resolved','2026-10-30','Well flow is weaker than last month.'],
 [9,'Yusuf Gedi',7,'Broken pump','Medium','investigating','2026-11-17','Solar panel damaged by wind.'],
 [10,'Sagal Mohamed',2,'Long queue','Low','resolved','2026-10-12','Busy during Friday mornings.'],
 [11,'Ahmed Jama',6,'No water','Medium','pending','2026-11-23','Well was dry this morning; the committee has been informed.'],
 [12,'Khadra Ismail',1,'Contaminated','Low','resolved','2026-10-28','Bucket rope and cover were dirty; cleaned by the committee.']
].map(r=>({id:r[0],user:r[1],sourceId:r[2],type:r[3],severity:r[4],status:r[5],date:r[6],desc:r[7]}));
const MONTHS=['Jun','Jul','Aug','Sep','Oct','Nov'];
