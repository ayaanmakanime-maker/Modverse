"""The events of 2026 that were checked for this episode. One entry per event:
id, month, category, event, date, used (where in the film), claim, uncertainty, sources = [(url, regex that must be found in the page text)].
verify.py opens every source, looks for the regex and keeps the sentence around it as evidence."""
E = []
def ev(id, category, event, date, used, claim, uncertainty, *sources): E.append(dict(id=id, category=category, event=event, date=date, used=used, claim=claim, uncertainty=uncertainty, sources=sources))

ev("maduro", "International affairs", "US forces capture Venezuelan president Nicolás Maduro in Caracas", "2026-01-03", "Chapter 1",
   "On 3 January 2026 US forces captured President Nicolás Maduro in Caracas and flew him out; he was brought to New York and pleaded not guilty.", "Casualty figures differ between sources and are not used.",
   ("https://news.usni.org/2026/01/03/maduro-wife-captured-by-american-forces-u-s-to-oversee-venezuela-ahead-of-new-government-trump-says", r"Maduro.{0,200}captur"),
   ("https://fortune.com/2026/01/04/nicolas-maduro-us-criminal-charges-new-york-court-dea-venezuela/", r"Maduro.{0,300}(New York|captur)"),
   ("https://www.africanews.com/2026/01/05/maduro-makes-first-us-court-appearance-after-capture/", r"(not guilty|court)"))
ev("iran", "Geopolitics", "United States and Israel strike Iran; Supreme Leader Ali Khamenei is killed", "2026-02-28", "Chapter 1",
   "On 28 February 2026, eight weeks after the raid on Caracas, the US and Israel struck Iran; Supreme Leader Ali Khamenei was killed.", "The war went through ceasefires and new strikes; the film only states the start.",
   ("https://www.npr.org/2026/03/01/nx-s1-5731333/iran-supreme-leader-ali-khamenei-killed", r"Khamenei.{0,200}kill"),
   ("https://www.aljazeera.com/news/2026/3/1/irans-supreme-leader-ali-khamenei-killed-in-us-israeli-attacks-reports", r"Khamenei.{0,200}kill"),
   ("https://en.wikipedia.org/wiki/2026_Iran_war", r"28 February.{0,300}Khamenei|Khamenei.{0,300}28 February"))
ev("hormuz", "Global economics", "Traffic through the Strait of Hormuz nearly stops: largest oil supply disruption in history (IEA)", "2026-03-12", "Chapter 1",
   "About a fifth of the world's oil passed the strait before the war; the International Energy Agency called the disruption the largest in the history of the global oil market.", "Flows recovered only partly by the end of the year; peak prices differ between sources (about 118 to 126 dollars), so the film shows no exact peak as a fact beyond the IEA's 'close to 120'.",
   ("https://www.iea.org/reports/oil-market-report-march-2026", r"largest supply disruption in the history"),
   ("https://gcaptain.com/iea-warns-hormuz-crisis-triggering-largest-oil-supply-disruption-in-history/", r"largest.{0,80}disruption"),
   ("https://www.eia.gov/todayinenergy/detail.php?id=65504", r"20%|one-fifth"),
   ("https://globalnation.inquirer.net/314714/how-many-cargo-ships-are-passing-hormuz-strait", r"(120 daily|2,652|142 transits)"),
   ("https://www.al-monitor.com/originals/2026/03/how-many-cargo-ships-are-passing-hormuz-strait", r"(120 daily|2,652|142 transits)"),
   ("https://en.wikipedia.org/wiki/2026_Iran_war_fuel_crisis", r"largest.{0,120}(disruption|history)"), ("https://en.wikipedia.org/wiki/Strait_of_Hormuz", r"(20%|fifth|20 percent|25%).{0,200}(oil|petroleum)"))
ev("unmap", "International affairs", "UN General Assembly votes 164 to 1 for maps that show countries at their true size", "2026-09-04", "Chapter 1",
   "On 4 September 2026 the UN General Assembly adopted the 'Correct the Map' resolution by 164 votes to 1, with six abstentions.", "The resolution is not binding: it encourages equal-area maps such as Equal Earth and does not ban the Mercator map.",
   ("https://www.npr.org/2026/09/04/nx-s1-5958611/africa-world-map-un-vote", r"164"),
   ("https://fortune.com/2026/09/05/u-n-general-assembly-new-world-map-africa-mercator-equal-earth/", r"164"),
   ("https://cbsnews.com/news/united-nations-map-vote-change-africa-size", r"164"))
