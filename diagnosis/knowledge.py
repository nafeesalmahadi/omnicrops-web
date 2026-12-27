"""The texts of the 38 classes in English and Bangla.

You can change every text here. A plant expert should check the advice before farmers use it.
Each disease has: name, signs, cause, what to do now, how to prevent it.
"""
from django.utils.text import slugify
from django.utils.translation import get_language

CROPS = {
    "apple": ("Apple", "আপেল"), "blueberry": ("Blueberry", "ব্লুবেরি"), "cherry": ("Cherry", "চেরি"), "corn": ("Corn (maize)", "ভুট্টা"),
    "grape": ("Grape", "আঙুর"), "orange": ("Orange", "কমলা"), "peach": ("Peach", "পীচ"), "pepper": ("Bell pepper", "ক্যাপসিকাম"),
    "potato": ("Potato", "আলু"), "raspberry": ("Raspberry", "রাস্পবেরি"), "soybean": ("Soybean", "সয়াবিন"), "squash": ("Squash", "মিষ্টিকুমড়া জাতীয়"),
    "strawberry": ("Strawberry", "স্ট্রবেরি"), "tomato": ("Tomato", "টমেটো"),
}
KINDS = {"fungus": ("Fungus", "ছত্রাক"), "oomycete": ("Water mould", "ওমাইসিট (ছত্রাকের মতো জীবাণু)"), "bacterium": ("Bacterium", "ব্যাকটেরিয়া"),
         "virus": ("Virus", "ভাইরাস"), "mite": ("Mite", "মাকড়"), "healthy": ("Healthy", "সুস্থ")}
SPEED = {3: ("Act today. It can spread through a field in a few days.", "আজই ব্যবস্থা নিন। কয়েক দিনেই এটি পুরো ক্ষেতে ছড়াতে পারে।"),
         2: ("Act this week. It spreads in wet or warm weather.", "এই সপ্তাহেই ব্যবস্থা নিন। ভেজা বা গরম আবহাওয়ায় এটি ছড়ায়।"),
         1: ("Watch the plants. It usually spreads slowly.", "গাছগুলো নজরে রাখুন। এটি সাধারণত ধীরে ছড়ায়।"),
         0: ("No action is needed.", "কোনো ব্যবস্থার প্রয়োজন নেই।")}

# Steps that are used for many diseases
S = {
    "remove": ("Remove the badly affected leaves. Bury or burn them away from the field.", "বেশি আক্রান্ত পাতা তুলে ক্ষেত থেকে দূরে মাটিতে পুঁতে বা পুড়িয়ে ফেলুন।"),
    "remove_plant": ("Pull out the sick plants and burn or bury them away from the field.", "আক্রান্ত গাছ তুলে ক্ষেত থেকে দূরে পুড়িয়ে বা পুঁতে ফেলুন।"),
    "fungicide": ("Ask the agriculture officer which approved fungicide fits your crop. Follow the label.", "আপনার ফসলে কোন অনুমোদিত ছত্রাকনাশক চলবে তা কৃষি কর্মকর্তার কাছে জেনে নিন। লেবেলের নিয়ম মানুন।"),
    "copper": ("A copper product can slow it down. Ask the agriculture officer for the right product and dose.", "কপার জাতীয় ওষুধ রোগের গতি কমাতে পারে। সঠিক ওষুধ ও মাত্রা কৃষি কর্মকর্তার কাছে জেনে নিন।"),
    "no_wet": ("Do not work in the field while the leaves are wet.", "পাতা ভেজা থাকলে ক্ষেতে কাজ করবেন না।"),
    "base_water": ("Water the soil and not the leaves. Water in the morning.", "পাতায় নয়, গাছের গোড়ায় পানি দিন। সকালে পানি দিন।"),
    "air": ("Leave enough space between plants and prune so that air can pass.", "গাছের মধ্যে যথেষ্ট ফাঁকা রাখুন এবং বাতাস চলাচলের জন্য ছাঁটাই করুন।"),
    "rotate": ("Do not grow the same crop family on this land for two to three years.", "দুই থেকে তিন বছর এই জমিতে একই গোত্রের ফসল করবেন না।"),
    "seed": ("Use clean seed or healthy seedlings from a trusted source.", "বিশ্বস্ত উৎসের রোগমুক্ত বীজ বা সুস্থ চারা ব্যবহার করুন।"),
    "variety": ("Choose a variety that resists this disease if you can get one.", "পাওয়া গেলে এই রোগ সহনশীল জাত বেছে নিন।"),
    "fallen": ("Collect the fallen leaves and old fruits after the season.", "মৌসুম শেষে ঝরা পাতা ও পুরোনো ফল সংগ্রহ করে সরিয়ে ফেলুন।"),
    "residue": ("Remove the crop remains or plough them into the soil after harvest.", "ফসল তোলার পর অবশিষ্টাংশ সরিয়ে ফেলুন বা মাটির সঙ্গে চাষ দিন।"),
    "tools": ("Wash hands and tools with soap before you touch healthy plants.", "সুস্থ গাছ ধরার আগে হাত ও যন্ত্রপাতি সাবান দিয়ে ধুয়ে নিন।"),
    "mulch": ("Cover the soil with straw so that rain does not splash it on the leaves.", "মাটি খড় দিয়ে ঢেকে দিন যাতে বৃষ্টির ছিটায় মাটি পাতায় না লাগে।"),
    "weeds": ("Keep the field and its edges free of weeds.", "ক্ষেত ও আইল আগাছামুক্ত রাখুন।"),
    "check": ("Look at the plants twice a week, also at the underside of the leaves.", "সপ্তাহে দুবার গাছ দেখুন, পাতার নিচের দিকও দেখুন।"),
    "no_cure": ("No spray can cure a plant that has this virus.", "এই ভাইরাসে আক্রান্ত গাছ কোনো ওষুধে ভালো হয় না।"),
}

