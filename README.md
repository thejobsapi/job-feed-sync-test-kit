# How to keep a job board in sync with a jobs API

A job closes in Boston. Your importer removes it, then crashes before it saves its place. When the importer starts again, will that job come back?

This small Python example from [The Jobs API](https://thejobsapi.com) lets you try it locally. It uses SQLite and 12 synthetic events from two country feeds. You can run it offline with Python 3 and the standard library. No account or API key is needed.

## Try it

```sh
git clone https://github.com/thejobsapi/job-feed-sync-test-kit.git
cd job-feed-sync-test-kit
python3 replay.py
```

You should see a pass message and three active jobs. The [expected output](expected-active.json) shows the final titles and locations. To inspect the rows as you go, open the [notebook](walkthrough.ipynb).

## What keeps a closed job from coming back?

[The example](replay.py) saves the jobs and the last processed sequence number in the same database transaction. If a batch fails, both changes roll back. On a retry, the importer skips events it has already committed.

| Event | What the importer does |
| --- | --- |
| `created` | Adds the job using its country and ID. |
| `updated` | Replaces the saved record. A title change should leave one job. |
| `expired` | Removes the closed job from the active list. |
| `excluded` | Removes the job from this feed. The employer may still be hiring. |

Try looking up job 101 in [events.csv](events.csv). Austin and Toronto share that ID in this example. Each country has its own checkpoint, so an update in one feed leaves the other alone.

## Using a live feed

The [test data](https://huggingface.co/datasets/thejobsapi/job-feed-sync-test-kit) uses a simplified format. The Jobs API’s [changes feed](https://thejobsapi.com/docs/changes) returns a nested job object and a `next_since` value. Save that value with the batch for the same country. When `more` is true, fetch another page. Use one writer per checkpoint.

To regenerate the synthetic CSV, JSON Lines and expected output, run `python3 build.py`. The example and fixtures are available under the [MIT license](LICENSE).
