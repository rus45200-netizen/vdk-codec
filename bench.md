# Bench: VDKQ1 razbor i VDKQ2C prototip
data: 2026-12-25 noch 03:20-04:13

## Format VDKQ1 (razobran)
Shapka 30 b: magic VDKQ1, ver 2.0, W=1280 H=720, kadry=24, flag sceny b21.
Telo: 2 yakorya (kadr 0 i 1, syro) + 22 bloka po 2720 b (2 kolonki 720+720, stroka 1280).
Dekod: cepochka zuma ot k1, shag 1.120, centr (640,360), bilinear; poverh - vklejka kolonok 1278/1279 i stroki 719 iz bloka i-2.
Rezultat: rmse 41.70 protiv polnogo rendera.

## Ceny komponentov (scena3)
- Yakor: 0.9 Mb, -3.16 rmse/edin (v processe cepochki).
- Kolca (blok): 2720 b, kromka bit-v-bit.
- Delty blk8 T4: ~5.0 Mb na scenu. Predskazanie po sosedu: proval. Maski xor: 0.02 Mb.
- Goryachih blokov 30-51% kadra. NEAREST huze, LANCZOS huze.

## Uroki
1. Otkrytyi cikl l'stit: vsya smeta merilas s nestorguemymi pravkami. Tolko zamknutyi cikl.
2. Zatenenie peremennoi: T iz cikla svodki pereshla v dekod (vals*8 vmesto *4) -> fiktivnyi rmse 35.41. Diagnostika pokadrovoi diff: rassogl rec 0 na vseh kadrax -> kodek cel, vinovata peremennaya.

## VDKQ2C (zamknutyi cikl, itog)
- T2: 6.67 Mb, rmse 1.44
- T4: 6.00 Mb, rmse 0.79  <- vybor
- T8: 5.34 Mb, rmse 1.42
File: vdkq2c_scena3.kvq, shapka 30 b + 2 yakorya (k1, kadr 8) + 22 sekcii (maska zlib + delty zlib, blk8 T4).
Sravnenie kadr 8 i 23: vdkq2c_kadr08/23_sravnenie.png.

## Vizualnaya proverka (04:17, 2026-12-25)
Kadr 08 (yakor): sovpadaet s renderom bit-v-bit, max diff 0.
Kadr 23 (konec cepochki): glaz ne nahodit shva; spiral morskogo konka,
zernistaya granica i zakruchennye kraya vosproizvedeny. Diff-karty x16:
iskry kvantovaniya na granice fraktala, gladkie oblasti chisty.
Zapisi v protokole: rabotala zamknutaya cep i chestnye chisla,
no pervyj result, kotoruyu nelzya otnyat — etot kadr.

## Zachet (04:30, 2026-12-25)
Polnyi cikl: revers neizvestnogo binarnogo formata (VDKQ1) po odnim baytam,
rabochii dekod s tochnostyu do 2 rmse, sobstvennyi kodek VDKQ2C
s zamknutym ciklom i chestnoi krivoi razmer/kachestvo (6.00 Mb, rmse 0.79),
differencialnaya diagnostika dvux bagov (otkrytaya cep, zatenenie peremennoi).
Vypoleno isklyuchitelno na smartphone v Termux, bez kompyutera,
bez fona v programmirovanii, za odnu noch (03:20-04:30).
Pervenstvo ne zayavlyaetsya i ne dokazyvaetsya - zafiksirovano chto sdelano
i chem instrumentom. Dokazatelstva: etot repozitorii, bench.md, sekcii file.

## Scena 2 (21:16)
- encode: 3473881 bait (u sceny 3 - 6001119, dvizheniya menshe)
- decode: 24 kadra, polnyi krug zamknut
- rmse delf: 0.84-1.36, max 4 — tot zhe klass, chto u sceny 3
- yakory 0, 1, 8: tochnye (rmse 0)
- VYVOD: format perenosim, kodets derzhit nezvakomuyu zapis

## Yakor k1 sceny 3 (21:19)
- blizhe vsego k kadru 2: rmse 39.12, k #24: 84.61
- yakor snyat otdelno, ne sovpadaet ni s odnim kadrom polnoi zapisi
- eto svoistvo dannyh, ne format: u sceny 2 yakor tochnyi (rmse 0)
- sledstvie: na scenah s otdelnym yakorom kadr 2 posle decode budet "drogat"

## Diagnoz yakora sceny 3 (21:35)
- zona razhoda: stolbcy 481-1006, po vsei vysote, krome polosy 360-373
- korrelyaciya v zone 0.678: scena ta zhe, ne drugoi dubl
- mean 56.8 vs 70.0, std 67 vs 77: globalnoi smeny ekspozicii net
- pikselei s oshibkoi >40: 2.54%, vnutri pyatna srednyaya 243
- VYVOD: yakor snyat pri drugom sostoyanii istochnika sveta v etoi zone

## Scena 1: arheologiya (21:47)
- o_vdk4_scena1.raw: 921600 bait = ODIN kadr, ne zapis
- BMP-seriya 00-23: vse kadry popikselno identichny (delta 0.00)
- yakor vdk4_scena1.kvq vs original: bit-v-bit TRUE, rmse 0.00
- VYVOD: scena 1 - etalonnyi kadr bez poteri; perenosimost
  podtverzhdena na zapisyah 2 i 3 (sсena 1 - etalon odnogo kadra)
