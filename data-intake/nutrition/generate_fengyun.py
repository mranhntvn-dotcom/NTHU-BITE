import csv

# Load Fengyun.csv
with open('data-intake/fengyun/Fengyun.csv', mode='r', encoding='utf-8') as f:
    fy_rows = list(csv.DictReader(f))

assert len(fy_rows) == 286

# Estimates dictionary for rows needing full or partial estimation:
# id_str: (kcal, p, c, f, conf, method)
# For the 16 You Ji rows: kcal is official, we supply (p, c, f, conf, method)
# For all other estimated rows: (kcal, p, c, f, conf, method)

estimates = {}

# You Ji Fast Food (IDs 1-23)
# 16 official kcal:
estimates['1'] = (565, 35.0, 75.0, 14.0, "high", "official kcal (565); estimated macros: 250g rice + 100g pork tenderloin + veg")
estimates['2'] = (557, 38.0, 74.0, 12.0, "high", "official kcal (557); estimated macros: 250g rice + 120g soy chicken drumstick + veg")
estimates['3'] = (710, 32.0, 80.0, 29.0, "high", "official kcal (710); estimated macros: 250g rice + 120g chicken chop + salad mayo")
estimates['4'] = (820, 37.0, 86.0, 34.0, "high", "250g rice + 3 sides + 130g fried chicken thigh + sweet salad mayonnaise")
estimates['5'] = (770, 34.0, 88.0, 30.5, "high", "250g rice + 3 sides + 120g boneless fried chicken chop + salad mayonnaise")
estimates['6'] = (730, 32.0, 92.0, 26.0, "high", "official kcal (730); estimated macros: 250g rice + 120g sweet & sour chicken cutlet")
estimates['7'] = (730, 34.0, 84.0, 28.0, "high", "250g rice + 3 sides + 110g crispy fried chicken thigh pieces")
estimates['8'] = (701, 35.0, 82.0, 26.0, "high", "official kcal (701); estimated macros: 250g rice + 120g crispy fried chicken chop")
estimates['9'] = (710, 35.0, 83.0, 26.5, "high", "official kcal (710); estimated macros: 250g rice + 120g garlic boneless chicken chop")
estimates['10'] = (800, 38.0, 84.0, 34.5, "high", "official kcal (800); estimated macros: 250g rice + 130g garlic boneless chicken thigh")
estimates['11'] = (756, 36.0, 88.0, 29.0, "high", "official kcal (756); estimated macros: 250g rice + 120g soy sauce fried chicken chop")
estimates['12'] = (810, 38.0, 88.0, 32.5, "high", "250g rice + 3 sides + 130g fried chicken thigh + soy glaze")
estimates['13'] = (350, 22.0, 50.0, 7.0, "medium", "official kcal (350); estimated macros: small portion 180g rice + 80g scallion chicken")
estimates['14'] = (350, 20.0, 50.0, 8.0, "medium", "official kcal (350); estimated macros: small portion 180g rice + 80g scallion pork")
estimates['15'] = (580, 32.0, 78.0, 15.5, "high", "250g rice + 3 sides + 100g cumin scallion stir-fried chicken")
estimates['16'] = (600, 28.0, 78.0, 18.5, "high", "250g rice + 3 sides + 100g cumin scallion stir-fried pork")
estimates['17'] = (310, 20.0, 45.0, 5.5, "medium", "official kcal (310); estimated macros: small portion 160g rice + 2 cumin chicken skewers")
estimates['18'] = (490, 16.0, 76.0, 13.0, "high", "250g rice + 2 eggs scrambled with soy-dashi sauce + scallions")
estimates['19'] = (380, 22.0, 52.0, 9.0, "medium", "official kcal (380); estimated macros: small portion 180g rice + scrambled egg + diced chicken")
estimates['20'] = (380, 20.0, 52.0, 10.0, "medium", "official kcal (380); estimated macros: small portion 180g rice + scrambled egg + sliced pork")
estimates['21'] = (380, 21.0, 51.0, 10.0, "medium", "official kcal (380); estimated macros: small portion 180g rice + scrambled egg + chicken chop pieces")
estimates['22'] = (580, 30.0, 82.0, 14.5, "high", "official kcal (580); estimated macros: 250g rice + chicken slices + seasoned veg + gochujang")
estimates['23'] = (580, 28.0, 82.0, 15.5, "high", "official kcal (580); estimated macros: 250g rice + pork slices + seasoned veg + gochujang")

