import json
import csv

with open('backend/data/campus_food_catalog.json', mode='r', encoding='utf-8') as f:
    cat = json.load(f)

dishes = cat['dishes']
assert len(dishes) == 162

# Define estimates per dish_id
# dish_id: (kcal, protein_g, carb_g, fat_g, confidence, method)
data = {}

# 1-14: Haofu Curry (Haofu Aged Black Curry – Taiwanese-Style Rice Bowl)
# Standard Taiwanese curry bowl: 250g rice + curry sauce (potatoes, onions, carrots) + meat
data[1] = (540, 10.0, 96.0, 12.0, "high", "250g rice + 150g vegetable black curry sauce")
data[2] = (680, 28.0, 97.0, 20.0, "high", "250g rice + 80g stewed beef + vegetable curry sauce")
data[3] = (660, 25.0, 97.0, 19.0, "high", "250g rice + 80g pork slices + vegetable curry sauce")
data[4] = (710, 24.0, 104.0, 22.0, "high", "250g rice + 90g breaded fried fish fillet + curry sauce")
data[5] = (780, 28.0, 105.0, 27.0, "high", "250g rice + 100g Taiwanese fried chicken + curry sauce")
data[6] = (740, 34.0, 97.0, 24.0, "high", "250g rice + 120g seared boneless chicken thigh + curry sauce")
data[7] = (790, 32.0, 106.0, 26.5, "high", "250g rice + 120g crispy boneless chicken cutlet + curry sauce")
data[8] = (810, 30.0, 108.0, 28.5, "high", "250g rice + 120g Japanese golden pork cutlet + curry sauce")
data[9] = (890, 38.0, 110.0, 33.0, "high", "250g rice + 60g fried fish + 80g fried chicken + curry sauce")
data[10] = (640, 26.0, 82.0, 23.0, "high", "250g rice + 80g satay beef slices + stir-fried greens")
data[11] = (690, 24.0, 80.0, 30.5, "high", "250g rice + 90g braised pork belly + pickled greens + egg")
data[12] = (670, 30.0, 81.0, 25.0, "high", "250g rice + 100g kung pao diced chicken + peanuts + chili")
data[13] = (680, 32.0, 80.0, 26.0, "high", "250g rice + 110g three-cup basil chicken + ginger sauce")
data[14] = (710, 26.0, 82.0, 31.0, "high", "250g rice + 100g seared beef belly slices + onion sauce")

# 15-31: Ichi-Ban Fast Food
# Bento boxes: 250g rice + 3 side dishes (~10g carb, 4g protein, 6g fat) + main meat
data[15] = (690, 30.0, 88.0, 24.0, "high", "250g rice + 3 bento sides + 100g honey glazed BBQ pork")
data[16] = (780, 42.0, 82.0, 31.0, "high", "250g rice + 3 bento sides + 180g roasted rosemary chicken leg")
data[17] = (680, 20.0, 86.0, 28.0, "high", "250g rice + 3 bento sides + 80g honey glazed sweet pork sausages")
data[18] = (720, 28.0, 86.0, 29.0, "high", "250g rice + 3 bento sides + 50g BBQ pork + 50g sausage")
data[19] = (730, 36.0, 85.0, 27.5, "high", "250g rice + 3 bento sides + 60g scallion oil chicken + 60g BBQ pork")
data[20] = (730, 31.0, 85.0, 30.0, "high", "250g rice + 3 bento sides + 60g oil chicken + 50g sausage")
data[21] = (750, 30.0, 92.0, 29.0, "high", "250g rice + 3 bento sides + 100g crispy fried chicken bites")
data[22] = (720, 31.0, 87.0, 27.0, "high", "250g rice + 3 bento sides + 110g traditional fried pork rib")
data[23] = (650, 34.0, 82.0, 20.0, "high", "250g rice + 3 bento sides + 110g marinated grilled pork chop")
data[24] = (770, 32.0, 93.0, 29.5, "high", "250g rice + 3 bento sides + 120g panko breaded fried pork katsu")
data[25] = (780, 36.0, 91.0, 29.5, "high", "250g rice + 3 bento sides + 130g crispy chicken cutlet")
data[26] = (790, 35.0, 90.0, 32.0, "high", "250g rice + 3 bento sides + 120g fried kara chicken leg steak")
data[27] = (710, 37.0, 82.0, 26.0, "high", "250g rice + 3 bento sides + 130g pan-fried boneless chicken thigh")
data[28] = (860, 44.0, 90.0, 36.0, "high", "250g rice + 3 bento sides + 200g deep fried whole chicken leg")
data[29] = (660, 32.0, 72.0, 26.5, "medium", "200g chilled noodles + 100g chicken thigh + sesame peanut dressing")
data[30] = (630, 28.0, 84.0, 19.5, "high", "250g rice + 3 bento sides + 120g kabayaki glazed tilapia fillet")
data[31] = (480, 14.0, 82.0, 10.5, "high", "250g rice + 4 assorted vegetable side dishes + braised tofu")

