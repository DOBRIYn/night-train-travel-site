// Nachtabteil: alle Inhalte. Strecken, Hotels und Preise sind erfunden.
(function (g) {
  const N = g.NACHT = g.NACHT || {}; if (typeof module !== 'undefined') module.exports = N;
  N.TOUREN = {
    venedig: { stadt: 'Venedig', von: 'Stuttgart', ab: [4, 20 * 60 + 41], an: 8 * 60 + 31, tage: 5, naechte: 3, preis: 620, ez: 55, bild: 'venedig', satz: 'Frühstück, bevor die Tagesgäste kommen.', treff: '20:10',
      hotel: 'Kleines Haus mit 12 Zimmern im Stadtteil Cannaregio. Zum Bahnhof zu Fuß zwölf Minuten, ohne Treppenbrücke.',
      linie: ['Stuttgart', 'Bahnhof', 'Hotel', 'Markt', 'Inseln', 'Heimweg'],
      prog: [
        ['Einsteigen', 'Treffpunkt am Gleis ab 20:10. Wer möchte, bekommt den Abendkorb an den Platz. Gegen 22 Uhr werden die Betten gemacht.', '0 km', 'Abend im Zug', 'Abendkorb auf Wunsch', 0],
        ['Ankommen', 'Frühstück vor der Lagune. Das Gepäck geht gleich ins Hotel, Sie gehen mit unserem Wegblatt los: drei Kirchen, zwei Bars, kein Markusplatz. Zimmer ab 15 Uhr.', '4 km', '6 Stunden', 'Frühstück im Zug', 1],
        ['Fischmarkt oder ausschlafen', 'Um sieben auf den Fischmarkt, danach Kaffee am Tresen. Oder Sie bleiben liegen und gehen erst mittags los.', '3 km', 'der ganze Tag', 'Frühstück im Hotel', 3],
        ['Aufs Wasser', 'Mit der Linie zu den Inseln, das Ticket haben Sie schon. Burano am Vormittag, Torcello am Nachmittag. Oder umgekehrt, dann ist es leerer.', '5 km', 'der ganze Tag', 'Frühstück im Hotel', 4],
        ['Heimfahren', 'Am Vormittag über die Alpen, diesmal mit Aussicht. Am Abend sind Sie in Stuttgart.', '1 km', 'Tag im Zug', 'Frühstück im Hotel', 5]] },
    innsbruck: { stadt: 'Innsbruck', von: 'Hamburg', ab: [4, 19 * 60 + 50], an: 8 * 60 + 40, tage: 4, naechte: 2, preis: 430, ez: 45, bild: 'innsbruck', satz: 'In Hamburg einschlafen, unter Bergen aufwachen.', treff: '19:20',
      hotel: 'Haus mit 18 Zimmern am Inn. Zum Bahnhof zu Fuß fünfzehn Minuten, zur Bergbahn acht.',
      linie: ['Hamburg', 'Bahnhof', 'Alm', 'Heimweg'],
      prog: [
        ['Einsteigen', 'Treffpunkt am Gleis ab 19:20. Hinter Hannover wird es dunkel, hinter Würzburg still.', '0 km', 'Abend im Zug', 'Abendkorb auf Wunsch', 0],
        ['Ankommen', 'Frühstück, während die Berge näher kommen. Danach mit der Bahn hinauf, das Ticket ist dabei. Oben ist es kühler, als man denkt.', '3 km', '7 Stunden', 'Frühstück im Zug', 1],
        ['Über zwei Almen', 'Die Runde dauert drei Stunden und hat keine steilen Stellen. Wer nicht wandern mag, bleibt in der Altstadt und isst lange zu Mittag.', '8 km', 'der ganze Tag', 'Frühstück im Hotel', 2],
        ['Heimfahren', 'Am Vormittag los, am Abend in Hamburg. Das Flache wirkt danach sehr flach.', '1 km', 'Tag im Zug', 'Frühstück im Hotel', 3]] },
    stockholm: { stadt: 'Stockholm', von: 'Hamburg', ab: [3, 20 * 60 + 55], an: 8 * 60 + 50, tage: 5, naechte: 3, preis: 690, ez: 60, bild: 'stockholm', satz: 'Hinter dem Hafen fangen die Inseln an.', treff: '20:25',
      hotel: 'Haus mit 24 Zimmern auf Södermalm. Zum Bahnhof mit der U-Bahn sechs Minuten, zum Wasser zu Fuß vier.',
      linie: ['Hamburg', 'Bahnhof', 'Södermalm', 'Schären', 'Heimweg'],
      prog: [
        ['Einsteigen', 'Treffpunkt am Gleis ab 20:25. Kurz vor Mitternacht geht es über die Brücke, wer wach ist, sieht das Meer.', '0 km', 'Abend im Zug', 'Abendkorb auf Wunsch', 0],
        ['Ankommen', 'Wald, See, Wald, See, Stadt. Gepäck ins Hotel, dann zu Fuß hinunter zum Wasser.', '5 km', '6 Stunden', 'Frühstück im Zug', 1],
        ['Södermalm', 'Felsen mit Blick über die Stadt, danach Zimtschnecken. Museum bei Regen, wir haben drei Vorschläge.', '6 km', 'der ganze Tag', 'Frühstück im Hotel', 2],
        ['In die Schären', 'Mit dem Linienboot hinaus, das Ticket ist dabei. Badesachen einpacken, auch wenn es übertrieben klingt.', '4 km', 'der ganze Tag', 'Frühstück im Hotel', 3],
        ['Heimfahren', 'Früh los, am Abend in Hamburg.', '1 km', 'Tag im Zug', 'Frühstück im Hotel', 4]] },
    wien: { stadt: 'Wien', von: 'Berlin', ab: [5, 20 * 60 + 20], an: 7 * 60 + 5, tage: 4, naechte: 2, preis: 420, ez: 45, bild: 'wien', satz: 'Der erste Kaffee um halb acht.', treff: '19:50',
      hotel: 'Haus mit 20 Zimmern in der Josefstadt. Zum Bahnhof mit der U-Bahn zwölf Minuten.',
      linie: ['Berlin', 'Bahnhof', 'Weinberg', 'Heimweg'],
      prog: [
        ['Einsteigen', 'Treffpunkt am Gleis ab 19:50. In Dresden steht der Zug eine Weile an der Elbe.', '0 km', 'Abend im Zug', 'Abendkorb auf Wunsch', 0],
        ['Ankommen', 'Um sieben ist es in der Stadt noch ruhig. Erst Kaffeehaus und Zeitung, die Sehenswürdigkeiten laufen nicht weg.', '5 km', '9 Stunden', 'Frühstück im Zug', 1],
        ['Weinberg', 'Mit der Straßenbahn bis zur Endstation und zu Fuß zwischen den Reben zurück. Die Stadt liegt unten.', '7 km', 'der ganze Tag', 'Frühstück im Hotel', 2],
        ['Heimfahren', 'Vormittags los, am Abend in Berlin.', '1 km', 'Tag im Zug', 'Frühstück im Hotel', 3]] },
    comer: { stadt: 'Comer See', von: 'Köln', ab: [6, 18 * 60 + 50], an: 8 * 60 + 30, tage: 6, naechte: 4, preis: 790, ez: 55, bild: 'comer', satz: 'In Mailand umsteigen, dann am Ufer entlang.', treff: '18:20', anort: 'Mailand', zusatz: 'gegen 10:10 am See',
      hotel: 'Haus mit 14 Zimmern über dem Ufer. Zum Bahnhof zu Fuß zehn Minuten bergab, zurück bergauf.',
      linie: ['Köln', 'Mailand', 'Seeufer', 'Fähre', 'Höhenweg', 'Heimweg'],
      prog: [
        ['Einsteigen', 'Treffpunkt am Gleis ab 18:20. Bis Koblenz sitzt man am Fenster zum Rhein.', '0 km', 'Abend im Zug', 'Abendkorb auf Wunsch', 0],
        ['Mailand, dann der See', 'Von Mailand fährt ein kleiner Zug am Ufer entlang, setzen Sie sich links hin. Das Zimmer gibt es ab 15 Uhr, an den See können Sie sofort.', '2 km', '5 Stunden', 'Frühstück im Zug', 2],
        ['Mit der Fähre', 'Mit der Tageskarte kommen Sie in drei Orte. Die Fähre ist langsam, dafür sieht man unterwegs viel vom See.', '4 km', 'der ganze Tag', 'Frühstück im Hotel', 3],
        ['Höhenweg', 'Ein Stück auf dem alten Weg über dem Wasser, unter Kastanien. Zwei Stunden, danach Mittagessen.', '7 km', 'der ganze Tag', 'Frühstück im Hotel', 4],
        ['Freier Tag', 'Für heute steht nichts im Wegblatt. Baden, lesen, noch einmal Fähre fahren.', '0 km', 'der ganze Tag', 'Frühstück im Hotel', 2],
        ['Heimfahren', 'Am Vormittag über den Gotthard, am Abend in Köln.', '1 km', 'Tag im Zug', 'Frühstück im Hotel', 5]] }
  };
  N.DRIN = ['Platz im Viererabteil, frisch bezogenes Bett', 'Frühstück im Zug', 'Hotel im Doppelzimmer mit Frühstück', 'Gepäckaufbewahrung ab der Ankunft', 'Tageszug nach Hause, 2. Klasse', 'Fahrkarte für die Stadt und ein Wegblatt', 'Kurtaxe'];
  N.DRAUSSEN = [['Zug zum Abfahrtsbahnhof, wenn wir ihn buchen', '39 € pro Person'], ['Abendkorb im Zug', '18 €'], ['Zimmer schon ab 10 Uhr', '35 €'], ['Einzelzimmer, wenn Sie allein reisen', 0]];
  N.FRAGEN = [
    ['Kann man da wirklich schlafen?', 'Die einen schlafen durch, die anderen schauen raus. Der Zug wackelt und hält nachts zwei- oder dreimal. Ohrstöpsel liegen auf dem Kissen.'],
    ['Gibt es eine Dusche?', 'Ja, eine für den ganzen Wagen, am Ende des Gangs. Morgens ab sechs steht dort meistens jemand. Um fünf nicht.'],
    ['Wohin mit dem Koffer?', 'Ein Koffer pro Person passt unter das untere Bett, eine Tasche ans Fußende. Fahrräder und Surfbretter leider nicht.'],
    ['Was passiert, wenn der Zug ausfällt?', 'Sie rufen uns an, auch nachts. Wir buchen um oder zahlen Ihnen das Geld zurück.'],
    ['Und wenn wir selbst absagen?', 'Bis 30 Tage vorher behalten wir 20 Prozent. Danach steigt es in Stufen. Die Beträge in Euro stehen bei jeder Reise, bevor Sie anfragen.'],
    ['Wer liegt noch im Abteil?', 'Im Viererabteil bis zu drei andere Personen. Im Zweierabteil niemand, auch wenn Sie allein reisen. Ein Viererabteil ist nur für Frauen.'],
    ['Wann bekommen wir das Zimmer?', 'Ab 15 Uhr. Bis dahin steht Ihr Gepäck im Hotel. Für 35 Euro ist das Zimmer schon ab zehn frei, das lohnt sich nach einer wachen Nacht.'],
    ['Geht das mit Kindern?', 'Ab sechs Jahren gern. Kinder liegen immer im Abteil bei Ihnen. Jüngere Kinder: Fragen Sie uns kurz, dann schauen wir, ob die Strecke passt.'],
    ['Ist der Wagen barrierefrei?', 'Nein. Der Einstieg hat drei Stufen und der Gang ist 70 Zentimeter breit, mit Rollstuhl geht es leider nicht. Wenn Ihnen das Gehen schwerfällt, fragen Sie uns vor der Buchung.']
  ];
})(typeof window !== 'undefined' ? window : globalThis);