# Tong Shi Corner (IDs 24-42)
estimates['24'] = (510, 38.0, 66.0, 9.5, "high", "200g multigrain rice + 120g rosemary chicken breast + steamed veg + half egg")
estimates['25'] = (570, 39.0, 70.0, 15.0, "high", "200g multigrain rice + 120g chicken breast + roasted sesame sauce + veg")
estimates['26'] = (520, 38.0, 69.0, 9.5, "high", "200g multigrain rice + 120g chicken breast + light Japanese soy sauce + veg")
estimates['27'] = (515, 39.0, 67.0, 9.5, "high", "200g multigrain rice + 120g chicken breast + Korean kimchi + veg")
estimates['28'] = (550, 38.0, 66.0, 14.5, "high", "200g multigrain rice + 120g chicken breast + Sichuan mala chili sauce + veg")
estimates['29'] = (530, 38.0, 74.0, 9.5, "high", "200g multigrain rice + 120g chicken breast + sweet-tart Hakka kumquat sauce + veg")
estimates['30'] = (480, 20.0, 72.0, 12.5, "high", "200g multigrain rice + braised tofu + edamame + roasted sesame sauce + veg")
estimates['31'] = (430, 19.0, 71.0, 7.5, "high", "200g multigrain rice + braised tofu + edamame + light soy sauce + veg")
estimates['32'] = (440, 19.0, 75.0, 7.0, "high", "200g multigrain rice + braised tofu + edamame + Hakka kumquat sauce + veg")
estimates['33'] = (260, 26.0, 12.0, 12.0, "high", "180g low-calorie konjac noodles + 100g shredded chicken breast + sesame dressing")
estimates['34'] = (180, 25.0, 9.0, 4.5, "high", "180g low-calorie konjac noodles + 100g shredded chicken + kimchi + greens")
estimates['35'] = (230, 25.0, 8.0, 10.0, "high", "180g low-calorie konjac noodles + 100g shredded chicken + mala chili oil + greens")
estimates['36'] = (220, 12.0, 14.0, 12.5, "high", "180g low-calorie konjac noodles + tofu + edamame + sesame dressing + greens")
estimates['37'] = (140, 11.0, 13.0, 4.0, "high", "180g low-calorie konjac noodles + tofu + edamame + Japanese soy dressing")
estimates['38'] = (160, 11.0, 18.0, 4.0, "high", "180g low-calorie konjac noodles + tofu + edamame + kumquat dressing")
estimates['39'] = (240, 26.0, 14.0, 8.0, "high", "Mixed fresh salad greens + 100g chicken breast + half boiled egg + soy dressing")
estimates['40'] = (310, 27.0, 16.0, 15.0, "high", "Mixed fresh salad greens + 100g chicken breast + half boiled egg + sesame dressing")
estimates['41'] = (160, 10.0, 17.0, 5.0, "high", "Mixed salad greens + silken tofu cubes + edamame + Japanese soy dressing")
estimates['42'] = (230, 11.0, 19.0, 12.0, "high", "Mixed salad greens + silken tofu cubes + edamame + sesame dressing")