# 32-66: Korea Singapore Indonesia International Cuisine (Han Cheng Cuisine)
data[32] = (690, 40.0, 81.0, 22.5, "high", "250g rice + 3 sides + 180g ginseng herbal broth stewed chicken leg")
data[33] = (720, 41.0, 82.0, 25.0, "high", "250g rice + 3 sides + 180g turmeric oil poached chicken leg")
data[34] = (640, 32.0, 81.0, 20.5, "high", "250g rice + 3 sides + 2 braised small chicken drumsticks (~120g)")
data[35] = (760, 35.0, 89.0, 29.0, "high", "250g rice + 3 sides + 130g pepper seasoned boneless fried chicken thigh")
data[36] = (780, 35.0, 95.0, 28.5, "high", "250g rice + 3 sides + 130g fried chicken thigh + Thai sweet chili sauce")
data[37] = (710, 39.0, 81.0, 24.5, "high", "250g rice + 3 sides + 180g Hainan turmeric steamed chicken leg")
data[38] = (860, 41.0, 94.0, 35.0, "high", "250g rice + 3 sides + crispy fried egg + 130g chicken thigh + dual sauces")
data[39] = (720, 37.0, 88.0, 23.5, "high", "250g rice + 3 sides + 130g Thai grilled chicken thigh + sweet chili sauce")
data[40] = (750, 42.0, 88.0, 25.0, "high", "250g rice + 3 sides + 180g honey glazed grilled chicken leg")
data[41] = (740, 28.0, 88.0, 30.0, "high", "250g rice + 3 sides + 100g chicken in Thai coconut red curry sauce")
data[42] = (730, 30.0, 86.0, 28.5, "high", "250g rice + 3 sides + 100g chicken in Indonesian spiced rendang sauce")
data[43] = (670, 28.0, 90.0, 21.5, "high", "250g rice + 3 sides + 100g braised chicken with potatoes")
data[44] = (690, 29.0, 86.0, 24.5, "high", "250g rice + 3 sides + 100g Korean gochujang sauce grilled pork")
data[45] = (740, 32.0, 96.0, 24.5, "high", "250g rice + pork slices + seasoned bean sprouts + spinach + fried egg + gochujang")
data[46] = (710, 30.0, 83.0, 27.5, "high", "250g rice + 3 sides + 110g braised black pepper stewed pork")
data[47] = (750, 29.0, 85.0, 31.5, "high", "250g rice + 3 sides + 100g Indonesian coconut spiced rendang pork")
data[48] = (680, 31.0, 89.0, 21.0, "high", "250g rice + 3 sides + 110g grilled pork chop + sweet pineapple sauce")
data[49] = (690, 30.0, 88.0, 23.5, "high", "250g rice + 3 sides + 100g honey glazed BBQ char siu pork")
data[50] = (700, 30.0, 86.0, 25.5, "high", "250g rice + 3 sides + 100g Korean style BBQ sliced pork")
data[51] = (720, 28.0, 89.0, 27.5, "high", "250g rice + 3 sides + 100g brown sugar soy braised pork belly")
data[52] = (730, 30.0, 81.0, 31.0, "high", "250g rice + 100g Thai basil minced pork + fried egg + cucumber")
data[53] = (780, 34.0, 96.0, 28.0, "high", "250g rice + 3 sides + 120g fried chicken cutlet + Thai dip sauce")
data[54] = (790, 34.0, 98.0, 28.0, "high", "250g rice + 3 sides + 120g fried chicken cutlet + sweet pineapple glaze")
data[55] = (780, 35.0, 93.0, 28.5, "high", "250g rice + 3 sides + 120g fried chicken cutlet + cracked pepper seasoning")
data[56] = (740, 35.0, 90.0, 25.5, "high", "250g rice + 3 sides + 130g seared chicken thigh + pineapple glaze")
data[57] = (680, 30.0, 88.0, 22.0, "high", "250g rice + 3 sides + 100g stir-fried chicken dices with bell pepper and pineapple")
data[58] = (690, 34.0, 84.0, 23.5, "high", "250g rice + 3 sides + 120g basil green curry chicken tenders")
data[59] = (680, 31.0, 88.0, 21.5, "high", "250g rice + 3 sides + 110g grilled pork chop + Thai sweet chili sauce")
data[60] = (760, 32.0, 94.0, 27.5, "high", "300g Indonesian Nasi Goreng fried rice + fried egg + 40g shrimp + 40g BBQ pork")
data[61] = (730, 34.0, 84.0, 27.0, "high", "250g rice + 3 sides + 100g slow-cooked Indonesian rendang beef shank")
data[62] = (710, 31.0, 88.0, 24.5, "high", "250g rice + 3 sides + 100g Indonesian spiced beef and potato stew")
data[63] = (620, 16.0, 89.0, 21.0, "high", "300g Indonesian egg fried rice + shallots + scallions")
data[64] = (720, 22.0, 90.0, 29.5, "high", "300g egg fried rice topped with 40g melted shredded mozzarella/cheddar")
data[65] = (820, 30.0, 102.0, 31.5, "high", "300g egg fried rice + 90g breaded fried white fish fillet")
data[66] = (480, 14.0, 82.0, 10.5, "high", "250g rice + 4 assorted vegetable side dishes + braised tofu")

