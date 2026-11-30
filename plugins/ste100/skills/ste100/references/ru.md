# Russian: adaptation of the STE100 principles

There is no official controlled language for Russian of the kind of ASD-STE100. This adaptation uses the STE100
principles. It agrees with the general demand of ГОСТ Р 2.105-2019 for text documents: a text is short, exact, and
permits one reading only; one term names one thing.

## Rules

| Topic | Rule |
|---|---|
| Sentence length | At most 20 words in an instruction, 25 in a description. |
| Verb, not verbal noun | "проверьте", not "выполните проверку"; "сервер останавливает запрос", not "происходит остановка запроса". No empty verbs: "осуществлять", "производить", "выполнять", "является". |
| Genitive chains | At most 2 nouns in the genitive in a row. Not "проверка результата выполнения задачи запроса". Split the sentence or use a verb. |
| Participle phrases | At most one причастный or деепричастный оборот in a sentence. Prefer two sentences or a clause with "который", "когда", "если". No chain of "который". |
| Voice | Active. Name who acts. Not "было принято решение", not "запрос был заблокирован системой"; write "система заблокировала запрос". Avoid reflexive passive ("осуществляется", "производится"). |
| Instructions | One form in the whole text: imperative with "вы" ("Запустите тест."). Do not mix "вы" and "ты", and do not mix imperative and infinitive. |
| Tense | Present for facts. Past and future only when time matters. |
| Conditions | "Если ..., то ...". The condition comes first. Not "в случае если", not "при возникновении". |
| Officialese (канцелярит) | "этот", not "данный"; "чтобы", not "в целях", "с целью"; "если", not "в случае"; "потому что", not "ввиду того что", "в связи с тем что"; "есть" or nothing, not "имеется", "является". |
| Fillers and hedges | Remove "в принципе", "как бы", "собственно", "достаточно", "довольно", "на самом деле", "стоит отметить", "следует сказать". |
| Negation | State the positive fact when it is possible. Not "не является невозможным". |
| Word order | Subject, verb, object. The new or most important information stands at the end of the sentence; the known information at the start. |
| Pronouns | "он", "его", "это", "который" must have exactly one possible noun. Repeat the noun otherwise. |
| Anglicisms | Keep the original for a technical name (commit, worktree, `max_retries`), with no Russian ending on a code name. Use the Russian word for a general idea ("запрос", "очередь", "проверка"). One word for one thing in the whole text. |
| Abbreviations | Write "то есть", "так как", "и так далее" in full. No invented abbreviations. |
| Numbers | Digits, with the unit: "3 попытки", "25 секунд". |

## Examples

| Not controlled | Controlled |
|---|---|
| В случае возникновения ошибки необходимо осуществить перезапуск сервиса. | Если возникла ошибка, перезапустите сервис. |
| Данная сборка была остановлена ввиду того, что тесты, зависящие от скорости машины, не прошли. | Тесты зависят от скорости машины и не прошли. Поэтому CI остановил сборку. |
| Проверка результата выполнения задачи производится владельцем. | Владелец проверяет результат задачи. |
| В принципе, стоит отметить, что это достаточно редкий случай. | Этот случай редкий. |
| Должна ли выгрузка, которая завершилась с ошибкой, при необходимости запускаться повторно в автоматическом режиме? | Перезапускать выгрузку автоматически после ошибки? |