# Love Curry (IDs 43-61)
estimates['43'] = (530, 9.0, 96.0, 11.5, "high", "250g rice + 150g Japanese vegetable curry sauce (potatoes, carrots, onions)")
estimates['44'] = (680, 28.0, 97.0, 20.0, "high", "250g rice + 100g tender simmered chicken + curry sauce")
estimates['45'] = (670, 25.0, 97.0, 20.0, "high", "250g rice + 90g sliced marinated pork + curry sauce")
estimates['46'] = (690, 27.0, 97.0, 21.5, "high", "250g rice + 90g sliced marinated beef + curry sauce")
estimates['47'] = (780, 31.0, 106.0, 26.5, "high", "250g rice + 110g breaded fried pork loin + curry sauce")
estimates['48'] = (800, 33.0, 106.0, 27.5, "high", "250g rice + 120g crispy fried chicken cutlet + curry sauce")
estimates['49'] = (810, 30.0, 107.0, 28.5, "high", "250g rice + 120g crispy fried pork katsu + curry sauce")
estimates['50'] = (720, 24.0, 105.0, 22.5, "high", "250g rice + 100g breaded fried white fish fillet + curry sauce")
estimates['51'] = (660, 21.0, 99.0, 20.0, "high", "250g rice + 120g mapo tofu with minced pork + curry sauce")
estimates['52'] = (880, 38.0, 108.0, 32.5, "high", "250g rice + 60g fried fish + 80g fried chicken + curry sauce")
estimates['53'] = (920, 45.0, 102.0, 34.0, "high", "250g rice + pork slices + beef slices + chicken + curry sauce")
estimates['54'] = (770, 34.0, 98.0, 26.0, "high", "250g rice + tender chicken curry + tornado soft scrambled egg (2 eggs)")
estimates['55'] = (870, 37.0, 107.0, 32.5, "high", "250g rice + 110g fried pork loin + 2-egg omelet + curry sauce")
estimates['56'] = (970, 44.0, 109.0, 38.5, "high", "250g rice + fried fish + fried chicken + 2-egg omelet + curry sauce")
estimates['57'] = (820, 36.0, 92.0, 32.5, "high", "250g rice + 110g fried cutlet + simmered egg and onion donburi sauce")
estimates['58'] = (720, 30.0, 84.0, 28.5, "high", "250g rice + 90g gyudon sliced beef + onions + melted cheddar cheese slice")
estimates['59'] = (700, 28.0, 84.0, 27.5, "high", "250g rice + 90g butadon sliced pork + onions + melted cheddar cheese slice")
estimates['60'] = (680, 32.0, 83.0, 23.5, "high", "250g rice + 100g oyakodon chicken + egg + onions + melted cheese slice")
estimates['61'] = (580, 18.0, 84.0, 18.5, "high", "250g rice + spicy mapo tofu with minced pork + scallions")

# Zhen Yu Pin Congee & Noodle (IDs 134-156)
estimates['134'] = (320, 12.0, 51.0, 7.0, "high", "500ml rice congee + imitation crab meat + egg ribbon + sweet corn + light cream")
estimates['135'] = (360, 20.0, 47.0, 9.5, "high", "500ml rice congee + 70g tender sliced beef + egg + ginger")
estimates['136'] = (370, 22.0, 48.0, 9.5, "high", "500ml rice congee + mixed seafood (shrimp, squid) + lean pork + egg")
estimates['137'] = (340, 18.0, 48.0, 7.5, "high", "500ml rice congee + sliced abalone + seafood bits + egg")
estimates['138'] = (310, 19.0, 46.0, 5.0, "high", "500ml rice congee + 80g fresh white fish slices + ginger + scallions")
estimates['139'] = (380, 18.0, 50.0, 11.5, "high", "500ml rice congee + minced pork + squid + century egg + youtiao croutons")
estimates['140'] = (320, 20.0, 47.0, 5.5, "high", "500ml rice congee + peeled shrimp + squid + clams + fish slices")
estimates['141'] = (330, 21.0, 47.0, 6.0, "high", "500ml rice congee + sliced squid + 50g lean pork strips + egg")
estimates['142'] = (330, 21.0, 47.0, 6.0, "high", "500ml rice congee + peeled shrimp + 50g lean pork strips + egg")
estimates['143'] = (320, 20.0, 47.0, 5.5, "high", "500ml rice congee + whitebait fish + 50g lean pork strips + egg")
estimates['144'] = (350, 24.0, 47.0, 6.5, "high", "500ml rice congee + 60g fresh pork liver + lean pork + ginger")
estimates['145'] = (360, 18.0, 48.0, 10.0, "high", "500ml classic congee + 1 whole century egg (皮蛋) + lean pork strips")
estimates['146'] = (340, 16.0, 54.0, 6.0, "high", "500ml rice congee + sweet corn kernels + lean pork strips + egg")
estimates['147'] = (330, 17.0, 49.0, 6.0, "high", "500ml rice congee + sliced shiitake mushrooms + lean pork strips + egg")
estimates['148'] = (320, 17.0, 47.0, 6.0, "high", "500ml rice congee + mixed green vegetables + lean pork strips + egg")
estimates['149'] = (540, 25.0, 58.0, 22.5, "high", "60g fried yi-mian noodles + 70g beef slices + poached egg + fishcake + broth")
estimates['150'] = (490, 22.0, 58.0, 18.0, "high", "60g fried yi-mian noodles + shrimp + squid + clams + poached egg + broth")
estimates['151'] = (520, 23.0, 58.0, 21.0, "high", "60g fried yi-mian noodles + 70g pork slices + poached egg + fishcake + broth")
estimates['152'] = (520, 23.0, 60.0, 20.0, "high", "60g fried yi-mian noodles + pork slices + kimchi + egg + spicy broth")
estimates['153'] = (510, 26.0, 58.0, 18.5, "high", "60g fried yi-mian noodles + 60g pork liver + poached egg + greens + broth")
estimates['154'] = (670, 27.0, 76.0, 27.5, "medium", "200g yellow noodles stir-fried with beef slices + cabbage + shacha/garlic sauce avg")
estimates['155'] = (650, 25.0, 76.0, 26.5, "medium", "200g yellow noodles stir-fried with pork slices + cabbage + shacha/garlic sauce avg")
estimates['156'] = (620, 28.0, 76.0, 22.0, "medium", "200g yellow noodles stir-fried with pork liver + cabbage + shacha/garlic sauce avg")