# 67-81: Beef Noodle Soup (Su Beef Noodles)
# 200g cooked noodles (~60g carb, 8g protein, 1.5g fat) + rich broth + beef / offal / dumplings
data[67] = (610, 32.0, 68.0, 22.0, "high", "200g noodles + 80g braised beef shank + braised beef broth")
data[68] = (640, 38.0, 68.0, 21.5, "high", "200g noodles + 50g beef shank + 50g braised beef tendon + broth")
data[69] = (680, 44.0, 68.0, 23.5, "high", "200g noodles + 40g shank + 40g tendon + 40g tripe + broth")
data[70] = (410, 12.0, 66.0, 10.0, "high", "200g noodles in braised beef broth without meat + greens")
data[71] = (540, 24.0, 54.0, 24.5, "high", "10 pork dumplings (~450g) served in braised beef broth")
data[72] = (660, 32.0, 68.0, 28.0, "high", "200g noodles + 80g beef shank + Sichuan chili oil spiced broth")
data[73] = (690, 38.0, 68.0, 27.5, "high", "200g noodles + 50g shank + 50g tendon + Sichuan spicy broth")
data[74] = (730, 44.0, 68.0, 29.5, "high", "200g noodles + 40g shank + 40g tendon + 40g tripe + Sichuan spicy broth")
data[75] = (590, 24.0, 54.0, 30.0, "high", "10 pork dumplings served in Sichuan spicy beef broth")
data[76] = (680, 32.0, 68.0, 30.5, "high", "200g noodles + 80g beef shank + numbing mala chili oil broth")
data[77] = (710, 38.0, 68.0, 30.0, "high", "200g noodles + 50g shank + 50g tendon + mala chili broth")
data[78] = (750, 44.0, 68.0, 32.0, "high", "200g noodles + 40g shank + 40g tendon + 40g tripe + mala broth")
data[79] = (610, 24.0, 54.0, 32.5, "high", "10 pork dumplings served in mala chili beef broth")
data[80] = (320, 26.0, 8.0, 20.0, "high", "450ml braised beef soup with 100g braised beef shank (no noodles)")
data[81] = (120, 5.0, 6.0, 8.0, "high", "450ml clear braised beef broth with scallions and greens (no meat)")

