"""
How to cook every dish on our menus, for one portion (one box). Plain home cooking, written to match each dish's tags:
no oil unless the dish says ghee, no chilli, no onion or tomato, no hing (most hing has wheat flour), mild and soft.

These recipes support recovery alongside a doctor's treatment. They do not treat or cure anything, and nothing here says
they do. A Registered Dietitian should read them before launch, like the protocols.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Recipe:
    minutes: int
    ingredients: tuple[str, ...]
    steps: tuple[str, ...]
    serve: str


WATER = "boiled and cooled, or filtered, water"
R: dict[str, Recipe] = {}


def r(dish_id: str, minutes: int, ingredients: str, steps: str, serve: str) -> None:
    R[dish_id] = Recipe(minutes, tuple(i.strip() for i in ingredients.split(";")), tuple(s.strip() for s in steps.split("|")), serve)


# --- drinks and soups
r("jeera_water", 10, f"1 tsp cumin (jeera) seeds; 2 cups {WATER}",
  "Boil the water with the cumin seeds for 5 minutes.|Cover and rest for 5 minutes.|Strain.",
  "Serve warm, in small sips through the day.")
r("ajwain_water", 10, f"1/2 tsp ajwain; 1/2 tsp cumin (jeera) seeds; 2 cups {WATER}",
  "Boil the water with ajwain and cumin for 5 minutes.|Rest covered for 5 minutes, then strain.",
  "Serve warm after a meal.")
r("moong_broth", 30, f"2 tbsp split yellow moong dal; 2 cups {WATER}; a pinch of turmeric; a pinch of salt",
  "Wash the dal three times.|Pressure cook with water and turmeric for 3 whistles.|Whisk well, add more water, and strain through a fine sieve.|Add salt and bring to a boil once.",
  "Serve warm and thin enough to drink.")
r("moong_soup", 30, f"3 tbsp split yellow moong dal; 2 cups {WATER}; a pinch of turmeric; 1/4 tsp roasted cumin powder; a little chopped coriander leaf; a pinch of salt",
  "Wash and pressure cook the dal with turmeric for 3 whistles.|Whisk smooth and thin it with hot water.|Simmer 3 minutes with salt and roasted cumin powder.|Add coriander leaf at the end.",
  "Serve warm in a sealed steel box.")
r("veg_soup", 25, f"1 small carrot, peeled; 1 cup bottle gourd (lauki), peeled and seeded; 2 cups {WATER}; a pinch of salt; a pinch of pepper powder",
  "Cut the vegetables small.|Pressure cook with water for 2 whistles.|Blend, then strain through a fine sieve.|Simmer with salt and a pinch of pepper.",
  "Serve warm and clear, without bits.")
r("lauki_soup", 25, f"1 1/2 cups bottle gourd (lauki), peeled and seeded; 1 1/2 cups {WATER}; 1/4 tsp cumin (jeera) seeds, dry-roasted; a pinch of salt",
  "Cut the gourd small and pressure cook with water for 2 whistles.|Blend until smooth with the roasted cumin.|Simmer with salt for 2 minutes.",
  "Serve warm and smooth.")
r("pumpkin_soup", 25, f"1 1/2 cups yellow pumpkin, peeled and seeded; 1 1/2 cups {WATER}; a pinch of salt; a pinch of pepper powder",
  "Cut the pumpkin small and pressure cook with water for 2 whistles.|Blend until smooth.|Simmer with salt and pepper for 2 minutes.",
  "Serve warm.")
r("drumstick_soup", 30, f"2 drumsticks, cut in finger lengths; 2 cups {WATER}; a pinch of turmeric; a pinch of salt",
  "Pressure cook the drumstick pieces with water and turmeric for 3 whistles.|Scrape the soft pulp into the water and discard the skins.|Blend, strain, and simmer with salt.",
  "Serve warm and strained.")
r("barley_water", 40, f"2 tbsp pearl barley; 3 cups {WATER}",
  "Wash the barley and soak for 30 minutes.|Boil in the water on low heat for 30 minutes.|Strain and keep the water.",
  "Serve at room temperature through the day.")
r("coconut_water", 5, "1 fresh tender coconut",
  "Wash the outside of the coconut.|Open with a clean knife and pour the water into a clean steel glass.",
  "Serve straight away, within 30 minutes of opening.")
r("ganji", 30, f"2 tbsp rice; 3 cups {WATER}; a pinch of salt",
  "Wash the rice well.|Boil in the water until the rice is very soft, about 25 minutes.|Strain off the starchy water and add salt.",
  "Serve the warm rice water.")
r("thin_daliya", 30, f"2 tbsp broken wheat (daliya); 2 1/2 cups {WATER}; a pinch of salt",
  "Dry-roast the daliya for 2 minutes.|Pressure cook with water for 4 whistles.|Whisk with hot water and strain.",
  "Serve warm and thin.")
r("khichdi_thin", 30, f"2 tbsp rice; 1 tbsp split yellow moong dal; 1/4 tsp cumin (jeera) seeds, dry-roasted; a pinch of turmeric; a pinch of rock salt; 3 cups {WATER}",
  "Wash rice and dal together.|Pressure cook with water, turmeric and cumin for 4 whistles.|Mash well and thin with hot water until it pours.|Add rock salt.",
  "Serve warm and watery.")
r("kanji_moong", 30, f"2 tbsp rice; 1 tbsp split yellow moong dal; 3 cups {WATER}; a pinch of salt",
  "Wash rice and dal.|Pressure cook with water for 5 whistles.|Whisk smooth and thin with hot water. Add salt.",
  "Serve warm, thin enough to drink.")
r("apple", 15, "1 apple; 1/4 cup water",
  "Peel and core the apple and cut small.|Cook covered with the water for 8 minutes until soft.|Mash smooth.",
  "Serve at room temperature.")
r("pear", 15, "1 ripe pear; 1/4 cup water",
  "Peel and core the pear and cut small.|Cook covered with the water for 6 minutes.|Mash smooth.",
  "Serve at room temperature.")
r("buttermilk", 5, f"3 tbsp fresh plain curd; 1 cup {WATER}; 1/4 tsp roasted cumin powder; a pinch of salt",
  "Whisk the curd with water until thin.|Add roasted cumin powder and salt.",
  "Serve fresh and cool, not chilled. Make it the same day.")
r("turmeric_milk", 10, "1 cup low-fat milk; a pinch of turmeric",
  "Boil the milk with the turmeric.|Let it cool until warm.",
  "Serve warm, without sugar.")
r("badam_milk", 15, "1 cup low-fat milk; 5 almonds, soaked overnight and peeled",
  "Grind the almonds with a little milk.|Boil the rest of the milk, add the almond paste, and simmer 3 minutes.",
  "Serve warm, without sugar.")
r("ragi_malt", 15, f"2 tbsp ragi flour; 1 1/2 cups {WATER}; a pinch of salt",
  "Mix the ragi flour with 1/2 cup cold water until smooth.|Bring the rest of the water to a boil and stir in the mix.|Cook on low heat, stirring, for 6 minutes. Add salt.",
  "Serve warm and thin.")
r("ragi_milk", 15, "2 tbsp ragi flour; 1/2 cup water; 1 cup low-fat milk",
  "Mix the ragi flour with the water until smooth.|Bring the milk to a boil and stir in the mix.|Cook on low heat, stirring, for 6 minutes.",
  "Serve warm, without sugar.")
r("curd", 5, "1/2 cup fresh plain curd, set the same day",
  "Set the curd at home the day before, or use a sealed fresh pack.|Keep covered and cool.",
  "Serve the same day it is set.")
r("curd_rice", 30, f"3 tbsp rice; 2 cups {WATER}; 3 tbsp fresh plain curd; a pinch of salt",
  "Cook the rice very soft and mash it.|Cool until warm, then mix in the curd and a little water until loose.|Add salt.",
  "Serve cool, never hot, the same day.")
r("curd_daliya", 30, f"3 tbsp broken wheat (daliya); 2 cups {WATER}; 3 tbsp fresh plain curd; a pinch of salt",
  "Pressure cook the daliya soft, 4 whistles.|Cool until warm, then mix in curd and a little water until loose.|Add salt.",
  "Serve cool, the same day.")

# --- soft
r("upma", 20, f"1/4 cup suji (rava); 3/4 cup {WATER}; 1/4 tsp grated ginger; 1/4 tsp cumin (jeera) seeds; a little chopped coriander leaf; a pinch of salt",
  "Dry-roast the suji until it smells toasty, without colour.|Boil the water with ginger, cumin and salt.|Pour in the suji slowly, stirring, and cook covered on low heat for 4 minutes until soft.|Add coriander leaf.",
  "Serve warm and soft.")
r("idli", 40, "2 idlis' batter (rice and urad dal, fermented); 2 tbsp split yellow moong dal; a pinch of turmeric; a pinch of salt; water",
  "Steam the idlis for 10 to 12 minutes.|Pressure cook the dal with turmeric for 3 whistles, whisk thin, and add salt.",
  "Serve the idlis soft, with the warm thin dal poured over.")
r("idli_plain", 40, "2 idlis' batter (rice and urad dal, fermented); 1/2 cup yellow pumpkin, peeled; a pinch of salt",
  "Steam the idlis for 10 to 12 minutes.|Steam the pumpkin soft and mash with salt.",
  "Serve the idlis soft, with the smooth pumpkin.")
r("daliya", 25, f"1/4 cup broken wheat (daliya); 1 1/4 cups {WATER}; a pinch of salt",
  "Dry-roast the daliya for 2 minutes.|Pressure cook with water and salt for 4 whistles.|Stir until soft and porridge-like.",
  "Serve warm.")
r("ghee_daliya", 25, f"1/4 cup broken wheat (daliya); 1 1/4 cups {WATER}; 1/2 tsp ghee; a pinch of salt",
  "Dry-roast the daliya for 2 minutes.|Pressure cook with water and salt for 4 whistles.|Stir in the ghee just before packing.",
  "Serve warm.")
r("khichdi", 30, f"3 tbsp rice; 2 tbsp split yellow moong dal; a pinch of turmeric; 1/4 tsp cumin (jeera) seeds, dry-roasted; a pinch of salt; 1 1/2 cups {WATER}",
  "Wash rice and dal together.|Pressure cook with water, turmeric, cumin and salt for 4 whistles.|Mash lightly until soft.",
  "Serve warm and soft.")
r("methi_khichdi", 35, f"3 tbsp rice; 2 tbsp split yellow moong dal; 1/4 tsp fenugreek (methi) seeds, soaked overnight; a pinch of turmeric; a pinch of salt; 1 1/2 cups {WATER}",
  "Wash rice and dal together.|Pressure cook with the soaked methi seeds, turmeric, salt and water for 4 whistles.|Mash lightly.",
  "Serve warm.")
r("veg_khichdi", 35, f"3 tbsp rice; 2 tbsp split yellow moong dal; 1/2 cup carrot and bottle gourd, peeled and cut small; a pinch of turmeric; a pinch of salt; 1 3/4 cups {WATER}",
  "Wash rice and dal together.|Pressure cook with the vegetables, turmeric, salt and water for 4 whistles.|Mash lightly until soft.",
  "Serve warm.")
r("millet_khichdi", 35, f"3 tbsp foxtail millet (navane), soaked 30 minutes; 2 tbsp split yellow moong dal; a pinch of turmeric; a pinch of salt; 1 3/4 cups {WATER}",
  "Wash the millet and dal.|Pressure cook with turmeric, salt and water for 5 whistles.|Mash lightly.",
  "Serve warm.")
r("soft_rice", 25, f"1/4 cup rice; 1 cup {WATER}",
  "Wash the rice.|Cook in the water until very soft, about 20 minutes.",
  "Serve warm.")
r("mashed_rice", 25, f"1/4 cup rice; 1 1/4 cups {WATER}; 1/2 tsp ghee; a pinch of salt",
  "Cook the rice until very soft.|Mash with a spoon, add salt, and stir in the ghee.",
  "Serve warm.")
r("ginger_rice", 25, f"1/4 cup rice; 1 1/4 cups {WATER}; 1/4 tsp dry ginger (shunti) powder; 1/2 tsp ghee; a pinch of salt",
  "Cook the rice very soft.|Warm the ghee, stir in the dry ginger for a few seconds, and mix into the rice with salt.",
  "Serve warm.")
r("thick_dal", 30, f"1/4 cup split yellow moong dal; 1 cup {WATER}; a pinch of turmeric; 1/4 tsp cumin (jeera) seeds, dry-roasted; a pinch of salt",
  "Wash the dal and pressure cook with water and turmeric for 3 whistles.|Whisk until creamy, add roasted cumin and salt, and simmer 2 minutes.",
  "Serve warm.")
r("banana", 2, "1 ripe banana",
  "Wash the peel and keep the banana whole until serving.",
  "Pack whole, so it stays clean.")
r("papaya", 5, "1 cup ripe papaya",
  "Wash the papaya, peel, remove the seeds, and cut into soft cubes on a clean board.",
  "Pack in a sealed box and serve within 2 hours.")
r("potato", 25, f"1 medium potato; {WATER}; a pinch of salt",
  "Wash and pressure cook the potato for 3 whistles.|Peel and mash with salt and a little warm water until soft.",
  "Serve warm.")
r("paneer_mash", 10, "1/3 cup fresh low-fat paneer; a pinch of salt",
  "Crumble the paneer finely.|Warm it for 2 minutes in a pan with 1 tbsp water and salt, until soft.",
  "Serve warm, made the same day.")
r("tofu_mash", 10, "1/3 cup soft tofu; a pinch of salt",
  "Mash the tofu.|Warm for 2 minutes in a pan with 1 tbsp water and salt.",
  "Serve warm.")
r("pumpkin", 20, "1/2 cup yellow pumpkin; 1/2 small carrot; a pinch of salt",
  "Peel and cut the vegetables.|Steam until very soft, about 12 minutes.|Mash with salt.",
  "Serve warm.")
r("lauki", 20, "1 cup bottle gourd (lauki), peeled and seeded; 1/4 tsp cumin (jeera) seeds; a pinch of turmeric; a pinch of salt",
  "Cut the gourd small.|Cook covered in a pan with cumin, turmeric, salt and 2 tbsp water until very soft, about 10 minutes.",
  "Serve warm.")
r("ridge", 20, "1 cup ridge gourd (heerekai), peeled; 1/4 tsp cumin (jeera) seeds; a pinch of turmeric; a pinch of salt",
  "Cut the gourd small.|Cook covered in a pan with cumin, turmeric, salt and 2 tbsp water until soft, about 10 minutes.",
  "Serve warm.")
r("oats", 15, "3 tbsp rolled oats; 1 cup low-fat milk",
  "Simmer the oats in the milk, stirring, for 6 minutes until soft.",
  "Serve warm, without sugar.")
r("oats_water", 15, f"3 tbsp rolled oats; 1 cup {WATER}; a pinch of salt",
  "Simmer the oats in the water with salt, stirring, for 6 minutes until soft.",
  "Serve warm.")

# --- normal
r("phulka", 20, "1/3 cup whole wheat flour; water to knead; a pinch of salt",
  "Knead a soft dough and rest it 15 minutes.|Roll two thin phulkas.|Cook on a hot tawa, then puff over the flame. Add nothing on top.",
  "Serve warm, wrapped in a clean cloth.")
r("jowar", 20, "1/3 cup jowar flour; hot water; a pinch of salt",
  "Mix the flour with hot water into a soft dough.|Pat or roll one thin round.|Cook on a hot tawa on both sides until soft and cooked.",
  "Serve warm.")
r("ragi_mudde", 20, f"1/4 cup ragi flour; 1/2 cup {WATER}; a pinch of salt",
  "Boil the water with salt.|Add the flour, let it cook 2 minutes without stirring, then stir hard until it comes together.|Shape into a small smooth ball with wet hands.",
  "Serve warm, with thin dal or soup.")
r("beans_palya", 20, "1/2 cup beans and carrot, cut small; 1/4 tsp cumin (jeera) seeds; a pinch of turmeric; a pinch of salt",
  "Steam the vegetables until soft.|Toss in a pan with cumin, turmeric and salt for 2 minutes, with a sprinkle of water. No coconut.",
  "Serve warm.")
r("palak_dal", 30, f"1/4 cup split yellow moong dal; 1 cup spinach (palak) leaves, washed well; a pinch of turmeric; a pinch of salt; 1 cup {WATER}",
  "Pressure cook the dal with turmeric for 3 whistles.|Add the chopped spinach and salt, and simmer 4 minutes.|Whisk lightly.",
  "Serve warm.")
r("beet_carrot", 20, "1/2 cup carrot and beetroot, peeled and cut small; a pinch of salt",
  "Steam until soft, about 12 minutes.|Toss with salt.",
  "Serve warm.")
r("sprouts", 20, "1/2 cup moong sprouts; a pinch of salt; a small squeeze of lemon",
  "Rinse the sprouts well.|Steam until fully soft, about 10 minutes.|Add salt and the lemon.",
  "Serve warm, the same day they are steamed.")
r("paneer_bhurji", 15, "1/3 cup fresh low-fat paneer; 1/4 tsp cumin (jeera) seeds; a pinch of turmeric; a little chopped coriander leaf; a pinch of salt",
  "Crumble the paneer.|Warm the cumin in a pan with 1 tbsp water, add turmeric, paneer and salt, and stir 3 minutes.|Add coriander leaf.",
  "Serve warm, made the same day.")
r("tofu_bhurji", 15, "1/3 cup firm tofu; 1/4 tsp cumin (jeera) seeds; a pinch of turmeric; a little chopped coriander leaf; a pinch of salt",
  "Crumble the tofu.|Warm the cumin in a pan with 1 tbsp water, add turmeric, tofu and salt, and stir 3 minutes.|Add coriander leaf.",
  "Serve warm.")
r("guava", 5, "1 ripe guava",
  "Wash well, cut, and remove the seeds.",
  "Serve soft pieces within 2 hours.")
r("orange", 5, "1 orange",
  "Wash, peel, and separate the segments. Remove seeds.",
  "Serve within 2 hours.")
r("dates", 5, "2 soft dates; 1/2 tsp ground sesame (til)",
  "Remove the seeds from the dates.|Roll them in the ground sesame.",
  "Serve with the evening box.")
r("til_laddu", 30, "1 tbsp sesame (til) seeds; 1 tbsp jaggery",
  "Dry-roast the sesame seeds until they pop.|Melt the jaggery with a few drops of water, mix in the seeds, and shape one small laddu while warm.",
  "Serve one small laddu.")
r("badam", 5, "5 almonds; water to soak",
  "Soak the almonds overnight in clean water.|Peel them in the morning.",
  "Serve peeled.")

# Words a recipe must never use: food here supports recovery, it does not treat anything.
CLAIMS = r"\b(?:cure[sd]?|curing|heal(?:s|ing)?|treat(?:s|ment)?|remed(?:y|ies)|medicine|medicinal|detox\w*|immunity|boost\w*|prevent\w*)\b"
