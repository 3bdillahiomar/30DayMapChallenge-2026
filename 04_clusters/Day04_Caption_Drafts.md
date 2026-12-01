# Day 4: Clusters | caption drafts

Hargeisa: how does the city connect? Files to post are in `day4_linkedin maps/` and `day4_facebook maps/`. Every number below is in `Hargeisa_Connect_Package/outputs/Hargeisa_Connect_Stats.csv` and `Hargeisa_Connect_Key_numbers.json`. Drafts only: nothing has been posted.

## LinkedIn (English)

Attach: `Hargeisa_Connect_Day04_Clusters.mp4` (the animation). The 600 dpi still is a good second post or a document page.

Day 4 of #30DayMapChallenge: Clusters.

How does Hargeisa connect? I took 190,035 building footprints and asked how close a building has to be to its neighbour to count as part of the same cluster.

The typical building has a neighbour about 9 m away, so houses join into blocks almost at once. The surprise is when the blocks join each other. At 20 m the city is still 21,091 separate clusters. At 34 m its two big parts, about 92,000 and 49,000 buildings, meet at one place, and three buildings in four become one connected mass. At 60 m it is 88%, and at 200 m 95%. The last 5% are outlying settlements and single buildings that stay apart.

In the animation the link distance grows from 0 to 200 m, and each building is coloured by the size of its cluster.

A caution: distances are centre to centre between machine-detected footprints (Google Open Buildings), and being close is not the same as sharing roads, water or power. The 34 m figure is set by where the two parts come closest, so read it as about 35 m.

Made in Python (numpy, matplotlib). The clustering is exact, checked against brute force on all 33.7 million pairs of buildings closer than 200 m.

#30DayMapChallenge #Hargeisa #GIS #OpenData #Python

### Shorter version

Day 4 of #30DayMapChallenge: Clusters.

How does Hargeisa connect? I linked every building to its neighbours within a distance that grows from 0 to 200 m, and coloured each building by the size of its cluster.

At 20 m the city is 21,091 separate clusters. At about 34 m its two big parts meet and three buildings in four become one cluster. At 200 m it is 95%, and the last 5% stay apart.

Data: Google Open Buildings (190,035 footprints). Distances are centre to centre.

#30DayMapChallenge #Hargeisa #GIS

## Facebook (Somali first, English below)

Attach: `Hargeisa_Connect_Day04_Clusters.mp4` and `Hargeisa_Connect_Day04_Clusters_still_facebook.jpg`.

The Somali is my draft: please check and rewrite it, especially the terms for building (dhisme), cluster (koox) and neighbour (deris).

**Somali**

Maalinta 4aad ee #30DayMapChallenge: Kooxaha (Clusters).

Hargeysa sidee bay isu xidhan tahay?

Waxaan isticmaalay 190,035 dhisme oo laga helay sawirrada dayax-gacmeedka (Google Open Buildings), waxaanan is weydiiyay: dhisme walba intee ayuu u dhowaanayaa deriskiisa si ay isla koox u ahaadaan?

Dhismaha caadiga ahi wuxuu deris ku leeyahay ku dhawaad 9 mitir, sidaa darteed guryuhu si degdeg ah ayay isugu xidhmaan oo noqdaan xaafado. Waxa layaabka leh waa goorta xaafadahu isu xidhmaan. Marka masaafadu tahay 20 m, magaaladu weli waa 21,091 koox oo kala duwan. Marka ay tahay 34 m, labada qaybood ee waaweyn (ku dhawaad 92,000 iyo 49,000 dhisme) way isku xidhmaan hal meel, markaas 3 dhisme oo ka mid ah 4 (75%) waxay noqdaan hal koox. Marka ay tahay 60 m waa 88%, marka ay tahay 200 m waa 95%. 5% ee u dambeeya waa tuulooyin iyo dhismayaal keli ah oo ka fog magaalada.

Fiidyowga, masaafada isku xidhka waxay ka bilaabataa 0 ilaa 200 m, dhisme walbana waxaa loo midabeeyay cabbirka kooxda uu ka tirsan yahay.

Digniin: masaafooyinku waa laga qiyaasay bartamaha dhisme ilaa bartamaha dhismaha kale, dhowaanshuhuna micnaheedu ma aha inay wadooyin, biyo ama koronto wadaagaan. 34 m waxay ku xidhan tahay halka labada qaybood ay ugu dhowaadaan, sidaa darteed u aqri ku dhawaad 35 m.

#30DayMapChallenge #Hargeysa #GIS

**English**

Day 4 of #30DayMapChallenge: Clusters.

How does Hargeisa connect? I took 190,035 building footprints (Google Open Buildings) and asked how close a building has to be to its neighbour to count as part of the same cluster.

The typical building has a neighbour about 9 m away, so houses join into blocks almost at once. The surprise is when the blocks join each other. At 20 m the city is still 21,091 separate clusters. At 34 m its two big parts, about 92,000 and 49,000 buildings, meet at one place, and three buildings in four become one cluster. At 60 m it is 88%, and at 200 m 95%. The last 5% are outlying settlements and single buildings.

The video lets the link distance grow from 0 to 200 m and colours each building by the size of its cluster.

A caution: distances are centre to centre between machine-detected footprints, and being close is not the same as sharing roads, water or power. Read the 34 m as about 35 m.

#30DayMapChallenge #Hargeisa #GIS

## Alt text

Video: A map of Hargeisa's buildings on a dark background. At first every building is a separate grey dot. As a link distance grows from 0 to 200 metres, buildings join into clusters coloured by size, from teal to amber to coral. Around 34 metres the city's two big parts merge and most of the city turns coral. A small chart shows the share of buildings in the biggest cluster rising to 95%.

Still: A map of Hargeisa's buildings at a 35 metre link distance. One coral cluster holds 74.9% of the buildings; small teal clusters and single buildings surround it. A ring marks the place where the city's two big parts meet. A chart and a legend give the numbers.

## Notes

- No country or region name appears in the media or in these drafts; the hashtags are neutral. Add your usual regional hashtags if you want them.
- The ring and "where they join" mark the closest pair of buildings between the two big parts. What the narrow strip with few buildings is on the ground (for example a watercourse or open land) is not in the data, so no caption names it. If you know, a sentence about it would make a good first comment.
- Google Open Buildings: the supplied file has no licence text. Google publishes the dataset under CC BY 4.0 and ODbL 1.0 (<https://sites.research.google/gr/open-buildings/>); the media credit "Google Open Buildings".
