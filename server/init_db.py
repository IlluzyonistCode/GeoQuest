from geoalchemy2.shape import from_shape
from shapely.geometry import Point
from sqlalchemy import text
from app import create_app, db
from models import Achievement, Artifact, Location, Postcard, Quest

LOCATIONS = [
    {
        'name':            'Саратовский музей им. А.Н. Радищева',
        'object_type':     'Музей',
        'era':             'XIX век',
        'description':     (
            'Первый общедоступный художественный музей в провинциальной России, '
            'основанный в 1885 году внуком Радищева — художником А.П. Боголюбовым. '
            'Здание в стиле немецкого ренессанса хранит около 30 000 произведений.'
        ),
        'photo_url':  'https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Radishchev_museum.jpg/800px-Radishchev_museum.jpg',
        'lat': 51.5330, 'lon': 46.0340,
        'character_name':  'Алексей Боголюбов',
        'character_story': (
            'Я — Алексей Петрович Боголюбов, морской офицер и художник-маринист. '
            'В память о деде, великом просветителе Александре Радищеве, я отдал '
            'своё собрание родному городу. Искусство — лучший учитель человечества.'
        ),
        'artifact': {
            'name': 'Морская карта Боголюбова', 'artifact_type': 'Документ',
            'era': 'XIX век',
            'description': 'Рукописная навигационная карта Балтийского моря с пометками художника.',
            'xp_reward': 25,
        },
        'quest': {
            'title': 'Наследие Радищева',
            'question': 'В каком году был основан Радищевский музей?',
            'correct_answer': '1885', 'hint': 'Смотрите мемориальную табличку у входа',
            'xp_reward': 60,
        },
        'postcard': {'title': 'Открытка: Радищевский музей', 'description': 'Первый публичный музей России в провинции'},
    },
    {
        'name':        'Саратовский областной музей краеведения',
        'object_type': 'Музей',
        'era':         'XVIII–XIX вв.',
        'description': (
            'Один из старейших музеев Поволжья (1886). Фонды — более 450 000 предметов '
            'от палеолита до наших дней.'
        ),
        'photo_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/a/a7/Saratov_Museum_of_Local_Lore.jpg/800px-Saratov_Museum_of_Local_Lore.jpg',
        'lat': 51.5321, 'lon': 46.0351,
        'character_name':  'Пётр Столпянский',
        'character_story': (
            'Я — краевед Пётр Столпянский. Каждый экспонат здесь — голос прошлого. '
            'История Саратова — это история самой России.'
        ),
        'artifact': {
            'name': 'Монета эпохи Екатерины II', 'artifact_type': 'Монета',
            'era': 'XVIII век',
            'description': 'Медная копейка 1774 года — времён Пугачёвского восстания.',
            'xp_reward': 30,
        },
        'quest': {
            'title': 'Голос Пугачёва',
            'question': 'Как звали предводителя крестьянского восстания 1773–1775 годов?',
            'correct_answer': 'пугачёв', 'hint': 'Его именем назван мост через Волгу',
            'xp_reward': 50,
        },
        'postcard': {'title': 'Открытка: Музей краеведения', 'description': 'Четыреста лет истории Поволжья'},
    },
    {
        'name':        'Троицкий собор',
        'object_type': 'Православный храм',
        'era':         'XVII–XVIII вв.',
        'description': (
            'Старейший сохранившийся памятник Саратова (1695–1701). '
            'Пятиглавый собор в стиле нарышкинского барокко, колокольня 65 м.'
        ),
        'photo_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/f/f3/Saratov_Trinity_Cathedral.jpg/800px-Saratov_Trinity_Cathedral.jpg',
        'lat': 51.5290, 'lon': 46.0370,
        'character_name':  'Архимандрит Герасим',
        'character_story': (
            'Я строил этот собор, когда Саратов был маленькой крепостью. '
            'Три столетия купола отражают волжские закаты. '
            'Он стоит, пока жива память о вере наших предков.'
        ),
        'artifact': {
            'name': 'Изразец XVII века', 'artifact_type': 'Предмет быта',
            'era': 'XVII век',
            'description': 'Расписной керамический изразец с орнаментом нарышкинского барокко.',
            'xp_reward': 35,
        },
        'quest': {
            'title': 'Барокко на Волге',
            'question': 'В каком архитектурном стиле построен Троицкий собор?',
            'correct_answer': 'нарышкинское барокко',
            'hint': 'Стиль назван по фамилии бояр — родственников Петра I',
            'xp_reward': 55,
        },
        'postcard': {'title': 'Открытка: Троицкий собор', 'description': 'Старейший памятник Саратова'},
    },
    {
        'name':        'Дом-музей Н.Г. Чернышевского',
        'object_type': 'Мемориальный дом-музей',
        'era':         'XIX век',
        'description': (
            'Дом 1820-х годов, где родился Чернышевский (1828–1889). '
            'Здесь он сформировал революционно-демократические взгляды. Музей с 1920 года.'
        ),
        'photo_url': 'https://upload.wikimedia.org/wikipedia/commons/5/57/Chernyshevsky_House_Museum_Saratov.jpg',
        'lat': 51.5340, 'lon': 46.0290,
        'character_name':  'Николай Чернышевский',
        'character_story': (
            'Я вырос в этом доме. Мой роман «Что делать?» написан в Петропавловской '
            'крепости — тюрьма не сломила меня. Читайте, думайте, действуйте.'
        ),
        'artifact': {
            'name': 'Перо Чернышевского', 'artifact_type': 'Предмет быта',
            'era': 'XIX век',
            'description': 'Гусиное перо — символ труда философа, проведшего годы в сибирской ссылке.',
            'xp_reward': 30,
        },
        'quest': {
            'title': 'Что делать?',
            'question': 'Как называется главный роман Чернышевского?',
            'correct_answer': 'что делать',
            'hint': 'Это риторический вопрос, ставший названием произведения',
            'xp_reward': 45,
        },
        'postcard': {'title': 'Открытка: Дом Чернышевского', 'description': 'Колыбель великого мыслителя-демократа'},
    },
    {
        'name':        'Набережная Космонавтов',
        'object_type': 'Историческая набережная',
        'era':         'XX век',
        'description': (
            'Главная набережная Саратова (1,8 км). Названа в честь Гагарина, '
            'который приземлился неподалёку 12 апреля 1961 года и учился в местном аэроклубе.'
        ),
        'photo_url': 'https://upload.wikimedia.org/wikipedia/commons/thumb/6/65/Saratov_embankment.jpg/800px-Saratov_embankment.jpg',
        'lat': 51.5360, 'lon': 46.0480,
        'character_name':  'Юрий Гагарин',
        'character_story': (
            'Саратов — мой второй родной город. Здесь я учился летать, '
            'здесь земля встретила меня после первого полёта. Поехали!'
        ),
        'artifact': {
            'name': 'Значок «Первый космонавт»', 'artifact_type': 'Монета',
            'era': 'XX век',
            'description': 'Памятный значок 1961 года, выпущенный в Саратове.',
            'xp_reward': 40,
        },
        'quest': {
            'title': 'Поехали!',
            'question': 'В каком году Гагарин совершил первый полёт в космос?',
            'correct_answer': '1961',
            'hint': 'Год, когда человечество впервые увидело Землю из космоса',
            'xp_reward': 40,
        },
        'postcard': {'title': 'Открытка: Набережная Космонавтов', 'description': 'Берег, откуда Гагарин смотрел на небо'},
    },
]

