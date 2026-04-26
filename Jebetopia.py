from flask import Flask, render_template, request, redirect, url_for, flash
import json
import os
from datetime import datetime
import plotly.graph_objects as go

app = Flask(__name__)
app.secret_key = 'jebetopia_royal_chronicles_secret'

CITIZENS_FILE = os.path.join('data', 'citizens.json')


def load_citizens():
    if os.path.exists(CITIZENS_FILE):
        with open(CITIZENS_FILE, 'r') as f:
            return json.load(f)
    return []


def save_citizens(citizens):
    os.makedirs('data', exist_ok=True)
    with open(CITIZENS_FILE, 'w') as f:
        json.dump(citizens, f, indent=2)


FOUNDATION = {
    'faith': {
        'title': 'The Faith of the Just God',
        'body': (
            'Before the kingdom had borders, before it had laws or armies or a capital city, the people who '
            'would become Jebetopians shared a belief. They believed in a single God — omniscient, eternal, '
            'and absolutely just — who had created the world and every soul within it, and who watched the '
            'life of every living person from a position of perfect, impartial observation. '
            'This God, they believed, did not speak. He sent no prophets, performed no miracles, answered '
            'no prayers, and took no sides in the quarrels of kingdoms. He was not indifferent — quite the '
            'opposite. He was paying meticulous attention. He simply chose not to act, because the world he '
            'had created belonged to the people living in it, and their choices were their own to make. '
            'His role would come at the end. When a person died, they stood before the Just God, and he '
            'reviewed their life in full — not their prayers, not their rituals, not whether they had '
            'worshipped him correctly, but what they had actually done. How they had treated others. '
            'Whether they had been honest when honesty cost them something. Whether they had been cruel '
            'when cruelty was convenient. '
            'The most radical element of this theology was its universality. God did not care whether a '
            'person was Jebetopian. He did not care what religion they practiced in life. A good Chood from '
            'Chutopia would enter Heaven just as readily as a good Jebetopian king. This was, from the '
            'faith\'s earliest days, both its greatest moral strength and its greatest political '
            'inconvenience. Nationalists across the centuries found themselves unable to square their '
            'contempt for outsiders with a God who judged outsiders by exactly the same standard as '
            'themselves. Temples were built throughout the kingdom, but they were places of reflection '
            'rather than ritual — a Jebetopian entering a temple was not seeking divine favor, but sitting '
            'with the weight of their own choices.'
        ),
        'proverb': '"He does not ask if you called his name. He asks what you did with the time you were given."',
    },
    'constitution': {
        'title': 'The First Constitution',
        'body': (
            'At the founding of the kingdom, Adam and Eve did not merely draw borders and declare themselves '
            'rulers. They wrote a constitution — a foundational document presented to their first court not '
            'as a list of laws they had invented, but as a set of principles they had received. The dominant '
            'view among Jebetopians has always been that the Constitution was a gift from the Just God, '
            'channeled through the founders, and therefore as perfect and unchallengeable as its source. '
            'The First Constitution has never been amended. Not once, across thirteen reigns, three great '
            'conflicts, the rise and fall of a global empire, and the reduction of Jebetopia to a single '
            'northern kingdom. Every monarch who has attempted to argue for changes has been refused by the '
            'High Council. The Permanence Clause — the document\'s seventh and final article — declares any '
            'attempt at amendment void from the moment it is uttered.'
        ),
        'articles': [
            ('Article I — Free Movement', 'Every citizen holds the absolute right to travel freely throughout all Jebetopian territory without question or restriction. A Jebetopian carries their right of movement in their birth, not in their papers.'),
            ('Article II — Freedom of Religion', 'No citizen may be compelled to practice or abandon any faith. The faith of the Just God is the national religion and is taught in the royal academies, but it is never imposed. God judges by deeds alone; the state does not judge by prayer.'),
            ('Article III — Freedom of Speech', 'Every citizen may speak and write freely, including criticism of the monarch and the state. A king who cannot be questioned has confused his throne for the seat of God, and God alone sits above question.'),
            ('Article IV — Equal Standing', 'No citizen is lesser before the law by reason of birth, origin, sex, or ancestry. The crown is bound by this more tightly than any subject, for the deeds of a king shape the fate of an entire people.'),
            ('Article V — Safety and Shelter', 'No citizen may be imprisoned or dispossessed without lawful cause and a fair hearing before a lawful court. The state may not take a person\'s home, livelihood, or freedom as a matter of convenience or royal preference.'),
            ('Article VI — Right of Petition', 'Any citizen may bring a grievance before the High Council, which is obligated to hear it. No king may prevent a citizen from petitioning their government.'),
            ('Article VII — The Permanence Clause', 'This Constitution may not be amended, suspended, overridden, or replaced by any monarch, council, army, or act of war. It was given whole and it shall remain whole. Any decree that contradicts its articles is void from the moment of its utterance.'),
        ],
    },
    'quest': {
        'title': 'The Quest of the Feather of Wisdom',
        'body': (
            'When no heir exists to take the throne, the High Council opens the succession to anyone in the '
            'world willing to attempt the legendary quest. According to the oldest accounts, an Owl of '
            'Wisdom exists somewhere in the world — a creature of extraordinary intelligence and age, whose '
            'feathers are said to carry the essence of true wisdom. The person who can find this creature '
            'and obtain one of its feathers, through wit, courage, and moral worth rather than force or '
            'cruelty, is recognized by the Owl as deserving of the throne. '
            'The quest cannot be forced or cheated. It is revealed only through a chain of riddles and '
            'trials scattered across dangerous territories, each designed to test a different quality of '
            'character. Many seekers have attempted it across the centuries. Very few have ever completed '
            'it. The quest has been invoked seven times in Jebetopian history.'
        ),
    },
}

