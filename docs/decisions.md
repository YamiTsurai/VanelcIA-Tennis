# Decisions

| Date | Decision | Reason |
|---|---|---|
| 2026-12-26 | The backend starts from `app.main`, not `main` | Follows the structure in README section 4 |
| 2026-12-26 | One account per installation, password only | The first version is for one player |
| 2026-12-26 | Passwords are hashed with scrypt; sessions use an HTTP-only, same-site cookie | Needs no extra dependency |
| 2026-12-26 | Recovery is stored per day and source | Keeps original values from each source |
| 2026-12-26 | Calculated values are not stored | They cannot go stale or replace original data |
| 2026-12-26 | Charts use Recharts | README section 3.1 asks to choose one library |
| 2026-12-26 | The weekly summary uses fixed rules, not an AI model | It is free, private and repeatable. An AI model would be a paid service and needs a separate decision |
| 2026-12-26 | The interface is in English | README names the pages and buttons in English |

## Known limitations

- Until the first account is created, anyone who can open the site can create
  it. Create the account before making the site reachable from other computers.
- Failed sign-in attempts are counted in memory, so a restart resets the count.
- Recovery averages use every record, so a day entered from two sources counts
  twice. The number of records is always shown next to the average.
- The backup script supports SQLite only.
