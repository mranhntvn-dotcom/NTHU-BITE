"""Rebuild the manually transcribed Shuimu intake; writes only in its own lane."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT.parents[1] / 'Shuimu Docs'
PHOTOS = sorted(SOURCES.glob('*.jpg'))
HEADER = 'id,store_name,store_name_english,location,location_english,dish_name,price,calories,protein,carbs,fat,is_vegetarian,is_official,cuisine,is_combo,category,EnglishName,ChineseName,source_photo,shop_image,dish_image,nutrition_confidence,notes'.split(',')
# P/C/F in grams for the stated portion; calories are rounded Atwater energy.
PROFILES = {
 'rice': (28,90,23,'250g cooked rice + 100g meat + vegetables and sauce'),
 'fried-rice': (22,90,24,'250g cooked rice + egg + 70g named topping + vegetables + 15g cooking oil'),
 'veg-rice': (12,90,18,'250g cooked rice + vegetables + egg and cooking oil'),
 'cutlet-rice': (35,95,32,'250g cooked rice + 120g breaded cutlet + vegetables and sauce'),
 'curry-rice': (27,100,25,'250g cooked rice + 100g meat + 120g curry and vegetables'),
 'plain-curry': (10,100,16,'250g cooked rice + 150g vegetable curry'),
 'noodles': (25,75,20,'200g cooked noodles + 80g named meat + vegetables and sauce'),
 'veg-noodles': (11,75,16,'200g cooked noodles + vegetables and sauce'),
 'fried-noodles': (24,80,25,'200g cooked noodles + 80g named topping + vegetables and 15g cooking oil'),
 'cutlet-noodles': (36,90,32,'200g cooked noodles + 120g fried cutlet + vegetables'),
 'broth-noodles': (12,70,12,'200g cooked noodles + broth and vegetables'),
 'beef-noodles': (33,75,22,'200g cooked noodles + 100g beef + broth and vegetables'),
 'wonton-noodles': (23,85,18,'200g cooked noodles + 5 pork wontons + broth'),
 'wonton': (16,30,14,'6 pork wontons + sauce'),
 'wonton-soup': (14,25,10,'5 pork wontons + 300ml broth'),
 'shrimp-wonton': (19,30,12,'6 shrimp and pork wontons + sauce'),
 'pot': (30,40,22,'100g meat + 100g tofu/hotpot ingredients + 200g vegetables + broth'),
 'sea-pot': (28,35,15,'100g seafood + 100g tofu/hotpot ingredients + 200g vegetables + broth'),
 'milk-pot': (34,50,28,'100g meat + tofu/hotpot ingredients + vegetables + 150ml milk broth'),
 'blood-pot': (25,35,20,'100g duck blood + tofu/hotpot ingredients + vegetables + spicy broth'),
 'chicken-soup': (30,8,18,'150g bone-in chicken leg edible portion + 350ml seasoned broth'),
 'soup': (6,15,5,'300ml soup with named vegetables and egg or thickener'),
 'ball-soup': (9,12,7,'4 small meat/fish balls + 300ml broth'),
 'veg-side': (2,6,5,'100g cooked named vegetables + 5g cooking oil'),
 'tofu-side': (10,6,8,'100g tofu + cooking sauce'),
 'chicken-side': (22,5,12,'100g cooked chicken thigh + cooking sauce'),
 'pork-side': (18,6,20,'100g cooked pork + cooking sauce'),
 'fried-chicken-side': (24,16,20,'120g fried chicken cutlet or leg edible portion'),
 'fish-side': (22,4,10,'100g cooked fish'),
 'fried-fish-side': (20,16,16,'100g breaded fried fish'),
 'burger': (18,40,20,'70g burger bun + named filling + egg/sauce where named'),
 'beef-burger': (28,40,28,'70g burger bun + 100g beef patty + sauce and vegetables'),
 'toast': (16,40,16,'2 bread slices + egg and named savory filling'),
 'sweet-toast': (6,50,9,'2 bread slices + 25g named sweet spread'),
 'grilled-sandwich': (20,60,22,'3 bread slices + egg and named filling'),
 'pancake': (12,35,14,'1 egg pancake wrapper + egg and named filling'),
 'pancake-plain': (8,30,10,'1 egg pancake wrapper + 1 egg'),
 'snack': (6,30,14,'one campus snack portion about 100g'),
 'fries': (4,40,16,'120g fried potato fries'),
 'nuggets': (12,15,14,'4 chicken nuggets about 80g'),
 'sausage': (12,8,20,'2 small smoked sausages about 80g'),
 'egg': (6,1,5,'1 egg'),
 'cheese': (4,1,4,'1 cheese slice about 20g'),
 'ham': (4,1,2,'1 ham slice about 25g'),
 'bacon': (4,0,6,'20g bacon'),
 'hashbrown': (2,16,8,'1 hash brown about 60g'),
 'bread': (2,12,1,'one additional bread slice about 25g'),
 'wrap': (3,22,7,'1 scallion pancake wrapper'),
 'croissant': (5,25,13,'one croissant about 50g; replacement bread alone'),
 'tea': (0,35,0,'500ml full-sugar tea with 35g sugar'),
 'tea-zero': (0,0.5,0,'500ml unsweetened tea'),
 'milk-tea': (3,45,9,'500ml full-sugar tea + creamer/milk'),
 'fresh-milk-tea': (6,45,7,'500ml full-sugar tea + about 180ml fresh milk'),
 'soy': (14,28,8,'500ml sweetened soy milk'),
 'soy-zero': (14,8,8,'500ml unsweetened soy milk'),
 'soy-tea': (7,35,4,'250ml soy milk + 250ml sweetened black tea'),
 'fruit-tea': (0,48,0,'500ml full-sugar fruit tea'),
 'milk-cap': (3,45,17,'500ml full-sugar tea + 50g milk foam'),
 'bubble-tea': (3,70,9,'500ml full-sugar milk tea + 60g cooked tapioca pearls'),
 'nut-milk': (10,45,16,'500ml milk drink + 25g nuts + sugar'),
 'nut-tea': (6,40,12,'500ml sweetened Hakka mixed nut beverage'),
 'heavy-milk': (10,60,13,'500ml milk drink + 80g rice/tapioca topping + sugar'),
 'dessert': (7,65,6,'200g tofu pudding + 80g named toppings + sugar syrup'),
 'pudding': (6,70,8,'200g flavored pudding/tofu pudding + syrup'),
 'ice': (5,75,6,'300g shaved ice + named syrup/toppings and condensed milk'),
 'bean-soup': (8,65,1,'300ml cooked sweet bean soup + named topping'),
 'jelly': (2,60,1,'200g grass jelly + 100g named toppings + sugar syrup'),
 'topping': (1,18,0,'one 30-50g sweet topping portion'),
 'nut-topping': (3,7,5,'20g peanuts'),
 'condensed': (2,13,2,'25g condensed milk'),
 'tofu-unit': (3,1,2,'one small tofu piece about 25g; not the menu per-100g calorie figure'),
 'fishcake-unit': (2,3,1,'one small processed hotpot piece about 15g'),
 'meat-unit': (2,1,2,'one small meat/sausage piece about 15g'),
 'veg-unit': (1,3,0,'one small vegetable portion about 50g'),
 'mushroom-unit': (1.5,3,0,'one mushroom portion about 50g'),
 'noodle-addon': (5,40,2,'one dry noodle portion about 50g'),
 'instant-addon': (7,50,13,'one instant noodle cake about 80g'),
 'rice-addon': (6,70,1,'250g cooked rice'),
}
SHOPS = {
 'sandwich-express': ('Sandwich Express早午餐','Sandwich Express','Western'),
 'han-zhan': ('韓棧鍋物','Han Zhan Hot Pot','Korean'),
 'li-ze': ('利澤和食','Li Ze Japanese Cuisine','Japanese'),
 'yi-chuan-xiang': ('奕川香','Yi Chuan Xiang','Taiwanese'),
 'xiang-ling': ('翔羚','Xiang Ling','Taiwanese'),
 'lian-hao': ('聯豪','Lian Hao','Taiwanese'),
 'rong-cheng': ('蓉城吳抄手','Rong Cheng Wu Wontons','Chinese'),
 'ginzeng': ('Ginzeng','Ginzeng','Asian'),
 'chosen': ('丘森','Cho Sen','Taiwanese'),
 'fan-bing-bing': ('飯冰冰手作甜品','Fan Bing Bing Handmade Desserts','Taiwanese'),
}
rows=[]
crops=[]

def add(shop, photo, zh, en, price, profile, category, veg=False, combo=False, confidence='medium', note='', macros=None):
 p,c,f,method=PROFILES[profile]
 if macros is not None: p,c,f=macros
 rid=len(rows)+1
 cn,eng,cuisine=SHOPS[shop]
 row=dict(zip(HEADER,[rid,cn,eng,'水木餐廳','Shuimu',zh+' '+en,price,round(4*p+4*c+9*f),f'{p:.1f}',f'{c:.1f}',f'{f:.1f}',str(veg).upper(),'FALSE',cuisine,str(combo).upper(),category,en,zh,PHOTOS[photo-1].name,'','',confidence,'basis=estimate; method: '+method+('. '+note if note else '')]))
 rows.append(row)
 return row

def block(shop,photo,category,profile,text,veg=False,confidence='medium'):
 out=[]
 for line in text.strip().splitlines():
  cells=line.split('|')
  zh,en,price=cells[:3]
  pr=cells[3] if len(cells)>3 and cells[3] else profile
  v=(cells[4]=='V') if len(cells)>4 else veg
  note=cells[5] if len(cells)>5 else ''
  out.append(add(shop,photo,zh,en,int(price),pr,category,v,confidence=confidence,note=note))
 return out

# Breakfast: close-up panels 7, 10, 32; 1 is the duplicate overview.
block('sandwich-express',7,'burger','burger','''
德腸厚牛|German Sausage Thick Burger|75|beef-burger
培根厚牛|Bacon Thick Burger|75|beef-burger
起司厚牛|Cheese Beef Burger|70|beef-burger
卡拉炸雞|Chicken Leg Burger|65
辣醬炸雞|Spicy Fried Chicken Burger|65
起司魚排|Fish Fillet Burger|60
海味蝦排|Shrimp Burger|60
豬排蛋|Pork Chop Burger|60
德腸蛋|German Sausage Burger|60
培根蛋|Bacon Burger|45
薯餅蛋|Ham Burger|45||V|Printed English says Ham Burger; Chinese denotes hash brown and egg; nutrition follows Chinese.
麥香雞|Sausage Burger|40|||Printed English says Sausage Burger; Chinese denotes chicken; verify translation on board.
火腿蛋|Chicken Leg Burger|40|||Printed English says Chicken Leg Burger; Chinese denotes ham and egg.
起司蛋|Tuna Burger|40||V|Printed English says Tuna Burger; Chinese denotes cheese and egg.
煎蛋|Fried Egg Burger|35||V
''')
for zh,en,price,profile in [('手工漢堡肉漢堡','Handmade Beef Burger',95,'beef-burger'),('手作雞排吐司','Handmade Pork Chop Toast',95,'toast'),('三明治蛋餅','Egg Pancake Sandwich',65,'grilled-sandwich')]:
 single=add('sandwich-express',7,zh,en,price,profile,'burger' if '漢堡' in zh else 'sandwich',note='Signature item; set includes black tea. Chicken-cutlet Chinese and pork-chop printed English disagree.' if '雞排' in zh else 'Signature item; set includes black tea.')
 p,c,f,_=PROFILES[profile]
 add('sandwich-express',7,zh+'（套餐）',en+' Set',price+13,profile,'combo',combo=True,macros=(p,c+35,f),note='method adjustment: single + 500ml black tea (35g sugar); listed set price. Signature menu says black tea included with set.')
block('sandwich-express',32,'toast','toast','''
豬排蛋吐司|Pork Chop|55
鮪魚沙拉蛋吐司|Tuna Egg|45
薯餅蛋吐司|Hash brown egg|40||V
培根蛋吐司|Bacon and eggs|40
火腿蛋吐司|Ham Egg|35
起司蛋吐司|Bacon Egg|35||V|Printed English says Bacon Egg; Chinese denotes cheese and egg.
肉鬆蛋吐司|Pork Floss Egg|35
玉米蛋吐司|Corn Egg|35||V
煎蛋吐司|Fried Egg|30||V
巧克力吐司|Chocolate Toast|20|sweet-toast|V
花生吐司|Peanut Toast|20|sweet-toast|V
奶酥吐司|Buttery|20|sweet-toast|V
草莓吐司|Strawberry|25|sweet-toast|V
藍莓吐司|Blueberry|25|sweet-toast|V
香蒜吐司|Pestos|25|sweet-toast|V|Garlic spread; printed English Pestos retained.
藍莓煉乳吐司|Blueberry Condensed Milk|35|sweet-toast|V
草莓煉乳吐司|Strawberry Condensed Milk|35|sweet-toast|V
''')
block('sandwich-express',32,'sandwich','grilled-sandwich','''
培根蛋口味熱烤三明治|Bacon and Egg Flavor Grilled Sandwich|60
火腿蛋口味熱烤三明治|Ham and Egg Flavor Grilled Sandwich|55
起司蛋口味熱烤三明治|Cheese and Egg Flavor Grilled Sandwich|55||V
''')
block('sandwich-express',32,'noodles','noodles','''
蘑菇麵+蛋|Mushroom Noodles with Egg|55|veg-noodles|V
黑胡椒麵+蛋|Black Pepper Noodles with Egg|55|veg-noodles|V
香辣肉燥麵+蛋|Taiwanese Minced Pork Noodle|55
泰式打拋豬麵|Thai Basil Pork Noodles|60
三杯雞丁麵|Three-Cup Chicken Noodles|60
義式肉醬麵|Satay Beef Noodles|60|||Chinese Italian meat sauce conflicts with printed English Satay Beef Noodles.
''')
block('sandwich-express',32,'snack','snack','''
蘿蔔糕|Carrot cake|30||V
炸飯糰|Fried rice balls|30||V
燻腸（2支）|Smoked sausage (2 pieces)|40|sausage
小熱狗（4支）|Mini hot dogs (4 pieces)|25|sausage
雞塊（4塊）|Chicken nuggets (4 pieces)|35|nuggets
香檸雞柳條|Lemon Chicken Strips|45|fried-chicken-side
薯條|French fries|35|fries|V
薯餅（1片）|Hash pancakes (1 piece)|20|hashbrown|V
荷包蛋|Poached egg|15|egg|V
''')
block('sandwich-express',10,'snack','pancake','''
里肌豬排蛋餅|Pork Chop Egg Pancake|50
煙燻雞絲蛋餅|Smoked Chicken Egg Pancake|45
熱狗起司蛋餅|Hot Dog with Cheese Egg Pancake|45
培根蛋餅|Bacon Egg Pancake|40
起司蛋餅|Cheese Egg Pancake|35||V
薯餅蛋餅|Radish Cake Egg Pancake|40||V|Printed English Radish Cake conflicts with Chinese hash brown.
火腿蛋餅|Ham Egg Pancake|35
肉鬆蛋餅|Meat Floss Egg Pancake|35
玉米蛋餅|Corn Egg Pancake|35||V
蔬菜蛋餅|Vegetables Egg Pancake|35||V
原味蛋餅|Original Egg Pancake|25|pancake-plain|V
''')
for zh,en,price,pr in [('紅茶','Black Tea',20,'tea'),('奶茶','Milk Tea',25,'milk-tea'),('紅茶拿鐵','Black Tea Latte',40,'fresh-milk-tea'),('豆漿紅茶','Soy Milk Black Tea',30,'soy-tea'),('豆漿','Soy Milk',30,'soy'),('蘋果茶','Apple Tea',30,'fruit-tea')]:
 for unsweet in ([False,True] if zh in ['紅茶','豆漿'] else [False]):
  add('sandwich-express',10,zh+('（無糖）' if unsweet else '（有糖）' if zh in ['紅茶','豆漿'] else ''),en+(' (Unsweetened)' if unsweet else ' (Sweet)' if zh in ['紅茶','豆漿'] else ''),price,'tea-zero' if unsweet and pr=='tea' else 'soy-zero' if unsweet else pr,'drink',True,confidence='high',note='500cc explicitly printed.')
block('sandwich-express',10,'addon','cheese','''
起司（加料）|Cheese Add-on|10||V
火腿（加料）|Ham Add-on|10|ham
培根（加料）|Bacon Add-on|15|bacon
荷包蛋（加料）|Poached Egg Add-on|15|egg|V
薯餅（加料）|Hash Brown Add-on|20|hashbrown|V
蔥抓餅皮（換皮）|Scallion Pancake Wrap Upgrade|10|wrap|V|Wrapper only; substitution modifier, not a standalone meal.
''')
add('sandwich-express',7,'牛角可頌（換堡）','Horns Croissant Upgrade',10,'croissant','addon',True,confidence='low',note='Printed +10 substitution; nutrition is replacement croissant alone, not a whole burger.')
add('sandwich-express',32,'厚片（換吐司）','Thick Slice Upgrade',5,'bread','addon',True,note='Printed +5 substitution; estimate is extra bread only.')
# Upgrade rows retain their explicit surcharge; no invented base-item combination prices.
for zh,en,price,extra in [('A套餐加購','Set A Upgrade',35,(2,51,8)),('B套餐加購','Set B Upgrade',45,(12,50,14))]:
 add('sandwich-express',10,zh,en,price,'tea','combo',zh.startswith('A'),True,note='Upgrade only, add to a separately ordered main. A = 1 hash brown + black tea; B = 4 nuggets + black tea. method adjustment: sum of those parts.',macros=extra)

# Li Ze: all visible donburi, four explicit ramen broth choices, and sides.
block('li-ze',8,'rice','rice','''
豚丼|Pork & egg donburi|90
雞排丼|Chicken chops donburi|95|cutlet-rice
牛丼|Beef & egg donburi|100
雞腿丼|Chicken thigh donburi|110
黃金豬排丼|Pork chops donburi|110|cutlet-rice
起司豬排丼|Cheese pork chops donburi|110|cutlet-rice
韓式泡菜豬肉丼|Kimchi pork donburi|90
韓式泡菜雞排丼|Kimchi chicken donburi|95|cutlet-rice
韓式泡菜牛肉丼|Kimchi beef donburi|95
咖哩丼|Curry donburi|60|plain-curry|V
咖哩豬肉丼|Curry pork donburi|85|curry-rice
咖哩雞排丼|Curry chicken chops donburi|90|cutlet-rice
咖哩可樂餅丼|Curry fried croquette donburi|95|plain-curry|V
咖哩雞腿丼|Curry chicken thigh donburi|105|curry-rice
咖哩牛肉丼|Curry beef donburi|95|curry-rice
咖哩豬排丼|Curry pork chops donburi|105|cutlet-rice
川辣豬肉丼|Spicy pork donburi|75
川辣雞排丼|Spicy chicken chops donburi|80|cutlet-rice
川辣牛肉丼|Spicy beef donburi|85
川辣豬排丼|Spicy pork chops donburi|95|cutlet-rice
川辣雞腿丼|Spicy chicken thigh donburi|100
''')
for zh,en,price,pr in [('上湯拉麵','Original Ramen',70,'broth-noodles'),('海苔拉麵','Seaweed Ramen',75,'broth-noodles'),('韓式泡菜拉麵','Kimchi Ramen',85,'broth-noodles'),('招牌叉燒拉麵','Barbecue pork Ramen',95,'noodles'),('雞排拉麵','Chicken chops Ramen',95,'cutlet-noodles'),('可樂餅拉麵','Fried croquette Ramen',100,'veg-noodles'),('雞腿拉麵','Chicken thigh Ramen',110,'noodles'),('黃金豬排拉麵','Pork chops Ramen',110,'cutlet-noodles'),('起司豬排拉麵','Cheese pork chops Ramen',110,'cutlet-noodles')]:
 for broth,be in [('豚骨','Pork Bone'),('醬油','Soy Sauce'),('味噌','Miso'),('地獄','Spicy')]:
  add('li-ze',8,zh+'（'+broth+'）',en+' ('+be+')',price,pr,'noodles',note='Four broth choices explicitly listed. Stock is not certified vegetarian; estimated broth energy included.')
block('li-ze',8,'noodles','noodles','''
川辣豬肉乾拌麵|Spicy Pork Noodles|80
川辣牛肉乾拌麵|Spicy Beef Noodles|90
泡菜豬肉乾拌麵|Kimchi Pork Noodles|95
泡菜牛肉乾拌麵|Kimchi Beef Noodles|100
''')
block('li-ze',8,'snack','fried-chicken-side','''
日式溏心蛋|Japanese Soft Boiled egg|20|egg|V
雞排|Chicken chops|45
可樂餅|Fried croquette|50|snack|V
起司豬排|Cheese pork chops|55
黃金豬排|Pork chops|55
雞腿排|Chicken thigh|55|chicken-side
''')
add('li-ze',8,'加起司','Cheese Add-on',15,'cheese','addon',True,note='Starred rice dishes advertise free cheese for NTHU faculty/students with ID; ordinary surcharge retained.')
add('li-ze',8,'換麵','Noodle Substitution Upgrade',5,'noodle-addon','addon',True,confidence='low',note='Printed +5 substitution for rice bowls. Nutrition is 200g cooked noodles minus 250g cooked rice, approximate incremental macros.',macros=(7,45,1))

# Han Zhan: the beef option is covered on the board, so only pork/chicken are expanded.
for zh,en,price,pr in [('起司部隊鍋','Cheese Army Hot Pot',120,'pot'),('韓式辣醬鍋','Korean Chili Paste Hot Pot',110,'pot'),('大醬豆腐鍋','Soybean Paste Tofu Hot Pot',110,'pot'),('昆布豆腐鍋','Kelp Tofu Hot Pot',110,'pot'),('泡菜豆腐鍋','Kimchi Tofu Hot Pot',110,'pot')]:
 for meat,me in [('豬肉','Pork'),('雞肉','Chicken')]:
  for starch,se,delta in [('白飯','Rice',(6,70,1)),('王子麵','Instant Noodles',(7,50,13)),('寬粉','Wide Glass Noodles',(0,45,0))]:
   for is_set in [False,True]:
    p,c,f,_=PROFILES[pr]
    dp,dc,df=delta
    # Cheese army pot has an extra slice of cheese and a small sausage portion.
    if zh=='起司部隊鍋': p,c,f=p+8,c+4,f+10
    if is_set: p,c,f=p+1,c+4,f+2
    row=add('han-zhan',2,zh+'（'+meat+'、'+starch+('、套餐' if is_set else '、單點')+'）',en+' ('+me+', '+se+', '+('Set' if is_set else 'Single')+')',price+(10 if is_set else 0),pr,'combo' if is_set else 'soup',combo=is_set,confidence='low',macros=(p+dp,c+dc,f+df),note='Meat and starch are printed choices at the same price; set adds a small side. method adjustment: hot pot + selected starch'+(' + 50g pickled side' if is_set else '')+'. Beef option is taped out. Confirm starch inclusion for single orders. Kelp can be vegetarian by request, but these variants contain meat.')
for zh,en,price,pr,veg in [('韓式嗶嗶飯','Korean Bibimbap',120,'rice',False),('蒸餃','Steamed Dumplings',65,'wonton',False),('海苔包飯','Seaweed Rice Rolls',80,'rice',False),('炸醬麵','Black Bean Sauce Noodles',65,'noodles',False),('韓式拌麵','Korean Mixed Noodles',65,'noodles',False),('韓式冷麵','Korean Cold Noodles',65,'noodles',False)]:
 for is_set in [False,True]:
  p,c,f,_=PROFILES[pr]
  add('han-zhan',30,zh+('（套餐）' if is_set else '（單點）'),en+(' Set' if is_set else ' Single'),price+10*is_set,pr,'combo' if is_set else 'rice' if zh in ['韓式嗶嗶飯','海苔包飯'] else 'dumplings' if zh=='蒸餃' else 'noodles',veg,is_set,confidence='low',macros=(p+2*is_set,c+8*is_set,f+3*is_set),note='Set adds small side and soup; method adjustment: single + 50g pickled vegetables + 150ml soup. Cold noodles marked summer only. Bibimbap shows pork; next meat label is masked.' if is_set else 'Single order. Cold noodles marked summer only. Fillings/protein and portion are unspecified; conservative nonvegetarian flag.')

# Yi Chuan Xiang: covered rows are not reconstructed from surviving English words.
block('yi-chuan-xiang',12,'rice','fried-rice','''
蛋炒飯|Fried Rice With Egg|55|veg-rice|V
豬肉炒飯|Pork Fried Rice|75
香腸炒飯|Sausage Fried Rice|75
雞肉炒飯|Chicken Fried Rice|75
現炸魚排炒飯|Freshly Fried Fish Fillet With Fried Rice|75|cutlet-rice
鹹豬肉炒飯|Salty Pork With Fried Rice|80
牛肉炒飯|Beef Fried Rice|85
蝦仁炒飯|Shrimp Fried Rice|85
現炸雞排炒飯|Fried Rice With Fried Chicken Cutlet|80|cutlet-rice
現炸豬排炒飯|Fried Rice With Fried Pork Chops|85|cutlet-rice
咖哩豬排炒飯|Fried Rice With Curry And Pork Chops|85|cutlet-rice
咖哩雞排炒飯|Fried Rice With Curry And Fried Chicken Cutlet|85|cutlet-rice
雞腿炒飯|Fried Rice With Chicken Thigh|95|cutlet-rice
''')
block('yi-chuan-xiang',12,'noodles','fried-noodles','''
蔬菜炒麵|Stir-Fried Noodles With Vegetable|65|veg-noodles|V
豬肉炒麵|Stir-Fried Noodles With Pork|80
雞肉炒麵|Stir-Fried Noodles With Chicken|80
海鮮炒麵|Stir-Fried Noodles With Sea Food|85
牛肉炒麵|Stir-Fried Noodles With Beef|85
雞排炒麵|Stir-Fried Noodles With Fried Chicken Cutlet|95|cutlet-noodles
豬排炒麵|Stir-Fried Noodles With Fried Pork Cutlet|95|cutlet-noodles
雞腿炒麵|Stir-Fried Noodles With Fried Chicken Thigh|100|cutlet-noodles
''')
block('yi-chuan-xiang',12,'soup','pot','''
豬肉鍋|Pork Hot Pot|90
海鮮鍋|Sea Food Hot Pot|95|sea-pot
牛肉鍋|Beef Hot Pot|100
麻油雞鍋|Sesame Oil Chicken Hot Pot|110
養生雞鍋|Herbal Chicken Hot Pot|110
牛奶豬肉鍋|Milk-Based Pork Hot Pot|95|milk-pot
牛奶海鮮鍋|Milk-Based Sea Food Hot Pot|95|milk-pot
牛奶牛肉鍋|Milk-Based Beef Hot Pot|110|milk-pot
麻辣鴨血鍋|Spicy Duck Blood Hot Pot|75|blood-pot
麻辣鴨血豬肉鍋|Spicy Duck Blood And Pork Hot Pot|110|blood-pot
麻辣鴨血牛肉鍋|Spicy Duck Blood And Beef Hot Pot|115|blood-pot
''',confidence='low')
block('yi-chuan-xiang',12,'rice','rice','''
口水雞腿飯|Steamed Chicken Thigh Rice With Spicy Chili Sauce|100
口水豬飯|Steamed Pork Rice With Spicy Chili Sauce|95
口水牛飯|Steamed Beef Rice With Spicy Chili Sauce|100
現煎魚排飯|Fried Fish Cutlet Rice|80|cutlet-rice
現煎豬排飯|Fried Pork Cutlet Rice|85|cutlet-rice
現煎雞排飯|Fried Chicken Cutlet Rice|85|cutlet-rice
現炸雞腿飯|Fried Chicken Thigh Rice|100|cutlet-rice
蔥油雞腿飯|Chicken Thigh With Scallion Rice|100
孜然豬肉飯|Cumin Pork Stir-Fry With Rice|95
孜然牛肉飯|Cumin Beef Stir-Fry With Rice|100
孜然雞肉飯|Cumin Chicken Stir-Fry With Rice|100
''')
for meat,en,price in [('豬肉','Pork',95),('牛肉','Beef',100),('雞肉','Chicken',95)]:
 for base,be,pr in [('飯','Rice','rice'),('麵','Noodles','noodles')]:
  add('yi-chuan-xiang',12,'麻辣酸豆角'+meat+'拌'+base,'Spicy and sour green beans with '+en.lower()+' '+be.lower(),price,pr,'rice' if base=='飯' else 'noodles',note='Rice/noodle alternatives explicitly share the printed price.')

# Xiang Ling: visible named sets, a la carte noodles/soups and rice meals.
block('xiang-ling',16,'noodles','noodles','''
紅燒牛肉麵|Braised Beef Noodles|120|beef-noodles
牛肉湯麵|Beef Broth Noodles|80|broth-noodles
麻辣火鍋牛肉麵|Spicy Hot Pot Beef Noodles|110|beef-noodles
鮮蝦大餛飩麵|Large Shrimp Wonton Noodles|95|wonton-noodles
鮮肉大餛飩麵|Large Pork Wonton Noodles|75|wonton-noodles
醬燒雞腿湯麵|Soy-Braised Chicken Leg Soup Noodles|100
紅油抄手麵|Chili Oil Wonton Noodles|75|wonton-noodles
鮮蝦抄手麵|Shrimp Wonton Noodles|95|wonton-noodles
麻辣乾麵|Spicy Dry Noodles|50|veg-noodles|V
肉醬乾麵|Meat Sauce Dry Noodles|50
''')
block('xiang-ling',16,'soup','wonton-soup','''
鮮蝦大餛飩湯（5顆）|Large Shrimp Wonton Soup (5 pieces)|95
鮮肉大餛飩湯（5顆）|Large Pork Wonton Soup (5 pieces)|75
貢丸湯|Pork Ball Soup|40|ball-soup
淡水魚丸湯|Tamsui Fish Ball Soup|40|ball-soup
''')
for zh,en,price,macro,note in [
 ('紅燒牛肉麵+青菜','Braised Beef Noodles + Vegetables',150,(35,81,27),'200g noodles + 100g beef + broth + 100g vegetables'),
 ('紅油抄手麵+貢丸湯','Chili Oil Wonton Noodles + Pork Ball Soup',105,(32,97,25),'200g noodles + 5 wontons + 4 pork balls + soup'),
 ('紅油抄手麵+魚丸湯','Chili Oil Wonton Noodles + Fish Ball Soup',105,(32,97,25),'200g noodles + 5 wontons + 4 fish balls + soup'),
 ('滷肉飯+青菜+貢丸湯','Braised Pork Rice + Vegetables + Pork Ball Soup',99,(27,103,32),'250g rice + 60g braised pork + 100g vegetables + ball soup'),
 ('滷肉飯+豆干+貢丸湯','Braised Pork Rice + Dried Tofu + Pork Ball Soup',99,(35,100,36),'250g rice + 60g braised pork + 50g tofu + ball soup'),
 ('鮮肉大餛飩麵+唐揚雞','Large Pork Wonton Noodles + Karaage Chicken',110,(47,101,38),'wonton noodles + 120g fried chicken'),
 ('鮮肉大餛飩麵+魚柳條','Large Pork Wonton Noodles + Fish Strips',110,(43,101,34),'wonton noodles + 100g fried fish strips'),
 ('餛飩湯（5顆）+乾麵','Wonton Soup (5 pieces) + Dry Noodles',119,(25,100,26),'5 pork wontons + 200g dry noodles + broth'),
 ('鮮肉大餛飩湯（5顆）+滷肉飯','Large Pork Wonton Soup (5 pieces) + Braised Pork Rice',105,(32,115,30),'5 pork wontons + 250g rice + 60g braised pork')]:
 add('xiang-ling',16,zh,en,price,'noodles','combo',combo=True,macros=macro,note='method adjustment: '+note+'. Set choices are printed; no implied soup choice in set 3.')
block('xiang-ling',14,'rice','rice','''
香酥香雞排炒飯|Crispy Chicken Cutlet Fried Rice|130|cutlet-rice
醬燒雞腿炒飯|Soy-Braised Chicken Leg Fried Rice|110|cutlet-rice
日式豬排炒飯|Japanese Pork Cutlet Fried Rice|100|cutlet-rice
唐揚雞炒飯|Karaage Chicken Fried Rice|100|cutlet-rice
蛋炒飯|Egg Fried Rice|70|veg-rice|V
日式燒牛拼唐揚雞丼飯|Japanese Grilled Beef and Karaage Chicken Rice Bowl|135|cutlet-rice
日式海陸雙拼丼飯（魚排+燒豬）|Japanese Surf and Turf Rice Bowl (Fish Cutlet + Grilled Pork)|120|cutlet-rice
醬燒雞腿丼飯|Soy-Braised Chicken Leg Rice Bowl|110
日式豬排丼飯|Japanese Pork Cutlet Rice Bowl|100|cutlet-rice
唐揚雞丼飯|Karaage Chicken Rice Bowl|95|cutlet-rice
燒牛丼飯|Grilled Beef Rice Bowl|100
日式燒豚丼飯|Japanese Grilled Pork Rice Bowl|90
''')

# Rong Cheng Wu: text-only board; no dish photo is assigned.
block('rong-cheng',18,'dumplings','wonton','''
紅油抄手|Chili Oil Wontons|65
白油抄手|White Oil Wontons|65
原湯抄手|Original Broth Wontons|65
酸辣抄手|Hot and Sour Wontons|70
麻辣抄手|Spicy Wontons|70
''')
add('rong-cheng',18,'銀魚莧菜抄手湯','Silverfish and Amaranth Wonton Soup',120,'wonton-soup','soup')
block('rong-cheng',18,'soup','soup','''
豆腐蛋花湯|Tofu and Egg Drop Soup|40||V
貢丸湯|Pork Ball Soup|50|ball-soup
玉米湯|Corn Soup|50||V
酸辣湯|Hot and Sour Soup|50
''')
add('rong-cheng',18,'涼拌小菜','Cold Side Dish',40,'veg-side','snack',confidence='low',note='Unspecified daily side; ingredients need checking.')
block('rong-cheng',18,'noodles','noodles','''
麻醬麵|Sesame Sauce Noodles|60|veg-noodles|V
炸醬麵|Meat Sauce Noodles|65
雙醬麵|Double Sauce Noodles|70
麻醬雞絲麵|Sesame Chicken Noodles|70
酸辣炸醬麵|Hot and Sour Meat Sauce Noodles|70
麻辣雞絲麵|Spicy Chicken Noodles|75
雞絲湯麵|Shredded Chicken Soup Noodles|70
紅油抄手麵|Chili Oil Wonton Noodles|95|wonton-noodles
京醬豬肉麵|Beijing Sauce Pork Noodles|85
黑胡椒牛肉麵|Black Pepper Beef Noodles|95
打滷麵|Thick Gravy Noodles|90
''')

# Lian Hao buffet: only mains have prices; sides/plate posters have none.
block('lian-hao',17,'snack','chicken-side','''
三杯雞腿肉100g+-|Three Cup Chicken (Chicken Thigh)|35
咖哩雞腿肉100g+-|Curry Chicken Thigh|35
麻油雞腿肉100g+-|Sesame Oil Chicken Thigh|35
宮保雞丁100g+-|Kung Pao Chicken|35
豆豉雞丁100g+-|Black Bean Chicken|35
辣子雞丁100g+-|Chili Chicken|35
香滷棒棒腿|Braised Chicken Drumstick|35
酥炸棒棒腿|Deep-Fried Chicken Drumstick|35|fried-chicken-side
香烤大雞腿|Roasted Chicken Leg|60
酥炸大雞腿|Deep-Fried Chicken Leg|60|fried-chicken-side
卡拉雞腿排|Karaage Chicken Cutlet|45|fried-chicken-side
紐奧良雞腿排|New Orleans Chicken Thigh Cutlet|45
阿里山烤雞腿|Alishan Grilled Chicken Leg|35
無骨香雞排|Boneless Fried Chicken Cutlet|35|fried-chicken-side
菲力雞排|Chicken Fillet Cutlet|35|fried-chicken-side
''')
block('lian-hao',17,'snack','pork-side','''
香滷控肉100g+-|Braised Pork Belly|45
炒豬肉條100g+-|Stir-Fried Pork Strips|45
酥炸糖醋里豬100g+-|Sweet and Sour Pork (Deep-Fried)|45
香炒培根100g+-|Stir-Fried Bacon|45
豬耳朵100g+-|Sliced Pork Ear|45
''')
add('lian-hao',17,'獅子頭／粒','Braised Pork Meatball',10,'meat-unit','snack',note='Price per meatball; assume 30g.',macros=(4,2,5))
add('lian-hao',17,'香腸3片','Taiwanese Sausage',15,'meat-unit','snack',note='Three slices, assume 25g total.',macros=(3,2,6))
block('lian-hao',17,'snack','fish-side','''
清蒸水晶魚|Steamed Glass Fish|50
酥炸水晶魚|Deep-Fried Glass Fish|50|fried-fish-side
炸魚片|Fried Fish Fillet|50|fried-fish-side
烤圓鱈|Fried Fish Fillet|50|||Printed English Fried Fish Fillet differs from Chinese grilled sablefish.
烤鮭魚|Grilled Salmon|50
蒲燒鯛魚|Teriyaki Tilapia|50
酥炸土魠魚|Deep-Fried Spanish Mackerel|50|fried-fish-side
''')
add('lian-hao',17,'酥炸柳葉魚／隻','Deep-Fried Capelin',10,'fishcake-unit','snack',note='Price per fish, assume 20g.',macros=(3,2,2))

# Ginzeng: regular prices above the November promotions are used.
for photo,cat,pr,text in [(23,'rice','fried-rice','''
雞肉炒飯|Chicken Fried Rice|135|119
牛肉炒飯|Beef Fried Rice|150|135
蝦仁炒飯|Prawn Fried Rice|180|160
叉燒炒飯|Char Siu Fried Rice|145|125
新加坡炒飯|Singapore Fried Rice|175|159
揚州炒飯|Yung Chow Fried Rice|175|160
好運炒飯（雞肉+鳳梨+菜）|Chicken + Pineapple Fried Rice|150|130
素食炒飯|Vegetarian Fried Rice|135|115
'''),(25,'noodles','fried-noodles','''
雞肉炒麵|Chicken Fried Noodles|139|119
牛肉炒麵|Beef Fried Noodles|155|135
蝦仁炒麵|Prawn Fried Noodles|188|168
綜合炒麵（雞+牛+蝦）|Combination Fried Noodles|180|160
新加坡炒麵|Singapore Fried Noodles|179|159
泰式炒河粉（雞）（小辣）|Pad Thai Noodles (Chicken) Mild Spicy|175|155
泰式炒河粉（蝦）（小辣）|Pad Thai Noodles (Prawn) Mild Spicy|188|168
公仔麵（雞肉+菜）|Instant Noodles (Chicken + Vegetables)|155|135
''')]:
 for line in text.strip().splitlines():
  zh,en,price,promo=line.split('|')
  add('ginzeng',photo,zh,en,int(price),'veg-rice' if zh=='素食炒飯' else pr,cat,zh=='素食炒飯',note='Regular price retained; November promotional price TWD '+promo+'.')
for code,price,mains,sides in [('A',119,1,2),('B',129,2,2),('C',149,2,4)]:
 for upgraded in [False,True]:
  # Configurable bundles are menu products, not an invented Cartesian list of changing sides.
  add('ginzeng',19,code+'餐'+('（升級套餐）' if upgraded else ''),'BOX '+code+(' Combo' if upgraded else ''),price+(39 if upgraded else 0),'rice','combo',combo=True,confidence='low',macros=(25+(8 if code=='C' else 0),95+(35 if mains==2 else 0)+(50 if upgraded else 0),25+(10 if code=='C' else 0)+(4 if upgraded else 0)),note=f'Choose {mains} main(s) + {sides} side dishes. Main choices: white rice, purple rice, fried rice, fried noodles, fries. Side choices: cabbage, curry chicken, salt & pepper chicken, fried items, changing daily specials. Estimate assumes rice/noodles + chicken/vegetables; portions unknown.'+(' Combo +39 includes one bag prawn crackers and one drink: Coke, Coke Zero, Sprite, Fanta, sugar-free sparkling lime water or lemon tea. method adjustment includes 20g crackers + 500ml sweet drink; choices alter nutrition.' if upgraded else ''))

# Cho Sen: M/L variants only where both prices are actually printed.
for zh,en in [('莊園特調鮮奶茶','Manor Fresh Milk Tea'),('琥珀烏龍鮮奶茶','Amber Oolong Fresh Milk Tea'),('馥郁四季鮮奶青','Dark Spring Fresh Milk Tea'),('陽光蕎麥鮮奶茶','Buckwheat Milk Tea')]:
 for size,price in [('M',65),('L',75)]:
  p,c,f,_=PROFILES['fresh-milk-tea']; scale=1
  add('chosen',36,zh+'（'+size+'）',en+' ('+size+')',price,'fresh-milk-tea','drink',True,macros=(p*scale,c*scale,f*scale),note='500ml full-sugar estimate for either size per SPEC; menu does not give cup volumes. Confirm M/L volume before import.')
for zh,en,price,pr in [
 ('莊園紅茶','Manor Black Tea',40,'tea'),('四季青茶','Four Seasons Spring Tea',40,'tea'),('琥珀烏龍','Amber Oolong Tea',40,'tea'),('陽光蕎麥','Buckwheat Tea',40,'tea'),
 ('丘森莊園奶茶','Chosen Manor Milk Tea',55,'milk-tea'),('丘森奶青','Chosen Spring Milk Tea',55,'milk-tea'),('丘森烏龍奶茶','Chosen Oolong Milk Tea',55,'milk-tea'),
 ('沁涼青檸柚','Cool Pomelo Lemonade Spring Tea',65,'fruit-tea'),('蘋果莊園紅','Apple Estate Black Tea',65,'fruit-tea'),('柚香覺醒青','Pomelo Revolution - Spring Tea',60,'fruit-tea'),('柚香覺醒紅','Pomelo Revolution - Black Tea',60,'fruit-tea'),
 ('奶蓋四季青','Milk Cap Four Seasons Spring Tea',70,'milk-cap'),('奶蓋馥郁烏','Milk Cap Oolong tea',70,'milk-cap'),('奶蓋莊園紅','Milk Cap Manor Black Tea',70,'milk-cap'),('奶蓋蕎麥茶','Milk Cap Buckwheat Tea',70,'milk-cap'),
 ('金Q莊園紅','Double Tapioca Manor Black Tea',60,'fruit-tea'),('金Q莊園奶茶','Double Tapioca Manor Milk Tea',75,'bubble-tea'),('莊園波霸奶茶','Manor Bubble Tea',65,'bubble-tea'),('粉粿奶茶','Tapioca Jelly Milk Tea',65,'bubble-tea'),
 ('梅香莊園紅','Chosen Plum Black Tea',45,'fruit-tea'),('梅香四季青','Chosen Plum Four Seasons Spring Tea',45,'fruit-tea'),('梅香烏龍茶','Chosen Plum Oolong Tea',45,'fruit-tea'),
 ('丘森冬瓜','Chosen Winter Melon Spirits',40,'tea'),('冬露莊園紅','Winter Melon Manor Black Tea',50,'tea'),('冬露四季青','Winter Melon Four Seasons Spring Tea',50,'tea'),('冬露烏龍茶','Winter Melon Oolong Tea',50,'tea'),('冬露蕎麥茶','Winter Melon Buckwheat Tea',50,'tea'),
 ('丘森檸檬紅','Chosen Lemon Black Tea',55,'fruit-tea'),('丘森檸檬青','Chosen Lemon Spring Tea',55,'fruit-tea'),('丘森檸檬烏','Chosen Lemon Oolong Tea',55,'fruit-tea'),('丘森檸檬冬','Chosen Lemon Gourd Spirits',55,'fruit-tea')]:
 p,c,f,_=PROFILES[pr]
 add('chosen',36,zh+'（L）',en+' (L)',price,pr,'drink',True,macros=(p,c,f),note='L has no stated volume; use SPEC 500ml full-sugar default. Confirm cup volume.')
# Signature panel: column position distinguishes the single L-only prices from M/L.
for zh,en,price,pr,size in [('重乳白玉璽','Heavy Milk Jade',95,'heavy-milk','L'),('堅果鮮奶綠','Nut Milk Mix',89,'nut-milk','M'),('堅果鮮奶綠','Nut Milk Mix',119,'nut-milk','L'),('丘森珍鮮Q','Chosen Tapioca Mix',65,'bubble-tea','M'),('特級堅果飲','Hakka Nut Mix',65,'nut-tea','M')]:
 p,c,f,_=PROFILES[pr]; scale=1
 add('chosen',36,zh+'（'+size+'）',en+' ('+size+')',price,pr,'drink',True,confidence='low',macros=(p*scale,c*scale,f*scale),note='Signature recipe is unspecified. Both M and L use SPEC 500ml default; actual volumes unknown. Size inferred from printed column alignment; verify. method adjustment: cup-size scale '+str(scale)+'.')
for zh,en,price,pr in [('薑香黑糖','Hot Brown Sugar Ginger',55,'tea'),('薑香黑糖奶','Hot Brown Sugar Ginger Milk',65,'fresh-milk-tea'),('薑香檸檬','Brown Sugar Ginger Lemonade',60,'fruit-tea')]:
 add('chosen',36,zh+'（熱飲M）',en+' (Hot M)',price,pr,'drink',True,note='Hot only; M assumed 500ml; full sugar.')
block('chosen',36,'addon','topping','''
波霸珍珠|Pearl Tapioca|10||V
粉粿|Tapioca Jelly|10||V
仙草凍|Herb Jelly|15||V
奶蓋|Chosen Milk Cap|35|milk-cap|V|Topping alone about 50g; not an entire tea.
梅粉|Plum Fragrance|5||V|Assume 5g sweet plum powder, not a full fruit portion.
''',confidence='low')
# Non-food is documented, never assigned calories.

# Fan Bing Bing: dessert numbers are distinct printed products, not synthetic mixes.
block('fan-bing-bing',34,'dessert','dessert','''
豆花1號（紅豆+珍珠）|Douhua No. 1 (Red Bean + Pearls)|55||V
豆花2號（紅豆+花生）|Douhua No. 2 (Red Bean + Peanuts)|55||V
豆花3號（珍珠+芋圓）|Douhua No. 3 (Pearls + Taro Balls)|55||V
豆花4號（珍珠+芋頭）|Douhua No. 4 (Pearls + Yam)|55||V
豆花5號（綠豆+薏仁）|Douhua No. 5 (Mung Bean + Job's Tears)|55||V
豆花6號（花生+芋圓）|Douhua No. 6 (Peanuts + Taro Balls)|55||V
自選綜合豆花（三種料）|Custom Douhua (3 Toppings)|65||V|Choices unspecified; estimate a typical bean and tapioca mix.
三色水果布丁豆花|Three Colours Fruits Pudding Douhua|55|pudding|V
巧克力水果布丁豆花|Chocolate Fruits Pudding Douhua|55|pudding|V
雞蛋水果布丁豆花|Egg Flavour Fruits Pudding Douhua|55|pudding|V
牛奶水果布丁豆花|Milk Flavour Fruits Pudding Douhua|55|pudding|V
''')
block('fan-bing-bing',34,'dessert','ice','''
綠豆牛奶冰|Mung Bean Milk Ice|55||V
紅豆牛奶冰|Red Bean Milk Ice|60||V
西瓜牛奶冰|Watermelon Milk Ice|65||V
草莓牛奶冰|Strawberry Milk Ice|50||V
布丁牛奶冰|Pudding Milk Ice|55||V
紅豆花生牛奶冰|Red Bean Peanut Milk Ice|70||V
紅豆芋頭牛奶冰|Red Bean Yam Milk Ice|70||V
桑葚冰|Mulberry Ice|45||V
烏梅冰|Smoked Plum Ice|45||V
鳳梨冰|Pineapple Ice|45||V
百香果冰|Passion Fruit Ice|45||V
桑葚牛奶冰|Mulberry Milk Ice|55||V
烏梅牛奶冰|Smoked Plum Milk Ice|55||V
百香果牛奶冰|Passion Fruit Milk Ice|55||V
''')
block('fan-bing-bing',34,'dessert','bean-soup','''
綠豆湯|Mung Bean Soup|45||V
綠豆湯+薏仁|Mung Bean Soup with Job's Tears|50||V
桂圓湯圓|Longan Glutinous Rice Balls|55||V
桂圓芋圓|Longan Taro Balls|55||V
桂圓芋圓+湯圓|Longan Taro Balls + Glutinous Rice Balls|60||V
紅豆+湯圓|Red Bean + Glutinous Rice Balls|55||V
紅豆+芋圓|Red Bean + Taro Balls|55||V
紅豆+珍珠|Red Bean + Pearls|55||V
紅豆+花生|Red Bean + Peanuts|55||V
紅豆+薏仁|Red Bean + Job's Tears|55||V
紅豆+芋頭|Red Bean + Yam|55||V
''')
block('fan-bing-bing',34,'dessert','jelly','''
仙草1號（珍珠+芋頭+芋圓）|Grass Jelly No. 1 (Pearls + Yam + Taro Balls)|55||V
仙草2號（珍珠+花生+薏仁）|Grass Jelly No. 2 (Pearls + Peanuts + Job's Tears)|55||V
仙草3號（綠豆+薏仁+芋圓）|Grass Jelly No. 3 (Mung Bean + Job's Tears + Taro Balls)|55||V
仙草4號（綠豆+芋圓+芋頭）|Grass Jelly No. 4 (Mung Bean + Taro Balls + Yam)|55||V
仙草5號（紅豆+芋頭+芋圓）|Grass Jelly No. 5 (Red Bean + Yam + Taro Balls)|55||V
仙草6號（紅豆+花生+薏仁）|Grass Jelly No. 6 (Red Bean + Peanuts + Job's Tears)|55||V
自選綜合仙草（四種料）|Custom Grass Jelly (4 Toppings)|65||V|Choices unspecified; typical bean and tapioca mixture estimated.
''')
for zh,en,price,pr in [('芋頭','Yam',10,'topping'),('硬花生','Crunchy Peanuts',10,'nut-topping'),('軟花生','Soft Peanuts',10,'nut-topping'),('煉乳','Condensed Milk',10,'condensed'),('紅豆','Red Beans',10,'topping'),('布丁','Pudding',15,'pudding'),('芋圓','Taro Balls',5,'topping'),('湯圓','Glutinous Rice Balls',5,'topping'),('珍珠','Pearls',5,'topping'),('粉條','Tapioca Strips',5,'topping'),('粉粿','Tapioca Jelly',5,'topping'),('愛玉','Aiyu Jelly',5,'topping'),('軟糖','Gummy Candy',5,'topping'),('仙草','Grass Jelly',5,'topping'),('綠豆','Mung Beans',5,'topping'),('薏仁',"Job's Tears",5,'topping'),('蒟蒻','Konjac Jelly',5,'topping'),('蜜餞','Preserved Fruit',5,'topping'),('QQ圓','QQ Balls',5,'topping'),('荔枝椰果','Lychee Coconut Jelly',5,'topping'),('巧克力米','Chocolate Sprinkles',5,'topping')]:
 add('fan-bing-bing',34,zh+'（加料）',en+' Add-on',price,pr,'addon',True,confidence='low',note='Add-on alone; scoop size unspecified. Pudding estimated as 80g.' if pr=='pudding' else 'Add-on alone; scoop size unspecified.',macros=(2,15,3) if pr=='pudding' else None)

# A Hua: per-piece/small basket prices, not complete meals or per-100g portions.
SHOPS['a-hua']=('A華加湯滷味','A Hua Soup-Braised Food','Taiwanese')
block('a-hua',6,'addon','fishcake-unit','''
麻吉燒|Fried mochi nugget|10||V
芋頭貢丸|Taro ball|10|||Processed meatball; not presumed vegetarian from the taro ingredient.
龍蝦沙拉|Lobster salad|10
起士球|Cheese ball|10|tofu-unit|V
魚包蛋|Fish ball|10
鱈魚湯包|Soup dumpling|10
麻辣湯包|Spicy soup dumpling|10
泡菜湯包|Kimchi soup packets|10
咖哩湯包|Curry soup packets|10
芥末湯包|Mustard Soup Dumplings|10
小豆干|Small dried bean|5|tofu-unit|V
凍豆腐|Frozen tofu|5|tofu-unit|V
蛋餃|Egg dumpling|5
鑫鑫腸|Mini sausage|5|meat-unit
魚餃|Fish dumpling|5
北海翅|Hokkai crab tempura|5
小貢丸|Meat ball|5|meat-unit
三角豆腐|Triangular tofu|5|tofu-unit|V
蟹肉棒|Crab stick|5
魚豆腐|Fish tofu|5
雞胗|Chicken gizzard|5|meat-unit
蒟蒻條|Konnyaku|5|veg-unit|V
年糕|Korean rice cake|5|topping|V
鳥蛋|Bird egg|5|egg|V|One quail egg, estimated 9g rather than a chicken egg.
水晶餃|Pyramid dumpling|5
櫻花蝦卵|Sergestid Shrimp|5
''',confidence='low')
block('a-hua',6,'addon','veg-unit','''
大陸妹|Fushan lettuce|20||V
高麗菜|Cabbage|20||V
大白菜|Chinese cabbage|20||V
青椒|Green pepper|20||V
小黃瓜|Small cucumber|20||V
大黃瓜|Big cucumber|15||V
豆芽菜|Bean sprouts|15||V
絲瓜|Loofah|15||V
水蓮|White water|15||V
''',confidence='low')
block('a-hua',31,'addon','fishcake-unit','''
油豆皮|Fried bean curd|20|tofu-side|V
百頁豆腐|Hundred layered beancurd|15|tofu-side|V
蘭花干|Dried orchid|15|tofu-side|V
黑輪|Oden|10
鱈魚板|Processed squid fishcakes|15
竹輪|Chikuwa|15
蝦片|Processed fishcakes|15
豬血糕|Pig blood gao|10
芋頭簽|Taro cake strip|15||V
甜不辣|Tempura|5
大黑豆干|Big dried bean|20|tofu-side|V
米腸|Rice sausage|20|noodle-addon|V
素雞|Vegetarian chicken(tofu)|20|tofu-side|V
滷豬皮|Braised pig skin|15|pork-side
滷蘿蔔|White turnip|15|veg-unit|V
海帶|Kelp seaweed|10|veg-unit|V
花椰菜|Cauliflower|15|veg-unit|V
木耳|Black fungus|15|mushroom-unit|V
玉米筍|Baby corn|15|veg-unit|V
鴻禧菇|Hongxi mushroom|10|mushroom-unit|V
秀珍菇|Oyster mushroom|10|mushroom-unit|V
杏鮑菇|King oyster mushroom|10|mushroom-unit|V
金針菇|Enoki mushroom|10|mushroom-unit|V
香菇|Mushroom|10|mushroom-unit|V
洋蔥|Onion|10|veg-unit|V
雞肉片|Chicken slices|35|chicken-side
豬肉片|Pork slices|25|pork-side
藥膳鴨血|Duck blood|15|meat-unit
''',confidence='low')
block('a-hua',35,'addon','noodle-addon','''
韓國Q拉麵|Korean ramen|30|instant-addon|V
鍋燒關廟麵|Shaved Noodles|20||V
鍋燒意麵|Pot Burn noodles|20|instant-addon|V
寬冬粉|Guannmian noodles|20||V
蔬菜麵|Vegetable noodles|20||V
關廟麵|Guannmian noodles|20||V
烏龍麵|Udon noodles|20||V
雞絲麵|Capellini noodles|20|instant-addon|V|Chinese denotes a fried noodle type, not chicken meat; verify noodle ingredients.
蒸煮麵|Steam noodles|20||V
王子麵|Prince noodles|15|instant-addon|V
細冬粉|Guannmian noodles|15||V
''',confidence='low')

# Four Seas: half-dollar items use human-approved two-piece portions.
for zh,en,price,veg,fried in [('招牌鍋貼','Cabbage Fried Dumplings',7,False,True),('韭菜鍋貼','Chinese Chive Fried Dumplings',15,False,True),('韓式辣味鍋貼','Pork with Korean Spicy Sauce Fried Dumplings',15,False,True),('玉米鍋貼','Pork and Corn Fried Dumplings',15,False,True),('高麗菜水餃','Cabbage Boiled Dumplings',15,False,False),('韭菜水餃','Chinese Chive Boiled Dumplings',15,False,False),('玉米水餃','Pork and Corn Boiled Dumplings',15,False,False),('韓式辣味水餃','Pork with Korean Spicy Sauce Boiled Dumplings',15,False,False),('時蔬水餃','Vegetable Dumplings',8,True,False),('蝦肉水餃','Shrimp and meat dumplings',11,False,False)]:
 SHOPS.setdefault('four-seas',('四海遊龍','Four Seas Dragon','Taiwanese'))
 count=2 if price==15 else 1
 add('four-seas',24,zh+f'（{count}個）',en+f' ({count} '+('pieces)' if count==2 else 'piece)'),price,'wonton','dumplings',veg,confidence='high',macros=(2*count,5*count,(2.5 if fried else 1.5)*count),note=('Printed TWD 7.5 each; represented as 2 pieces for TWD 15 with explicit user approval. ' if count==2 else 'Printed unit price; one piece. ')+'method adjustment: approximately 25g per dumpling with wrapper and pork/vegetable filling; pan frying adds oil.')
block('four-seas',22,'noodles','noodles','''
牛汁乾麵|Beef Juicy noodles(no meat)|55|broth-noodles
牛肉醬拌麵|Noodle with Ground Beef|75
牛肉乾拌麵|Beef Noodle (no soup)|110|beef-noodles
''')
for zh,en,price,pr in [('牛肉湯','Beef Noodle Soup',80,'broth-noodles'),('牛肉','Beef Noodle Soup',120,'beef-noodles')]:
 for base,be in [('麵','Noodles'),('冬粉','Mung Bean Noodles')]:
  p,c,f,_=PROFILES[pr]
  add('four-seas',22,zh+base,en+' ('+be+')',price,pr,'noodles',macros=(p if base=='麵' else max(1,p-6),c,f),note='Printed noodle/glass-noodle alternatives share the price; TWD 80 is broth without beef meat, TWD 120 includes beef. method adjustment: glass noodles omit wheat protein.')
add('four-seas',22,'鮮肉大抄手','Big Wonton with Fresh Meat',75,'wonton','dumplings')
for zh,en,price,count in [('玉米湯餃','Cream of Corn Soup with Dumplings',90,6),('酸辣湯餃','Hot and Sour Soup with Dumplings',90,6),('牛肉湯餃','Beef Soup with Dumplings',100,7)]:
 add('four-seas',22,zh+f'（{count}顆）',en+f' ({count} pieces)',price,'wonton-soup','dumplings',macros=(2*count+6,5*count+15,1.5*count+5),note=f'method adjustment: {count} pork dumplings + 300ml named soup.')
block('four-seas',22,'soup','soup','''
魚丸湯|Fish-meat Ball Soup|35|ball-soup
貢丸湯|Pork Ball Soup|35|ball-soup
酸辣湯|Hot and Sour Soup|35
玉米濃湯|Cream of Corn Soup|35||V
鮮肉餛飩湯|Fresh Meat Wonton Soup|60|wonton-soup
''')
for zh,en,price,pr in [('豆漿','Soybean Milk',20,'soy'),('紅茶','Black Tea',20,'tea'),('紅茶豆漿','Black Tea with Soybean Milk',20,'soy-tea'),('杏仁豆漿','Almond Soybean Milk',25,'soy'),('古早味黑糖冬瓜茶','Ancient brown sugar and winter melon tea',25,'tea')]:
 for unsweet in ([False,True] if zh=='豆漿' else [False]):
  add('four-seas',22,zh+('（無糖）' if unsweet else '（有糖）' if zh=='豆漿' else ''),en+(' (No Sugar)' if unsweet else ' (Sugar)' if zh=='豆漿' else ''),price,'soy-zero' if unsweet else pr,'drink',True,confidence='high',note='500ml assumed; full sugar unless explicitly unsweetened. Soy milk marked non-GMO.')
block('four-seas',24,'noodles','noodles','''
川味椒麻拌麵|Sichuan flavor pepper hemp noodles|55|veg-noodles|V
肉燥拌麵|Noodles with Ground Pork|55
酢醬麵|Sour sauce noodles|70
酸辣麵|Hot and Sour Soup with Noodles|75
鮮肉餛飩麵|Fresh Meat Wonton Noodles|80|wonton-noodles
''')
block('four-seas',24,'soup','chicken-soup','''
香菇雞腿湯|Mushroom Chicken Thigh soup|90
元氣蒜頭雞腿湯|Vitality Garlic Chicken Leg Soup|110
''')
for zh,en in [('剝皮辣椒','Peeled Chili'),('麻油','Sesame Oil'),('香菇','Mushroom')]:
 for base,be in [('麵','Noodles'),('冬粉','Mung Bean Noodles')]:
  add('four-seas',24,zh+'雞腿'+base,en+' Chicken Thigh '+be,110,'noodles','noodles',macros=(36 if base=='麵' else 30,78,21),note='200g noodles + 150g chicken leg edible portion + broth; noodle/glass-noodle alternatives explicitly listed.')

# The kelp hotpot explicitly offers a vegetarian substitution.
for starch,se,delta in [('白飯','Rice',(6,70,1)),('王子麵','Instant Noodles',(7,50,13)),('寬粉','Wide Glass Noodles',(0,45,0))]:
 for is_set in [False,True]:
  p,c,f=delta
  add('han-zhan',2,'昆布豆腐鍋（素食、'+starch+('、套餐' if is_set else '、單點')+'）','Kelp Tofu Hot Pot (Vegetarian, '+se+', '+('Set' if is_set else 'Single')+')',110+10*is_set,'pot','combo' if is_set else 'soup',True,is_set,confidence='low',macros=(20+p+is_set,30+c+4*is_set,15+f+2*is_set),note='Explicit 可換素食 option. method adjustment: 150g tofu + vegetables + kelp broth + selected starch'+(' + vegetarian side' if is_set else '')+'. Confirm noodles and all hotpot pieces are vegetarian.')

# A/B upgrades make complete breakfast sets as well as the separately priced modifiers.
for base in list(rows):
 if base['store_name_english']!='Sandwich Express' or base['is_combo']=='TRUE':
  continue
 if base['category'] not in {'burger','toast','sandwich','noodles'} and not base['ChineseName'].endswith('蛋餅'):
  continue
 p,c,f=(float(base[k]) for k in ['protein','carbs','fat'])
 for code,price,delta in [('A',35,(2,51,8)),('B',45,(12,50,14))]:
  dp,dc,df=delta
  add('sandwich-express',10,base['ChineseName']+'（'+code+'套餐）',base['EnglishName']+' Set '+code,int(base['price'])+price,'toast','combo',base['is_vegetarian']=='TRUE' and code=='A',True,confidence=base['nutrition_confidence'],macros=(p+dp,c+dc,f+df),note='method adjustment: base item ('+base['notes'].split('method: ',1)[1]+') + '+('1 hash brown + 500ml black tea' if code=='A' else '4 chicken nuggets + 500ml black tea')+'. Base price from '+base['source_photo']+'; upgrade board in source_photo; full-sugar tea. Drink changes and other modifiers remain separately priced add-ons.')

# Refine named buffet cuts and plain syrup desserts instead of treating every cut alike.
for r in rows:
 zh=r['ChineseName']
 macro=None
 if r['store_name_english']=='Lian Hao':
  special={
   '香滷控肉100g+-':((12,4,40),'100g cooked braised pork belly'),
   '炒豬肉條100g+-':((24,5,14),'100g stir-fried lean pork strips with sauce'),
   '酥炸糖醋里豬100g+-':((17,23,20),'100g breaded sweet and sour pork with glaze'),
   '香炒培根100g+-':((20,2,45),'100g stir-fried bacon'),
   '豬耳朵100g+-':((20,2,14),'100g cooked sliced pork ear'),
   '香烤大雞腿':((30,4,20),'150g roasted chicken leg edible portion'),
   '酥炸大雞腿':((30,15,25),'150g fried chicken leg edible portion'),
  }
  if zh in special: macro,method=special[zh]
 if r['store_name_english']=='Fan Bing Bing Handmade Desserts':
  if zh in {'桑葚冰','烏梅冰','鳳梨冰','百香果冰'}:
   macro,method=(0,65,0),'300g shaved ice + fruit syrup containing about 65g carbohydrate; no milk'
  elif zh in {'桂圓湯圓','桂圓芋圓','桂圓芋圓+湯圓'}:
   macro,method=(2,70,0),'300ml sweet longan soup + 80g rice/taro balls'
 if r['store_name_english']=='A Hua Soup-Braised Food':
  noodle={
   '王子麵':((4,27,9),'one 40g instant noodle cake'),
   '雞絲麵':((5,30,9),'one 50g fried thin noodle portion'),
   '鍋燒意麵':((6,35,12),'one 60g fried yi-mian portion'),
   '烏龍麵':((6,45,1),'200g cooked udon noodles'),
   '寬冬粉':((0,43,0),'50g dry wide glass noodles'),
   '細冬粉':((0,43,0),'50g dry thin glass noodles'),
  }
  if zh in noodle: macro,method=noodle[zh]
 if macro is not None:
  p,c,f=macro
  r.update(calories=round(4*p+4*c+9*f),protein=f'{p:.1f}',carbs=f'{c:.1f}',fat=f'{f:.1f}',notes='basis=estimate; method: '+method+'. Portion estimated; printed calories are not treated as official portion values.')

for r in rows:
 if r['store_name_english']=='A Hua Soup-Braised Food' and r['ChineseName']=='大陸妹':
  r['notes']+=' Second portion advertised at TWD 10; regular TWD 20 retained.'

# Portion-specific adjustments for toppings whose names do not describe a complete dish.
for r in rows:
 if r['store_name_english']=='Cho Sen' and r['ChineseName']=='奶蓋':
  macro=(1,5,12); method='50g milk foam topping alone'
 elif r['store_name_english']=='Cho Sen' and r['ChineseName']=='梅粉':
  macro=(0,4,0); method='5g sweet plum powder alone'
 elif r['store_name_english']=='A Hua Soup-Braised Food' and r['ChineseName']=='鳥蛋':
  macro=(1.2,0.1,1); method='one quail egg about 9g'
 elif r['store_name_english']=='A Hua Soup-Braised Food' and r['ChineseName']=='藥膳鴨血':
  macro=(7,1,1); method='80g duck blood in herbal broth'
 elif r['store_name_english']=='Cho Sen' and r['ChineseName']=='金Q莊園紅（L）':
  macro=(0,65,0); method='500ml full-sugar black tea + 60g tapioca pearls'
 else:
  continue
 p,c,f=macro
 r.update(calories=round(4*p+4*c+9*f),protein=f'{p:.1f}',carbs=f'{c:.1f}',fat=f'{f:.1f}',notes='basis=estimate; method: '+method+'. Portion assumed; confirm with vendor.')


def crop(photo, box, relative, kind, ids=()):
 source=Image.open(PHOTOS[photo-1])
 assert 0<=box[0]<box[2]<=source.width and 0<=box[1]<box[3]<=source.height
 out=source.crop(box).convert('RGB')
 if kind=='dish':
  assert min(out.size)>=160, (relative,out.size)
 destination=ROOT/relative
 destination.parent.mkdir(parents=True,exist_ok=True)
 out.save(destination,format='JPEG',quality=90)
 crops.append(dict(path=relative,kind=kind,source_photo=PHOTOS[photo-1].name,box=list(box),size=list(out.size),row_ids=list(ids),quality=90))
 return relative

# Shop images are handled by Antigravity and filled in by the lead.


def dish(shop,zh,photo,box,slug):
 matches=[r for r in rows if r['store_name']==SHOPS[shop][0] and r['ChineseName']==zh]
 assert len(matches)==1, (shop,zh,len(matches))
 r=matches[0]
 r['dish_image']=crop(photo,box,f'images/dishes/{shop}/{r["id"]}-{slug}.jpg','dish',[r['id']])

# Ginzeng's tight food-only photos are below 160px high; do not pad with labels.
# Photos are linked to precisely the labeled menu product, not similar variants.
dish('sandwich-express','手工漢堡肉漢堡',7,(110,465,366,712),'handmade-beef-burger')
dish('han-zhan','韓式嗶嗶飯（單點）',30,(85,478,399,703),'bibimbap')
dish('four-seas','牛汁乾麵',22,(53,277,282,471),'beef-broth-dry-noodles')
dish('four-seas','鮮肉大抄手',22,(338,275,580,468),'large-pork-wontons')
dish('four-seas','玉米濃湯',22,(641,254,856,453),'corn-soup')
dish('four-seas','川味椒麻拌麵',24,(667,343,953,535),'sichuan-pepper-noodles')
dish('four-seas','香菇雞腿湯',24,(989,343,1280,528),'mushroom-chicken-leg-soup')
dish('four-seas','招牌鍋貼（1個）',24,(0,341,307,532),'signature-potstickers')
dish('four-seas','高麗菜水餃（2個）',24,(342,335,644,534),'cabbage-dumplings')
# Unit-price rows show the menu serving photo, not an asserted photographed count.
for r in rows:
 if r['store_name_english']=='Four Seas Dragon' and r['dish_image'] and r['category']=='dumplings':
  r['notes']+=' Menu photo depicts multiple pieces; CSV portion is the stated 1 or 2 pieces.'
dish('xiang-ling','滷肉飯+青菜+貢丸湯',16,(610,382,883,590),'pork-rice-vegetables-ball-soup')
dish('xiang-ling','紅燒牛肉麵+青菜',16,(32,382,298,590),'beef-noodles-vegetables')
dish('xiang-ling','鮮肉大餛飩湯（5顆）+滷肉飯',16,(606,663,884,850),'wonton-soup-pork-rice')
dish('xiang-ling','餛飩湯（5顆）+乾麵',16,(327,657,598,854),'wonton-soup-dry-noodles')

with (ROOT/'menu.csv').open('w',encoding='utf-8',newline='') as stream:
 writer=csv.DictWriter(stream,fieldnames=HEADER)
 writer.writeheader(); writer.writerows(rows)
(ROOT/'work/crops.json').write_text(json.dumps(crops,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
roles={
 1:('sandwich-express','Overview; duplicate of close-up panels 7, 10, 32; shop sign visible'),
 2:('han-zhan','Five hotpots; protein/starch alternatives, single/set prices'),
 3:('lian-hao','Unlabeled full plate; no price, not a separate orderable item'),
 4:('lian-hao','Duplicate unlabeled full plate; no plate price'),
 5:('lian-hao','Unlabeled vegetarian-looking plate; no name or price'),
 6:('a-hua','Green/red basket hotpot items and vegetables'),
 7:('sandwich-express','Signature products, burgers, croissant upgrade'),
 8:('li-ze','Donburi, ramen broth choices, dry noodles and sides'),
 9:('yi-chuan-xiang','Dish photo panel; prices come from photo 12; small ambiguous/shared protein images not linked'),
 10:('sandwich-express','Egg pancakes, drinks, add-ons and set upgrades'),
 11:('lian-hao','Duplicate unlabeled purple-rice plate; no price'),
 12:('yi-chuan-xiang','Full priced menu; three covered names omitted'),
 13:('lian-hao','Duplicate of purple-rice plate in photo 11'),
 14:('xiang-ling','Twelve priced rice dishes; food-only thumbnails under 160px high'),
 15:('li-ze','Wide duplicate of photo 8; ordering screen too small for additional transcription'),
 16:('xiang-ling','Six set boards plus noodle and soup lists; alternatives expanded'),
 17:('lian-hao','Priced chicken, pork, fish mains; small shop heading visible'),
 18:('rong-cheng','Text menu; last noodle name partly unclear, price 110 visible'),
 19:('ginzeng','BOX A/B/C, +39 combo, choices; component images not standalone priced products'),
 20:('han-zhan','Overview duplicate of photos 2 and 30'),
 21:('four-seas','Overview duplicate of photos 22/24; shop sign visible'),
 22:('four-seas','Noodles, dumpling soups, soups, drinks and matching photos'),
 23:('ginzeng','Eight fried-rice dishes; regular and November promo prices; tight food-only images under 160px high'),
 24:('four-seas','Dumplings, noodles, chicken soups, noodle/glass-noodle choices'),
 25:('ginzeng','Eight fried-noodle dishes; regular and November promo prices; tight food-only images under 160px high'),
 26:('xiang-ling','Overview duplicate of photos 14/16; shop sign visible'),
 27:('yi-chuan-xiang','Overview duplicate of photos 9/12; shop sign visible'),
 28:('chosen','Drink menu duplicate of photo 36; best complete shop logo'),
 29:('lian-hao','Twenty-five side dishes with nutrition but no prices; no invented rows'),
 30:('han-zhan','Bibimbap, dumplings, rolls, noodles and sets; rice cake prices covered'),
 31:('a-hua','Tofu, braised items, mushrooms, meat portion prices'),
 32:('sandwich-express','Toast, grilled sandwiches, noodles, snacks and bread upgrades'),
 33:('a-hua','Overview duplicate; + noodle section also legible in photo 35; shop sign visible'),
 34:('fan-bing-bing','Full dessert and topping menu, shop sign; generic dessert images not mapped'),
 35:('a-hua','Counter board duplicate plus eleven noodle add-ons'),
 36:('chosen','Best readable drink and topping menu; non-food bag excluded'),
}
manifest=[]
for i,p in enumerate(PHOTOS,1):
 shop,role=roles[i]
 manifest.append(dict(number=i,filename=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),size=list(Image.open(p).size),shop=shop,reviewed=True,role=role))
(ROOT/'work/photos.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Rows:',len(rows))
print('Shops:',dict(Counter(r['store_name_english'] for r in rows)))
print('Crops:',dict(Counter(c['kind'] for c in crops)))
print('Low nutrition confidence:',sum(r['nutrition_confidence']=='low' for r in rows))
