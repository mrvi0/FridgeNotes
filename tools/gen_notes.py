#!/usr/bin/env python3
"""Generate ~200 unique fridge-note bodies into UI_EN.txt / UI_RU.txt."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_EN = ROOT / "common/media/lua/shared/Translate/EN/UI_EN.txt"
OUT_RU = ROOT / "common/media/lua/shared/Translate/RU/UI_RU.txt"

# (en, ru) — keep unique; escape only what PZ UI tables need (" -> ')
NOTES: list[tuple[str, str]] = [
    # Shopping / lists
    ("Milk, eggs, bread. Don't forget the dog food this time.", "Молоко, яйца, хлеб. И корм для собаки — на этот раз не забудь."),
    ("Shopping: butter, OJ, bandaids, batteries.", "Купить: масло, сок, пластыри, батарейки."),
    ("List: pasta, sauce, coffee, toilet paper (2 packs).", "Список: паста, соус, кофе, туалетная бумага (2 упаковки)."),
    ("Need: cheese, crackers, apples, dish soap.", "Нужно: сыр, крекеры, яблоки, средство для посуды."),
    ("Get mayo. Real mayo. Not that light stuff.", "Купи майонез. Настоящий. Не этот light."),
    ("Ice cream if it's on sale. Mint chip only.", "Мороженое, если по акции. Только мятный чип."),
    ("Cereal, milk, bananas. Kids eat like wolves.", "Хлопья, молоко, бананы. Дети жрут как волки."),
    ("Pickles are almost gone. Get the spicy ones.", "Огурцы почти кончились. Бери острые."),
    ("Coffee filters + ground coffee. We are dying.", "Фильтры и молотый кофе. Мы умираем."),
    ("Yogurt (plain), honey, oats. No more sugary cups.", "Йогурт (натуральный), мёд, овсянка. Хватит сладких стаканчиков."),
    ("Bacon ends Friday. Stock up before the weekend rush.", "Бекон кончится в пятницу. Запасись до выходных."),
    ("Cat food: the salmon one. She refuses chicken now.", "Корм кошке: с лососем. Курицу больше не ест."),
    ("Flour, sugar, yeast — Mom's bread recipe this Sunday.", "Мука, сахар, дрожжи — в воскресенье хлеб по рецепту мамы."),
    ("Soda for the game. And those twisted chips.", "Газировка к матчу. И те кручёные чипсы."),
    ("Replace the ketchup. This bottle is mostly water.", "Замени кетчуп. В этой бутылке одна вода."),
    ("Frozen pizza ×2. I am not cooking after work.", "Замороженная пицца ×2. После работы не готовлю."),
    ("Orange juice WITHOUT pulp. You know why.", "Апельсиновый сок БЕЗ мякоти. Ты знаешь почему."),
    ("Tea bags (earl grey), lemon, honey for Dad's throat.", "Чай (earl grey), лимон, мёд для горла папы."),
    ("Buy soy sauce. The bottle on the door is empty.", "Купи соевый соус. Бутылка на дверце пустая."),
    ("Napkins, paper towels, trash bags. Boring but needed.", "Салфетки, бумажные полотенца, мешки. Скучно, но надо."),
    # Family / kids
    ("TOMMY — your lunch is on the second shelf. Love, Dad.", "ТОММИ — твой обед на второй полке. Люблю, папа."),
    ("Sarah — stop drinking my Diet Coke. Seriously.", "Сара — хватит пить мою Diet Coke. Серьёзно."),
    ("Kids at Grandma's until this blows over. Love you.", "Дети у бабушки, пока это не уляжется. Люблю."),
    ("Happy birthday, love. Cake is behind the ketchup.", "С днём рождения, родной. Торт за кетчупом."),
    ("Emma: no cookies before dinner. I counted them.", "Эмма: никаких печений до ужина. Я считала."),
    ("Jake's soccer snacks in the blue bag. Don't eat them.", "Перекус Джейка на футбол в синей сумке. Не трогай."),
    ("Packed lunches labeled M/T/W. Don't mix them up.", "Ланчи подписаны Пн/Вт/Ср. Не перепутай."),
    ("Baby bottles on the top shelf. Sterilized already.", "Бутылочки на верхней полке. Уже простерилизованы."),
    ("Your science fair leftovers smell. Throw them out, Alex.", "Алекс, остатки с научной ярмарки воняют. Выкинь."),
    ("Movie night popcorn is HIDDEN. Ask Mom.", "Попкорн к кино спрятан. Спроси маму."),
    ("Lily's allergy: NO peanuts in this fridge. Ever.", "Аллергия Лили: НИКАКОГО арахиса в этом холодильнике."),
    ("Report cards on the fridge door. Sign them tonight.", "Табели на дверце. Подпишите сегодня вечером."),
    ("Teenagers: if you drink the last milk, replace it.", "Подростки: выпили последнее молоко — купите новое."),
    ("Drawing from Max taped here. Do not throw away.", "Рисунок Макса приклеен. Не выбрасывать."),
    ("Practice recital cupcakes — do not touch until Saturday.", "Капкейки на концерт — не трогать до субботы."),
    # Gone out / logistics
    ("Gone to Louisville for Mom. Back Thursday. Key under the frog.", "Уехала в Луисвилл к маме. Вернусь в четверг. Ключ под лягушкой."),
    ("If I'm not home by 8, call Aunt May. —Jen", "Если меня нет дома к 8 — звони тёте Мэй. —Джен"),
    ("We're at the West Point clinic. Take the blue cooler.", "Мы в клинике Вест-Пойнта. Возьми синий холодильник."),
    ("Gone for smokes. 10 minutes. Door unlocked — sorry.", "За сигаретами. 10 минут. Дверь не закрыта — извини."),
    ("At work late. Leftovers labeled 'YOU'. —M", "Задержусь на работе. Остатки с подписью «ТЕБЕ». —М"),
    ("Fishing with Bill. Back before dark. Feed the dog.", "На рыбалке с Биллом. Вернусь до темна. Покорми собаку."),
    ("Parent-teacher night. Dinner in the oven at 6:30.", "Родительское собрание. Ужин в духовке в 6:30."),
    ("Hospital visiting hours end at 8. Don't wait up.", "В больнице до 8. Не жди."),
    ("Road trip to Muldraugh. Fridge is yours. Be nice.", "Поездка в Малдро. Холодильник твой. Веди себя хорошо."),
    ("Shift swap — home around midnight. Pizza money on counter.", "Подмена смены — дома около полуночи. Деньги на пиццу на столе."),
    ("At the shelter helping. Keys with neighbor Sue.", "Помогаю в приюте. Ключи у соседки Сью."),
    ("Church potluck — took the casserole. Back by 3.", "Церковный обед — забрала запеканку. Вернусь к 3."),
    ("Court date 9am. Wish me luck. Sandwich in foil.", "Суд в 9. Пожелай удачи. Сэндвич в фольге."),
    ("Gym then groceries. Don't start dinner without me.", "Зал, потом магазин. Не начинай ужин без меня."),
    ("Overnight at Rosewood. Text when you get this.", "Ночую в Роузвуде. Напиши, когда прочтёшь."),
    # Food warnings / kitchen
    ("Leftover chili: reheat. Do NOT feed to the cat.", "Остатки чили: разогрей. Коту НЕ давать."),
    ("The meat smells weird. Throw it out. I mean it.", "Мясо странно пахнет. Выкинь. Я серьёзно."),
    ("Use the frozen peas for your knee. Back from work late.", "Замороженный горошек на колено. С работы поздно."),
    ("Open yogurt is mine. Dated Tuesday. Hands off.", "Открытый йогурт мой. Дата — вторник. Не трогать."),
    ("Defrost the chicken for tomorrow. In the sink, not the counter.", "Разморозь курицу на завтра. В раковине, не на столе."),
    ("That casserole is for Mom. Touch it and die. Love you.", "Запеканка для мамы. Тронешь — умрёшь. Люблю."),
    ("Mayo expired last month. I left it as a warning.", "Майонез просрочен с прошлого месяца. Оставила как предупреждение."),
    ("Soup is hot. Cool before fridge or we fight again.", "Суп горячий. Остуди перед холодильником, или снова ссора."),
    ("Freezer inventory on the notepad. Update it.", "Опись морозилки на блокноте. Обнови."),
    ("Do not microwave the foil leftovers. Learn once.", "Не греть остатки в фольге в микроволновке. Учись."),
    ("Eggs are farm-fresh. Bottom shelf, left.", "Яйца свежие с фермы. Нижняя полка, слева."),
    ("Marinating steak — leave the bag alone until Friday.", "Стейк маринуется — пакет не трогать до пятницы."),
    ("Sourdough starter: feed me or I die. —The Jar", "Закваска: покорми меня или я умру. —Банка"),
    ("Leftover fish = tomorrow's lunch OR trash. Choose wisely.", "Остатки рыбы = обед завтра ИЛИ мусор. Решай."),
    ("Butter dish is empty. Magician needed.", "Маслёнка пуста. Нужен фокусник."),
    # Outbreak / tension
    ("Power keeps flickering. Use the ice first.", "Свет мигает. Сначала используй лёд."),
    ("If you hear sirens, stay inside. Wait for me. —M", "Услышишь сирены — сиди дома. Жди меня. —М"),
    ("Don't open for anyone in a uniform. Trust me.", "Не открывай никому в форме. Поверь."),
    ("Generator fuel in the garage. Don't siphon the car.", "Топливо для генератора в гараже. Не сливай с машины."),
    ("Water still good. Boil if brown. Love, Dad.", "Вода пока нормальная. Если бурая — кипяти. Люблю, папа."),
    ("Radio says stay indoors. I left you sandwiches.", "По радио — не выходить. Оставила тебе сэндвичи."),
    ("If I'm not back by morning, go to Uncle Ray's.", "Если меня нет к утру — к дяде Рэю."),
    ("Keep the freezer shut. Every second counts now.", "Не открывай морозилку. Теперь каждая секунда важна."),
    ("Took the antibiotics. Rest are for you if needed.", "Забрала антибиотики. Остальные тебе, если надо."),
    ("Barricade list on the table. Food first, then wood.", "Список баррикад на столе. Сначала еда, потом доски."),
    ("Neighbors left. Their eggs are in our fridge. Fair trade.", "Соседи уехали. Их яйца у нас. Честный обмен."),
    ("Sirens all night. Eat what spoils first.", "Сирены всю ночь. Ешь то, что портится первым."),
    ("I saw something on the highway. Stay away from Main.", "Я видел что-то на трассе. Держись подальше от Мэйн."),
    ("Phone lines dead. Note is all I've got. Be safe.", "Телефон мёртв. Осталась только записка. Береги себя."),
    ("Gas station closed. We have three days of food. Plan.", "Заправка закрыта. Еды на три дня. Думай."),
    ("If the power dies for good, eat the ice cream. Priorities.", "Если свет отключат насовсем — ешь мороженое. Приоритеты."),
    ("Took the hunting rifle. Left you the canned stew.", "Взял охотничье ружьё. Тебе оставил тушёнку."),
    ("Do not go to the mall. Please. —Anna", "Не ходи в молл. Пожалуйста. —Анна"),
    ("Checkpoint on the bridge. They turned us back. Home stocked.", "КПП на мосту. Нас развернули. Дома запас есть."),
    ("Ash on the wind from the east. Windows closed.", "Пепел с востока. Окна закрыты."),
    # Roommate / couple / anger / love
    ("Rent is in the cookie jar. Don't spend it on beer.", "Квартплата в банке с печеньем. Не спусти на пиво."),
    ("BBQ Sunday if the roads stay open. Bring chairs.", "Барбекю в воскресенье, если дороги открыты. Принеси стулья."),
    ("You left dishes again. This is your final fridge notice.", "Опять посуда. Это последнее предупреждение на холодильнике."),
    ("I love you. Also buy milk. Both are true. —Sam", "Люблю тебя. И купи молоко. Оба факта верны. —Сэм"),
    ("We need to talk about the leftover pizza policy.", "Нам надо поговорить о политике остатков пиццы."),
    ("Sorry about last night. Made your favorite pasta.", "Прости за вчера. Сварила твою любимую пасту."),
    ("Date night Friday. Champagne is chilling. No peeking.", "Свидание в пятницу. Шампанское охлаждается. Не подглядывай."),
    ("Your mother called. Three times. Call her back.", "Твоя мама звонила. Три раза. Перезвони."),
    ("Split the groceries 50/50 this month. Tracking on the pad.", "Продукты 50/50 в этом месяце. Учёт на блокноте."),
    ("If you finish the ice cream, you buy the next pint.", "Доел мороженое — покупаешь следующую упаковку."),
    ("Anniversary leftovers in the gold box. Romantic, right?", "Остатки с годовщины в золотой коробке. Романтично?"),
    ("Stop rearranging my shelf. Chaos is organized. —K", "Хватит переставлять мою полку. Хаос упорядочен. —К"),
    ("Moved out. Took my beer. Left you the mustard. Bye.", "Съехал. Пиво забрал. Горчицу оставил. Пока."),
    ("Therapy homework: write something kind. You matter. Eat well.", "Домашка из терапии: напиши что-то доброе. Ты важен. Ешь нормально."),
    ("Proposal practice dinner ingredients inside. Shh.", "Ингредиенты ужина для репетиции предложения внутри. Тсс."),
    # Work / office fridge style (still on home fridge)
    ("Office leftovers brought home. Label says 'Mike'. Not ours?", "Остатки с работы. Надпись «Mike». Не наши?"),
    ("Shift meal prep: Mon–Fri boxes. Don't raid Thursday.", "Ланчбоксы на Пн–Пт. Четверг не грабь."),
    ("Tips jar cash bought these steaks. Celebrate quietly.", "На чаевые куплены стейки. Празднуем тихо."),
    ("Night shift breakfast is the burrito. Alarm at 5.", "Завтрак после ночной — буррито. Будильник на 5."),
    ("Client meeting snacks — do not eat before Thursday noon.", "Снеки для встречи с клиентом — не есть до полудня четверга."),
    # Medical / care
    ("Insulin in the butter shelf. Keep cold. Important.", "Инсулин на полке с маслом. Держать в холоде. Важно."),
    ("Meds behind the jam. Morning dose already taken.", "Лекарства за вареньем. Утреннюю дозу уже принял."),
    ("Broth for when you feel sick. Heat gently.", "Бульон на случай, если плохо. Греть осторожно."),
    ("Ice pack in freezer door. Ankle still swollen?", "Пакет со льдом в дверце морозилки. Лодыжка ещё опухшая?"),
    ("Doctor said more protein. Chicken ready to cook.", "Врач сказал больше белка. Курица готова к готовке."),
    ("Prenatal vitamins next to the OJ. Don't skip.", "Витамины для беременных рядом с соком. Не пропускай."),
    ("Liquid diet day — shakes on middle shelf. Hang in there.", "День жидкой диеты — коктейли на средней полке. Держись."),
    # Money / practical
    ("Coupon for turkey expires Sunday. Use it.", "Купон на индейку до воскресенья. Используй."),
    ("Budget week: beans and rice. Fancy stuff next payday.", "Неделя экономии: фасоль и рис. Вкусности после зарплаты."),
    ("Emergency cash under the vegetable drawer. Only emergency.", "Запасные деньги под ящиком для овощей. Только ЧП."),
    ("Paid the electric bill. Celebrate with the good cheese.", "Свет оплачен. Празднуем хорошим сыром."),
    ("Returned bottles → beer money. Fair.", "Сдал бутылки → деньги на пиво. Честно."),
    # Neighbors / community
    ("Mrs. Hale dropped off pie. Thank her tomorrow.", "Миссис Хейл принесла пирог. Поблагодари завтра."),
    ("Block party salad in the big bowl. Bring tongs.", "Салат на вечеринку двора в большой миске. Возьми щипцы."),
    ("Borrowed eggs from next door. Replace by Friday.", "Одолжили яйца у соседей. Вернуть до пятницы."),
    ("HOA meeting snacks — store-bought is fine, they said.", "Снеки на собрание ТСЖ — покупные нормально, сказали."),
    ("Welcome basket for new neighbors. Cookies on top shelf.", "Корзина приветствия новым соседям. Печенье на верхней полке."),
    # Humor / weird
    ("The fridge light knows what you did. Put the cake back.", "Лампочка холодильника всё видит. Верни торт."),
    ("This is not a snack zone. This is a negotiation zone.", "Это не зона перекусов. Это зона переговоров."),
    ("If found empty: the ghost of leftover lasagna did it.", "Если пусто: это призрак оставшейся лазаньи."),
    ("Naming the mold is not a science project. Clean me.", "Давать имена плесени — не научный проект. Помой меня."),
    ("Congrats, you opened me. Now close me. Energy bills exist.", "Поздравляю, ты открыл меня. Теперь закрой. Счета за свет существуют."),
    ("Secret compartment? No. Just sad lettuce.", "Секретный отсек? Нет. Просто грустный салат."),
    ("Do not feed after midnight. Especially the chili.", "Не кормить после полуночи. Особенно чили."),
    ("Fridge rules: 1) Label it 2) Date it 3) Fear Mom", "Правила холодильника: 1) Подпиши 2) Датируй 3) Бойся маму"),
    ("Plot twist: the mustard expired in 1992. Still here.", "Поворот: горчица просрочена с 1992. Всё ещё здесь."),
    ("I contain multitudes. And one very old onion.", "Во мне множество миров. И одна очень старая луковица."),
    # Seasonal / holidays
    ("Thanksgiving brine in the bucket. Do not drink.", "Рассол на День благодарения в ведре. Не пить."),
    ("Christmas cookies for Santa — kids, this means you too.", "Рождественское печенье для Санты — дети, это и про вас."),
    ("Halloween candy triage: good / okay / Dad's.", "Разбор хэллоуинских конфет: хорошие / норм / папины."),
    ("New Year's champagne — after midnight only.", "Новогоднее шампанское — только после полуночи."),
    ("Easter eggs dyed. Real eggs also in carton. Don't confuse.", "Пасхальные яйца покрашены. Настоящие тоже в лотке. Не перепутай."),
    ("July 4th ribs marinating. Invite the Petersons?", "Рёбра к 4 июля маринуются. Позвать Питерсонов?"),
    ("Valentine dinner ingredients. Spoiler: steak.", "Ингредиенты ужина на Валентинов день. Спойлер: стейк."),
    ("Super Bowl seven-layer dip. Guacamole last.", "Дип из семи слоёв к Супербоулу. Гуакамоле в конце."),
    # Knox / locations
    ("Rosewood run for meds. Back with soup hopefully.", "В Роузвуд за лекарствами. Вернусь, надеюсь, с супом."),
    ("Riverside market had no chicken. Got beans instead.", "На рынке Риверсайда не было курицы. Взяла фасоль."),
    ("Muldraugh diner leftovers — surprisingly edible.", "Остатки из забегаловки Малдро — на удивление съедобно."),
    ("West Point blackout last night. Check the milk.", "В Вест-Пойнте ночью отключали свет. Проверь молоко."),
    ("Louisville traffic insane. Ate a granola bar in the car.", "В Луисвилле пробки ад. Съела батончик в машине."),
    ("Echo Creek farm eggs — wash before fridge next time.", "Яйца с фермы Эхо-Крик — в следующий раз мой перед холодильником."),
    ("Brandenburg cousins sent sausage. Try with mustard.", "Кузены из Бранденбурга прислали колбасу. Попробуй с горчицей."),
    ("March Ridge cafeteria stole my lunch again. Home food safer.", "В столовке March Ridge опять украли обед. Домашняя еда безопаснее."),
    # More lists / mundane (pad to ~200 with distinct lines)
    ("Mustard, relish, hot dogs. Ballgame Saturday.", "Горчица, релиш, хот-доги. Матч в субботу."),
    ("Replace baking soda in the fridge. It stopped working.", "Замени соду в холодильнике. Перестала помогать."),
    ("Leftover birthday cake: freeze half or we regret it.", "Остатки торта: половину в морозилку, иначе пожалеем."),
    ("Herb butter for the corn. Recipe on the notepad.", "Травяное масло для кукурузы. Рецепт на блокноте."),
    ("Smoothie stuff: spinach, berries, yogurt. Blend, don't think.", "Для смузи: шпинат, ягоды, йогурт. Взбей и не думай."),
    ("Deli turkey for sandwiches all week. Rotate the stack.", "Индейка из кулинарии на сэндвичи на неделю. Перекладывай."),
    ("Pick up prescription AND groceries. One trip.", "Забери рецепт И продукты. Одним рейсом."),
    ("No more energy drinks. Water exists. Love, future you.", "Хватит энергетиков. Вода существует. Любит будущий ты."),
    ("Tofu experiment night. Wish us luck.", "Вечер эксперимента с тофу. Пожелай удачи."),
    ("Corn on the cob — husk before fridge next time. Please.", "Кукуруза — в следующий раз чисти до холодильника. Пожалуйста."),
    ("Jar of fat for gravy. Granddad style. Don't gag.", "Банка жира для подливки. По-дедовски. Не морщись."),
    ("Kombucha second ferment on the door. Burps are normal.", "Комбуча на дверце — вторая ферментация. Бульканье нормально."),
    ("Meal kit day 3 in the drawer. Follow the card.", "Набор еды, день 3, в ящике. Следуй карточке."),
    ("Sparklers are NOT food. Why were they in here?", "Бенгальские огни — НЕ еда. Почему они были здесь?"),
    ("Bread in the fridge goes stale weird. Counter is fine.", "Хлеб в холодильнике черствеет странно. На столе нормально."),
    ("Homemade stock in mason jars. Label dates matter.", "Домашний бульон в банках. Даты на этикетках важны."),
    ("Veggie drawer is a crime scene. Clean Saturday.", "Ящик для овощей — место преступления. Уборка в субботу."),
    ("Kimchi smell is normal. Panic is optional.", "Запах кимчи — норма. Паника — по желанию."),
    ("Protein powder is not milk. Read the scoop.", "Протеиновый порошок — не молоко. Читай мерную ложку."),
    ("Take-out Friday sealed. Reheat in oven, not microwave.", "Еда на вынос с пятницы закрыта. Греть в духовке, не в СВЧ."),
    ("Apple slices with lemon so they don't brown. Fancy.", "Яблоки с лимоном, чтобы не темнели. Шик."),
    ("Dough rising on the counter, not in here. Move it.", "Тесто подходит на столе, не здесь. Переложи."),
    ("Spare batteries in the butter shelf. Cold = longer life?", "Запасные батарейки на полке с маслом. Холод = дольше живут?"),
    ("Witch hazel in the door for bruises. Not for salad.", "Гамамелис в дверце от синяков. Не для салата."),
    ("Camp cooler pack ice here first, then load food.", "Лёд для кемпингового холодильника сначала сюда, потом еда."),
    ("Swap the water filter reminder: overdue by a week.", "Напоминание профильтровать воду: просрочено на неделю."),
    ("Fermenting hot sauce — do not shake. Seriously.", "Острый соус бродит — не трясти. Серьёзно."),
    ("Baby carrots for snacking. Hummus on second shelf.", "Мини-морковь для перекуса. Хумус на второй полке."),
    ("Leftover curry: rice separate so it survives.", "Остатки карри: рис отдельно, чтобы выжил."),
    ("Cold brew jar: 24 hours then strain. Timer set.", "Банка cold brew: 24 часа, потом процедить. Таймер стоит."),
    ("Cheese board leftovers wrapped. Wine optional.", "Остатки сырной тарелки завёрнуты. Вино по желанию."),
    ("Do not stack heavy jars on the eggs. Physics exists.", "Не ставь тяжёлые банки на яйца. Физика существует."),
    ("Popsicles for after practice. Green ones are mine.", "Фруктовый лёд после тренировки. Зелёные — мои."),
    ("Turkey thawing on bottom shelf. Catch the drips.", "Индейка оттаивает на нижней полке. Следи за подтёками."),
    ("Homemade mayo batch #2. Taste before serving guests.", "Домашний майонез, партия №2. Попробуй до гостей."),
    ("Fridge magnets holding this note: do not steal for school.", "Магниты держат эту записку: в школу не уносить."),
    ("Pack lunch for the bus trip. Cooler bag by the door.", "Собери ланч в автобус. Сумка-холодильник у двери."),
    ("Expired coupons drawer cleaned. Actual food remains.", "Ящик с просроченными купонами почищен. Еда осталась."),
    ("Garlic confit in the jar. Bread is on the counter.", "Конфи из чеснока в банке. Хлеб на столе."),
    ("Sunday roast plan: potatoes already peeled in water.", "План воскресного жаркого: картошка уже очищена в воде."),
    ("If the fridge hums louder, call the landlord. Again.", "Если холодильник гудит громче — звони хозяину. Снова."),
    ("Trail mix portioned for hike. Hands off the chocolate.", "Трейл-микс порциями в поход. Шоколад не трогать."),
    ("Bone broth for dog's upset stomach. Vet approved.", "Костный бульон для собачьего живота. Одобрено ветом."),
    ("Pickled onions for tacos tonight. Lime in the drawer.", "Маринованный лук для тако сегодня. Лайм в ящике."),
    ("Spare house key taped under the fridge. Old trick.", "Запасной ключ от дома подклеен под холодильник. Старый трюк."),
    ("Quiet house tonight. Comfort food in the blue dish.", "Тихий вечер дома. Комфортная еда в синей форме."),
    ("Wrote this instead of texting. Eat something warm.", "Написал вместо сообщения. Съешь что-нибудь тёплое."),
    ("Last note before we lock up. See you on the other side.", "Последняя записка перед тем, как запереться. Увидимся на той стороне."),
    ("Waffle batter overnight in the jug. Flip gently in the morning.", "Тесто для вафель на ночь в кувшине. Утром жарь аккуратно."),
    ("Packed a cooler for the lake. Ice packs already frozen.", "Собрала холодильник на озеро. Хладоэлементы уже заморожены."),
    ("Leftover map on the fridge? No — shopping list under the magnet.", "Карта на холодильнике? Нет — список покупок под магнитом."),
    ("When you read this, smile. Then eat. Then smile again.", "Когда прочтёшь — улыбнись. Потом поешь. Потом снова улыбнись."),
]

assert len(NOTES) >= 200, len(NOTES)
NOTES = NOTES[:200]


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


def write_ui(path: Path, lang: str, bodies: list[str]) -> None:
    lines = [
        f"UI_{lang} = {{",
        '    UI_FN_ReadTitle = "Fridge note",' if lang == "EN" else '    UI_FN_ReadTitle = "Записка с холодильника",',
        '    UI_FN_Take = "Take note",' if lang == "EN" else '    UI_FN_Take = "Снять записку",',
        '    UI_FN_Close = "Close",' if lang == "EN" else '    UI_FN_Close = "Закрыть",',
        (
            '    UI_FN_Body_Fallback = "(The ink has bled. Hard to read.)",'
            if lang == "EN"
            else '    UI_FN_Body_Fallback = "(Чернила расплылись. Трудно прочитать.)",'
        ),
        "",
    ]
    for i, body in enumerate(bodies, start=1):
        lines.append(f'    UI_FN_Body_{i:03d} = "{esc(body)}",')
    lines.append("}")
    lines.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"wrote {path.relative_to(ROOT)} ({len(bodies)} bodies)")


def main() -> None:
    en = [a for a, _ in NOTES]
    ru = [b for _, b in NOTES]
    assert len(set(en)) == len(en), "duplicate EN bodies"
    write_ui(OUT_EN, "EN", en)
    write_ui(OUT_RU, "RU", ru)


if __name__ == "__main__":
    main()
