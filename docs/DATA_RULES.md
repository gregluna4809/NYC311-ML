# NYC 311 data rules

## New York time

The sample covers 12 months ending yesterday in America/New_York. Using the city's calendar keeps today's incomplete records out of the cache even when the server uses UTC.

## Cached sample size

A day is fetched again if its sample contains fewer than the smaller of SAMPLE_PER_DAY and the day's total records. This lets an increased sample size take effect across the window. A smaller setting uses the first requested records from the cache.

## Creation date

Drop records with a missing or unreadable creation date. Without it we cannot determine age or duration.

## Midnight

Keep exact midnight timestamps with `created_time_known` set to false. Midnight can represent a date without a recorded time, so it should not be treated as a known hour.

## Snapshot time

Use the creation day's UTC `fetched_at` in `daily_counts.json`, converted to New York local time without an offset. Stop if the file or day is missing. Each cached day reflects what was known at its own fetch time, and NYC timestamps use local time.

## Complaint types

Trim whitespace and replace runs of whitespace with one space. Group only spellings that match after case folding. Prefer spellings containing lowercase letters, then the most frequent spelling, then alphabetical order. This keeps capitalization and spacing from splitting a single complaint type.

## Seven-day cutoff

Exclude all complaints younger than 168 hours at their snapshot, including closed ones. Keeping early closures alone would favor fast outcomes.

## Open complaints

A missing or unreadable closure date means open, regardless of status. Set `is_open` to true, leave resolution hours null and assign Over 7 Days. These complaints have already reached the cutoff, so their category is known even though their final duration is unknown.

## Negative durations

Drop closures before creation. A negative elapsed time cannot describe a valid resolution.

## Closures after the snapshot

Drop closures later than the snapshot. The recorded outcome could not yet have been observed.

## Closed complaints

A readable closure date determines closure regardless of status. Set `is_open` to false and calculate hours from creation to closure. The first matching upper bound determines the category. Under 24 hours is Same Day, under 72 is 1-3 Days, under 168 is 3-7 Days and the rest are Over 7 Days. These boundaries let the monthly seven-day percentage count closures under 168 hours against all retained complaints, including open ones.

## Instant closures

Keep closures of one minute or less, including zero, and set `instant_close` to true only for those records. A complaint closed at creation is a real outcome the caller experiences, so it stays in the data as Same Day. The flag lets later phases measure results with and without it.