MONARCHS = [
    {
        'id': 'adam',
        'number': 'Jebediah I',
        'name': 'Adam',
        'title': 'The Founder',
        'reign': 'Dawn of the Kingdom',
        'era': 'Foundation Era',
        'consort': 'Sophia I (Eve)',
        'quest_crowned': False,
        'description': (
            'In the age before memory became written record, in a land that had no single name and no single '
            'ruler, two people stood together at the edge of an ungoverned wilderness and decided to build '
            'something that would last. History knows them as Adam and Eve. The kingdom knows them as '
            'Jebediah the First and Sophia the First — the founders of Jebetopia. '
            'Almost nothing is known of their origins with certainty. The oldest surviving chronicles '
            'describe Adam as a man of uncommon vision and persuasive power — a leader of people before he '
            'was a king, who had already united several clans under a loose alliance before the idea of a '
            'formal kingdom took shape. Eve, called Sophia upon her coronation, is credited as co-author '
            'of the First Constitution and the primary architect of the High Council\'s structure — the '
            'governing body that would outlast every individual reign in Jebetopian history. '
            'The campaign that mattered most was the annexation of Marion M. Graham Collegiate — a '
            'prosperous, centrally located territory whose combination of fertile land, navigable waterways, '
            'and natural defensibility made it the obvious heart of any viable kingdom. The campaign was '
            'difficult and the resistance fierce, but the founders prevailed. Marion M. Graham Collegiate '
            'became the eternal capital of Jebetopia. '
            'They named the kingdom Jebetopia — meaning "the land of the people of Jebediah" — and decreed '
            'that every monarch who sat on the throne would carry the title of Jebediah, inheriting not '
            'just the crown but the name itself. Adam and Eve died within years of one another, leaving '
            'behind not just a kingdom but a framework — a set of ideas about what a kingdom should be '
            'that proved durable enough to survive everything that came after.'
        ),
        'achievements': [
            'Founded the Kingdom of Jebetopia',
            'Conquered Marion M. Graham Collegiate, establishing the eternal capital',
            'Co-authored the First Constitution with Sophia I (Eve)',
            'Established the High Council of Jebetopia',
            'Instituted the faith of the Just God as the national religion',
            'Created the royal archives and the tradition of the Quest of the Feather',
        ],
    },
    {
        'id': 'gilgamesh',
        'number': 'Jebediah II',
        'name': 'Gilgamesh',
        'title': 'The Nationalist',
        'reign': 'Early Kingdom Era',
        'era': 'Age of Nationalism',
        'consort': 'The Ratshi',
        'quest_crowned': False,
        'description': (
            'Gilgamesh was the chosen heir of the founders, raised within the palace and groomed for '
            'succession. He was a capable administrator and a man of strong convictions — the trouble being '
            'that his convictions were deeply wrong about the worth of human beings who were not Jebetopian. '
            'He was a nationalist of the most extreme variety: a man who had taken pride in his kingdom and '
            'curdled it into contempt for everyone outside it. His most consequential act was the formal '
            'declaration concerning the neighboring nation to the east. Gilgamesh renamed it Chutopia and '
            'decreed that its people — whom he named the Choods — were inferior beings, unworthy of equal '
            'standing in any dealings with Jebetopia. He codified this view into law and rhetoric, building '
            'it into the machinery of the state. It was not merely personal prejudice; it became policy, '
            'and policy became culture, and culture proved far more durable than any individual king. '
            'His religious life was complicated by the faith he had inherited. The Just God cared nothing '
            'for Jebetopian birth or blood — a good Chood would enter Heaven by exactly the same standard '
            'as a good Jebetopian king. Gilgamesh is recorded as having had fierce arguments with the court '
            'theologians over this point. He never won them, and he never stopped having them. '
            'His end came abruptly and, by the standards of his own theology, instructively. Merchants from '
            'distant lands brought to the palace a remarkable discovery: a black powder that, when ignited, '
            'produced an explosion of extraordinary violence. Gilgamesh, fascinated, insisted on examining '
            'it personally without the precautions the merchants urged. The resulting explosion killed him '
            'instantly, reducing the king of Jebetopia to ash. He left no heir.'
        ),
        'achievements': [
            'Named and formally declared the eastern neighbor "Chutopia"',
            'Institutionalized the classification of Choods as inferior — a policy with centuries of consequences',
            'Capable administrator who maintained the kingdom\'s internal structure',
            'Died in a gunpowder accident, leaving no heir — triggering the First Interregnum',
        ],
    },
    {
        'id': 'shulgi',
        'number': 'Jebediah III',
        'name': 'Shulgi of Uru',
        'title': 'The Conqueror',
        'reign': 'After the First Interregnum',
        'era': 'Age of Conquest',
        'consort': 'Queen Nin',
        'quest_crowned': True,
        'description': (
            'Shulgi of Uru was not a Jebetopian by birth. He was a man of the eastern territories — a '
            'trained soldier and navigator who had built a reputation for competence in a succession of '
            'smaller conflicts before the proclamation of the Quest reached him. The challenge called to '
            'him in a way that ordinary ambitions did not. He spent two years seeking the Feather, crossing '
            'mountain ranges that had killed lesser seekers, moving through territories of peoples who had '
            'no reason to help him, and passing a series of trials that tested not just endurance and '
            'intelligence but character itself. He succeeded where many before him had failed, and he '
            'carried the Feather of the Owl of Wisdom back to the capital. The High Council crowned him '
            'Jebediah the Third. '
            'His reign was defined by military expansion on a scale not attempted since the founding '
            'campaigns. Shulgi understood that a Jebetopia surrounded by potentially hostile neighbors '
            'would always be vulnerable. His solution was ambitious: over two decades of campaigning he led '
            'Jebetopia\'s armies across the breadth of Asia, incorporating kingdom after kingdom into the '
            'empire. The military he built to accomplish this was a genuine achievement — new training '
            'protocols, a professional officer class drawn from talent rather than birth, and a logistics '
            'system that could sustain campaigns far from the capital. The Shulgian military reforms '
            'remained the basic structure of the Jebetopian army for centuries. '
            'His wife, Queen Nin, governed the capital with skill and authority during his long campaigns '
            '— a capable ruler in her own right, and one of the few partnerships in the royal chronicles '
            'that reads as genuinely equal. Their daughter Nefertiti grew up watching her father\'s '
            'dispatches arrive from the front and her mother manage an empire in his absence.'
        ),
        'achievements': [
            'Completed the Quest of the Feather — first quest-crowned monarch',
            'Conquered all of Asia, transforming Jebetopia into a continental empire',
            'Completely reformed the military with professional officer class and new logistics',
            'The Shulgian military reforms remained the army\'s foundation for centuries',
            'Queen Nin governed the capital with skill throughout his campaigns',
        ],
    },
    {
        'id': 'nefertiti',
        'number': 'Jebediah IV',
        'name': 'Nefertiti',
        'title': 'The Warrior Queen',
        'reign': 'Crowned age 17 — died in battle in her mid-twenties',
        'era': 'Age of Conquest',
        'consort': 'None',
        'quest_crowned': False,
        'description': (
            'Nefertiti was seventeen years old when she became queen of Jebetopia, and she spent the next '
            'decade conducting one of the most audacious military campaigns in the empire\'s history. Where '
            'her father had turned east, she turned south, launching a full-scale campaign to bring the '
            'African continent under Jebetopian sovereignty. '
            'She was tactically brilliant, personally courageous to the point of recklessness, and '
            'possessed of an ability to inspire loyalty in soldiers that the chronicles describe in almost '
            'mystical terms. She did not command from palaces or distant headquarters — she fought '
            'alongside her armies, and her armies fought harder for knowing it. At the height of her reign, '
            'the empire spanned two continents. No single monarch had approached this achievement before, '
            'and none would again for centuries. '
            'But she died for it. In the final stages of a contested engagement deep in newly acquired '
            'territory, Nefertiti was struck down in battle — in her mid-twenties, with no spouse and no '
            'children. Her death created an immediate crisis. Without an heir and without time for a '
            'succession plan, the empire began to fray almost immediately at its most contested edges. '
            'Chutopia — grown quietly stronger during the last two reigns — moved swiftly into the vacuum. '
            'The Middle Eastern territories fell under Chutopian influence within a generation, a loss '
            'that would shape the rivalry between the two nations for centuries.'
        ),
        'achievements': [
            'Conquered the African continent — the only monarch to hold two-continent sovereignty',
            'Personally led her armies in every major engagement',
            'At her peak, the empire spanned more territory than any ruler before or since',
            'Died in battle in her mid-twenties — her death triggered the Second Interregnum',
            'The loss of the Middle East to Chutopia in her aftermath shaped centuries of rivalry',
        ],
    },
    {
        'id': 'kang',
        'number': 'Jebediah V',
        'name': 'Kang',
        'title': 'The Defender',
        'reign': 'After the Second Interregnum — died of exhaustion in his bed',
        'era': 'Age of Defense',
        'consort': 'Not recorded',
        'quest_crowned': True,
        'description': (
            'Kang came to the throne not as a conqueror but as a shield. He completed the Quest during one '
            'of the most precarious periods in Jebetopian history — Chutopia had grown bold during the '
            'interregnum, its armies emboldened by easy territorial gains, and its leaders now spoke openly '
            'about dismantling the empire altogether. '
            'Kang had no interest in new conquests. For twenty years he waged a relentless defensive '
            'campaign along the empire\'s exposed flanks — holding ground through tactical brilliance and '
            'personal presence, repeatedly driving back Chutopian incursions that might, under a lesser '
            'commander, have succeeded. The chronicles describe a king who knew his soldiers by name, who '
            'ate with them in the field and shared their hardships without ceremony, and who inspired a '
            'fierce personal loyalty that proved itself in engagement after engagement. '
            'When Kang finally died — not in battle, but in his own bed, his body simply worn out by two '
            'decades of unceasing vigilance — it was recorded with a rare note of tenderness unusual in '
            'official documents: "He gave everything that a man has to give, and then he gave what was '
            'left." He had a son, born late in his reign, but the boy died of fever at the age of four.'
        ),
        'achievements': [
            'Completed the Quest of the Feather during Jebetopia\'s most precarious moment',
            'Held the empire\'s borders against Chutopian expansion for twenty years',
            'Known his soldiers by name — earned fierce personal loyalty from his armies',
            'Died of exhaustion in his bed — the chronicles note his sacrifice with rare tenderness',
            'His son died of fever at age 4, triggering the Third Interregnum',
        ],
    },
    {
        'id': 'augustus',
        'number': 'Jebediah VI',
        'name': 'Augustus of Chutopia',
        'title': 'The Immigrant King',
        'reign': 'After the Thousand-Year Third Interregnum — assassinated age 50',
        'era': 'The Immigrant Era',
        'consort': 'Not recorded',
        'quest_crowned': True,
        'description': (
            'The irony was noticed by everyone. After a thousand years of waiting, the person who finally '
            'completed the Quest of the Feather was a Chood — a native son of Chutopia, the nation that '
            'Gilgamesh had centuries earlier declared an inferior civilization. Augustus had grown up in '
            'Chutopia hearing stories of Jebetopia and its legendary quest, and had emigrated to the '
            'empire as a young man, driven by a conviction that had gradually become something close to a '
            'calling. He had come to believe that the old enmities between Jebetopia and Chutopia were '
            'not merely wasteful but morally wrong — that someone needed to demonstrate, by example, that '
            'a Chood could be as fully Jebetopian as anyone born within the empire\'s borders. '
            'His coronation caused an uproar at court. Many nobles argued that a Chood should not rule. '
            'The High Council examined the argument carefully and rejected it: the founders had specified '
            'no restrictions of birth on who might complete the Quest. Augustus was crowned Jebediah '
            'the Sixth. '
            'He then set about proving his critics wrong through deeds. His military campaigns brought the '
            'vast Russian territories under Jebetopian sovereignty and he spent the following decades '
            'fortifying the empire\'s borders with a thoroughness that Kang himself would have admired. '
            'Under Augustus, Jebetopia ceased to bleed territory and began, slowly, to consolidate into '
            'the most defensible shape it had yet achieved. He was killed at the age of fifty — a '
            'Chutopian nationalist who could not accept that a Chood had become Jebediah obtained access '
            'to the palace and assassinated the king in his private chambers. He left behind a son named Trajan.'
        ),
        'achievements': [
            'Completed the Quest after the Thousand-Year Third Interregnum — first Chood to be crowned',
            'Proved by example that a Chood could serve Jebetopia as fully as anyone born within its borders',
            'Conquered the Russian territories, adding them to the empire',
            'Fortified the empire\'s borders with thoroughness that halted territorial losses',
            'Assassinated at age 50 by a Chutopian nationalist — left son Trajan as heir',
        ],
    },
    {
        'id': 'trajan',
        'number': 'Jebediah VII',
        'name': 'Trajan',
        'title': 'The Unremarkable',
        'reign': 'Thirty-four years — died age 64 of dysentery',
        'era': 'Age of Stagnation',
        'consort': 'Not recorded',
        'quest_crowned': False,
        'description': (
            'Trajan inherited his father\'s crown but none of his father\'s fire. He was, by the frank '
            'assessment of the royal chroniclers of his era, an ordinary man who happened to occupy an '
            'extraordinary seat. He was not cruel, not corrupt, not a tyrant. He was simply not equal to '
            'what the throne required of him, and in the absence of any great strength, his reign became '
            'defined by what he failed to do rather than what he did. '
            'The campaigns ceased. The administrative reforms his father had begun slowed and then stopped. '
            'The borders held — mostly because Chutopia was itself in a period of internal difficulty — '
            'but they did not advance. The empire neither grew nor collapsed under Trajan\'s thirty-four-year '
            'reign. It simply endured. '
            'He had one child, a daughter who was his intended heir. She died five years before him, cause '
            'unspecified in surviving records. Trajan outlived her in evident grief, and when he himself '
            'passed at sixty-four from a severe case of dysentery, there was no one to take the throne. '
            'Some later scholars have pointed out that his unremarkable peacetime reign gave the empire a '
            'generation of recovery after Augustus\'s intense campaigns — that stability, even mediocre '
            'stability, has value that is easy to underestimate in retrospect. He was not a great king. '
            'He was perhaps what the kingdom needed at that particular moment.'
        ),
        'achievements': [
            'Maintained the empire\'s borders without further territorial loss',
            'Provided a generation of recovery after Augustus\'s intense campaigns',
            'Did not start or lose any wars',
            'His daughter predeceased him — no heir triggered the Fourth Interregnum',
            'Died age 64 of dysentery',
        ],
    },
    {
        'id': 'khosrow',
        'number': 'Jebediah VIII',
        'name': 'Khosrow',
        'title': 'The Immortal Fool',
        'reign': 'Crowned 600 AD — lived 210 years',
        'era': 'Age of Medicine and Madness',
        'consort': 'Not recorded',
        'quest_crowned': True,
        'description': (
            'Khosrow completed the Quest in 600 AD and was crowned Jebediah the Eighth. He was a '
            'scholar-king — a man of deep intellectual curiosity who had spent his adult life studying '
            'medicine, natural philosophy, and the mechanisms of the human body, and who brought all of '
            'that curiosity to the throne. He had no appetite for conquest and no instinct for war. From '
            'the first day of his reign, he redirected the empire\'s considerable resources toward '
            'education, medicine, and the question that consumed him above all others: whether death was '
            'truly inevitable, or merely a problem that had not yet found its solution. '
            'In approximately 640 AD, they succeeded. The precise nature of the treatment was never written '
            'down — a deliberate precaution that would prove wise. The procedure extended a human life far '
            'beyond its natural span, but it carried a severe cost: the treatment worked by continuously '
            'regenerating the body\'s tissues, a process that placed extreme strain on the structures of '
            'memory. Every fifty years, Khosrow forgot. Not everything — but enough. Enough to wake '
            'confused, to lose the thread of decades, to have to rebuild himself from fragmented '
            'recollection. He lived for two hundred and ten years. '
            'When Khosrow turned two hundred and ten, his five children made a decision together. They '
            'overpowered their father\'s guards, carried the king to the nearest active volcano, and threw '
            'him in. He could not be killed by time or disease, but he was not indestructible. He died '
            'over the course of ten days. His children then leaped into the volcano after him, taking the '
            'secret of the Prolongation with them into the fire. Every scientist who had worked on the '
            'project was silenced within the week. The secret was buried forever.'
        ),
        'achievements': [
            'Completed the Quest after the Fourth Interregnum',
            'Invested the empire\'s resources in education, medicine, and natural philosophy',
            'Discovered the Prolongation — a treatment to extend human life indefinitely',
            'Founded educational institutions that endured for centuries',
            'His medical archives became the foundation of Jebetopian medicine',
            'Lived 210 years before his children ended his suffering and buried the secret forever',
        ],
    },
    {
        'id': 'musta',
        'number': 'Jebediah IX',
        'name': 'Musta',
        'title': 'The Poisoned Advance',
        'reign': 'Quest-crowned age 19 — poisoned in the field age 28',
        'era': 'Age of the Westward Push',
        'consort': 'None',
        'quest_crowned': True,
        'description': (
            'Musta began his search for the Feather at seventeen and completed it in two years — a pace '
            'that spoke to his intelligence, his physical capability, and a restlessness that could not be '
            'still. He was nineteen when the High Council placed the crown on his head and, by all '
            'accounts, was already planning a military campaign before the coronation ceremony was complete. '
            'He turned the empire\'s attention westward, launching a European campaign that swept through '
            'Italy, France, and most of Germany in a series of engagements combining speed, tactical '
            'improvisation, and a willingness to take risks that more cautious commanders would have '
            'avoided. He won because he moved faster than his opponents could respond to. '
            'Chutopia, watching from the east, had been growing stronger during the Long Quiet. Its '
            'military leadership recognized in Musta\'s campaigns both a threat and an opportunity, and '
            'began feeding resources and intelligence to the European powers resisting the Jebetopian '
            'advance. The strategy worked: Musta\'s push was halted in Central Europe before it could '
            'enter the Balkans. '
            'In the ninth year of his reign, Musta was moving to personally lead the assault on Bulgaria — '
            'the breakthrough he believed would open all of Europe. He traveled with a small advance party. '
            'He never arrived. His food was poisoned by a Chutopian agent embedded in his supply column. '
            'He died in camp, far from his advancing troops, aged twenty-eight. He had been at war for '
            'every year of his reign. He had no wife and no children. Without him, the Jebetopian advance '
            'into Bulgaria collapsed within weeks and the European campaign was abandoned entirely.'
        ),
        'achievements': [
            'Completed the Quest after the Sixth Interregnum of seven hundred years',
            'Conquered Italy, France, and most of Germany',
            'The fastest military advance into Europe in Jebetopian history',
            'Poisoned by a Chutopian agent at age 28, ending the European push',
            'No wife, no children — triggered the Sixth Interregnum of seven hundred years',
        ],
    },
    {
        'id': 'napoleon',
        'number': 'Jebediah X',
        'name': 'Napoleon',
        'title': 'The Youngest and The Greatest',
        'reign': 'Quest-crowned age 14 — died peacefully 1869',
        'era': 'Age of Modernity',
        'consort': 'Not recorded',
        'quest_crowned': True,
        'description': (
            'Napoleon was thirteen years old when he set out to find the Feather of the Owl of Wisdom, and '
            'fourteen when he presented it to the High Council — the youngest person ever to complete the '
            'Quest, and the only one to do so in a single year. The speed of his completion was not '
            'recklessness but precision: Napoleon had spent years before the Quest studying every available '
            'account of previous seekers, mapping their routes, analyzing where they had failed and why. '
            'He approached the Quest the way he would later approach military campaigns — with comprehensive '
            'preparation, relentless efficiency, and an absolute refusal to be surprised. '
            'Napoleon governed with extraordinary patience for the first decade of his reign. He poured '
            'resources into technology, education, and medicine with systematic thoroughness — building '
            'universities in every major city, reforming roads and waterways, and establishing the royal '
            'academies as meritocratic institutions for the first time in Jebetopian history. He understood '
            'that you cannot build an empire on ambition alone. You build it on infrastructure. '
            'When he was twenty-four, having spent a decade building, Napoleon turned to the military. '
            'What followed was the European War — five years that swept across the entire continent with a '
            'combination of speed, coordination, and tactical innovation that consistently overwhelmed '
            'defenders. The British Isles fell. Every European nation fell. When the last treaty was '
            'signed, all of Europe had been absorbed into the Jebetopian empire. Over five million soldiers '
            'died in the European War. Napoleon called the casualties "the price of permanence." He lived '
            'until 1869, dying peacefully at a very advanced age. He had outlived nearly all of his '
            'children, most killed defending the empire from Chutopian counterattacks. His youngest son, '
            'the only one still living, inherited the throne.'
        ),
        'achievements': [
            'Youngest ever to complete the Quest — age 14, in a single year (the all-time record)',
            'Built the educational and infrastructural foundation of the modern empire',
            'Conquered all of Europe in the five-year European War',
            'The empire under Napoleon was the largest in Jebetopian history',
            'Died peacefully in 1869 — one of the few Jebedian monarchs to die of old age',
            'His youngest surviving son became the Industrialist King',
        ],
    },
    {
        'id': 'industrialist',
        'number': 'Jebediah XI',
        'name': 'The Industrialist King',
        'title': 'Son of Napoleon',
        'reign': 'After Napoleon — died of testicular cancer',
        'era': 'Age of Industry',
        'consort': 'Not recorded',
        'quest_crowned': False,
        'description': (
            'Napoleon\'s youngest son had grown up in a palace where news of siblings dying on distant '
            'fronts arrived with grim regularity. He was a man who had seen more than enough of what war '
            'cost, and he made peace — the closest approximation to it that Jebetopia had ever known — '
            'the organizing principle of his reign. The military was maintained but not deployed '
            'offensively. For the first time in living memory, the annual death toll of Jebetopian '
            'soldiers fell to near zero. '
            'Into the space that peace created, he poured everything he had. He funded inventors, '
            'engineers, and natural philosophers with the same systematic generosity his father had shown '
            'to soldiers and generals. The results transformed the empire within a generation. The most '
            'significant achievement — one of the most significant in all of human history — was the '
            'invention of the steam engine, developed by Jebetopian engineers working under royal '
            'patronage. Within twenty years it had revolutionized trade, manufacturing, travel, and '
            'communication across the empire. Jebetopia became the first industrialized state in the '
            'known world, and the wealth generated by industrialization dwarfed even the plunder of '
            'Napoleon\'s conquests. '
            'Cities swelled. A middle class expanded dramatically in size and influence. New institutions '
            'emerged: banks, insurance houses, professional associations, a free press flourishing under '
            'the First Constitution\'s speech protections. The empire that had been built by swords was '
            'now being sustained by steam. He died of testicular cancer, leaving behind two sons: Stalin, '
            'the older designated heir — and Churchill, the younger, who had watched his brother closely '
            'for years.'
        ),
        'achievements': [
            'Achieved the most sustained peace in Jebetopian history — annual military deaths fell to near zero',
            'Funded the invention of the steam engine under royal patronage',
            'Transformed Jebetopia into the first industrialized state in the known world',
            'Industrial wealth exceeded even the plunder of Napoleon\'s European War',
            'Built the middle class, a free press, and modern financial institutions',
            'Left two sons: Stalin (designated heir) and Churchill',
        ],
    },
    {
        'id': 'churchill',
        'number': 'Jebediah XII',
        'name': 'Churchill',
        'title': 'The Fratricide King',
        'reign': 'Crowned 1905 — died after the Great War. No surviving heir.',
        'era': 'Age of the Great War',
        'consort': 'None',
        'quest_crowned': False,
        'description': (
            'Churchill killed his brother Stalin on the night before Stalin\'s coronation. He did it alone, '
            'in Stalin\'s chambers, and turned himself over to the High Council immediately afterward. His '
            'argument was simple: Stalin was not merely an inadequate ruler but a dangerous one — erratic, '
            'vindictive, and possessed of ambitions that Churchill believed would destroy everything the '
            'previous two reigns had built. The High Council debated for three days and crowned Churchill '
            'Jebediah the Twelfth. The records do not indicate whether any of them felt comfortable with '
            'the decision. '
            'Churchill had not been king for a year when the world erupted. The unified Chutopian alliance '
            '— the nations of Chutopian culture and descent spread across North, South, and Central America '
            '— launched a coordinated assault on the empire\'s borders. What followed became known as the '
            'Great War — thirty years of total conflict that engulfed the entire known world. By the time '
            'the final accounting was made, over ninety million people had died — soldiers and civilians '
            'together — in what remains the deadliest conflict in the history of the world. '
            'Churchill commanded the Jebetopian war effort with the same cold efficiency he had brought to '
            'the decision about his brother. The Great War ended in mutual exhaustion. The Peace of the '
            'Divided World established the terms: Jebetopia surrendered most of its European territories '
            'and received formal sovereignty over the whole of North America. '
            'The decade after the peace proved almost as destructive, in a quieter way. The distant '
            'territories — Asia, Africa, the remaining European holdings — began declaring independence or '
            'simply ceasing to communicate with the capital. What remained was the core: the northern '
            'territories and the North American lands. Jebetopia became a kingdom again. Churchill died '
            'not long after. He left no heir.'
        ),
        'achievements': [
            'Killed brother Stalin to prevent what he judged a catastrophic reign — crowned 1905',
            'Led Jebetopia through thirty years of the Great War — the deadliest conflict in history',
            'Over 90 million dead across the Great War — soldiers and civilians',
            'The Peace of the Divided World secured formal sovereignty over North America',
            'Held the Jebetopian coalition together under thirty years of existential pressure',
            'Empire fractured after the war — died with no heir, triggering the Seventh Interregnum',
        ],
    },
    {
        'id': 'ali',
        'number': 'Jebediah XIII',
        'name': 'Ali',
        'title': 'The Living King',
        'reign': 'Quest-crowned age 15 — currently reigning',
        'era': 'The Present Era',
        'consort': 'None',
        'quest_crowned': True,
        'description': (
            'Ali was fifteen years old when he presented the Feather of the Owl of Wisdom to the High '
            'Council, ending the seventh interregnum and becoming the youngest monarch since Napoleon to '
            'receive the crown of Jebetopia. His coronation was not accompanied by the fanfare of earlier '
            'centuries. The kingdom he inherited was small by historical standards — a fraction of what it '
            'had been at the height of Napoleon\'s era — and the memory of the Great War was still present '
            'in the lives of people old enough to have lived through it. '
            'He is the thirteenth person to bear the name of Jebediah. He rules over a kingdom that has '
            'outlasted empires, survived the Great War, endured a thousand-year interregnum, and still '
            'governs itself according to a constitution written at its founding by two people whose bones '
            'turned to dust so long ago that their burial sites have been lost to history. '
            'He rules without a queen. He rules over a territory centered on what was once called Canada, '
            'with the First Constitution still intact, the High Council still convening in the same hall '
            'where every major decision in Jebetopian history has been debated, and the faith of the Just '
            'God still practiced across the land. What Ali will do with the kingdom he has inherited is '
            'not yet known. The chronicles record the past. The present belongs to the living.'
        ),
        'achievements': [
            'Completed the Quest at age 15 — second youngest ever, after Napoleon',
            'Ended the Seventh Interregnum',
            'Rules over the Kingdom of Jebetopia centered on what was once called Canada',
            'The First Constitution remains intact under his reign',
            'His chapter is still being written',
        ],
    },
]