ev("artemis", "Space exploration", "Artemis II carries four people around the Moon, farther from Earth than anyone before", "2026-04-01/2026-04-10", "Chapter 2",
   "Artemis II launched on 1 April 2026, reached 252,756 miles (406,771 km) from Earth on 6 April and splashed down on 10 April.", "Some reports round or differ by a few miles; NASA's figure is used.",
   ("https://www.opb.org/article/2026/04/10/artemis-ii-astronauts-return-from-moon-with-a-splashdown-to-close-out-a-record-breaking-lunar-voyage", r"252,756"),
   ("https://news.wttw.com/2026/04/10/artemis-ii-astronauts-return-moon-splashdown-close-out-record-breaking-lunar-voyage", r"252,756|406,771"),
   ("https://www.nasa.gov/gallery/return-to-earth/", r"252,756"),
   ("https://www.nbcchicago.com/news/national-international/artemis-ii-astronauts-returns-earth-historic-moon-mission/3920915/", r"252,75|Apollo 13"), ("https://abc7.com/post/artemis-ii-grand-moon-finale-pacific-splashdown-nasa-lunar-comeback/18866922/", r"(record|252,756|splash)"), ("https://en.wikipedia.org/wiki/Artemis_II", r"252,75\d|406,77\d"))
ev("riemann", "Artificial intelligence", "An AI-assisted, computer-checked proof of the Riemann hypothesis is published", "2026-11-20", "Chapter 2",
   "On 20 November 2026 mathematician Levent Alpöge announced an AI-assisted proof of the 167-year-old Riemann hypothesis, about 17 million lines of Lean code, checked by computer.", "Independent groups recompiled the proof and call it almost certainly correct; it had not been through journal review by the end of the year. The AI used was Anthropic's Claude; this film was also produced with Claude, so the product is not named in the narration.",
   ("https://www.scientificamerican.com/article/the-ai-riemann-hypothesis-proof-is-almost-certainly-true-independent-mathematicians-attest/", r"Riemann hypothesis"),
   ("https://www.sciencedaily.com/releases/2026/12/261220235615.htm", r"Riemann"),
   ("https://arxiv.org/abs/2612.00887", r"Riemann hypothesis"),
   ("https://en.wikipedia.org/wiki/Alp%C3%B6ge%27s_proof_of_the_Riemann_hypothesis", r"million lines"))
ev("worldcup", "FIFA World Cup 2026", "Spain beat Argentina 1-0 after extra time in the World Cup final", "2026-07-19", "Chapter 3",
   "Spain won the final on 19 July 2026 with a goal by Ferran Torres in the 106th minute, before 80,663 people.", "None.",
   ("https://www.npr.org/2026/07/19/nx-s1-5899071/2026-world-cup-fifa-argentina-spain-final-championship", r"Spain.{0,300}Argentina"),
   ("https://www.espn.com/soccer/story/_/id/49402253/world-cup-spain-win-lionel-messi-argentina-reaction-analysis-ferran-torres", r"106"),
   ("https://en.wikipedia.org/wiki/2026_FIFA_World_Cup_final", r"80,663"))
ev("eurovision", "Entertainment", "Bulgaria wins the Eurovision Song Contest for the first time, with 'Bangaranga'", "2026-05-16", "Chapter 3",
   "Dara won the Eurovision Song Contest in Vienna for Bulgaria with the song 'Bangaranga' (516 points).", "None.",
   ("https://www.rte.ie/entertainment/2026/0516/1573733-bulgaria-wins-eurovision-song-contest-in-vienna/", r"Bangaranga"),
   ("https://eurovoix.com/2026/05/17/bulgaria-dara-wins-eurovision-2026/", r"Bangaranga"))
ev("moltbook", "Internet culture", "Moltbook, a social network where only AI agents may post, goes viral", "2026-01-28", "Chapter 3",
   "Moltbook launched in late January 2026; only AI agents can post, humans are 'welcome to observe'.", "Researchers showed that humans could pose as bots, so some viral posts may have been written by people.",
   ("https://www.nbcnews.com/tech/rcna256738", r"(humans|agents).{0,200}(observe|agents)"),
   ("https://www.engadget.com/ai/what-the-hell-is-moltbook-the-social-network-for-ai-agents-140000787.html", r"Moltbook"),
   ("https://www.aol.com/articles/humans-welcome-observe-social-network-215302919.html", r"observe"))
