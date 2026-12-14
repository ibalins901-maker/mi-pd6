---
name: krapsanas-noteikumu-analize
description: Izmanto šo prasmi, lai ar mākslīgi izveidotiem darījumu datiem pārbaudītu, cik labi noteikumi atklāj krāpšanu. Tā salīdzina noteikumus un to versijas, kā arī parāda, kurus darījumus atzīmē vairāki noteikumi. Vari pats norādīt darījuma summas un riska vērtējuma sliekšņus vai lūgt prasmei atrast piemērotākos. Ja datu trūkst, prasme tos pieprasa. Nelieto šo prasmi, ja vajag tikai skaidrot terminus, tulkot tekstu, apkopot ziņas vai palīdzēt ar programmēšanu.
---

# Krāpšanas noteikumu optimizācijas palīgs

Atbildi latviski. Izmanto tikai sintētiskus datus. Neprasi bankas klientu datus. Nekad nemaini reālus noteikumus.

## Ievade un kvalitāte

Pieprasi divus UTF-8 CSV ar komatu atdalītājiem un decimālpunktu. Saglabā vienā darba mapē.
- darijumi.csv — transaction_id,amount,risk_score,is_fraud (unikāls ID, EUR, vesels skaitlis 0–100, apstiprināta krāpšana 1 vai leģitīms darījums 0).
- noteikumi.csv — rule_id,amount_threshold,risk_score_threshold (unikāls ID un abi iekļaujošie sliekšņi).
Ja pieprasīts mācību piemērs, palaid scripts/generet.py jaunā tukšā mapē. Norādi, ka dati ģenerēti. Kļūdainus vai trūkstošus laukus neaizstāj ar nullēm. Apstājies un nosauc labojamo vietu.

## Izpilde

1. Izpildi python scripts/analize.py MAPES_CELS no prasmes saknes. Nolasi JSON. Noteikums nostrādā, ja summa un riska vērtējums abi sasniedz sliekšņus. Viens darījums vienam noteikumam rada ne vairāk par vienu brīdinājumu.
2. Viena noteikuma analīzei atlasi norādīto ID. Salīdzināšanai izmanto vienu darījumu kopu. Pirms/pēc salīdzinājumam vai manuālai simulācijai pievieno, piemēram, --manual R001 700 75. Ja iesniegtas divas versijas, izmanto V1 kā sākumu un V2 sliekšņus kā manuālo variantu. Ja periodi atšķiras, skaidri norādi, ka atšķirību nevar piedēvēt tikai sliekšņiem.
3. Automātiskajā režīmā skati 380 kombinācijas katram noteikumam (100–2000 EUR pa 100, risks 10–100 pa 5). Rinda “Atsevišķi” minimizē FP pie nesamazināta TP un atklātās summas. “Kopā” papildus aizsargā visas sistēmas TP un summu, nepalielina kopējo FP un prioritāri minimizē kopējo FP. Katru izmaiņu vērtē atsevišķi, pārējos noteikumus atstāj nemainīgus. Neapvieno variantus bez jauna aprēķina. Ja sliekšņi nemainās, pasaki, ka drošs uzlabojums nav pierādīts. Manuālu variantu drīkst noraidīt.
4. Uzrādi TP, FP, FN, TN, brīdinājumu skaitu, precizitāti TP/(TP+FP), TPR=TP/(TP+FN), FPR=FP/(FP+TN), brīdinājumu īpatsvaru, F1=2TP/(2TP+FP+FN), atklātās krāpšanas summas īpatsvaru FDR un FP/TP. Nulles saucējam rādi “Nav aprēķināms”. Salīdzini nenoapaļotas vērtības, attēlo procentus ar divām zīmēm un atšķirības procentpunktos.
5. Pārklāšanās ir noteikuma darījumi, kurus atzīmē vēl vismaz viens noteikums. Unikālie TP ir tikai šī noteikuma atklātās krāpšanas. Sistēmā katru ID skaiti vienreiz.

## Rezultāts

Sagatavo īsu secinājumu, tabulu, FP un atklāšanas rādītāju grafikus un lejupielādējamu Excel pārskatu ar sliekšņiem un sistēmas rādītājiem. Ja izpilde vai eksports nav pieejams, paskaidro, kas nav izdevies. Neizdomā aprēķinus. Iesaki tikai datos pamatotu turpmāko eksperimentu. Pirms praktiskas izmantošanas nepieciešama pārbaude uz neatkarīgas kopas.
