// Questions to ask BashTat Net in Neo4j, after loading bashtat_net.cypher.
// Paste one at a time into Neo4j Browser. A ";" ends each question.

// 1. Which Arabic words live in three or more of our languages?
MATCH (w:Word)-[:ORIGIN]->(s:Etymon {lang: 'ar'})
WITH s, collect(DISTINCT w.lang) AS minds, collect(w.lang + ': ' + w.text) AS words
WHERE size(minds) >= 3
RETURN s.text AS arabic, s.gloss AS meaning, words
ORDER BY size(words) DESC LIMIT 50;

// 2. Draw everything around peace: the S-L-M root and its words.
MATCH p = (:Root {id: 'root:s-l-m'})<-[:ROOT]-(:Word)-[:ORIGIN|TWIN|COGNATE*0..1]-(:Node)
RETURN p LIMIT 100;

// 3. Russian words that came from Arabic, Persian or the Turkic languages.
MATCH (w:Word {lang: 'ru'})-[o:ORIGIN]->(s:Node)
WHERE s.lang IN ['ar', 'fa', 'ota', 'trk', 'trk-pro', 'tt', 'ba', 'tr']
RETURN w.text AS russian, w.gloss AS meaning, o.how AS how, s.lang AS from_language, s.text AS older_word
ORDER BY from_language, russian LIMIT 200;

// 4. One old Turkic word, three living cousins.
MATCH (a:Word {lang: 'ba'})-[:ORIGIN]->(s:Etymon {lang: 'trk-pro'})<-[:ORIGIN]-(b:Word {lang: 'tt'}),
      (c:Word {lang: 'tr'})-[:ORIGIN]->(s)
RETURN s.text AS old_turkic, a.text AS bashkir, b.text AS tatar, c.text AS turkish LIMIT 100;

// 5. All the paths between two words, at most four steps. Change the two ids to any words you like.
MATCH p = allShortestPaths((a:Node {id: 'ru:лес'})-[*..4]-(b:Node {id: 'tr:orman'}))
RETURN p LIMIT 20;

// 6. Which words tie the most together? Good ones to learn first.
MATCH (w:Word {palace: true})-[r]-()
RETURN w.lang AS language, w.text AS word, w.gloss AS meaning, count(r) AS links
ORDER BY links DESC LIMIT 40;

// 7. Every word of one Perch, in the languages it holds.
MATCH (w:Word)-[r:PERCH]->(p:Perch)
WHERE p.text CONTAINS 'Forest'
RETURN p.text AS perch, r.room AS room, w.lang AS language, w.text AS word ORDER BY perch, room, language;

// 8. Russian verbs with their aspect partners.
MATCH (a:Word {lang: 'ru'})-[:ASPECT]->(b:Word {lang: 'ru'})
RETURN a.text AS imperfective, b.text AS perfective, a.gloss AS meaning ORDER BY imperfective;

// 9. Bashkir words that still have no twin, cousin or shared scene: where the net is weakest.
MATCH (w:Word {lang: 'ba', palace: true})
WHERE NOT (w)-[:TWIN|COGNATE|TRANSLATION]-()
RETURN w.text AS bashkir, w.gloss AS meaning LIMIT 100;

// 10. One Old Slavic word and all its Russian children in your palaces.
MATCH (w:Word {lang: 'ru', palace: true})-[:ORIGIN]->(s:Etymon {lang: 'sla-pro'})
RETURN s.text AS old_slavic, s.gloss AS meaning, collect(w.text) AS russian
ORDER BY size(russian) DESC LIMIT 50;

// 11. The Russian book words with a partner in all three Turkic Minds (two dictionaries agree on each).
MATCH (r:Word {lang: 'ru'})-[a:TRANSLATION {verified: true}]->(ba:Word {lang: 'ba'}),
      (r)-[b:TRANSLATION {verified: true}]->(tt:Word {lang: 'tt'}), (r)-[c:TRANSLATION {verified: true}]->(tr:Word {lang: 'tr'})
RETURN r.text AS russian, r.gloss AS meaning, ba.text AS bashkir, tt.text AS tatar, tr.text AS turkish LIMIT 100;