# Miss Charcoal Grill (IDs 181-184)
estimates['181'] = (730, 48.0, 101.0, 13.5, "high", "250g rice + 3 bento sides + 140g charcoal grilled chicken tenders")
estimates['182'] = (860, 34.0, 101.0, 34.5, "high", "250g rice + 3 bento sides + 120g charcoal grilled pork belly strips")
estimates['183'] = (820, 30.0, 103.0, 30.5, "high", "250g rice + 3 bento sides + 2 grilled pork sausages (110g)")
estimates['184'] = (780, 38.0, 101.0, 23.5, "high", "250g rice + 3 bento sides + 120g grilled salted mackerel half fillet")

# Braised Ruyi Fang (IDs 186-215)
estimates['186'] = (690, 30.0, 82.0, 26.5, "high", "250g rice + 3 bento sides + 100g seared pork neck slices")
estimates['187'] = (670, 28.0, 83.0, 24.0, "high", "250g rice + 3 bento sides + 100g scallion braised sliced pork")
estimates['188'] = (710, 29.0, 82.0, 29.0, "high", "250g rice + 3 bento sides + 100g spicy Thai basil minced pork")
estimates['189'] = (700, 28.0, 84.0, 27.5, "high", "250g rice + 3 bento sides + 100g shacha onion stir-fried pork")
estimates['190'] = (680, 31.0, 83.0, 23.5, "high", "250g rice + 3 bento sides + 100g red yeast braised lean pork (紅糟赤肉)")
estimates['191'] = (650, 29.0, 82.0, 21.5, "high", "250g rice + 3 bento sides + 100g soy braised milkfish belly")
estimates['192'] = (680, 31.0, 81.0, 24.5, "high", "250g rice + 3 bento sides + 100g pan-sauteed salmon fillet")
estimates['193'] = (700, 31.0, 86.0, 24.5, "high", "250g rice + 3 bento sides + 100g salmon fillet with teriyaki glaze")
estimates['194'] = (690, 31.0, 82.0, 25.5, "high", "250g rice + 3 bento sides + 100g garlic butter grilled salmon fillet")
estimates['195'] = (830, 42.0, 83.0, 35.0, "high", "250g rice + 3 bento sides + trio combo (pork, chicken, roasted duck 140g)")
estimates['196'] = (740, 41.0, 82.0, 26.5, "high", "250g rice + 3 bento sides + 180g soy braised whole chicken leg")
estimates['197'] = (730, 40.0, 82.0, 25.5, "high", "250g rice + 3 bento sides + 180g poached chicken leg + ginger dip")
estimates['198'] = (810, 38.0, 91.0, 31.5, "high", "250g rice + 3 bento sides + 140g crispy chicken thigh + chili sauce")
estimates['199'] = (750, 42.0, 83.0, 26.0, "high", "250g rice + 3 bento sides + 180g oven-roasted chicken thigh")
estimates['200'] = (690, 34.0, 87.0, 21.5, "high", "250g rice + 3 bento sides + 120g tender chicken fillet in lemon glaze")
estimates['201'] = (720, 30.0, 94.0, 23.5, "high", "250g rice + 3 bento sides + 120g crispy chicken fillet in sweet & sour sauce")
estimates['202'] = (660, 32.0, 83.0, 21.0, "high", "250g rice + 3 bento sides + 110g onion stir-fried chicken dices")
estimates['203'] = (740, 37.0, 83.0, 27.5, "high", "250g rice + 3 bento sides + 130g spiced grilled chicken thigh")
estimates['204'] = (640, 38.0, 81.0, 18.0, "high", "250g rice + 3 bento sides + 120g tender chicken breast with scallion oil")
estimates['205'] = (810, 36.0, 96.0, 29.5, "high", "250g rice + 3 bento sides + 130g fried chicken chop + Thai sweet sour sauce")
estimates['206'] = (820, 37.0, 94.0, 31.0, "high", "250g rice + 3 bento sides + 140g large crispy breaded chicken cutlet")
estimates['207'] = (680, 28.0, 83.0, 24.5, "high", "250g rice + 3 bento sides + 90g scallion braised sliced beef")
estimates['208'] = (710, 28.0, 84.0, 28.0, "high", "250g rice + 3 bento sides + 90g shacha onion stir-fried beef")
estimates['209'] = (660, 26.0, 78.0, 26.5, "medium", "200g stir-fried noodles / flat rice noodles + 70g beef + greens + oil")
estimates['210'] = (450, 26.0, 64.0, 8.5, "medium", "200g noodles / flat rice noodles + 80g milkfish in clear broth")
estimates['211'] = (470, 25.0, 66.0, 10.5, "high", "200g flat rice noodles + 70g tender beef slices + Vietnamese spiced broth")
estimates['212'] = (460, 23.0, 66.0, 10.5, "high", "200g flat rice noodles + 70g sliced pork + savory spiced broth")
estimates['213'] = (530, 24.0, 57.0, 22.0, "high", "60g fried yi-mian noodles + 60g beef + poached egg + fishcake + broth")
estimates['214'] = (510, 22.0, 57.0, 21.0, "high", "60g fried yi-mian noodles + 60g pork + poached egg + fishcake + broth")
estimates['215'] = (440, 14.0, 56.0, 17.5, "high", "60g fried yi-mian noodles + 2 poached eggs + greens + broth")