# 82-98: Bao so hard
data[82] = (270, 10.0, 37.0, 8.5, "high", "110g steamed bao with pork and scallion filling")
data[83] = (275, 10.0, 37.0, 9.0, "high", "110g steamed bao with spicy chili pork filling")
data[84] = (280, 12.0, 36.0, 9.5, "high", "110g steamed bao with chicken and cheddar cheese filling")
data[85] = (195, 5.5, 37.0, 2.5, "high", "110g steamed bao with shiitake mushrooms and cabbage filling")
data[86] = (190, 5.0, 37.0, 2.0, "high", "110g steamed bao with seasoned bamboo shoots filling")
data[87] = (270, 6.5, 43.0, 7.5, "high", "95g steamed sweet bao with sweet black sesame paste filling")
data[88] = (265, 6.0, 44.0, 6.5, "high", "95g steamed sweet bao with molten dark chocolate filling")
data[89] = (240, 5.5, 46.0, 3.5, "high", "95g steamed sweet bao with Dajia sweet mashed taro filling")
data[90] = (250, 5.5, 42.0, 6.5, "high", "95g steamed sweet bao with creamy egg custard filling")
data[91] = (235, 6.5, 49.0, 1.0, "high", "100g steamed brown sugar mantou without filling")
data[92] = (255, 8.0, 45.0, 4.5, "high", "100g steamed cheese swirl mantou roll")
data[93] = (185, 12.5, 24.0, 4.0, "high", "500ml traditional sweetened whole soybean milk")
data[94] = (160, 8.0, 26.0, 2.5, "high", "500ml blend of sweet soy milk and brewed black tea")
data[95] = (190, 13.0, 24.5, 4.0, "high", "500ml sweetened black bean soy milk")
data[96] = (125, 13.5, 6.0, 4.5, "high", "500ml unsweetened pure soybean milk")
data[97] = (260, 4.0, 51.0, 4.5, "high", "500ml traditional toasted peanut and brown rice milk")
data[98] = (140, 0.0, 35.0, 0.0, "high", "500ml traditional sweetened black tea (standard 7% sugar)")

# 99-162: Bistro
# Combos (99-112)
data[99] = (680, 25.0, 78.0, 30.0, "high", "Pork burger (380 kcal) + fried egg (110 kcal) + hash brown (150 kcal) + 300ml milk tea (140 kcal)")
data[100] = (640, 22.0, 78.0, 26.5, "high", "Tuna burger (360 kcal) + egg + hash brown + milk tea")
data[101] = (670, 24.0, 80.0, 28.0, "high", "Lemon chicken burger (390 kcal) + egg + hash brown + milk tea")
data[102] = (660, 23.0, 78.0, 28.0, "high", "Pork patty burger (380 kcal) + egg + hash brown + milk tea")
data[103] = (710, 24.0, 83.0, 31.0, "high", "Fried chicken burger (430 kcal) + egg + hash brown + milk tea")
data[104] = (650, 21.0, 77.0, 28.5, "high", "Bacon burger (370 kcal) + egg + hash brown + milk tea")
data[105] = (610, 20.0, 77.0, 24.0, "high", "Ham burger (330 kcal) + egg + hash brown + milk tea")
data[106] = (580, 17.0, 68.0, 26.5, "high", "Egg omelet (260 kcal) + 2 turnip cakes (210 kcal) + milk tea (140 kcal)")
data[107] = (630, 20.0, 66.0, 31.0, "high", "Sweet corn omelet (300 kcal) + 4 chicken nuggets (180 kcal) + milk tea (140 kcal)")
data[108] = (520, 14.0, 62.0, 23.5, "high", "2 turnip cakes with fried egg (320 kcal) + milk tea (140 kcal)")
data[109] = (650, 18.0, 86.0, 25.5, "high", "Teppanyaki noodles (430 kcal) + fried egg (110 kcal) + milk tea (140 kcal)")
data[110] = (770, 30.0, 88.0, 32.0, "high", "Teppanyaki noodles (430 kcal) + pork chop (120 kcal) + fried egg (110 kcal) + milk tea")
data[111] = (680, 24.0, 76.0, 30.5, "high", "German sausage sub (420 kcal) + fried egg (110 kcal) + milk tea (140 kcal)")
data[112] = (790, 34.0, 75.0, 39.0, "high", "Chicken leg burger with bacon and peanut butter (540 kcal) + fried egg (110 kcal) + milk tea")