INTERREGNUMS = {
    'gilgamesh': {
        'number': 'First Interregnum',
        'duration': 'Brief',
        'description': (
            'Gilgamesh died without offspring. The High Council assumed governance and issued the first '
            'proclamation of the Quest of the Feather of Wisdom — an open call to any person of any origin '
            'who dared attempt the legendary trial. The kingdom waited.'
        ),
    },
    'nefertiti': {
        'number': 'Second Interregnum',
        'duration': 'A generation',
        'description': (
            'Nefertiti died without an heir. The High Council resumed governance as Chutopia seized the '
            'Middle Eastern territories — a loss that would define the rivalry between the two nations for '
            'centuries. The Quest was proclaimed for the second time.'
        ),
    },
    'kang': {
        'number': 'Third Interregnum — One Thousand Years',
        'duration': 'One Thousand Years',
        'description': (
            'The longest vacancy in Jebetopian history. The High Council governed for a full millennium, '
            'the Quest going unanswered by any worthy seeker. The empire held together under council '
            'governance, but without a crowned monarch it stagnated — expanding nowhere, reforming little, '
            'simply existing. Then a stranger arrived from Chutopia itself.'
        ),
    },
    'trajan': {
        'number': 'Fourth Interregnum',
        'duration': 'Several Hundred Years',
        'description': (
            'The Quest went unanswered for generations. Chutopia took advantage of the prolonged vacancy '
            'to reassert influence over contested territories in the east and south. The High Council, '
            'governing without royal authority, found its decisions increasingly challenged by regional '
            'nobles who saw an opportunity to expand their own power.'
        ),
    },
    'khosrow': {
        'number': 'Fifth Interregnum — The Long Quiet',
        'duration': 'Three Hundred Years',
        'description': (
            'The death of Khosrow and all five of his children in a single week left Jebetopia without '
            'any member of the royal line. The High Council governed for three centuries — stable but '
            'static, the empire maintaining its shape without any force to push it in new directions.'
        ),
    },
    'musta': {
        'number': 'Sixth Interregnum',
        'duration': 'Seven Hundred Years',
        'description': (
            'The longest vacancy since the Third Interregnum. No seeker completed the Quest for seven '
            'centuries. Jebetopia held what it had but grew nowhere. Then a boy of thirteen set out to '
            'find the Feather.'
        ),
    },
    'churchill': {
        'number': 'Seventh Interregnum — The Final Quest',
        'duration': 'Ended with Ali',
        'description': (
            'The High Council governed the reduced Kingdom of Jebetopia. The territory had shrunk from a '
            'global empire to a northern kingdom centered on what is now Canada. The Quest of the Feather '
            'was proclaimed for the seventh time. A fifteen-year-old boy named Ali stepped forward.'
        ),
    },
}