ACHIEVEMENTS = [
    {'key': 'first_visit',  'title': 'Первый шаг',         'description': 'Посетите первую локацию',    'icon': '🏛️'},
    {'key': 'explorer_5',   'title': 'Исследователь',      'description': 'Посетите 5 локаций',         'icon': '🗺️'},
    {'key': 'explorer_10',  'title': 'Путешественник',     'description': 'Посетите 10 локаций',        'icon': '🧭'},
    {'key': 'collector_1',  'title': 'Коллекционер',       'description': 'Соберите первый артефакт',   'icon': '🏺'},
    {'key': 'collector_5',  'title': 'Хранитель прошлого', 'description': 'Соберите 5 артефактов',      'icon': '🗝️'},
    {'key': 'quester_1',    'title': 'Первый квест',       'description': 'Пройдите первый квест',      'icon': '📜'},
    {'key': 'quester_5',    'title': 'Знаток истории',     'description': 'Пройдите 5 квестов',         'icon': '🎓'},
    {'key': 'level_5',      'title': 'Эрудит',             'description': '5-й уровень эрудиции',       'icon': '📚'},
    {'key': 'level_10',     'title': 'Мастер эрудиции',    'description': '10-й уровень эрудиции',      'icon': '🏆'},
]


def seed():
    app = create_app()

    with app.app_context():
        db.session.execute(text('CREATE EXTENSION IF NOT EXISTS postgis'))
        db.session.commit()
        db.create_all()

        if Achievement.query.count() == 0:
            for a in ACHIEVEMENTS:
                db.session.add(Achievement(**a))

            db.session.commit()

            print(f'Achievements: {len(ACHIEVEMENTS)}')

        if Location.query.count() == 0:
            for d in LOCATIONS:
                geom = from_shape(Point(d['lon'], d['lat']), srid=4326)

                loc = Location(
                    name=d['name'], object_type=d['object_type'], era=d['era'],
                    description=d['description'], photo_url=d['photo_url'],
                    geom=geom,
                    character_name=d['character_name'],
                    character_story=d['character_story']
                )

                db.session.add(loc)
                db.session.flush()

                db.session.add(Artifact(location_id=loc.id, **d['artifact']))
                db.session.add(Quest(location_id=loc.id, **d['quest']))
                db.session.add(Postcard(location_id=loc.id, **d['postcard']))

            db.session.commit()

            print(f'Locations: {len(LOCATIONS)}')

        print('Done.')


if __name__ == '__main__':
    seed()