H_EN = ("Healthy leaf", ["Even green color", "No spots, holes or powder", "Normal shape"], "The model found no sign of the diseases that it knows for this crop.",
        ["No treatment is needed.", "Do not spray to be on the safe side. It costs money and can harm useful insects."])
H_BN = ("সুস্থ পাতা", ["সমান সবুজ রং", "দাগ, ছিদ্র বা পাউডার নেই", "স্বাভাবিক আকৃতি"], "এই ফসলের যে রোগগুলো মডেল চেনে তার কোনো লক্ষণ পাওয়া যায়নি।",
        ["কোনো চিকিৎসার প্রয়োজন নেই।", "সাবধানতার জন্য ওষুধ ছিটাবেন না। এতে খরচ বাড়ে এবং উপকারী পোকার ক্ষতি হয়।"])


def D(crop, kind, agent, speed, en, bn, now, prevent):
    return dict(crop=crop, kind=kind, agent=agent, speed=speed, en=en, bn=bn, now=now, prevent=prevent)


def H(crop):
    return dict(crop=crop, kind="healthy", agent="", speed=0, en=H_EN[:3], bn=H_BN[:3], now=list(zip(H_EN[3], H_BN[3])), prevent=["check", "base_water", "weeds"])


DATA = {
    "Apple___Apple_scab": D("apple", "fungus", "Venturia inaequalis", 2,
        ("Apple scab", ["Olive green to brown velvety spots on the leaves", "Leaves turn yellow and fall early", "Dark rough spots on the fruit"], "The fungus survives in fallen leaves. In spring its spores reach young leaves with rain and wind. Long wet periods help it."),
        ("আপেল স্ক্যাব", ["পাতায় জলপাই সবুজ থেকে বাদামি মখমলের মতো দাগ", "পাতা হলুদ হয়ে আগেভাগে ঝরে যায়", "ফলে কালচে খসখসে দাগ"], "ছত্রাকটি ঝরা পাতায় বেঁচে থাকে। বসন্তে বৃষ্টি ও বাতাসে এর জীবাণু কচি পাতায় পৌঁছায়। অনেকক্ষণ ভেজা থাকলে রোগ বাড়ে।"),
        ["remove", "fungicide"], ["fallen", "air", "variety"]),
    "Apple___Black_rot": D("apple", "fungus", "Botryosphaeria obtusa", 2,
        ("Black rot of apple", ["Small purple spots that grow into brown rings like a frog eye", "Yellow leaves that fall early", "Fruit rots from the bottom end and turns black"], "The fungus lives in dead branches and dried fruits on the tree. Rain carries it to leaves and fruits."),
        ("আপেলের কালো পচা রোগ", ["ছোট বেগুনি দাগ, পরে ব্যাঙের চোখের মতো বাদামি বলয়", "পাতা হলুদ হয়ে ঝরে যায়", "ফল নিচের দিক থেকে পচে কালো হয়"], "ছত্রাকটি মরা ডাল ও গাছে শুকিয়ে থাকা ফলে বাস করে। বৃষ্টিতে পাতা ও ফলে ছড়ায়।"),
        [("Cut off dead branches and dried fruits and burn them.", "মরা ডাল ও শুকনো ফল কেটে পুড়িয়ে ফেলুন।"), "fungicide"], ["fallen", "air", "tools"]),
    "Apple___Cedar_apple_rust": D("apple", "fungus", "Gymnosporangium juniperi-virginianae", 1,
        ("Cedar apple rust", ["Bright yellow to orange round spots on the upper side", "Small tubes under the spots on the lower side", "Leaves fall early when there are many spots"], "The fungus needs two plants: apple and a cedar or juniper tree nearby. Its spores fly with the wind in spring."),
        ("সিডার আপেল মরিচা রোগ", ["পাতার উপরে উজ্জ্বল হলুদ থেকে কমলা গোল দাগ", "দাগের নিচের দিকে ছোট নলের মতো অংশ", "দাগ বেশি হলে পাতা আগে ঝরে যায়"], "এই ছত্রাকের দুটি গাছ লাগে: আপেল এবং কাছের সিডার বা জুনিপার গাছ। বসন্তে বাতাসে এর জীবাণু ওড়ে।"),
        ["remove", "fungicide"], [("Remove cedar and juniper trees close to the orchard if possible.", "সম্ভব হলে বাগানের কাছের সিডার ও জুনিপার গাছ সরিয়ে ফেলুন।"), "variety", "check"]),
    "Apple___healthy": H("apple"),
    "Blueberry___healthy": H("blueberry"),
    "Cherry_(including_sour)___Powdery_mildew": D("cherry", "fungus", "Podosphaera clandestina", 2,
        ("Powdery mildew of cherry", ["White powder on young leaves", "Leaves curl up and look twisted", "Growth of new shoots slows down"], "The fungus grows on the surface of the leaf. Warm days and humid nights help it, also without rain."),
        ("চেরির পাউডারি মিলডিউ", ["কচি পাতায় সাদা পাউডারের মতো আবরণ", "পাতা কুঁকড়ে মোচড়ানো দেখায়", "নতুন ডালের বৃদ্ধি কমে যায়"], "ছত্রাকটি পাতার উপরে জন্মায়। গরম দিন ও আর্দ্র রাতে বাড়ে, বৃষ্টি ছাড়াও।"),
        ["remove", ("Ask the agriculture officer about a sulphur product for this disease.", "এই রোগের জন্য সালফার জাতীয় ওষুধ সম্পর্কে কৃষি কর্মকর্তাকে জিজ্ঞাসা করুন।")], ["air", ("Do not give too much nitrogen fertilizer.", "অতিরিক্ত ইউরিয়া (নাইট্রোজেন) সার দেবেন না।"), "check"]),
    "Cherry_(including_sour)___healthy": H("cherry"),
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": D("corn", "fungus", "Cercospora zeae-maydis", 2,
        ("Gray leaf spot of corn", ["Long narrow gray to tan spots", "The spots run along the veins and have straight edges", "Lower leaves show it first"], "The fungus survives on old corn remains on the soil. Warm and very humid weather helps it."),
        ("ভুট্টার ধূসর পাতার দাগ রোগ", ["লম্বা সরু ধূসর থেকে হালকা বাদামি দাগ", "দাগ শিরা বরাবর চলে এবং কিনারা সোজা", "প্রথমে নিচের পাতায় দেখা যায়"], "ছত্রাকটি মাটিতে পড়ে থাকা পুরোনো ভুট্টার অংশে বেঁচে থাকে। গরম ও খুব আর্দ্র আবহাওয়ায় বাড়ে।"),
        ["check", "fungicide"], ["rotate", "residue", "variety"]),
    "Corn_(maize)___Common_rust_": D("corn", "fungus", "Puccinia sorghi", 2,
        ("Common rust of corn", ["Small brown to red raised spots on both sides of the leaf", "Rust colored powder comes off on the finger", "Leaves dry when there are many spots"], "The spores come with the wind. Cool and moist weather helps the disease."),
        ("ভুট্টার সাধারণ মরিচা রোগ", ["পাতার দুই পাশে ছোট বাদামি থেকে লালচে উঁচু দাগ", "আঙুলে মরিচা রঙের গুঁড়া লেগে যায়", "দাগ বেশি হলে পাতা শুকিয়ে যায়"], "বাতাসে এর জীবাণু আসে। ঠান্ডা ও আর্দ্র আবহাওয়ায় রোগ বাড়ে।"),
        ["check", "fungicide"], ["variety", ("Sow in time so that the plants are strong early.", "সময়মতো বীজ বুনুন যাতে গাছ আগেই শক্ত হয়।"), "weeds"]),
    "Corn_(maize)___Northern_Leaf_Blight": D("corn", "fungus", "Exserohilum turcicum", 2,
        ("Northern leaf blight of corn", ["Long gray green to tan spots in the shape of a cigar", "Spots can be 3 to 15 cm long", "Large parts of the leaf dry out"], "The fungus lives on old corn remains. Mild weather with long dew or rain helps it."),
        ("ভুট্টার পাতা ঝলসানো রোগ", ["চুরুটের মতো লম্বা ধূসর সবুজ থেকে বাদামি দাগ", "দাগ ৩ থেকে ১৫ সেমি লম্বা হতে পারে", "পাতার বড় অংশ শুকিয়ে যায়"], "ছত্রাকটি পুরোনো ভুট্টার অংশে থাকে। মৃদু আবহাওয়ায় দীর্ঘ সময় শিশির বা বৃষ্টি থাকলে বাড়ে।"),
        ["check", "fungicide"], ["variety", "rotate", "residue"]),
    "Corn_(maize)___healthy": H("corn"),
    "Grape___Black_rot": D("grape", "fungus", "Guignardia bidwellii", 3,
        ("Black rot of grape", ["Round tan spots with a dark edge", "Tiny black dots inside the spots", "Berries shrink and turn into hard black grains"], "The fungus survives in dried berries and old canes. Warm rain spreads it."),
        ("আঙুরের কালো পচা রোগ", ["গাঢ় কিনারাসহ গোল হালকা বাদামি দাগ", "দাগের ভেতরে খুব ছোট কালো বিন্দু", "আঙুর কুঁচকে শক্ত কালো দানা হয়ে যায়"], "ছত্রাকটি শুকনো আঙুর ও পুরোনো ডালে বেঁচে থাকে। গরম বৃষ্টিতে ছড়ায়।"),
        ["remove", ("Pick all dried black berries from the plant and the ground.", "গাছ ও মাটি থেকে সব শুকনো কালো আঙুর তুলে ফেলুন।"), "fungicide"], ["air", "fallen", "weeds"]),
    "Grape___Esca_(Black_Measles)": D("grape", "fungus", "Phaeomoniella chlamydospora and others", 1,
        ("Esca (black measles) of grape", ["Yellow or red stripes between green veins like a tiger pattern", "Small dark spots on the berries", "A branch can dry suddenly in hot weather"], "Several fungi live inside the wood for years. They enter through pruning cuts."),
        ("আঙুরের এসকা রোগ", ["সবুজ শিরার মাঝে বাঘের ডোরার মতো হলুদ বা লাল দাগ", "আঙুরে ছোট কালচে দাগ", "গরমে হঠাৎ একটি ডাল শুকিয়ে যেতে পারে"], "কয়েক ধরনের ছত্রাক বহু বছর কাঠের ভেতরে থাকে। ছাঁটাইয়ের কাটা অংশ দিয়ে ঢোকে।"),
        [("Mark the plant and prune it last.", "গাছটি চিহ্নিত করুন এবং সবার শেষে ছাঁটাই করুন।"), ("Cut back to clean wood or replace the plant. There is no sure cure.", "সুস্থ কাঠ পর্যন্ত কেটে দিন বা গাছ বদলে দিন। এর নিশ্চিত চিকিৎসা নেই।")],
        [("Prune in dry weather and protect large cuts.", "শুকনো আবহাওয়ায় ছাঁটাই করুন এবং বড় কাটা অংশ ঢেকে দিন।"), "tools", "seed"]),
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": D("grape", "fungus", "Pseudocercospora vitis", 2,
        ("Leaf blight of grape", ["Dark brown spots without a clear shape", "Spots join and the leaf dries", "Leaves fall early late in the season"], "The fungus spreads in warm and humid weather when leaves stay wet."),
        ("আঙুরের পাতা ঝলসানো রোগ", ["অনিয়মিত আকারের গাঢ় বাদামি দাগ", "দাগ জুড়ে গিয়ে পাতা শুকিয়ে যায়", "মৌসুমের শেষে পাতা আগে ঝরে যায়"], "গরম ও আর্দ্র আবহাওয়ায় পাতা ভেজা থাকলে ছত্রাক ছড়ায়।"),
        ["remove", "fungicide"], ["air", "fallen", "base_water"]),
    "Grape___healthy": H("grape"),
    "Orange___Haunglongbing_(Citrus_greening)": D("orange", "bacterium", "Candidatus Liberibacter", 3,
        ("Citrus greening (Huanglongbing)", ["Yellow blotches that differ on the two halves of the leaf", "One yellow branch on a green tree", "Small bitter fruits that stay green"], "Bacteria block the food channels of the tree. A small insect, the citrus psyllid, carries them from tree to tree."),
        ("লেবু জাতীয় গাছের গ্রিনিং রোগ", ["পাতার দুই অর্ধে অসমান হলুদ ছোপ", "সবুজ গাছে একটি হলুদ ডাল", "ছোট, তেতো ফল যা সবুজই থাকে"], "ব্যাকটেরিয়া গাছের খাদ্যনালি বন্ধ করে দেয়। সাইলিড নামের ছোট পোকা গাছ থেকে গাছে এটি ছড়ায়।"),
        [("There is no cure. Tell the agriculture office because it threatens all citrus trees nearby.", "এর চিকিৎসা নেই। কৃষি অফিসে জানান, কারণ এটি আশপাশের সব লেবু জাতীয় গাছের জন্য হুমকি।"), ("Remove a tree with a confirmed infection.", "রোগ নিশ্চিত হলে গাছটি তুলে ফেলুন।")],
        [("Buy only certified healthy seedlings.", "শুধু প্রত্যয়িত সুস্থ চারা কিনুন।"), ("Control the citrus psyllid with the advice of the agriculture officer.", "কৃষি কর্মকর্তার পরামর্শে সাইলিড পোকা দমন করুন।"), "check"]),
    "Peach___Bacterial_spot": D("peach", "bacterium", "Xanthomonas arboricola pv. pruni", 2,
        ("Bacterial spot of peach", ["Small dark spots with corners", "The center falls out and leaves holes", "Leaves turn yellow and fall. Fruit gets small cracks"], "The bacteria live in twigs and leaf buds. Wind and warm rain spread them."),
        ("পীচের ব্যাকটেরিয়াজনিত দাগ রোগ", ["ছোট কোণাকৃতি গাঢ় দাগ", "দাগের মাঝখান খসে ছিদ্র হয়", "পাতা হলুদ হয়ে ঝরে। ফলে ছোট ফাটল হয়"], "ব্যাকটেরিয়া ডাল ও কুঁড়িতে থাকে। বাতাস ও গরম বৃষ্টিতে ছড়ায়।"),
        ["copper", "no_wet"], ["variety", "air", "seed"]),
    "Peach___healthy": H("peach"),
    "Pepper,_bell___Bacterial_spot": D("pepper", "bacterium", "Xanthomonas species", 2,
        ("Bacterial spot of bell pepper", ["Small water soaked spots that turn brown", "Yellow area around the spots", "Leaves fall. Fruit gets rough raised spots"], "The bacteria come with seed and seedlings. Rain splash and wet hands spread them."),
        ("ক্যাপসিকামের ব্যাকটেরিয়াজনিত দাগ রোগ", ["পানিভেজা ছোট দাগ পরে বাদামি হয়", "দাগের চারপাশে হলুদ অংশ", "পাতা ঝরে যায়। ফলে খসখসে উঁচু দাগ হয়"], "বীজ ও চারার সঙ্গে ব্যাকটেরিয়া আসে। বৃষ্টির ছিটা ও ভেজা হাতে ছড়ায়।"),
        ["remove", "copper", "no_wet"], ["seed", "rotate", "base_water"]),
    "Pepper,_bell___healthy": H("pepper"),
    "Potato___Early_blight": D("potato", "fungus", "Alternaria solani", 2,
        ("Early blight of potato", ["Brown spots with rings like a target", "Yellow area around the spots", "Older lower leaves show it first"], "The fungus survives in soil and plant remains. Warm days with dew help it. Weak plants suffer most."),
        ("আলুর আগাম ধসা রোগ", ["লক্ষ্যবস্তুর মতো বলয়যুক্ত বাদামি দাগ", "দাগের চারপাশে হলুদ অংশ", "প্রথমে নিচের পুরোনো পাতায় দেখা যায়"], "ছত্রাকটি মাটি ও গাছের অবশিষ্টাংশে বেঁচে থাকে। গরম দিন ও শিশিরে বাড়ে। দুর্বল গাছ বেশি আক্রান্ত হয়।"),
        ["remove", "fungicide"], ["rotate", ("Feed the plants well and do not let the soil dry out.", "গাছে সুষম সার দিন এবং মাটি শুকিয়ে যেতে দেবেন না।"), "seed"]),
    "Potato___Late_blight": D("potato", "oomycete", "Phytophthora infestans", 3,
        ("Late blight of potato", ["Dark wet looking patches that grow fast", "White mould on the lower side in the morning", "Whole plants rot with a bad smell. Tubers rot too"], "The germ spreads with wind and rain. Cool nights, fog and wet leaves are ideal for it. It can destroy a field within days."),
        ("আলুর নাবি ধসা রোগ", ["গাঢ় পানিভেজা দাগ যা দ্রুত বাড়ে", "সকালে পাতার নিচে সাদা ছত্রাক", "পুরো গাছ দুর্গন্ধসহ পচে যায়। আলুও পচে"], "বাতাস ও বৃষ্টিতে জীবাণু ছড়ায়। ঠান্ডা রাত, কুয়াশা ও ভেজা পাতা এর জন্য আদর্শ। কয়েক দিনেই ক্ষেত নষ্ট করতে পারে।"),
        [("Call the agriculture officer today. Neighbours should check their fields too.", "আজই কৃষি কর্মকর্তাকে জানান। প্রতিবেশীদেরও ক্ষেত দেখতে বলুন।"), "remove_plant", "fungicide", ("Stop watering for some days.", "কয়েক দিন সেচ বন্ধ রাখুন।")],
        ["seed", "variety", ("In foggy weather protect the plants before the first spots appear. Ask the officer how.", "কুয়াশার সময় দাগ দেখা দেওয়ার আগেই গাছ রক্ষা করুন। কীভাবে তা কর্মকর্তার কাছে জেনে নিন।")]),
    "Potato___healthy": H("potato"),
    "Raspberry___healthy": H("raspberry"),
    "Soybean___healthy": H("soybean"),
    "Squash___Powdery_mildew": D("squash", "fungus", "Podosphaera xanthii", 2,
        ("Powdery mildew of squash", ["White powder spots on both sides of the leaf", "The spots join and cover the leaf", "Leaves turn yellow and dry"], "The spores fly with the wind. Warm weather, shade and dense plants help the disease."),
        ("মিষ্টিকুমড়া জাতীয় ফসলের পাউডারি মিলডিউ", ["পাতার দুই পাশে সাদা পাউডারের মতো দাগ", "দাগ জুড়ে পুরো পাতা ঢেকে যায়", "পাতা হলুদ হয়ে শুকিয়ে যায়"], "বাতাসে জীবাণু ওড়ে। গরম আবহাওয়া, ছায়া ও ঘন গাছে রোগ বাড়ে।"),
        ["remove", ("Ask the agriculture officer about a sulphur product. Do not use sulphur in strong heat.", "সালফার জাতীয় ওষুধ সম্পর্কে কৃষি কর্মকর্তাকে জিজ্ঞাসা করুন। প্রচণ্ড গরমে সালফার দেবেন না।")], ["air", "variety", "check"]),
    "Strawberry___Leaf_scorch": D("strawberry", "fungus", "Diplocarpon earlianum", 2,
        ("Leaf scorch of strawberry", ["Many small purple spots", "Spots join and the leaf looks burnt", "Leaf edges curl up"], "The fungus survives in old leaves. Rain and overhead watering spread it."),
        ("স্ট্রবেরির পাতা পোড়া রোগ", ["অনেক ছোট বেগুনি দাগ", "দাগ জুড়ে পাতা পোড়া দেখায়", "পাতার কিনারা উপরের দিকে কুঁকড়ে যায়"], "ছত্রাকটি পুরোনো পাতায় বেঁচে থাকে। বৃষ্টি ও উপর থেকে পানি দিলে ছড়ায়।"),
        ["remove", "fungicide"], ["mulch", "base_water", "air"]),
    "Strawberry___healthy": H("strawberry"),
    "Tomato___Bacterial_spot": D("tomato", "bacterium", "Xanthomonas species", 2,
        ("Bacterial spot of tomato", ["Many small dark spots, often wet looking", "Yellow leaves with dry edges", "Small rough spots on the fruit"], "The bacteria come with seed and seedlings. Warm rain and wet hands spread them."),
        ("টমেটোর ব্যাকটেরিয়াজনিত দাগ রোগ", ["অনেক ছোট গাঢ় দাগ, প্রায়ই পানিভেজা", "পাতা হলুদ ও কিনারা শুকনো", "ফলে ছোট খসখসে দাগ"], "বীজ ও চারার সঙ্গে ব্যাকটেরিয়া আসে। গরম বৃষ্টি ও ভেজা হাতে ছড়ায়।"),
        ["remove", "copper", "no_wet"], ["seed", "rotate", "base_water"]),
    "Tomato___Early_blight": D("tomato", "fungus", "Alternaria solani", 2,
        ("Early blight of tomato", ["Brown spots with rings like a target", "Yellow area around the spots", "Lower leaves show it first"], "The fungus survives in soil and plant remains. Rain splash carries it to the lower leaves."),
        ("টমেটোর আগাম ধসা রোগ", ["লক্ষ্যবস্তুর মতো বলয়যুক্ত বাদামি দাগ", "দাগের চারপাশে হলুদ অংশ", "প্রথমে নিচের পাতায় দেখা যায়"], "ছত্রাকটি মাটি ও গাছের অবশিষ্টাংশে থাকে। বৃষ্টির ছিটায় নিচের পাতায় পৌঁছায়।"),
        ["remove", "fungicide"], ["mulch", "rotate", "air"]),
    "Tomato___Late_blight": D("tomato", "oomycete", "Phytophthora infestans", 3,
        ("Late blight of tomato", ["Large dark wet looking patches", "White mould on the lower side in humid weather", "Brown firm patches on the fruit"], "The same germ attacks potato. It spreads with wind and rain in cool and wet weather."),
        ("টমেটোর নাবি ধসা রোগ", ["বড় গাঢ় পানিভেজা দাগ", "আর্দ্র আবহাওয়ায় পাতার নিচে সাদা ছত্রাক", "ফলে শক্ত বাদামি দাগ"], "একই জীবাণু আলুও আক্রমণ করে। ঠান্ডা ও ভেজা আবহাওয়ায় বাতাস ও বৃষ্টিতে ছড়ায়।"),
        [("Call the agriculture officer today. Check potato fields nearby too.", "আজই কৃষি কর্মকর্তাকে জানান। কাছের আলু ক্ষেতও দেখুন।"), "remove_plant", "fungicide"],
        ["air", "base_water", ("Do not plant tomato next to potato.", "আলুর পাশে টমেটো লাগাবেন না।")]),
    "Tomato___Leaf_Mold": D("tomato", "fungus", "Passalora fulva", 2,
        ("Leaf mold of tomato", ["Pale yellow patches on the upper side", "Olive green to gray mould under the patches", "Leaves curl and dry"], "The fungus grows in very humid air, often in tunnels and greenhouses."),
        ("টমেটোর পাতার ছাঁচ রোগ", ["পাতার উপরে ফ্যাকাশে হলুদ ছোপ", "ছোপের নিচে জলপাই সবুজ থেকে ধূসর ছত্রাক", "পাতা কুঁকড়ে শুকিয়ে যায়"], "খুব আর্দ্র বাতাসে ছত্রাক জন্মায়, বিশেষ করে টানেল ও গ্রিনহাউসে।"),
        [("Open the tunnel or greenhouse so that the air gets dry.", "টানেল বা গ্রিনহাউস খুলে দিন যাতে বাতাস শুকনো হয়।"), "remove", "fungicide"], ["air", "base_water", "variety"]),
    "Tomato___Septoria_leaf_spot": D("tomato", "fungus", "Septoria lycopersici", 2,
        ("Septoria leaf spot of tomato", ["Many small round spots with a gray center and dark edge", "Tiny black dots in the center", "Lower leaves turn yellow and fall"], "The fungus survives on plant remains and weeds. Rain splash spreads it upwards."),
        ("টমেটোর সেপ্টোরিয়া পাতার দাগ রোগ", ["ধূসর কেন্দ্র ও গাঢ় কিনারাসহ অনেক ছোট গোল দাগ", "দাগের মাঝে খুব ছোট কালো বিন্দু", "নিচের পাতা হলুদ হয়ে ঝরে যায়"], "ছত্রাকটি গাছের অবশিষ্টাংশ ও আগাছায় বেঁচে থাকে। বৃষ্টির ছিটায় উপরের দিকে ছড়ায়।"),
        ["remove", "fungicide"], ["mulch", "rotate", "weeds"]),
    "Tomato___Spider_mites Two-spotted_spider_mite": D("tomato", "mite", "Tetranychus urticae", 2,
        ("Spider mites on tomato", ["Many tiny pale dots on the leaf", "Fine webs under the leaf", "Leaves look dusty, turn yellow and dry"], "Tiny mites suck the leaf from below. Hot and dry weather helps them. This is a pest and not an infection."),
        ("টমেটোর লাল মাকড়", ["পাতায় অসংখ্য ক্ষুদ্র ফ্যাকাশে বিন্দু", "পাতার নিচে সূক্ষ্ম জাল", "পাতা ধুলোমাখা দেখায়, হলুদ হয়ে শুকিয়ে যায়"], "ক্ষুদ্র মাকড় পাতার নিচ থেকে রস চোষে। গরম ও শুকনো আবহাওয়ায় বাড়ে। এটি পোকাজাতীয় আক্রমণ, জীবাণুর রোগ নয়।"),
        [("Wash the underside of the leaves with a strong water spray in the morning.", "সকালে জোরে পানি ছিটিয়ে পাতার নিচের দিক ধুয়ে দিন।"), "remove", ("If it goes on ask for an approved mite killer. A normal insect spray can make it worse.", "না কমলে অনুমোদিত মাকড়নাশক সম্পর্কে জেনে নিন। সাধারণ কীটনাশকে সমস্যা বাড়তে পারে।")],
        [("Do not let the plants dry out.", "গাছকে পানির অভাবে পড়তে দেবেন না।"), "weeds", "check"]),
    "Tomato___Target_Spot": D("tomato", "fungus", "Corynespora cassiicola", 2,
        ("Target spot of tomato", ["Small brown spots that grow into rings", "Light brown center with a dark edge", "Sunken spots on the fruit"], "The fungus lives on plant remains. Warm and wet weather with dense plants helps it."),
        ("টমেটোর টার্গেট স্পট রোগ", ["ছোট বাদামি দাগ বড় হয়ে বলয় তৈরি করে", "হালকা বাদামি কেন্দ্র ও গাঢ় কিনারা", "ফলে দেবে যাওয়া দাগ"], "ছত্রাকটি গাছের অবশিষ্টাংশে থাকে। ঘন গাছে গরম ও ভেজা আবহাওয়ায় বাড়ে।"),
        ["remove", "fungicide"], ["air", "residue", "base_water"]),
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": D("tomato", "virus", "Tomato yellow leaf curl virus", 3,
        ("Yellow leaf curl virus of tomato", ["Small leaves that curl upwards", "Yellow leaf edges", "The plant stays short and the flowers fall"], "A virus that the whitefly carries from plant to plant. It does not spread by touch."),
        ("টমেটোর হলুদ পাতা কোঁকড়ানো ভাইরাস", ["ছোট পাতা উপরের দিকে কুঁকড়ে যায়", "পাতার কিনারা হলুদ", "গাছ খাটো থাকে এবং ফুল ঝরে যায়"], "এটি একটি ভাইরাস যা সাদা মাছি গাছ থেকে গাছে ছড়ায়। ছোঁয়ায় ছড়ায় না।"),
        ["no_cure", "remove_plant", ("Hang yellow sticky traps to catch whiteflies.", "সাদা মাছি ধরতে হলুদ আঠালো ফাঁদ ঝুলিয়ে দিন।")],
        [("Protect seedlings with a fine net.", "সূক্ষ্ম জাল দিয়ে চারা ঢেকে রাখুন।"), "variety", "weeds"]),
    "Tomato___Tomato_mosaic_virus": D("tomato", "virus", "Tomato mosaic virus", 2,
        ("Tomato mosaic virus", ["Light and dark green pattern on the leaves", "Narrow or twisted leaves", "Less fruit and brown marks inside it"], "The virus spreads by touch: hands, tools, clothes and seed. It can also come from tobacco."),
        ("টমেটোর মোজাইক ভাইরাস", ["পাতায় হালকা ও গাঢ় সবুজের ছোপ", "সরু বা মোচড়ানো পাতা", "ফল কম হয় এবং ভেতরে বাদামি দাগ থাকে"], "ভাইরাসটি ছোঁয়ায় ছড়ায়: হাত, যন্ত্রপাতি, কাপড় ও বীজ থেকে। তামাক থেকেও আসতে পারে।"),
        ["no_cure", "remove_plant", "tools"], ["seed", "variety", ("Do not smoke or use tobacco near the plants.", "গাছের কাছে ধূমপান বা তামাক ব্যবহার করবেন না।")]),
    "Tomato___healthy": H("tomato"),
}