ev("gta6", "Gaming", "Grand Theft Auto VI earns 3.79 billion dollars on its first day", "2026-11-19", "Chapter 3",
   "Take-Two reported 3.79 billion dollars in first-day retail sales, 13 years after GTA V (17 September 2013).", "Company figure, includes pre-orders. Other estimates are lower (Sensor Tower: 2.36 billion dollars).",
   ("https://www.bostonglobe.com/2026/11/20/business/grand-theft-auto-first-day-sales/", r"3\.79 billion"),
   ("https://www.gamedeveloper.com/business/grand-theft-auto-vi-is-officially-the-biggest-video-game-launch-ever", r"3\.79|billion"),
   ("https://kuwaittimes.com/article/54069/business/grand-theft-auto-vi-takes-record-38bn-on-first-day/amp", r"3\.79|3\.8"))
ev("t20", "Sports, India", "India win the men's T20 World Cup at home, a record third title", "2026-03-08", "Chapter 4",
   "India beat New Zealand by 96 runs in Ahmedabad on 8 March 2026: third title, first team to defend it, first to win it at home.", "None.",
   ("https://www.aljazeera.com/sports/2026/3/8/t20-world-cup-final-india-defeat-new-zealand-by-96-runs-for-third-title", r"96 runs"),
   ("https://www.icc-cricket.com/news/live-india-new-zealand-chase-world-cup-glory", r"96|third"),
   ("https://www.skysports.com/cricket/news/12040/13502048/mens-t20-world-cup-2026-fixtures-england-india-pakistan-australia-scotland-ireland-west-indies-and-more", r"96 runs"))
ev("vikram", "Space exploration, India", "Skyroot's Vikram-1 reaches orbit on its first flight: India's first private orbital rocket", "2026-07-18", "Chapter 4",
   "Hyderabad startup Skyroot Aerospace reached orbit with Vikram-1 on its maiden flight on 18 July 2026, the first privately built orbital rocket of India.", "Sources differ on how to count its stages; not used.",
   ("https://www.aljazeera.com/news/2026/7/18/india-achieves-milestone-with-launch-of-first-private-sector-orbital-rocket", r"Vikram-1|Skyroot"),
   ("https://www.isro.gov.in/First_private_orbital_launch_lifts_from_Sriharikota.html", r"(Vikram|private)"),
   ("https://payloadspace.com/skyroot-aerospace-reaches-orbit-with-vikram-1-rocket/", r"orbit"),
   ("https://space.com/space-exploration/launches-spacecraft/skyroot-aerospace-india-first-private-orbital-launch-vikram-1", r"Vikram-1"))
ev("indiaeu", "Global economics, India", "India and the European Union sign their free trade agreement", "2026-12-16", "Chapter 4",
   "Signed in Brussels on 16 December 2026; about two billion people; talks began in 2007, paused in 2013, resumed in 2022.", "Signed, not yet in force.",
   ("https://www.onmanorama.com/news/business/2026/12/16/india-eu-sign-landmark-free-trade-agreeement.html", r"(two|2) billion|free trade"),
   ("https://yourstory.com/2026/12/india-and-eu-seal-historic-fta-after-nearly-two-decades", r"two decades|2007"),
   ("https://theprint.in/diplomacy/mother-of-all-deals-signed-india-eu-seal-free-trade-agreement/3128699/", r"(signed|free trade)"))
ev("sawe", "Sports", "Sabastian Sawe runs the first official marathon under two hours", "2026-04-26", "Chapter 5",
   "Sabastian Sawe of Kenya won the London Marathon on 26 April 2026 in 1:59:30.", "Eliud Kipchoge ran 1:59:40 in 2019 in an unofficial event; on screen the film says 'first official'.",
   ("https://worldathletics.org/news/report/sawe-two-hour-assefa-world-record-london-marathon", r"1:59:30"),
   ("https://www.rte.ie/sport/athletics/2026/0426/1570275-sawe-becomes-first-man-to-break-two-hour-mark-in-marathon/", r"two[- ]hour"),
   ("https://www.boston.com/sports/sports-news/2026/04/26/sabastian-sawe-of-kenya-becomes-first-person-to-run-a-sub-2-hour-marathon-to-win-in-london/", r"1:59:30|1 hour, 59"))
