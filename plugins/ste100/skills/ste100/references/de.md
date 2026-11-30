# German: adaptation of the STE100 principles

There is no official "Simplified Technical German". This adaptation uses the STE100 principles and agrees with
the common German rule sets for technical and plain writing: the tekom guideline "Regelbasiertes Schreiben -
Deutsch für die Technische Kommunikation" (2nd edition, 2013) and DIN 8581-1:2024-05 "Einfache Sprache". It is
not "Leichte Sprache" (DIN SPEC 33429:2025-03), which is a stronger simplification for another group of readers.

## Rules

| Topic | Rule |
|---|---|
| Sentence length | At most 20 words in an instruction, 25 in a description. German compounds are long: prefer the shorter sentence. |
| Verb bracket | Keep the parts of the verb near each other. At most about 8 words between "hat" and "geprüft", or between "kann" and "starten". Split the sentence otherwise. |
| Subordinate clauses | At most one subordinate clause in a sentence. No nested clauses. |
| Voice | Active. No "werden" passive for an action that somebody must do. No "man". |
| Instructions | One form in the whole text: imperative with "Sie" ("Starten Sie den Dienst.") or the infinitive in step lists ("Dienst starten."). Do not mix them. |
| Address | One form in the whole text: "Sie" or "du". |
| Nominal style | Use the verb, not the noun with a function verb: "prüfen", not "eine Prüfung durchführen"; "entscheiden", not "eine Entscheidung treffen". |
| Compounds | At most 3 parts. Use a hyphen or a phrase for more: "Timeout der Rollen-Sitzung", not "Rollensitzungszeitüberschreitung". |
| Tense and mood | Present. No Konjunktiv for facts or instructions ("sollte", "könnte", "würde"). Use "müssen" for an obligation and "können" for a possibility. |
| Conditions | "Wenn ..., dann ...". The condition comes first. Not "sollte ... auftreten", not "bei Auftreten von". |
| Particles and fillers | Remove "eigentlich", "ja", "halt", "natürlich", "grundsätzlich", "gegebenenfalls", "quasi", "sozusagen". |
| Officialese | "mit", not "mittels"; "wegen", not "aufgrund dessen"; "für", not "zwecks"; "dieser", not "ebendieser"; "muss", not "ist zu ... " plus infinitive. |
| Anglicisms | Keep an English term when it is the technical name (Commit, Branch, Worktree). Otherwise use the German word. One gender and one spelling for each term. |
| Pronouns | "dieser", "er", "es" must have exactly one possible noun. Repeat the noun otherwise. |
| Abbreviations | Write "zum Beispiel", "das heißt", "und so weiter" in running text. |

## Examples

| Not controlled | Controlled |
|---|---|
| Nach erfolgter Installation des Pakets ist der Dienst neu zu starten. | Installieren Sie das Paket. Starten Sie dann den Dienst neu. |
| Es sollte ggf. eine Überprüfung der Konfiguration durchgeführt werden. | Prüfen Sie die Konfiguration. |
| Der Test, der, weil die Maschine ausgelastet war, zu spät gestartet wurde, ist fehlgeschlagen. | Die Maschine war ausgelastet. Deshalb ist der Test zu spät gestartet und fehlgeschlagen. |
| Man kann eigentlich davon ausgehen, dass das grundsätzlich funktioniert. | Das funktioniert. |
| Soll der Export, der mit einem Fehler abgebrochen wurde, gegebenenfalls automatisch erneut gestartet werden? | Soll ein fehlgeschlagener Export automatisch neu starten? |