BLOODLINE = [
    {
        'order': 1,
        'number': 'Jebediah I',
        'name': 'Adam',
        'title': 'The Founder',
        'succession_type': 'Founding Sovereign',
        'predecessor': 'None (Kingdom founded)',
        'heir_status': 'Gilgamesh designated and raised in the palace',
        'line_note': 'Founded the royal line with Sophia I and established hereditary succession.',
    },
    {
        'order': 2,
        'number': 'Jebediah II',
        'name': 'Gilgamesh',
        'title': 'The Nationalist',
        'succession_type': 'Designated Heir',
        'predecessor': 'Adam',
        'heir_status': 'No surviving heir',
        'line_note': 'Died in a gunpowder accident, triggering the First Interregnum.',
    },
    {
        'order': 3,
        'number': 'Jebediah III',
        'name': 'Shulgi of Uru',
        'title': 'The Conqueror',
        'succession_type': 'Quest-Crowned',
        'predecessor': 'First Interregnum',
        'heir_status': 'Daughter Nefertiti succeeded directly',
        'line_note': 'First monarch chosen by the Feather, proving succession could pass beyond birth origin.',
    },
    {
        'order': 4,
        'number': 'Jebediah IV',
        'name': 'Nefertiti',
        'title': 'The Warrior Queen',
        'succession_type': 'Hereditary Succession',
        'predecessor': 'Shulgi of Uru',
        'heir_status': 'No spouse and no children',
        'line_note': 'Killed in battle and left no heir, causing the Second Interregnum.',
    },
    {
        'order': 5,
        'number': 'Jebediah V',
        'name': 'Kang',
        'title': 'The Defender',
        'succession_type': 'Quest-Crowned',
        'predecessor': 'Second Interregnum',
        'heir_status': 'Only son died at age four',
        'line_note': 'His line ended in childhood mortality and began the Thousand-Year Interregnum.',
    },
    {
        'order': 6,
        'number': 'Jebediah VI',
        'name': 'Augustus of Chutopia',
        'title': 'The Immigrant King',
        'succession_type': 'Quest-Crowned',
        'predecessor': 'Third Interregnum',
        'heir_status': 'Son Trajan inherited',
        'line_note': 'Reopened the direct bloodline through his son despite intense political opposition.',
    },
    {
        'order': 7,
        'number': 'Jebediah VII',
        'name': 'Trajan',
        'title': 'The Unremarkable',
        'succession_type': 'Hereditary Succession',
        'predecessor': 'Augustus of Chutopia',
        'heir_status': 'Daughter predeceased him; no surviving heir',
        'line_note': 'His branch ended quietly, beginning the Fourth Interregnum.',
    },
    {
        'order': 8,
        'number': 'Jebediah VIII',
        'name': 'Khosrow',
        'title': 'The Immortal Fool',
        'succession_type': 'Quest-Crowned',
        'predecessor': 'Fourth Interregnum',
        'heir_status': 'Five children all deceased in the same week',
        'line_note': 'All immediate descendants died, creating a total collapse of succession continuity.',
    },
    {
        'order': 9,
        'number': 'Jebediah IX',
        'name': 'Musta',
        'title': 'The Poisoned Advance',
        'succession_type': 'Quest-Crowned',
        'predecessor': 'Fifth Interregnum',
        'heir_status': 'No spouse and no children',
        'line_note': 'Assassination in the field ended his branch and triggered a seven-century vacancy.',
    },
    {
        'order': 10,
        'number': 'Jebediah X',
        'name': 'Napoleon',
        'title': 'The Youngest and The Greatest',
        'succession_type': 'Quest-Crowned',
        'predecessor': 'Sixth Interregnum',
        'heir_status': 'Youngest surviving son succeeded',
        'line_note': 'Restored long-term hereditary continuity after seven hundred years without a crown.',
    },
    {
        'order': 11,
        'number': 'Jebediah XI',
        'name': 'The Industrialist King',
        'title': 'Son of Napoleon',
        'succession_type': 'Hereditary Succession',
        'predecessor': 'Napoleon',
        'heir_status': 'Two sons survived: Stalin (designated), Churchill (younger)',
        'line_note': 'Succession crisis shifted from inheritance shortage to a contested heir.',
    },
    {
        'order': 12,
        'number': 'Jebediah XII',
        'name': 'Churchill',
        'title': 'The Fratricide King',
        'succession_type': 'Crisis Succession',
        'predecessor': 'Industrialist line (after Stalin was killed)',
        'heir_status': 'No surviving heir',
        'line_note': 'A fratricide accession preserved the crown but ended his own line.',
    },
    {
        'order': 13,
        'number': 'Jebediah XIII',
        'name': 'Ali',
        'title': 'The Living King',
        'succession_type': 'Quest-Crowned',
        'predecessor': 'Seventh Interregnum',
        'heir_status': 'No heir recorded yet',
        'line_note': 'Current monarch; his succession chapter remains open.',
    },
]