KEYS = list(DATA)


def _lang():
    return 1 if (get_language() or "en").startswith("bn") else 0


def _steps(items, i):
    return [(S[x] if isinstance(x, str) else x)[i] for x in items]


def get(key):
    """All texts of one class in the language of the page."""
    d, i = DATA[key], _lang()
    name, signs, cause = d["bn" if i else "en"]
    healthy = d["kind"] == "healthy"
    crop = CROPS[d["crop"]][i]
    title = (f"সুস্থ {crop} পাতা" if i else f"Healthy {CROPS[d['crop']][0].split(' (')[0].lower()} leaf") if healthy else name
    return dict(key=key, slug=SLUGS[key], crop=d["crop"], crop_name=crop, name=title, short=name, healthy=healthy, kind=d["kind"], kind_name=KINDS[d["kind"]][i],
                agent=d["agent"], speed=d["speed"], speed_text=SPEED[d["speed"]][i], signs=signs, cause=cause, now=_steps(d["now"], i), prevent=_steps(d["prevent"], i))


SLUGS = {k: slugify(f"{v['crop']} healthy" if v["kind"] == "healthy" else v["en"][0] if v["crop"] in v["en"][0].lower() else f"{v['crop']} {v['en'][0]}") for k, v in DATA.items()}
BY_SLUG = {v: k for k, v in SLUGS.items()}


def crops():
    """The 14 crops with their classes."""
    i, out = _lang(), []
    for key, names in CROPS.items():
        classes = [get(k) for k, v in DATA.items() if v["crop"] == key]
        out.append(dict(key=key, name=names[i], classes=classes, diseases=[c for c in classes if not c["healthy"]]))
    return out


# Classes without a photo in the PlantDoc field test of the paper (used until model_info.json is there)
NOT_FIELD_TESTED = {
    "Apple___Black_rot", "Cherry_(including_sour)___Powdery_mildew", "Corn_(maize)___healthy", "Grape___Esca_(Black_Measles)",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)", "Orange___Haunglongbing_(Citrus_greening)", "Peach___Bacterial_spot",
    "Potato___healthy", "Strawberry___Leaf_scorch", "Tomato___Target_Spot",
}
