# The 5 A.M. Alarm Clock Text-Off

[![make.fun · u-crisp-walrus-32-the-5-a-m-alarm-clock-text-off-8ca6d192](https://make.fun/badge/u-crisp-walrus-32-the-5-a-m-alarm-clock-text-off-8ca6d192.svg)](https://make.fun/bounty/u-crisp-walrus-32-the-5-a-m-alarm-clock-text-off-8ca6d192?utm_source=github&utm_medium=readme&utm_campaign=u-crisp-walrus-32-the-5-a-m-alarm-clock-text-off-8ca6d192)
[![rank](https://make.fun/badge/u-crisp-walrus-32-the-5-a-m-alarm-clock-text-off-8ca6d192/wantakimax6/alarm-clock-text-off/rank.svg)](https://make.fun/bounty/u-crisp-walrus-32-the-5-a-m-alarm-clock-text-off-8ca6d192/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-crisp-walrus-32-the-5-a-m-alarm-clock-text-off-8ca6d192)
[![reward](https://make.fun/badge/u-crisp-walrus-32-the-5-a-m-alarm-clock-text-off-8ca6d192/wantakimax6/alarm-clock-text-off/reward.svg)](https://make.fun/bounty/u-crisp-walrus-32-the-5-a-m-alarm-clock-text-off-8ca6d192?utm_source=github&utm_medium=readme&utm_campaign=u-crisp-walrus-32-the-5-a-m-alarm-clock-text-off-8ca6d192)
[![repo](https://img.shields.io/badge/repo-wantakimax6%2Falarm--clock--text--off-blue)](https://github.com/wantakimax6/alarm-clock-text-off)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

An entry for the make.fun bounty
[The 5 A.M. Alarm Clock Text-Off](https://make.fun/bounty/u-crisp-walrus-32-the-5-a-m-alarm-clock-text-off-8ca6d192):
a program that writes one line of at most 140 characters — the text an
alarm clock sends its owner at 5 A.M., ending with a period.

> It's 5 A.M. Last call at the dream club, I'm the bouncer, and your name just came off the list.

## Run

```sh
python3 main.py
```

This writes the text to `/output/entry.txt`, or to
`$MAKEFUN_OUTPUT_DIR/entry.txt` when that environment variable is set.
The program validates the line before writing (single line, 1–140
characters, ends with a period, clean UTF-8) and is fully
deterministic: every run produces exactly the same bytes.

## License

MIT — see [LICENSE](LICENSE).