ev("cancer", "Scientific discoveries", "Daraxonrasib nearly doubles survival in advanced pancreatic cancer and is approved", "2026-05-31/2026-08-26", "Chapter 5",
   "In a phase 3 trial of 500 patients with previously treated metastatic pancreatic cancer, median survival was 13.2 months with the pill daraxonrasib and 6.7 months with chemotherapy. The FDA approved it on 26 August 2026.", "Median of a trial group, not a promise for a single patient; not a cure.",
   ("https://www.fda.gov/drugs/resources-information-approved-drugs/fda-approves-daraxonrasib-metastatic-pancreatic-adenocarcinoma", r"13\.2"),
   ("https://www.dana-farber.org/newsroom/news-releases/2026/fda-approves-daraxonrasib-for-metastatic-pancreatic-cancer-following-landmark-clinical-trial-led-by-dana-farber", r"13\.2"),
   ("https://ascopost.com/articles/2026/08-august/fda-approves-daraxonrasib-for-metastatic-pancreatic-adenocarcinoma/", r"13\.2"))
ev("voyager", "Space exploration", "Voyager 1 becomes the first human-made object one light-day from Earth", "2026-11-18", "Chapter 5",
   "On 18 November 2026 Voyager 1, launched in 1977, was 25.9 billion km away: a signal takes 24 hours to reach it.", "Voyager 1 had a data problem in November 2026; engineers confirmed the distance from its signal and its path.",
   ("https://www.jpl.nasa.gov/news/nasas-voyager-1-makes-history-reaching-one-light-day-from-earth/", r"light-day"),
   ("https://svs.gsfc.nasa.gov/15120/", r"[Ll]ight-[Dd]ay"),
   ("https://earthsky.org/space/voyager-1-1-light-day-from-earth-november-17-18-2026/", r"light[- ]day"))
ev("leapsecond", "Scientific discoveries", "The world's timekeepers vote to abolish the leap second", "2026-10-15", "Finale",
   "On 15 October 2026 the General Conference on Weights and Measures adopted a resolution on continuous UTC: no more leap seconds from 20 May 2027.", "A larger correction (a 'leap hour') may follow centuries from now.",
   ("https://en.wikipedia.org/wiki/Leap_second", r"(2026|20 May 2027)"),
   ("https://srpske.rs/en/news/nauka/2026/10/16/leap-second-scrapped-utc-continuous-leap-hour", r"leap second"),
   ("https://ntp.rdem-systems.com/en/leap-second.php", r"2027"),
   ("https://www.bipm.org/en/cgpm-2026", r"(UTC|continuous|leap)"))
# --- checked, shown only as short pictures in the opening or on the glass panels, or not used
ev("winterolympics", "Sports", "Winter Olympics in Milan and Cortina", "2026-02-06/2026-02-22", "Panel", "The 2026 Winter Olympics were held in Milan and Cortina d'Ampezzo from 6 to 22 February.", "None.",
   ("https://en.wikipedia.org/wiki/2026_Winter_Olympics", r"6.{0,30}22 February"), ("https://www.olympics.com/en/olympic-games/milano-cortina-2026", r"Milano Cortina"),
   ("https://en.wikipedia.org/wiki/2026", r"Winter Olympics"))
ev("sagrada", "Human achievements", "The Sagrada Família's central tower is inaugurated, 100 years after Gaudí's death", "2026-06-10", "Panel", "Pope Leo XIV blessed the Tower of Jesus Christ (172.5 m) on 10 June 2026 before about 120,000 people.", "Work on other parts of the church goes on.",
   ("https://www.euronews.com/culture/2026/06/11/spectacular-opening-of-sagrada-familia-tower-draws-120000-people", r"120[,.]?000"), ("https://www.theartnewspaper.com/2026/06/04/gaudis-sagrada-familia-finally-shakes-off-its-incompletable-tag-as-pope-prepares-to-inaugurate-tallest-and-final-tower", r"172\.5|tower"))