# MN Tea Time & Tea Lounge (IDs 216-262)
estimates['216'] = (195, 0.0, 49.0, 0.0, "high", "500ml brewed black tea + standard sugar (~9.8%)")
estimates['217'] = (195, 0.0, 49.0, 0.0, "high", "500ml brewed jasmine green tea + standard sugar")
estimates['218'] = (195, 0.0, 49.0, 0.0, "high", "500ml brewed Paochong oolong tea + standard sugar")
estimates['219'] = (195, 0.0, 49.0, 0.0, "high", "500ml brewed Jin Xuan tea + standard sugar")
estimates['220'] = (195, 0.0, 49.0, 0.0, "high", "500ml brewed Tieguanyin oolong tea + standard sugar")
estimates['221'] = (195, 0.0, 49.0, 0.0, "high", "500ml dark roasted oolong tea + standard sugar")
estimates['222'] = (195, 0.0, 49.0, 0.0, "high", "500ml Four Seasons Spring tea + standard sugar")
estimates['223'] = (180, 0.0, 45.0, 0.0, "high", "500ml traditional sweetened winter melon tea")
estimates['224'] = (170, 0.0, 42.5, 0.0, "high", "500ml winter melon tea blended with herbal mesona tea")
estimates['225'] = (160, 0.0, 40.0, 0.0, "high", "500ml winter melon tea blended with Paochong oolong tea")
estimates['226'] = (190, 0.0, 47.5, 0.0, "high", "500ml winter melon tea with freshly squeezed lemon juice")
estimates['227'] = (220, 0.5, 54.0, 0.0, "high", "500ml winter melon lemon drink with 60g aiyu jelly and basil seeds")
estimates['228'] = (310, 3.0, 45.0, 12.5, "high", "500ml black tea topped with salted cream cheese milk foam layer (~60ml)")
estimates['229'] = (160, 0.0, 40.0, 0.0, "high", "500ml sweetened Taiwanese mesona herbal tea (仙草甘茶)")
estimates['230'] = (210, 0.0, 52.5, 0.0, "high", "500ml jasmine green tea with green plum syrup and preserved plum")
estimates['231'] = (200, 0.0, 50.0, 0.0, "high", "500ml jasmine green tea sweetened with 35g pure honey")
estimates['232'] = (210, 0.0, 52.5, 0.0, "high", "500ml water with fresh lemon juice and 40g pure honey")
estimates['233'] = (240, 0.5, 59.5, 0.0, "high", "500ml honey lemon drink with 50g diced aloe vera pulp")
estimates['234'] = (360, 1.0, 88.0, 0.5, "high", "500ml passion fruit green tea with boba pearls (40g) and coconut jelly (40g)")
estimates['235'] = (210, 1.0, 51.0, 0.0, "high", "500ml jasmine green tea with fresh orange juice")
estimates['236'] = (210, 1.0, 51.0, 0.0, "medium", "500ml green or black tea with pink grapefruit juice and pulp avg")
estimates['237'] = (220, 1.0, 53.5, 0.0, "medium", "500ml green or black tea with fresh passion fruit pulp avg")
estimates['238'] = (200, 0.0, 50.0, 0.0, "medium", "500ml green or black tea with freshly squeezed lemon juice avg")
estimates['239'] = (210, 0.5, 52.0, 0.0, "high", "500ml iced lemon water with 70g soft aiyu jelly")
estimates['240'] = (230, 1.0, 56.0, 0.0, "high", "500ml green tea with seasonal fresh fruit slices (orange, apple, passion fruit)")
estimates['241'] = (225, 1.0, 55.0, 0.0, "high", "500ml green tea with fresh orange and passion fruit juice")
estimates['242'] = (240, 2.5, 56.5, 0.0, "high", "500ml green tea with 2 bottles (200ml) of Yakult cultured milk")
estimates['243'] = (250, 2.5, 59.0, 0.0, "medium", "500ml Yakult with fruit juice (lemon / grapefruit / passion fruit avg)")
estimates['244'] = (230, 1.5, 55.0, 0.0, "medium", "500ml Calpis drink with fruit juice (passion fruit / orange / grapefruit avg)")
estimates['245'] = (210, 1.5, 50.0, 0.0, "high", "500ml jasmine green tea with Calpis fermented milk concentrate")
estimates['246'] = (260, 2.0, 62.5, 0.0, "high", "500ml Yakult grape juice drink with 50g aloe vera pulp")
estimates['247'] = (360, 2.0, 56.0, 13.5, "high", "500ml royal black milk tea made with non-dairy creamer and standard sugar")
estimates['248'] = (480, 2.5, 84.0, 14.0, "high", "500ml creamer milk tea with 70g brown sugar tapioca boba pearls")
estimates['249'] = (490, 2.5, 87.0, 14.0, "high", "500ml creamer milk tea with 40g boba pearls and 40g coconut jelly")
estimates['250'] = (540, 4.5, 94.0, 15.5, "high", "500ml creamer milk tea with 1 whole egg pudding (100g) and 40g boba pearls")
estimates['251'] = (410, 3.5, 68.0, 13.5, "high", "500ml chocolate flavored creamer milk tea with fixed sweetness")
estimates['252'] = (390, 4.0, 64.0, 12.5, "high", "500ml rich Dutch cocoa chocolate drink with fixed sweetness")
estimates['253'] = (210, 0.5, 51.5, 0.0, "high", "500ml fresh white sugarcane juice blended with Paochong tea")
estimates['254'] = (220, 0.5, 54.0, 0.0, "high", "500ml fresh white sugarcane juice with freshly squeezed lemon juice")
estimates['255'] = (230, 0.5, 56.5, 0.0, "high", "500ml fresh sugarcane juice with fresh passion fruit juice")
estimates['256'] = (225, 1.0, 54.5, 0.0, "high", "500ml fresh sugarcane juice with freshly squeezed orange juice")
estimates['257'] = (270, 5.5, 47.0, 6.0, "high", "500ml fresh sugarcane juice with 150ml whole fresh milk")
estimates['258'] = (260, 6.0, 44.0, 6.5, "high", "500ml brewed black tea with 150ml whole fresh cow milk and cane sugar")
estimates['259'] = (250, 5.0, 43.0, 6.0, "high", "500ml winter melon tea with 150ml whole fresh cow milk")
estimates['260'] = (320, 7.5, 52.0, 8.0, "high", "500ml cocoa drink made with whole fresh cow milk with fixed sweetness")
estimates['261'] = (260, 6.0, 44.0, 6.0, "high", "500ml fresh milk drink with 80g tender grass jelly cubes (仙草凍)")
estimates['262'] = (390, 6.5, 74.0, 7.0, "high", "500ml fresh milk black tea latte with 70g tapioca boba pearls")