SUCCESSION_BREAKS = [
    {
        'interregnum': 'First Interregnum',
        'after': 'Jebediah II — Gilgamesh',
        'cause': 'No heir after accidental death',
        'resolution': 'Shulgi of Uru completed the first successful Quest',
    },
    {
        'interregnum': 'Second Interregnum',
        'after': 'Jebediah IV — Nefertiti',
        'cause': 'Killed in battle with no spouse or children',
        'resolution': 'Kang completed the Quest and restored the crown',
    },
    {
        'interregnum': 'Third Interregnum',
        'after': 'Jebediah V — Kang',
        'cause': 'Only son died in childhood',
        'resolution': 'Augustus completed the Quest after one thousand years',
    },
    {
        'interregnum': 'Fourth Interregnum',
        'after': 'Jebediah VII — Trajan',
        'cause': 'Daughter predeceased him; no surviving heir',
        'resolution': 'Khosrow was crowned through the Quest',
    },
    {
        'interregnum': 'Fifth Interregnum',
        'after': 'Jebediah VIII — Khosrow',
        'cause': 'Khosrow and all five children died in a single week',
        'resolution': 'Musta ended the Long Quiet via Quest succession',
    },
    {
        'interregnum': 'Sixth Interregnum',
        'after': 'Jebediah IX — Musta',
        'cause': 'No spouse and no children at death',
        'resolution': 'Napoleon completed the Quest at age fourteen',
    },
    {
        'interregnum': 'Seventh Interregnum',
        'after': 'Jebediah XII — Churchill',
        'cause': 'No surviving heir after the Great War era',
        'resolution': 'Ali completed the final proclaimed Quest',
    },
]

GEOGRAPHY = [
    {
        'period': 'The Founding Era — Adam (Jebediah I)',
        'description': (
            'At its founding, Jebetopia was a northern territory in what is now Canada. The most '
            'significant act of this era was the conquest of Marion M. Graham Collegiate — a prosperous, '
            'centrally located territory with fertile land, navigable waterways, and natural defensibility '
            'that made it the obvious heart of any viable kingdom. It was declared the eternal capital '
            'and has remained so through every reign since. The kingdom\'s borders were limited: a '
            'cluster of territories in the northern lands, united from what had been a loose alliance '
            'of clans.'
        ),
        'extent': 'Northern territories in present-day Canada',
        'capital': 'Marion M. Graham Collegiate (eternal capital)',
        'features': [
            'Marion M. Graham Collegiate — conquered and declared eternal capital',
            'Several former clan territories unified under the crown',
            'Northern geography — fertile river valleys, defensible highlands',
            'Borders limited to the founding region',
        ],
    },
    {
        'period': 'Age of Conquest — Shulgi & Nefertiti (Jebediah III & IV)',
        'description': (
            'Under Shulgi of Uru, Jebetopia made its first great leap beyond its founding borders. Over '
            'two decades of campaigning, he led the armies across the breadth of Asia, incorporating '
            'kingdom after kingdom. Jebetopia became a continental power. His daughter Nefertiti then '
            'turned south — launching a full-scale campaign to bring Africa under Jebetopian sovereignty. '
            'At the height of Nefertiti\'s reign, the empire spanned two continents: Asia and Africa. '
            'No single monarch had approached this achievement before. However, Nefertiti\'s death without '
            'an heir allowed Chutopia to seize the Middle Eastern territories during the Second '
            'Interregnum — a loss that was never fully recovered.'
        ),
        'extent': 'Asia and Africa (minus the Middle East, lost to Chutopia)',
        'capital': 'Marion M. Graham Collegiate (capital), with administrative centres across Asia and Africa',
        'features': [
            'All of Asia — conquered by Shulgi',
            'All of Africa — conquered by Nefertiti',
            'Middle East — lost to Chutopia during the Second Interregnum',
            'First true multi-continental empire in Jebetopian history',
        ],
    },
    {
        'period': 'After the Thousand-Year Wait — Augustus of Chutopia (Jebediah VI)',
        'description': (
            'After a thousand years of High Council governance during the Third Interregnum, the empire '
            'had held its shape but accumulated vulnerabilities. Augustus of Chutopia — the first Chood '
            'ever crowned — launched campaigns that brought the vast Russian territories under Jebetopian '
            'sovereignty and spent decades fortifying the empire\'s borders. Under his reign, Jebetopia '
            'ceased to bleed territory and consolidated into the most defensible shape it had yet achieved. '
            'The Chutopian nationalist who assassinated him at fifty could not undo this work — the '
            'borders held.'
        ),
        'extent': 'Asia, Africa (minus Middle East), plus Russia',
        'capital': 'Marion M. Graham Collegiate',
        'features': [
            'Russia — conquered by Augustus',
            'Borders significantly fortified and consolidated',
            'Chutopia\'s influence in the east partially countered',
            'First major territorial gain since Nefertiti\'s reign centuries before',
        ],
    },
    {
        'period': 'The Westward Push — Musta (Jebediah IX)',
        'description': (
            'After the Long Quiet under Khosrow and the three-hundred-year Fifth Interregnum, Musta turned '
            'the empire\'s attention to Europe for the first time. His campaigns swept through Italy, '
            'France, and most of Germany before being halted in Central Europe by a Chutopian strategy '
            'of supporting European resistance. His assassination by a Chutopian agent at age twenty-eight '
            'ended the push before it could reach the Balkans. The European territories he conquered were '
            'held during the subsequent seven-hundred-year Sixth Interregnum but not expanded.'
        ),
        'extent': 'Asia, Africa (minus Middle East), Russia, plus Italy, France, and most of Germany',
        'capital': 'Marion M. Graham Collegiate',
        'features': [
            'Italy — first European territory',
            'France — conquered in rapid advance',
            'Most of Germany — secured before the advance stalled',
            'Push into Bulgaria and the Balkans — abandoned after Musta\'s assassination',
        ],
    },
    {
        'period': 'The Peak of Empire — Napoleon (Jebediah X)',
        'description': (
            'Napoleon spent a decade building infrastructure, universities, and meritocratic institutions '
            'before he turned twenty-four and launched the European War. Five years of relentless '
            'campaigning absorbed the entire European continent into the empire. The British Isles fell. '
            'Every European nation fell. All of Europe, combined with the existing territories across '
            'Asia, Africa, and Russia, made Napoleon\'s empire the largest territorial achievement in '
            'Jebetopian history — and arguably the largest empire the world had ever seen. Over five '
            'million soldiers died in the European War.'
        ),
        'extent': 'All of Europe, Asia, Africa (minus Middle East), Russia — the largest empire in history',
        'capital': 'Marion M. Graham Collegiate (historical capital); administrative network across the globe',
        'features': [
            'All of Europe — absorbed in the five-year European War',
            'British Isles — fell during the campaign',
            'Five million soldiers died in the European War',
            'The largest territorial extent in Jebetopian history',
            'Industrial infrastructure laid by Jebediah XI doubled the effective power of these holdings',
        ],
    },
    {
        'period': 'After the Great War — Churchill and the Contraction (Jebediah XII)',
        'description': (
            'The thirty-year Great War against the unified Chutopian alliance bled the empire beyond its '
            'capacity to hold everything it had. The Peace of the Divided World was the result of mutual '
            'exhaustion: Jebetopia surrendered most of its European territories and received formal '
            'sovereignty over the whole of North America. In the decade that followed, Asia, Africa, and '
            'the remaining European holdings declared independence or simply ceased to communicate with '
            'the capital. The empire shrank from a global giant to a northern kingdom. What remained '
            'was the core: the northern territories and the North American continent. Over ninety million '
            'people died in the Great War.'
        ),
        'extent': 'Northern territories and North America (Canada and surrounding lands)',
        'capital': 'Marion M. Graham Collegiate',
        'features': [
            'North America — formally secured by the Peace of the Divided World',
            'Most of Europe — surrendered under the peace terms',
            'Asia, Africa, Russia — declared independence in the post-war decade',
            'Empire of centuries reduced to a northern kingdom in one generation',
            '90 million dead — the deadliest conflict in history',
        ],
    },
    {
        'period': 'The Present Kingdom — Ali (Jebediah XIII)',
        'description': (
            'Ali inherited a kingdom dramatically smaller than any of his predecessors since the founding '
            'era, but one with something none of the great empires had: a constitution that has never been '
            'amended, a faith unchanged across thirteen reigns, and an identity that has survived '
            'everything history has thrown at it. The kingdom is centered on Canada and the northern '
            'territories, with Marion M. Graham Collegiate still serving as the eternal capital it has '
            'been since Adam\'s founding conquest. What comes next is unwritten.'
        ),
        'extent': 'Northern territories centered on what was once called Canada',
        'capital': 'Marion M. Graham Collegiate — eternal capital since the founding',
        'features': [
            'Canada and surrounding northern territories — the core of the present kingdom',
            'First Constitution intact — never amended across thirteen reigns',
            'Marion M. Graham Collegiate — eternal capital since Jebediah I',
            'The High Council still convenes in the same hall as at the founding',
            'The faith of the Just God still practiced across the land',
        ],
    },
]

