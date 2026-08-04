# Vergleichen von 2 Xls Worksheets

Grundgerüst erstellt mit

https://chatgpt.com/c/68ad6b28-6bf8-8330-96ae-916be292f1ea


# Verwendung (Beispiele)

## Einfacher Vergleich anhand der gesamten Zeile (alle Spalten = Schlüssel):

  python xlsx_diff.py --file1 alt.xlsx --sheet1 Tabelle1 --file2 neu.xlsx --sheet2 Tabelle1


## Vergleich über eindeutige Schlüsselspalten (z. B. ID):

  python xlsx_diff.py --file1 alt.xlsx --sheet1 Daten \
                    --file2 neu.xlsx --sheet2 Daten \
                    --index-cols ID


## Einige Spalten ignorieren und numerische Toleranz setzen:

  python xlsx_diff.py --file1 alt.xlsx --sheet1 Daten \
                    --file2 neu.xlsx --sheet2 Daten \
                    --index-cols ID \
                    --ignore-cols LetzteÄnderung,Benutzer \
                    --numeric-tol 0.001


## Diff zusätzlich als farbige Excel-Datei ausgeben:

python xlsx_diff.py --file1 alt.xlsx --sheet1 Daten \
                    --file2 neu.xlsx --sheet2 Daten \
                    --index-cols ID --output-xlsx diff_ergebnis.xlsx


# Hinweise

Ohne --index-cols gilt die gesamte Zeile als Schlüssel. Dann gelten identische Zeilen als „gleich“, auch wenn ihre Position (Zeilenindex) anders ist.

Mit --case-insensitive und --strip kannst du String-Vergleiche robust machen.

Für sehr große Sheets empfiehlt sich, Schlüsselspalten anzugeben, damit der Vergleich schneller und eindeutiger wird.

Wenn du willst, passe ich dir das Skript auf deinen konkreten Spaltenaufbau an oder erweitere es um CSV-Ausgaben.