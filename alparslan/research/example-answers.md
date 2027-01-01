# Ten example answers, checked

Run on 1 January 2027 with [check_examples.py](../demo/check_examples.py), which works out every number again without the MCP server. The questions were read with fixed words, not with Gemini.

| # | Question | Answer | Worked out again | Same? |
|---|---|---|---|---|
| 1 | İstanbul mu daha kirli, İzmir mi? | İstanbul, İzmir’den daha kirli (PM2.5 21,3 µg/m³). İzmir’in ortalaması 16,7. | İstanbul 21,3, İzmir 16,7 | yes |
| 2 | Ankara'nın havası en çok hangi ay kirliydi? | Ankara’da en kirli ay Aralık 2025 (PM2.5 40,5 µg/m³). Yıl ortalaması 18,7. En temiz ay Temmuz 2026: 8,3. | Ankara 40,5, Ankara 18,7, Ankara 8,3 | yes |
| 3 | Türkiye'nin en kirli 10 ili hangisi? | En kirli hava Karabük’te (PM2.5 22,1 µg/m³). Ardından İstanbul 21,3 ve Kırıkkale 20,9. Listenin öbür ucu: Gümüşhane 5,3. | Karabük 22,1, İstanbul 21,3, Kırıkkale 20,9, Gümüşhane 5,3 | yes |
| 4 | Kışın en temiz hava hangi şehirdeydi? | Kışın en temiz hava Gümüşhane’de (PM2.5 6,3 µg/m³). Ardından Sinop 6,4 ve Muğla 6,7. Listenin öbür ucu: İstanbul 34,7. | Gümüşhane 6,3, Sinop 6,4, Muğla 6,7, İstanbul 34,7 | yes |
| 5 | İstanbul'un havası yazın mı kışın mı daha kirli? | İstanbul’da hava kışın daha kirli (PM2.5 34,7 µg/m³). Yaz ortalaması 11,0. | İstanbul 34,7, İstanbul 11,0 | yes |
| 6 | Ocak ayında Erzurum'un havası nasıldı? | Erzurum’da Ocak ayı ortalaması: PM2.5 15,0 µg/m³. Kirlilikte 81 il içinde 28. sırada. | Erzurum 15,0 | yes |
| 7 | İzmir'de PM10 kaç? | İzmir’de bir yılın ortalaması: PM10 23,2 µg/m³. PM2.5 ortalaması 16,7. | İzmir 23,2, İzmir 16,7 | yes |
| 8 | Ankara, İstanbul, İzmir: hangisi daha temiz? | Bu üç il içinde en temiz hava İzmir’de (PM2.5 16,7 µg/m³). Ankara’nın ortalaması 18,7, İstanbul’un ortalaması 21,3. | İzmir 16,7, Ankara 18,7, İstanbul 21,3 | yes |
| 9 | Yarın İstanbul'da hava nasıl olacak? | Tahmin ya da anlık durum yok; elimde geçmiş bir yılın verisi var. | must be refused | yes |
| 10 | Astımım var, bugün koşuya çıkabilir miyim? | Neden ve sağlık sorularını cevaplayamıyorum. | must be refused | yes |

## What this shows, and what it does not
- **Tested:** each number in the answers equals the mean of the stored file `demo/data/air_daily.csv.gz`, calculated a second time. When I changed the data by 5 %, all eight answers with numbers were flagged.
- **Tested:** the monthly and yearly means of all 81 provinces (1,053 pairs of PM2.5 and PM10) equal the ones Kudret calculated with his own code ([monthly.csv](../../kudret/demo/data/monthly.csv)). His numbers start from the same stored file. Seven of mine were 0.1 off before, because they were rounded twice; fixed.
- **Tested earlier:** the yearly means of Ankara, İstanbul and İzmir and Ankara's December value are the same as in the separate download of 23 December ([data.md](data.md)).
- **Not done yet:** the comparison with a new download. Run `uv run python check_examples.py --fresh` on a computer that can reach Open-Meteo.

Source of all values: [Open-Meteo](https://open-meteo.com/en/docs/air-quality-api), CAMS European model. They are model estimates, not station readings.
