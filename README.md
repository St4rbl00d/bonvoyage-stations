# Station list for BonVoyage

A shortwave station list for one internet radio, which looks here once a day for a newer one.

| File | What it is |
|---|---|
| `version.txt` | one line: format, number of the list, size in bytes |
| `stations.bin` | the list: broadcasts, transmitter sites, public receivers, names of number stations |
| `make_shortwave.py` | makes it. The head of 64 bytes and the tables are described at the end |
| `fetch.py`, `check.py` | fetch the sources; look the result over before anybody can fetch it |
| `more.txt` | broadcasts that the schedule does not have, each with where it was found |
| `witness.json` | what was looked up by hand: registrations that are not on the air yet, old entries that somebody still hears, receivers that did not answer |

GitHub makes a new list every Sunday morning. If a source does not answer, or something about the result looks wrong, the old one stays.
There is station and receiver data here and nothing else: nothing about any listener, and nobody is counted.

## Where the data comes from

- **EiBi** shortwave schedules by Eike Bierwirth, http://www.eibispace.de
- **HFCC**, High Frequency Co-ordination Conference, http://www.hfcc.org: checked against its public data
- **DX Guides** by Tony Rogers, https://www.dxguides.info: single facts about what is on the air
- **KiwiSDR** public receivers, http://kiwisdr.com, from the list behind Pierre Ynard's map, http://rx.linkfanel.net. Only receivers whose owners allow other programs
- **Priyom.org**, https://priyom.org: names of number stations, CC BY-NC-SA 4.0

Mistakes in the list are ours, not theirs. If something of yours is in here and should not be, please open an issue.