ERAS = [
    {
        'name': 'Foundation Era',
        'years': 'The Dawn of the Kingdom — Adam & Eve',
        'description': (
            'The founding period of Jebetopia under Adam and Eve — Jebediah I and Sophia I. The kingdom '
            'was established from a coalition of clans, the eternal capital founded at Marion M. Graham '
            'Collegiate, and every institution that would define the kingdom for centuries created: the '
            'High Council, the First Constitution, the faith of the Just God, and the tradition of the '
            'Quest of the Feather.'
        ),
    },
    {
        'name': 'The Nationalist Era',
        'years': 'Early Kingdom — Gilgamesh (Jebediah II)',
        'description': (
            'Under Gilgamesh, Jebetopia\'s pride curdled into contempt for the neighboring Choods. The '
            'nation to the east was renamed Chutopia. Gilgamesh\'s classification of Choods as inferior '
            'became state policy and culture — durable far beyond his reign. He died in a gunpowder '
            'accident, leaving no heir and triggering the First Interregnum.'
        ),
    },
    {
        'name': 'Age of Conquest',
        'years': 'Shulgi of Uru & Nefertiti (Jebediah III & IV)',
        'description': (
            'The greatest military expansion in early Jebetopian history. Shulgi conquered all of Asia '
            'and built the professional military that would serve the empire for centuries. His daughter '
            'Nefertiti conquered Africa, creating a two-continent empire. Her death in battle at '
            'twenty-something triggered the Second Interregnum, during which Chutopia seized the '
            'Middle East — a wound that never fully healed.'
        ),
    },
    {
        'name': 'Age of Defense',
        'years': 'Kang (Jebediah V)',
        'description': (
            'Kang had no interest in conquest. He spent his reign defending the empire\'s exposed borders '
            'against a Chutopia emboldened by the Second Interregnum. He succeeded through tactical '
            'brilliance and the fierce personal loyalty of soldiers who knew their king by name. He died '
            'of exhaustion. His son died of fever at four. The Third Interregnum — one thousand years — '
            'began.'
        ),
    },
    {
        'name': 'The Thousand-Year Wait (Third Interregnum)',
        'years': 'After Kang — One Thousand Years of High Council governance',
        'description': (
            'The longest vacancy in Jebetopian history. The High Council governed for a millennium. The '
            'empire held its shape but stagnated — expanding nowhere, reforming nothing. Then a Chood '
            'named Augustus completed the Quest and ended the wait.'
        ),
    },
    {
        'name': 'The Immigrant Era',
        'years': 'Augustus of Chutopia (Jebediah VI)',
        'description': (
            'The most ironic event in Jebetopian history: after a thousand years, the throne went to a '
            'Chood — a native son of the nation Gilgamesh had declared inferior. Augustus conquered '
            'Russia, fortified the empire, and proved his critics wrong through deeds. He was assassinated '
            'at fifty by a Chutopian nationalist who could not accept the truth his reign demonstrated.'
        ),
    },
    {
        'name': 'Age of Stagnation',
        'years': 'Trajan (Jebediah VII)',
        'description': (
            'Trajan was an ordinary man in an extraordinary seat. His thirty-four-year reign produced no '
            'great achievement and no great disaster. The empire endured. His daughter predeceased him; '
            'he died of dysentery at sixty-four. Some historians argue that his quiet peacetime reign '
            'gave the empire a generation of recovery it badly needed.'
        ),
    },
    {
        'name': 'Age of Medicine and Madness',
        'years': 'Khosrow (Jebediah VIII) — 600 AD to 810 AD',
        'description': (
            'Khosrow discovered the Prolongation — a treatment to extend human life indefinitely, at the '
            'cost of recurring catastrophic memory loss. He lived 210 years, cycling through brilliance '
            'and fog. His five children ended his suffering by carrying him to a volcano, then leaped in '
            'after him, taking the secret forever. The Fifth Interregnum — the Long Quiet — followed.'
        ),
    },
    {
        'name': 'The Westward Push',
        'years': 'Musta (Jebediah IX)',
        'description': (
            'Musta was nineteen when he was crowned and at war before the coronation was finished. He '
            'swept through Italy, France, and Germany before Chutopian interference halted him. Poisoned '
            'by an agent in his own supply column at twenty-eight, he left no heir and triggered the '
            'seven-hundred-year Sixth Interregnum.'
        ),
    },
    {
        'name': 'Age of Modernity',
        'years': 'Napoleon (Jebediah X) — crowned age 14, died 1869',
        'description': (
            'Napoleon spent a decade building infrastructure and meritocratic institutions before '
            'conquering all of Europe in five years. He lived to see his empire become the largest in '
            'history and died peacefully in 1869. His son, the Industrialist King, transformed it with '
            'steam power. His other son Churchill then had to fight to keep it alive.'
        ),
    },
    {
        'name': 'Age of Industry',
        'years': 'The Industrialist King (Jebediah XI)',
        'description': (
            'Napoleon\'s surviving son made peace the organizing principle of his reign and used the '
            'resulting space to fund the invention of the steam engine. Jebetopia became the first '
            'industrialized state in the known world. The wealth it generated exceeded even Napoleon\'s '
            'conquests. He died of testicular cancer, leaving behind Stalin and Churchill.'
        ),
    },
    {
        'name': 'Age of the Great War',
        'years': 'Churchill (Jebediah XII) — crowned 1905',
        'description': (
            'Churchill killed his brother Stalin to prevent a dangerous reign, then spent thirty years '
            'fighting the deadliest war in history against the Chutopian alliance. Over ninety million '
            'died. The Peace of the Divided World secured North America but surrendered Europe. The outer '
            'territories then fell away independently. Jebetopia shrank from global empire to northern '
            'kingdom in a generation.'
        ),
    },
    {
        'name': 'The Present Era',
        'years': 'Ali (Jebediah XIII) — quest-crowned age 15, currently reigning',
        'description': (
            'Ali inherited a kingdom small by historical standards but whole in identity. The First '
            'Constitution is intact. The High Council still meets. The faith of the Just God is still '
            'practiced. The eternal capital still stands. What comes next has not been written.'
        ),
    },
]


