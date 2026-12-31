# Station list for BonVoyage

A shortwave station list for one internet radio, which fetches it from here once a day.

| File | What it is |
|---|---|
| `version.txt` | one line: format, number of the list, size in bytes |
| `stations.bin` | the list itself: broadcasts, transmitter sites, public receivers |

It holds station and receiver data only. Nothing is collected here, and nothing about any listener is in it.

## Where the data comes from

- **EiBi** shortwave schedules by Eike Bierwirth, http://www.eibispace.de
- **HFCC**, High Frequency Co-ordination Conference, http://www.hfcc.org: checked against its public data
- **DX Guides** by Tony Rogers, https://www.dxguides.info: single facts about what is on the air
- **KiwiSDR** public receivers, http://kiwisdr.com, listed by Pierre Ynard's map, http://rx.linkfanel.net. Only receivers whose owners allow other programs
- **Priyom.org**, https://priyom.org: names of number stations, CC BY-NC-SA 4.0

Mistakes in the list are ours, not theirs. If something of yours is in here and should not be, please open an issue.