# Burgers (113-120)
data[113] = (360, 16.0, 38.0, 15.0, "high", "Burger bun + tuna mayonnaise salad + cucumber + lettuce")
data[114] = (370, 14.0, 37.0, 18.0, "high", "Burger bun + grilled smoked bacon strips + lettuce + mayo")
data[115] = (380, 16.0, 38.0, 17.0, "high", "Burger bun + seasoned pork patty + cucumber + sweet mayo")
data[116] = (430, 17.0, 43.0, 20.0, "high", "Burger bun + breaded fried chicken patty + lettuce + mayo")
data[117] = (400, 21.0, 38.0, 17.5, "high", "Burger bun + marinated grilled pork loin chop + lettuce + mayo")
data[118] = (390, 18.0, 40.0, 17.0, "high", "Burger bun + lemon marinated grilled chicken breast + lettuce")
data[119] = (510, 24.0, 44.0, 25.5, "high", "Burger bun + thick spicy fried chicken thigh cutlet + lettuce")
data[120] = (530, 24.0, 45.0, 27.5, "high", "Burger bun + large crispy fried chicken thigh fillet + mayo")

# Toasts (121-129)
data[121] = (230, 9.0, 29.0, 8.5, "high", "2 slices toasted white bread + sliced ham + light butter spread")
data[122] = (260, 11.0, 31.0, 9.5, "high", "2 slices toast + savory pork floss (肉鬆) + mayo spread")
data[123] = (280, 15.0, 29.0, 11.0, "high", "2 slices toast + tuna mayonnaise spread + black pepper")
data[124] = (290, 11.0, 28.0, 14.5, "high", "2 slices toast + crispy grilled bacon strips + mayo")
data[125] = (350, 16.0, 35.0, 15.5, "high", "2 slices toast + crispy fried chicken fillet + lettuce + mayo")
data[126] = (320, 19.0, 29.0, 13.5, "high", "2 slices toast + grilled marinated pork chop + cucumber")
data[127] = (310, 17.0, 31.0, 12.5, "high", "2 slices toast + lemon marinated chicken breast fillet")
data[128] = (430, 22.0, 35.0, 21.5, "high", "2 slices toast + thick spicy fried chicken thigh fillet")
data[129] = (450, 22.0, 36.0, 23.5, "high", "2 slices toast + extra crispy fried chicken thigh fillet + mayo")

# Specialty Sandwiches (130-131)
data[130] = (490, 26.0, 42.0, 23.5, "high", "3-slice deluxe club sandwich + grilled pork chop + ham + fried egg + cheese")
data[131] = (280, 9.0, 41.0, 8.5, "high", "Club sandwich with lettuce + tomato + sliced apple + cucumber + egg")

# Sweet Toasts (132-133)
# Note: multiple spread options grouped together -> medium confidence
data[132] = (180, 4.5, 28.0, 5.5, "medium", "Thin toast slice with sweet spread (chocolate/peanut/strawberry/custard/garlic/vanilla avg)")
data[133] = (290, 6.5, 46.0, 8.5, "medium", "Thick toast slice with sweet spread (chocolate/peanut/strawberry/custard/garlic/vanilla avg)")

# Submarines (134-137)
data[134] = (420, 16.0, 46.0, 18.0, "high", "Soft submarine roll + grilled German sausage + mustard + relish")
data[135] = (430, 22.0, 45.0, 17.5, "high", "Soft submarine roll + tuna mayonnaise + cheddar cheese slice")
data[136] = (410, 20.0, 47.0, 15.0, "high", "Soft submarine roll + lemon chicken strips + lettuce + mayo")
data[137] = (440, 19.0, 45.0, 20.0, "high", "Soft submarine roll + bacon + ham + cheddar cheese slice")

# Omelets (蛋餅) (138-143)
data[138] = (260, 10.0, 26.0, 12.5, "high", "Taiwanese egg crepe roll (蛋餅) with 1 egg and scallions")
data[139] = (310, 13.0, 29.0, 15.0, "medium", "Taiwanese egg crepe roll with filling (ham / pork floss / sweet corn avg)")
data[140] = (340, 14.0, 27.0, 19.0, "medium", "Taiwanese egg crepe roll with savory filling (bacon / cheese / hotdog avg)")
data[141] = (330, 17.0, 27.0, 16.0, "high", "Taiwanese egg crepe roll with tuna fish filling")
data[142] = (380, 11.0, 41.0, 18.5, "high", "Taiwanese egg crepe roll wrapped around crispy hash brown patty")
data[143] = (360, 20.0, 27.0, 18.0, "high", "Taiwanese egg crepe roll filled with grilled marinated pork chop")