TIMELINE_EVENTS = [
    {
        'label': 'Founding of Jebetopia',
        'period': 'Dawn of the Kingdom',
        'type': 'foundation',
        'tags': ['foundation'],
        'summary': (
            'Adam and Eve establish Jebetopia, conquer Marion M. Graham Collegiate as the eternal '
            'capital, and establish the High Council and First Constitution.'
        ),
    },
    {
        'label': 'Jebediah I — Adam, The Founder',
        'period': 'Foundation Era',
        'type': 'monarch',
        'tags': ['monarch', 'foundation'],
        'summary': 'Builds the institutional framework that outlives every later reign.',
    },
    {
        'label': 'Jebediah II — Gilgamesh, The Nationalist',
        'period': 'Early Kingdom Era',
        'type': 'monarch',
        'tags': ['monarch'],
        'summary': 'Renames Chutopia and dies in a gunpowder accident without an heir.',
    },
    {
        'label': 'First Interregnum',
        'period': 'After Gilgamesh',
        'type': 'interregnum',
        'tags': ['interregnum'],
        'summary': 'The High Council proclaims the Quest of the Feather for the first time.',
    },
    {
        'label': 'Jebediah III — Shulgi of Uru',
        'period': 'Quest-Crowned Era',
        'type': 'monarch',
        'tags': ['monarch', 'quest', 'expansion'],
        'summary': 'First quest-crowned king; conquers Asia and reforms the military.',
    },
    {
        'label': 'Jebediah IV — Nefertiti, The Warrior Queen',
        'period': 'Age of Conquest',
        'type': 'monarch',
        'tags': ['monarch', 'expansion'],
        'summary': 'Conquers Africa and dies in battle in her mid-twenties with no heir.',
    },
    {
        'label': 'Second Interregnum',
        'period': 'A generation',
        'type': 'interregnum',
        'tags': ['interregnum'],
        'summary': 'Chutopia seizes the Middle East while the High Council governs.',
    },
    {
        'label': 'Jebediah V — Kang, The Defender',
        'period': 'Age of Defense',
        'type': 'monarch',
        'tags': ['monarch', 'quest', 'war'],
        'summary': 'Holds the empire together against Chutopian pressure for two decades.',
    },
    {
        'label': 'Third Interregnum',
        'period': 'One thousand years',
        'type': 'interregnum',
        'tags': ['interregnum'],
        'summary': 'The longest vacancy in history; the empire stagnates under council rule.',
    },
    {
        'label': 'Jebediah VI — Augustus of Chutopia',
        'period': 'After the thousand-year wait',
        'type': 'monarch',
        'tags': ['monarch', 'quest', 'expansion'],
        'summary': 'First Chood monarch; conquers Russia and fortifies the empire.',
    },
    {
        'label': 'Jebediah VII — Trajan, The Unremarkable',
        'period': 'Age of Stagnation',
        'type': 'monarch',
        'tags': ['monarch'],
        'summary': 'A stable but unremarkable reign ending with no surviving heir.',
    },
    {
        'label': 'Fourth Interregnum',
        'period': 'Several hundred years',
        'type': 'interregnum',
        'tags': ['interregnum'],
        'summary': 'Regional nobles grow stronger while Chutopia expands influence.',
    },
    {
        'label': 'Jebediah VIII — Khosrow, The Immortal Fool',
        'period': 'Crowned 600 AD',
        'type': 'monarch',
        'tags': ['monarch', 'quest'],
        'summary': 'Lives 210 years through Prolongation before his children end his suffering.',
    },
    {
        'label': 'Fifth Interregnum — The Long Quiet',
        'period': 'Three hundred years',
        'type': 'interregnum',
        'tags': ['interregnum'],
        'summary': 'Stable but static council rule after Khosrow and his children die.',
    },
    {
        'label': 'Jebediah IX — Musta, The Poisoned Advance',
        'period': 'Age of the Westward Push',
        'type': 'monarch',
        'tags': ['monarch', 'quest', 'expansion', 'war'],
        'summary': 'Rapid conquest into Europe ends with assassination in the field at age 28.',
    },
    {
        'label': 'Sixth Interregnum',
        'period': 'Seven hundred years',
        'type': 'interregnum',
        'tags': ['interregnum'],
        'summary': 'No crowned monarch for seven centuries until a boy named Napoleon succeeds.',
    },
    {
        'label': 'Jebediah X — Napoleon, The Greatest',
        'period': 'Age of Modernity',
        'type': 'monarch',
        'tags': ['monarch', 'quest', 'expansion', 'war'],
        'summary': 'Crowned at 14; conquers all Europe and raises the empire to its peak.',
    },
    {
        'label': 'Jebediah XI — The Industrialist King',
        'period': 'Age of Industry',
        'type': 'monarch',
        'tags': ['monarch'],
        'summary': 'Leads peace and industrialization, including steam-engine development.',
    },
    {
        'label': 'Jebediah XII — Churchill, The Fratricide King',
        'period': 'Crowned 1905',
        'type': 'monarch',
        'tags': ['monarch', 'war'],
        'summary': 'Leads Jebetopia through the 30-year Great War and post-war contraction.',
    },
    {
        'label': 'Seventh Interregnum — The Final Quest',
        'period': 'After Churchill',
        'type': 'interregnum',
        'tags': ['interregnum'],
        'summary': 'The reduced kingdom waits until Ali ends the final interregnum.',
    },
    {
        'label': 'Jebediah XIII — Ali, The Living King',
        'period': 'Present day',
        'type': 'monarch',
        'tags': ['monarch', 'quest', 'present'],
        'summary': 'Quest-crowned at 15; rules the modern kingdom centered on Canada.',
    },
]


