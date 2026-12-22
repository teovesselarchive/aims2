"""Training and recovery articles for the AIMS journal."""

_SPORTS_REVIEW = (
    'Davis HL, Alabed S and Chico TJA, Effect of sports massage on performance and recovery: a systematic review and meta-analysis, BMJ Open Sport & Exercise Medicine, 2020',
    'https://bmjopensem.bmj.com/content/6/1/e000614',
)
_DOMS = (
    'Cleveland Clinic, Delayed Onset Muscle Soreness (DOMS), 2025',
    'https://my.clevelandclinic.org/health/diseases/delayed-onset-muscle-soreness',
)
_VISIT = ('AIMS Sports Recovery, Your first 90 minutes', './#process')

ARTICLES = [
    {
        'slug': 'sports-massage-tight-calves-running',
        'title': 'Can sports massage help runners with tight calves?',
        'seo': 'Sports Massage for Tight Calves After Running',
        'desc': 'Learn what massage can do for sore calves, what to look for in your running log and which changes in calf pain need urgent medical attention.',
        'category': 'Running',
        'deck': 'Sports massage may take the edge off ordinary soreness after a run. Whether it changes how far your ankle bends is a different question. If your calf suddenly hurts or swells, get medical attention right away. [1] [2] [3]',
        'sections': [
            ('When does the tightness show up?', [
                'Picture two runs along the American River Parkway. On Tuesday you ran an easy three miles and walked back to the car feeling fine. On Saturday you covered the same distance, added some quick uphill stretches and woke up Sunday with two sore calves.',
                'Your mileage looks identical on paper. The effort was different. Soreness that shows up a day or two after an unfamiliar workout can fit a pattern called delayed onset muscle soreness. A sharp pain halfway up the hill calls for a different response. [3] [4]',
            ]),
            ('When to skip massage and get checked', [
                'Stop running if your calf hurts. Sudden or severe pain, swelling or a change in skin color needs immediate medical attention. Calf pain can have several causes, including a problem with blood flow. If the pain keeps coming back, talk to a healthcare professional about it. [3]',
            ]),
            ('Does massage loosen the calf muscle?', [
                'Researchers asked 29 healthy adults to take part in a study of deep calf massage. They used a footplate to measure how stiff the calf was and how far the foot could bend up toward the shin. That motion is called ankle dorsiflexion. [2]',
                'After ten minutes of massage, the researchers found no significant change in either measurement, even when they checked again half an hour later. These were healthy volunteers. The experiment leaves open the question of how a sore runner feels the next morning. [2]',
                'A larger review of sports massage studies found a small average reduction in post-exercise soreness. That makes comfort a reasonable goal to discuss with a therapist. How many extra degrees your ankle will bend is much harder to predict. [1]',
            ]),
            ('What to bring from your running log', [
                'Pick one run when you felt the tightness and one when you felt comfortable. Alongside the distance, jot down the hills, pace, any walk breaks and the first point when you noticed your calves. Include whether you felt it on one side or both.',
                'If you use a running watch, a screenshot of the elevation chart can help. Point to the stretch where you first noticed the change. It’s fine to pick a landmark like a bridge or a turn in the trail instead.',
                'If the worst part was actually walking downstairs the following morning, lead with that. At AIMS, a therapist can watch how you step down, talk through what you feel and revisit the movement after hands-on work. You can describe it instead if it hurts to demonstrate. [5]',
            ]),
        ],
        'sources': [
            _SPORTS_REVIEW,
            ('Thomson D, Gupta A, Arundell J and Crosbie J, Deep soft-tissue massage applied to healthy calf muscle has no effect on passive mechanical properties: a randomized, single-blind, cross-over study, BMC Sports Science, Medicine and Rehabilitation, 2015', 'https://pubmed.ncbi.nlm.nih.gov/26396740/'),
            ('Cleveland Clinic, Calf Muscle Pain, 2025', 'https://my.clevelandclinic.org/health/symptoms/22274-calf-muscle-pain'),
            _DOMS, _VISIT,
        ],
    },
    {
        'slug': 'massage-before-or-after-lifting-weights',
        'title': 'Should you get a massage before or after lifting weights?',
        'seo': 'Massage Before or After Lifting Weights?',
        'desc': 'Planning a sports massage around leg day? Compare a pre-lift appointment with a visit after training and see what studies found about strength and soreness.',
        'category': 'Strength training',
        'deck': 'If you’re lifting heavy and want a massage for soreness, the better fit is usually after training or on a lighter day. Research gives little reason to expect a long massage right before lifting to improve your strength. [1] [2]',
        'sections': [
            ('What if you’re going for a personal best?', [
                'You have a heavy squat session at six. The only massage appointment left today ends at five. Is it worth squeezing in both?',
                'A review of nine studies looked at massage just before physical efforts such as strength tests, jumps and sprints. The authors found no reliable strength advantage in healthy young people. In some studies, participants produced less force with their legs after longer hands-on sessions. [1]',
                'Six of the nine studies were low quality. The review gives us a reason to be cautious about trying something new before an important lift. It can’t tell us how many pounds you’ll squat or give you a precise cutoff for when to finish a massage. [1]',
            ]),
            ('How soon after the gym should you book?', [
                'There’s no clear winning appointment time in the research. In one experiment, participants worked the muscles that bend the elbow. Researchers massaged one arm for ten minutes, three hours after exercise, and left the other arm untreated after its workout. [3]',
                'The treated arm felt less sore, though muscle function recovered at a similar rate. Three hours was the timing the researchers chose for that experiment. They didn’t compare it with an appointment the next morning. [3]',
                'That leaves room for a practical decision. If you finish lifting at lunchtime and can come in comfortably later, that’s one option. If you’d spend the last half of your workout watching the clock, put the visit on a quieter day.',
            ]),
            ('How to plan around your next workout', [
                'Suppose Tuesday is leg day, Wednesday is an easy walk and Thursday is upper body. A Wednesday appointment gives you a chance to describe how your legs feel getting up from a chair the morning after squats. Bring up the Thursday workout too, especially if you’d like work on your shoulders.',
                'Be specific about what changed in the gym. Did you add a set, slow down the lowering part of each rep or switch from a barbell squat to a split squat? A quick look at your training notes can save some guesswork.',
                'If you’re still sore, ease off hard training for those muscles while they recover. A temporary drop in soreness after massage gives you limited information about how much force you can produce. [2] [4]',
                'If a lift caused pain during the set or you suspect an injury, pause and get medical advice before scheduling bodywork. Ordinary delayed soreness takes time to appear. [4]',
            ]),
        ],
        'sources': [
            ('Mine K and colleagues, Is pre-performance massage effective to improve maximal muscle strength and functional performance? A systematic review, International Journal of Sports Physical Therapy, 2018', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6159489/'),
            _SPORTS_REVIEW,
            ('Zainuddin Z and colleagues, Effects of Massage on Delayed-Onset Muscle Soreness, Swelling, and Recovery of Muscle Function, Journal of Athletic Training, 2005', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC1250256/'),
            _DOMS,
        ],
    },
    {
        'slug': 'sports-massage-delayed-onset-muscle-soreness',
        'title': 'Does sports massage help with delayed onset muscle soreness (DOMS)?',
        'seo': 'Does Sports Massage Help With DOMS After Exercise?',
        'desc': 'Why do your legs hurt two days after a workout? Learn how long DOMS usually lasts, what massage studies measured and when to seek medical help.',
        'category': 'Recovery',
        'deck': 'Sports massage may ease some of the soreness you feel a day or two after exercise. The average improvement was small in a large review. A muscle can feel better before it’s ready for another hard workout. [1] [2]',
        'sections': [
            ('Why do stairs feel harder two days later?', [
                'You hiked downhill on Sunday, drove home and walked around the grocery store without a second thought. By Tuesday you’re taking the stairs sideways because your thighs ache on every step down.',
                'That delay gives delayed onset muscle soreness its name. DOMS usually starts one to three days after you challenge your muscles in an unfamiliar way. You tend to feel it in the specific muscles you worked. It usually eases over the next few days. [2]',
                'Walking downhill asks your thigh muscles to keep working while they lengthen to slow your descent. Trainers call this an eccentric contraction. Slowly lowering a dumbbell during a curl is another example. Both can leave you surprisingly sore. [2]',
            ]),
            ('How much difference does massage make?', [
                'In 2017, researchers combined the results of 11 articles involving 504 participants. People who received massage after hard exercise reported less soreness at the 24, 48 and 72-hour checks than those who received no treatment. Those times tell you when the researchers checked in, so you don’t need to book at those exact hours. [3]',
                'A broader review in 2020 looked at 29 studies covering several outcomes, including strength and soreness. The authors found a small average benefit for soreness. The two reviews differed on whether massage improved strength, which makes it hard to use soreness alone to judge recovery. [1] [3]',
            ]),
            ('What can you do while it passes?', [
                'For mild, familiar soreness, ordinary movement like walking around the house is usually fine. Give the sore muscles a break from intense exercise. If you’re deciding whether to pay for a massage, consider how much the soreness interferes with everyday tasks. Most cases settle on their own. [2]',
                'Pick one task, like stepping down from the curb outside your apartment. How does that feel tomorrow compared with today? It’s an easier question to answer than whether your legs are fully recovered.',
                'If you’re curious whether massage helped, keep a short note on the days after similar hikes. Include how steep the descent was. Comparing a gentle loop with an all-day mountain hike could give you a misleading impression.',
            ]),
            ('When soreness needs medical care', [
                'Get medical attention immediately for pain much worse than expected, unusual weakness or tea-colored urine after exercise. These can be signs of rhabdomyolysis, a serious condition. Contact a healthcare provider if soreness lasts more than a week or you think you’ve injured yourself. [4] [2]',
            ]),
        ],
        'sources': [
            _SPORTS_REVIEW, _DOMS,
            ('Guo J and colleagues, Massage Alleviates Delayed Onset Muscle Soreness after Strenuous Exercise: A Systematic Review and Meta-Analysis, Frontiers in Physiology, 2017', 'https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2017.00747/full'),
            ('CDC National Institute for Occupational Safety and Health, Signs and Symptoms of Rhabdomyolysis, 2026', 'https://www.cdc.gov/niosh/rhabdo/signs-symptoms/index.html'),
        ],
    },
    {
        'slug': 'foam-rolling-vs-sports-massage',
        'title': 'Foam rolling vs. sports massage for sore muscles',
        'seo': 'Foam Rolling vs. Sports Massage for Recovery',
        'desc': 'Compare what a foam roller can do at home with hands-on sports massage, including soreness, flexibility, pressure and when an appointment may be worth it.',
        'category': 'Self-care',
        'deck': 'A foam roller is a practical first choice for familiar post-workout soreness you can comfortably reach. A sports massage gives you a second pair of hands and a chance to talk through a specific movement. Both may help with soreness. [1] [2] [3]',
        'sections': [
            ('What changes when you control the pressure?', [
                'With a foam roller, you use your body weight to press a muscle against a cylinder. A handheld roller lets you use your arms to adjust the pressure instead. Either way, you control where you start, how slowly you move and when you stop. [1] [4]',
                'Think about the front of your thigh after a long bike ride. You might be perfectly happy spending a few minutes with a handheld roller while you sit on the porch. If supporting yourself on the floor is the awkward part, a handheld tool might solve that problem all by itself.',
                'Keep the roller away from joints like your knees and ankles. If you have a suspected muscle tear or broken bone, get medical advice before trying to roll the area. [4]',
            ]),
            ('Which works better for recovery?', [
                'One research team looked at 21 studies of foam rollers and massage sticks. Rolling before exercise produced a small average flexibility benefit. After exercise, people reported some relief from muscle soreness. Only seven studies looked specifically at rolling after exercise. [1]',
                'A separate review of sports massage found small average improvements in flexibility and soreness. It found no clear benefit for endurance or strength. [2]',
                'It’s tempting to compare the numbers from those two reviews. The studies used different groups, tools and exercise routines. We can’t use those results to say that ten minutes on a roller is equivalent to a particular length of massage, or that one approach always works better. [1] [2]',
            ]),
            ('When is an appointment worth it?', [
                'Go back to that bike ride. Maybe your legs feel fine the next day, but reaching around to pull a bottle from your jersey pocket feels awkward every time. You’re unsure where to put a roller or what you’d even be trying to change.',
                'At AIMS, you can show a therapist that reach. Together you can decide where to focus the hands-on work, adjust the pressure and try the reach again. You’ll also have a chance to practice an exercise you can do at home. [3]',
                'Describe the roller you use at home, too. Is it a smooth cylinder, a short stick or a firm roller with ridges? Explain which parts of your routine feel awkward or uncomfortable to manage on your own.',
                'If the roller already gives you the comfort you wanted, it’s reasonable to keep things simple. If you do book, bring one question about the movement that’s been getting in your way.',
            ]),
        ],
        'sources': [
            ('Wiewelhove T and colleagues, A Meta-Analysis of the Effects of Foam Rolling on Performance and Recovery, Frontiers in Physiology, 2019', 'https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2019.00376/full'),
            _SPORTS_REVIEW, _VISIT,
            ('Cleveland Clinic, Should You Try Foam Rolling?, Health Essentials, 2023', 'https://health.clevelandclinic.org/foam-rolling'),
        ],
    },
]