# Breakfast Sides (144-150)
data[144] = (210, 4.0, 34.0, 6.5, "high", "2 pan-fried Taiwanese turnip radish cakes (蘿蔔糕)")
data[145] = (270, 13.0, 16.0, 16.5, "high", "6 deep-fried crispy chicken nuggets (~120g)")
data[146] = (150, 1.5, 16.0, 9.0, "high", "1 deep-fried potato hash brown patty (~60g)")
data[147] = (180, 7.0, 5.0, 14.5, "high", "3 pan-fried Taiwanese breakfast mini hotdogs (~60g)")
data[148] = (110, 6.5, 0.5, 9.0, "high", "1 pan-fried egg cooked with oil (荷包蛋)")
data[149] = (160, 7.5, 2.0, 13.5, "high", "1 pan-grilled smoked German pork sausage link (~65g)")
data[150] = (220, 16.0, 14.0, 10.5, "high", "4 baked/fried seasoned lemon chicken strips (~100g)")

# Noodles (151)
data[151] = (430, 11.0, 68.0, 12.5, "medium", "180g teppanyaki noodles with sauce (Italian tomato / black pepper sauce avg)")

# Salad rolls (152-154)
data[152] = (320, 18.0, 38.0, 10.5, "high", "Flour tortilla salad roll + lemon chicken strips + lettuce + tomato")
data[153] = (350, 14.0, 37.0, 15.5, "high", "Flour tortilla salad roll + German sausage + greens + dressing")
data[154] = (360, 16.0, 36.0, 16.5, "high", "Flour tortilla salad roll + bacon + ham + cheddar cheese + lettuce")

# Drinks (155-157)
data[155] = (130, 0.0, 32.5, 0.0, "medium", "500ml sweetened campus black tea / green tea (~6.5% sugar)")
data[156] = (240, 1.5, 41.0, 7.5, "medium", "500ml Taiwanese breakfast milk tea (black tea + creamer + sugar)")
data[157] = (150, 0.0, 37.5, 0.0, "high", "500ml sweet lemon flavored iced fruit drink (~7.5% sugar)")

# Scallion Pancakes & Sets (158-162)
data[158] = (320, 7.0, 43.0, 13.0, "high", "Pan-fried flaky scallion pancake (蔥抓餅 plain, ~110g)")
data[159] = (410, 13.5, 44.0, 19.5, "high", "Pan-fried flaky scallion pancake with whole egg")
data[160] = (580, 17.5, 78.0, 21.0, "high", "Scallion pancake with egg (410 kcal) + ham (40 kcal) + black tea (130 kcal)")
data[161] = (600, 22.0, 77.0, 22.5, "high", "Scallion pancake with egg (410 kcal) + tuna (60 kcal) + black tea (130 kcal)")
data[162] = (640, 25.0, 78.0, 24.5, "high", "Scallion pancake with egg (410 kcal) + pork chop (100 kcal) + black tea (130 kcal)")

# Verify all 162 dishes are present
missing = [d['id'] for d in dishes if d['id'] not in data]
assert len(missing) == 0, f"Missing dishes: {missing}"

# Verify consistency and write CSV
out_rows = []
for d in dishes:
    did = d['id']
    name = d['name']
    price = d['price_twd']
    kcal, p, c, f, conf, method = data[did]
    # Check consistency: 4P + 4C + 9F vs kcal
    calc = 4 * p + 4 * c + 9 * f
    diff_pct = abs(calc - kcal) / kcal
    assert diff_pct <= 0.12, f"Dish {did} {name} failed consistency: kcal={kcal}, calc={calc}, diff={diff_pct:.3f}"
    out_rows.append({
        'dish_id': did,
        'name': name,
        'price_twd': price,
        'kcal': kcal,
        'protein_g': f"{p:.1f}",
        'carb_g': f"{c:.1f}",
        'fat_g': f"{f:.1f}",
        'basis': 'estimate',
        'confidence': conf,
        'method': method
    })

fieldnames = ['dish_id', 'name', 'price_twd', 'kcal', 'protein_g', 'carb_g', 'fat_g', 'basis', 'confidence', 'method']
with open('data-intake/nutrition/xiaochibu.csv', mode='w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(out_rows)

print(f"Successfully generated xiaochibu.csv with {len(out_rows)} rows!")