out_rows = []
official_count = 0
estimate_count = 0

for r in fy_rows:
    row_id = r['id']
    store_eng = r['store_name_english']
    eng_name = r['EnglishName']
    price = r['price']
    
    cal_raw = r['calories'].strip()
    p_raw = r['protein'].strip()
    c_raw = r['carbs'].strip()
    f_raw = r['fat'].strip()
    
    if cal_raw != '':
        # Official calories present
        official_count += 1
        basis = 'official'
        kcal = cal_raw
        if p_raw != '' and c_raw != '' and f_raw != '':
            # All official
            p_val = p_raw
            c_val = c_raw
            f_val = f_raw
            confidence = 'high'
            method = 'official canteen nutrition table'
        else:
            # Calories official, but macros need estimation (You Ji Fast Food)
            assert row_id in estimates, f"Missing macro estimate for row {row_id}"
            _, p, c, f, conf, meth = estimates[row_id]
            # check consistency with official kcal
            cal_flt = float(kcal)
            calc_cal = 4 * p + 4 * c + 9 * f
            diff_pct = abs(calc_cal - cal_flt) / cal_flt
            assert diff_pct <= 0.12, f"Row {row_id} failed consistency: cal={cal_flt}, calc={calc_cal}, diff={diff_pct:.3f}"
            p_val = f"{p:.1f}"
            c_val = f"{c:.1f}"
            f_val = f"{f:.1f}"
            confidence = conf
            method = meth
    else:
        # Needs full estimation
        estimate_count += 1
        basis = 'estimate'
        assert row_id in estimates, f"Missing estimate for row {row_id}"
        kcal_val, p, c, f, conf, meth = estimates[row_id]
        calc_cal = 4 * p + 4 * c + 9 * f
        diff_pct = abs(calc_cal - kcal_val) / kcal_val
        assert diff_pct <= 0.12, f"Row {row_id} failed consistency: kcal={kcal_val}, calc={calc_cal}, diff={diff_pct:.3f}"
        kcal = str(kcal_val)
        p_val = f"{p:.1f}"
        c_val = f"{c:.1f}"
        f_val = f"{f:.1f}"
        confidence = conf
        method = meth
        
    out_rows.append({
        'id': row_id,
        'store_name_english': store_eng,
        'EnglishName': eng_name,
        'price': price,
        'kcal': kcal,
        'protein_g': p_val,
        'carb_g': c_val,
        'fat_g': f_val,
        'basis': basis,
        'confidence': confidence,
        'method': method
    })

print(f"Total processed: {len(out_rows)} (official: {official_count}, estimate: {estimate_count})")

fieldnames = ['id', 'store_name_english', 'EnglishName', 'price', 'kcal', 'protein_g', 'carb_g', 'fat_g', 'basis', 'confidence', 'method']
with open('data-intake/nutrition/fengyun.csv', mode='w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(out_rows)

print("Successfully written data-intake/nutrition/fengyun.csv!")
