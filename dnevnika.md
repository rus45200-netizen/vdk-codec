## Den 2: nastoyashchee video

- 75 kadrov Big Buck Bunny, 427x240, 15 fps, 5 sek
- svoya palita u kadra: delta 27.3 KB, szhatie x11.2
- odna palita na rolik: delta 18.5 KB, szhatie x16.5, yakor 14 KB
- urok: palita — obshchaya sobstvennost vseh kadrov
- min delta 0.0: statichnyi plan kodiruetsya nulem
- potok ~2.2 Mbit/s; h264 etalon: 906 kbit/s pri 854x480
- 480p: szhatie x22.7, yakor 36 KB, delta 54.1 KB, potok 6.5 Mbit/s
- dolya izmenennyh pikselei UPALA: 18.5% -> 13.5%
- urok: daunskel dobavlyal shum interpolacii v masku
- delta na izmenivshiisya piksel ~1 bait na obah razresheniyah
- porog T=4: ekonomiya 0.55% konteinera, rmse +0.03
- vyvod: maska chista ot prirody (obshchaya palita ubila shum),
  porog ne nuzhen. Gipoteza oprovergnuta, ne vkluchaem v format
- per-scenovye pality: rmse 4.11 -> 3.48, max 7.34 -> 6.16
- no konteiner +5.2% (4.27 MB vs 4.06 MB), dely scene 2 udvoilis
- gipoteza: skudnaya palita na 16 kadrah rovet granicy klasterov,
  pikseli flipayut indeksy — shum v maske
- popravka: metrika "dolya izmenennyh pikselei" v real_test4 80
  schitala BAITY dely na piksel kadra, ne pikseli!
  chestnaya dolya u globalnoi pality 480p: 53.5%
- scenovaya diagnostika: scena 0 — 81.4% flipov pri rmse ~0
  vyvod: tochnost i stabilnost pality — raznye dobrodeteli
- kontrol: global na scene 0 dayot 77.9% flipov — gipoteza o
  bednoi palite OPROVERGNUTA, flipy zhivut v kontente
- inversnaya svyaz: chem plotnee maska, tem deshevle delta
  (odna seria RLE + chereduyushiisya uzor pod zlib)
- format platit ne za kolichestvo izmenenii, a za ih besporyadochnost
- vskrytie koda: maska v formate UZHЕ bitplan (packbits)
  — anatomiya schitala RLE, duel pokazala: varint dayot <1%
- patotmenyon: maska uzhe u steny, adaptivnyi flag ne nuzhen
- naideny kadry s nulevymi izmeneniyami: scena 0 soderzhit
  nastoyashchie staticheskie plany, enc_delta ih derzhit
- duel znachenii: RLE+varint pobedil zlib vezde (scena 0 -11%)
- PATCH: enc_values/dec_values, MAGIC KVQW, znacheniya cherez
  varint-progony + golovy. Dekoder samodeskriptiven: summa
  progonov = n, ostatok potoka — golovy