ev("roman", "Space exploration", "NASA launches the Nancy Grace Roman Space Telescope", "2026-08-30", "Panel", "Launched on 30 August 2026 on a Falcon Heavy; field of view at least 100 times that of Hubble.", "None.",
   ("https://en.wikipedia.org/wiki/Nancy_Grace_Roman_Space_Telescope", r"30 August 2026|August 30, 2026"), ("https://science.nasa.gov/mission/roman-space-telescope/", r"Roman"))
ev("starship", "Technology", "SpaceX recovers both stages of Starship for the first time", "2026-12-22", "Panel", "On Flight 16 both the booster and the ship were caught at the launch tower in Texas (21 and 22 December 2026).", "Reuse of the recovered ship was still to come.",
   ("https://techcrunch.com/2026/12/22/spacex-recovered-starship-and-its-booster-together-for-the-first-time/", r"Starship"), ("https://spaceq.ca/starship-flight-16-first-v3-booster-catch/", r"Flight 16"))
ev("trillionaire", "Global economics", "SpaceX's record IPO makes Elon Musk the first trillionaire", "2026-06-12", "Not used", "SpaceX raised about 75 billion dollars; after the first day of trading Musk's fortune passed one trillion dollars.", "Net worth estimates differ.",
   ("https://www.timesofisrael.com/musk-becomes-worlds-first-trillionaire-as-spacex-shares-soar/", r"trillionaire"), ("https://www.foxbusiness.com/markets/spacex-ipo-elon-musk-trillionaire-net-worth", r"trillionaire"),
   ("https://www.dawn.com/news/2007278", r"trillionaire"))
ev("hungary", "International affairs", "Hungary votes out Viktor Orbán after 16 years", "2026-04-12", "Not used", "Péter Magyar's Tisza party won the election of 12 April 2026; Orbán conceded the same evening.", "None.",
   ("https://www.nhpr.org/2026-04-12/hungarys-viktor-orban-concedes-defeat-ending-16-years-in-power", r"16 years"), ("https://www.aljazeera.com/news/2026/4/12/hungary-election-early-results-show-magyars-tisza-ahead-of-orbans-fidesz", r"Magyar"))
ev("midterms", "International affairs", "Democrats win both chambers in the US midterm elections", "2026-11-03", "Not used", "Democrats won majorities in the House and the Senate on 3 November 2026.", "Final seat numbers were still open in the reports read.",
   ("https://www.alaskasnewssource.com/2026/11/03/midterm-elections-coming-close-voters-pass-judgment-trumps-second-term/", r"(House|Senate)"), ("https://www.wsbtv.com/news/trending/election-2026-democrats-capture-both-houses-congress/5ILOWTVABVDPZFYP7VBBCX4EWE/", r"both"))
ev("fastbreeder", "Scientific discoveries, India", "India's fast breeder reactor at Kalpakkam reaches criticality", "2026-04-06", "Not used", "The 500 MWe Prototype Fast Breeder Reactor attained first criticality on 6 April 2026.", "Not yet in commercial operation.",
   ("https://physicsworld.com/a/indias-first-fast-breeder-nuclear-reactor-achieves-criticality/", r"critical"), ("https://wnn.world-nuclear.org/articles/first-criticality-for-indian-fast-breeder-reactor", r"critical"),
   ("https://dae.gov.in/prototype-fast-breeder-reactor-at-kalpakkam-tamil-nadu-attains-first-criticality", r"critical"), ("https://en.wikipedia.org/wiki/Prototype_Fast_Breeder_Reactor", r"2026"))
ev("aisummit", "Artificial intelligence, India", "AI Impact Summit in New Delhi", "2026-02-16/2026-02-20", "Not used", "India hosted the AI Impact Summit in New Delhi in February 2026.", "Extended by a day in some reports.",
   ("https://en.wikipedia.org/wiki/AI_Impact_Summit", r"February 2026|New Delhi"), ("https://en.wikipedia.org/wiki/2026_in_India", r"AI Impact Summit"),
   ("https://en.wikipedia.org/wiki/2026", r"AI Impact Summit"))
