# KVQ-V — specifikaciya kontejnera

## Shapka
0    4     magiya 'KVQV'
4    2     shirina (uint16 LE)
6    2     vysota (uint16 LE)
8    2     chislo kadrov
10   1     period yakorya
11   1     chislo tsvetov: 0 = polnaya palita 256
12   3xN   palita

## Kadry (kazhdyi s 4-baitnym prefiksom dliny)
yakornyi kadr:   zlib(HxW bait indeksov)
delta:           zlib(schetchik 4b + bitovaya maska + znacheniya)

##printsipy
- vnutri formata kadr — ploskii potok baitov
- yakor raz v N kadrov; poterya delty ne fatalna: zhdem yakor
- izmereno: yakor ~307 KB, delta 7-19 KB, szhatie 35x k RGB
