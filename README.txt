Моя первая попытка написать игру на языке Python с помощью Pygame! Слеплена она из всего, что пришло мне в голову при создании.
Описание игры:
Игра - квест ,идея которой в сочетании игры на реакцию с головоломками и взломом шифров.
Сейчас до конца доделаны третий, четвёртый (финальный) и бонусный уровни игры.
О навигации в недоделанной игре:
Уровни располагаются в жёлтых клетках изначальной локации, по которой передвигается персонаж.
Любое взаимодействие с объектом осуществляется нажатием Enter. 
В изначальной локации, в которую игрок возвращается после каждого пройденного уровня, по нажатию Esc можно закрыть игру.

Первый уровень: отсутствует, сразу возвращает обратно в первую локацию и открывает второй уровень, а также делает возможным прочтение послания в секретной клетке.

Второй уровень: на ранней стадии разработки ,представляет из себя обманку с невозможным поиском пяти ключей в сундуках, заменяющуюся на заготовку истинного второго уровня. Заготовка представляет из себя не интерактивную сцену с двумя спрайтами без персонажа игрока. Чтобы покинуть её, разблокировать послание в новой секретной клетке первой локации и открыть уровень 3 следует нажать Enter.

Третий уровень: полностью готов. Является мини игрой в жанре runner. Цель: дойти до конца уровня, уклоняясь от комет с помощью стрелок влево и вправо. От долгих попыток пройти уровень может начать укачивать, ведь в уровне много мерцающих элементов! В конце уровня присутствуют три диалоговых окна с заготовками под текст - такие окна в дальнейшем предполагаются в конце каждого из уровней, через них будет подаваться игроку основной сюжет игры. Окна пролистываются кнопкой enter.

Четвёртый уровень: готов, но никуда не ведёт, так как финальная сцена, к которой он должен привести не готова. Уровень представляет из себя комнату с терминалом со звуковым сопровождением для ввода кода из 4 цифр, которые можно узнать из секретных клеток первой локации, открывающихся после посещения каждого из уровней.

Бонусный уровень: располагается в центральной клетке первой локации, открывается к посещению после посещения каждого из четырёх основных уровней (центральная клетка никак не подсвечивается, как и секретные клетки с посланиями). Из себя представляет игру на реакцию: для прохождения необходимо вовремя атаковать врага, появляющегося в трёх положениях, (сверху, слева и справа) с помощью нажатия соответствующих кнопок стрелок. В конце уровня открывается сцена с дешифровщиком  шифра "А-1 Я-33", нужным для разгадывания посланий в тайных клетках. (послание имеет структуру: [номер символа в пароле - шифр А-1 Я-33]) После выхода игрока с бонусного уровня, он остаётся пройденным, и при повторном посещении центральной клетки первой локации, игрок попадает на сцену с дешифровщиком.

My first attempt at writing a game in Python using Pygame! It's pieced together from whatever came to my mind during development.
Game Description:
It is a quest game built around the idea of combining reaction-based gameplay with puzzles and cipher cracking. Currently, the third, fourth (final), and bonus levels are fully completed.
Navigation in the Unfinished Game:
Levels are located on the yellow tiles of the starting location where the character moves around. Any interaction with an object is done by pressing Enter. In the starting location—where the player returns after completing each level—you can press Esc to close the game.

Level 1: Missing; it immediately sends you back to the first location, unlocks the second level, and allows you to read a message on a secret tile.

Level 2: In an early stage of development. It acts as a decoy featuring an impossible search for five keys in chests, which then switches to a placeholder for the true second level. This placeholder is a non-interactive scene with two sprites and no player character. To leave it, unlock a message on a new secret tile in the first location, and open Level 3, press Enter.

Level 3: Fully finished. It is a runner mini-game where the goal is to reach the end of the level while dodging comets using the Left and Right arrow keys. Prolonged attempts to beat the level might cause motion sickness due to the many flickering elements! At the end of the level, there are three dialogue boxes with text placeholders—similar boxes are planned for the end of every level to deliver the main story to the player. You can skip through the boxes using Enter.

Level 4: Finished, though it leads nowhere since the final scene it is supposed to trigger isn't ready yet. The level features a room with a voiced terminal for entering a 4-digit code. You can find these digits on the secret tiles in the first location that unlock after visiting each level.

Bonus Level: Located on the central tile of the first location and unlocks after visiting all four main levels (the central tile is not highlighted in any way, just like the secret message tiles). It is a reaction-based game: to beat it, you must attack an enemy appearing in three positions (top, left, and right) on time by pressing the corresponding arrow keys. At the end of the level, a scene opens with an "A-1 Я-33" (Cyrillic alphanumeric) decoder needed to solve the messages on the secret tiles (each message follows the format: [character position in password - A-1 Я-33 cipher]). Once the player exits the bonus level, it remains completed, and revisiting the central tile in the first location will take the player straight to the decoder scene.