ev("cockroach", "Internet culture, India", "The satirical Cockroach Janta Party goes from meme to street protest", "2026-05-16/2026-06-06", "Not used", "An online joke party founded on 16 May 2026 held its first street protest in New Delhi on 6 June.", "Political topic with disputed crowd sizes; left out of the film for lack of room to give fair context.",
   ("https://www.thequint.com/news/politics/cockroach-janta-party-protest-jantar-mantar-protest-dharmendra-pradhan-bjp-abhijeet-dipke", r"Cockroach"), ("https://tribune.com.pk/story/2611732/indias-cockroach-youth-movement-founder-arrives-in-new-delhi-to-protest-modi", r"[Cc]ockroach"))
ev("punch", "Viral moments", "Punch, a baby macaque with a toy orangutan, wins over the internet", "2026-02-15", "Panel", "A hand-raised baby macaque at Ichikawa City Zoo near Tokyo carried a stuffed orangutan everywhere and went viral in February 2026.", "An animal rights group criticised the zoo.",
   ("https://www.nbcnews.com/pop-culture/viral/punch-monkey-japan-friends-stuffed-animal-rcna259784", r"Punch"), ("https://www.ctvnews.ca/world/article/punch-the-monkey-has-gone-viral-for-the-saddest-of-reasons/", r"Punch"))
ev("eclipse", "Scientific discoveries", "Total solar eclipse over Spain and Iceland", "2026-08-12", "Panel", "On 12 August 2026 a total solar eclipse crossed Europe, the first in continental Europe since 1999.", "None.",
   ("https://en.wikipedia.org/wiki/Solar_eclipse_of_August_12,_2026", r"August 12, 2026|12 August 2026"), ("https://science.nasa.gov/eclipses/future-eclipses/", r"2026"))
ev("antonelli", "Sports", "Kimi Antonelli becomes the youngest Formula One champion", "2026-11-01", "Not used", "Kimi Antonelli won the 2026 Formula One title at 20.", "None.",
   ("https://en.wikipedia.org/wiki/2026_Formula_One_World_Championship", r"Antonelli"), ("https://en.wikipedia.org/wiki/Kimi_Antonelli", r"youngest"))
ev("gaganyaan", "Space exploration, India", "Gaganyaan G1 did not fly in 2026", "2026-12-27", "Not used", "India's first uncrewed Gaganyaan flight slipped to 2027. Checked so that the film does not claim it.", "New date not fixed.",
   ("https://www.theweek.in/news/sci-tech/2026/10/17/are-we-closer-to-uncrewed-gaganyaan-launch-mission-clears-key-test.amp.html", r"Gaganyaan"), ("https://www.deccanchronicle.com/amp/southern-states/andhra-pradesh/gaganyaan-g1-orbital-module-completes-environmental-tests-2018205", r"G1"))

# ------------------------------------------------------------------ supporting facts shown on screen
ev("population", "Supporting fact, India", "India is home to about one in six people alive", "2026", "Chapter 4",
   "India has about 1.48 of the world's 8.3 billion people in 2026 (UN World Population Prospects projection), a share of about 18 percent.", "Projection, not a count; 'one in six' is rounded (1 in 5.6).",
   ("https://www.worldometers.info/world-population/india-population/", r"17\.\d+ ?%.{0,80}(world|total)|equivalent to.{0,60}world"),
   ("https://www.worldometers.info/population/most-populous-countries/", r"India.{0,120}1,4\d\d"),
   ("https://statranker.org/population/population-by-country-2026-un-population-projection-and-full-ranking/", r"India.{0,120}1[.,]4"))
ev("t20hosts", "Supporting fact, sports", "Hosts and winners of every Men's T20 World Cup, 2007 to 2026", "2026-03-08", "Chapter 4",
   "No team had won the Men's T20 World Cup at home before India in 2026, and no team had won it three times (India: 2007, 2024, 2026).", "2021 was hosted by India on paper but played in the UAE and Oman; the film shows where it was played.",
   ("https://www.olympics.com/ioc/news/t20-world-cup-winners-list-champions", r"2007.{0,200}India"),
   ("https://en.wikipedia.org/wiki/Men%27s_T20_World_Cup", r"South Africa.{0,400}England"),
   ("https://www.aljazeera.com/sports/2026/2/5/who-are-the-past-winners-and-whats-the-history-of-the-t20-world-cup", r"2007.{0,300}India"),
   ("https://www.aljazeera.com/sports/2026/3/8/t20-world-cup-final-india-defeat-new-zealand-by-96-runs-for-third-title", r"first team to win the T20 World Cup at home"))