def build_world_map_figure():
    era_data = {
        'founding': {
            'label': 'Founding Core',
            'subtitle': 'Adam (Jebediah I) founds the kingdom — First Constitution written, never amended',
            'color': 'rgba(201,168,76,0.55)',
            'line': '#c9a84c',
            'plates': [
                {
                    'name': 'Founding Corelands — Western Canada',
                    'tip': (
                        'The original clan territories unified by Adam (Jebediah I). '
                        'Marion M. Graham Collegiate was conquered and declared the eternal capital. '
                        'The First Constitution — never amended across 13 reigns — was written here with Sophia I (Eve).'
                    ),
                    'lon': [-132, -118, -104, -98, -107, -124, -132],
                    'lat': [49, 56, 58, 52, 47, 45, 49],
                },
            ],
            'cities': [
                {'name': 'Marion M. Graham Collegiate (Eternal Capital)', 'lon': -110.0, 'lat': 52.0},
            ],
        },
        'peak': {
            'label': 'Imperial Peak',
            'subtitle': "Napoleon's European War completes the world's largest empire — 5 million soldiers die",
            'color': 'rgba(217,188,103,0.42)',
            'line': '#d9bc67',
            'plates': [
                {
                    'name': 'Crown Homeland — North America',
                    'tip': (
                        'The founding territory: political, constitutional, and spiritual heart of the empire '
                        'throughout every expansion. Marion M. Graham Collegiate remained eternal capital '
                        'even when the empire spanned continents.'
                    ),
                    'lon': [-145, -126, -105, -84, -62, -64, -95, -122, -145],
                    'lat': [70, 74, 72, 65, 55, 44, 40, 48, 70],
                },
                {
                    'name': 'European Front — Napoleon (Jebediah X)',
                    'tip': (
                        'Conquered in the five-year European War by Napoleon (Jebediah X), crowned at 14. '
                        'The British Isles fell. Every European nation fell. '
                        'Over 5 million soldiers died. Napoleon called this "the price of permanence." '
                        'Later surrendered under the Peace of the Divided World.'
                    ),
                    'lon': [-11, 6, 24, 34, 31, 11, -3, -11],
                    'lat': [37, 45, 54, 63, 40, 35, 36, 37],
                },
                {
                    'name': 'Asian Theater — Shulgi (Jebediah III)',
                    'tip': (
                        'Conquered over two decades by Shulgi of Uru (Jebediah III), the first quest-crowned king. '
                        'The Shulgian military reforms — professional officer class, new logistics — '
                        'remained the army\'s foundation for centuries. '
                        'Note: The Middle East was later seized by Chutopia during the Second Interregnum.'
                    ),
                    'lon': [28, 52, 86, 115, 139, 128, 92, 60, 34, 28],
                    'lat': [36, 45, 55, 58, 48, 26, 8, 10, 24, 36],
                },
                {
                    'name': 'Russian Territories — Augustus (Jebediah VI)',
                    'tip': (
                        'Conquered by Augustus of Chutopia (Jebediah VI) after the Thousand-Year Third Interregnum. '
                        'Augustus was the first Chood ever crowned — born in the rival nation Chutopia, '
                        'he emigrated and proved a Chood could serve Jebetopia as fully as anyone born within its borders. '
                        'He was assassinated at 50 by a nationalist who could not accept this truth.'
                    ),
                    'lon': [32, 54, 86, 118, 146, 154, 124, 96, 68, 42, 32],
                    'lat': [50, 60, 69, 71, 66, 56, 50, 48, 46, 47, 50],
                },
                {
                    'name': 'African Theater — Nefertiti (Jebediah IV)',
                    'tip': (
                        'Conquered by Nefertiti (Jebediah IV), crowned at age 17. '
                        'She personally fought alongside her armies in every major engagement — '
                        'her soldiers fought harder for knowing it. '
                        'At her peak, the empire spanned two continents. No monarch matched this for centuries. '
                        'She died in battle in her mid-twenties with no heir.'
                    ),
                    'lon': [-17, 10, 33, 45, 30, 12, -5, -17],
                    'lat': [34, 37, 31, 10, -18, -35, -28, 34],
                },
            ],
            'cities': [
                {'name': 'Marion M. Graham Collegiate', 'lon': -110.0, 'lat': 52.0},
                {'name': 'Imperial Western HQ', 'lon': 2.3, 'lat': 48.9},
                {'name': 'Shulgian Eastern Command', 'lon': 77.2, 'lat': 28.6},
                {'name': 'Augustan Russian Command', 'lon': 37.6, 'lat': 55.7},
                {'name': 'Nefertitian Southern Command', 'lon': 17.0, 'lat': -1.0},
                {'name': 'Pacific Outpost', 'lon': 131.0, 'lat': 32.0},
            ],
        },
        'present': {
            'label': 'Present Realm',
            'subtitle': 'Ali (Jebediah XIII) rules — 13 reigns, First Constitution never amended',
            'color': 'rgba(191,162,91,0.60)',
            'line': '#bfa25b',
            'plates': [
                {
                    'name': 'Modern Crown Realm — Canada',
                    'tip': (
                        'Post-Great War kingdom under Ali (Jebediah XIII), quest-crowned at age 15. '
                        'The Peace of the Divided World secured formal North American sovereignty '
                        'after thirty years of the Great War (90 million dead). '
                        'Asia, Africa, Russia, and Europe declared independence in the post-war decade. '
                        'The First Constitution — written at the founding — has never been amended.'
                    ),
                    'lon': [-132, -118, -104, -96, -88, -86, -98, -113, -126, -132],
                    'lat': [55, 60, 61, 58, 53, 48, 45, 46, 49, 55],
                },
            ],
            'cities': [
                {'name': 'Marion M. Graham Collegiate (Eternal Capital)', 'lon': -110.0, 'lat': 52.0},
                {'name': 'High Council Hall', 'lon': -106.0, 'lat': 51.5},
            ],
        },
    }

    # Chutopia — the eternal rival, shown in every era with era-specific context
    chutopia_configs = {
        'founding': {
            'name': 'Chutopia — Eastern Rival State',
            'fill': 'rgba(155,45,35,0.38)',
            'line': 'rgba(200,70,55,0.70)',
            'tip': (
                'Named and declared "inferior" by Gilgamesh (Jebediah II). '
                'Gilgamesh renamed this neighboring eastern nation "Chutopia" and classified its people the Choods as inferior beings. '
                'He argued endlessly with court theologians who pointed out the Just God '
                'judged Choods by the same standard as Jebetopians. He never won those arguments. '
                'This rivalry would shape centuries of Jebetopian history.'
            ),
        },
        'peak': {
            'name': 'Chutopia — Growing Rival',
            'fill': 'rgba(155,45,35,0.30)',
            'line': 'rgba(200,70,55,0.60)',
            'tip': (
                'Chutopia grew stronger while Jebetopia expanded outward across continents. '
                'It fed intelligence to European powers resisting Musta\'s advance, '
                'and ultimately launched the coordinated Great War through its alliance across the Americas — '
                'the most ambitious military operation in Chutopian history. '
                'Augustus — born a Chood — proved a Chood could rule Jebetopia, but was assassinated for it.'
            ),
        },
        'present': {
            'name': 'Former Chutopian Territory',
            'fill': 'rgba(155,45,35,0.14)',
            'line': 'rgba(200,70,55,0.35)',
            'tip': (
                'After thirty years of the Great War, the Peace of the Divided World '
                'transferred formal North American sovereignty to Jebetopia. '
                'The Chutopian alliance was dissolved. '
                'The rivalry that began when Gilgamesh renamed this land — spanning thirteen reigns — is over.'
            ),
        },
    }
    # Chutopia in eastern North America: the "eastern neighbor" of the founding core
    chutopia_lon = [-106, -84, -72, -67, -72, -84, -100, -106]
    chutopia_lat = [55, 57, 52, 46, 40, 37, 42, 55]

    fig = go.Figure()
    era_order = ['founding', 'peak', 'present']
    trace_groups = {key: [] for key in era_order}
    tidx = 0

    # Chutopia traces (one per era for visibility control)
    for era_key in era_order:
        ch = chutopia_configs[era_key]
        fig.add_trace(
            go.Scattergeo(
                lon=chutopia_lon,
                lat=chutopia_lat,
                mode='lines',
                fill='toself',
                fillcolor=ch['fill'],
                line=dict(color=ch['line'], width=1.5),
                name=ch['name'],
                hovertemplate='<b>' + ch['name'] + '</b><br>' + ch['tip'] + '<extra></extra>',
                visible=(era_key == 'founding'),
                showlegend=True,
            )
        )
        trace_groups[era_key].append(tidx)
        tidx += 1

    # Jebetopian territory plates per era
    for era_key in era_order:
        era = era_data[era_key]
        for plate in era['plates']:
            fig.add_trace(
                go.Scattergeo(
                    lon=plate['lon'],
                    lat=plate['lat'],
                    mode='lines',
                    fill='toself',
                    fillcolor=era['color'],
                    line=dict(color=era['line'], width=1.8),
                    name=plate['name'],
                    hovertemplate=(
                        '<b>' + plate['name'] + '</b><br>'
                        + plate['tip']
                        + '<br><i>Era: ' + era['label'] + '</i><extra></extra>'
                    ),
                    visible=(era_key == 'founding'),
                )
            )
            trace_groups[era_key].append(tidx)
            tidx += 1

        # City / strategic seat markers
        fig.add_trace(
            go.Scattergeo(
                lon=[c['lon'] for c in era['cities']],
                lat=[c['lat'] for c in era['cities']],
                mode='markers+text',
                marker=dict(
                    size=9,
                    color='#f0e6c8',
                    symbol='circle',
                    line=dict(color=era['line'], width=1.5),
                ),
                text=[c['name'] for c in era['cities']],
                textposition='top right',
                textfont=dict(color='#f0e6c8', size=10),
                name=era['label'] + ' — Strategic Seats',
                hovertemplate='<b>%{text}</b><br>Era: ' + era['label'] + '<extra></extra>',
                visible=(era_key == 'founding'),
            )
        )
        trace_groups[era_key].append(tidx)
        tidx += 1

    total_traces = tidx
    buttons = []
    for era_key in era_order:
        visibility = [False] * total_traces
        for ti in trace_groups[era_key]:
            visibility[ti] = True
        era = era_data[era_key]
        buttons.append({
            'label': era['label'],
            'method': 'update',
            'args': [
                {'visible': visibility},
                {'title': {'text': '<b>' + era['label'] + '</b>  <sup>— ' + era['subtitle'] + '</sup>'}},
            ],
        })

    fig.update_layout(
        paper_bgcolor='#100c04',
        plot_bgcolor='#100c04',
        margin=dict(l=0, r=0, t=60, b=0),
        height=540,
        title={
            'text': (
                '<b>Founding Core</b>  '
                '<sup>— Adam (Jebediah I) founds the kingdom — First Constitution written, never amended</sup>'
            ),
            'font': {'color': '#d4c9a8', 'size': 14},
            'x': 0.01,
            'xanchor': 'left',
        },
        geo=dict(
            projection_type='natural earth',
            bgcolor='#0f1824',
            showframe=False,
            showcoastlines=True,
            coastlinecolor='rgba(216,204,171,0.50)',
            landcolor='rgba(47,42,26,0.9)',
            showland=True,
            showcountries=True,
            countrycolor='rgba(216,204,171,0.28)',
            oceancolor='#0f1824',
            showocean=True,
            showrivers=True,
            rivercolor='rgba(100,155,210,0.38)',
            showlakes=True,
            lakecolor='rgba(15,24,36,0.85)',
            lataxis=dict(showgrid=True, gridcolor='rgba(216,204,171,0.10)'),
            lonaxis=dict(showgrid=True, gridcolor='rgba(216,204,171,0.10)'),
        ),
        updatemenus=[{
            'type': 'buttons',
            'buttons': buttons,
            'direction': 'right',
            'showactive': True,
            'x': 0.01,
            'y': 1.13,
            'bgcolor': '#1a1408',
            'bordercolor': '#4a3c18',
            'font': {'color': '#d4c9a8', 'size': 12},
        }],
        legend=dict(
            bgcolor='rgba(15,12,4,0.88)',
            bordercolor='rgba(58,46,16,0.8)',
            borderwidth=1,
            font=dict(color='#c9b88a', size=10),
            x=0.01,
            y=0.01,
            xanchor='left',
            yanchor='bottom',
        ),
    )

    return fig.to_plotly_json()


@app.route('/')
def index():
    return render_template('index.html', monarchs=MONARCHS)


@app.route('/history')
def history():
    return render_template(
        'history.html',
        monarchs=MONARCHS,
        interregnums=INTERREGNUMS,
        eras=ERAS,
        foundation=FOUNDATION,
    )


@app.route('/monarch/<monarch_id>')
def monarch(monarch_id):
    m = next((m for m in MONARCHS if m['id'] == monarch_id), None)
    if not m:
        return redirect(url_for('history'))
    interregnum = INTERREGNUMS.get(monarch_id)
    return render_template('monarch.html', monarch=m, monarchs=MONARCHS, interregnum=interregnum)


@app.route('/geography')
def geography():
    return render_template('geography.html', periods=GEOGRAPHY, world_map_figure=build_world_map_figure())


@app.route('/timeline')
def timeline():
    return render_template('timeline.html', events=TIMELINE_EVENTS)


@app.route('/bloodline')
def bloodline():
    return render_template('bloodline.html', bloodline=BLOODLINE, succession_breaks=SUCCESSION_BREAKS)


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        birthplace = request.form.get('birthplace', '').strip()
        occupation = request.form.get('occupation', '').strip()
        pledge = request.form.get('pledge')
        email = request.form.get('email', '').strip()

        errors = []
        if not name:
            errors.append('Full name is required.')
        if not birthplace:
            errors.append('Place of origin is required.')
        if not occupation:
            errors.append('Occupation is required.')
        if not pledge:
            errors.append('You must take the Citizen\'s Pledge to register.')

        if errors:
            for e in errors:
                flash(e, 'error')
            return render_template('signup.html', form_data=request.form)

        citizens = load_citizens()
        citizen_number = len(citizens) + 1
        new_citizen = {
            'id': citizen_number,
            'name': name,
            'birthplace': birthplace,
            'occupation': occupation,
            'email': email,
            'registered': datetime.now().strftime('%Y-%m-%d %H:%M'),
            'citizen_number': f'JEB-{citizen_number:05d}',
        }
        citizens.append(new_citizen)
        save_citizens(citizens)

        flash(
            f'Welcome, {name}! Your Citizen Number is JEB-{citizen_number:05d}. '
            f'Long live Jebetopia and the reign of Jebediah the Thirteenth!',
            'success'
        )
        return redirect(url_for('signup'))

    return render_template('signup.html', form_data={})


@app.route('/citizens')
def citizens():
    all_citizens = load_citizens()
    return render_template('citizens.html', citizens=all_citizens)


if __name__ == '__main__':
    os.makedirs('data', exist_ok=True)
    print("Starting the Royal Chronicles of Jebetopia...")
    print("Visit: http://127.0.0.1:5000")
    app.run(debug=True)
